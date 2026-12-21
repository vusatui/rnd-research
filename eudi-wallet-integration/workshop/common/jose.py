"""Minimal compact JWS (ES256 only) and JWE (ECDH-ES + A128GCM/A256GCM) for the labs.

Only what OpenID4VP + HAIP need: signed request objects, SD-JWT issuer JWTs, KB-JWTs, status list
tokens, and encrypted direct_post.jwt responses (RFC 7516/7518). Rejects every other alg on purpose.
"""
import json
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from .b64 import b64u, b64u_dec, jdump
from .errors import VerificationError
from .keys import jwk_to_pub, pub_jwk, sign_raw, verify_raw


def jws_sign(payload, priv, header: dict) -> str:
    hdr = {"alg": "ES256", **header}
    body = payload if isinstance(payload, (bytes, bytearray)) else jdump(payload)
    signing_input = b64u(jdump(hdr)) + "." + b64u(bytes(body))
    return signing_input + "." + b64u(sign_raw(priv, signing_input.encode("ascii")))


def jws_parse(token: str):
    """Split a compact JWS without verifying. Returns (header, payload_dict, signing_input, sig)."""
    parts = token.split(".")
    if len(parts) != 3:
        raise VerificationError("malformed_jws: expected 3 parts")
    header = json.loads(b64u_dec(parts[0]))
    payload = json.loads(b64u_dec(parts[1]))
    return header, payload, (parts[0] + "." + parts[1]).encode("ascii"), b64u_dec(parts[2])


def jws_verify(token: str, pub):
    header, payload, signing_input, sig = jws_parse(token)
    if header.get("alg") != "ES256":
        raise VerificationError(f"bad_alg: {header.get('alg')!r} is not ES256")
    if not verify_raw(pub, signing_input, sig):
        raise VerificationError("bad_signature: JWS signature does not verify")
    return header, payload


# ---------------------------------------------------------------- JWE (ECDH-ES, direct key agreement)

def _concat_kdf(z: bytes, enc: str, key_bits: int, apu: bytes = b"", apv: bytes = b"") -> bytes:
    """RFC 7518 section 4.6.2 Concat KDF with SHA-256."""
    def lp(b: bytes) -> bytes:
        return len(b).to_bytes(4, "big") + b
    other = lp(enc.encode()) + lp(apu) + lp(apv) + key_bits.to_bytes(4, "big")
    out, counter = b"", 1
    while len(out) * 8 < key_bits:
        h = hashes.Hash(hashes.SHA256())
        h.update(counter.to_bytes(4, "big") + z + other)
        out += h.finalize()
        counter += 1
    return out[: key_bits // 8]


_ENC_BITS = {"A128GCM": 128, "A256GCM": 256}


def jwe_encrypt(plaintext: bytes, recipient_jwk: dict, enc: str = "A128GCM") -> str:
    if enc not in _ENC_BITS:
        raise ValueError("unsupported enc")
    eph = ec.generate_private_key(ec.SECP256R1())
    z = eph.exchange(ec.ECDH(), jwk_to_pub(recipient_jwk))
    hdr = {"alg": "ECDH-ES", "enc": enc, "epk": pub_jwk(eph.public_key())}
    if "kid" in recipient_jwk:
        hdr["kid"] = recipient_jwk["kid"]
    protected = b64u(jdump(hdr))
    cek = _concat_kdf(z, enc, _ENC_BITS[enc])
    iv = os.urandom(12)
    ct = AESGCM(cek).encrypt(iv, plaintext, protected.encode("ascii"))
    return ".".join([protected, "", b64u(iv), b64u(ct[:-16]), b64u(ct[-16:])])


def jwe_header(token: str) -> dict:
    return json.loads(b64u_dec(token.split(".")[0]))


def jwe_decrypt(token: str, priv) -> bytes:
    parts = token.split(".")
    if len(parts) != 5 or parts[1] != "":
        raise VerificationError("malformed_jwe: expected ECDH-ES direct compact JWE")
    hdr = json.loads(b64u_dec(parts[0]))
    if hdr.get("alg") != "ECDH-ES" or hdr.get("enc") not in _ENC_BITS:
        raise VerificationError("bad_alg: unsupported JWE alg/enc")
    z = priv.exchange(ec.ECDH(), jwk_to_pub(hdr["epk"]))
    cek = _concat_kdf(z, hdr["enc"], _ENC_BITS[hdr["enc"]])
    try:
        return AESGCM(cek).decrypt(b64u_dec(parts[2]), b64u_dec(parts[3]) + b64u_dec(parts[4]), parts[0].encode("ascii"))
    except Exception as exc:  # cryptography raises InvalidTag
        raise VerificationError("bad_jwe: decryption failed") from exc
