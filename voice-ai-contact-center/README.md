# Voice AI agents for contact centres

What a voice agent really is in 2026 (a cascade of speech-to-text, a text LLM with tools and text-to-speech, or one speech-to-speech model),
where it breaks on a real phone line (the ~200 ms turn gap, knowing when the caller is done, barge-in and echo, hearing account numbers and
postcodes on 8 kHz audio, judgement at hand-off), which rules apply (EU AI Act Art. 50 disclosure since 2 Aug 2026, human intervention in distance
financial services, TCPA for AI voices, PCI DSS for card data), what a minute and a resolved call cost across platforms, and a runnable workshop
that measures all of it with free and local components.

> Regulatory parts are **general information, not legal advice**. Engineering-oriented reading of public sources as of 2026-12-07 (re-checked
> 2026-12-14). No vendor is rated.

- [`research.md`](research.md) - sources with ✅/🟡/🟠/❌/🧪/🔮 markers: definitions, dated demand signals, how a voice agent works, rules, market and prices, evidence on outcomes, engineering patterns, our measurements, consensus vs disputed, open items
- [`comparison.md`](comparison.md) - IVR vs agent assist vs cascade vs speech-to-speech vs hybrid; CCaaS suites vs voice-agent platforms vs open-source frameworks; turn-detection and STT options with our numbers; cost per minute of 10 stacks; evaluation tools; decision guide
- [`talk-outline.md`](talk-outline.md) - ~35 min talk, 10 segments with timing
- [`talk-script.md`](talk-script.md) - word-for-word read-aloud script (about 34 min, simple spoken English) with 10 spoken Q&As
- [`presentation/`](presentation/) - 28-slide Excalidraw deck: [`present.html`](presentation/present.html) (presenter view with notes + synced audience view), PDF, PNG/SVG per slide
- [`workshop-plan.md`](workshop-plan.md) + [`workshop/`](workshop/) - 5 labs (latency budget, turn-taking and barge-in, hearing entities on a phone line, resolve or hand off with a tool guard, evals and cost per resolved contact) with real measured results; free OpenRouter models and local open models only

- [`workshop/PARTICIPANTS.md`](workshop/PARTICIPANTS.md) - participant guide: prerequisites, setup, every lab step by step with expected output, timing, troubleshooting (verified from a clean clone on 2026-12-14)

Quick start:

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_models.sh                      # Piper voices, faster-whisper, Smart Turn v3.2 into ./.models (~0.9 GB)
python -m pytest -q tests
python ex2_turn_taking/turns.py && python ex3_phone_stt/phone_stt.py --models tiny.en,base.en
python ex5_evals_cost/cost_model.py
python ex1_latency_budget/latency.py && python ex4_resolve_handoff/agent.py --limit 4 --providers openrouter-lightning   # need a free OPENROUTER_API_KEY
```

Status: Done (2026-12-14). Research, comparison, talk outline and script, 28-slide deck with presenter view, tested workshop and participant guide verified from a clean clone.
