import base64
import hashlib
import json


def b64u(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def b64u_dec(text: str) -> bytes:
    pad = "=" * (-len(text) % 4)
    return base64.urlsafe_b64decode(text + pad)


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def jdump(obj) -> bytes:
    """Compact JSON, UTF-8. JWS/SD-JWT need no canonicalisation: hashes cover the encoded bytes."""
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
