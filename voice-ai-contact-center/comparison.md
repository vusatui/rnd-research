# Voice AI agents for contact centres: approaches and tools compared (as of 2026-12-07, re-checked 2026-12-14)

> **General information, not legal advice.** Legend as in `research.md`: ✅ verified on primary page/law/our own run, 🟡 vendor claim,
> 🟠 secondary (or primary known through a search summary), ❌ unverified, 🧪 measured in our workshop, 🔮 forecast.
> We **ran** only: faster-whisper 1.2.1 (Whisper tiny.en/base.en/small.en), Piper 1.9.0, Smart Turn v3.2, webrtcvad, two free OpenRouter models
> (Nemotron 3.5 Lightning and Super), Gemma 4 E2B on Ollama, and our own scripts. Everything else is described from public documentation and pricing
> pages and marked as not tested. Prices are list prices on the date read; nothing here rates a vendor.

## 1. Five questions behind "replace the IVR"

| Question the business really asks | Toolbox | What we found |
|---|---|---|
| Which calls can an agent finish on its own? | Call-type analysis + tool-backed intents + hand-off rules (lab 4) | routine tool-backed calls: 15/16 scripted calls right on free models 🧪; judgement calls (spouse, vulnerable customer) are where it fails |
| Will callers put up with it? | Latency budget, turn-taking, barge-in (labs 1-2) | 1.4-2.5 s to first audio on our CPU cascade vs a ~200 ms human gap ✅/🧪; timeouts can't fix turn-taking 🧪 |
| Can it hear account numbers on a phone line? | STT choice, biasing, confirmation design (lab 3) | 20-70 % of entities right on noisy 8 kHz audio, 35-85 % with CRM biasing 🧪 |
| Is it allowed? | AI disclosure, human access, recording and card-data rules | EU AI Act Art. 50(1) since 2 Aug 2026 ✅; human intervention in distance financial services 🟠; TCPA for AI voices ✅; PCI DSS for card data ✅ |
| Does it pay? | Cost per minute + cost per resolved contact (lab 5) | $0.02-$0.11/min list price stacks 🧪; the human minutes of escalated calls dominate |

## 2. Architectures

| Approach | How it works | Strengths | Weaknesses | Our evidence |
|---|---|---|---|---|
| **Classic IVR** (DTMF / keyword menus) | deterministic menu tree | predictable, cheap, compliant by construction | callers hate menus; no real resolution beyond simple self-service | not tested |
| **IVR + agent assist** | humans take the call, AI suggests answers and writes summaries | lowest risk; no AI talks to customers | no containment; savings only in handle time | not tested; CX Today calls it the "lower-risk entry point" 🟠 |
| **Cascade** STT -> text LLM + tools -> TTS | three swappable parts, connected by streaming | transcript for free (audit, evals), any LLM, per-part tuning (STT biasing, TTS voice), cheapest per minute | latency adds up across stages; loses tone and prosody; turn-taking is your problem | labs 1-4 🧪 |
| **Speech-to-speech** (gpt-realtime-2.1, Gemini Live, Nova Sonic) | one audio-native model, tools via function calling | lowest latency, hears tone, built-in barge-in | audio tokens re-read every answer (cost grows with call length unless cached) ✅; harder to inspect and test; vendor lock-in | cost model only (lab 5) 🧪 from list prices ✅ |
| **Hybrid** | S2S for the conversation, text LLM or code for hard steps; or cascade with an audio turn model | balances latency and control | two stacks to run | not tested |

τ-voice (vendor benchmark): best audio-native agent 67 % pass@1 vs ~85 % for the best text agents on the same tasks 🟡; no published cascaded baseline ❌.

## 3. Build options

| Option | Examples | Pricing model (list) | You own | Marker |
|---|---|---|---|---|
| **CCaaS suite with AI agents** | Amazon Connect (Nova Sonic included), Microsoft Dynamics 365 Contact Center + Copilot Studio, Google, Genesys, NICE, Salesforce, Five9 | per minute ($0.038/min Connect voice service ✅) or per seat + credits (Microsoft 🟠) | flows and prompts inside the suite | Connect price ✅; others not read ❌ |
| **Voice-agent platform** (bring a number or SIP) | Retell, Vapi, ElevenLabs Agents, Deepgram Voice Agent, Twilio ConversationRelay | $0.05-$0.08/min platform + models / telephony (all-in $0.07-$0.31/min on Retell) ✅ | the agent logic, tools, evals | prices ✅, capabilities 🟡 |
| **Open-source framework** | Pipecat (BSD-2) ✅, LiveKit Agents (Apache-2.0 framework; turn-detector weights under the LiveKit Model License) ✅/🟠 | your hosting + per-use STT/LLM/TTS | everything, including the 2 a.m. pages | not run here (our labs use the same building blocks directly) |
| **Speech-to-speech API direct** | OpenAI Realtime, Gemini Live | per audio token ✅ (OpenAI), 🟠 (Google) | session handling, telephony bridge, tools | not run |

## 4. When is the caller done? Turn-detection options

| Option | Licence | Median wait after speech ends | Cut into hesitation pauses | Notes |
|---|---|---|---|---|
| VAD + silence 600 ms | webrtcvad (open source) | 631 ms 🧪 | 15/16 🧪 | fast but talks over people |
| VAD + silence 1,200 ms | - | 1,256 ms 🧪 | 0/16 🧪 | safe but slow on every turn |
| **Smart Turn v3.2** (audio model, Whisper-tiny encoder, 8 MB) | BSD-2-Clause ✅ | 312 ms 🧪 (84 ms CPU per check) | 8/16 🧪 | default in Pipecat ✅; 23 languages 🟡 |
| Transcript rule ("ends on 'and', 'because', 'is'") | our code | 493 ms 🧪 | 6/16 🧪 | needs an STT pass per check; English-only heuristics |
| LiveKit turn detector (text model) | LiveKit Model License (only with LiveKit Agents) 🟠 | not tested | not tested | text-based, multilingual 🟡 |
| Speech-to-speech built-in | proprietary | not tested | not tested | "improved interruption behavior" for gpt-realtime-2.1 🟡 |

Barge-in: a 200 ms VAD trigger caught 8/8 interruptions but stopped on 10/10 backchannels; a backchannel filter cut that to 3/10 for ~1 s of talk-over;
residual echo at -30 dB made the agent stop on silence 🧪. Use acoustic echo cancellation and test with echo.

## 5. Hearing entities: STT options for phone audio

| Option | Licence / price | Entities right, noisy phone (street / babble) | With caller's CRM details as prompt | Speed (RTF on 8 vCPU) |
|---|---|---|---|---|
| Whisper tiny.en (faster-whisper) | MIT, local | 7/20 / 4/20 🧪 | 14/20 / 7/20 🧪 | 0.08 |
| Whisper base.en | MIT, local | 8/20 / 6/20 🧪 | 16/20 / 12/20 🧪 | 0.10 |
| Whisper small.en | MIT, local | 14/20 / 8/20 🧪 | 17/20 / 12/20 🧪 | 0.25 |
| Deepgram Nova-3 streaming | $0.0048/min promo (was $0.0077) ✅; keyterm prompting 🟡 | not tested | not tested | streaming |
| Speech-to-speech models | per audio token | not tested; "improved alphanumeric recognition" in gpt-realtime-2.1 🟡 | - | - |

Design beats model size: ask for digits in groups, read back the last four, offer DTMF for long numbers and card data, confirm before acting.
Whisper wrote text on 1-3 of 5 non-speech clips (hold music, DTMF, background talkers) 🧪: gate STT with VAD and never act on a transcript of silence.

## 6. What a minute costs (list prices read 2026-12-07, 4-minute call, inbound telephony $0.0085/min included)

| Stack | $/min | Notes |
|---|---|---|
| OpenAI gpt-realtime-2.1-mini, cached history | 0.024 | model cost grows slowly with length when cached ✅ |
| Self-built cascade (Deepgram STT + text LLM + Aura-2 TTS) | 0.028 | plus your hosting and engineering (not priced) |
| Amazon Connect voice (Nova Sonic incl.) | 0.046 | suite features included |
| OpenAI gpt-realtime-2.1, cached history | 0.051 | |
| Twilio ConversationRelay + text LLM | 0.082 | |
| Deepgram Voice Agent API (Standard) | 0.084 | |
| ElevenLabs Agents + text LLM | 0.092 | burst calls $0.16/min ✅ |
| Retell (infra + platform voice + GPT 5.4 mini) | 0.102 | AI fee stops after transfer ✅ |
| Vapi (hosting + models at cost, mid calculator range) | 0.105 | |
| OpenAI gpt-realtime-2.1, **no cache** | **0.244** | model-only cost $0.10/min at 1 min -> $0.60/min at 12 min |

All 🧪 computed by `ex5_evals_cost/cost_model.py` from the prices in `prices.yaml` ✅ and our assumptions (talk share, turns, characters).
The human side is an assumption ($0.75/min, 6-minute handle time): human-only $4.50 per contact; AI at 70 % containment $1.46-1.72;
break-even containment 2-8 %. Gartner forecasts cost per resolution above $3 by 2030 🔮.

## 7. Evaluation and observability tools

| Tool / approach | What it checks | Marker |
|---|---|---|
| Deterministic checks on transcripts (lab 5) | disclosure, "I'm human" claims, data before verification, read-back of full numbers, phone-friendly replies, hand-off summary | 🧪 ours, cheap and exact |
| Back-end state as ground truth (lab 4, τ-bench style) | did the right tool run with the right arguments, did anything leak | 🧪 ours; τ-bench/τ-voice do the same at scale 🟡 (MIT ✅) |
| LLM-as-judge | overall "handled correctly?" | 🧪 69 % agreement with ground truth in our run; measure before trusting |
| Simulated callers (scripted or LLM-driven, with audio effects) | regressions before release | τ-voice ✅ open source; our lab uses rule-based text callers |
| CX observability (per-turn latency, silences, fallbacks) | production drift | recommended by CX Today's sources 🟠; not tested |

## 8. Decision guide (opinion)

1. **Start from call types, not "replace the IVR".** Pick 3-5 high-volume, tool-backed intents; route everything else to humans from day one.
2. **Default to a cascade** when you need audit, custom STT biasing, any LLM, or the lowest list price; **consider speech-to-speech** when latency
   and tone matter more than inspectability, and model the cost at your real call length with caching on.
3. **Buy the platform, own the policy.** A voice-agent platform or CCaaS saves months of telephony work; keep tools, guards, hand-off rules and
   evals in your own code so you can switch.
4. **Put hard rules in code** (verification before account tools, plan limits, AI disclosure in the greeting, DTMF for card data) and test
   judgement cases with scripted callers.
5. **Budget for the hand-off**: a warm transfer with a summary, measured. The escalated call is the expensive one.
6. **Measure cost per resolved contact and repeat contacts**, not containment.
