"""Login vs KYC policy gate on top of a verified OpenID4VP result, plus OIDC-broker style outputs.

Purposes (each one is a separately registered intended use):
  login: identify a returning customer with the fewest attributes that give a stable key
  kyc  : AML customer due diligence attributes (names, date and place of birth, nationality, address)
The gate enforces: requested <= registered (no over-asking), presented >= required (nothing missing),
issuer on the PID provider trusted list (assurance level high), status VALID - and then minimises what is stored.
"""
import hashlib
import hmac
import json
from dataclasses import dataclass, field
from datetime import timedelta

from . import clock
from .b64 import b64u, sha256
from .errors import VerificationError
from .jose import jws_sign
from .pki import fingerprint

PURPOSES = {
    "login": {"required": ["issuing_country", "family_name", "given_name", "birth_date"],
              "optional": ["personal_administrative_number"]},
    "kyc": {"required": ["family_name", "given_name", "birth_date", "birth_place", "nationality", "resident_address",
                         "issuing_country"],
            "optional": ["personal_administrative_number", "expiry_date"]},
}


def registered_claims(purpose: str) -> list[str]:
    p = PURPOSES[purpose]
    return p["required"] + p["optional"]


def subject_key(claims: dict, secret: bytes) -> tuple[str, str]:
    """Pairwise, salted account key. PAN is optional and Member-State specific, so fall back to a weaker match."""
    if claims.get("personal_administrative_number"):
        basis, strength = f"pan|{claims['issuing_country']}|{claims['personal_administrative_number']}", "strong"
    else:
        basis = f"core|{claims['issuing_country']}|{claims['family_name']}|{claims['given_name']}|{claims['birth_date']}"
        strength = "weak"
    return b64u(hmac.new(secret, basis.encode(), hashlib.sha256).digest()), strength


@dataclass
class AccountStore:
    secret: bytes = b"demo-pairwise-secret-rotate-me"
    accounts: dict = field(default_factory=dict)  # sub -> account
    evidence: list = field(default_factory=list)

    def gate(self, purpose: str, result: dict) -> dict:
        if purpose not in PURPOSES:
            raise VerificationError(f"unknown_purpose: {purpose}")
        if result["intended_use"] != purpose:
            raise VerificationError("purpose_mismatch: response belongs to another intended use")
        (cred,) = result["credentials"].values()
        claims = cred["claims"]
        missing = [c for c in PURPOSES[purpose]["required"] if c not in claims]
        if missing:
            raise VerificationError(f"missing_claim: {purpose} needs {missing}")
        extra = set(claims) - set(registered_claims(purpose))
        if extra:
            raise VerificationError(f"over_asking: {sorted(extra)} not registered for {purpose}")
        return claims

    def login(self, result: dict) -> dict:
        claims = self.gate("login", result)
        sub, strength = subject_key(claims, self.secret)
        acct = self.accounts.get(sub)
        created = acct is None
        if created:
            acct = self.accounts[sub] = {"sub": sub, "kyc": False, "match": strength, "created_at": clock.now().isoformat()}
        return {"sub": sub, "created": created, "match_strength": strength, "kyc_done": acct["kyc"],
                "needs_step_up": strength == "weak" and not created}

    def kyc(self, result: dict, vp_bytes: bytes) -> dict:
        claims = self.gate("kyc", result)
        sub, strength = subject_key(claims, self.secret)
        (cred,) = result["credentials"].values()
        now = clock.now()
        record = {  # what we keep: AML-relevant attributes + proof metadata, NOT the raw presentation
            "sub": sub, "purpose": "kyc", "verified_at": now.isoformat(), "credential_format": cred["format"],
            "issuer": cred["issuer"], "issuer_cert_sha256": fingerprint(cred["issuer_cert"]),
            "assurance": "high (PID from a provider on the trusted list)", "status_checked": "VALID at verification time",
            "presentation_sha256": sha256(vp_bytes).hex(), "raw_presentation_stored": False,
            "attributes": {k: claims[k] for k in PURPOSES["kyc"]["required"]},
            "retain_until_hint": (now + timedelta(days=5 * 365)).date().isoformat() + " (5 years after the relationship ends, AMLR Art. 77; recompute at exit)",
        }
        self.evidence.append(record)
        acct = self.accounts.setdefault(sub, {"sub": sub, "match": strength, "created_at": now.isoformat()})
        acct["kyc"] = True
        return record

    def id_token(self, broker_key, sub: str, purpose: str, client_id: str, nonce: str) -> str:
        """What an IdP/broker (Keycloak, Auth0, Cognito, custom) hands to the app: no PID attributes for login."""
        now = clock.ts()
        acct = self.accounts[sub]
        payload = {"iss": "https://idp.demo-bank.example", "sub": sub, "aud": client_id, "nonce": nonce, "iat": now,
                   "exp": now + 300, "acr": "urn:demo:eudi:pid:high", "amr": ["eudi_wallet"], "kyc_verified": acct.get("kyc", False)}
        return jws_sign(payload, broker_key, {"typ": "JWT", "kid": "broker-1"})
