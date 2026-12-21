"""SD-JWT (RFC 9901) + SD-JWT VC (draft-ietf-oauth-sd-jwt-vc) issue / present / verify.

Wire format: <issuer-signed JWT>~<disclosure>~...~<KB-JWT>
Disclosure  : base64url(UTF-8 JSON [salt, claim_name, value])  (or [salt, value] for array elements)
Digest      : base64url(SHA-256(ASCII(disclosure)))  - placed in "_sd" arrays of the signed payload
Holder binding: the payload's cnf.jwk; the holder signs a KB-JWT (typ kb+jwt) with aud, nonce, iat, sd_hash.
"""
import base64
import json
import os
import random

from cryptography import x509

from . import clock
from .b64 import b64u, b64u_dec, jdump, sha256
from .errors import VerificationError
from .jose import jws_parse, jws_sign, jws_verify
from .keys import jwk_to_pub, pub_jwk
from .pki import validate_chain

SD_TYP = "dc+sd-jwt"


def make_disclosure(salt: str, name: str | None, value) -> str:
    arr = [salt, value] if name is None else [salt, name, value]
    return b64u(json.dumps(arr, ensure_ascii=False).encode("utf-8"))


def digest(disclosure: str) -> str:
    return b64u(sha256(disclosure.encode("ascii")))


def _salt(rng) -> str:
    return b64u(rng.randbytes(16) if rng else os.urandom(16))


def issue(claims: dict, *, issuer, chain_der: list[bytes], holder_jwk: dict, vct: str, iss: str,
          sd_paths: set[tuple], decoys: int = 3, status: dict | None = None, validity_days: int = 90,
          rng: random.Random | None = None) -> tuple[str, list[str]]:
    """Issue an SD-JWT VC. sd_paths are claim paths, e.g. ("family_name",) or ("address", "locality")."""
    disclosures: list[str] = []

    def build(obj: dict, prefix: tuple) -> dict:
        out, sd = {}, []
        for name, value in obj.items():
            path = prefix + (name,)
            if isinstance(value, dict) and any(p[: len(path)] == path and len(p) > len(path) for p in sd_paths):
                value = build(value, path)
            if path in sd_paths:
                d = make_disclosure(_salt(rng), name, value)
                disclosures.append(d)
                sd.append(digest(d))
            else:
                out[name] = value
        for _ in range(decoys if prefix == () else 1):
            sd.append(b64u(sha256(_salt(rng).encode())))  # decoy digests hide how many claims exist
        if sd:
            out["_sd"] = sorted(sd)
        return out

    now = clock.ts()
    payload = {"iss": iss, "iat": now, "nbf": now, "exp": now + validity_days * 86400, "vct": vct,
               "_sd_alg": "sha-256", "cnf": {"jwk": holder_jwk}, **build(claims, ())}
    if status:
        payload["status"] = {"status_list": status}
    header = {"typ": SD_TYP, "x5c": [base64.b64encode(d).decode() for d in chain_der]}
    jwt = jws_sign(payload, issuer, header)
    return jwt + "~" + "".join(d + "~" for d in disclosures), disclosures


def decode_disclosure(d: str) -> list:
    arr = json.loads(b64u_dec(d))
    if not isinstance(arr, list) or len(arr) not in (2, 3):
        raise VerificationError("bad_disclosure: must be a 2- or 3-element array")
    return arr


def disclosure_paths(sd_jwt: str) -> dict[str, tuple]:
    """Holder-side: map each disclosure to the claim path it unlocks (holder decodes its own credential)."""
    parts = sd_jwt.split("~")
    _, payload, _, _ = jws_parse(parts[0])
    discs = [p for p in parts[1:] if p]
    by_digest = {digest(d): d for d in discs}
    result: dict[str, tuple] = {}

    def walk(obj, prefix):
        if isinstance(obj, dict):
            for dg in obj.get("_sd", []):
                if dg in by_digest:
                    _, name, value = decode_disclosure(by_digest[dg])
                    result[by_digest[dg]] = prefix + (name,)
                    walk(value, prefix + (name,))
            for k, v in obj.items():
                if k != "_sd":
                    walk(v, prefix + (k,))
    walk(payload, ())
    return result


def present(sd_jwt: str, disclose: set[tuple], *, holder_key, aud: str, nonce: str, iat: int | None = None) -> str:
    """Build SD-JWT+KB revealing only the disclosures for the requested paths (and their parents)."""
    parts = sd_jwt.split("~")
    paths = disclosure_paths(sd_jwt)
    wanted = {p[:i] for p in disclose for i in range(1, len(p) + 1)}
    chosen = [d for d in parts[1:] if d and paths.get(d) in wanted]
    base = parts[0] + "~" + "".join(d + "~" for d in chosen)
    kb = jws_sign({"iat": iat or clock.ts(), "aud": aud, "nonce": nonce, "sd_hash": b64u(sha256(base.encode("ascii")))},
                  holder_key, {"typ": "kb+jwt"})
    return base + kb


def _resolve(obj, by_digest: dict, used: set):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k == "_sd":
                continue
            out[k] = _resolve(v, by_digest, used)
        for dg in obj.get("_sd", []):
            if dg in by_digest:
                if dg in used:
                    raise VerificationError("bad_disclosure: digest referenced twice")
                used.add(dg)
                arr = decode_disclosure(by_digest[dg])
                if len(arr) != 3:
                    raise VerificationError("bad_disclosure: object property disclosure needs 3 elements")
                _, name, value = arr
                if name in ("_sd", "...") or name in out:
                    raise VerificationError(f"bad_disclosure: illegal or duplicate claim name {name!r}")
                out[name] = _resolve(value, by_digest, used)
        return out
    if isinstance(obj, list):
        res = []
        for item in obj:
            if isinstance(item, dict) and set(item) == {"..."}:
                dg = item["..."]
                if dg in by_digest:
                    if dg in used:
                        raise VerificationError("bad_disclosure: digest referenced twice")
                    used.add(dg)
                    res.append(_resolve(decode_disclosure(by_digest[dg])[-1], by_digest, used))
                continue
            res.append(_resolve(item, by_digest, used))
        return res
    return obj


def verify(presentation: str, *, anchors: list[x509.Certificate], aud: str | None, nonce: str | None,
           require_kb: bool = True, status_check=None, crls=None, max_kb_age_s: int = 300) -> dict:
    """Verifier side. Returns {"claims", "issuer_cert", "payload", "disclosed"} or raises VerificationError."""
    parts = presentation.split("~")
    if len(parts) < 2:
        raise VerificationError("malformed_sd_jwt: no '~' separator")
    jwt, discs, kb = parts[0], parts[1:-1], parts[-1]
    header, _, _, _ = jws_parse(jwt)
    if header.get("typ") != SD_TYP:
        raise VerificationError(f"bad_typ: issuer JWT typ {header.get('typ')!r} != {SD_TYP}")
    chain = [x509.load_der_x509_certificate(base64.b64decode(c)) for c in header.get("x5c", [])]
    now_dt = clock.now()
    validate_chain(chain, anchors, now_dt, crls)
    _, payload = jws_verify(jwt, chain[0].public_key())
    now = clock.ts(now_dt)
    if payload.get("_sd_alg", "sha-256") != "sha-256":
        raise VerificationError("bad_sd_alg: only sha-256 supported")
    if payload.get("exp", now + 1) < now or payload.get("nbf", now) > now:
        raise VerificationError("expired_credential: outside nbf/exp")
    by_digest = {}
    for d in discs:
        dg = digest(d)
        if dg in by_digest:
            raise VerificationError("bad_disclosure: same disclosure sent twice")
        by_digest[dg] = d
    used: set = set()
    claims = _resolve(payload, by_digest, used)
    if used != set(by_digest):
        raise VerificationError("bad_disclosure: a disclosure does not match any digest in the signed payload (tampered?)")
    claims.pop("_sd_alg", None)
    if require_kb:
        if not kb:
            raise VerificationError("missing_kb: holder binding required but no KB-JWT present")
        try:
            kb_header, kb_payload = jws_verify(kb, jwk_to_pub(payload["cnf"]["jwk"]))
        except VerificationError as exc:
            raise VerificationError("bad_holder_binding: KB-JWT not signed by the key in cnf (wrong holder key)") from exc
        if kb_header.get("typ") != "kb+jwt":
            raise VerificationError("bad_kb: typ must be kb+jwt")
        if kb_payload.get("aud") != aud:
            raise VerificationError(f"bad_kb_aud: {kb_payload.get('aud')!r} != {aud!r}")
        if kb_payload.get("nonce") != nonce:
            raise VerificationError("bad_kb_nonce: nonce does not match this transaction (replay?)")
        if abs(now - kb_payload.get("iat", 0)) > max_kb_age_s:
            raise VerificationError("stale_kb: KB-JWT iat outside the accepted window")
        base = presentation[: len(presentation) - len(kb)]
        if kb_payload.get("sd_hash") != b64u(sha256(base.encode("ascii"))):
            raise VerificationError("bad_kb_sd_hash: KB-JWT not bound to this exact presentation")
    if status_check and "status" in payload:
        status_check(payload["status"])
    return {"claims": claims, "issuer_cert": chain[0], "payload": payload, "disclosed": len(discs)}

