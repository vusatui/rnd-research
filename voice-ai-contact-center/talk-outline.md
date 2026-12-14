# Talk outline (~35 min): "Talk to me like a person: voice AI agents for contact centres, measured"

> Regulatory parts are general information, not legal advice. Audience: engineers, architects, product and delivery leads who get the request
> "replace our IVR with an agent that resolves issues".
> Goal: show what a voice agent really is (a cascade or a speech-to-speech model plus tools), where it breaks (latency, turn-taking, hearing
> numbers, judgement at hand-off), what the rules ask, and what a resolved call costs, with our workshop numbers.
> Legend: ✅ verified source, 🟡 vendor claim, 🟠 secondary, ❌ unverified, 🧪 measured in our workshop, 🔮 forecast (see `research.md`, `workshop-plan.md`).

| # | Min | Section | Content | Visual / demo |
|---|---|---|---|---|
| 1 | 0-3 | Hook | "Replace the IVR with an agent that resolves issues." Everyone has pressed 0 to escape a menu. Can an LLM do better on a phone line? | phone + menu tree |
| 2 | 3-7 | Why now, and the mixed signals | 91 % of service leaders under pressure to implement AI ✅; 64 % of customers would prefer no AI ✅; 80 % autonomous resolution by 2029 🔮 vs cost per resolution > $3 by 2030 🔮; Klarna's partial reversal 🟠; τ-voice 30 % -> 67 % in eight months 🟡 | dated timeline |
| 3 | 7-11 | How a voice agent works | IVR vs cascade vs speech-to-speech; 8 kHz phone audio; streaming; tools; the hand-off | pipeline diagram |
| 4 | 11-15 | The 200 ms problem | human turn gap ~200 ms ✅; our cascade 1.4-2.5 s to first audio, where the time goes; tool calls add ~0.5 s each 🧪 | stacked latency bar, demo lab 1 output |
| 5 | 15-19 | When is the caller done? | silence timeouts cut into 15-16/16 pauses up to 600 ms, 0/16 at 1.2 s but late; Smart Turn 312 ms, 8/16; barge-in vs "mm-hmm" and echo 🧪 | timeout vs pause chart, live lab 2 |
| 6 | 19-22 | Hearing numbers on a phone line | 20-70 % of entities right on noisy 8 kHz, 35-85 % with CRM biasing; postcodes, names, emails; Whisper writes text on silence 🧪; design: groups, read-back, DTMF | "LS1 for a B" |
| 7 | 22-26 | Resolve or hand off | 15/16 on free models with or without the tool guard; the spouse call and the transfer that never happened; a 2B local model 8/16 🧪; deterministic edges, generative middle | transcript excerpts |
| 8 | 26-29 | The rules | AI Act Art. 50(1) disclosure since 2 Aug 2026 ✅; human intervention in distance financial services 🟠; "right to a human" forecast 🔮; TCPA ✅; PCI DSS for card data ✅ | four-rule card |
| 9 | 29-32 | What a resolved call costs | $0.02-$0.11/min list stacks, uncached S2S $0.24 and rising; escalations dominate; break-even 2-8 % under assumptions; the judge agrees 69 % 🧪 | cost per contact bars |
| 10 | 32-35 | What to do on Monday | pick call types; hard rules in code; budget latency; test turn-taking with echo; design for numbers; warm hand-off; measure cost per resolved contact; repo link | checklist + QR |
| - | 35-45 | Q&A | see `talk-script.md` Q&A section | |

Fallback if a demo fails: all outputs are committed in `workshop/results/`.
