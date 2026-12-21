import pytest

from common import pid, sdjwt
from common.errors import VerificationError

AUD, NONCE = "x509_hash:test", "nonce-1"


def test_rfc9901_digest_vector():
    d = "WyJfMjZiYzRMVC1hYzZxMktJNmNCVzVlcyIsICJmYW1pbHlfbmFtZSIsICJNw7ZiaXVzIl0"
    assert sdjwt.digest(d) == "X9yH0Ajrdm1Oij4tWso9UzzKJvPoDxwmuEcO3XAdRC0"
    assert sdjwt.decode_disclosure(d) == ["_26bc4LT-ac6q2KI6cBW5es", "family_name", "Möbius"]


def test_selective_disclosure_reveals_only_requested(eco):
    cred = pid.issue_sd_jwt(eco)
    pres = sdjwt.present(cred, {("given_name",), ("address", "country")}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)
    claims = sdjwt.verify(pres, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)["claims"]
    assert claims["given_name"] == "Erika"
    assert claims["address"] == {"country": "DE"}
    assert "family_name" not in claims and "birthdate" not in claims


def test_decoys_hide_claim_count(eco):
    from common.jose import jws_parse
    cred = pid.issue_sd_jwt(eco, decoys=5)
    _, payload, _, _ = jws_parse(cred.split("~")[0])
    assert len(payload["_sd"]) == 9 + 5  # 9 top-level SD claims + 5 decoys


def test_example_lab_runs():
    import runpy
    import os
    runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ex1_sd_jwt_vc/sd_jwt_vc.py"), run_name="__main__")


def test_without_kb_allowed_only_when_not_required(eco):
    cred = pid.issue_sd_jwt(eco)
    plain = cred  # issuance form ends with '~' (no KB)
    with pytest.raises(VerificationError) as e:
        sdjwt.verify(plain, anchors=eco.anchors("pid_providers"), aud=AUD, nonce=NONCE)
    assert e.value.code == "missing_kb"
    assert sdjwt.verify(plain, anchors=eco.anchors("pid_providers"), aud=None, nonce=None, require_kb=False)["claims"]["family_name"] == "Mustermann"
