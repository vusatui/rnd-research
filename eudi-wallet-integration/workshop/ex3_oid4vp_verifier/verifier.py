"""Lab 3 - OpenID4VP 1.0 verifier: signed request, DCQL, encrypted direct_post.jwt, nonce/state, replay.

Run: python ex3_oid4vp_verifier/verifier.py [--save]
"""
import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import dcql, ecosystem, oid4vp, pid, policy  # noqa: E402
from common.jose import jwe_decrypt, jwe_encrypt, jws_parse  # noqa: E402
from common.keys import derive_key  # noqa: E402
from common.pki import make_cert  # noqa: E402
from common.report import Report, bench, expect_reject  # noqa: E402


def setup(eco):
    wallet = oid4vp.Wallet(eco, eco.holder_key)
    wallet.add_sd_jwt(pid.issue_sd_jwt(eco))
    wallet.add_mdoc(pid.issue_mdoc(eco))
    return wallet


def main():
    rep = Report("ex3_oid4vp_verifier")
    eco = ecosystem.build()
    wallet = setup(eco)
    verifier = oid4vp.Verifier(eco)
    login_claims = policy.registered_claims("login")
    rc_login = oid4vp.issue_registration_cert(eco, "login", login_claims, description="Sign in to online banking")

    rep.h("1. The verifier builds a signed request (JAR) with a DCQL query")
    query = dcql.pid_query(login_claims)
    jar, state = verifier.create_request(query, rc_login, "login")
    hdr, ro, _, _ = jws_parse(jar)
    rep.ok("JAR header", json.dumps({"alg": hdr["alg"], "typ": hdr["typ"], "x5c": f"[{len(hdr['x5c'])} cert, trust anchor excluded]"}))
    rep.ok("client_id", ro["client_id"])
    rep.ok("response_mode", ro["response_mode"] + " (response encrypted to an ephemeral P-256 key, ECDH-ES + A128GCM)")
    rep.p("  dcql_query:", json.dumps(ro["dcql_query"])[:400] + " ...")
    rep.ok("JAR size", f"{len(jar)} bytes (in a cross-device flow the QR carries only client_id + request_uri)")
    rep.put("jar_bytes", len(jar))

    rep.h("2. The wallet authenticates the verifier before showing anything to the user")
    info = wallet.authenticate_request(jar)
    rep.ok("relying party", info["rp"])
    rep.ok("registered intended use", info["intended_use"])
    rep.ok("asked for", ", ".join(info["asked"]))

    rep.h("3. Full round trip, once per format")
    sizes = {}
    for prefer in ("pid_sd_jwt", "pid_mdoc"):
        jar, state = verifier.create_request(query, rc_login, "login")
        uri, jwe = wallet.respond(jar, prefer=prefer)
        result = verifier.handle_response(jwe)
        cred = result["credentials"][prefer]
        rep.ok(f"{prefer}: verified", json.dumps(cred["claims"]))
        rep.ok(f"{prefer}: encrypted response", f"{len(jwe)} bytes POSTed to {uri}")
        sizes[prefer] = len(jwe)
    rep.put("response_jwe_bytes", sizes)

    rep.h("4. Attacks and mistakes that must fail")
    jar, state = verifier.create_request(query, rc_login, "login")
    _, jwe = wallet.respond(jar)
    verifier.handle_response(jwe)
    expect_reject(rep, "same encrypted response posted twice", lambda: verifier.handle_response(jwe), "replay")

    # An attacker who captured a plaintext response (e.g. a malicious RP relaying it) re-submits it into a new session.
    captured = json.loads(jwe_decrypt(jwe, verifier.txs[state].enc_key))
    jar2, state2 = verifier.create_request(query, rc_login, "login")
    tx2 = verifier.txs[state2]
    forged = jwe_encrypt(json.dumps({"vp_token": captured["vp_token"], "state": state2}).encode(), tx2.enc_jwk)
    expect_reject(rep, "old vp_token replayed into a new transaction", lambda: verifier.handle_response(forged), "bad_kb_nonce")

    kyc_query = dcql.pid_query(policy.registered_claims("kyc"))
    jar3, _ = verifier.create_request(kyc_query, rc_login, "login")
    expect_reject(rep, "KYC attributes requested under a 'login' registration", lambda: wallet.respond(jar3), "over_asking")

    stranger = make_cert("Shadow Data Broker", derive_key("shadow"), None, org="Shadow Ltd", country="DE", ca=True)
    stranger_leaf = make_cert("Shadow verifier", derive_key("shadow-leaf"), stranger, org="Shadow Ltd", country="DE", ca=False)
    rogue_eco = ecosystem.Ecosystem(**{**eco.__dict__, "rp_access": stranger_leaf})
    rogue_verifier = oid4vp.Verifier(rogue_eco)
    jar4, _ = rogue_verifier.create_request(query, oid4vp.issue_registration_cert(rogue_eco, "login", login_claims), "login")
    expect_reject(rep, "request signed with an access certificate from an unknown CA", lambda: wallet.respond(jar4), "untrusted_issuer")

    jar5, _ = verifier.create_request(query, oid4vp.issue_registration_cert(eco, "login", login_claims, rp=stranger_leaf), "login")
    expect_reject(rep, "registration certificate belongs to another RP", lambda: wallet.respond(jar5), "registration_mismatch")

    thin = oid4vp.Wallet(eco, eco.holder_key)
    thin.add_sd_jwt(pid.issue_sd_jwt(eco))
    need_unknown = {"credentials": [{"id": "pid_sd_jwt", "format": "dc+sd-jwt", "meta": {"vct_values": [pid.VCT]},
                                     "claims": [{"path": ["family_name"]}, {"path": ["tax_id"]}]}]}
    rc_x = oid4vp.issue_registration_cert(eco, "login", login_claims + ["tax_id"])
    jar6, _ = verifier.create_request(need_unknown, rc_x, "login")
    expect_reject(rep, "required claim the credential does not have (DCQL no match)", lambda: thin.respond(jar6))

    rep.h("5. End-to-end timing in one process (median of 100: request + wallet + response verification)")
    def roundtrip(prefer):
        j, _ = verifier.create_request(query, rc_login, "login")
        _, e = wallet.respond(j, prefer=prefer)
        verifier.handle_response(e)
    t = {"roundtrip_sd_jwt_vc": bench(lambda: roundtrip("pid_sd_jwt"), n=100),
         "roundtrip_mdoc": bench(lambda: roundtrip("pid_mdoc"), n=100)}
    for k, v in t.items():
        rep.ok(k, f"median {v['median_ms']} ms, p95 {v['p95_ms']} ms")
    rep.p("  (no network, no user, no secure element: real flows are dominated by QR scanning, consent and HTTP round trips)")
    rep.put("timing", t)
    rep.finish()


if __name__ == "__main__":
    main()
