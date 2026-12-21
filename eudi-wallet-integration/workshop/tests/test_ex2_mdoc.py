import cbor2

from common import mdoc, pid
from common.keys import jwk_thumbprint, new_key, pub_jwk

T = mdoc.session_transcript_oid4vp("x509_hash:test", "n1", jwk_thumbprint(pub_jwk(new_key().public_key())), "https://rp/resp")


def test_mdoc_roundtrip_selective(eco):
    isd = pid.issue_mdoc(eco)
    dr = mdoc.present(isd, pid.DOCTYPE, {pid.NS: ["birth_date", "nationality"]}, device_key=eco.holder_key, transcript=T)
    out = mdoc.verify(dr, anchors=eco.anchors("pid_providers"), transcript=T, expected_doctype=pid.DOCTYPE)["claims"][pid.NS]
    assert set(out) == {"birth_date", "nationality"}
    assert out["birth_date"].isoformat() == "1964-08-12"


def test_mso_digest_is_over_tag24_bytes(eco):
    isd = pid.issue_mdoc(eco)
    mso = cbor2.loads(cbor2.loads(isd["issuerAuth"][2]).value)
    t = isd["nameSpaces"][pid.NS][0]
    item = cbor2.loads(t.value)
    import hashlib
    assert mso["valueDigests"][pid.NS][item["digestID"]] == hashlib.sha256(cbor2.dumps(t)).digest()


def test_session_transcript_shape():
    assert T[0] is None and T[1] is None and T[2][0] == "OpenID4VPHandover" and len(T[2][1]) == 32


def test_example_lab_runs():
    import runpy
    import os
    runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ex2_mdoc_cbor/mdoc_lab.py"), run_name="__main__")
