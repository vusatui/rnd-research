"""OpenID4VP 1.0 cross-device flow, verifier and a wallet simulator, HAIP-style.

Verifier: signed Request Object (JAR, typ oauth-authz-req+jwt) with client_id "x509_hash:<b64url sha256(leaf DER)>",
x5c without the trust anchor, response_mode direct_post.jwt (response encrypted to an ephemeral ECDH-ES P-256 key),
DCQL query, nonce + state, and the registration certificate for this intended use in verifier_info.
Wallet: authenticates the request (access certificate chain to a WRPAC provider on its trusted list, x509_hash
matches), checks the registration certificate (registrar on trusted list, same RP, requested claims within the
registered intended use = no over-asking), matches DCQL, asks the user, builds SD-JWT+KB or mdoc DeviceResponse
bound to nonce/client_id/response_uri, encrypts and posts.
Verifier on response: decrypt, look up state, single-use nonce (replay), verify every presentation, check that the
result satisfies the DCQL query and contains nothing that was not requested.
"""
import base64
import json
import secrets
import time
from dataclasses import dataclass, field

from cryptography import x509

from . import clock, dcql, mdoc, pid, sdjwt
from .b64 import b64u
from .ecosystem import Ecosystem
from .errors import VerificationError
from .jose import jwe_decrypt, jwe_encrypt, jwe_header, jws_parse, jws_sign, jws_verify
from .keys import jwk_thumbprint, new_key, pub_jwk
from .pki import Issued, validate_chain, x509_hash

RC_TYP = "demo-rc-wrp+jwt"  # simplified stand-in for an ETSI TS 119 475 registration certificate


def issue_registration_cert(eco: Ecosystem, intended_use: str, claims: list[str], *, rp: Issued | None = None,
                            description: str = "") -> str:
    rp = rp or eco.rp_access
    org = rp.cert.subject.get_attributes_for_oid(x509.oid.NameOID.ORGANIZATION_NAME)[0].value
    country = rp.cert.subject.get_attributes_for_oid(x509.oid.NameOID.COUNTRY_NAME)[0].value
    now = clock.ts()
    payload = {"iss": "https://registrar.demo.example", "sub": f"{country}:{org}", "intended_use": intended_use,
               "purpose": description or intended_use, "credentials": [{"vct": pid.VCT, "doctype": pid.DOCTYPE}],
               "claims": sorted(claims), "iat": now, "exp": now + 365 * 86400}
    return jws_sign(payload, eco.registrar.key, {"typ": RC_TYP, "x5c": [base64.b64encode(eco.registrar.der).decode()]})


@dataclass
class Tx:
    state: str
    nonce: str
    enc_key: object
    enc_jwk: dict
    query: dict
    intended_use: str
    created: float
    used: bool = False


@dataclass
class Verifier:
    eco: Ecosystem
    status_check: object = None
    response_uri: str = "https://verifier.demo-bank.example/oid4vp/response"
    ttl_s: int = 300
    txs: dict = field(default_factory=dict)
    seen_nonces: set = field(default_factory=set)

    @property
    def client_id(self) -> str:
        return "x509_hash:" + x509_hash(self.eco.rp_access.cert)

    def create_request(self, query: dict, registration_cert: str, intended_use: str) -> tuple[str, str]:
        state, nonce = secrets.token_urlsafe(16), secrets.token_urlsafe(24)
        enc_key = new_key()
        enc_jwk = {**pub_jwk(enc_key.public_key()), "kid": state, "use": "enc", "alg": "ECDH-ES"}
        ro = {"iss": self.client_id, "aud": "https://self-issued.me/v2", "iat": clock.ts(),
              "response_type": "vp_token", "client_id": self.client_id, "response_mode": "direct_post.jwt",
              "response_uri": self.response_uri, "nonce": nonce, "state": state, "dcql_query": query,
              "client_metadata": {"jwks": {"keys": [enc_jwk]}, "encrypted_response_enc_values_supported": ["A128GCM"],
                                  "vp_formats_supported": {"dc+sd-jwt": {"sd-jwt_alg_values": ["ES256"], "kb-jwt_alg_values": ["ES256"]},
                                                           "mso_mdoc": {"issuerauth_alg_values": [-7], "deviceauth_alg_values": [-7]}}},
              "verifier_info": [{"format": "registration_cert", "data": registration_cert}]}
        jar = jws_sign(ro, self.eco.rp_access.key, {"typ": "oauth-authz-req+jwt", "x5c": [base64.b64encode(self.eco.rp_access.der).decode()]})
        self.txs[state] = Tx(state, nonce, enc_key, enc_jwk, query, intended_use, time.monotonic())
        # Cross-device: the QR code would carry openid4vp://?client_id=...&request_uri=... ; we hand over the JAR directly.
        return jar, state

    def handle_response(self, jwe: str) -> dict:
        state = jwe_header(jwe).get("kid")
        tx = self.txs.get(state)
        if tx is None:
            raise VerificationError("unknown_state: no pending transaction for this response")
        if tx.used:
            raise VerificationError("replay: this transaction (state/nonce) was already completed")
        if time.monotonic() - tx.created > self.ttl_s:
            raise VerificationError("expired_transaction: response arrived after the request TTL")
        body = json.loads(jwe_decrypt(jwe, tx.enc_key))
        if body.get("state") != tx.state:
            raise VerificationError("bad_state: state inside the encrypted response does not match")
        tx.used = True  # single use, even if verification below fails
        vp_token = body.get("vp_token") or {}
        requested_ids = {cq["id"]: cq for cq in tx.query["credentials"]}
        if not vp_token or set(vp_token) - set(requested_ids):
            raise VerificationError("unexpected_credential: vp_token is empty or has credentials that were not requested")
        transcript = mdoc.session_transcript_oid4vp(self.client_id, tx.nonce, jwk_thumbprint(tx.enc_jwk), self.response_uri)
        results = {}
        for cid, presentations in vp_token.items():
            cq = requested_ids[cid]
            for p in presentations:
                if cq["format"] == "dc+sd-jwt":
                    r = sdjwt.verify(p, anchors=self.eco.anchors("pid_providers"), aud=self.client_id, nonce=tx.nonce,
                                     status_check=self.status_check)
                    canon = pid.canon_from_sd(r["claims"])
                else:
                    r = mdoc.verify(base64.urlsafe_b64decode(p + "=" * (-len(p) % 4)), anchors=self.eco.anchors("pid_providers"),
                                    transcript=transcript, expected_doctype=cq["meta"]["doctype_value"], status_check=self.status_check)
                    canon = pid.canon_from_mdoc(r["claims"])
                results[cid] = {"format": cq["format"], "claims": canon, "issuer": r["issuer_cert"].subject.rfc4514_string(),
                                "issuer_cert": r["issuer_cert"]}
        requested = dcql.requested_canonical(tx.query)
        for cid, res in results.items():
            extra = set(res["claims"]) - requested
            if extra:
                raise VerificationError(f"over_disclosure: wallet returned claims that were not requested: {sorted(extra)}")
        dcql_check = dcql.match(tx.query, [_as_wallet_entry(requested_ids[c], r) for c, r in results.items()])
        return {"state": tx.state, "intended_use": tx.intended_use, "credentials": results, "matched": sorted(dcql_check)}


def _as_wallet_entry(cq: dict, res: dict) -> dict:
    """Describe a verified result like a wallet credential so the same DCQL matcher can confirm satisfaction."""
    if cq["format"] == "dc+sd-jwt":
        return {"format": "dc+sd-jwt", "vct": pid.VCT, "paths": {pid.CANON[c][0] for c in res["claims"]}, "values": {}}
    return {"format": "mso_mdoc", "doctype": pid.DOCTYPE, "paths": {(pid.NS, pid.CANON[c][1]) for c in res["claims"]}, "values": {}}


@dataclass
class Wallet:
    eco: Ecosystem
    holder_key: object
    credentials: list = field(default_factory=list)
    consent: object = None  # callable(rp_name, intended_use, claims) -> bool

    def add_sd_jwt(self, cred: str):
        paths = set(sdjwt.disclosure_paths(cred).values())
        self.credentials.append({"format": "dc+sd-jwt", "vct": pid.VCT, "paths": paths, "values": {}, "raw": cred})

    def add_mdoc(self, issuer_signed: dict):
        import cbor2
        paths = {(ns, cbor2.loads(t.value)["elementIdentifier"]) for ns, items in issuer_signed["nameSpaces"].items() for t in items}
        self.credentials.append({"format": "mso_mdoc", "doctype": pid.DOCTYPE, "paths": paths, "values": {}, "raw": issuer_signed})

    def authenticate_request(self, jar: str) -> dict:
        header, _, _, _ = jws_parse(jar)
        if header.get("typ") != "oauth-authz-req+jwt":
            raise VerificationError("bad_request: typ must be oauth-authz-req+jwt")
        chain = [x509.load_der_x509_certificate(base64.b64decode(c)) for c in header.get("x5c", [])]
        validate_chain(chain, self.eco.anchors("wrpac_providers"), clock.now())
        _, ro = jws_verify(jar, chain[0].public_key())
        if ro.get("client_id") != "x509_hash:" + x509_hash(chain[0]):
            raise VerificationError("bad_client_id: x509_hash does not match the signing certificate")
        rc = next((v["data"] for v in ro.get("verifier_info", []) if v.get("format") == "registration_cert"), None)
        if rc is None:
            raise VerificationError("missing_registration: no registration certificate for this intended use")
        rch, _, _, _ = jws_parse(rc)
        rchain = [x509.load_der_x509_certificate(base64.b64decode(c)) for c in rch.get("x5c", [])]
        validate_chain(rchain, self.eco.anchors("registrars"), clock.now())
        _, reg = jws_verify(rc, rchain[0].public_key())
        org = chain[0].subject.get_attributes_for_oid(x509.oid.NameOID.ORGANIZATION_NAME)[0].value
        country = chain[0].subject.get_attributes_for_oid(x509.oid.NameOID.COUNTRY_NAME)[0].value
        if reg.get("sub") != f"{country}:{org}":
            raise VerificationError("registration_mismatch: registration certificate is for another relying party")
        asked = dcql.requested_canonical(ro["dcql_query"])
        extra = asked - set(reg.get("claims", []))
        if extra:
            raise VerificationError(f"over_asking: request asks for {sorted(extra)} beyond the registered intended use '{reg.get('intended_use')}'")
        return {"request": ro, "rp": f"{org} ({country})", "intended_use": reg.get("intended_use"), "asked": sorted(asked)}

    def respond(self, jar: str, prefer: str | None = None) -> tuple[str, str]:
        info = self.authenticate_request(jar)
        ro = info["request"]
        query = ro["dcql_query"]
        if prefer:  # let the lab force SD-JWT VC or mdoc
            query = {**query, "credential_sets": [{"options": [[prefer]], "required": True}]}
        chosen = dcql.match(query, self.credentials)
        if self.consent and not self.consent(info["rp"], info["intended_use"], info["asked"]):
            raise VerificationError("user_declined: the user refused to share")
        enc_jwk = ro["client_metadata"]["jwks"]["keys"][0]
        vp_token = {}
        for cid, (wc, paths) in chosen.items():
            if wc["format"] == "dc+sd-jwt":
                vp_token[cid] = [sdjwt.present(wc["raw"], set(paths), holder_key=self.holder_key, aud=ro["client_id"], nonce=ro["nonce"])]
            else:
                transcript = mdoc.session_transcript_oid4vp(ro["client_id"], ro["nonce"], jwk_thumbprint(enc_jwk), ro["response_uri"])
                req = {}
                for ns, el in paths:
                    req.setdefault(ns, []).append(el)
                dr = mdoc.present(wc["raw"], wc["doctype"], req, device_key=self.holder_key, transcript=transcript)
                vp_token[cid] = [b64u(dr)]
        body = json.dumps({"vp_token": vp_token, "state": ro["state"]}).encode()
        return ro["response_uri"], jwe_encrypt(body, enc_jwk, ro["client_metadata"]["encrypted_response_enc_values_supported"][0])
