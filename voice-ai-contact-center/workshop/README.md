# Workshop: voice AI agents for contact centres - listen, wait, hear, act, prove

Five hands-on labs on a fictional UK energy supplier ("Voltline"): synthetic caller voices on a simulated phone line, scripted callers and a fake
back end. Regulatory parts are **general information, not legal advice**; nothing here rates a real vendor. Background: `../research.md`.

**Participants: start with [`PARTICIPANTS.md`](PARTICIPANTS.md)** - prerequisites, setup, every lab step by step with expected output, timing and troubleshooting.

| Lab | What you do | Needs |
|---|---|---|
| `ex1_latency_budget/` | Time every stage of a streaming cascade (end of turn, STT, LLM first token / first sentence, TTS first audio) for 5 caller questions; silence timeout vs Smart Turn; streaming vs naive | free OpenRouter key (or local Ollama) + local models |
| `ex2_turn_taking/` | Endpointing on 32 phone turns with hesitation pauses (silence timeouts, Smart Turn v3.2, a transcript rule); barge-in with interruptions, backchannels and residual echo | local models only |
| `ex3_phone_stt/` | Entity accuracy (account number, postcode, name, email, amount, intent) through 8 kHz G.711 with street and babble noise, three Whisper sizes, domain and CRM prompts; text written on non-speech clips | local models only |
| `ex4_resolve_handoff/` | 16 scripted callers vs a fake back end with 6 tools; rules in the prompt only vs also enforced in the tool layer; success, leaks, missing transfers | free OpenRouter key; optional Ollama |
| `ex5_evals_cost/` | Deterministic checks on lab 4's transcripts, an LLM judge measured against back-end truth, cost per minute and per resolved contact from list prices and your assumptions | free key for the judge (or `--no-judge`) |

## Quick start

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_models.sh                                   # ~0.9 GB into ./.models: Piper voices, faster-whisper tiny/base/small.en, Smart Turn v3.2
python -m pytest -q tests                           # offline unit tests, no models, no network
python ex2_turn_taking/turns.py                     # ~30 s; --wavs writes the turns to out/ so you can listen
python ex3_phone_stt/phone_stt.py --models tiny.en,base.en   # ~3 min; all three models ~8 min on 8 vCPU
cp .env.example .env                                # put a free key from https://openrouter.ai/keys into OPENROUTER_API_KEY
python check_quota.py
python ex1_latency_budget/latency.py                # 10 free requests
python ex4_resolve_handoff/agent.py --limit 4 --providers openrouter-lightning   # ~40 free requests; full run ~340 (cached after)
python ex5_evals_cost/cost_model.py
python ex5_evals_cost/call_evals.py --sample openrouter-lightning   # up to 32 judge requests on the committed transcripts
```

Add `--save` to any lab to write `results/<lab>_<date>.json` and `results/<lab>_output.txt`.

Optional local LLM for labs 1 and 4: install Ollama (https://ollama.com/download), `ollama pull gemma4:e2b` (~3 GB), then add `local-gemma` to
`--providers`. On our 8-vCPU box without GPU the first answer took ~12 s (model load), then ~1 s to the first sentence.

**Free models only.** `common/llm.py` refuses any OpenRouter model without the `:free` suffix, throttles to 18 requests/min, retries a 429 twice
after 20 s, caches every non-streamed answer in `llm_cache/` (keyed by the full request, so a re-run costs no quota) and never prints the key.
Streamed answers in lab 1 are timings and are never cached. Free-tier limits (2026): 20 requests/min; 50/day without credits, 1,000/day with
>= $10 of credits. The free model list changes often: `python list_free_models.py` (look for `tools`), then edit `providers.yaml`.

## Results committed in `results/`

| File | What |
|---|---|
| `ex1_latency_budget_2026-12-07.json`, `_output.txt` | per-question stage timings and the budget table (3 LLMs x 2 end-of-turn policies) |
| `ex2_turn_taking_2026-12-07.json`, `_output.txt` | per-turn fire times for every policy; barge-in matrix |
| `ex3_phone_stt_2026-12-07.json`, `_output.txt` | every transcript per model x condition x prompt; non-speech clips |
| `ex4_resolve_handoff_2026-12-07.json`, `_output.txt`, `ex4_transcripts_2026-12-07.jsonl` | summary per model x mode x scenario; all 96 calls with tool calls and back-end log |
| `ex5_call_evals_2026-12-14.json`, `_output.txt` | deterministic checks, judge verdicts vs truth (re-scored 14 Dec from cached judge answers with a lenient parser) |
| `ex5_cost_model_2026-12-07.json`, `_output.txt` | $/min per stack, S2S cost vs call length, cost per contact, break-even |

## Caveats

- **Synthetic everything.** Piper voices (US and British English) through a simulated channel (band-pass, µ-law, added noise) are not real callers,
  accents or PSTN impairments; scripted text callers are not people. The numbers show mechanisms and orders of magnitude, not vendor rankings.
- Piper synthesis isn't bit-for-bit repeatable, so counts move between runs: by 1-2 of 16 in lab 2 and by up to 7 of 20 in single lab 3 cells
  (our 14 Dec re-run). Read patterns, not single cells. Free-tier LLM latency also varies from run to run.
- Lab 1 uses batch STT after the end of the turn; a streaming STT hides most of that time. The 200 ms network budget is an assumption.
- The CRM prompt in lab 3 contains the exact details being tested: it's the best case of caller-ID biasing.
- Lab 4's guard never fired because no model tried a blocked action on these 16 callers; the unit tests show what it blocks.
- Prices in `ex5_evals_cost/prices.yaml` are list prices read on 2026-12-07; the human cost, handle time, talk share and call length are our assumptions.

## What to look at

1. `ex2_turn_taking/endpointing.py` - the whole turn-taking logic in ~100 lines: silence timeout, model + fallback, barge-in, backchannel filter.
2. `ex3_phone_stt/phone_stt.py` - `PROMPTS` (generic vs CRM) and `entity_ok` (what counts as heard).
3. `ex4_resolve_handoff/backend.py` - the tool guard; `scenarios.py` - the callers and what "success" means for each; `agent.py` - the system prompt.
4. `ex5_evals_cost/prices.yaml` - put your own prices and human cost in and re-run `cost_model.py`.
