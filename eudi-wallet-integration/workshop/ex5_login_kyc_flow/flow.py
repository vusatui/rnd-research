"""Lab 5 - Login vs KYC: purpose-bound requests, a policy gate, account linking, minimal KYC evidence, ID token.

Run: python ex5_login_kyc_flow/flow.py [--save]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import dcql, ecosystem, oid4vp, pid, policy, sdjwt, status_list  # noqa: E402
from common.b64 import b64u_dec  # noqa: E402
from common.keys import derive_key, pub_jwk  # noqa: E402
from common.report import Report, bench, expect_reject  # noqa: E402

CLIENT = "online-banking-web"


def build(eco, with_pan=True):
    """A wallet holding the PID in both formats; optionally a PID without personal_administrative_number."""
    wallet = oid4vp.Wallet(eco, eco.holder_key)
    claims, paths = pid.sd_claims(), pid.sd_paths()
    if not with_pan:
        claims.pop("personal_administrative_number")
        paths = paths - {("personal_administrative_number",)}
    cred, _ = sdjwt.issue(claims, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der],
                          holder_jwk=pub_jwk(eco.holder_key.public_key()), vct=pid.VCT,
                          iss="https://pid-provider.demo.example", sd_paths=paths,
                          status={"idx": 7, "uri": pid.STATUS_URI})
    wallet.add_sd_jwt(cred)
    if with_pan:
        wallet.add_mdoc(pid.issue_mdoc(eco))
    return wallet


def run(verifier, wallet, purpose, claims, rc, prefer=None, query=None):
    q = query or dcql.pid_query(claims)
    jar, _ = verifier.create_request(q, rc, purpose)
    _, jwe = wallet.respond(jar, prefer=prefer)
    return verifier.handle_response(jwe), jwe


def main():
    rep = Report("ex5_login_kyc_flow")
    eco = ecosystem.build()
    resolver = status_list.Resolver(eco.anchors("pid_providers"))
    statuses = [0] * 10_000
    resolver.publish(pid.STATUS_URI, status_list.make_token(pid.STATUS_URI, statuses, 1, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der]))
    verifier = oid4vp.Verifier(eco, status_check=resolver.check)
    store = policy.AccountStore()
    broker_key = derive_key("broker-signing")
    rc = {p: oid4vp.issue_registration_cert(eco, p, policy.registered_claims(p)) for p in policy.PURPOSES}
    wallet = build(eco)

    rep.h("1. Two registered intended uses, two different requests")
    for p, spec in policy.PURPOSES.items():
        rep.ok(p, f"required {spec['required']} optional {spec['optional']}")

    rep.h("2. First login with SD-JWT VC -> account created")
    res, _ = run(verifier, wallet, "login", policy.registered_claims("login"), rc["login"], prefer="pid_sd_jwt")
    first = store.login(res)
    rep.ok("login", json.dumps(first))
    tok = store.id_token(broker_key, first["sub"], "login", CLIENT, "abc")
    payload = json.loads(b64u_dec(tok.split(".")[1]))
    rep.ok("ID token the app receives from the broker", json.dumps(payload))
    rep.p("  -> the app gets a pairwise sub, acr and amr; it does not get the PID attributes for a login.")

    rep.h("3. Second login from the same person with mdoc -> same account")
    res2, _ = run(verifier, wallet, "login", policy.registered_claims("login"), rc["login"], prefer="pid_mdoc")
    second = store.login(res2)
    rep.ok("login", json.dumps(second))
    assert second["sub"] == first["sub"] and not second["created"]
    rep.p("  -> works only because both formats are normalised to the same data identifiers (birthdate vs birth_date, ...).")

    rep.h("4. KYC with the 'kyc' registration -> minimal evidence record")
    res3, jwe = run(verifier, wallet, "kyc", policy.registered_claims("kyc"), rc["kyc"], prefer="pid_sd_jwt")
    record = store.kyc(res3, jwe.encode())
    rep.p("  " + json.dumps(record, indent=2).replace("\n", "\n  "))
    rep.ok("bytes kept", f"evidence record {len(json.dumps(record))} B vs encrypted presentation {len(jwe)} B (raw presentation not stored)")
    rep.put("evidence_bytes", len(json.dumps(record)))
    rep.put("presentation_bytes", len(jwe))
    rep.ok("account now", json.dumps(store.accounts[first["sub"]]))

    rep.h("5. Policy failures")
    expect_reject(rep, "KYC claims asked with the login registration (wallet refuses: over-asking)",
                  lambda: run(verifier, wallet, "login", policy.registered_claims("kyc"), rc["login"]), "over_asking")
    short = [c for c in policy.registered_claims("kyc") if c != "birth_place"]
    expect_reject(rep, "verifier misconfigured, KYC response lacks place of birth (gate: missing claim)",
                  lambda: store.kyc(run(verifier, wallet, "kyc", short, rc["kyc"])[0], b""), "missing_claim")
    expect_reject(rep, "login response used for KYC (purpose mismatch)",
                  lambda: store.kyc(run(verifier, wallet, "login", policy.registered_claims("login"), rc["login"])[0], b""), "purpose_mismatch")
    statuses[7] = 1
    resolver.publish(pid.STATUS_URI, status_list.make_token(pid.STATUS_URI, statuses, 1, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der]))
    expect_reject(rep, "PID revoked by its provider (status list)",
                  lambda: run(verifier, wallet, "login", policy.registered_claims("login"), rc["login"]), "revoked_credential")
    statuses[7] = 0
    resolver.publish(pid.STATUS_URI, status_list.make_token(pid.STATUS_URI, statuses, 1, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der]))

    rep.h("6. A PID without personal_administrative_number (optional, Member-State specific)")
    q_login = dcql.pid_query(policy.registered_claims("login"), formats=("dc+sd-jwt",))
    q_login["credentials"][0]["claims"] = [{"path": list(pid.CANON[c][0])} for c in policy.PURPOSES["login"]["required"]]
    wallet2 = build(eco, with_pan=False)
    store2 = policy.AccountStore()
    a = store2.login(run(verifier, wallet2, "login", None, rc["login"], query=q_login)[0])
    b = store2.login(run(verifier, wallet2, "login", None, rc["login"], query=q_login)[0])
    rep.ok("first login", json.dumps(a))
    rep.ok("second login", json.dumps(b))
    rep.p("  -> names + birth date are a weak key (marriage, transliteration, twins): link once, then step up or issue your own account credential.")

    rep.h("7. Timing (median of 100 full login round trips incl. status check and gate)")
    t = bench(lambda: store.login(run(verifier, wallet, "login", policy.registered_claims("login"), rc["login"], prefer="pid_sd_jwt")[0]), n=100)
    rep.ok("login round trip", f"median {t['median_ms']} ms, p95 {t['p95_ms']} ms")
    rep.put("timing", {"login_roundtrip": t})
    rep.finish()


if __name__ == "__main__":
    main()
