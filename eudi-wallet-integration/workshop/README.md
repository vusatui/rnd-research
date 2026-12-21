# Workshop: EUDI Wallet integration - ask less, verify more

Five hands-on labs on a fictional bank ("Demo Bank AG") and a fictional PID ("Erika Mustermann"), with a fully local trust ecosystem:
a PID Provider and its trust anchor, a rogue issuer, an access-certificate CA and the bank's access certificate, a national registrar,
and a holder device key. Regulatory parts are **general information, not legal advice**; nothing here talks to a real wallet or rates a
vendor. Background: `../research.md`, plan: `../workshop-plan.md`.

**100 % local and deterministic in structure:** real ES256 (ECDSA P-256 / SHA-256), real SD-JWT disclosure hashing (RFC 9901), real
CBOR/COSE mdoc structures, real X.509 chains and CRLs, a real IETF Token Status List, real ECDH-ES + AES-GCM response encryption.
No API keys, no LLM, no network after installing three packages.

| Lab | What you do | Edge cases you see rejected |
|---|---|---|
| `ex1_sd_jwt_vc/sd_jwt_vc.py` | RFC 9901 digest vector; issue a PID SD-JWT VC (x5c, cnf, status, decoys); present 2 claims with a KB-JWT; verify; timing | tampered disclosure, foreign holder key, stripped KB-JWT, wrong aud, wrong nonce, appended disclosure, rogue issuer |
| `ex2_mdoc_cbor/mdoc_lab.py` | the same PID as ISO/IEC 18013-5 mdoc: IssuerSignedItems, MSO, COSE_Sign1, DeviceAuth over an OpenID4VP SessionTranscript; size comparison with SD-JWT VC | tampered element, replay into another session, cloned key, rogue issuer |
| `ex3_oid4vp_verifier/verifier.py` | OpenID4VP 1.0: signed request (x509_hash, direct_post.jwt, DCQL, registration certificate in verifier_info), wallet-side RP authentication, round trip in both formats | double post, old vp_token in new session, over-asking, unknown access-certificate CA, foreign registration certificate, DCQL no-match |
| `ex4_trust_revocation/trust_status.py` | trusted lists, X.509 path validation, CRL; Token Status List spec vectors, revoke/suspend, caching, list size vs revocation rate | untrusted, expired and CRL-revoked issuers; SUSPENDED and INVALID status |
| `ex5_login_kyc_flow/flow.py` | two intended uses (login, KYC); pairwise `sub`; same account across formats; minimal KYC evidence record; broker ID token | over-asking, missing claim, purpose mismatch, revoked PID, weak match without PAN |

## Quick start

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python -m pytest                     # 40 tests incl. all six required edge cases in tests/test_edge_cases.py, ~2 s
python ex1_sd_jwt_vc/sd_jwt_vc.py    # each lab < 1 s
python ex2_mdoc_cbor/mdoc_lab.py
python ex3_oid4vp_verifier/verifier.py
python ex4_trust_revocation/trust_status.py
python ex5_login_kyc_flow/flow.py
./run_all.sh                         # fresh venv (.venv-check), all labs with --save, pytest, results/summary.json
```

Add `--save` to any lab to write `results/<lab>_output.txt` and `results/<lab>.json`.

## Layout

```
common/            shared, small, readable implementations
  b64.py keys.py jose.py cose.py      encodings, ES256, JWS, JWE (ECDH-ES), COSE_Sign1
  pki.py ecosystem.py                 demo certificates, path validation, CRLs, trusted lists
  sdjwt.py mdoc.py status_list.py     the two credential formats and the Token Status List
  pid.py dcql.py oid4vp.py policy.py  PID in both encodings, DCQL, OpenID4VP verifier + wallet simulator, login/KYC gate
  clock.py report.py errors.py        fixed lab clock, output/timing, reason-coded errors
ex1_..ex5_/        one script per lab (narrated output)
tests/             pytest: one file per lab + test_edge_cases.py
results/           committed outputs and timings from our run (21 Dec 2026)
```

## Things that are simplified on purpose

- **Lab clock.** All validity checks use a fixed time (2026-12-21T09:00Z) so outputs and tests are stable. Override with
  `EUDI_LAB_NOW=2027-06-01T00:00:00+00:00` to watch credentials expire.
- **Demo keys** are derived from fixed labels (`common/keys.py`). Never reuse them.
- **Registration certificate** is a simplified JWT (`typ` `demo-rc-wrp+jwt`), not the ETSI TS 119 475 format.
- **Trusted lists** are Python lists, not signed ETSI TS 119 612 / 119 602 documents.
- **Issuer key header:** `x5c` (HAIP style). The amended CIR asks PID SD-JWT VCs to use `x5u` + `x5t#S256`; adding that is a stretch goal.
- **Revocation:** Token Status List only; the identifier-list mechanism the CIR also requires RPs to support is a stretch goal.
- **Transport:** no HTTP, no QR, no browser Digital Credentials API; the wallet simulator receives the request object directly.
- **No WSCD:** the holder key is a software key; real wallets keep it in secure hardware and prove that to issuers with key attestations.

## Troubleshooting

- `ModuleNotFoundError: common`: run the labs from the `workshop/` folder (they add it to `sys.path`), or run `python -m pytest` there.
- Different byte counts by one or two: salts and ECDSA signatures are random; base64 lengths can shift by a character.
- Timings vary with CPU; the ratios between steps are what matter.
