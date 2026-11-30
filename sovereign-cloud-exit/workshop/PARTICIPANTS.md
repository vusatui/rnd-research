# Participant guide: sovereign cloud and vendor exit - map it, move it, switch it, prove it

> **General information, not legal advice.** The product **parcelhub** is fictional, the exit plan is fictional, and
> the four "providers" you score in Lab 4 are fictional. Nothing here rates a real provider. Whether the Data Act or DORA
> applies to you, and what your contract allows, are questions for counsel and procurement. Sources and their markers
> (✅ verified / 🟡 vendor claim / 🟠 secondary source / ❌ open / 🧪 our measurement / 🔮 forecast) are in
> [`../research.md`](../research.md).

You will work through four labs:

1. **Map it** - read parcelhub's Terraform (31 resources) and app code (9 SDK clients), sort everything into lock-in tiers
   T0-T3, find hard-coded provider IDs, see what to decouple first and what five refactors *before* an exit would change.
2. **Move it** - start three local S3 endpoints (moto = AWS S3 emulator, SeaweedFS, Garage), run 14 *behaviour* probes,
   migrate a versioned and tagged bucket with SHA-256 verification, then cut the sample app over with environment variables only.
3. **Switch it** - run one ticket-triage task on two free OpenRouter models and (optionally) a local open-weight model,
   with the prompt "as written" and a portable prompt; check who actually serves each model and probe EU-only routing.
4. **Prove it** - check an exit plan (YAML) against DORA / RTS 2024/1773 / Data Act elements, run the Data Act switching
   clock, see whether the runbook fits, and score candidates with the EC Cloud Sovereignty Framework weights.

**Free OpenRouter models only**, and only in Lab 3: **32 requests** with the short path (`--limit 8`), 96 with the full set.
Everything else runs offline after setup. **No Docker, no root, no cloud account.** Time: **~2 h** (a 75-minute short path
is marked below). Facilitator agenda and the measured results: [`../workshop-plan.md`](../workshop-plan.md). Overview of
the code: [`README.md`](README.md).

> The outputs below come from a **clean-clone verification run on 2026-11-30** (Linux x86_64, Python 3.13.5, SeaweedFS 4.56,
> Garage v2.6.0, Ollama 0.40.19 with `gemma4:e2b`). The committed results in [`results/`](results/) are the full run of the
> same day and are what the talk quotes. Labs 1, 2 and 4 are deterministic (only the localhost copy speed varies). Lab 3
> depends on free models, which change often: expect different numbers, the same pattern.

## 1. Prerequisites

| What | Version | Check |
|---|---|---|
| git | any | `git --version` |
| Python | **3.10+** | `python3 --version` |
| curl, tar | any | `curl --version` |
| Free ports | 5011, 8343, 9343, 8091, 8898, 3910, 3911, 3913 (Lab 2) and 5099 (tests) | `ss -ltn` |
| Disk | ~400 MB (venv + two binaries + lab data); +3 GB for the optional local model | `df -h .` |
| OpenRouter key (Lab 3) | free | see below |
| Ollama (Lab 3, optional) | any recent | `ollama --version` |

Linux and macOS both work. On macOS there is no official Garage binary: `brew install garage`, or skip it (Lab 2 then
runs with moto and SeaweedFS only and prints `[skip] Garage`). On Windows use WSL2.

### Get a free OpenRouter key

1. Sign in at <https://openrouter.ai>, open <https://openrouter.ai/keys>, create a key.
2. You do **not** need credits. `common/llm.py` refuses any model without the `:free` suffix, so you can't spend money by accident.

### Know your free quota

Free-tier limits (2026): **20 requests per minute**; **50 requests per day** without credits, **1,000 per day** once the
account has bought at least $10 of credits. The short path of Lab 3 (32 requests) fits the 50/day tier. The scripts throttle
to 18 requests per minute and retry a `429` twice after 20 s. `python check_quota.py` shows what you've used today.

## 2. Setup (10 min)

```bash
git clone https://github.com/vusatui/rnd-research
cd rnd-research/sovereign-cloud-exit/workshop
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # ~20 s: boto3, moto[server], python-hcl2, openai, pyyaml, pytest
./setup_tools.sh                         # ~10 s: SeaweedFS + Garage into ./.tools/bin
```

Expected output of `setup_tools.sh`:

```
weed: version 30GB 4.56 604d3910123912cf3e0e4208b0bd38f117373fa7 linux amd64
garage: garage v2.6.0 [features: bundled-libs, consul-discovery, fjall, ...]
ollama: not installed (optional, lab 3 local provider: https://ollama.com/download)
```

Then the offline tests (one of them starts moto on port 5099):

```bash
python -m pytest -q tests
```
```
.........                                                                [100%]
9 passed in 1.83s
```

For Lab 3, put your key into `.env` (it is git-ignored) and check the quota:

```bash
cp .env.example .env        # then edit: OPENROUTER_API_KEY=sk-or-...
python check_quota.py
```
```
free-model requests today (UTC day): used 0 / limit 50 -> remaining 50
lab 3 needs 96 requests with the defaults (2 OpenRouter models x 2 prompts x 24 tickets); --limit 8 needs 32
```

Optional local model (do this before the workshop, it's a ~3 GB download): install Ollama from
<https://ollama.com/download>, then `ollama pull gemma4:e2b`. Google publishes Gemma 4 under Apache 2.0 (vendor claim).

## 3. Lab 1 - Map it: the lock-in map (25 min, offline)

**Goal:** know *where* lock-in lives before anyone talks about leaving.

Look first at [`sample_infra/terraform/`](sample_infra/terraform/) (four files) and [`sample_infra/app/`](sample_infra/app/).
Then at [`ex1_lockin_map/catalog.yaml`](ex1_lockin_map/catalog.yaml): every resource type has a tier and an exit path.

| Tier | Meaning | Points |
|---|---|---|
| T0 | open protocol (PostgreSQL, Kafka, Kubernetes, Redis/Valkey) | 1 |
| T1 | de facto standard with many implementations (S3 API, DNS, load balancer) | 2 |
| T2 | managed service with a proprietary API (queues, NoSQL, functions, identity) | 5 |
| T3 | no real equivalent elsewhere (IAM, non-exportable keys, workflow DSL, stream triggers, object lock) | 8 |

The tiers and points are **our heuristic**, not a standard. Run:

```bash
python ex1_lockin_map/lockin_map.py
```

Expected (shortened):

```
Lock-in map of sample_infra - 31 Terraform resources, 9 SDK clients in app code
tier  pts  resource                                             exit path
T0      1  aws_db_instance.orders                               PostgreSQL engine: pg_dump or logical replication to any PostgreSQL
...
T3      8  aws_kms_key.data                                     provider-generated key material cannot be exported: decrypt and re-encrypt ...
...
Hard-coded provider identifiers in code: 4
  tracking.py:10: QUEUE_URL = "https://sqs.eu-central-1.amazonaws.com/111122223333/label-jobs"
...
Tiers (Terraform): {'T0': 5, 'T1': 6, 'T2': 11, 'T3': 9}   tiers (SDK): {'T1': 1, 'T2': 6, 'T3': 2}
Effort points: 192   openness: 45.7 % (100 = all T0, 0 = all T3)
Resources holding customer data: 8 -> aws_db_instance.orders, aws_s3_bucket.photos, ...
Decouple first (highest tier, most referenced):
  1. aws_kms_key.data (T3, referenced by 2)
...
Scenario scenario_decouple.yaml (hypothetical refactors before exit): effort points 192 -> 134, openness 45.7 % -> 66.4 %, T3 resources 9 -> 7
```

**Try:**
- Open [`ex1_lockin_map/scenario_decouple.yaml`](ex1_lockin_map/scenario_decouple.yaml). It lists five refactors you could do
  while still happy with the provider. Which one would you do first in your own system, and why?
- Add a resource the catalog doesn't know (for example `resource "aws_glue_job" "etl" {}` in a new `.tf` file) and rerun.
  The tool marks it `NOT IN CATALOG - classify by hand` (counted as T2) instead of guessing.
- Point it at your own code: `python ex1_lockin_map/lockin_map.py --tf <dir with .tf files> --app <dir with .py files>`.

## 4. Lab 2 - Move it: object storage exit (30 min, offline after setup)

**Goal:** see that "S3-compatible" is a range, that a verified copy can still lose things, and what a cut-over really needs.

```bash
python ex2_s3_exit/s3_exit.py            # ~40 s; starts and stops moto, SeaweedFS and Garage itself
```

Expected:

```
A. Compatibility probe (behaviour, not just HTTP 200)
  feature                                     moto   seaweedfs      garage
  put/get + user metadata                       ok          ok          ok
  ...
  object tagging                                ok          ok     missing
  bucket versioning                             ok          ok     missing
  object lock (WORM)                            ok          ok     partial
  ...
  conditional write (If-None-Match)             ok          ok     partial
  SHA-256 checksum                              ok          ok          ok
  SSE-S3 encryption flag                        ok     missing     partial
  -- garage: ... object lock (WORM): retention accepted but the locked version could be deleted | ...
             conditional write (If-None-Match): If-None-Match ignored: second write overwrote the object | ...
  fully working: moto 14/14, seaweedfs 13/14, garage 8/14

B. Migration drill: 300 photos, versioned + tagged, from moto (AWS S3 emulator)
  -> seaweedfs  copied 300 latest objects (82.1 MiB) in 1.54 s (...), verified 300/300 (...), tags 300 copied / 0 failed, old versions left behind: 30
  -> garage     copied 300 latest objects (82.1 MiB) in 1.5 s (...), verified 300/300 (...), tags 0 copied / 300 failed, old versions left behind: 30

C. Cut-over: sample_infra/app/storage.py against each target, env vars only
  seaweedfs  code changes 0, env ['AWS_ACCESS_KEY_ID', 'AWS_DEFAULT_REGION', 'AWS_SECRET_ACCESS_KEY', 'PHOTO_BUCKET', 'S3_ENDPOINT'], read back ok: True
  garage     code changes 0, env [...], read back ok: True
```

What to notice:
- Every probe checks **behaviour**: a locked version must *refuse* deletion, a conditional write must *refuse* to overwrite.
  An HTTP 200 alone proves nothing.
- The SHA-256 check passes 300/300, and still **30 older versions** stay behind and (on Garage) **all tags** are lost.
  Your migration check needs versions, tags, retention and metadata, not just checksums.
- `C` needs zero code changes because `storage.py` reads its endpoint from config. In the code, `cutover()` resets the boto3
  default session: without that, cached credentials gave `AccessDenied`. A real cut-over means a **restart**.
- moto is an **emulator** of the AWS S3 API, not AWS. SeaweedFS and Garage run single-node with default settings; other
  versions or configs can behave differently. Localhost speed says nothing about internet transfer.

**Try:** `python ex2_s3_exit/s3_exit.py --keep-running` and poke the endpoints yourself (ports in the first output line,
keys in `ex2_s3_exit/stores.py`), or `--objects 50` for a faster run. Read one probe in `s3_exit.py`, for example `p_object_lock`.

## 5. Lab 3 - Switch it: leave an LLM provider (30 min, 32 requests + optional local model)

**Goal:** switching the API is a config change; switching the *behaviour* is not.

The task: 24 parcel-support tickets in 8 languages ([`ex3_llm_exit/tickets.jsonl`](ex3_llm_exit/tickets.jsonl)); the model must return
`category`, `priority`, `language` (ISO code) and `personal_data` (boolean). Providers are entries in
[`ex3_llm_exit/providers.yaml`](ex3_llm_exit/providers.yaml); the code never changes. Prompt `v1` is "as written" for one model;
`v2` is portable (closed label lists, a JSON schema, one example). Both are at the top of `llm_exit.py`.

Short path (8 tickets, 32 free requests, ~1 min) - add `local-ollama` if you installed it:

```bash
python ex3_llm_exit/llm_exit.py --limit 8 --providers openrouter-nemotron,openrouter-ernie
python ex3_llm_exit/llm_exit.py --limit 8 --providers local-ollama          # optional, no quota
```

Clean-clone run with all three (2026-11-30, `--limit 8`, ~2 min):

```
provider/variant           strictJSON  anyJSON offList  categ   prio   lang    PII   all4  p50 s  p95 s
openrouter-nemotron/v1         100.0%   100.0%      16   0.0%  62.5%   0.0%  62.5%   0.0%   0.63   1.24
openrouter-nemotron/v2         100.0%   100.0%       0 100.0%  87.5% 100.0%  87.5%  87.5%   0.46   1.05
openrouter-ernie/v1              0.0%   100.0%       9   0.0%  62.5% 100.0%  62.5%   0.0%   1.47  21.77
openrouter-ernie/v2            100.0%   100.0%       0 100.0% 100.0% 100.0% 100.0% 100.0%   1.68    6.3
local-ollama/v1                  0.0%   100.0%      17   0.0%  62.5%   0.0%   0.0%   0.0%   2.77  13.52
local-ollama/v2                100.0%   100.0%       0 100.0%  87.5% 100.0% 100.0%  87.5%   2.04   2.33

category values outside the list: Damage Claim, Damage/Loss, Damaged Parcel, Delivery Delay, ...
```

The committed full run (24 tickets) has `all4` of 0 % for every `v1` and 70.8 % / 79.2 % / 62.5 % for `v2`. With 8 tickets the
`v2` numbers are higher and noisier; the `v1` zeros are the stable part. Columns: `strictJSON` = the answer parses as JSON
as-is, `offList` = invented category labels, `all4` = all four fields right.

Then ask who actually serves each model, and try the router's EU-only endpoint (1 request, expected to fail on a free key):

```bash
python ex3_llm_exit/who_serves.py --probe-eu
```
```
openrouter-nemotron    nvidia/nemotron-3.5-lightning:free       served by Nvidia               quant=nvfp4    uptime30m=100
openrouter-ernie       baidu/ernie-5.5-flash-preview:free       served by Baidu                quant=unknown  uptime30m=100
local-ollama           gemma4:e2b                               self-hosted at http://127.0.0.1:11434/v1 -> you are the host

EU in-region routing probe (eu.openrouter.ai, ...): HTTP 403: Regional routing requires a Business or Enterprise plan. ...
```

What to notice:
- **Model origin and host are separate questions.** An open-weight model can be served from anywhere; only self-hosting
  answers "who runs inference" completely.
- The same intent needs **different knobs**: OpenRouter turns reasoning off with `reasoning: {enabled: false}`, Ollama
  with `reasoning: {effort: none}`. That's in `providers.yaml`, and it's exactly the kind of detail an exit plan forgets.
- Your **evaluation set and your prompts are part of the exit plan.**

**Try:** look at the raw answers in `results/ex3_llm_exit_<date>.json` (field `raw`). Change one line of `v2` and rerun one provider.
The commented EU provider templates at the bottom of `providers.yaml` are from the vendors' docs, not tested here, and not free.

## 6. Lab 4 - Prove it: the exit plan as code (25 min, offline)

**Goal:** turn "we have an exit plan" into a file you can check and re-run.

Open [`ex4_exit_plan/exit_plan.yaml`](ex4_exit_plan/exit_plan.yaml): contract terms, scenarios, alternatives, datasets with
method and verification, runbook, last test date. Then:

```bash
python ex4_exit_plan/check_plan.py --notice 2026-12-01
```

Expected (shortened):

```
1. Completeness
  [x] scenario: provider_failure                       DORA Art. 28(8) 'possible failure on their part'
  ...
  -> 13/13 required elements present

2. Data Act switching clock (Art. 25, 29)
  notice_given                       2026-12-01
  unfeasibility_notice_by            2026-12-21
  switching_starts                   2027-01-30
  transitional_ends                  2027-03-01
  alternative_transitional_max_end   2027-08-30
  retrieval_ends_earliest            2027-03-31
  switching charges                  none (Art. 29(1))

3. Does it fit?
  data to move 6,680 GB -> bulk copy 1.0 days at 1.0 Gbit/s x 0.6
  runbook 20 weeks (140 days) vs transitional period 30 days
  -> does NOT fit: 14 weeks must happen BEFORE notice (build + decouple), 6 weeks (42 days) after it; ...
```

Section 4 pulls in the evidence from Labs 1-3 (`results/`). Without `--notice` the clock starts today.

Then score the four **fictional** candidates with the EC framework weights and a minimum SEAL profile:

```bash
python ex4_exit_plan/sov_score.py
```
```
candidate                                                               score  gate
Provider C (EU-owned cloud, own stack, open-source based)               75.0%  pass
Provider D (EU partner operating licensed US technology)                56.2%  pass
Provider B (US hyperscaler, separate EU-operated sovereign partition)   47.5%  FAIL: SOV-1 Strategic, SOV-6 Technology
Provider A (US hyperscaler, standard EU region)                         31.2%  FAIL: SOV-1 Strategic, SOV-2 Legal & jurisdictional, SOV-4 Operational, SOV-6 Technology
```

**Try:**
- Set `notice_period_days` to 30 in `exit_plan.yaml`, or shorten the `runbook` phases, and rerun. The script splits the runbook
  into what must happen before notice and what fits after it.
- Delete `last_tested` and see the completeness check fail. Set a notice date before 12 Jan 2027 and see the charges line change.
- In `candidates.yaml`, change the minimum profile to what *your* client would accept. The SEAL levels for the candidates are
  made up; for a real provider you'd need their self-assessment and evidence.

## 7. Timing for a 2-hour workshop

| Block | Minutes | Short path (75 min) |
|---|---|---|
| Setup + tests | 10 | 10 |
| Lab 1 Map it | 25 | 15 (run + scenario only) |
| Lab 2 Move it | 30 | 20 (run + read the probe table) |
| Lab 3 Switch it | 30 | 15 (`--limit 8`, two OpenRouter models) |
| Lab 4 Prove it | 20 | 15 |
| Wrap-up | 5 | - |

## 8. What to try next

- Run Lab 1 on one real repository, and write the T3 list on a whiteboard.
- Find the notice period, the export list and the switching fees in your real contract.
- Add a probe to Lab 2 for a feature *you* rely on (for example presigned PUT, or a lifecycle transition).
- Build a 20-ticket evaluation set for one prompt you ship, and run it against two providers.
- Copy `exit_plan.yaml`, fill in your own system and put `check_plan.py` in CI.

## 9. Troubleshooting

| Symptom | Fix |
|---|---|
| `Address already in use` / a store doesn't start in Lab 2 | another process uses one of the ports; stop it, or a previous `--keep-running` run (`pkill -f moto_server; pkill -f 'weed server'; pkill -f 'garage.*server'`) |
| `[skip] SeaweedFS` / `[skip] Garage` | run `./setup_tools.sh`; on macOS install Garage with brew or accept the skip |
| `setup_tools.sh` fails on `curl` | your network blocks GitHub or garagehq.deuxfleurs.fr downloads; download the two binaries manually into `.tools/bin/` |
| SeaweedFS returns HTTP 500 on uploads | the volume server ran out of volumes; the lab starts it with `-volume.max=300 -master.volumeSizeLimitMB=64`; delete `out/s3lab` and rerun |
| `AccessDenied` after switching endpoints in your own code | boto3 cached the old credentials; create a new session (the lab resets `boto3.DEFAULT_SESSION`) or restart the process |
| Lab 3: `provider ...: set OPENROUTER_API_KEY in the environment or workshop/.env` | create `.env` from `.env.example` in this folder |
| Lab 3: `refusing paid model` | the model id in `providers.yaml` has no `:free` suffix; pick one from `python list_free_models.py` |
| Lab 3: HTTP 429 | free-tier limit (per minute or per day) or the upstream provider is busy; wait, use `--limit 4`, or switch the provider (the free list changes often: `python list_free_models.py`) |
| Lab 3: `404 No endpoints found` | the free model was removed; pick another one with `python list_free_models.py` and edit `providers.yaml` |
| Lab 3: Ollama connection refused | start it with `ollama serve`, then `ollama pull gemma4:e2b`; or leave `local-ollama` out of `--providers` |
| Lab 3: local model is very slow or "thinks" for a long time | keep `reasoning: {effort: none}` in `providers.yaml`; CPU-only: ~1-3 s per answer on 8 cores, slower on a laptop |
| `ollama pull` fails behind a proxy | download a Gemma 4 E2B GGUF from Hugging Face and `ollama create gemma4:e2b -f Modelfile` with `FROM ./<file>.gguf` |
