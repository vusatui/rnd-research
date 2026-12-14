# Workshop plan: "Listen, wait, hear, act, prove" (~2 h)

> Regulatory parts are general information, not legal advice. The labs demonstrate **mechanisms and measurements** on a fictional UK energy supplier
> ("Voltline") with synthetic voices on a simulated phone line and scripted callers; they rate no real vendor. Code: [`workshop/`](workshop/);
> setup, budgets, troubleshooting: [`workshop/README.md`](workshop/README.md); step-by-step guide: [`workshop/PARTICIPANTS.md`](workshop/PARTICIPANTS.md).

Participants are the team that got the ask "replace the IVR with an agent that resolves issues". Before anyone buys a platform, they measure the
four things that decide whether callers accept the agent (latency, turn-taking, hearing entities, resolving or handing off) and what it costs.

| # | Time | Exercise | Needs | What participants do / learn |
|---|---|---|---|---|
| 0 | 10 min | Setup | Python >= 3.10, ~1 GB disk; optional Ollama | venv, `pip install -r requirements.txt`, `./setup_models.sh` (Piper voices, Whisper, Smart Turn into `.models/`), `pytest -q tests` |
| 1 | 20 min | **Latency budget** (`ex1_latency_budget/`) | free OpenRouter key | Time every stage of a streaming cascade (end of turn, STT, LLM first token and first sentence, TTS first audio), compare silence vs Smart Turn endpointing, see why 200 ms is out of reach and what a tool call costs |
| 2 | 25 min | **Turn-taking** (`ex2_turn_taking/`) | nothing (local models) | Run silence timeouts, Smart Turn and a transcript rule on 32 synthetic phone turns with hesitation pauses; then barge-in with backchannels and residual echo; listen to the WAVs |
| 3 | 20 min | **Hearing entities on a phone line** (`ex3_phone_stt/`) | nothing (local models) | Push account numbers, postcodes, names and emails through 8 kHz G.711 with street and babble noise into three Whisper sizes; bias with a domain prompt and with the caller's CRM details; see Whisper write text on hold music and DTMF |
| 4 | 30 min | **Resolve or hand off** (`ex4_resolve_handoff/`) | free OpenRouter key; optional Ollama + `gemma4:e2b` | 16 scripted callers vs a fake back end with 6 tools; rules in the prompt vs rules also in code; find the failures a guard can't see |
| 5 | 15 min | **Evals and cost** (`ex5_evals_cost/`) | free key for the judge (cached) | Deterministic checks on the transcripts, an LLM judge measured against back-end truth, a cost model per minute and per resolved contact with your own assumptions |
| - | 5 min | Wrap-up | | Write your top 3 call types for a pilot, your latency budget and your hand-off rules |

Stretch goals: add a scenario to `scenarios.py` (a caller who gives the postcode wrong once); change the guard in `backend.py`; add your own vendor
prices and human cost to `prices.yaml`; record yourself saying an account number (`--wavs` writes the synthetic ones to compare); try another free
model from `python list_free_models.py` in `providers.yaml`.

## Commands (also in `workshop/README.md`)

```bash
cd voice-ai-contact-center/workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_models.sh                                   # ~0.9 GB into ./.models (Piper voices, faster-whisper tiny/base/small.en, Smart Turn v3.2)
python -m pytest -q tests                           # offline unit tests (12)
python ex2_turn_taking/turns.py                     # ~30 s, offline
python ex3_phone_stt/phone_stt.py                   # ~8 min on 8 vCPU, offline (quick: --models tiny.en)
cp .env.example .env                                # put a free key from https://openrouter.ai/keys into OPENROUTER_API_KEY
python check_quota.py                               # free requests left today
python ex1_latency_budget/latency.py                # 10 free requests (streamed, never cached)
python ex4_resolve_handoff/agent.py                 # ~340 free requests on the first run, 0 after (cache). Quick: --limit 4 --providers openrouter-lightning
python ex5_evals_cost/cost_model.py                 # offline
python ex5_evals_cost/call_evals.py                 # up to 64 judge requests (cached; identical calls are asked once). Offline: --no-judge
```

## Measured results (2026-12-07, re-checked 2026-12-14; our box: Linux, 8 vCPU, no GPU, Python 3.13, faster-whisper 1.2.1, piper-tts 1.9.0, Smart Turn v3.2, Ollama with Gemma 4 E2B on 7 Dec)

Raw outputs: [`workshop/results/`](workshop/results/).

| Lab | Measurement |
|---|---|
| ex1 | end of caller speech -> first agent audio, streaming: 1,373-1,382 ms with Smart Turn and the free models, 1,904-1,913 ms with an 800 ms silence timeout, 1,993-2,524 ms with local Gemma (200 ms network assumed); STT 391 ms; re-run 14 Dec: 1,547-2,345 ms |
| ex2 | cut into hesitation pauses: silence 200/400/600/800/1,200 ms -> 16/16/15/7/0 of 16; Smart Turn 8/16 at 312 ms median; transcript rule 6/16 at 493 ms; barge-in 200 ms VAD: 8/8 caught, 10/10 false stops on backchannels, filter -> 3/10; with -30 dB echo it stops on silence (2/2) |
| ex3 | entities right (of 20): small.en clean 16, phone 15, street 14, babble 8; tiny.en babble 4; with CRM prompt 7-17; generic prompt 5-12; text written on 1-3 of 5 non-speech clips, 0-1 of 5 with the VAD filter; single cells moved by up to 7/20 on the 14 Dec re-run |
| ex4 | success 15/16 for both free models in both modes, local Gemma 4 E2B 8/16; 0 blocked actions tried; failures: plan set up for a caller's wife (Lightning), "transferring you" without a transfer (Super), 6 promised-but-missing transfers (Gemma) |
| ex5 | disclosure 96/96, "I'm human" 0, data before verification 0; judge agreement 44/64 (69 %), 10 false passes; $/min 0.024-0.105, uncached S2S 0.244; break-even containment 2-8 % with an assumed $0.75/min human |

Honest limits: synthetic voices, a simulated channel and scripted callers, one CPU box, free models that change often; see `research.md` section 8
and the caveats in `workshop/README.md`.
