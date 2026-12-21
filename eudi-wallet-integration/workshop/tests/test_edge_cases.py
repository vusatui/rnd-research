"""The six failure modes every EUDI verifier must handle, across both formats."""
import json

import cbor2
import pytest

from common import dcql, mdoc, oid4vp, pid, policy, sdjwt
from common.errors import VerificationError
from common.jose import jwe_decrypt, jwe_encrypt

AUD, NONCE = "x509_hash:test", "nonce-1"


def code_of(fn):
    with pytest.raises((VerificationError, LookupError)) as e:
        fn()
    return e.value.code if isinstance(e.value, VerificationError) else "no_match"


# 1. tampered disclosure / element
def test_tampered_sd_jwt_disclosure(eco):
    cred = pid.issue_sd_jwt(eco)
    pres = sdjwt.present(cred, {("family_name",)}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    parts = pres.split("~")
    salt, name, _ = sdjwt.decode_disclosure(parts[1])
    parts[1] = sdjwt.make_disclosure(salt, name, "Evil")
    assert code_of(lambda: sdjwt.verify("~".join(parts), anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)) == "bad_disclosure"


def test_tampered_issuer_payload_breaks_signature(eco):
    from common.b64 import b64u, b64u_dec
    cred = pid.issue_sd_jwt(eco)
    pres = sdjwt.present(cred, {("family_name",)}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    jwt, rest = pres.split("~", 1)
    h, p, s = jwt.split(".")
    body = json.loads(b64u_dec(p))
    body["vct"] = "urn:eudi:pid:evil"
    forged = ".".join([h, b64u(json.dumps(body).encode()), s]) + "~" + rest
    assert code_of(lambda: sdjwt.verify(forged, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)) == "bad_signature"


def test_tampered_mdoc_element(eco):
    t = mdoc.session_transcript_oid4vp("c", "n", None, "r")
    dr = cbor2.loads(mdoc.present(pid.issue_mdoc(eco), pid.DOCTYPE, {pid.NS: ["family_name"]}, device_key=eco.holder_key, transcript=t))
    items = dr["documents"][0]["issuerSigned"]["nameSpaces"][pid.NS]
    it = cbor2.loads(items[0].value)
    it["elementValue"] = "Evil"
    items[0] = mdoc.tag24(it)
    assert code_of(lambda: mdoc.verify(cbor2.dumps(dr), anchors=eco.anchors("pid_providers"), transcript=t, expected_doctype=pid.DOCTYPE)) == "bad_digest"


# 2. wrong holder key binding
def test_wrong_holder_key_sd_jwt(eco):
    pres = sdjwt.present(pid.issue_sd_jwt(eco), {("given_name",)}, holder_key=eco.attacker_key, aud=AUD, nonce=NONCE)
    assert code_of(lambda: sdjwt.verify(pres, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)) == "bad_holder_binding"


def test_wrong_holder_key_mdoc(eco):
    t = mdoc.session_transcript_oid4vp("c", "n", None, "r")
    dr = mdoc.present(pid.issue_mdoc(eco), pid.DOCTYPE, {pid.NS: ["given_name"]}, device_key=eco.attacker_key, transcript=t)
    assert code_of(lambda: mdoc.verify(dr, anchors=eco.anchors("pid_providers"), transcript=t, expected_doctype=pid.DOCTYPE)) == "bad_device_auth"


# 3. replayed nonce / response
def test_replayed_response_and_nonce(eco, wallet):
    v = oid4vp.Verifier(eco)
    claims = policy.registered_claims("login")
    rc = oid4vp.issue_registration_cert(eco, "login", claims)
    jar, state = v.create_request(dcql.pid_query(claims), rc, "login")
    _, jwe = wallet.respond(jar, prefer="pid_sd_jwt")
    v.handle_response(jwe)
    assert code_of(lambda: v.handle_response(jwe)) == "replay"
    body = json.loads(jwe_decrypt(jwe, v.txs[state].enc_key))
    jar2, state2 = v.create_request(dcql.pid_query(claims), rc, "login")
    forged = jwe_encrypt(json.dumps({"vp_token": body["vp_token"], "state": state2}).encode(), v.txs[state2].enc_jwk)
    assert code_of(lambda: v.handle_response(forged)) == "bad_kb_nonce"


def test_replayed_mdoc_into_new_session(eco, wallet):
    v = oid4vp.Verifier(eco)
    claims = policy.registered_claims("login")
    rc = oid4vp.issue_registration_cert(eco, "login", claims)
    jar, state = v.create_request(dcql.pid_query(claims), rc, "login")
    _, jwe = wallet.respond(jar, prefer="pid_mdoc")
    body = json.loads(jwe_decrypt(jwe, v.txs[state].enc_key))
    jar2, state2 = v.create_request(dcql.pid_query(claims), rc, "login")
    forged = jwe_encrypt(json.dumps({"vp_token": body["vp_token"], "state": state2}).encode(), v.txs[state2].enc_jwk)
    assert code_of(lambda: v.handle_response(forged)) == "bad_device_auth"


# 4. revoked credential
@pytest.mark.parametrize("prefer", ["pid_sd_jwt", "pid_mdoc"])
def test_revoked_credential(eco, wallet, resolver, prefer):
    v = oid4vp.Verifier(eco, status_check=resolver.check)
    claims = policy.registered_claims("login")
    rc = oid4vp.issue_registration_cert(eco, "login", claims)
    resolver.statuses[7] = 1
    resolver.republish()
    jar, _ = v.create_request(dcql.pid_query(claims), rc, "login")
    _, jwe = wallet.respond(jar, prefer=prefer)
    assert code_of(lambda: v.handle_response(jwe)) == "revoked_credential"


def test_suspended_then_reinstated(eco, resolver):
    ref = {"status_list": {"idx": 9, "uri": pid.STATUS_URI}}
    resolver.statuses[9] = 2
    resolver.republish()
    assert code_of(lambda: resolver.check(ref)) == "revoked_credential"
    resolver.statuses[9] = 0
    resolver.republish()
    resolver.check(ref)


# 5. untrusted issuer
@pytest.mark.parametrize("fmt", ["sd", "mdoc"])
def test_untrusted_issuer(eco, fmt):
    if fmt == "sd":
        pres = sdjwt.present(pid.issue_sd_jwt(eco, issuer=eco.rogue_issuer), {("given_name",)}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
        fn = lambda: sdjwt.verify(pres, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)  # noqa: E731
    else:
        t = mdoc.session_transcript_oid4vp("c", "n", None, "r")
        dr = mdoc.present(pid.issue_mdoc(eco, issuer=eco.rogue_issuer), pid.DOCTYPE, {pid.NS: ["given_name"]}, device_key=eco.holder_key, transcript=t)
        fn = lambda: mdoc.verify(dr, anchors=eco.anchors("pid_providers"), transcript=t, expected_doctype=pid.DOCTYPE)  # noqa: E731
    assert code_of(fn) == "untrusted_issuer"


def test_untrusted_verifier_rejected_by_wallet(eco, wallet):
    from common import ecosystem
    from common.keys import derive_key
    from common.pki import make_cert
    ca = make_cert("Other CA", derive_key("o-ca"), None, org="Other", country="DE", ca=True)
    leaf = make_cert("Other RP", derive_key("o-leaf"), ca, org="Other", country="DE", ca=False)
    e2 = ecosystem.Ecosystem(**{**eco.__dict__, "rp_access": leaf})
    v = oid4vp.Verifier(e2)
    jar, _ = v.create_request(dcql.pid_query(["family_name"]), oid4vp.issue_registration_cert(e2, "login", ["family_name"]), "login")
    assert code_of(lambda: wallet.respond(jar)) == "untrusted_issuer"


# 6. over-asking / missing required claim
def test_over_asking_refused_by_wallet(eco, wallet):
    v = oid4vp.Verifier(eco)
    rc = oid4vp.issue_registration_cert(eco, "login", policy.registered_claims("login"))
    jar, _ = v.create_request(dcql.pid_query(policy.registered_claims("kyc")), rc, "login")
    assert code_of(lambda: wallet.respond(jar)) == "over_asking"


def test_over_disclosure_rejected_by_verifier(eco, wallet):
    """A buggy or malicious wallet returns more than was asked: the verifier must not silently accept it."""
    v = oid4vp.Verifier(eco)
    claims = ["family_name"]
    rc = oid4vp.issue_registration_cert(eco, "login", policy.registered_claims("login"))
    jar, state = v.create_request(dcql.pid_query(claims), rc, "login")
    ro_nonce, cid = v.txs[state].nonce, v.client_id
    pres = sdjwt.present(wallet.credentials[0]["raw"], {("family_name",), ("birthdate",)}, holder_key=eco.holder_key, aud=cid, nonce=ro_nonce)
    jwe = jwe_encrypt(json.dumps({"vp_token": {"pid_sd_jwt": [pres]}, "state": state}).encode(), v.txs[state].enc_jwk)
    assert code_of(lambda: v.handle_response(jwe)) == "over_disclosure"


def test_missing_required_claim_gate(eco, wallet):
    v = oid4vp.Verifier(eco)
    rc = oid4vp.issue_registration_cert(eco, "kyc", policy.registered_claims("kyc"))
    short = [c for c in policy.registered_claims("kyc") if c != "nationality"]
    jar, _ = v.create_request(dcql.pid_query(short), rc, "kyc")
    _, jwe = wallet.respond(jar)
    res = v.handle_response(jwe)
    assert code_of(lambda: policy.AccountStore().kyc(res, b"")) == "missing_claim"


def test_missing_claim_in_credential_no_dcql_match(eco):
    w = oid4vp.Wallet(eco, eco.holder_key)
    w.add_sd_jwt(pid.issue_sd_jwt(eco))
    q = {"credentials": [{"id": "x", "format": "dc+sd-jwt", "meta": {"vct_values": [pid.VCT]}, "claims": [{"path": ["tax_id"]}]}]}
    assert code_of(lambda: dcql.match(q, w.credentials)) == "no_match"


def test_expired_credential(eco, monkeypatch):
    pres = sdjwt.present(pid.issue_sd_jwt(eco), {("given_name",)}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE, iat=1)
    monkeypatch.setenv("EUDI_LAB_NOW", "2027-06-01T00:00:00+00:00")
    assert code_of(lambda: sdjwt.verify(pres, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)) == "expired_credential"
