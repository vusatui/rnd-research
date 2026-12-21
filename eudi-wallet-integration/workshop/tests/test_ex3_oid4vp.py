from common import dcql, oid4vp, pid, policy
from common.jose import jws_parse


def test_request_object_is_haip_shaped(eco):
    v = oid4vp.Verifier(eco)
    jar, state = v.create_request(dcql.pid_query(["family_name"]), oid4vp.issue_registration_cert(eco, "login", ["family_name"]), "login")
    hdr, ro, _, _ = jws_parse(jar)
    assert hdr["typ"] == "oauth-authz-req+jwt" and len(hdr["x5c"]) == 1
    assert ro["client_id"].startswith("x509_hash:") and ro["response_mode"] == "direct_post.jwt"
    assert ro["state"] == state and ro["dcql_query"]["credential_sets"][0]["options"] == [["pid_sd_jwt"], ["pid_mdoc"]]


def test_roundtrip_both_formats(eco, wallet):
    v = oid4vp.Verifier(eco)
    claims = policy.registered_claims("login")
    rc = oid4vp.issue_registration_cert(eco, "login", claims)
    for prefer in ("pid_sd_jwt", "pid_mdoc"):
        jar, _ = v.create_request(dcql.pid_query(claims), rc, "login")
        _, jwe = wallet.respond(jar, prefer=prefer)
        res = v.handle_response(jwe)
        assert res["credentials"][prefer]["claims"]["family_name"] == "Mustermann"
        assert res["credentials"][prefer]["claims"]["birth_date"] == "1964-08-12"


def test_dcql_requested_canonical_is_format_independent():
    q = dcql.pid_query(["birth_date", "resident_address"])
    assert dcql.requested_canonical(q) == {"birth_date", "resident_address"}


def test_dcql_values_constraint(wallet):
    wallet.credentials[0]["values"] = {("issuing_country",): "DE"}
    q = {"credentials": [{"id": "a", "format": "dc+sd-jwt", "meta": {"vct_values": [pid.VCT]},
                          "claims": [{"path": ["issuing_country"], "values": ["DE", "AT"]}]}]}
    assert "a" in dcql.match(q, wallet.credentials)


def test_example_lab_runs():
    import runpy
    import os
    runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ex3_oid4vp_verifier/verifier.py"), run_name="__main__")
