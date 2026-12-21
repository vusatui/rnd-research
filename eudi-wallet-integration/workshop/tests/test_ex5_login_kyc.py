from common import dcql, oid4vp, policy


def _run(eco, wallet, purpose, claims=None, prefer=None):
    v = oid4vp.Verifier(eco)
    rc = oid4vp.issue_registration_cert(eco, purpose, policy.registered_claims(purpose))
    jar, _ = v.create_request(dcql.pid_query(claims or policy.registered_claims(purpose)), rc, purpose)
    _, jwe = wallet.respond(jar, prefer=prefer)
    return v.handle_response(jwe), jwe


def test_same_account_across_formats(eco, wallet):
    store = policy.AccountStore()
    a = store.login(_run(eco, wallet, "login", prefer="pid_sd_jwt")[0])
    b = store.login(_run(eco, wallet, "login", prefer="pid_mdoc")[0])
    assert a["created"] and not b["created"] and a["sub"] == b["sub"] and a["match_strength"] == "strong"


def test_kyc_record_is_minimal(eco, wallet):
    store = policy.AccountStore()
    res, jwe = _run(eco, wallet, "kyc")
    rec = store.kyc(res, jwe.encode())
    assert rec["raw_presentation_stored"] is False
    assert set(rec["attributes"]) == set(policy.PURPOSES["kyc"]["required"])
    assert "personal_administrative_number" not in rec["attributes"]


def test_pairwise_sub_depends_on_secret(eco, wallet):
    res = _run(eco, wallet, "login")[0]
    s1 = policy.AccountStore(secret=b"one").login(res)["sub"]
    s2 = policy.AccountStore(secret=b"two").login(res)["sub"]
    assert s1 != s2


def test_example_lab_runs():
    import runpy
    import os
    runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ex5_login_kyc_flow/flow.py"), run_name="__main__")
