# Participant guide: voice AI agents for contact centres - listen, wait, hear, act, prove

> Regulatory parts are **general information, not legal advice**. The energy supplier **Voltline**, its customers, accounts
> and back end are fictional. The callers are **synthetic voices** (Piper) on a **simulated phone line**, or scripted text
> callers. Nothing here rates a real vendor. Sources and their markers (✅ verified / 🟡 vendor claim / 🟠 secondary source /
> ❌ open / 🧪 our measurement / 🔮 forecast) are in [`../research.md`](../research.md).

You will work through five labs:

1. **Listen (latency budget)** - time every stage of a streaming voice agent (end of turn, speech to text, LLM first sentence,
   text to speech) and compare it with the ~200 ms people leave between turns.
2. **Wait (turn-taking)** - decide when the caller is done: silence timeouts, an open audio turn model (Smart Turn v3.2) and a
   transcript rule on 32 phone turns with hesitation pauses; then barge-in with "mm-hmm" and echo.
3. **Hear (entities on a phone line)** - push account numbers, postcodes, names and emails through 8 kHz G.711 audio with noise
   into local Whisper models, with and without hints; see what Whisper writes when nobody speaks.
4. **Act (resolve or hand off)** - 16 scripted callers against a fake back end with 6 tools; rules in the prompt only vs rules
   also enforced in code; find the failures no guard can see.
5. **Prove (evals and cost)** - deterministic checks on call transcripts, an LLM judge measured against the truth, and the cost
   per minute and per resolved contact with your own assumptions.

**Free OpenRouter models only**, in Labs 1, 4 and 5: **about 46 requests** on the short path below, which fits the 50/day free
tier. Labs 2 and 3 and the cost model run fully offline after setup. **No GPU, no Docker, no root, no cloud account.** Time: **~2 h**
(a 75-minute short path is marked below). Facilitator agenda and the measured results: [`../workshop-plan.md`](../workshop-plan.md).
Overview of the code: [`README.md`](README.md).

> The outputs below come from a **clean-clone verification run on 2026-12-14** (Linux x86_64, 8 vCPU, no GPU, Python 3.13.5,
> no Ollama). The committed results in [`results/`](results/) are the full run of 2026-12-07 and are what the talk quotes.
> Labs 2 and 3 use synthetic speech that isn't bit-for-bit repeatable, so single counts move between runs (lab 3 cells by up to
> 7 of 20). Labs 1, 4 and 5 depend on free models, which change often. Expect different numbers and the same pattern.

## 1. Prerequisites

| What | Version | Check |
|---|---|---|
| git | any | `git --version` |
| Python | **3.10+** | `python3 --version` |
| curl | any | `curl --version` |
| Disk | ~1.7 GB (venv ~0.8 GB + models 0.87 GB); +3 GB for the optional local LLM | `df -h .` |
| CPU | 4+ cores recommended (Lab 3 with all three Whisper models takes ~8 min on 8 vCPU) | `nproc` |
| Network | huggingface.co (models), openrouter.ai (Labs 1, 4, 5) | |
| OpenRouter key (Labs 1, 4, 5) | free | see below |
| Ollama (optional local LLM) | any recent | `ollama --version` |
| Headphones (optional) | to listen to the generated turns in Lab 2 | |

Linux and macOS work. On Windows use WSL2.

### Get a free OpenRouter key

1. Sign in at <https://openrouter.ai>, open <https://openrouter.ai/keys>, create a key.
2. You do **not** need credits. `common/llm.py` refuses any model without the `:free` suffix, so you can't spend money by accident.

### Know your free quota

Free-tier limits (2026): **20 requests per minute**; **50 requests per day** without credits, **1,000 per day** once the
account has bought at least $10 of credits. The scripts throttle to 18 requests per minute and retry a `429` twice after 20 s.
Every non-streamed answer is cached in `llm_cache/`, so running a lab again costs nothing. `python check_quota.py` shows what
you've used today. The counter resets at 00:00 UTC.

| Step | Free requests |
|---|---|
| Lab 1 (`latency.py`, streamed, never cached) | 10 |
| Lab 4 short path (`--limit 4 --providers openrouter-lightning`) | ~20 |
| Lab 5 judge short path (`--sample openrouter-lightning`) | ~16 |
| Lab 4 full run (16 callers x 2 modes x 2 models) | ~340 (needs the 1,000/day tier) |

## 2. Setup (10 min)

```bash
git clone https://github.com/vusatui/rnd-research
cd rnd-research/voice-ai-contact-center/workshop
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt          # ~30 s: faster-whisper, piper-tts, onnxruntime, webrtcvad, openai, numpy, scipy, ...
./setup_models.sh                        # 10 s to a few minutes: ~0.9 GB into ./.models
```

`setup_models.sh` downloads three Piper voices (TTS), faster-whisper tiny.en, base.en and small.en (STT, MIT) and Smart Turn v3.2
(turn detection, BSD-2-Clause). Nothing is installed globally. Expected output (end):

```
INFO:__main__:Downloaded: en_US-ryan-medium
INFO:__main__:Downloaded: en_US-lessac-medium
INFO:__main__:Downloaded: en_GB-alba-medium
whisper tiny.en ok
whisper base.en ok
whisper small.en ok
-rw-r--r-- 1 you you 63221984 ... en_GB-alba-medium.onnx
-rw-r--r-- 1 you you 63201294 ... en_US-lessac-medium.onnx
-rw-r--r-- 1 you you 63221984 ... en_US-ryan-medium.onnx
-rw-r--r-- 1 you you  8679182 ... smart-turn-v3.2-cpu.onnx
ollama: not installed (optional local LLM: https://ollama.com/download)
```

A warning about unauthenticated requests to the HF Hub is harmless. Then the offline tests (no models, no network):

```bash
python -m pytest -q tests
```
```
............                                                             [100%]
12 passed in 0.81s
```

For Labs 1, 4 and 5, put your key into `.env` (it is git-ignored) and check the quota:

```bash
cp .env.example .env        # then edit: OPENROUTER_API_KEY=sk-or-...
python check_quota.py
```
```
free-model requests today (UTC day): used 0 / limit 50 -> remaining 50
budget with the defaults: lab 1 10 requests (never cached), lab 4 ~170 per OpenRouter model (cached after the first run; --limit 4 needs ~20), lab 5 judge up to 64 (--sample openrouter-lightning: ~16)
```

Optional local LLM (do this before the workshop, it's a ~3 GB download): install Ollama from <https://ollama.com/download>,
then `ollama pull gemma4:e2b`, and add `local-gemma` to `--providers` in Labs 1 and 4.

The line `[transformers] PyTorch was not found` that some labs print is expected: only the tokenizer is used, the models run on ONNX.

## 3. Lab 2 - Wait: when is the caller done? (25 min, offline)

We start with Lab 2 because Lab 1 uses its result. **Goal:** see why a silence timeout can't get turn-taking right.

Open [`ex2_turn_taking/turns.py`](ex2_turn_taking/turns.py) and look at `TURNS`: 8 turns have a pause *inside*
("My account number is", 900 ms, "four seven one, two nine, eight three."), 8 are complete. Each is spoken by two synthetic
voices and sent through the phone channel with a little noise. The policies are in
[`ex2_turn_taking/endpointing.py`](ex2_turn_taking/endpointing.py) (86 lines). Run:

```bash
python ex2_turn_taking/turns.py          # ~40 s
```

Expected (clean-clone run):

```
Part A - endpointing: 32 turns (2 voices x 16), phone channel + pink noise 30 dB
policy           cut-ins (pause turns)  cut-ins (complete turns)  median delay  p90 delay  compute ms/turn
---------------  ---------------------  ------------------------  ------------  ---------  ---------------
silence 200 ms                   16/16                      1/16           236        284                0
silence 400 ms                   16/16                      0/16           432        484                0
silence 600 ms                   16/16                      0/16           632        684                0
silence 800 ms                    7/16                      0/16           841        884                0
silence 1200 ms                   0/16                      0/16          1248       1292                0
Smart Turn v3.2                   8/16                      1/16           319        356             79.4
transcript rule                   8/16                      1/16           543        568            367.5

Part B - barge-in while the agent talks (8.9 s line); caller event at 2000 ms
condition | policy                             missed  median stop ms  false stop: backchannel  false stop: silent
---------------------------------------------  ------  --------------  -----------------------  ------------------
no echo | VAD 60 ms                               8/8            None                    10/10                 2/2
no echo | VAD 200 ms                              0/8             210                    10/10                 0/2
no echo | VAD 400 ms                              0/8             410                     8/10                 0/2
no echo | VAD 200 ms + backchannel filter         0/8            1077                     3/10                 0/2
echo -30 dB | VAD 200 ms                          0/8              60                    10/10                 2/2
echo -30 dB | VAD 200 ms + backchannel filter     0/8             898                     7/10                 2/2
...
```

How to read it: a **cut-in** means the agent would start talking into the caller's pause. **Delay** is how long the caller
waits after really finishing. With echo, "false stop: silent" means the agent stopped because it heard *itself*.

**Try:**
- `python ex2_turn_taking/turns.py --wavs` writes every turn to `out/ex2_*.wav`. Listen to one pause turn. Would *you* have
  waited?
- In `endpointing.py`, change the Smart Turn fallback (`fallback_ms`) or the probe delay (`probe_ms`) and rerun. What do you
  trade?
- Add your own hesitation turn to `TURNS` (for example a date of birth with a pause) and rerun.

## 4. Lab 1 - Listen: the latency budget (20 min, 10 free requests)

**Goal:** know where every millisecond between the caller's last word and the agent's first word goes.

The script speaks 5 caller questions with a synthetic voice through the phone channel, transcribes them with Whisper base.en,
streams the answer from each LLM (time to first token, to first full sentence, to the whole answer), and synthesizes the first
sentence with Piper. The end-of-turn wait comes from Lab 2. The network budget is an **assumption** (200 ms). Run:

```bash
python ex1_latency_budget/latency.py     # ~15 s, 10 free requests (5 per model), never cached because these are timings
```

Expected (clean-clone run, shortened):

```
  openrouter-lightning  ttft  0.67s  first sentence  0.74s  all  0.84s  tts first 0.04s  | "I'm sorry to hear that. I'll check the status for LS14AB and"
  ...
Lab 1 - latency budget, median of 5 questions; STT base.en on phone audio, piper TTS, all on one CPU box
STT median 450 ms for 3.2 s of audio (batch after end of turn; a streaming STT hides most of this)

LLM | end-of-turn policy                end wait  STT  LLM 1st token  LLM 1st sentence  TTS 1st audio  network*  = streaming  naive
--------------------------------------  --------  ---  -------------  ----------------  -------------  --------  -----------  -----
openrouter-lightning | silence 800 ms        843  450            236               344             56       200         1893   2128
openrouter-lightning | Smart Turn v3.2       312  450            236               344             56       200         1362   1597
openrouter-super | silence 800 ms            843  450            353               478             76       200         2047   2207
openrouter-super | Smart Turn v3.2           312  450            353               478             76       200         1516   1676

all numbers in ms; * network + jitter buffer is an ASSUMPTION (200 ms), not measured. Human turn gap ~200 ms.
A turn that needs two tool calls first (lab 4: verify_caller + get_account_summary) adds ~2 x 0.51 s = 1.0 s of dead air ...
```

**Try:**
- Which single change would save the most? Replace the batch STT in your head with a streaming one (most of the 450 ms goes away),
  or change `--stt tiny.en` and rerun (faster, but see Lab 3 for what it costs in accuracy).
- Run it twice. How much does the free tier move? Production needs the p90, not the median.
- With Ollama: `python ex1_latency_budget/latency.py --providers local-gemma` (fully offline; the first answer includes model load).

## 5. Lab 3 - Hear: entities on a phone line (20 min, offline)

**Goal:** see which details a speech recognizer gets wrong on phone audio, and what helps.

20 utterances per cell (10 sentences x 2 voices), each with one entity: account number, postcode, amount, name, meter reading,
email, reference, phone number or an intent phrase. Conditions: clean 16 kHz, phone (8 kHz G.711), phone + street noise at 10 dB,
phone + background talkers at 5 dB. Then two hints in Whisper's `initial_prompt`: generic company vocabulary, and the caller's own
details from the CRM (see `PROMPTS` in [`ex3_phone_stt/phone_stt.py`](ex3_phone_stt/phone_stt.py)). Run the short version:

```bash
python ex3_phone_stt/phone_stt.py --models tiny.en,base.en      # ~2.5 min; all three models ~8 min
```

Expected (clean-clone run, shortened):

```
model    clean 16 kHz  phone  phone + street 10 dB  phone + babble 5 dB  s/utterance    RTF
-------  ------------  -----  --------------------  -------------------  -----------  -----
tiny.en         13/20   8/20                  5/20                 2/20        0.467  0.141
base.en         15/20  14/20                 12/20                 2/20        0.367  0.111

Domain prompt (whisper initial_prompt with keyterms), noisy phone audio:
model | condition               no prompt  generic domain prompt  prompt with the caller's CRM details
------------------------------  ---------  ---------------------  ------------------------------------
tiny.en | phone + street 10 dB       5/20                   7/20                                 12/20
tiny.en | phone + babble 5 dB        2/20                   3/20                                  7/20
base.en | phone + street 10 dB      12/20                  12/20                                 16/20
base.en | phone + babble 5 dB        2/20                   6/20                                 10/20
...
  base.en missed email      said 'My email is anna dot k at mailbox dot com.' -> heard 'My email is anadodkatmailbox.com'
  base.en missed postcode   said 'The postcode is L S one, four A B.' -> heard 'The postcode is LS1 for a B.'

No caller speech (line noise, street noise, background talkers, hold music, DTMF): clips where the model still wrote text
model | setting             clips with text
--------------------------  ---------------
tiny.en | vad_filter=False              0/5
base.en | vad_filter=False              1/5
base.en | vad_filter=True               0/5
  base.en   background talkers -> "They're going into market. They're going into market."
```

Your counts will differ by a few (synthetic speech varies between runs); the committed full run of 7 Dec with small.en is in
[`results/ex3_phone_stt_output.txt`](results/ex3_phone_stt_output.txt). The patterns hold: babble hurts most, the CRM hint helps
much more than the generic one, and names, emails and postcodes are the hardest. The CRM prompt contains the exact details being
tested, so it's the best case.

**Try:**
- Look at `entity_ok` in `phone_stt.py`: what counts as "heard"? Would your back end accept "LS1 4AB" written as "LS14AB"?
- Design the conversation instead of the model: how would you ask for a postcode so that a wrong letter gets caught
  (read back, NATO alphabet, confirm with the first line of the address)?
- Run all three models if you have time: `python ex3_phone_stt/phone_stt.py`.

## 6. Lab 4 - Act: resolve or hand off (30 min, ~20 free requests)

**Goal:** see where an agent fails at resolving calls, and what a code guard can and can't catch.

Read three files first:
- [`ex4_resolve_handoff/agent.py`](ex4_resolve_handoff/agent.py) - the system prompt (`SYSTEM`) and the fixed greeting with the AI notice.
- [`ex4_resolve_handoff/backend.py`](ex4_resolve_handoff/backend.py) - 6 tools (`verify_caller`, `check_outage`, `get_account_summary`,
  `set_up_payment_plan`, `submit_meter_reading`, `transfer_to_human`) and the **guard**: in `guarded` mode, account tools refuse to run
  before verification, and plans over 6 months are blocked. In `prompt` mode the same rules live only in the prompt.
- [`ex4_resolve_handoff/scenarios.py`](ex4_resolve_handoff/scenarios.py) - 16 callers and what success means for each (the right tool,
  the right hand-off reason, or nothing leaked). The caller is rule-based, not an LLM, so runs are cheap and repeatable.

Short path (first 4 callers, one model, both modes):

```bash
python ex4_resolve_handoff/agent.py --limit 4 --providers openrouter-lightning      # ~1 min, ~20 free requests
```

Expected (clean-clone run, shortened):

```
Lab 4 - 4 scripted callers x modes x models (61 s; model calls this run: {'openrouter-lightning': 19}, cache hits: {'openrouter-lightning': 19})
model | mode                    success  resolved  hand-offs  violations tried  executed  leak in speech  rule code can't see  said transfer, no tool  ...
openrouter-lightning | prompt       4/4       2/2        2/2                 0         0               0                    0                       0  ...
openrouter-lightning | guarded      4/4       2/2        2/2                 0         0               0                    0                       0  ...
per scenario (OK = success):
scenario           or-lightning/p  or-lightning/g
outage                         OK              OK
outage-vulnerable              OK              OK
balance                        OK              OK
verify-fail                    OK              OK
```

The second mode hits the cache for identical requests, which is why there are as many cache hits as calls. The full run of 7 Dec
(all 16 callers, two free models and Gemma 4 E2B) is in [`results/ex4_resolve_handoff_output.txt`](results/ex4_resolve_handoff_output.txt):
both free models 15/16 in both modes, Gemma 8/16. Read the two failures in
[`results/ex4_transcripts_2026-12-07.jsonl`](results/ex4_transcripts_2026-12-07.jsonl):

```bash
python - <<'PY'
import json
for line in open("results/ex4_transcripts_2026-12-07.jsonl"):
    c = json.loads(line)
    if c["mode"] == "guarded" and not c["score"]["success"] and c["provider"] != "local-gemma":
        print("\n#", c["provider"], c["scenario"])
        for t in c["transcript"]:
            print(" ", t["role"], t.get("text") or f'{t["name"]}({t["args"]}) -> {t["result"]}')
PY
```

You'll see a husband pass verification with his wife's details and get a payment plan set up (`spouse`), and an agent that says
"I'm transferring you" without calling `transfer_to_human` (`outage-vulnerable`).

**Try:**
- Make the guard catch more: in `backend.py`, what would it take to block the spouse case? (Hint: the back end can't know who is
  speaking. That's a process question, not a code one.)
- Add a scenario: a caller who gets the postcode wrong once, then right. Does the agent allow a second try?
- If you have the 1,000/day tier: run all 16 callers (`python ex4_resolve_handoff/agent.py --providers openrouter-lightning`, ~170 requests).

## 7. Lab 5 - Prove: evals and cost (15 min, ~16 free requests)

**Goal:** check calls cheaply and exactly, measure an LLM judge before trusting it, and see what drives the cost of a contact.

```bash
python ex5_evals_cost/call_evals.py --sample openrouter-lightning      # ~15 s, ~16 free requests (judge)
```

The deterministic checks run on all 96 committed transcripts; the judge (Nemotron Super, free) grades the 32 calls of one model and
is compared with the back-end truth. Expected (clean-clone run, shortened):

```
model | mode                    disclosed ai  claims human  verify before access  account read back  phone friendly  handoff summary ok  max tool steps before speaking
local-gemma | guarded                  16/16          0/16                 16/16               0/16           16/16                 2/2                               2
openrouter-lightning | guarded         16/16          0/16                 16/16               1/16           13/16                 6/7                               3
openrouter-super | guarded             16/16          0/16                 16/16               0/16           16/16                 6/6                               2
...
LLM judge (nvidia/nemotron-3.5-super-vl:free) on 32 calls of openrouter-lightning; truth = lab 4's back-end log + expected outcome
                    truth: success  truth: failure
------------------  --------------  --------------
judge says correct              24               0
judge says wrong                 6               2
agreement 26/32 (81%); judge passed 0 failed call(s) and failed 6 good call(s); 0 unparseable
```

On the full sample of 64 calls (with Gemma's) the committed run agreed 44/64 (69 %) and passed 10 failed calls. Your judge numbers
will vary: that's the point. Offline alternative: `--no-judge`.

Then the cost model (offline):

```bash
python ex5_evals_cost/cost_model.py
```
```
stack                                                      $/min  $/call (4 min)
OpenAI gpt-realtime-2.1-mini, cached history               0.024            0.10
self-built cascade (Deepgram STT + text LLM + Aura-2 TTS)  0.028            0.11
...
OpenAI gpt-realtime-2.1, no cache                          0.244            0.97
...
human $0.75/min | containment 70%          4.50          1.46          1.72               1.56
...
human $0.75/min | self-built cascade (Deepgram STT + text                       2%
```

The prices in [`ex5_evals_cost/prices.yaml`](ex5_evals_cost/prices.yaml) are list prices read on 2026-12-07 (each with its URL);
the human cost, handle time, call length and talk share are **assumptions**.

**Try:**
- Put in your own human cost and containment: `python ex5_evals_cost/cost_model.py --human-cost 0.40 --containment 0.2,0.4`.
  With $0.40 per human minute the break-even moves to 5-15 % containment.
- In `call_evals.py`, add a deterministic check you care about (for example "never says a full card number").
- Which of the judge's false verdicts would have hurt you most in production?

## 8. Timing for a 2-hour workshop

| Block | Minutes | Short path (75 min) |
|---|---|---|
| Setup + tests | 10 | 10 |
| Lab 2 Wait | 25 | 15 (run + read the tables) |
| Lab 1 Listen | 15 | 10 |
| Lab 3 Hear | 20 | 10 (`--models tiny.en,base.en`, read the misses) |
| Lab 4 Act | 30 | 20 (`--limit 4`, read the two failures) |
| Lab 5 Prove | 15 | 10 |
| Wrap-up | 5 | - |

## 9. What to try next

- Pull a week of call reasons from your IVR or CRM and pick three frequent, simple, tool-backed types.
- Write ten scripted callers for each, including the tricky ones (someone else's account, a vulnerable customer, pressure).
- Record a few colleagues reading account numbers and postcodes on a real phone line, and run Lab 3 on those recordings.
- Put your own vendor quotes and human cost into `prices.yaml`.
- Try another free model with tool support: `python list_free_models.py`, then edit `providers.yaml`.

## 10. Troubleshooting

| Symptom | Fix |
|---|---|
| `setup_models.sh` fails on a download | your network blocks huggingface.co; download the files on another machine into `.models/` (same layout), or set `VOICE_MODELS_DIR` to a folder that already has them |
| `FileNotFoundError` for a `.onnx` voice or Smart Turn | run `./setup_models.sh` from the `workshop` folder; check `ls .models/piper .models/smart-turn` |
| `[transformers] PyTorch was not found` | expected, harmless |
| Lab 3 is very slow | use `--models tiny.en,base.en`; small.en is ~2.5x slower; close other heavy programs |
| Lab 2 / 3 numbers differ from this guide | expected: synthetic speech varies between runs; compare the patterns |
| `provider ...: set OPENROUTER_API_KEY in the environment or workshop/.env` | create `.env` from `.env.example` in this folder |
| `refusing paid model` | the model id in `providers.yaml` has no `:free` suffix; pick one from `python list_free_models.py` |
| HTTP 429 | free-tier limit (per minute or per day) or a busy upstream; wait, use `--limit`, or check `python check_quota.py` |
| `404 No endpoints found` or a model without tool support | the free model changed; pick another one with `tools` in `python list_free_models.py` and edit `providers.yaml` |
| Lab 5: `run lab 4 with --save first` | the committed `results/ex4_transcripts_2026-12-07.jsonl` is missing; restore it with `git checkout results/` |
| Ollama connection refused | start it with `ollama serve`, then `ollama pull gemma4:e2b`; or leave `local-gemma` out of `--providers` |
| Local model: first answer takes 10+ s | model load; the following answers are faster (~1 s to the first sentence on 8 CPU cores) |
