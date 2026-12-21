"""COSE_Sign1 (RFC 9052) with ES256 and COSE_Key, as used by ISO/IEC 18013-5 mdoc."""
import cbor2
from cryptography.hazmat.primitives.asymmetric import ec

from .errors import VerificationError
from .keys import sign_raw, verify_raw

ALG_ES256 = -7
HDR_ALG = 1
HDR_X5CHAIN = 33


def cose_key(pub: ec.EllipticCurvePublicKey) -> dict:
    n = pub.public_numbers()
    return {1: 2, -1: 1, -2: n.x.to_bytes(32, "big"), -3: n.y.to_bytes(32, "big")}  # kty EC2, crv P-256


def cose_key_to_pub(key: dict) -> ec.EllipticCurvePublicKey:
    if key.get(1) != 2 or key.get(-1) != 1:
        raise VerificationError("bad_device_key: only EC2 P-256 COSE keys are supported")
    return ec.EllipticCurvePublicNumbers(int.from_bytes(key[-2], "big"), int.from_bytes(key[-3], "big"), ec.SECP256R1()).public_key()


def _tbs(protected_bstr: bytes, payload: bytes, external_aad: bytes = b"") -> bytes:
    return cbor2.dumps(["Signature1", protected_bstr, external_aad, payload])


def sign1(payload: bytes | None, priv, unprotected: dict | None = None, detached: bytes | None = None) -> list:
    """Return an untagged COSE_Sign1 array. If detached is given, the payload field is nil."""
    protected = cbor2.dumps({HDR_ALG: ALG_ES256})
    content = detached if detached is not None else payload
    sig = sign_raw(priv, _tbs(protected, content))
    return [protected, unprotected or {}, None if detached is not None else payload, sig]


def verify1(msg: list, pub, detached: bytes | None = None) -> bytes:
    if not isinstance(msg, list) or len(msg) != 4:
        raise VerificationError("malformed_cose: COSE_Sign1 must be a 4-element array")
    protected, _unprot, payload, sig = msg
    if cbor2.loads(protected).get(HDR_ALG) != ALG_ES256:
        raise VerificationError("bad_alg: COSE alg is not ES256")
    content = detached if detached is not None else payload
    if content is None:
        raise VerificationError("malformed_cose: no payload")
    if not verify_raw(pub, _tbs(protected, content), sig):
        raise VerificationError("bad_signature: COSE_Sign1 signature does not verify")
    return content
