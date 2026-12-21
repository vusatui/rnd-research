# Show me your wallet (accepting the EU Digital Identity Wallet for login and KYC): the 34.5-minute talk as an Excalidraw deck

> Regulatory parts are general information, not legal advice. See [`../research.md`](../research.md).

Serious, sober deck in the same format as [`voice-ai-contact-center/presentation/`](../../voice-ai-contact-center/presentation/README.md): hand-drawn Excalidraw look (Excalifont, roughness 1, sketchy arrows and doodle icons drawn from Excalidraw primitives), navy + one orange accent on white, no characters, no jokes. 27 slides, one idea each, a title and a few words; everything else is in the speaker notes, which are a word-for-word read-aloud script in simple spoken English. Audience: engineers, architects, product and delivery leads.

| What | File |
|---|---|
| **Presenter** (offline HTML: presenter view with notes + synced audience view, elements build in on every slide) | [`present.html`](present.html) |
| Deck (Excalidraw, 27 frames) | [`presentation.excalidraw`](presentation.excalidraw) |
| PDF / PNG / SVG per slide / overview | [`presentation.pdf`](presentation.pdf), [`export/`](export/), [`contact-sheet.png`](contact-sheet.png) |
| Read-aloud script (short spoken sentences, about 34.5 min) with slide times and 10 spoken Q&As at the end | [`speaker-notes.md`](speaker-notes.md) (same text as [`../talk-script.md`](../talk-script.md)) |
| QR code of this topic folder (slide 26) | [`qr.png`](qr.png) |
| Generator, export and presenter tooling | [`tools/`](tools/) (reuses [`../../system-one-models/presentation/tools/`](../../system-one-models/presentation/tools/README.md) for the Excalidraw bundle and `node_modules`) |

Slides: 1 Title · 2 Read this first · 3 The ask · 4 Two deadlines · 5 Who has to accept? · 6 Uneven rollout · 7 The cast · 8 One presentation · 9 The wallet checks you first · 10 Selective disclosure · 11 Seven ways to break it · 12 Same PID, other format · 13 Two formats, measured · 14 Who do you trust? · 15 Revocation and status · 16 Two revocation mechanisms · 17 Login is not KYC · 18 No universal identifier · 19 Same person, two formats · 20 What goes wrong · 21 Browsers disagree · 22 Build, broker or buy · 23 Your Monday plan · 24 Honest limits · 25 Takeaways · 26 Try it yourself (repo link + QR) · 27 Questions.

No demo videos: the measured outputs are on the slides, the notes mark three optional live demos (labs 3, 1 and 5), and the full outputs are in [`../workshop/results/`](../workshop/results/) as a fallback.

## Present
Open `present.html` in Chrome (double-click, works offline from `file://`). The notes panel is open in this window, one sentence per line (<kbd>N</kbd> hides it). Press <kbd>P</kbd> to open the audience window, drag it to the projector and press <kbd>F</kbd> there for fullscreen. Both windows follow each other; drive from the presenter window with <kbd>→</kbd> / <kbd>Space</kbd> / <kbd>←</kbd>. Fallback: `presentation.pdf` full-screen, or excalidraw.com → ☰ Open → `presentation.excalidraw` (frames named `Slide NN …`).

## Rebuild
Prerequisites: the first deck's tooling set up once (`cd ../../system-one-models/presentation/tools && npm install` plus the esbuild bundle, see its README), `pip install pillow fonttools brotli segno`, and Google Chrome. Nothing is installed in this folder.
```bash
cd eudi-wallet-integration/presentation/tools
python3 make_qr.py          # ../qr.png (QR of https://github.com/vusatui/rnd-research/tree/main/eudi-wallet-integration/)
python3 build_deck.py       # ../presentation.excalidraw (validates structure, text margins and text overlaps)
node export_frames.mjs      # ../export/*.svg|png  (real Excalidraw renderer)
python3 contact_sheet.py && python3 make_pdf.py
python3 make_presenter.py   # ../present.html (slides + notes from ../speaker-notes.md)
node test_presenter.mjs     # smoke test: 27 slides, notes split per sentence, build-in, presenter <-> audience sync
```

## Honesty notes
- Facts as in [`../research.md`](../research.md) and [`../comparison.md`](../comparison.md) (as of 2026-12-21), with their markers. The deadlines (24 Dec 2026, 24 Dec 2027) are derived from the 20-day entry-into-force rule. Rollout facts on slide 6 (2 wallets in production before certification, 0 / 27 certified, Germany 2 Jan 2027) come from secondary sources and are labelled as a snapshot. Browser facts on slide 21: Safari's mdoc-only path is a secondary-source report.
- Numbers marked "our measurement" come from [`../workshop/results/`](../workshop/results/): a fictional bank (Demo Bank AG), a fictional PID (Erika Mustermann), demo keys and certificates, a fully local trust ecosystem, one 8-vCPU Linux box, Python 3.13.5, 21 Dec 2026. No real wallet, browser or operating system was involved.
- Slide 10/13 verification times are medians (0.376 ms SD-JWT VC, 0.334 ms mdoc, 2 claims). Slide 16 bars are compressed status-list sizes for 1 million credentials (2,221 B, 13,950 B, 45,066 B). Slide 19 shows 5,205 B received against 903 B kept as the KYC evidence record.
