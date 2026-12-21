"""Lab 4 - Trust and revocation: trusted lists, X.509 path validation, CRLs, IETF Token Status List.

Run: python ex4_trust_revocation/trust_status.py [--save]
"""
import os
import random
import sys
import time
import zlib
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import clock, ecosystem, pid, sdjwt, status_list  # noqa: E402
from common.b64 import b64u_dec  # noqa: E402
from common.keys import derive_key  # noqa: E402
from common.pki import fingerprint, make_cert, make_crl, validate_chain  # noqa: E402
from common.report import Report, bench, expect_reject  # noqa: E402

AUD, NONCE = "x509_hash:demo-verifier", "n-1"


def main():
    rep = Report("ex4_trust_revocation")
    eco = ecosystem.build()
    anchors = eco.anchors("pid_providers")
    now = clock.now()

    rep.h("1. Trusted lists: what each party trusts")
    for name, certs in eco.trusted_lists.items():
        for c in certs:
            rep.ok(name, f"{c.subject.rfc4514_string()}  sha256={fingerprint(c)[:16]}...")
    anchor = validate_chain([eco.pid_issuer.cert], anchors, now)
    rep.ok("PID Provider DS certificate chains to", anchor.subject.rfc4514_string())
    t_chain = bench(lambda: validate_chain([eco.pid_issuer.cert], anchors, now), n=500)
    rep.ok("path validation time", f"median {t_chain['median_ms']} ms")
    rep.put("chain_validation", t_chain)

    rep.h("2. Certificate-level failures")
    expect_reject(rep, "issuer not on the PID Provider list", lambda: validate_chain([eco.rogue_issuer.cert], anchors, now), "untrusted_issuer")
    old = make_cert("Demo PID Provider DS 00", derive_key("pid-issuer-old"), eco.pid_ta, org="Demo Member State", country="DE", ca=False,
                    not_before=datetime(2024, 1, 1, tzinfo=timezone.utc), not_after=datetime(2025, 12, 31, tzinfo=timezone.utc))
    expect_reject(rep, "expired PID Provider certificate", lambda: validate_chain([old.cert], anchors, now), "expired_certificate")
    crl = make_crl(eco.pid_ta, [eco.pid_issuer.cert.serial_number], now)
    expect_reject(rep, "PID Provider certificate revoked on the trust anchor's CRL",
                  lambda: validate_chain([eco.pid_issuer.cert], anchors, now, crls=[crl]), "revoked_certificate")
    rep.p("  -> a revoked or compromised issuer key takes down every credential it signed: that is what CRLs/trusted-list removal handle.")

    rep.h("3. Token Status List: spec test vectors (draft-ietf-oauth-status-list-22, section 4)")
    raw = status_list.decode_lst("eNrbuRgAAhcBXQ")
    rep.ok("bits=1 'eNrbuRgAAhcBXQ' -> bytes", raw.hex() + "  statuses " + "".join(str(status_list.get(raw, i, 1)) for i in range(16)))
    raw2 = status_list.decode_lst("eNo76fITAAPfAgc")
    rep.ok("bits=2 'eNo76fITAAPfAgc' -> bytes", raw2.hex() + "  statuses " + ",".join(str(status_list.get(raw2, i, 2)) for i in range(12)))
    assert raw.hex() == "b9a3" and raw2.hex() == "c944f9"

    rep.h("4. Revoke and suspend a credential, then verify again")
    resolver = status_list.Resolver(anchors)
    statuses = [0] * 100_000
    cred = pid.issue_sd_jwt(eco, idx=4242)
    pres = sdjwt.present(cred, {("given_name",)}, holder_key=eco.holder_key, aud=AUD, nonce=NONCE)

    def publish():
        resolver.publish(pid.STATUS_URI, status_list.make_token(pid.STATUS_URI, statuses, 2, issuer=eco.pid_issuer.key, chain_der=[eco.pid_issuer.der]))
    publish()
    sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE, status_check=resolver.check)
    rep.ok("idx 4242 VALID", "presentation accepted")
    statuses[4242] = status_list.SUSPENDED
    publish()
    expect_reject(rep, "idx 4242 SUSPENDED", lambda: sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE, status_check=resolver.check), "revoked_credential")
    statuses[4242] = status_list.INVALID
    publish()
    expect_reject(rep, "idx 4242 INVALID (revoked)", lambda: sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE, status_check=resolver.check), "revoked_credential")
    fetches_before = resolver.fetches
    for _ in range(50):
        try:
            sdjwt.verify(pres, anchors=anchors, aud=AUD, nonce=NONCE, status_check=resolver.check)
        except Exception:
            pass
    rep.ok("caching", f"50 more checks caused {resolver.fetches - fetches_before} extra fetches (ttl honoured)")
    rep.p("  -> the verifier downloads the whole list; the issuer never learns which index (which person) was checked.")

    rep.h("5. How big is a status list? (random revocations, seeded RNG, zlib level 9)")
    rows = []
    rng = random.Random(42)
    for n in (10_000, 100_000, 1_000_000):
        for rate in (0.001, 0.01, 0.05):
            st = [0] * n
            for i in rng.sample(range(n), int(n * rate)):
                st[i] = 1
            t0 = time.perf_counter()
            lst = status_list.encode_lst(st, 1)
            enc_ms = (time.perf_counter() - t0) * 1000
            t0 = time.perf_counter()
            raw = zlib.decompress(b64u_dec(lst))
            status_list.get(raw, n - 1, 1)
            dec_ms = (time.perf_counter() - t0) * 1000
            rows.append({"credentials": n, "revoked_rate": rate, "raw_bytes": (n + 7) // 8,
                         "compressed_bytes": len(b64u_dec(lst)), "lst_chars": len(lst),
                         "encode_ms": round(enc_ms, 2), "decode_lookup_ms": round(dec_ms, 3)})
    rep.p("  | credentials | revoked | raw bitstring | zlib | base64url lst | decode+lookup |")
    rep.p("  |---|---|---|---|---|---|")
    for r in rows:
        rep.p(f"  | {r['credentials']:,} | {r['revoked_rate'] * 100:g} % | {r['raw_bytes']:,} B | {r['compressed_bytes']:,} B | "
              f"{r['lst_chars']:,} chars | {r['decode_lookup_ms']} ms |")
    rep.put("status_list_sizes", rows)
    rep.p("  -> index choice matters: the draft RECOMMENDS non-sequential or random indices and decoy entries so idx does not leak issuance order or list size.")
    rep.finish()


if __name__ == "__main__":
    main()
