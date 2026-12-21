"""ISO/IEC 18013-5 mdoc data model in CBOR/COSE: IssuerSigned, MSO, DeviceResponse, DeviceAuth.

  IssuerSignedItemBytes = #6.24(bstr .cbor {digestID, random, elementIdentifier, elementValue})
  MSO.valueDigests[ns][digestID] = SHA-256(IssuerSignedItemBytes)
  issuerAuth = COSE_Sign1(payload = #6.24(bstr .cbor MSO)), x5chain in unprotected header 33
  deviceSignature = COSE_Sign1 (detached) over DeviceAuthenticationBytes =
      #6.24(bstr .cbor ["DeviceAuthentication", SessionTranscript, DocType, DeviceNameSpacesBytes])
For OpenID4VP the SessionTranscript is [null, null, OpenID4VPHandover] (OpenID4VP 1.0 Appendix B.2.6).
"""
import os
import random
from datetime import timedelta

import cbor2
from cbor2 import CBORTag
from cryptography import x509

from . import clock
from .b64 import sha256
from .cose import HDR_X5CHAIN, cose_key, cose_key_to_pub, sign1, verify1
from .errors import VerificationError
from .pki import validate_chain


def tag24(obj) -> CBORTag:
    return CBORTag(24, cbor2.dumps(obj))


def tdate(dt) -> CBORTag:
    return CBORTag(0, dt.strftime("%Y-%m-%dT%H:%M:%SZ"))


def full_date(s: str) -> CBORTag:
    return CBORTag(1004, s)


def issue(doctype: str, namespaces: dict, *, issuer, chain_der: list[bytes], device_pub, validity_days: int = 90,
          status: dict | None = None, rng: random.Random | None = None) -> dict:
    items_out, digests = {}, {}
    did = 0
    for ns, elements in namespaces.items():
        items_out[ns], digests[ns] = [], {}
        for name, value in elements.items():
            item = {"digestID": did, "random": rng.randbytes(16) if rng else os.urandom(16),
                    "elementIdentifier": name, "elementValue": value}
            t = tag24(item)
            items_out[ns].append(t)
            digests[ns][did] = sha256(cbor2.dumps(t))
            did += 1
    now = clock.now()
    mso = {"version": "1.0", "digestAlgorithm": "SHA-256", "valueDigests": digests,
           "deviceKeyInfo": {"deviceKey": cose_key(device_pub)}, "docType": doctype,
           "validityInfo": {"signed": tdate(now), "validFrom": tdate(now), "validUntil": tdate(now + timedelta(days=validity_days))}}
    if status:
        mso["status"] = {"status_list": status}
    x5 = chain_der[0] if len(chain_der) == 1 else chain_der
    issuer_auth = sign1(cbor2.dumps(tag24(mso)), issuer, unprotected={HDR_X5CHAIN: x5})
    return {"nameSpaces": items_out, "issuerAuth": issuer_auth}


def session_transcript_oid4vp(client_id: str, nonce: str, jwk_thumbprint: bytes | None, response_uri: str) -> list:
    info = cbor2.dumps([client_id, nonce, jwk_thumbprint, response_uri])
    return [None, None, ["OpenID4VPHandover", sha256(info)]]


def _device_auth_bytes(transcript, doctype: str, device_ns_bytes: CBORTag) -> bytes:
    return cbor2.dumps(tag24(["DeviceAuthentication", transcript, doctype, device_ns_bytes]))


def present(issuer_signed: dict, doctype: str, requested: dict[str, list[str]], *, device_key, transcript) -> bytes:
    ns_out = {}
    for ns, items in issuer_signed["nameSpaces"].items():
        keep = [t for t in items if cbor2.loads(t.value)["elementIdentifier"] in requested.get(ns, [])]
        if keep:
            ns_out[ns] = keep
    device_ns = tag24({})
    sig = sign1(None, device_key, detached=_device_auth_bytes(transcript, doctype, device_ns))
    doc = {"docType": doctype, "issuerSigned": {"nameSpaces": ns_out, "issuerAuth": issuer_signed["issuerAuth"]},
           "deviceSigned": {"nameSpaces": device_ns, "deviceAuth": {"deviceSignature": sig}}}
    return cbor2.dumps({"version": "1.0", "documents": [doc], "status": 0})


def _parse_tdate(t) -> int:
    from datetime import datetime
    v = t.value if isinstance(t, CBORTag) else t
    if isinstance(v, str):
        return int(datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp())
    return int(v.timestamp())


def verify(device_response: bytes, *, anchors: list[x509.Certificate], transcript, expected_doctype: str,
           status_check=None, crls=None) -> dict:
    resp = cbor2.loads(device_response)
    docs = resp.get("documents") or []
    if len(docs) != 1:
        raise VerificationError("malformed_mdoc: expected exactly one document")
    doc = docs[0]
    if doc.get("docType") != expected_doctype:
        raise VerificationError("bad_doctype: unexpected docType")
    issuer_auth = doc["issuerSigned"]["issuerAuth"]
    x5 = issuer_auth[1].get(HDR_X5CHAIN)
    chain_der = [x5] if isinstance(x5, bytes) else list(x5 or [])
    chain = [x509.load_der_x509_certificate(d) for d in chain_der]
    now_dt = clock.now()
    validate_chain(chain, anchors, now_dt, crls)
    mso_tag = cbor2.loads(verify1(issuer_auth, chain[0].public_key()))
    if not isinstance(mso_tag, CBORTag) or mso_tag.tag != 24:
        raise VerificationError("malformed_mdoc: MSO must be tag-24 wrapped")
    mso = cbor2.loads(mso_tag.value)
    if mso.get("docType") != doc["docType"] or mso.get("digestAlgorithm") != "SHA-256":
        raise VerificationError("bad_mso: docType/digestAlgorithm mismatch")
    now = clock.ts(now_dt)
    vi = mso["validityInfo"]
    if not (_parse_tdate(vi["validFrom"]) <= now <= _parse_tdate(vi["validUntil"])):
        raise VerificationError("expired_credential: outside MSO validityInfo")
    out: dict = {}
    for ns, items in doc["issuerSigned"].get("nameSpaces", {}).items():
        out[ns] = {}
        for t in items:
            item = cbor2.loads(t.value)
            expected = mso["valueDigests"].get(ns, {}).get(item["digestID"])
            if expected is None or expected != sha256(cbor2.dumps(t)):
                raise VerificationError(f"bad_digest: element {item.get('elementIdentifier')!r} does not match the MSO (tampered?)")
            if item["elementIdentifier"] in out[ns]:
                raise VerificationError("bad_mdoc: duplicate element")
            v = item["elementValue"]
            out[ns][item["elementIdentifier"]] = v.value if isinstance(v, CBORTag) else v
    dev = doc["deviceSigned"]
    sig = dev["deviceAuth"].get("deviceSignature")
    if sig is None:
        raise VerificationError("missing_device_auth: deviceSignature required")
    device_pub = cose_key_to_pub(mso["deviceKeyInfo"]["deviceKey"])
    try:
        verify1(sig, device_pub, detached=_device_auth_bytes(transcript, doc["docType"], dev["nameSpaces"]))
    except VerificationError as exc:
        raise VerificationError("bad_device_auth: DeviceAuth does not verify for this session transcript (wrong device key or replay)") from exc
    if status_check and "status" in mso:
        status_check(mso["status"])
    return {"claims": out, "issuer_cert": chain[0], "mso": mso}
