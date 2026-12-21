"""Lab 2 - ISO/IEC 18013-5 mdoc: the same PID in CBOR/COSE, selective disclosure by digests, DeviceAuth.

Run: python ex2_mdoc_cbor/mdoc_lab.py [--save]
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cbor2  # noqa: E402

from common import ecosystem, mdoc, pid, sdjwt  # noqa: E402
from common.keys import jwk_thumbprint, new_key, pub_jwk  # noqa: E402
from common.report import Report, bench, expect_reject  # noqa: E402

CLIENT_ID = "x509_hash:demo-verifier"
RESPONSE_URI = "https://verifier.demo-bank.example/oid4vp/response"
NONCE = "n-0S6_WzA2Mj"


def main():
    rep = Report("ex2_mdoc_cbor")
    eco = ecosystem.build()
    anchors = eco.anchors("pid_providers")
    enc_jwk = pub_jwk(new_key().public_key())
    transcript = mdoc.session_transcript_oid4vp(CLIENT_ID, NONCE, jwk_thumbprint(enc_jwk), RESPONSE_URI)

    rep.h("1. Issue the PID as mdoc (doctype eu.europa.ec.eudi.pid.1)")
    issuer_signed = pid.issue_mdoc(eco, rng=random.Random(1))
    mso = cbor2.loads(cbor2.loads(issuer_signed["issuerAuth"][2]).value)
    n_items = sum(len(v) for v in issuer_signed["nameSpaces"].values())
    rep.ok("IssuerSignedItems", f"{n_items} elements, each tag-24 wrapped with a 16-byte random salt")
    rep.ok("MSO", f"version {mso['version']}, {mso['digestAlgorithm']}, {len(mso['valueDigests'][pid.NS])} value digests, "
                  f"deviceKey EC2/P-256, validUntil {mso['validityInfo']['validUntil']}")
    rep.ok("issuerAuth", "COSE_Sign1, alg ES256 (-7), x5chain (label 33) = PID Provider certificate")
    size_cred = len(cbor2.dumps(issuer_signed))
    rep.ok("credential size (CBOR)", f"{size_cred} bytes")
    rep.put("credential_bytes", size_cred)

    rep.h("2. Present 2 elements with DeviceAuth bound to the OpenID4VP session transcript")
    req2 = {pid.NS: ["given_name", "family_name"]}
    dr = mdoc.present(issuer_signed, pid.DOCTYPE, req2, device_key=eco.holder_key, transcript=transcript)
    res = mdoc.verify(dr, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE)
    rep.ok("verifier sees", res["claims"][pid.NS])
    rep.ok("DeviceResponse size", f"{len(dr)} bytes (base64url in vp_token: {len(sdjwt.b64u(dr))} chars)")
    rep.put("presentation_2_claims_bytes", len(dr))
    full = mdoc.present(issuer_signed, pid.DOCTYPE, {pid.NS: [el for _, el in pid.CANON.values()]}, device_key=eco.holder_key, transcript=transcript)
    rep.ok("full KYC DeviceResponse size", f"{len(full)} bytes")
    rep.put("presentation_all_claims_bytes", len(full))

    rep.h("3. Same claims, two formats: size on the wire (bytes)")
    cred_sd = pid.issue_sd_jwt(eco, rng=random.Random(1))
    rows = []
    for label, canon in [("2 claims (login)", ["given_name", "family_name"]),
                         ("7 claims (KYC)", ["family_name", "given_name", "birth_date", "birth_place", "nationality", "resident_address", "issuing_country"]),
                         ("all 11 claims", list(pid.CANON))]:
        sd = sdjwt.present(cred_sd, {pid.CANON[c][0] for c in canon}, holder_key=eco.holder_key, aud=CLIENT_ID, nonce=NONCE)
        md = mdoc.present(issuer_signed, pid.DOCTYPE, {pid.NS: [pid.CANON[c][1] for c in canon]}, device_key=eco.holder_key, transcript=transcript)
        rows.append({"subset": label, "sd_jwt_vc": len(sd), "mdoc_cbor": len(md), "mdoc_b64url": len(sdjwt.b64u(md))})
    rep.p("  | subset | SD-JWT VC + KB | mdoc DeviceResponse (CBOR) | mdoc as base64url |")
    rep.p("  |---|---|---|---|")
    for r in rows:
        rep.p(f"  | {r['subset']} | {r['sd_jwt_vc']} | {r['mdoc_cbor']} | {r['mdoc_b64url']} |")
    rep.put("size_comparison", rows)

    rep.h("4. Attacks the verifier must reject")
    doc = cbor2.loads(dr)
    items = doc["documents"][0]["issuerSigned"]["nameSpaces"][pid.NS]
    for i, t in enumerate(items):
        it = cbor2.loads(t.value)
        if it["elementIdentifier"] == "family_name":
            it["elementValue"] = "Musterfrau"
            items[i] = mdoc.tag24(it)
    tampered = cbor2.dumps(doc)
    expect_reject(rep, "element value changed after issuance", lambda: mdoc.verify(tampered, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE), "bad_digest")
    other = mdoc.session_transcript_oid4vp(CLIENT_ID, "another-nonce", jwk_thumbprint(enc_jwk), RESPONSE_URI)
    expect_reject(rep, "DeviceResponse replayed into another session", lambda: mdoc.verify(dr, anchors=anchors, transcript=other, expected_doctype=pid.DOCTYPE), "bad_device_auth")
    stolen = mdoc.present(issuer_signed, pid.DOCTYPE, req2, device_key=eco.attacker_key, transcript=transcript)
    expect_reject(rep, "DeviceAuth signed by another key (cloned credential)", lambda: mdoc.verify(stolen, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE), "bad_device_auth")
    rogue = pid.issue_mdoc(eco, issuer=eco.rogue_issuer)
    rdr = mdoc.present(rogue, pid.DOCTYPE, req2, device_key=eco.holder_key, transcript=transcript)
    expect_reject(rep, "mdoc from an issuer not on the trusted list", lambda: mdoc.verify(rdr, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE), "untrusted_issuer")

    rep.h("5. Timing on this machine (median of 200)")
    t = {"issue": bench(lambda: pid.issue_mdoc(eco)),
         "present_2_claims": bench(lambda: mdoc.present(issuer_signed, pid.DOCTYPE, req2, device_key=eco.holder_key, transcript=transcript)),
         "verify_2_claims": bench(lambda: mdoc.verify(dr, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE)),
         "verify_all_claims": bench(lambda: mdoc.verify(full, anchors=anchors, transcript=transcript, expected_doctype=pid.DOCTYPE))}
    for k, v in t.items():
        rep.ok(k, f"median {v['median_ms']} ms, p95 {v['p95_ms']} ms")
    rep.put("timing", t)
    rep.finish()


if __name__ == "__main__":
    main()
