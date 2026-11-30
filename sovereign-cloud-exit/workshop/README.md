# Workshop: sovereign cloud and vendor exit - map it, move it, switch it, prove it

Four hands-on labs on a fictional product ("parcelhub", `sample_infra/`). **General information, not legal advice**; nothing here rates a real
provider. Dates and periods come from the EU Data Act (Regulation (EU) 2023/2854) and DORA; see `../research.md`.

**Participants: start with [`PARTICIPANTS.md`](PARTICIPANTS.md)** - prerequisites, setup, every lab step by step with expected output, timing and troubleshooting.

| Lab | What you do | Needs |
|---|---|---|
| `ex1_lockin_map/` | Read the Terraform and the app code, classify every resource and SDK client into tiers T0-T3, list hard-coded provider ids and what to decouple first, compare with a "refactor first" scenario | nothing |
| `ex2_s3_exit/` | Start three local S3 endpoints (moto = AWS emulator, SeaweedFS, Garage), probe 14 behaviours, migrate a versioned + tagged bucket with SHA-256 verification, cut the sample app over with env vars only | `pip` deps + `./setup_tools.sh` |
| `ex3_llm_exit/` | Same triage task on two free OpenRouter models and one local open-weight model; prompt "as written" vs portable prompt; who serves each model; EU routing probe | free OpenRouter key; optional Ollama |
| `ex4_exit_plan/` | Check an exit plan (YAML) against DORA / RTS 2024/1773 / Data Act elements, run the Data Act switching clock, fit the runbook, score fictional candidates with the EC Cloud Sovereignty Framework weights | nothing |

## Quick start

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_tools.sh                                   # SeaweedFS 4.56 + Garage v2.6.0 into ./.tools/bin (no root, no Docker)
python -m pytest -q tests                          # offline unit tests (the S3 one starts moto on port 5099)
python ex1_lockin_map/lockin_map.py
python ex2_s3_exit/s3_exit.py                      # ports 5011, 8343, 9343, 8091, 8898, 3910, 3911, 3913 must be free
cp .env.example .env                               # put a free key from https://openrouter.ai/keys into OPENROUTER_API_KEY
python check_quota.py
python ex3_llm_exit/llm_exit.py --limit 8 --providers openrouter-nemotron,openrouter-ernie   # 32 free requests
python ex3_llm_exit/who_serves.py --probe-eu
python ex4_exit_plan/check_plan.py --notice 2026-12-01
python ex4_exit_plan/sov_score.py
```

Optional local model for lab 3: install Ollama (https://ollama.com/download), `ollama pull gemma4:e2b` (~3 GB; Apache 2.0 per Google), then add
`local-ollama` to `--providers`. On our 8-vCPU box without GPU: ~1.3 s per answer with the portable prompt.

**Free models only.** `common/llm.py` refuses any OpenRouter model without the `:free` suffix, makes one attempt per call (429 = wait 20 s, retry twice),
throttles to 18 requests/min and never prints the key. Free-tier limits (2026): 20 requests/min; 50/day without credits, 1,000/day with >= $10 of credits.
The free model list changes often: `python list_free_models.py`, then edit `ex3_llm_exit/providers.yaml`.

## Results committed in `results/` (2026-11-30)

| File | What |
|---|---|
| `ex1_lockin_2026-11-30.json`, `ex1_lockin_output.txt` | tiers per resource and SDK client, summary, scenario |
| `ex2_s3_exit_2026-11-30.json`, `ex2_s3_exit_output.txt` | probe matrix, migration drill, cut-over |
| `ex3_llm_exit_2026-11-30.json`, `ex3_llm_exit_output.txt` | 144 rows with raw answers (first 400 chars), per-provider summary |
| `ex3_who_serves_output.txt` | who serves the free models; EU routing probe |
| `ex4_plan_check_2026-11-30.json`, `ex4_plan_check_output.txt`, `ex4_sov_score_2026-11-30.json`, `ex4_sov_score_output.txt` | plan check and scoring |

## Caveats

- moto is an **emulator** of the AWS S3 API, not AWS. SeaweedFS and Garage results are for the versions above, single node, default settings.
- Localhost throughput says nothing about internet transfer; ex4 computes transfer time from your bandwidth instead.
- LLM numbers are 24 tickets, one run, temperature 0, free tier (upstream rate limits add latency). They show *drift*, not model rankings.
- The tiers, points and "openness" in ex1 are our heuristic. The candidates in ex4 are fictional. The 12-month test interval is our policy assumption.

## What to look at

1. `ex1_lockin_map/catalog.yaml` - the tier of each resource type and its exit path; `scenario_decouple.yaml` - what "refactor first" means.
2. `ex2_s3_exit/s3_exit.py` - every probe checks behaviour (e.g. a locked version must not be deletable), not just HTTP 200.
3. `ex3_llm_exit/providers.yaml` + the two prompts `V1`/`V2` in `llm_exit.py`; the raw answers in the results JSON.
4. `ex4_exit_plan/exit_plan.yaml` - change the contract terms to yours and re-run `check_plan.py`.
