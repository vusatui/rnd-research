"""Lab 1 - SD-JWT VC: issue a PID, disclose selectively, bind to the holder key, verify, and break it.

Run: python ex1_sd_jwt_vc/sd_jwt_vc.py [--save]
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import ecosystem, pid, sdjwt  # noqa: E402
from common.b64 import b64u_dec  # noqa: E402
from common.jose import jws_parse  # noqa: E402
from common.report import Report, bench, expect_reject  # noqa: E402

AUD = "x509_hash:demo-verifier"
NONCE = "n-0S6_WzA2Mj"


def main():
    rep = Report("ex1_sd_jwt_vc")
    eco = ecosystem.build()
    anchors = eco.anchors("pid_providers")

    rep.h("1. RFC 9901 test vector: disclosure digest")
    d = "WyJfMjZiYzRMVC1hYzZxMktJNmNCVzVlcyIsICJmYW1pbHlfbmFtZSIsICJNw7ZiaXVzIl0"
    got = sdjwt.digest(d)
    assert got == "X9yH0Ajrdm1Oij4tWso9UzzKJvPoDxwmuEcO3XAdRC0", got
    rep.ok("decoded disclosure", b64u_dec(d).decode())
    rep.ok("SHA-256 digest matches RFC 9901 section 4.2.3", got)

    rep.h("2. Issue a PID as SD-JWT VC (ES256, x5c, cnf.jwk, status list reference)")
    cred = pid.issue_sd_jwt(eco, rng=random.Random(1))
    jwt, *discs = cred.split("~")
    discs = [x for x in discs if x]
    header, payload, _, _ = jws_parse(jwt)
    shown = {k: (v if k != "_sd" else f"[{len(v)} digests]") for k, v in payload.items() if k != "cnf"}
    rep.p("  header :", json.dumps({k: (v if k != "x5c" else ["<issuer cert DER>"]) for k, v in header.items()}))
    rep.p("  payload:", json.dumps(shown))
    n_top = len(payload["_sd"])
    rep.ok("selectively disclosable claims", f"{len(discs)} disclosures; top-level _sd has {n_top} digests incl. 3 decoys")
    rep.ok("credential size", f"{len(cred)} bytes (issuer JWT {len(jwt)} + disclosures {len(cred) - len(jwt)})")
    rep.put("credential_bytes", len(cred))
    rep.put("disclosures", len(discs))

    rep.h("3. Holder presents only what a login needs, bound to this verifier and nonce (KB-JWT)")
    want = {("given_name",), ("family_name",)}
    pres = sdjwt.present(cred, want, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    rep.ok("presentation size", f"{len(pres)} bytes with {pres.count('~') - 1} disclosures + KB-JWT")
    rep.put("presentation_2_claims_bytes", len(pres))
    res = sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE)
    visible = {k: v for k, v in res["claims"].items() if k not in ("iss", "iat", "nbf", "exp", "vct", "cnf", "status") and v != {}}
    rep.ok("verifier sees", json.dumps(visible))
    rep.ok("issuer chain", res["issuer_cert"].subject.rfc4514_string())

    full = sdjwt.present(cred, pid.sd_paths(), holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    rep.ok("full KYC presentation size", f"{len(full)} bytes")
    rep.put("presentation_all_claims_bytes", len(full))

    rep.h("4. Attacks the verifier must reject")
    # (a) change a disclosed value: the digest no longer matches the signed _sd array
    parts = pres.split("~")
    for i, x in enumerate(parts[1:-1], 1):
        arr = sdjwt.decode_disclosure(x)
        if arr[1] == "family_name":
            parts[i] = sdjwt.make_disclosure(arr[0], "family_name", "Musterfrau")
    tampered = "~".join(parts)
    expect_reject(rep, "tampered disclosure (family_name changed)", lambda: sdjwt.verify(tampered, anchors=anchors, aud=AUD, nonce=NONCE), "bad_disclosure")
    # (b) someone else replays the credential and signs the KB-JWT with their own key
    stolen = sdjwt.present(cred, want, holder_key=eco.attacker_key, aud=AUD, nonce=NONCE)
    expect_reject(rep, "KB-JWT signed by another key (stolen credential)", lambda: sdjwt.verify(stolen, anchors=anchors, aud=AUD, nonce=NONCE), "bad_holder_binding")
    # (c) holder binding stripped
    no_kb = pres[: pres.rfind("~") + 1]
    expect_reject(rep, "KB-JWT stripped", lambda: sdjwt.verify(no_kb, anchors=anchors, aud=AUD, nonce=NONCE), "missing_kb")
    # (d) presentation made for another verifier / another session
    expect_reject(rep, "presentation replayed to another verifier (aud)", lambda: sdjwt.verify(pres, anchors=anchors, aud="x509_hash:other", nonce=NONCE), "bad_kb_aud")
    expect_reject(rep, "presentation replayed in a new session (nonce)", lambda: sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce="fresh-nonce"), "bad_kb_nonce")
    # (e) disclosure smuggled in after the KB-JWT was made
    extra = [x for x in discs if sdjwt.decode_disclosure(x)[1] == "birthdate"][0]
    kb = pres[pres.rfind("~") + 1:]
    smuggled = pres[: pres.rfind("~") + 1] + extra + "~" + kb
    expect_reject(rep, "extra disclosure appended after KB-JWT (sd_hash)", lambda: sdjwt.verify(smuggled, anchors=anchors, aud=AUD, nonce=NONCE), "bad_kb_sd_hash")
    # (f) issuer not on the trusted list
    rogue = pid.issue_sd_jwt(eco, issuer=eco.rogue_issuer)
    rp = sdjwt.present(rogue, want, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    expect_reject(rep, "credential from an issuer not on the trusted list", lambda: sdjwt.verify(rp, anchors=anchors, aud=AUD, nonce=NONCE), "untrusted_issuer")

    rep.h("5. Timing on this machine (median of 200, ES256 via the cryptography package)")
    t = {"issue": bench(lambda: pid.issue_sd_jwt(eco)),
         "present_2_claims": bench(lambda: sdjwt.present(cred, want, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)),
         "verify_2_claims": bench(lambda: sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE)),
         "verify_all_claims": bench(lambda: sdjwt.verify(full, anchors=anchors, aud=AUD, nonce=NONCE))}
    for k, v in t.items():
        rep.ok(k, f"median {v['median_ms']} ms, p95 {v['p95_ms']} ms")
    rep.put("timing", t)
    rep.finish()


if __name__ == "__main__":
    main()
