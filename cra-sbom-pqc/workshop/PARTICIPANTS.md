# Participant guide: CRA reporting, SBOM and the post-quantum plan

> **General information, not legal advice.** Nothing here is a conformity assessment or a compliance certificate. The
> sample product, **acme-gateway**, is fictional and **deliberately outdated**: it has known vulnerabilities on purpose,
> so never deploy it. The scripts are teaching tools that show *mechanisms and failure modes*. Whether a product is in
> scope of the CRA, who the manufacturer is and what "aware" means are questions for counsel. Sources and their
> markers (✅ verified / 🟡 vendor claim / 🟠 secondary source / ❌ open / 🧪 our measurement / 🔮 forecast) are in
> [`../research.md`](../research.md).

You will work through five labs:

1. **SBOM and its gaps** (CRA Annex I Part II(1)): generate a CycloneDX SBOM with **syft**, score it against BSI
   TR-03183-2 v2.1.0 and the CISA 2026 minimum elements, enrich it only with facts you can derive, score it again.
2. **Scan, KEV, VEX**: scan with **grype** and **osv-scanner**, compare them, find the known-exploited (CISA KEV)
   finding, write **OpenVEX** candidates for unused dependencies and measure the effect.
3. **The 24-hour clock** (CRA Art. 14): compute the early warning / notification / final report deadlines, draft the
   three submissions from the KEV finding, optionally let a free model write the customer advisory and see what the
   fact guard flags.
4. **Crypto inventory** (CBOM): find quantum-vulnerable cryptography in the sample, emit a CycloneDX 1.6 CBOM, rank
   assets with Mosca's inequality and watch the ranking change with Z.
5. **Hybrid ML-KEM in TLS 1.3**: measure the bytes of classical, hybrid and pure post-quantum key exchange with OpenSSL
   3.5, break interoperability on purpose, and compare ML-DSA certificate sizes.

Free OpenRouter models only, for **one optional request** in Lab 3. Everything else runs offline, apart from the scanner
downloads and their vulnerability databases. Time: **~2 h** (a 75-minute short path is marked below). Facilitator agenda
and the measured results: [`../workshop-plan.md`](../workshop-plan.md). Overview of the code: [`README.md`](README.md).

> The outputs below come from a clean-clone verification run on **2026-11-23** (Linux x86_64, Python 3.13, OpenSSL
> 3.5.7, syft 1.57.1, grype 0.121.3 with a DB built 2026-11-22, osv-scanner 2.7.1). The committed results in
> [`results/`](results/) are from 2026-11-16 (grype DB of 2026-11-15) and are what the talk quotes. **Vulnerability
> counts change whenever the databases change**, so your numbers will differ: the 156 findings of the talk were 158 a
> week later. Labs 1, 3 (without `--llm`) and 4 are deterministic. The handshake times in Lab 5 are dominated by process
> start and are not latency claims.

## 1. Prerequisites

| What | Version | Check |
|---|---|---|
| git | any | `git --version` |
| Python | **3.10+** | `python3 --version` |
| curl, network | only for `setup_tools.sh`, the grype DB download, osv-scanner and the live KEV cross-check (Lab 2) | `curl --version` |
| OpenSSL | **3.5+** for Lab 5 (ML-KEM / ML-DSA are built in from 3.5). Labs 1-4 do not need it | `openssl version` |
| Disk | ~100 MB for the venv, ~250 MB for the three scanners in `.tools/`, plus a few GB for the grype vulnerability DB in `~/.cache/grype` | `df -h ~` |
| OS | Linux or macOS, amd64 or arm64 (the scanner installer handles these). Windows: use WSL | `uname -sm` |
| OpenRouter key | free account; **only** `draft.py --llm` in Lab 3 needs it | see below |

### Get a free OpenRouter key (optional)

1. Sign up at <https://openrouter.ai>, open <https://openrouter.ai/keys>, create a key. No credit card is needed for `:free` models.
2. **Use free models only** (ids ending in `:free`). The default, `nvidia/nemotron-3.5-lightning:free`, is free; nothing in
   this workshop needs a paid model.
3. Never commit the key. It goes into `workshop/.env`, which is git-ignored, or into the `OPENROUTER_API_KEY` environment variable.

### Know your free quota

From the [OpenRouter limits page](https://openrouter.ai/docs/api-reference/limits): free models allow **20 requests/min**,
plus **50 requests/day** if you have bought fewer than 10 credits in total, or **1,000/day** if you have bought at least 10.
The daily counter resets at 00:00 UTC. The client in `common/llm.py` throttles itself to 18 requests/min.

| Part | LLM requests |
|---|---|
| Setup, tests, Labs 1, 2, 4, 5, `cra_clock.py`, `draft.py` without `--llm` | 0 |
| Lab 3: `draft.py --llm` | 1 per run |
| **Whole workshop** | **1** (or 0 if you skip the optional step) |

## 2. Setup (10 min)

```bash
git clone https://github.com/vusatui/rnd-research.git
cd rnd-research/cra-sbom-pqc/workshop
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt       # ~10 s: pytest, python-dotenv, openai, cyclonedx-python-lib
python -m pytest -q tests             # offline: no network, no key, no scanners needed
./setup_tools.sh                      # ~1 min: syft, grype, osv-scanner into ./.tools/bin (no root), then the grype DB
python -m pytest -q tests             # again: now the syft test runs too
```

Expected:

```
..................s                                                      [100%]
18 passed, 1 skipped in 0.96s

[info] installed .../cra-sbom-pqc/workshop/.tools/bin/grype
Vulnerability database updated to latest version!
syft: syft 1.57.1
grype: grype 0.121.3
osv-scanner: osv-scanner version: 2.7.1
OpenSSL 3.5.7 9 Jun 2026 (Library: OpenSSL 3.5.7 9 Jun 2026)

...................                                                      [100%]
19 passed in 2.04s
```

The 19 offline tests cover the SBOM field check and enrichment, the VEX candidate logic and OpenVEX shape, the CRA
clock (8 tests, including month-end and naive-datetime edge cases), the advisory fact guard, the crypto rules, the
Mosca ranking, CBOM schema validation and the ML-KEM sizes. The skipped one needs `syft` and runs after
`setup_tools.sh`. Two tests call your local `openssl` and skip themselves if it is older than 3.5.

The scripts find the scanners in `./.tools/bin` first, then on your `PATH`, so you do not need to change `PATH`.

Optional, only for the LLM step in Lab 3:

```bash
cp .env.example .env                  # then put your key into OPENROUTER_API_KEY=
python check_quota.py                 # free requests left today
python list_free_models.py            # current free models
```

Expected:

```
free-model requests today (UTC day): used 0 / limit 1000 -> remaining 1000
this workshop needs at most 1 request (ex3_reporting/draft.py --llm); see PARTICIPANTS.md
...
nvidia/nemotron-3.5-lightning:free                           ctx= 1000000
...
```

`.env` options (see [`.env.example`](.env.example)):

| Variable | Meaning |
|---|---|
| `OPENROUTER_API_KEY` | your key (required only for `draft.py --llm`) |
| `CHAT_MODEL` | the free model; default `nvidia/nemotron-3.5-lightning:free`. Pick another `:free` id from `list_free_models.py` if it vanished |
| `OPENROUTER_RPM` | client-side throttle, default 18 requests/min |

Intermediate files go to `out/` (git-ignored). **Labs 1, 2, 4 and 5 also write date-stamped files into `results/`**
(`ex1_sbom_<date>.json` and so on). On any day other than 2026-11-16 they appear next to the committed ones; on that day
they overwrite them, and `git checkout results/` restores them.

## 3. Lab 1 - SBOM and its gaps (25 min, syft)

**Goal:** see what a good generator produces out of the box, which fields the yardsticks want, and which fields only
the manufacturer can fill. The CRA itself only asks for an SBOM "in a commonly used and machine-readable format covering
at the very least the top-level dependencies" (Annex I Part II(1)); BSI TR-03183-2 and the CISA 2026 minimum elements
are much more detailed. The CRA does not name a field list or a format.

```bash
python ex1_sbom/run_sbom.py
```

Expected (shortened; ~1 s):

```
syft 1.57.1: 74 components in 1.2 s, CycloneDX 1.7

=== BEFORE (raw syft output) ===
components checked: 72
...
BSI TR-03183-2 v2.1.0 (per component)
  component creator with e-mail or URL                      0/72    0.0%
  dependency relationships present                         20/72   27.8%
  SHA-512 hash of the deployable                            0/72    0.0%
  source-code URI                                           0/72    0.0%
...
=== AFTER enrich.py ({'hashes_added': 66, 'uris_added': 66}) ===
...
  SHA-512 hash of the deployable                           66/72   91.7%
  URI of the deployable form                               66/72   91.7%
...
summary % before: {'CRA Annex I Part II(1)': 100.0, 'BSI TR-03183-2 v2.1.0 (SBOM-level)': 75.0, 'BSI TR-03183-2 v2.1.0 (per component)': 46.6, 'CISA 2026 Minimum Elements (SBOM-level)': 50.0, 'CISA 2026 Minimum Elements (per component)': 47.9}
summary % after:  {'CRA Annex I Part II(1)': 100.0, 'BSI TR-03183-2 v2.1.0 (SBOM-level)': 100.0, 'BSI TR-03183-2 v2.1.0 (per component)': 67.0, 'CISA 2026 Minimum Elements (SBOM-level)': 87.5, 'CISA 2026 Minimum Elements (per component)': 70.8}
```

It writes `out/sbom.cdx.json`, `out/sbom.spdx.json`, `out/sbom.enriched.cdx.json` and `results/ex1_sbom_<date>.json`.

**What to observe:**
- The minimal CRA reading is met by the raw output (100 %). The detailed yardsticks are not: about half of the
  per-component fields are empty.
- `enrich.py` adds only facts that can be derived: the SHA-512 `integrity` and the `resolved` URL from the npm lockfile,
  an SBOM author you declare, a lifecycle phase and a `compositions` statement. That lifts BSI per-component coverage
  from 46.6 % to 67.0 %.
- **Still 0 %: component creator / producer and source-code URI.** No tool can invent who made a package or where its
  source lives; that needs registry metadata at build time or manual curation. A name without an e-mail or URL is not
  a "creator" for BSI (see `test_name_without_contact_is_not_a_creator`).
- The six components without a hash are the five Python packages (`sample_app/py/requirements.txt` pins versions but
  has no hashes) and the web app itself, which is not a downloaded package.

**Read:** [`ex1_sbom/check_sbom.py`](ex1_sbom/check_sbom.py) (which yardstick wants which field) and
[`ex1_sbom/enrich.py`](ex1_sbom/enrich.py). **Stretch:** add `--hash` pins to the Python requirements (or a
`pip-compile --generate-hashes` lockfile) and see whether the generator picks them up.

## 4. Lab 2 - Two scanners, the KEV hit and VEX (25 min, grype + osv-scanner, network)

**Goal:** a scanner finding is not a reporting decision. Compare two engines, find the one finding that matters for
CRA Art. 14 (actively exploited), and see what a VEX statement does and does not do.

### 2a. Scan and compare (10 min)

```bash
python ex2_vuln_vex/scan.py           # needs Lab 1 first; ~20 s
```

Expected (shortened; your counts depend on today's databases):

```
{
  "date": "2026-11-23",
  "grype_db_built": "2026-11-22T06:19:59Z",
  "grype": {
    "matches": 158,
    "vulnerable_packages": 15,
    "by_severity": { "High": 81, "Critical": 16, "Medium": 50, "Low": 11 },
    ...
  "osv_scanner": { "vulnerable_packages": 18, "distinct_ids_incl_aliases": 418, "vulns": 215 },
  "package_overlap": { "both": 15, "grype_only": [], "osv_only": [ ["certifi", "2026.7.22"], ["idna", "2.9.0"], ["urllib3", "1.26.9"] ] },
  "id_overlap": { "both": 228, "grype_only": 0, "osv_only": 190 },
  "known_exploited": [
    { "package": "pillow@8.1.0", "advisory": "GHSA-j7hp-h8jx-5ppr", "cve": "CVE-2023-4863",
      "kev_date_added": "2023-09-13", "kev_product": "Google Chromium WebP", "fix": ["10.0.1"], "in_live_kev": true }
  ]
}
```

The committed run of 2026-11-16 had 156 grype matches (16 critical, 79 high); the talk quotes those numbers.

**What to observe:**
- grype scans the SBOM; osv-scanner reads the lockfiles directly. osv-scanner reports three extra packages (transitive
  Python dependencies that syft did not list from a plain `requirements.txt`), and counts advisories under more IDs
  (CVE, GHSA, PYSEC aliases). "How many vulnerabilities do we have" depends on the tool and the counting.
- Of ~150 findings, exactly one is in the CISA Known Exploited Vulnerabilities catalogue: Pillow's WebP bug. `in_live_kev`
  is a cross-check against the live CISA JSON feed; if the download fails it prints a note and shows `null`.
- KEV listing is a strong signal, not the legal test. Whether this is an "actively exploited vulnerability contained in
  the product" for Art. 14 depends on your exposure, which a scanner cannot know.

### 2b. VEX candidates and their effect (10 min)

```bash
python ex2_vuln_vex/vex.py            # ~5 s
```

Expected:

```
{
  "date": "2026-11-23",
  "candidates": [ "pkg:pypi/pyyaml@5.3.1", "pkg:pypi/requests@2.25.0", "pkg:pypi/jinja2@2.11.2",
                  "pkg:npm/lodash@4.17.15", "pkg:npm/minimist@1.2.0", "pkg:npm/express@4.17.1" ],
  "vex_statements": 19,
  "grype_matches_before": 158,
  "grype_matches_after_vex": 139,
  "kev_matches_before": 1,
  "kev_matches_after_vex": 1,
  "still_affected_packages": [ "body-parser@1.19.0", ..., "pillow@8.1.0", ... ]
}
```

**What to observe:**
- The check is deliberately simple: a declared direct dependency that no first-party file imports becomes a
  `not_affected` candidate with justification `vulnerable_code_not_in_execute_path`. 19 statements remove 19 findings.
- The KEV finding stays (Pillow *is* imported). VEX lowers noise; it does not make the real problem go away.
- Look at `still_affected_packages`: `express` is a candidate, but `body-parser`, `send` and `serve-static` (its
  dependencies) still show. The script says nothing about transitive dependencies, dynamic imports or plugins.
- A VEX statement is a **claim by the manufacturer**. Open `out/acme-gateway.openvex.json` and decide which statements
  you would sign with your name. The script only proposes; a human decides.

**Read:** [`ex2_vuln_vex/scan.py`](ex2_vuln_vex/scan.py), [`ex2_vuln_vex/vex.py`](ex2_vuln_vex/vex.py).

## 5. Lab 3 - The 24-hour clock and the three submissions (25 min, 0-1 requests)

**Goal:** the CRA Art. 14 deadlines are simple arithmetic; deciding *when you became aware* and *what you can say* is
not. For an actively exploited vulnerability: early warning within **24 hours** of becoming aware, a vulnerability
notification within **72 hours**, and a final report no later than **14 days after a corrective or mitigating measure
is available**. For a severe incident: 24 h, 72 h, and a final report within **one month** after the 72-hour
notification. These obligations apply from 11 September 2026 (Art. 71(2)). The script counts calendar hours, not
working hours.

### 3a. The clock (5 min, offline)

```bash
python ex3_reporting/cra_clock.py vulnerability --aware 2026-11-16T09:00:00Z --now 2026-11-17T10:00:00Z --corrective 2026-11-18T15:00:00Z
python ex3_reporting/cra_clock.py incident --aware 2026-11-16T09:00:00Z --now 2026-11-17T10:00:00Z
```

Expected:

```
now: 2026-11-17T10:00:00+00:00
  early_warning  due 2026-11-17T09:00:00+00:00   OVERDUE      -0d 01h 00m
  notification   due 2026-11-19T09:00:00+00:00   open         1d 23h 00m
  final_report   due 2026-12-02T15:00:00+00:00   open         15d 05h 00m
now: 2026-11-17T10:00:00+00:00
  early_warning  due 2026-11-17T09:00:00+00:00   OVERDUE      -0d 01h 00m
  notification   due 2026-11-19T09:00:00+00:00   open         1d 23h 00m
  final_report   due -                           NOT STARTED (clock starts when the 72 h incident notification is submitted)
```

Try `--sent-early-warning 2026-11-17T08:30:00Z` (state becomes `SENT ON TIME`), drop `--corrective` (the final
report clock has not started), or give a time without `Z` (rejected on purpose: reading it as your machine's local time would silently shift every deadline).
`python ex3_reporting/cra_clock.py --help` lists all options.

### 3b. Draft the submissions (10 min, offline)

```bash
python ex3_reporting/draft.py
```

Expected (shortened; also written to `out/cra_drafts.json`):

```
{
  "finding": { "package": "pillow@8.1.0", "advisory": "GHSA-j7hp-h8jx-5ppr", "cve": "CVE-2023-4863", ... },
  "clock": [ { "step": "early_warning", "due_utc": "2026-11-17T09:00:00+00:00", "state": "SENT ON TIME", ... }, ... ],
  "early_warning": {
    "type": "early_warning_actively_exploited_vulnerability",
    "legal_basis": "Regulation (EU) 2024/2847 Art. 14(2)(a)",
    ...
    "member_states_where_product_is_available": [ "DE", "NL" ],
    "exploitation_evidence": "listed in CISA KEV since 2023-09-13 (Google Chromium WebP); our own exposure assessment: PENDING",
  ...
  "vulnerability_notification": { "legal_basis": "Art. 14(2)(b)", ... },
  "final_report": { "legal_basis": "Art. 14(2)(c)", "corrective_measure_available_utc": "2026-11-18T15:00:00+00:00", ... }
}
```

It takes the KEV finding from the newest `results/ex2_scan_*.json`. The fields follow the **legal minimum** content of
each submission in Art. 14(2); they are **not** the form of ENISA's Single Reporting Platform, whose fields we could not
verify (marked ❌ in `../research.md`). The product details are fictional.

### 3c. Optional: let a free model write the customer advisory (5 min, 1 request)

Art. 14(8) asks the manufacturer to inform impacted users. A model can draft that text, but it tends to add things.

```bash
python ex3_reporting/draft.py --llm   # needs OPENROUTER_API_KEY; exactly one free-model request
```

Expected (wording varies on every run; this is one real run on 2026-11-23):

```
  "user_advisory_llm": "**Security Advisory**\n\nA critical vulnerability (CVE-2023-4863) affects the pillow image processing library version 8.1.0. This vulnerability is currently being actively exploited in the wild.\n\nThe flaw allows remote code execution via crafted WebP image files. To reduce risk immediately, block all WebP image uploads ...",
  "user_advisory_model": "nvidia/nemotron-3.5-lightning:free",
  "user_advisory_unsupported_claims": [ "critical", "remote code execution", "immediately" ]
```

**What to observe:** the prompt says "use only these facts, add nothing", and the model still inflated severity
("critical", "remote code execution") with words that are not in the facts. The fact guard is a keyword check against
the input facts, not a proof: it catches words, not meaning. In our runs it flagged severity inflation in 4 of 4 runs
on 2026-11-16 and again here; a small sample on one free model. A person signs the advisory, not the model.

**Read:** [`ex3_reporting/cra_clock.py`](ex3_reporting/cra_clock.py) and its tests in
[`tests/test_labs.py`](tests/test_labs.py) (month-end: one month after 31 January is the end of February in our
implementation; a legal reading may differ). **Stretch:** model the double reporting when the same event is also a
NIS2 incident.

## 6. Lab 4 - Crypto inventory and ranking (25 min, offline)

**Goal:** you cannot migrate what you have not found, and you cannot prioritise without business context. Mosca's
inequality (a common planning heuristic, not a standard): if **X** (years the secret or trust must hold) + **Y**
(years the migration takes) > **Z** (years until a cryptographically relevant quantum computer), you are already late.
Z is a 🔮 forecast; nobody knows it, so the script takes several values.

```bash
python ex4_crypto_inventory/scan_crypto.py --z 8,12,15
```

Expected:

```
32 findings in 5 files; CBOM components: 13

  RSA                          broken-by-Shor         8
  ECDSA                        broken-by-Shor         2
  ECDH                         broken-by-Shor         5
  EC key (NIST P-curve)        broken-by-Shor         5
  Ed25519                      broken-by-Shor         1
  X25519                       broken-by-Shor         3
  MD5                          classically-broken     1
  SHA-1                        classically-broken     1
  SHA-256 / HMAC-SHA-256       grover-halved          3
  AES-256-GCM                  grover-halved          1
  TLS 1.2 allowed              n/a                    2

Quantum-vulnerable, ranked by X+Y (years); verdict for Z = [8, 12, 15]:
  X=10   Y=5   Z=8:MIGRATE NOW Z=12:MIGRATE NOW Z=15:plan        device identity key (firmware manifest signing)  [RSA; 1 loc]
  X=10   Y=5   Z=8:MIGRATE NOW Z=12:MIGRATE NOW Z=15:plan        firmware manifest signature  [RSA; 1 loc]
  X=12   Y=3   Z=8:MIGRATE NOW Z=12:MIGRATE NOW Z=15:plan        session key agreement device<->cloud (telemetry with customer data)  [EC key (NIST P-curve), ECDH; 3 loc]
  X=12   Y=2   Z=8:MIGRATE NOW Z=12:MIGRATE NOW Z=15:plan        public TLS key exchange (harvest-now-decrypt-later exposure)  [EC key (NIST P-curve), ECDH; 1 loc]
  X=5    Y=4   Z=8:MIGRATE NOW Z=12:plan        Z=15:plan        legacy pairing service  [EC key (NIST P-curve), ECDH, ECDSA, RSA; 4 loc]
  X=0.25 Y=2   Z=8:plan        Z=12:plan        Z=15:plan        public TLS endpoint (RSA-2048 leaf)  [RSA; 2 loc]
  ...
  X=0.1  Y=1   Z=8:plan        Z=12:plan        Z=15:plan        operator session tokens (JWT RS256)  [RSA; 2 loc]
```

It writes `out/cbom.cdx.json` (validated against the CycloneDX 1.6 schema by the tests) and `results/ex4_inventory_<date>.json`.

**What to observe:**
- The scanner is "a grep with opinions" over source and config files. It finds declared use; it does not see crypto
  inside binaries, third-party libraries, TLS terminators or HSMs.
- MD5 and SHA-1 are broken today, quantum or not. AES-256 and SHA-256 stay fine (Grover halves the security level).
- The **X and Y values are fictional** and live in [`ex4_crypto_inventory/assets.json`](ex4_crypto_inventory/assets.json):
  a scanner cannot know how long a secret must hold. Re-run with `--z 5,10,20` and watch the backlog reorder. At Z = 8,
  12 and 15 there are 5, 4 and 0 "migrate now" assets: the date you assume decides the plan, so write it down.
- The long-lived firmware signing key, not the public TLS endpoint, comes first: devices that cannot be updated in the
  field need the longest lead time.

**Read:** [`ex4_crypto_inventory/rules.py`](ex4_crypto_inventory/rules.py). **Stretch:** add a rule for something the
scanner misses (for example `DSA` or `3DES`), give it an asset entry and a test.

## 7. Lab 5 - Hybrid ML-KEM and post-quantum certificates (25 min, OpenSSL 3.5+)

**Goal:** measure what hybrid key exchange (X25519MLKEM768: X25519 + ML-KEM-768 from FIPS 203) costs on the wire, and
see the two ways a migration breaks. Everything runs against `openssl s_server` on localhost with throw-away keys in `out/pki/`.

```bash
python ex5_pqc_tls/pqc_tls_lab.py --n 30    # ~15 s; use --n 5 for a quick look
```

Expected (shortened):

```
OpenSSL 3.5.7 9 Jun 2026 (Library: OpenSSL 3.5.7 9 Jun 2026) | n=30 | `openssl version` process baseline 3.5 ms

A. handshake cost (bytes are per handshake, whole TCP session incl. close)
cert       client groups      ok     negotiated           c->s   s->c     ms
RSA-2048   X25519             30/30  X25519, 253 bits      330   1404   13.6
...
ECDSA-P256 X25519MLKEM768     30/30  X25519MLKEM768       1506   1878   11.5
...
ML-DSA-65  X25519             30/30  X25519, 253 bits      330   9161   13.2
ML-DSA-65  X25519MLKEM768     30/30  X25519MLKEM768       1506  10275   12.9
...
B. interop
  {"server": "classical-only (groups=X25519)", "client": "client default (offers hybrid + X25519 shares)", "ok": "5/5", "negotiated": "X25519, 253 bits", ...}
  {"server": "classical-only (groups=X25519)", "client": "client offers ONLY X25519MLKEM768", "ok": "0/5", "negotiated": null, "err": ["...ssl/tls alert handshake failure...SSL alert number 40"]}
  {"server": "classical-only (groups=X25519)", "client": "client offers X25519MLKEM768:X25519", "ok": "5/5", ...}
  {"server": "OpenSSL 3.5 default groups", "client": "client offers ONLY MLKEM768 (pure ML-KEM)", "ok": "0/5", ...}
  {"server": "OpenSSL 3.5 default groups", "client": "client offers ONLY SecP256r1MLKEM768", "ok": "0/5", ...}

C. sizes (bytes)
  ECDSA-P256  {'public_key_der_bytes': 91, 'signature_bytes': 70, 'self_signed_cert_der_bytes': 385}
  ML-DSA-44   {'public_key_der_bytes': 1334, 'signature_bytes': 2420, 'self_signed_cert_der_bytes': 3981}
  ML-DSA-65   {'public_key_der_bytes': 1974, 'signature_bytes': 3309, 'self_signed_cert_der_bytes': 5510}
  ML-DSA-87   {'public_key_der_bytes': 2614, 'signature_bytes': 4627, 'self_signed_cert_der_bytes': 7468}
  ML-KEM-768  {'public_key_der_bytes': 1206, 'ciphertext_bytes': 1088, 'shared_secret_bytes': 32}
  ...
D. probe
  {"endpoint_cert": "RSA-2048", "default_client_negotiated_group": "X25519MLKEM768", "certificate_signature_type": "rsa_pss_rsae_sha256"}
  ...
```

Client-side byte counts are stable for a given OpenSSL version. Server-flight bytes moved by up to ~100 B between our
runs (for example ECDSA-P256 with X25519: 772 and 840 B), so compare orders of magnitude, not single bytes. The
millisecond column depends on your machine.

**What to observe:**
- Hybrid adds about **1.2 kB** to the ClientHello (330 -> 1506 B) and about **1.1 kB** to the server flight. Hybrid
  key exchange is a cheap first pilot; OpenSSL 3.5 already negotiates it by default.
- **Part B is the important one.** A client that offers *only* the hybrid group fails against a classical-only server
  (0/5, alert 40), while a default client falls back and works. A default OpenSSL 3.5 server does not accept a client
  that offers only pure ML-KEM or only SecP256r1MLKEM768. Strict "PQ only" policies break connections; keep a fallback.
- Post-quantum **signatures** are the heavy part: an ML-DSA-65 certificate is ~5.5 kB versus 385 B for ECDSA-P256, and
  that is one self-signed certificate. A real chain has more than one.
- These are localhost tests between two OpenSSL processes. We did not test browsers, middleboxes, load balancers or
  old clients.

**Read:** [`ex5_pqc_tls/pqc_tls_lab.py`](ex5_pqc_tls/pqc_tls_lab.py). **Stretch:** point the probe (part D) at a test
endpoint you control and see which group it negotiates.

## 8. Timing for a 2-hour workshop

| Min | Block | Short path (75 min) |
|---|---|---|
| 0-10 | Setup (section 2); start `pip install` and `./setup_tools.sh` before the session | same |
| 10-35 | Lab 1: SBOM and its gaps | 10 min: run it, read the "still 0 %" rows |
| 35-60 | Lab 2: scan, KEV, VEX | 15 min: 2a + 2b, skip signing the VEX |
| 60-85 | Lab 3: clock, drafts, optional `--llm` | 15 min: 3a + 3b; facilitator shows 3c |
| 85-110 | Lab 4: crypto inventory and ranking | 10 min: run it at two Z values |
| 110-135 | Lab 5: hybrid ML-KEM | 10 min: `--n 5`, read part B |
| 135-140 | Wrap-up: fill the 90-day plan from [`../talk-outline.md`](../talk-outline.md) | 5 min |

Nobody needs a key: the facilitator can run `draft.py --llm` once on a projector, or show the committed
[`results/ex3_draft_llm_output.json`](results/ex3_draft_llm_output.json).

## 9. What to try next

- Generate the SBOM from a real build of your own service and run `ex1_sbom/check_sbom.py` on it; the fields that stay
  empty are your curation backlog.
- Add an SPDX 3.0.1 output and check it against BSI's mapping.
- Run the 24-hour drill from the talk: pick one real scanner finding, pretend it is actively exploited, and find out
  who submits the early warning, with which account and which text.
- Replace the regex inventory with a dependency-aware tool (the comparison lists options) and compare what each finds.
- Read [`../comparison.md`](../comparison.md) for the tool and option comparison and [`../research.md`](../research.md)
  for the sources (CRA text, BSI TR-03183-2, CISA 2026 minimum elements, NIST FIPS 203/204/205, NIST IR 8547, the EU PQC roadmap).

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `syft not found: run ./setup_tools.sh ...` (or `grype`, `osv-scanner`) | run `./setup_tools.sh` from `workshop/`. It installs into `./.tools/bin`; the scripts look there first |
| `setup_tools.sh` fails with `curl: (22)` or a GitHub rate limit | needs network access to `raw.githubusercontent.com` and `github.com`. Retry later, or install syft 1.57.1, grype 0.121.3 and osv-scanner 2.7.1 yourself and put them on `PATH` |
| `grype db update` is slow or fails | the DB needs a few GB in `~/.cache/grype`; run it again on a better network. Without it Lab 2 cannot run; use the committed `results/ex2_*` files |
| `run ex1_sbom/run_sbom.py first` | Lab 2 needs `out/sbom.enriched.cdx.json` from Lab 1 |
| `(live KEV fetch failed: ...)` and `"in_live_kev": null` | the CISA feed could not be downloaded (offline or blocked). Harmless: the KEV flag still comes from grype's own database |
| Your finding counts differ from this guide (158, 156, ...) | expected: both databases change daily. Compare mechanisms (overlap, the KEV hit, the VEX effect), not exact counts |
| `Set OPENROUTER_API_KEY (free key: https://openrouter.ai/keys) in env or workshop/.env` | only `draft.py --llm` and `check_quota.py` need it. `cp .env.example .env` and fill in the key, or `export OPENROUTER_API_KEY=...`; or skip 3c |
| HTTP **429** mentioning the daily free-model limit | 50 or 1,000/day, resets 00:00 UTC. `python check_quota.py`; read the committed `results/ex3_draft_llm_output.json` instead |
| HTTP **429/503** from the upstream provider ("temporarily overloaded") | transient; wait a minute and re-run once |
| HTTP **404** `No endpoints found for ...` or HTTP **400** `... is not a valid model ID` | the free model was removed. `python list_free_models.py`, pick another `:free` id, set `CHAT_MODEL=...` in `.env` |
| Lab 5 stops with OpenSSL errors about ML-DSA, ML-KEM or unknown groups, or the two OpenSSL tests are skipped | your `openssl` is older than 3.5 or is LibreSSL (`openssl version`). Install OpenSSL 3.5+ (a recent distribution package or Homebrew `openssl@3`) and put it first on `PATH` |
| Lab 5 hangs or a handshake row fails unexpectedly | the lab uses local ports from 15000 upwards (see `BASE_PORT` in the script). Stop leftover `openssl s_server` processes (`pkill -f "openssl s_server"`) or anything else on those ports, and re-run |
| `ModuleNotFoundError: No module named 'common'` (or `ex1_sbom`, ...) | run the commands from the `workshop/` directory with the venv active |
| `cra_clock.py: error: time without a zone: ...` | give times with `Z` or an offset, for example `2026-11-16T09:00:00Z` |
| Committed results were overwritten | `git checkout results/` |
