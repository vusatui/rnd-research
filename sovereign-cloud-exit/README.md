# Sovereign cloud and vendor-exit strategies

What "sovereign cloud" officially means now (EC Cloud Sovereignty Framework with SEAL levels, the EUR 180 m tender of April 2026, the CADA proposal),
what US law can still reach (CLOUD Act, FISA 702 after its June 2026 sunset), which exit rights you already have (EU Data Act switching rules: 2-month
notice, 30-day transition, zero switching charges from 12 Jan 2027; DORA tested exit plans), how hyperscalers and EU providers answer, how to keep LLM
features portable, and a runnable workshop that measures where an exit really hurts.

> **General information, not legal advice.** Engineering-oriented reading of public sources as of 2026-11-30. No real provider is rated.

- [`research.md`](research.md) - sources (checked 2026-11-30) with ✅/🟡/🟠/❌/🧪/🔮 markers: definitions, dated demand signals, Data Act / DORA / US law, market patterns, engineering patterns, our measurements, consensus vs disputed, open items
- [`comparison.md`](comparison.md) - deployment patterns vs the 8 sovereignty objectives, S3 implementations as exit targets, exit paths by service type, LLM portability options, planning tools; decision guide
- [`talk-outline.md`](talk-outline.md) - ~35 min talk, 9 segments with timing
- [`talk-script.md`](talk-script.md) - word-for-word read-aloud script (about 34 min, simple spoken English) with 10 spoken Q&As
- [`presentation/`](presentation/) - 25-slide Excalidraw deck: [`present.html`](presentation/present.html) (presenter view with notes + synced audience view), PDF, PNG/SVG per slide
- [`workshop-plan.md`](workshop-plan.md) + [`workshop/`](workshop/) - 4 labs (lock-in map, object-store exit with behaviour probes and verified migration, LLM provider switch on free + local models, exit plan as code with the Data Act clock and SEAL scoring) with real measured results; free OpenRouter models only
- [`workshop/PARTICIPANTS.md`](workshop/PARTICIPANTS.md) - participant guide: prerequisites, setup, every lab step by step with expected output, timing, troubleshooting (verified from a clean clone on 2026-11-30)

Quick start:

```bash
cd workshop
python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
./setup_tools.sh                       # SeaweedFS + Garage into ./.tools/bin
python -m pytest -q tests
python ex1_lockin_map/lockin_map.py && python ex2_s3_exit/s3_exit.py
python ex4_exit_plan/check_plan.py && python ex4_exit_plan/sov_score.py
python ex3_llm_exit/llm_exit.py --limit 8 --providers openrouter-nemotron,openrouter-ernie   # needs a free OPENROUTER_API_KEY
```

Status: Done (2026-11-30). Research, comparison, talk outline and script, 25-slide deck with presenter view, tested workshop and participant guide verified from a clean clone.
