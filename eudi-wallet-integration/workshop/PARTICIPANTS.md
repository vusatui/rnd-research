# Participant guide: EUDI Wallet integration - ask less, verify more

> Regulatory parts are **general information, not legal advice**. The bank **"Demo Bank AG"**, its customers, the PID of
> **"Erika Mustermann"** and the whole trust ecosystem (PID Provider and its trust anchor, rogue issuer, access-certificate CA,
> national registrar) are fictional. Nothing here talks to a real wallet or rates a real vendor. Sources and their markers
> (✅ verified / 🟡 vendor claim / 🟠 secondary source / 🔮 forecast / ❌ open / 🧪 our measurement) are in
> [`../research.md`](../research.md).

You will work through five labs:

1. **SD-JWT VC** - reproduce the RFC 9901 disclosure digest, issue a PID as an SD-JWT VC (x5c, holder key in `cnf`, status
   reference, decoy digests), present only 2 claims with a key-binding JWT, verify it, and watch seven attacks get rejected.
2. **mdoc** - issue the same PID as an ISO/IEC 18013-5 mdoc (IssuerSignedItems, MSO, COSE_Sign1, DeviceAuth over an OpenID4VP
   SessionTranscript), compare sizes with SD-JWT VC, and watch four attacks get rejected.
3. **OpenID4VP verifier** - build a signed request (JAR, `x509_hash` client_id, `direct_post.jwt`, DCQL, registration
   certificate), let the simulated wallet authenticate the relying party, run the round trip in both formats, and break it six ways.
4. **Trust and revocation** - trusted lists, X.509 path validation, expired and CRL-revoked issuers; Token Status List spec
   vectors; revoke and suspend a credential; status list size vs revocation rate.
5. **Login vs KYC** - two registered intended uses; pairwise `sub`; the same account across both formats; a minimal KYC evidence
   record; the ID token a broker hands to the app; policy failures and a weak match without a personal administrative number.

**100 % local.** No API keys, no LLM, no GPU, no Docker, no root, no cloud account. The only network use is `pip install` of
three pinned packages (`cryptography`, `cbor2`, `pytest`). All cryptography is real: ES256 (ECDSA P-256 / SHA-256), RFC 9901
disclosure hashing, CBOR/COSE, X.509 chains and CRLs, an IETF Token Status List, ECDH-ES + AES-GCM response encryption.
Time: **~75-90 min**. Facilitator agenda and the measured results: [`../workshop-plan.md`](../workshop-plan.md).
Overview of the code: [`README.md`](README.md).

> The outputs below come from a **clean-clone verification run on 2026-12-21** (Linux x86_64, 8 vCPU, Python 3.13.5).
> The committed results in [`results/`](results/) are the full run of 2026-12-21.
> The structure is deterministic (fixed lab clock 2026-12-21T09:00Z, fixed demo keys), so every `[ok]` and
> `[rejected as expected]` line and every reason code will match. **Byte counts can move by a few bytes** between runs because
> ECDSA signatures and salts are random. For the same reason, **values derived from certificate bytes change on every run**:
> the `x509_hash:` client_id in Lab 3, the trusted-list `sha256=` prefixes in Lab 4, and `issuer_cert_sha256` and
> `presentation_sha256` in Lab 5. **Timings depend on your CPU**, so compare the ratios between steps, not the absolute ms.

## 1. Prerequisites

| What | Version | Check |
|---|---|---|
| git | any | `git --version` |
| Python | **3.10+** (tested on 3.13.5); `venv` module included | `python3 --version` |
| pip | any recent | `python3 -m pip --version` |
| Disk | ~50 MB (venv ~46 MB + clone) | `df -h .` |
| CPU | any; each lab finishes in under 1 s on a laptop | |
| Network | pypi.org, only during `pip install` | |

Linux and macOS work. On Windows use WSL2 or Git Bash (for `./run_all.sh`; the Python commands work in PowerShell too).

## 2. Setup (5 min)

Clean clone:

```bash
git clone https://github.com/vusatui/rnd-research
cd rnd-research/eudi-wallet-integration/workshop
```

Create a virtual environment and install the pinned dependencies:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # a few seconds: cryptography, cbor2, pytest
```

Nothing is installed globally. Check the versions:

```bash
python -c "import importlib.metadata as m; print(m.version('cryptography'), m.version('cbor2'), m.version('pytest'))"
```
```
51.0.1 6.3.0 9.2.0
```

Then run the tests as a smoke check (they run every lab and every edge case):

```bash
python -m pytest
```
```
........................................                                 [100%]
40 passed in 2.00s
```

**Checkpoint:** 40 tests pass. If you see `ModuleNotFoundError`, you are not in the activated `.venv` or not in the `workshop` folder.

Run every lab from the `workshop` folder (they import the shared `common/` package). Each lab prints a `[ok]` line for what
worked and a `[rejected as expected]` line for every attack it blocked, with a machine-readable reason code after `->`.

## 3. Lab 1 - SD-JWT VC: show only what is needed (15 min)

**Goal:** understand what a verifier checks in an SD-JWT VC presentation, and why holder binding matters.

Open [`ex1_sd_jwt_vc/sd_jwt_vc.py`](ex1_sd_jwt_vc/sd_jwt_vc.py) and the small implementation in [`common/sdjwt.py`](common/sdjwt.py).
Find where disclosures are hashed, where the KB-JWT is checked against `cnf`, `aud`, `nonce` and `sd_hash`. Run:

```bash
python ex1_sd_jwt_vc/sd_jwt_vc.py
```

Expected (clean-clone run, shortened in the timing section only):

```
== 1. RFC 9901 test vector: disclosure digest
  [ok]   decoded disclosure: ["_26bc4LT-ac6q2KI6cBW5es", "family_name", "Möbius"]
  [ok]   SHA-256 digest matches RFC 9901 section 4.2.3: X9yH0Ajrdm1Oij4tWso9UzzKJvPoDxwmuEcO3XAdRC0

== 2. Issue a PID as SD-JWT VC (ES256, x5c, cnf.jwk, status list reference)
  header : {"alg": "ES256", "typ": "dc+sd-jwt", "x5c": ["<issuer cert DER>"]}
  payload: {"iss": "https://pid-provider.demo.example", "iat": 1797843600, "nbf": 1797843600, "exp": 1805619600, "vct": "urn:eudi:pid:1", "_sd_alg": "sha-256", "address": {"_sd": ["9XZcE33X2-6HAg6z8tDY9bEdDgj2aOmsUYIAmL3jEDY", "Y4TT8876lxwNCtFfOMo8IQHeVg5Qh8V22LNTj6ocUko", "tY_PNXbImmaMMH75oOnwCZ3gwttFl8lVrLj3sXLJbgg"]}, "_sd": "[12 digests]", "status": {"status_list": {"idx": 7, "uri": "https://pid-provider.demo.example/status/1"}}}
  [ok]   selectively disclosable claims: 11 disclosures; top-level _sd has 12 digests incl. 3 decoys
  [ok]   credential size: 3370 bytes (issuer JWT 2486 + disclosures 884)

== 3. Holder presents only what a login needs, bound to this verifier and nonce (KB-JWT)
  [ok]   presentation size: 2929 bytes with 2 disclosures + KB-JWT
  [ok]   verifier sees: {"given_name": "Erika", "family_name": "Mustermann"}
  [ok]   issuer chain: CN=Demo PID Provider DS 01,O=Demo Member State,C=DE
  [ok]   full KYC presentation size: 3670 bytes

== 4. Attacks the verifier must reject
  [rejected as expected] tampered disclosure (family_name changed) -> bad_disclosure: a disclosure does not match any digest in the signed payload (tampered?)
  [rejected as expected] KB-JWT signed by another key (stolen credential) -> bad_holder_binding: KB-JWT not signed by the key in cnf (wrong holder key)
  [rejected as expected] KB-JWT stripped -> missing_kb: holder binding required but no KB-JWT present
  [rejected as expected] presentation replayed to another verifier (aud) -> bad_kb_aud: 'x509_hash:demo-verifier' != 'x509_hash:other'
  [rejected as expected] presentation replayed in a new session (nonce) -> bad_kb_nonce: nonce does not match this transaction (replay?)
  [rejected as expected] extra disclosure appended after KB-JWT (sd_hash) -> bad_kb_sd_hash: KB-JWT not bound to this exact presentation
  [rejected as expected] credential from an issuer not on the trusted list -> untrusted_issuer: chain does not end at a trust anchor on the trusted list

== 5. Timing on this machine (median of 200, ES256 via the cryptography package)
  [ok]   issue: median 0.145 ms, p95 0.159 ms
  [ok]   present_2_claims: median 0.119 ms, p95 0.132 ms
  [ok]   verify_2_claims: median 0.378 ms, p95 0.401 ms
  [ok]   verify_all_claims: median 0.414 ms, p95 0.441 ms

Lab finished in 0.231 s
```

How to read it: the issuer signs **digests**, not values, so the holder can drop any disclosure. The decoys make the number of
digests hide how many claims exist. The KB-JWT proves the presenter holds the key in `cnf`, and ties the presentation to this
verifier (`aud`), this session (`nonce`) and this exact set of disclosures (`sd_hash`).

**Checkpoint:** 7 `[rejected as expected]` lines, each with its own reason code.

**Try:**
- Look at the payload: which claim is *not* selectively disclosable, and why would `iss`, `vct` and `status` stay visible?
- Run it twice. Which byte counts change, and why?
- Skip one of the checks in `common/sdjwt.py` (for example the nonce check) and see which attack then succeeds. Undo it afterwards.

## 4. Lab 2 - mdoc: the same PID in CBOR/COSE (15 min)

**Goal:** see the second format every verifier must handle, and how it differs in size and holder binding.

Open [`ex2_mdoc_cbor/mdoc_lab.py`](ex2_mdoc_cbor/mdoc_lab.py) and [`common/mdoc.py`](common/mdoc.py). Run:

```bash
python ex2_mdoc_cbor/mdoc_lab.py
```

Expected (clean-clone run):

```
== 1. Issue the PID as mdoc (doctype eu.europa.ec.eudi.pid.1)
  [ok]   IssuerSignedItems: 11 elements, each tag-24 wrapped with a 16-byte random salt
  [ok]   MSO: version 1.0, SHA-256, 11 value digests, deviceKey EC2/P-256, validUntil 2027-03-21 09:00:00+00:00
  [ok]   issuerAuth: COSE_Sign1, alg ES256 (-7), x5chain (label 33) = PID Provider certificate
  [ok]   credential size (CBOR): 2490 bytes

== 2. Present 2 elements with DeviceAuth bound to the OpenID4VP session transcript
  [ok]   verifier sees: {'family_name': 'Mustermann', 'given_name': 'Erika'}
  [ok]   DeviceResponse size: 1800 bytes (base64url in vp_token: 2400 chars)
  [ok]   full KYC DeviceResponse size: 2698 bytes

== 3. Same claims, two formats: size on the wire (bytes)
  | subset | SD-JWT VC + KB | mdoc DeviceResponse (CBOR) | mdoc as base64url |
  |---|---|---|---|
  | 2 claims (login) | 2929 | 1800 | 2400 |
  | 7 claims (KYC) | 3355 | 2304 | 3072 |
  | all 11 claims | 3670 | 2698 | 3598 |

== 4. Attacks the verifier must reject
  [rejected as expected] element value changed after issuance -> bad_digest: element 'family_name' does not match the MSO (tampered?)
  [rejected as expected] DeviceResponse replayed into another session -> bad_device_auth: DeviceAuth does not verify for this session transcript (wrong device key or replay)
  [rejected as expected] DeviceAuth signed by another key (cloned credential) -> bad_device_auth: DeviceAuth does not verify for this session transcript (wrong device key or replay)
  [rejected as expected] mdoc from an issuer not on the trusted list -> untrusted_issuer: chain does not end at a trust anchor on the trusted list

== 5. Timing on this machine (median of 200)
  [ok]   issue: median 0.104 ms, p95 0.121 ms
  [ok]   present_2_claims: median 0.052 ms, p95 0.054 ms
  [ok]   verify_2_claims: median 0.339 ms, p95 0.384 ms
  [ok]   verify_all_claims: median 0.367 ms, p95 0.388 ms

Lab finished in 0.191 s
```

How to read it: mdoc is binary, so it is smaller than SD-JWT VC even when base64url-encoded for the `vp_token`. DeviceAuth plays
the role of the KB-JWT, and it is bound to the **session transcript**, which includes the client_id, nonce and response URI.

**Checkpoint:** the size table and 4 `[rejected as expected]` lines.

**Try:**
- Look at `session_transcript_oid4vp` in `common/mdoc.py`: which four values go in? What would happen if the nonce were left out?
- Why do a replay and a cloned key give the *same* reason code here, while SD-JWT VC tells them apart?
- Why are names different in the two formats (`birth_date` vs `birthdate`)? Lab 5 shows how the verifier copes.

## 5. Lab 3 - OpenID4VP verifier: request, consent, response (20 min)

**Goal:** build and validate an OpenID4VP 1.0 exchange with DCQL, and see that the wallet checks the verifier before the user sees anything.

Open [`ex3_oid4vp_verifier/verifier.py`](ex3_oid4vp_verifier/verifier.py) and [`common/oid4vp.py`](common/oid4vp.py). Find the
signed request object (JAR), the DCQL query, the registration certificate in `verifier_info`, and the encrypted response. Run:

```bash
python ex3_oid4vp_verifier/verifier.py
```

Expected (clean-clone run):

```
== 1. The verifier builds a signed request (JAR) with a DCQL query
  [ok]   JAR header: {"alg": "ES256", "typ": "oauth-authz-req+jwt", "x5c": "[1 cert, trust anchor excluded]"}
  [ok]   client_id: x509_hash:ggqYvtyS5MGFqh4SDSgvpQVoVJ7T2PJM4dcXMK0vktE
  [ok]   response_mode: direct_post.jwt (response encrypted to an ephemeral P-256 key, ECDH-ES + A128GCM)
  dcql_query: {"credentials": [{"id": "pid_sd_jwt", "format": "dc+sd-jwt", "meta": {"vct_values": ["urn:eudi:pid:1"]}, "claims": [{"path": ["issuing_country"]}, {"path": ["family_name"]}, {"path": ["given_name"]}, {"path": ["birthdate"]}, {"path": ["personal_administrative_number"]}]}, {"id": "pid_mdoc", "format": "mso_mdoc", "meta": {"doctype_value": "eu.europa.ec.eudi.pid.1"}, "claims": [{"path": ["eu.europa. ...
  [ok]   JAR size: 5253 bytes (in a cross-device flow the QR carries only client_id + request_uri)

== 2. The wallet authenticates the verifier before showing anything to the user
  [ok]   relying party: Demo Bank AG (DE)
  [ok]   registered intended use: login
  [ok]   asked for: birth_date, family_name, given_name, issuing_country, personal_administrative_number

== 3. Full round trip, once per format
  [ok]   pid_sd_jwt: verified: {"family_name": "Mustermann", "given_name": "Erika", "birth_date": "1964-08-12", "issuing_country": "DE", "personal_administrative_number": "DEMO-4711-0815"}
  [ok]   pid_sd_jwt: encrypted response: 4727 bytes POSTed to https://verifier.demo-bank.example/oid4vp/response
  [ok]   pid_mdoc: verified: {"family_name": "Mustermann", "given_name": "Erika", "birth_date": "1964-08-12", "issuing_country": "DE", "personal_administrative_number": "DEMO-4711-0815"}
  [ok]   pid_mdoc: encrypted response: 4133 bytes POSTed to https://verifier.demo-bank.example/oid4vp/response

== 4. Attacks and mistakes that must fail
  [rejected as expected] same encrypted response posted twice -> replay: this transaction (state/nonce) was already completed
  [rejected as expected] old vp_token replayed into a new transaction -> bad_kb_nonce: nonce does not match this transaction (replay?)
  [rejected as expected] KYC attributes requested under a 'login' registration -> over_asking: request asks for ['birth_place', 'expiry_date', 'nationality', 'resident_address'] beyond the registered intended use 'login'
  [rejected as expected] request signed with an access certificate from an unknown CA -> untrusted_issuer: chain does not end at a trust anchor on the trusted list
  [rejected as expected] registration certificate belongs to another RP -> registration_mismatch: registration certificate is for another relying party
  [rejected as expected] required claim the credential does not have (DCQL no match) -> no credential in the wallet satisfies a required credential set

== 5. End-to-end timing in one process (median of 100: request + wallet + response verification)
  [ok]   roundtrip_sd_jwt_vc: median 1.781 ms, p95 1.86 ms
  [ok]   roundtrip_mdoc: median 1.67 ms, p95 1.714 ms
  (no network, no user, no secure element: real flows are dominated by QR scanning, consent and HTTP round trips)

Lab finished in 0.381 s
```

How to read it: the DCQL query lists the same PID twice, once per format, so a wallet with either format can answer. The wallet
checks the access certificate, the registration certificate and the requested claims against the registered intended use. The
response is encrypted, so only this verifier can read it.

**Checkpoint:** both formats verified with the same five claims, and 6 `[rejected as expected]` lines.

**Try:**
- Why is `over_asking` caught by the **wallet**, not by the verifier? Who protects the user if a wallet skips this check?
- The JAR is ~5.2 kB. Why does a cross-device QR code not carry it directly?
- Find where the transaction is marked complete. What would break if the response endpoint accepted the same `state` twice?

## 6. Lab 4 - Trust and revocation (15 min)

**Goal:** validate issuer certificates against a trusted list and check whether a credential is still valid.

Open [`ex4_trust_revocation/trust_status.py`](ex4_trust_revocation/trust_status.py), [`common/pki.py`](common/pki.py) and
[`common/status_list.py`](common/status_list.py). Run:

```bash
python ex4_trust_revocation/trust_status.py
```

Expected (clean-clone run):

```
== 1. Trusted lists: what each party trusts
  [ok]   pid_providers: CN=Demo PID Provider Trust Anchor,O=Demo Member State,C=DE  sha256=7673fb22e212ca02...
  [ok]   wrpac_providers: CN=Demo WRPAC Provider CA,O=Demo Access CA,C=DE  sha256=850f86dcffbf4eed...
  [ok]   registrars: CN=Demo National Registrar Root,O=Demo Registrar,C=DE  sha256=a406d41789d97a90...
  [ok]   PID Provider DS certificate chains to: CN=Demo PID Provider Trust Anchor,O=Demo Member State,C=DE
  [ok]   path validation time: median 0.085 ms

== 2. Certificate-level failures
  [rejected as expected] issuer not on the PID Provider list -> untrusted_issuer: chain does not end at a trust anchor on the trusted list
  [rejected as expected] expired PID Provider certificate -> expired_certificate: CN=Demo PID Provider DS 00,O=Demo Member State,C=DE not valid at 2026-12-21T09:00:00+00:00
  [rejected as expected] PID Provider certificate revoked on the trust anchor's CRL -> revoked_certificate: serial 12761523827408127860 is on the CRL of CN=Demo PID Provider Trust Anchor,O=Demo Member State,C=DE
  -> a revoked or compromised issuer key takes down every credential it signed: that is what CRLs/trusted-list removal handle.

== 3. Token Status List: spec test vectors (draft-ietf-oauth-status-list-22, section 4)
  [ok]   bits=1 'eNrbuRgAAhcBXQ' -> bytes: b9a3  statuses 1001110111000101
  [ok]   bits=2 'eNo76fITAAPfAgc' -> bytes: c944f9  statuses 1,2,0,3,0,1,0,1,1,2,3,3

== 4. Revoke and suspend a credential, then verify again
  [ok]   idx 4242 VALID: presentation accepted
  [rejected as expected] idx 4242 SUSPENDED -> revoked_credential: status is SUSPENDED
  [rejected as expected] idx 4242 INVALID (revoked) -> revoked_credential: status is INVALID
  [ok]   caching: 50 more checks caused 0 extra fetches (ttl honoured)
  -> the verifier downloads the whole list; the issuer never learns which index (which person) was checked.

== 5. How big is a status list? (random revocations, seeded RNG, zlib level 9)
  | credentials | revoked | raw bitstring | zlib | base64url lst | decode+lookup |
  |---|---|---|---|---|---|
  | 10,000 | 0.1 % | 1,250 B | 48 B | 64 chars | 0.012 ms |
  | 10,000 | 1 % | 1,250 B | 186 B | 248 chars | 0.013 ms |
  | 10,000 | 5 % | 1,250 B | 521 B | 695 chars | 0.019 ms |
  | 100,000 | 0.1 % | 12,500 B | 265 B | 354 chars | 0.02 ms |
  | 100,000 | 1 % | 12,500 B | 1,420 B | 1,894 chars | 0.042 ms |
  | 100,000 | 5 % | 12,500 B | 4,632 B | 6,176 chars | 0.095 ms |
  | 1,000,000 | 0.1 % | 125,000 B | 2,221 B | 2,962 chars | 0.178 ms |
  | 1,000,000 | 1 % | 125,000 B | 13,950 B | 18,600 chars | 0.325 ms |
  | 1,000,000 | 5 % | 125,000 B | 45,066 B | 60,088 chars | 0.79 ms |
  -> index choice matters: the draft RECOMMENDS non-sequential or random indices and decoy entries so idx does not leak issuance order or list size.

Lab finished in 0.863 s
```

How to read it: there are two revocation levels. A **certificate** can be revoked or expire (CRL, trusted list), which affects every
credential that issuer signed. A **single credential** can be INVALID or SUSPENDED (status list). The verifier fetches the whole
list, so the issuer does not learn which person was checked; caching keeps that cheap.

**Checkpoint:** 3 certificate rejections, both spec vectors decoded, SUSPENDED and INVALID rejected, and the size table.

**Try:**
- Why does the list grow so much faster with the revocation *rate* than with the number of credentials?
- Move the lab clock: `EUDI_LAB_NOW=2027-06-01T00:00:00+00:00 python ex4_trust_revocation/trust_status.py`. The expired
  issuer certificate is now reported `not valid at 2027-06-01T00:00:00+00:00`. Credentials issued in the same run stay valid,
  because they are issued at the lab clock too; `tests/test_edge_cases.py::test_expired_credential` issues first and then moves
  the clock, and expects `expired_credential`.
- What is the privacy difference between a status list and asking the issuer online for each presentation (OCSP-style)?

## 7. Lab 5 - Login vs KYC (15 min)

**Goal:** separate login from KYC: different requests, registrations, outputs and storage.

Open [`ex5_login_kyc_flow/flow.py`](ex5_login_kyc_flow/flow.py) and [`common/policy.py`](common/policy.py) (`PURPOSES`, the
gate, `subject_key`). Run:

```bash
python ex5_login_kyc_flow/flow.py
```

Expected (clean-clone run):

```
== 1. Two registered intended uses, two different requests
  [ok]   login: required ['issuing_country', 'family_name', 'given_name', 'birth_date'] optional ['personal_administrative_number']
  [ok]   kyc: required ['family_name', 'given_name', 'birth_date', 'birth_place', 'nationality', 'resident_address', 'issuing_country'] optional ['personal_administrative_number', 'expiry_date']

== 2. First login with SD-JWT VC -> account created
  [ok]   login: {"sub": "6ZOGJzgNJ-vg5fW_XdRNYh1th1w2wVuOFneZvEGLV_M", "created": true, "match_strength": "strong", "kyc_done": false, "needs_step_up": false}
  [ok]   ID token the app receives from the broker: {"iss": "https://idp.demo-bank.example", "sub": "6ZOGJzgNJ-vg5fW_XdRNYh1th1w2wVuOFneZvEGLV_M", "aud": "online-banking-web", "nonce": "abc", "iat": 1797843600, "exp": 1797843900, "acr": "urn:demo:eudi:pid:high", "amr": ["eudi_wallet"], "kyc_verified": false}
  -> the app gets a pairwise sub, acr and amr; it does not get the PID attributes for a login.

== 3. Second login from the same person with mdoc -> same account
  [ok]   login: {"sub": "6ZOGJzgNJ-vg5fW_XdRNYh1th1w2wVuOFneZvEGLV_M", "created": false, "match_strength": "strong", "kyc_done": false, "needs_step_up": false}
  -> works only because both formats are normalised to the same data identifiers (birthdate vs birth_date, ...).

== 4. KYC with the 'kyc' registration -> minimal evidence record
  {
    "sub": "6ZOGJzgNJ-vg5fW_XdRNYh1th1w2wVuOFneZvEGLV_M",
    "purpose": "kyc",
    "verified_at": "2026-12-21T09:00:00+00:00",
    "credential_format": "dc+sd-jwt",
    "issuer": "CN=Demo PID Provider DS 01,O=Demo Member State,C=DE",
    "issuer_cert_sha256": "e2b56921ef5fcc5e50136cf1376f735a5739e46de37ec9e1be083b949f49182c",
    "assurance": "high (PID from a provider on the trusted list)",
    "status_checked": "VALID at verification time",
    "presentation_sha256": "344f25f4597dfe8e6bc61159e5e07f6952b380820c5165563cde257abcead1b9",
    "raw_presentation_stored": false,
    "attributes": {
      "family_name": "Mustermann",
      "given_name": "Erika",
      "birth_date": "1964-08-12",
      "birth_place": {
        "country": "DE",
        "locality": "Berlin"
      },
      "nationality": [
        "DE"
      ],
      "resident_address": "Heidestrasse 17, 51147 Koeln, DE",
      "issuing_country": "DE"
    },
    "retain_until_hint": "2031-12-20 (5 years after the relationship ends, AMLR Art. 77; recompute at exit)"
  }
  [ok]   bytes kept: evidence record 903 B vs encrypted presentation 5205 B (raw presentation not stored)
  [ok]   account now: {"sub": "6ZOGJzgNJ-vg5fW_XdRNYh1th1w2wVuOFneZvEGLV_M", "kyc": true, "match": "strong", "created_at": "2026-12-21T09:00:00+00:00"}

== 5. Policy failures
  [rejected as expected] KYC claims asked with the login registration (wallet refuses: over-asking) -> over_asking: request asks for ['birth_place', 'expiry_date', 'nationality', 'resident_address'] beyond the registered intended use 'login'
  [rejected as expected] verifier misconfigured, KYC response lacks place of birth (gate: missing claim) -> missing_claim: kyc needs ['birth_place']
  [rejected as expected] login response used for KYC (purpose mismatch) -> purpose_mismatch: response belongs to another intended use
  [rejected as expected] PID revoked by its provider (status list) -> revoked_credential: status is INVALID

== 6. A PID without personal_administrative_number (optional, Member-State specific)
  [ok]   first login: {"sub": "NCUfxh85wkLYk6x5Pf7ds0xUqtQsTcgDyufxpoEFT9c", "created": true, "match_strength": "weak", "kyc_done": false, "needs_step_up": false}
  [ok]   second login: {"sub": "NCUfxh85wkLYk6x5Pf7ds0xUqtQsTcgDyufxpoEFT9c", "created": false, "match_strength": "weak", "kyc_done": false, "needs_step_up": true}
  -> names + birth date are a weak key (marriage, transliteration, twins): link once, then step up or issue your own account credential.

== 7. Timing (median of 100 full login round trips incl. status check and gate)
  [ok]   login round trip: median 1.811 ms, p95 1.985 ms

Lab finished in 0.224 s
```

How to read it: login needs a stable, pairwise key, not identity attributes. KYC needs the due-diligence attributes, but the bank
keeps a small **evidence record** (who issued, what was checked, a hash of the presentation), not the raw presentation. The
`presentation_sha256` changes between runs because signatures are random. Without a personal administrative number the account
key falls back to names + birth date, and the second login is flagged `needs_step_up`.

**Checkpoint:** the same `sub` for SD-JWT VC and mdoc, the evidence record JSON, 4 policy rejections, and `needs_step_up: true`.

**Try:**
- What would a login look like if the app stored the PID attributes anyway? Which rule would that break?
- Change `subject_key` in `common/policy.py` so that a first strong login issues the bank's own account credential; how would
  later logins find the account?
- Which fields of the evidence record would your auditors ask for, and which would you drop?

## 8. Run everything and the tests

```bash
python -m pytest
```
```
........................................                                 [100%]
40 passed in 2.00s
```

Add `--save` to any lab to write `results/<lab>_output.txt` and `results/<lab>.json`. Or run the full check in a fresh,
separate venv (`.venv-check`, removed afterwards; your `.venv` is untouched):

```bash
./run_all.sh
```
```
ex1_sd_jwt_vc/sd_jwt_vc.py 330 ms
ex2_mdoc_cbor/mdoc_lab.py 309 ms
ex3_oid4vp_verifier/verifier.py 513 ms
ex4_trust_revocation/trust_status.py 980 ms
ex5_login_kyc_flow/flow.py 341 ms
40 passed in 2.01s
pytest 2256 ms
wrote results/summary.json
```

(Timings from our committed run; yours will differ. `run_all.sh` rewrites the files in `results/`; restore them with
`git checkout results/` if you want a clean tree.)

## 9. Timing for a 75-90 minute workshop

| Block | Minutes |
|---|---|
| Setup + tests | 5 |
| Lab 1 SD-JWT VC | 15 |
| Lab 2 mdoc | 15 |
| Lab 3 OpenID4VP verifier | 20 |
| Lab 4 Trust and revocation | 15 |
| Lab 5 Login vs KYC | 15 |
| Wrap-up | 5 |

## 10. Stretch exercises

- Add an `age_over_18` purpose with its own registration and DCQL query in `common/policy.py` and Lab 5.
- Make the verifier accept `x5u` + `x5t#S256` issuer headers (the amended CIR's style for PID SD-JWT VCs) next to `x5c`.
- Implement the identifier-list (revocation list) mechanism next to the Token Status List.
- Add `transaction_data` to the request for a payment confirmation, and check that the wallet binds it into the KB-JWT / DeviceAuth.
- Change `policy.subject_key` so the bank issues its own account credential after KYC.
- Write a pytest for one of your changes and run `python -m pytest`.

## 11. Troubleshooting

| Symptom | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'common'` | run the labs from the `workshop` folder (`cd rnd-research/eudi-wallet-integration/workshop`) |
| `ModuleNotFoundError: No module named 'cryptography'` / `'cbor2'` / `'pytest'` | activate the venv (`. .venv/bin/activate`) and run `pip install -r requirements.txt` |
| `python3 -m venv` fails with "ensurepip is not available" | install the venv package (Debian/Ubuntu: `sudo apt install python3-venv`) or use another Python 3.10+ |
| `pip install` fails with a network or proxy error | set your proxy (`HTTPS_PROXY`) or use an internal package index; only three packages are needed |
| `python: command not found` | the venv is not activated, or use `python3` |
| Byte counts differ from this guide by a few bytes | expected: ECDSA signatures and salts are random; compare the structure and the reason codes |
| `client_id`, `sha256=` prefixes or `*_sha256` hashes differ from this guide | expected: they are hashes of certificates or presentations whose ECDSA signatures are random |
| Timings differ from this guide | expected: they depend on your CPU and load; compare ratios between steps |
| A lab stops with a traceback instead of `[rejected as expected]` | you changed code in a "Try" step; restore it with `git checkout -- .` in the `workshop` folder |
| `./run_all.sh: Permission denied` | run `bash run_all.sh` |
| `git status` shows modified files in `results/` | you ran a lab with `--save` or `./run_all.sh`; restore with `git checkout results/` |

## 12. Cleanup

```bash
deactivate                 # leave the virtual environment
cd ../..                   # back to rnd-research/
rm -rf eudi-wallet-integration/workshop/.venv
```

Nothing was installed globally, and no keys or accounts were used. To remove everything, delete the cloned `rnd-research` folder.
