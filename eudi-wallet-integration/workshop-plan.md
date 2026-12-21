# Workshop plan: "Ask less, verify more" (~75-90 min)

> Regulatory parts are general information, not legal advice. The labs demonstrate **mechanisms and measurements** on a fictional bank
> ("Demo Bank AG") with a fictional PID ("Erika Mustermann") and a fully local trust ecosystem; they rate no real vendor and talk to no real wallet.
> Code: [`workshop/`](workshop/); setup and troubleshooting: [`workshop/README.md`](workshop/README.md).

Participants are the team that got the ask "accept EUDI Wallet for login and KYC". Before anyone buys a product, they build a minimal
verifier and break it: both credential formats, OpenID4VP with DCQL, trust lists and revocation, and a login/KYC policy gate.

**Prerequisites:** Python >= 3.10 (tested on 3.13.5), ~30 MB disk, no API keys, no network after `pip install`, no LLM.
Comfort with JSON and HTTP; CBOR and X.509 are explained in the labs.

**Learning objectives.** By the end, participants can:
1. explain what a verifier checks in an SD-JWT VC and in an mdoc, and why holder binding matters;
2. build and validate an OpenID4VP 1.0 request/response with DCQL, nonce, state and response encryption;
3. validate issuer certificates against a trusted list and check a Token Status List;
4. separate login from KYC: different requests, registrations, outputs and storage;
5. name the six failure modes every verifier must reject (tampered disclosure, wrong holder key, replay, revoked, untrusted issuer, over-asking / missing claim).

| # | Time | Exercise | What participants do / learn | Expected output |
|---|---|---|---|---|
| 0 | 5 min | Setup | venv, `pip install -r requirements.txt`, `pytest` | `40 passed` |
| 1 | 15 min | **SD-JWT VC** (`ex1_sd_jwt_vc/`) | reproduce the RFC 9901 digest vector; issue a PID with 11 disclosures and decoys; present 2 claims with a KB-JWT; break it seven ways | 7 "rejected as expected" lines; verify ~0.4 ms |
| 2 | 15 min | **mdoc** (`ex2_mdoc_cbor/`) | issue the same PID as CBOR/COSE; read the MSO; present with DeviceAuth bound to an OpenID4VP SessionTranscript; compare sizes with SD-JWT VC | size table (2,929 vs 1,801 B for 2 claims); 4 rejections |
| 3 | 20 min | **OpenID4VP verifier** (`ex3_oid4vp_verifier/`) | build a signed request (x509_hash, direct_post.jwt, DCQL, registration certificate); let the wallet authenticate the RP; round trip in both formats; replay, over-asking, unknown CA | 6 rejections; round trip ~1.8 ms |
| 4 | 15 min | **Trust and revocation** (`ex4_trust_revocation/`) | trusted lists, path validation, expired and CRL-revoked issuers; Token Status List spec vectors; revoke and suspend; list size vs revocation rate | status list size table |
| 5 | 15 min | **Login vs KYC** (`ex5_login_kyc_flow/`) | two intended uses; pairwise `sub`; same account across formats; KYC evidence record; policy failures; weak match without PAN | evidence record JSON; `needs_step_up: true` on weak match |
| - | 5 min | Wrap-up | write your purposes, the attributes per purpose, and your evidence model | |

**Stretch goals.** Add an `age_over_18` purpose with its own registration and query; make the verifier accept `x5u` + `x5t#S256` issuer headers
(the amended CIR's style for PID); implement the identifier-list (revocation list) mechanism next to the status list; add `transaction_data`
to the request for a payment confirmation; change `policy.subject_key` to issue your own account credential after KYC.

## Commands (also in `workshop/README.md`)

```bash
cd eudi-wallet-integration/workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python -m pytest                                 # 40 tests, ~2 s
python ex1_sd_jwt_vc/sd_jwt_vc.py
python ex2_mdoc_cbor/mdoc_lab.py
python ex3_oid4vp_verifier/verifier.py
python ex4_trust_revocation/trust_status.py
python ex5_login_kyc_flow/flow.py
./run_all.sh                                     # fresh venv, all labs with --save, pytest, results/summary.json
```

## Measured on our box (21 Dec 2026, 8 vCPU, Python 3.13.5) 🧪

| Lab | Wall time | Headline numbers |
|---|---|---|
| 1 | 0.33 s | verify 2 claims 0.376 ms median; credential 3,375 B |
| 2 | 0.31 s | verify 2 claims 0.334 ms; DeviceResponse 1,801 B (2 claims) |
| 3 | 0.51 s | round trip 1.838 ms (SD-JWT VC) / 1.728 ms (mdoc); JAR 5,258 B |
| 4 | 0.98 s | 1 M-entry list at 1 % revoked: 13,950 B; chain validation 0.084 ms |
| 5 | 0.34 s | login round trip 1.853 ms; evidence 903 B vs 5,205 B presentation |
| pytest | 2.3 s | 40 passed in 2.01 s |

Wall times include Python start-up; raw outputs in `workshop/results/`.
