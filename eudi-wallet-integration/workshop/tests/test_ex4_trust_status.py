import random

from common import status_list


def test_spec_vectors_bits1_and_bits2():
    raw = status_list.decode_lst("eNrbuRgAAhcBXQ")
    assert raw == bytes([0xB9, 0xA3])
    assert [status_list.get(raw, i, 1) for i in range(16)] == [1, 0, 0, 1, 1, 1, 0, 1, 1, 1, 0, 0, 0, 1, 0, 1]
    raw2 = status_list.decode_lst("eNo76fITAAPfAgc")
    assert raw2 == bytes([0xC9, 0x44, 0xF9])
    assert [status_list.get(raw2, i, 2) for i in range(12)] == [1, 2, 0, 3, 0, 1, 0, 1, 1, 2, 3, 3]


def test_pack_roundtrip_random():
    rng = random.Random(7)
    for bits in (1, 2, 4, 8):
        st = [rng.randrange(1 << bits) for _ in range(1001)]
        raw = status_list.decode_lst(status_list.encode_lst(st, bits))
        assert [status_list.get(raw, i, bits) for i in range(1001)] == st


def test_resolver_caches_within_ttl(eco, resolver):
    ref = {"status_list": {"idx": 3, "uri": "https://pid-provider.demo.example/status/1"}}
    for _ in range(10):
        assert resolver.status_of(ref) == 0
    assert resolver.fetches == 1


def test_example_lab_runs():
    import runpy
    import os
    runpy.run_path(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ex4_trust_revocation/trust_status.py"), run_name="__main__")
