# Leaving is a feature (sovereign cloud and vendor exit, measured): the 34-minute talk as an Excalidraw deck

> General information, not legal advice. See [`../research.md`](../research.md).

Serious, sober deck in the same format as [`cra-sbom-pqc/presentation/`](../../cra-sbom-pqc/presentation/README.md): hand-drawn Excalidraw look (Excalifont, roughness 1, sketchy arrows and doodle icons drawn from Excalidraw primitives), navy + one orange accent on white, no characters, no jokes. 25 slides, one idea each, a title and a few words; everything else is in the speaker notes, which are a word-for-word read-aloud script in simple spoken English. Audience: engineers, architects, platform and delivery leads.

| What | File |
|---|---|
| **Presenter** (offline HTML: presenter view with notes + synced audience view, elements build in on every slide) | [`present.html`](present.html) |
| Deck (Excalidraw, 25 frames) | [`presentation.excalidraw`](presentation.excalidraw) |
| PDF / PNG / SVG per slide / overview | [`presentation.pdf`](presentation.pdf), [`export/`](export/), [`contact-sheet.png`](contact-sheet.png) |
| Read-aloud script (short spoken sentences, about 34 min) with slide times and 10 spoken Q&As at the end | [`speaker-notes.md`](speaker-notes.md) (same text as [`../talk-script.md`](../talk-script.md)) |
| QR code of this topic folder (slide 24) | [`qr.png`](qr.png) |
| Generator, export and presenter tooling | [`tools/`](tools/) (reuses [`../../system-one-models/presentation/tools/`](../../system-one-models/presentation/tools/README.md) for the Excalidraw bundle and `node_modules`) |

Slides: 1 Title · 2 Read this first · 3 One sentence, two requests · 4 Why now · 5 Where isn't who (CLOUD Act) · 6 Sovereignty, officially (8 objectives, weights) · 7 The SEAL ladder · 8 The hyperscaler answer · 9 The rights you already have (Data Act clock) · 10 Zero from January · 11 Banks must test the exit (DORA) · 12 Four tiers of lock-in · 13 Our lock-in map · 14 Decouple before notice · 15 "S3-compatible" isn't one thing · 16 What a copy leaves behind · 17 Swap the model in config · 18 The prompt didn't travel · 19 Who serves the model · 20 The plan as code · 21 Score the candidates · 22 Your Monday plan · 23 Honest limits · 24 Try it yourself (repo link + QR) · 25 Questions.

## Present
Open `present.html` in Chrome (double-click, works offline from `file://`). The notes panel is open in this window, one sentence per line (<kbd>N</kbd> hides it). Press <kbd>P</kbd> to open the audience window, drag it to the projector and press <kbd>F</kbd> there for fullscreen. Both windows follow each other; drive from the presenter window with <kbd>→</kbd> / <kbd>Space</kbd> / <kbd>←</kbd>. Fallback: `presentation.pdf` full-screen, or excalidraw.com → ☰ Open → `presentation.excalidraw` (frames named `Slide NN …`).

## Rebuild
Prerequisites: the first deck's tooling set up once (`cd ../../system-one-models/presentation/tools && npm ci` plus the esbuild bundle, see its README), `pip install pillow fonttools brotli segno`, and Google Chrome. Nothing is installed in this folder.
```bash
cd sovereign-cloud-exit/presentation/tools
python3 make_qr.py          # ../qr.png (QR of https://github.com/vusatui/rnd-research/tree/main/sovereign-cloud-exit/)
python3 build_deck.py       # ../presentation.excalidraw (validates structure, text margins and text overlaps)
node export_frames.mjs      # ../export/*.svg|png  (real Excalidraw renderer)
python3 contact_sheet.py && python3 make_pdf.py
python3 make_presenter.py   # ../present.html (slides + notes from ../speaker-notes.md)
node test_presenter.mjs     # smoke test: 25 slides, notes split per sentence, build-in, presenter <-> audience sync
```

## Honesty notes
- Facts as in [`../research.md`](../research.md) and [`../comparison.md`](../comparison.md) (as of 2026-11-30), with their markers. Vendor claims (AWS European Sovereign Cloud, AWS free egress on exit, OpenRouter EU routing, Gemma licence) are said as the vendor's own description; press-only items (Microsoft France Senate testimony, ICC/openDesk, MinIO maintenance mode, FISA certifications to March 2027) as reports; Gartner as a forecast; CADA and the Digital Omnibus as proposals.
- Slide 8 is our reading of the EC framework, not an official rating of any provider. Slide 21's candidates are fictional and their scores are ours.
- Numbers marked "our measurement" come from [`../workshop/results/`](../workshop/results/): a fictional product, one Linux box, 30 Nov 2026. moto is an emulator of the AWS S3 API, not AWS; SeaweedFS 4.56 and Garage v2.6.0 single node with default settings; localhost throughput says nothing about the internet. The LLM numbers are 24 tickets, one run, free models (which change often); they show drift, not rankings.
- Slide 20 is the real output of `check_plan.py --notice 2026-12-01` (shortened).
