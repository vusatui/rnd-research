"""IETF Token Status List (draft-ietf-oauth-status-list): bit packing, zlib, JWT form, and a resolver.

Each Referenced Token carries {"status": {"status_list": {"idx": n, "uri": "..."}}}. The verifier fetches the whole
(compressed) list from uri, so the Status Issuer cannot see which credential is being checked ("herd privacy").
Values: 0x00 VALID, 0x01 INVALID (revoked), 0x02 SUSPENDED.
"""
import base64
import zlib

from cryptography import x509

from . import clock
from .b64 import b64u, b64u_dec
from .errors import VerificationError
from .jose import jws_parse, jws_sign, jws_verify
from .pki import validate_chain

VALID, INVALID, SUSPENDED = 0, 1, 2
NAMES = {0: "VALID", 1: "INVALID", 2: "SUSPENDED", 3: "APPLICATION_SPECIFIC"}


def pack(statuses: list[int], bits: int) -> bytes:
    if bits not in (1, 2, 4, 8):
        raise ValueError("bits must be 1, 2, 4 or 8")
    per = 8 // bits
    out = bytearray((len(statuses) + per - 1) // per)
    for i, s in enumerate(statuses):
        if s >= (1 << bits):
            raise ValueError("status does not fit")
        out[i // per] |= s << ((i % per) * bits)  # index 0 sits in the least significant bits of byte 0
    return bytes(out)


def get(raw: bytes, idx: int, bits: int) -> int:
    per = 8 // bits
    if idx // per >= len(raw):
        raise VerificationError("status_index_out_of_range")
    return (raw[idx // per] >> ((idx % per) * bits)) & ((1 << bits) - 1)


def encode_lst(statuses: list[int], bits: int) -> str:
    return b64u(zlib.compress(pack(statuses, bits), 9))


def decode_lst(lst: str) -> bytes:
    return zlib.decompress(b64u_dec(lst))


def make_token(uri: str, statuses: list[int], bits: int, *, issuer, chain_der: list[bytes], ttl: int = 43200) -> str:
    now = clock.ts()
    payload = {"sub": uri, "iat": now, "exp": now + 86400, "ttl": ttl, "status_list": {"bits": bits, "lst": encode_lst(statuses, bits)}}
    return jws_sign(payload, issuer, {"typ": "statuslist+jwt", "x5c": [base64.b64encode(d).decode() for d in chain_der]})


class Resolver:
    """Offline stand-in for 'HTTP GET uri'. Verifies the status list token and caches it for ttl."""

    def __init__(self, anchors: list[x509.Certificate]):
        self.anchors = anchors
        self.published: dict[str, str] = {}
        self.cache: dict[str, tuple[int, bytes, int]] = {}
        self.fetches = 0

    def publish(self, uri: str, token: str):
        self.published[uri] = token
        self.cache.pop(uri, None)

    def _load(self, uri: str):
        now = clock.ts()
        hit = self.cache.get(uri)
        if hit and hit[0] > now:
            return hit[1], hit[2]
        if uri not in self.published:
            raise VerificationError(f"status_unavailable: cannot fetch {uri}")
        self.fetches += 1
        token = self.published[uri]
        header, _, _, _ = jws_parse(token)
        if header.get("typ") != "statuslist+jwt":
            raise VerificationError("bad_status_token: typ")
        chain = [x509.load_der_x509_certificate(base64.b64decode(c)) for c in header.get("x5c", [])]
        validate_chain(chain, self.anchors, clock.now())
        _, payload = jws_verify(token, chain[0].public_key())
        if payload.get("sub") != uri:
            raise VerificationError("bad_status_token: sub does not match the referenced uri")
        if payload.get("exp", now + 1) < now:
            raise VerificationError("bad_status_token: expired")
        raw = decode_lst(payload["status_list"]["lst"])
        bits = payload["status_list"]["bits"]
        self.cache[uri] = (now + int(payload.get("ttl", 0)), raw, bits)
        return raw, bits

    def status_of(self, ref: dict) -> int:
        sl = ref.get("status_list", ref)
        raw, bits = self._load(sl["uri"])
        return get(raw, sl["idx"], bits)

    def check(self, ref: dict):
        """Raise unless the referenced token is VALID. Use as status_check= in sdjwt/mdoc verify."""
        value = self.status_of(ref)
        if value != VALID:
            raise VerificationError(f"revoked_credential: status is {NAMES.get(value, value)}")
