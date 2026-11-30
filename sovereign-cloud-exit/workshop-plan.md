# Workshop plan: "Map it, move it, switch it, prove it" (~2 h)

> General information, not legal advice. The labs demonstrate **mechanisms and measurements** on a fictional product ("parcelhub"); they rate no real
> provider. Code: [`workshop/`](workshop/); setup, budgets, troubleshooting: [`workshop/README.md`](workshop/README.md); step-by-step guide:
> [`workshop/PARTICIPANTS.md`](workshop/PARTICIPANTS.md).

Participants are the platform team of "parcelhub", a parcel-tracking product built on one US hyperscaler (Terraform + Python in `workshop/sample_infra/`).
Management asked for an exit plan and an EU-hosted option for the AI feature.

| # | Time | Exercise | Needs | What participants do / learn |
|---|---|---|---|---|
| 0 | 10 min | Setup | Python >= 3.10, curl; optional Ollama | venv, `pip install -r requirements.txt`, `./setup_tools.sh` (SeaweedFS + Garage into `.tools/`), `pytest -q tests` |
| 1 | 20 min | **Lock-in map** (`ex1_lockin_map/`) | nothing | Classify 31 Terraform resources and 9 SDK clients into tiers T0-T3, find hard-coded provider ids, read "decouple first", run the refactor scenario, add a resource type to the catalog |
| 2 | 30 min | **Leave the object store** (`ex2_s3_exit/`) | moto (pip), SeaweedFS, Garage (setup script) | Probe 14 S3 behaviours on three implementations, migrate a versioned and tagged bucket with SHA-256 verification, see what stays behind, cut the sample app over with env vars only |
| 3 | 30 min | **Switch the LLM provider** (`ex3_llm_exit/`) | free OpenRouter key; optional Ollama + `gemma4:e2b` | Run the same triage task on 2 free models + 1 local model with the prompt "as written" and a portable prompt, read why 0 % became 63-79 %, see who serves each model, try EU routing |
| 4 | 25 min | **Exit plan as code** (`ex4_exit_plan/`) | nothing | Check the plan against DORA/RTS/Data Act elements, run the switching clock for your notice date, see whether the runbook fits, score fictional candidates with the EC framework's weights and SEAL gate |
| - | 5 min | Wrap-up | | Write your own top 3 "decouple first" items and the date of your first drill |

Stretch goals: point `lockin_map.py` at your own Terraform; add Ceph RGW or a provider's managed S3 to `stores.py`; add an EU-hosted OpenAI-compatible
endpoint to `providers.yaml` (your own account); change the contract terms in `exit_plan.yaml` to your real ones; extend `candidates.yaml` with evidence.

## Commands (also in `workshop/README.md`)

```bash
cd sovereign-cloud-exit/workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_tools.sh                                   # SeaweedFS 4.56 + Garage v2.6.0 into ./.tools/bin (no root, no Docker)
python -m pytest -q tests                          # offline unit tests (9)
python ex1_lockin_map/lockin_map.py                # < 1 s
python ex2_s3_exit/s3_exit.py                      # ~40 s: starts moto, SeaweedFS, Garage on localhost and stops them
python check_quota.py                              # free requests left today
python ex3_llm_exit/llm_exit.py                    # 96 free requests + 48 local; ~25 min on the free tier. Quick: --limit 8 --providers openrouter-nemotron,local-ollama
python ex3_llm_exit/who_serves.py --probe-eu       # endpoint lookup (free) + 1 refused request
python ex4_exit_plan/check_plan.py --notice 2026-12-01
python ex4_exit_plan/sov_score.py
```

## Measured results (2026-11-30, our box: Linux, 8 vCPU, no GPU, Python 3.13, moto 5.2.6, SeaweedFS 4.56, Garage v2.6.0, Ollama 0.40.19)

Raw outputs: [`workshop/results/`](workshop/results/).

| Lab | Measurement |
|---|---|
| ex1 | 31 resources: T0 5 / T1 6 / T2 11 / T3 9; 9 SDK clients; 4 hard-coded ids; effort points 192, openness 45.7 %; after 5 refactors 134 points, 66.4 %; decouple first: the KMS key (referenced by the DB and the IAM policy) |
| ex2 | probes fully working: moto 14/14, SeaweedFS 13/14 (SSE-S3 flag: HTTP 500), Garage 8/14 (tagging/versioning/policy 501; object lock accepted but not enforced; If-None-Match ignored); migration of 300 objects: 300/300 verified on both, 30 old versions left behind, tags 0/300 on Garage; cut-over: 0 code changes, 5 env vars |
| ex3 | all 4 fields right, prompt "as written" -> portable: Nemotron 0 % -> 71 %, ERNIE 0 % -> 79 %, Gemma 4 E2B local 0 % -> 63 %; strict JSON v1: 100 % / 0 % / 0 %; off-list labels v1: 42 / 29 / 55, v2: 0; EU routing: HTTP 403 on a free key |
| ex4 | 13/13 required plan elements; notice 1 Dec 2026 -> switching starts 30 Jan 2027, transition ends 1 Mar 2027, retrieval >= 31 Mar 2027, no switching charges; 6,680 GB = ~1 day of copy at 1 Gbit/s x 0.6; runbook 20 weeks -> 14 weeks must be done before notice; fictional candidates: 2 of 4 pass the SEAL gate |

Honest limits: see `research.md` section 6 and the caveats in `workshop/README.md`.
