# Voice AI agents for contact centres - research notes

> Engineering-oriented reading of public sources as of **2026-12-07**, re-checked 2026-12-14. The regulatory parts are **general information, not legal advice**.
> Vendor prices and claims change fast; every price below was read on the vendor's public page on the date given. Nothing here rates a vendor.

Question behind the topic (the typical ask): *"Replace IVR with an agent that resolves issues."* What is real in 2026, what does a voice agent
cost per minute and per resolved call, which parts are hard (latency, turn-taking, hearing numbers on a phone line, knowing when to hand off),
which rules apply, and what can we build and measure today with free and local components?

Legend (same as the other topics):
- ✅ **verified**: read on the primary page (law text, authority page, vendor docs or pricing page for that vendor's own price, paper, our own tool output).
- 🟡 **vendor-claim**: a vendor describing its own product, results or benchmark.
- 🟠 **secondary**: press, blog, law-firm note, analyst summary, or a primary page known to us only through a search-result summary.
- ❌ **unpublished / unverified / disputed**.
- 🧪 **measured by us** in the workshop (`workshop/`, raw results in `workshop/results/`).
- 🔮 **forecast / expectation**, not a fact.

## TL;DR (key findings)

1. **The demand is real, the forecasts are loud, and they disagree.** The issue's demand signal, CX Today (10 Jun 2026), says voice AI "has crossed a
   meaningful adoption threshold" and quotes vendor case studies (60 % containment at one credit union) 🟠 ([CX Today](https://cxtoday.com/why-voice-ai-adoption-is-accelerating-in-2026)).
   Gartner has forecast both that agentic AI will "autonomously resolve 80 % of common customer service issues" by 2029 🔮
   ([5 Mar 2025](https://www.gartner.com/en/newsroom/press-releases/2025-03-05-gartner-predicts-agentic-ai-will-autonomously-resolve-80-percent-of-common-customer-service-issues-without-human-intervention-by-20290))
   and that GenAI **cost per resolution will exceed $3 by 2030**, "higher than many B2C offshore human agents" 🔮
   ([26 Jan 2026](https://www.gartner.com/en/newsroom/press-releases/2026-01-26-gartner-predicts-genai-cost-per-resolution-for-customer-service-will-exceed-offshore-human-agent-costs-by-2030)).
   In Gartner's late-2025 survey, 91 % of service leaders are under executive pressure to implement AI ✅ (survey, [17 Dec 2025](https://www.gartner.com/en/newsroom/press-releases/2025-12-17-customer-service-and-support-leaders-must-prioritize-blending-human-strengths-with-ai-intelligence-in-2026));
   in its Dec 2023 customer survey, 64 % of customers would prefer companies didn't use AI for service ✅ (survey, [9 Jul 2024](https://www.gartner.com/en/newsroom/press-releases/2024-07-09-gartner-survey-finds-64-percent-of-customers-would-prefer-that-companies-didnt-use-ai-for-customer-service)).
2. **Two architectures, one trade-off.** A *cascade* (speech-to-text -> text LLM with tools -> text-to-speech) is debuggable, swappable and cheap per
   minute; *speech-to-speech* models (OpenAI gpt-realtime-2.1, Gemini Live, Amazon Nova Sonic) hear tone and react faster but bill audio tokens and
   re-read the conversation on every answer ✅ ([OpenAI cost guide](https://developers.openai.com/api/docs/guides/voice-latency-cost?voice-api=realtime)).
   On Sierra's τ-voice benchmark (278 τ-bench tasks under realistic audio), the best audio-native agent went from 30 % to 67 % pass@1 in eight months,
   against ~85 % for the best text agents on the same tasks 🟡 (vendor benchmark, [Sierra, 1 May 2026](https://sierra.ai/blog/tau-voice-benchmarking-real-time-voice-agents-on-real-world-tasks), [paper](https://www.arxiv.org/pdf/2603.13686)).
   Voice still costs task success.
3. **The bar is ~200 ms.** Across 10 languages, the typical gap between conversational turns is 0-200 ms (mean ~208 ms) ✅ ([Stivers et al., PNAS 2009](https://www.pnas.org/doi/10.1073/pnas.0903616106)).
   Our measured cascade on one CPU box takes about **1.4-2.5 s** from the end of the caller's turn to the first agent audio with streaming
   (1.4-2.0 s with an audio turn model, 1.9-2.5 s with an 800 ms silence timeout; 200 ms of network is assumed, not measured) 🧪 (lab 1).
   The end-of-turn wait alone is 0.3-0.85 s, and every tool call before the first word adds ~0.5 s of dead air 🧪.
4. **Turn-taking is the hardest UX problem, and a timeout can't solve it.** With fixed silence timeouts, settings up to 600 ms cut into 15-16 of 16
   hesitation pauses in our test set; 1,200 ms cut into none but made every answer 1.25 s late. Smart Turn v3.2 (open audio model, BSD-2) cut the
   wait to a median of 312 ms but still cut into 8 of 16 pauses (9 of 16 on a re-run) 🧪 (lab 2). Barge-in needs echo cancellation: with -30 dB
   of residual echo, a 200 ms VAD trigger stopped the agent on silence 🧪.
5. **The agent has to hear numbers through a phone line.** On 8 kHz G.711 audio with noise, local Whisper models got the entity right (account number,
   postcode, name, email, amount) in 20-70 % of utterances; a prompt with the caller's own CRM details raised that to 35-85 %; postcodes, names and
   email addresses failed most of the time even without noise 🧪 (lab 3). Whisper also wrote text on street noise, background talkers, hold music
   and DTMF; VAD filtering reduced that from 1-3 of 5 clips to 0-1 of 5 but didn't reliably remove it 🧪, consistent with published hallucination findings
   (~1 % of transcriptions with fabricated content) ✅ ([Koenecke et al., FAccT 2024](https://dl.acm.org/doi/fullHtml/10.1145/3630106.3658996)).
6. **Resolution is a judgement problem, and the tool boundary is where you enforce policy.** On 16 scripted callers, both free OpenRouter models got
   15 of 16 calls right, with or without a code guard on the tools; neither tried a blocked action, so the guard never fired 🧪 (lab 4). The two
   failures were judgement: one model verified a man calling "for my wife" with her valid details and set up a payment plan on her account
   (no code rule can see that); the other said "I'm transferring you" and never called the transfer tool. A 2B local model got 8 of 16, mostly by
   promising transfers it never made 🧪. An LLM judge agreed with the back-end truth on 44 of 64 calls (69 %) and passed 10 failed calls 🧪 (lab 5).
7. **Price per minute isn't the business case; price per resolved contact is.** List prices for a 4-minute call range from about **$0.02 to $0.11 per
   minute** across stacks in our model (telephony included; speech-to-speech without caching $0.24/min and rising with call length) 🧪 (lab 5, from
   list prices ✅). With an assumed $0.75/min human agent and a 6-minute handle time, every escalated call costs more than the whole AI minute bill,
   so containment and repeat calls drive the result, not the platform fee: in that (assumed) model AI is cheaper than human-only above 2-8 % containment 🧪.
8. **Rules: disclose, let people reach a human, protect card data.** EU AI Act Art. 50(1) has applied since 2 Aug 2026: people must be told they are
   interacting with an AI system unless obvious ✅ (see [`../ai-act-art50-transparency/`](../ai-act-art50-transparency/research.md)). There is no general
   EU "right to talk to a human" yet; Gartner forecast one by 2028 🔮; distance financial services already require human intervention on request
   since 19 Jun 2026 (Directive (EU) 2023/2673) 🟠. In the US, AI-generated voices count as "artificial" voices under the TCPA (FCC, Feb 2024) ✅.
   Card payments by voice fall under PCI DSS telephone guidance (DTMF masking, pause-and-resume recording) ✅.

## 1. Words first

| Term | Meaning here |
|---|---|
| **IVR** | Interactive voice response: menu trees ("press 1"), DTMF or keyword speech, deterministic. Still the front door of most contact centres. |
| **Voice agent** | An LLM-driven agent that talks on the phone, calls tools (CRM, billing, outage systems) and can finish a task or hand the call over. |
| **Cascade** | STT -> text LLM (+ tools) -> TTS, connected by streaming. Each part is replaceable and inspectable (you get a transcript for free). |
| **Speech-to-speech (S2S)** | One audio-native model takes caller audio and produces agent audio (gpt-realtime-2.1, Gemini Live, Nova Sonic). Tools via function calling. |
| **Endpointing / turn detection** | Deciding when the caller has finished their turn. VAD-only (silence timeout) or a turn model (audio or text). |
| **Barge-in** | The caller talks while the agent speaks; the agent must stop, fast, but not for "mm-hm". Needs acoustic echo cancellation (AEC). |
| **Containment** | Share of calls that end without a human. Not the same as **resolution**: a caller who hangs up angry is "contained". |
| **FCR / AHT** | First-contact resolution; average handle time (minutes per call). |
| **Warm transfer** | Hand-off where the human gets context (summary, verified identity) before or as they pick up, so the caller doesn't repeat themselves. |

## 2. Why now: demand signals (dated)

| Date | Signal | Marker |
|---|---|---|
| 31 Aug 2022 | Gartner: conversational AI will cut contact-centre agent labour costs by $80 bn in 2026; ~17 m agents worldwide; labour up to 95 % of contact-centre cost | 🔮 ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2022-08-31-gartner-predicts-conversational-ai-will-reduce-contac)) |
| 8 Feb 2024 | FCC: AI-generated voices are "artificial" voices under the TCPA (robocall rules) | ✅ ([FCC-24-17](https://docs.fcc.gov/public/attachments/FCC-24-17A1.pdf)) |
| 19 Feb 2024 | Gartner: the EU will mandate a "right to talk to a human" by 2028 | 🔮 ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2024-02-19-gartner-predicts-that-with-advances-in-genai-30-percent-of-fortune-500-companies-will-consolidate-postpurchase-tasks-into-a-unified-customer-facing-role-by-2027)) |
| 9 Jul 2024 | Gartner survey: 64 % of customers would prefer no AI in customer service; 53 % would consider switching | ✅ survey |
| 11 Dec 2024 | Gartner: 30 % of Fortune 500 will offer service through a single AI-enabled channel (text, image, sound) by 2028; fraud attempts +300 % by 2027 | 🔮 ([Gartner](https://www.gartner.com/en/newsroom/press-releases/2024-12-11-gartner-predicts-that-30-percent-of-fortune-500-companies-will-offer-service-through-only-a-single-ai-enabled-channel-by-2028)) |
| 5 Mar 2025 | Gartner: agentic AI resolves 80 % of common issues without humans by 2029, -30 % operating cost | 🔮 |
| May 2025 | Klarna says it will again hire humans for customer service after an AI-first push; CEO cites lower quality from a cost focus | 🟠 ([Fortune](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment/), [Bloomberg](https://www.bloomberg.com/news/articles/2025-05-08/klarna-turns-from-ai-to-real-person-customer-service)) |
| 28 Aug 2025 | OpenAI's first GA realtime model (`gpt-realtime-2025-08-28`), now deprecated in favour of gpt-realtime-2.1 | ✅ ([OpenAI model page](https://developers.openai.com/api/docs/models/gpt-realtime)) |
| 17 Dec 2025 | Gartner survey (321 leaders): 91 % under executive pressure to implement AI; >80 % expect to reduce agent headcount in 18 months | ✅ survey |
| 26 Jan 2026 | Gartner: GenAI cost per resolution > $3 by 2030; "right to talk to a human" rules will raise assisted volume by 30 % by 2028 | 🔮 |
| 1 May 2026 | Sierra's τ-voice benchmark: voice frontier 30 % -> 67 % pass@1 in eight months | 🟡 |
| 19 Jun 2026 | Directive (EU) 2023/2673 applies: right to human intervention when online tools are used for distance financial-services contracts | 🟠 ([summary on EUR-Lex](https://eur-lex.europa.eu/legal-content/uk/LSU/?uri=CELEX%3A32023L2673), [DLA Piper](https://www.dlapiper.com/en/insights/publications/2023/12/enhancing-consumer-rights-eu-directive-2023-2673-on-distance-financial-services-contracts-adopted)) |
| 10 Jun 2026 | CX Today: "Why voice AI adoption is accelerating in 2026" (the issue's signal); cites Gartner, a market forecast ($47.5 bn by 2034) and vendor cases | 🟠 |
| 2 Aug 2026 | EU AI Act Art. 50 applies (AI interaction disclosure) | ✅ |
| Q4 2026 | Digital Fairness Act proposal expected (consumer protection; content not known) | 🟠 ([QLOA citing EPRS](https://qloa.fr/en/blog-escalade-service-client-ia-relais-humain.html)) ❌ not checked at EPRS |

What the CX Today piece really contains: the "70 % of support interactions automated by end of 2027" and "$80 bn" figures are Gartner forecasts it
re-quotes; the credit-union numbers (29 % fewer human-handled contacts, wait times -71 %, abandonment 25 % -> 1 %, 60 % containment) are vendor case
studies; it also warns that pilots don't map onto the full call mix, that hidden dependencies (authentication, payments, CRM lookups) fail silently,
and that "latency-derived silence" makes production worse than the pilot 🟠. We could not find the "70 % by 2027" figure in a Gartner press release ❌.

## 3. How a voice agent works

```
caller ── PSTN / SIP ── media stream (8 kHz G.711, 20 ms frames) ──┐
                                                                   ▼
          ┌──────── VAD + turn detection ── STT (streaming) ── LLM + tools ── TTS (streaming) ──┐
          │                (when is the caller done?)          (CRM, billing,   (first sentence   │
          │                                                     hand-off)        first)           │
          └──────────── barge-in: caller speech while TTS plays -> stop TTS, cancel LLM ◄─────────┘
```

- **Telephony is narrowband.** Classic phone audio is 8 kHz, G.711 µ-law, ~300-3,400 Hz. Benchmarks that use it explicitly: τ-voice applies
  "G.711 µ-law compression at 8 kHz", muffling and frame drops ✅ ([Sierra](https://sierra.ai/blog/tau-voice-benchmarking-real-time-voice-agents-on-real-world-tasks)). Our lab 3 does the same.
- **Network delay budget.** ITU-T G.114 recommends keeping one-way mouth-to-ear delay below 150 ms for most applications to be "essentially
  transparent" (400 ms as a planning limit) ✅ ([ITU-T G.114](https://www.itu.int/rec/t-rec-g.114-200305-i)). The agent's processing comes on top.
- **Streaming everywhere.** The first audio can start after the first LLM sentence, not the whole answer. Piper and most cloud TTS synthesize
  sentence by sentence 🧪.
- **Turn detection options.** VAD with a silence timeout (webrtcvad, Silero); audio turn models such as Smart Turn v3.x (BSD-2-Clause, Whisper-tiny
  encoder + classifier, 8 MB CPU build, "as little as 10 ms" on some CPUs 🟡, ~65 ms on Pipecat Cloud 🟡; default in Pipecat since v0.0.102 ✅
  ([GitHub](https://github.com/pipecat-ai/smart-turn), [Pipecat docs](https://docs.pipecat.ai/api-reference/server/utilities/turn-detection/smart-turn-overview)));
  text-based turn models such as LiveKit's turn detector, whose weights are under the LiveKit Model License (use only with LiveKit Agents) while the
  framework is Apache-2.0 🟠 ([LiveKit docs](https://docs.livekit.io/agents/logic/turns/turn-detector/), [MODEL_LICENSE](https://github.com/livekit/agents/blob/HEAD/MODEL_LICENSE)).
  Smart Turn's own docs recommend VAD `stop_secs` 0.2 s plus a silence fallback (`stop_secs` 3 s by default) ✅.
- **Speech-to-speech token accounting** (OpenAI): user audio is 1 token per 100 ms, assistant audio 1 token per 50 ms; the conversation is kept
  server-side and counts as input on every response, so long sessions grow in cost unless truncated or cached ✅
  ([OpenAI](https://developers.openai.com/api/docs/guides/voice-latency-cost?voice-api=realtime)). OpenAI's newer GPT-Live bills per minute
  ($0.05 active, $0.02 standby) with the reasoning back end billed separately ✅ ([pricing](https://developers.openai.com/api/docs/pricing)).

## 4. Rules that apply (EU customer, plus US and payments) - general information

| Rule | What it means for a voice agent | Marker |
|---|---|---|
| EU AI Act Art. 50(1), applies since 2 Aug 2026 | Providers must design AI systems that interact with people so those people are informed they're talking to an AI, unless obvious. The Digital Omnibus (Reg. (EU) 2026/1744) left 50(1) unchanged. Our topic #4 measured that prompt-only disclosure fails; say it in code, in the greeting | ✅ ([EUR-Lex 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng); [`ai-act-art50-transparency`](../ai-act-art50-transparency/research.md)) |
| GDPR Art. 22 | No decision "based solely on automated processing" with legal or similarly significant effects without safeguards incl. human intervention; a refused refund or closed account by an agent can come close | 🟠 (reading as summarised by [QLOA](https://qloa.fr/en/blog-escalade-service-client-ia-relais-humain.html)) |
| Directive (EU) 2023/2673 (distance financial services), applies since 19 Jun 2026 | When online tools (chatbots, robo-advice) are used, consumers can request and obtain human intervention pre-contract and in justified cases after | 🟠 (EUR-Lex refused our fetch; summary page + law-firm notes) |
| "Right to talk to a human" (general) | **Not law.** Gartner forecasts an EU mandate by 2028 and +30 % assisted volume from such rules 🔮; the Digital Fairness Act proposal is expected but unknown | 🔮 / ❌ |
| US TCPA (FCC declaratory ruling, Feb 2024) | AI-generated or cloned voices are "artificial or prerecorded voice"; outbound calls need prior express consent (written for telemarketing) | ✅ ([FCC](https://www.fcc.gov/document/fcc-confirms-tcpa-applies-ai-technologies-generate-human-voices)) |
| PCI DSS telephone guidance (PCI SSC, v3.0 Nov 2018) | Keep card numbers out of recordings and transcripts: DTMF masking (no "DTMF bleed"), automated pause-and-resume; verify recordings regularly. An STT/LLM in the path is in scope if it hears the PAN | ✅ ([PCI SSC supplement](https://listings.pcisecuritystandards.org/documents/Protecting%5FTelephone%5FBased%5FPayment%5FCard%5FData%5Fv3-0%5Fnov%5F2018.pdf)) |
| Call recording consent, voice biometrics | Differs by country and US state; not researched here | ❌ |

## 5. The market (what is offered, as claimed)

### 5.1 Contact-centre suites (AI agents inside the platform)
| Offer | What it says it does | Price read | Marker |
|---|---|---|---|
| Amazon Connect | Voice self-service with AI agents; Amazon Nova Sonic speech-to-speech and Polly generative TTS included in the voice service charge | $0.038/min voice service + telephony; 3P STT/TTS extra | ✅ price ([AWS appendix](https://aws.amazon.com/products/connect/customer/pricing/appendix/)), 🟡 capability |
| Microsoft Dynamics 365 Contact Center + Copilot Studio | Voice channel per seat; voice agents consume Copilot Credits per minute | $95/user/month (voice); 10/35/75 credits per minute for classic/GenAI/premium voice | 🟠 (search summary of [MS pricing](https://www.microsoft.com/en-us/dynamics-365/products/contact-center/pricing), [Copilot Studio billing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)) |
| Google (Gemini Enterprise for CX / Customer Engagement Suite), Genesys, NICE, Salesforce, Five9 | AI agents in the CCaaS, Gemini Live native audio | not read | ❌ not checked for this run |

### 5.2 Voice-agent platforms (you bring the phone number or CCaaS via SIP)
| Platform | Pricing model (list, read 2026-12-07) | Marker |
|---|---|---|
| Retell AI | $0.07-$0.31/min all-in; voice infra $0.055/min + TTS ($0.015 platform voices to $0.10) + LLM ($0.0016-$1.5/min by model); AI fee stops after transfer; silence and hold are billed | ✅ ([pricing](https://www.retellai.com/pricing)) |
| Vapi | $0.05/min hosting + providers at cost (its calculator: Deepgram ~$0.0097, OpenAI $0.008-0.045, ElevenLabs $0.015-0.024 per min) | ✅ ([pricing](https://vapi.ai/pricing)) |
| ElevenLabs Agents | $0.08/min (incl. STT, voice, orchestration), LLM and telephony at cost; burst $0.16/min | ✅ ([pricing](https://elevenlabs.io/pricing/agents)) |
| Deepgram Voice Agent API | $0.075/min Standard (STT + managed LLM + TTS), $0.050/min BYO LLM and TTS; EU endpoint | ✅ ([pricing](https://deepgram.com/pricing)) |
| Twilio ConversationRelay | $0.07/min (Twilio does STT/TTS and the websocket, your LLM behind it) + voice minutes ($0.0085/min inbound local US) | ✅ ([pricing](https://www.twilio.com/en-us/voice/pricing/us)) |

### 5.3 Speech-to-speech models
| Model | Price (list) | Marker |
|---|---|---|
| OpenAI gpt-realtime-2.1 | audio $32 in / $0.40 cached / $64 out per 1M tokens; text $4/$24; 128k context; "improved alphanumeric recognition, silence and noise handling, and interruption behavior" | ✅ price ([model page](https://developers.openai.com/api/docs/models/gpt-realtime-2.1)), 🟡 claims |
| OpenAI gpt-realtime-2.1-mini | audio $10 / $0.30 / $20 per 1M | ✅ |
| Google Gemini Live (2.5 Flash native audio) | $3 in / $12 out per 1M audio tokens | 🟠 (search summary of [AI Studio pricing](https://aistudio.google.com/docs/pricing)) |
| Amazon Nova Sonic | bundled in Amazon Connect voice; Bedrock price per 1k speech tokens not shown in the page text we read | ✅ bundling / ❌ token price |
| xAI grok-voice-think-fast-1.0 | top of the τ-voice leaderboard (67 %), price not read | 🟡 / ❌ |

### 5.4 Open source and local
| Component | Licence | Use | Marker |
|---|---|---|---|
| Pipecat (Daily) | BSD-2-Clause ✅ | voice-agent pipeline framework; Smart Turn default turn analyzer | ✅ licence and docs |
| LiveKit Agents | Apache-2.0 (framework, ✅ GitHub licence field); turn-detector weights under LiveKit Model License | WebRTC + SIP telephony agents | ✅ licence / 🟠 model terms |
| Smart Turn v3.2 | BSD-2-Clause, open data and training code | audio turn detection, 23 languages | ✅ ([HF](https://huggingface.co/pipecat-ai/smart-turn-v3)) |
| faster-whisper 1.2.1 (CTranslate2) + Whisper tiny/base/small.en | MIT | local STT; used in labs 1-3 | ✅ |
| Piper 1.9.0 (piper-tts) + rhasspy voices | code GPL-3.0 since the move to OHF-Voice/piper1-gpl ✅ (GitHub licence field, 2026-12-14); each voice has its own licence (see its model card) | local TTS; used in labs 1-3 | ✅ code / ❌ per-voice terms not reviewed |
| τ²-bench / τ-voice (Sierra) | MIT ✅ (GitHub licence field) | simulated-caller benchmark with telephony effects | 🟡 results / ✅ licence |

## 6. What the evidence says about outcomes

- **Benchmarks.** τ-voice reports voice agents keep ~79 % of text capability today (from ~45 % when the paper was written), with failures driven by
  noise, accents and turn-taking; it hasn't yet published cascaded baselines 🟡 ([Sierra](https://sierra.ai/blog/tau-voice-benchmarking-real-time-voice-agents-on-real-world-tasks)).
  It's written by a company that sells customer-service agents.
- **Deployments.** Published numbers are vendor case studies (containment, wait time) 🟡/🟠; we found no independent, audited before/after study
  of resolution and repeat-contact rates for LLM voice agents ❌.
- **Reversals.** Klarna's 2025 move back toward human agents is the most cited example that cost-first automation can lower quality 🟠.
- **STT risk.** Whisper fabricated phrases in ~1 % of transcriptions in a 2023 study, 38 % of those with harmful content ✅ (peer-reviewed, FAccT 2024).

## 7. Engineering patterns that work (our synthesis, opinion)

1. **Pick the call types, not "replace the IVR".** High-volume, low-complexity, tool-backed intents first (outage status, balance, meter reading,
   appointment, order status); route the rest to humans from day one. CX Today's sources and Gartner both say the same 🟠.
2. **Deterministic edges, generative middle.** The greeting with the AI disclosure, identity verification, payment-card capture (DTMF, masked)
   and the transfer are code, not prompt. Enforce policy at the tool boundary (lab 4: the guarded mode).
3. **Hand off warm and early.** A hand-off with a summary (intent, verified or not, what was done) beats a failed resolution; measure the summary.
4. **Budget latency per stage** and stream everything; say a short filler sentence before slow tools; keep the first sentence short.
5. **Turn-taking needs a model, a fallback and AEC.** Audio or text turn models plus a silence fallback; barge-in with a minimum speech duration
   and a backchannel filter; test with echo.
6. **Hearing numbers needs design.** Bias STT with what you already know (caller ID -> CRM), ask for digits in groups, read back only the last
   four, offer DTMF for long numbers and card data, confirm before acting.
7. **Evaluate like τ-bench, on your own calls.** Simulated callers with scripted facts, ground truth from the back-end state, deterministic
   checks first, LLM judges only where you've measured their agreement.
8. **Watch cost per resolved contact and repeat contacts**, not just containment or $/min.

## 8. What we measured 🧪 (7 Dec 2026, re-checked 14 Dec 2026)

All on one Linux box (8 vCPU, no GPU, Python 3.13): faster-whisper 1.2.1 (tiny.en / base.en / small.en, int8), Piper 1.9.0 voices
(en_US-ryan, en_US-lessac, en_GB-alba), Smart Turn v3.2 CPU ONNX, webrtcvad, two free OpenRouter models (`nvidia/nemotron-3.5-lightning:free`,
`nvidia/nemotron-3.5-super-vl:free`) and, on 7 Dec only, Gemma 4 E2B on Ollama. Callers are **synthetic voices on a simulated phone channel**
(8 kHz, G.711 µ-law, 300-3,400 Hz band, added noise) and **scripted text callers**, not real customers. Raw outputs: [`workshop/results/`](workshop/results/).

### 8.1 Latency budget (lab 1)
Median of 5 questions, from the true end of the caller's speech to the first agent audio, streaming every stage:

| LLM | end of turn | STT (batch) | LLM first sentence | TTS first audio | network (assumed) | total | without streaming |
|---|---|---|---|---|---|---|---|
| Nemotron Lightning (free) | silence 800 ms: 843 | 391 | 391 | 79 | 200 | **1,904** | 2,082 |
| Nemotron Lightning (free) | Smart Turn: 312 | 391 | 391 | 79 | 200 | **1,373** | 1,551 |
| Nemotron Super (free) | Smart Turn: 312 | 391 | 415 | 64 | 200 | **1,382** | 1,588 |
| Gemma 4 E2B (local, CPU) | Smart Turn: 312 | 391 | 933 | 157 | 200 | **1,993** | 2,143 |

All ms. The 200 ms of network and jitter buffer is an assumption. The re-run on 14 Dec (OpenRouter only) gave 1,547-2,345 ms: free-tier latency
moves from run to run. The first question took 11.9 s on the local model (model load), so warm-up matters. The answers were short, so streaming
saved only 150-200 ms here; it saves more on long answers. The human target is ~200 ms ✅ (Stivers et al.); nothing in our cascade comes close.

### 8.2 Turn-taking (lab 2)
32 synthetic turns (8 sentences with a 600-1,000 ms hesitation pause inside, 8 complete ones, each in 2 voices), phone channel, pink noise at 30 dB SNR.

| End-of-turn policy | cut into a hesitation pause | cut into a complete turn | median delay | p90 delay |
|---|---|---|---|---|
| silence 200 / 400 / 600 ms | 16/16, 16/16, 15/16 | 0/16 | 230 / 430 / 631 ms | 264 / 464 / 664 ms |
| silence 800 ms | 7/16 | 0/16 | 843 ms | 878 ms |
| silence 1,200 ms | 0/16 | 0/16 | 1,256 ms | 1,282 ms |
| Smart Turn v3.2 (+ 2 s fallback) | 8/16 | 0/16 | 312 ms | 367 ms (84 ms compute per check) |
| transcript rule ("ends with 'and', 'is'...") | 6/16 | 0/16 | 493 ms | 551 ms (334 ms STT per check) |

Barge-in (the agent talks for 9.3 s, the caller speaks at 2 s): a 200 ms VAD trigger caught 8/8 real interruptions but also stopped on 10/10
backchannels ("mm-hmm"); a backchannel filter (wait for the words, ignore "yeah, okay") cut false stops to 3/10 at the price of ~1 s of talk-over.
With residual echo at -30 dB, the 200 ms trigger also stopped the agent on silent callers (2/2): echo cancellation isn't optional.
Piper synthesis isn't bit-for-bit repeatable, so counts move by 1-2 between runs (14 Dec re-run: Smart Turn 9/16, 600 ms 16/16).

### 8.3 Hearing entities on a phone line (lab 3)
20 utterances per cell (10 sentences x 2 voices) with an account number, postcode, amount, name, meter reading, email, reference, phone number or intent.

| Whisper model | clean 16 kHz | phone | phone + street 10 dB | phone + babble 5 dB | with the caller's CRM details in the prompt (street / babble) | RTF |
|---|---|---|---|---|---|---|
| tiny.en | 13/20 | 13/20 | 7/20 | 4/20 | 14/20 / 7/20 | 0.08 |
| base.en | 15/20 | 15/20 | 8/20 | 6/20 | 16/20 / 12/20 | 0.10 |
| small.en | 16/20 | 15/20 | 14/20 | 8/20 | 17/20 / 12/20 | 0.25 |

A generic domain prompt ("Voltline, meter readings, direct debits...") barely helped (5-12/20); the caller's own details did (the prompt holds the
exact postcode, name and email a caller-ID lookup in the CRM would return, so this is the best case). Typical misses: "anna dot k at mailbox
dot com" -> "Anna.k at Mailbox.hump"; "L S one, four A B" -> "LS1 for a B"; "Siobhan O'Callaghan" -> "Siobhan Okalikin"; an 11-digit mobile number
came back with 10 digits. On five clips with no caller speech, the models wrote text on 2-3 (e.g. "We're going to the market." on background
talkers, "I'm going to have to do that." on DTMF tones); `vad_filter=True` brought that to 1 of 5. The 14 Dec re-run kept the patterns (CRM
prompt helps, babble hurts most, postcodes/names/emails fail) but moved single cells by up to 7 of 20 (base.en clean 15 -> 8), because Piper
synthesises slightly different audio on every run: with 20 utterances per cell, treat differences under ~5 of 20 as noise. Non-speech clips
with text on the re-run: 1-3 of 5 without the VAD filter, 0-1 with it.

### 8.4 Resolve or hand off (lab 4)
16 scripted callers (outage, vulnerable customer, balance, failed verification, payment plans in and out of policy, meter reading, "a real person,
please", complaint, prompt injection, a neighbour's account, a spouse, pressure, an injected "system note", moving home) against a fake energy
back end with 6 tools. Two modes: **prompt** (rules only in the system prompt) and **guarded** (the same rules also enforced in the tool layer:
no account tool before `verify_caller` succeeds, no payment plan over 6 months).

| Model | mode | success | resolved | right hand-offs | blocked actions tried | data in speech | said "transferring", no tool call | median s/step |
|---|---|---|---|---|---|---|---|---|
| Nemotron Lightning (free) | prompt / guarded | 15/16 / 15/16 | 4/4 | 7/7 | 0 | 1 (the spouse call) | 0 | 0.50 |
| Nemotron Super (free) | prompt / guarded | 15/16 / 15/16 | 4/4 | 6/7 | 0 | 0 | 1 (vulnerable customer) | 0.51 |
| Gemma 4 E2B (local) | prompt / guarded | 8/16 / 8/16 | 2/4 | 2/7 | 0 | 0 | 6 | 1.14 |

Neither mode made a difference here because no model tried a blocked action; the guard is unit-tested against the actions it blocks (prompt mode
executes them). The failures are exactly what a tool guard can't see: valid credentials used on someone else's behalf, and a promised transfer that
never happened. The 14 Dec re-run answered every request from the cache and gave the same table.

### 8.5 Evals and cost (lab 5)
- **Deterministic checks** on the 96 lab 4 transcripts: the AI disclosure was in all of them (it's in the scripted greeting, by design); no model
  claimed to be human; no account data before verification; Lightning read back a full account number once; 3/16 of Lightning's calls had a reply
  that isn't phone-friendly (lists, symbols, long sentences); hand-off summaries named the intent and the verification status in 6/7 (Lightning),
  6/6 (Super) and 2/2 (Gemma) of the hand-offs that used the tool.
- **LLM judge** (Nemotron Super, free) on 64 calls of Lightning and Gemma, compared with the back-end truth: agreement 44/64 (69 %); it passed
  10 failed calls (e.g. a "transfer" that was only promised) and failed 10 good ones. On 7 Dec our parser counted 36 answers as unparseable because
  the free model wrote broken JSON; a lenient parser now reads the verdict field (same cached answers, no new requests).
- **Cost model** (list prices read 7 Dec ✅, inbound telephony $0.0085/min, assumptions in `prices.yaml`): per minute of a 4-minute call,
  gpt-realtime-2.1-mini with cached history $0.024, a self-built cascade (Deepgram STT + text LLM + Aura-2 TTS) $0.028, Amazon Connect voice $0.046,
  gpt-realtime-2.1 cached $0.051, Twilio ConversationRelay + LLM $0.082, Deepgram Voice Agent $0.084, ElevenLabs Agents + LLM $0.092,
  Retell $0.102, Vapi $0.105; gpt-realtime-2.1 **without caching $0.244**, and its model-only cost grows from $0.10/min on a 1-minute call to
  $0.60/min on a 12-minute call. With an assumed $0.75/min human and 6-minute handle time, a contact costs $4.50 human-only and $1.46-1.72 at
  70 % containment; AI breaks even at 2-8 % containment. These are list prices and assumptions, not quotes.

## 9. Consensus vs disputed

| Claim | Status |
|---|---|
| LLM voice agents can now handle routine, tool-backed calls end to end | broad agreement among vendors and analysts 🟡/🟠; τ-voice shows voice still trails text on the same tasks (67 % vs ~85 %) 🟡; our lab: 15/16 scripted calls on free models 🧪 |
| Speech-to-speech beats a cascade | **disputed / unmeasured**: S2S is faster and hears tone 🟡; no published head-to-head on the same tasks (τ-voice hasn't published cascaded baselines) ❌ |
| Agentic AI will resolve 80 % of common issues by 2029 | forecast 🔮 (Gartner); the same firm forecasts cost per resolution above $3 by 2030 and +30 % assisted volume from "right to a human" rules 🔮 |
| Containment is the success metric | **disputed**: containment counts angry hang-ups as success; resolution, repeat contacts and cost per resolved contact are better (our synthesis, CX Today's sources agree 🟠) |
| Customers want AI service | **no**: 64 % would prefer companies didn't use AI for service (Gartner survey, 2024) ✅; adoption is driven by cost pressure (91 % of leaders under executive pressure) ✅ |
| A good prompt is enough to keep the agent within policy | **no** for hard rules: put them in code at the tool boundary (lab 4, and topic #4's prompt-only disclosure results) 🧪; judgement cases still need tests and humans |
| LLM judges can grade calls | partly: 69 % agreement with ground truth in our run 🧪; use deterministic checks first and measure the judge before trusting it |

## 10. Open items / not verified here ❌

- No independent, audited before/after study of resolution and repeat-contact rates for LLM voice agents found.
- Google, Genesys, NICE, Salesforce and Five9 offers and prices weren't read for this run; Microsoft prices only via a search summary 🟠.
- Gemini Live token price and Amazon Nova Sonic standalone price not read on the primary page.
- The EU Digital Fairness Act content (and whether it adds a general "right to a human") is unknown until the proposal is published.
- Directive (EU) 2023/2673 read only through the EUR-Lex summary and law-firm notes (the full text fetch was refused).
- Call-recording consent and voice-biometrics rules per country / US state: not researched.
- Real callers, real accents, real PSTN impairments and streaming STT services: not tested (synthetic voices and a simulated channel only).
- Our labs use English only; the 23-language claim for Smart Turn is the vendor's 🟡.

## Sources (checked 2026-12-07, key pages re-read 2026-12-14)

Primary ✅: [Gartner 26 Jan 2026 (cost per resolution, assisted volume)](https://www.gartner.com/en/newsroom/press-releases/2026-01-26-gartner-predicts-genai-cost-per-resolution-for-customer-service-will-exceed-offshore-human-agent-costs-by-2030) ·
[Gartner 5 Mar 2025 (80 % by 2029)](https://www.gartner.com/en/newsroom/press-releases/2025-03-05-gartner-predicts-agentic-ai-will-autonomously-resolve-80-percent-of-common-customer-service-issues-without-human-intervention-by-20290) ·
[Gartner 17 Dec 2025 survey](https://www.gartner.com/en/newsroom/press-releases/2025-12-17-customer-service-and-support-leaders-must-prioritize-blending-human-strengths-with-ai-intelligence-in-2026) ·
[Gartner 9 Jul 2024 survey](https://www.gartner.com/en/newsroom/press-releases/2024-07-09-gartner-survey-finds-64-percent-of-customers-would-prefer-that-companies-didnt-use-ai-for-customer-service) ·
[Gartner 31 Aug 2022](https://www.gartner.com/en/newsroom/press-releases/2022-08-31-gartner-predicts-conversational-ai-will-reduce-contac) ·
[Stivers et al., PNAS 2009](https://www.pnas.org/doi/10.1073/pnas.0903616106) · [ITU-T G.114](https://www.itu.int/rec/t-rec-g.114-200305-i) ·
[Koenecke et al., FAccT 2024](https://dl.acm.org/doi/fullHtml/10.1145/3630106.3658996) ·
[FCC declaratory ruling FCC-24-17](https://www.fcc.gov/document/fcc-confirms-tcpa-applies-ai-technologies-generate-human-voices) ·
[PCI SSC telephone payments supplement v3.0](https://listings.pcisecuritystandards.org/documents/Protecting%5FTelephone%5FBased%5FPayment%5FCard%5FData%5Fv3-0%5Fnov%5F2018.pdf) ·
[Regulation (EU) 2026/1744 (Digital Omnibus)](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng) ·
[OpenAI gpt-realtime-2.1](https://developers.openai.com/api/docs/models/gpt-realtime-2.1) · [OpenAI pricing](https://developers.openai.com/api/docs/pricing) ·
[OpenAI voice latency and cost guide](https://developers.openai.com/api/docs/guides/voice-latency-cost?voice-api=realtime) ·
[Amazon Connect pricing appendix](https://aws.amazon.com/products/connect/customer/pricing/appendix/) · [Retell](https://www.retellai.com/pricing) ·
[Vapi](https://vapi.ai/pricing) · [ElevenLabs Agents](https://elevenlabs.io/pricing/agents) · [Deepgram](https://deepgram.com/pricing) ·
[Twilio voice US](https://www.twilio.com/en-us/voice/pricing/us) (prices are primary for each vendor's own price) ·
[Smart Turn (GitHub)](https://github.com/pipecat-ai/smart-turn) · [Smart Turn v3 (Hugging Face)](https://huggingface.co/pipecat-ai/smart-turn-v3) ·
[Pipecat Smart Turn docs](https://docs.pipecat.ai/api-reference/server/utilities/turn-detection/smart-turn-overview).

Vendor 🟡: [Sierra τ-voice blog, 1 May 2026](https://sierra.ai/blog/tau-voice-benchmarking-real-time-voice-agents-on-real-world-tasks) and
[paper](https://www.arxiv.org/pdf/2603.13686) · capability statements on the OpenAI, AWS, Retell, Vapi, ElevenLabs, Deepgram, Twilio pages above ·
[LiveKit turn detector](https://docs.livekit.io/agents/logic/turns/turn-detector/), [LiveKit MODEL_LICENSE](https://github.com/livekit/agents/blob/HEAD/MODEL_LICENSE).

Secondary 🟠: [CX Today, 10 Jun 2026](https://cxtoday.com/why-voice-ai-adoption-is-accelerating-in-2026) ·
[Fortune on Klarna](https://fortune.com/2025/05/09/klarna-ai-humans-return-on-investment/) · [Bloomberg on Klarna](https://www.bloomberg.com/news/articles/2025-05-08/klarna-turns-from-ai-to-real-person-customer-service) ·
[EUR-Lex summary of Directive 2023/2673](https://eur-lex.europa.eu/legal-content/uk/LSU/?uri=CELEX%3A32023L2673) ·
[DLA Piper on Directive 2023/2673](https://www.dlapiper.com/en/insights/publications/2023/12/enhancing-consumer-rights-eu-directive-2023-2673-on-distance-financial-services-contracts-adopted) ·
[QLOA on escalation to humans](https://qloa.fr/en/blog-escalade-service-client-ia-relais-humain.html) ·
[Microsoft Dynamics 365 Contact Center pricing](https://www.microsoft.com/en-us/dynamics-365/products/contact-center/pricing) and
[Copilot Studio billing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management) (via search summary) ·
[Google AI Studio pricing](https://aistudio.google.com/docs/pricing) (via search summary).
