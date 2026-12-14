# Talk to me like a person (voice AI agents for contact centres, measured): the 34-minute talk as an Excalidraw deck

> Regulatory parts are general information, not legal advice. See [`../research.md`](../research.md).

Serious, sober deck in the same format as [`sovereign-cloud-exit/presentation/`](../../sovereign-cloud-exit/presentation/README.md): hand-drawn Excalidraw look (Excalifont, roughness 1, sketchy arrows and doodle icons drawn from Excalidraw primitives), navy + one orange accent on white, no characters, no jokes. 28 slides, one idea each, a title and a few words; everything else is in the speaker notes, which are a word-for-word read-aloud script in simple spoken English. Audience: engineers, architects, product and delivery leads.

| What | File |
|---|---|
| **Presenter** (offline HTML: presenter view with notes + synced audience view, elements build in on every slide) | [`present.html`](present.html) |
| Deck (Excalidraw, 28 frames) | [`presentation.excalidraw`](presentation.excalidraw) |
| PDF / PNG / SVG per slide / overview | [`presentation.pdf`](presentation.pdf), [`export/`](export/), [`contact-sheet.png`](contact-sheet.png) |
| Read-aloud script (short spoken sentences, about 34 min) with slide times and 10 spoken Q&As at the end | [`speaker-notes.md`](speaker-notes.md) (same text as [`../talk-script.md`](../talk-script.md)) |
| QR code of this topic folder (slide 27) | [`qr.png`](qr.png) |
| Generator, export and presenter tooling | [`tools/`](tools/) (reuses [`../../system-one-models/presentation/tools/`](../../system-one-models/presentation/tools/README.md) for the Excalidraw bundle and `node_modules`) |

Slides: 1 Title · 2 Read this first · 3 The ask · 4 Mixed signals · 5 Forecasts disagree · 6 Voice is catching up (τ-voice) · 7 Two architectures · 8 A phone line is narrow · 9 The 200 ms bar · 10 Where the time goes · 11 Every tool call is dead air · 12 When is the caller done? · 13 Timeouts can't win · 14 Barge-in vs "mm-hmm" · 15 Hearing numbers · 16 Noise eats entities · 17 It hears words in noise · 18 Resolve or hand off · 19 What a guard can't see · 20 Deterministic edges, generative middle · 21 The rules · 22 What a minute costs · 23 Escalations dominate · 24 Measure the judge · 25 Your Monday plan · 26 Honest limits · 27 Try it yourself (repo link + QR) · 28 Questions.

No demo videos: the measured outputs are on the slides, and the full outputs are in [`../workshop/results/`](../workshop/results/) as a fallback.

## Present
Open `present.html` in Chrome (double-click, works offline from `file://`). The notes panel is open in this window, one sentence per line (<kbd>N</kbd> hides it). Press <kbd>P</kbd> to open the audience window, drag it to the projector and press <kbd>F</kbd> there for fullscreen. Both windows follow each other; drive from the presenter window with <kbd>→</kbd> / <kbd>Space</kbd> / <kbd>←</kbd>. Fallback: `presentation.pdf` full-screen, or excalidraw.com → ☰ Open → `presentation.excalidraw` (frames named `Slide NN …`).

## Rebuild
Prerequisites: the first deck's tooling set up once (`cd ../../system-one-models/presentation/tools && npm install` plus the esbuild bundle, see its README), `pip install pillow fonttools brotli segno`, and Google Chrome. Nothing is installed in this folder.
```bash
cd voice-ai-contact-center/presentation/tools
python3 make_qr.py          # ../qr.png (QR of https://github.com/vusatui/rnd-research/tree/main/voice-ai-contact-center/)
python3 build_deck.py       # ../presentation.excalidraw (validates structure, text margins and text overlaps)
node export_frames.mjs      # ../export/*.svg|png  (real Excalidraw renderer)
python3 contact_sheet.py && python3 make_pdf.py
python3 make_presenter.py   # ../present.html (slides + notes from ../speaker-notes.md)
node test_presenter.mjs     # smoke test: 28 slides, notes split per sentence, build-in, presenter <-> audience sync
```

## Honesty notes
- Facts as in [`../research.md`](../research.md) and [`../comparison.md`](../comparison.md) (as of 2026-12-07, re-checked 2026-12-14), with their markers. Gartner numbers are said as survey results (91 %, 64 %) or forecasts (80 % by 2029, > $3 by 2030, right-to-a-human rules by 2028); τ-voice is said as a vendor benchmark; Klarna and the distance financial services right are said as reports / secondary sources.
- Numbers marked "our measurement" come from [`../workshop/results/`](../workshop/results/): synthetic Piper voices on a simulated 8 kHz phone channel, 16 scripted text callers, a fictional energy supplier, one 8-vCPU Linux box without GPU, 7 Dec 2026 (judge re-scored 14 Dec). The 200 ms network share on slide 10 is an assumption. Lab 3 cells moved by up to 7 of 20 on a re-run (Piper isn't deterministic); slide 16 uses the committed run.
- Slide 22 and 23 are our cost model from list prices and assumptions ($0.75 per human minute, 6-minute handle time, 4-minute AI call), not quotes.
- "Free model A / B" on slide 18 are `nvidia/nemotron-3.5-lightning:free` and `nvidia/nemotron-3.5-super-vl:free` on OpenRouter; the local model is Gemma 4 E2B on Ollama.
