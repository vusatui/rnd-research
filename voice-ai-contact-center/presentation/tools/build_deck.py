#!/usr/bin/env python3
"""Serious Excalidraw deck: "Talk to me like a person" (voice AI agents for contact centres, measured), 28 frames (1600x900),
same look as sovereign-cloud-exit/presentation (Excalifont, roughness 1, navy + one orange accent).
   python3 make_qr.py && python3 build_deck.py     -> ../presentation.excalidraw
Facts on slides come from ../../research.md, ../../comparison.md and ../../workshop/results/ (2026-12-07, re-checked 2026-12-14)."""
import math, os
from kit import *


def pill(x, y, w, t, hot=False, size=34, h=64):
    s.rect(x, y, w, h, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + w / 2, y + h / 2, t, size, ACC if hot else NAVY)


def hbar(x, y, w, frac, color=NAVY, fill=MID, h=34):
    s.rect(x, y, w, h, fill="#ffffff", stroke=color, sw=3, round_=False)
    s.rect(x + 3, y + 3, max(4, (w - 6) * frac), h - 6, fill=fill, stroke=color, sw=2, fillStyle="hachure", round_=False)


def phone(x, y, k=1.0, color=NAVY):
    """old handset: two ear/mouth pieces joined by a curved handle"""
    pts = [(0, 40), (10, 10), (40, 0), (60, 20), (45, 45), (70, 95), (95, 110), (120, 95), (140, 115), (130, 145), (100, 155), (60, 130), (20, 85)]
    s.line([(x + px * k, y + py * k) for px, py in pts], stroke=color, fill=LIGHT, closed=True, sw=4)


def wave(x, y, w=300, amp=40, n=14, color=ACC, sw=4):
    pts = []
    for i in range(n * 4 + 1):
        t = i / (n * 4)
        env = math.sin(math.pi * t)
        pts.append((x + w * t, y + amp * env * math.sin(i * math.pi / 2) * (0.6 + 0.4 * ((i * 7) % 5) / 4)))
    s.line(pts, stroke=color, sw=sw)


def speech(x, y, w, h, t, size=36, hot=False, tail_left=True):
    s.rect(x, y, w, h, fill=ACC_L if hot else "#ffffff", stroke=ACC if hot else NAVY, sw=3)
    tx = x + 60 if tail_left else x + w - 100
    s.line([(tx, y + h), (tx - 10, y + h + 40), (tx + 40, y + h)], stroke=ACC if hot else NAVY, sw=3, fill=ACC_L if hot else "#ffffff")
    s.label(x + w / 2, y + h / 2, t, size, ACC if hot else NAVY)


def mark(x, y, v):
    if v == "y":
        check(x, y, 0.8, ACC, 6)
    elif v == "n":
        cross(x + 4, y + 2, 0.75, SLATE, 5)
    else:
        s.line([(x, y + 26), (x + 50, y + 26)], stroke=SLATE, sw=6)


# 01 Title
new_frame("Title")
s.text(100, 210, "Talk to me like a person", 100, NAVY)
s.line([(104, 345), (700, 349), (1180, 344)], stroke=ACC, sw=7)
s.text(104, 385, "Voice AI agents for contact centres, measured", 48, SLATE)
phone(1130, 520, 1.6)
wave(560, 640, 480, 60, 12)
tag(100, 720, "regulatory parts: general information, not legal advice", color=ACC, size=30)

# 02 Read this first
new_frame("Read this first")
title("Read this first")
s.rect(100, 240, 1400, 330, fill=ACC_L, stroke=ACC, sw=4, style="dashed")
s.label(800, 340, "Synthetic voices. Scripted callers.", 64, NAVY)
s.label(800, 450, "Free models. One CPU box.", 64, ACC)
s.text(100, 650, "as of 14 December 2026 · no vendor is rated", 40, NAVY)
s.text(100, 715, "not legal advice", 34, SLATE)

# 03 The ask
new_frame("The ask")
title("The ask")
speech(100, 220, 1400, 120, "\u201cReplace the IVR with an agent that resolves issues.\u201d", 46)
for i, t in enumerate(["press 1  billing", "press 2  outages", "press 3  moving home", "press 0  ...a human?"]):
    y = 450 + i * 90
    hot = i == 3
    s.rect(160, y, 520, 66, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.text(190, y + 12, t, 38, ACC if hot else NAVY)
arr([(760, 600), (980, 600)], ACC, sw=6)
s.text(1010, 560, "an agent that", 44, NAVY)
s.text(1010, 620, "finishes the job", 44, ACC)

# 04 Mixed signals
new_frame("Mixed signals")
title("Mixed signals")
for i, (big, a, b) in enumerate([("91 %", "of service leaders", "pushed to implement AI"), ("64 %", "of customers", "would prefer no AI")]):
    x = 100 + i * 720
    hot = i == 1
    s.rect(x, 230, 680, 430, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 340, 370, big, 130, ACC if hot else NAVY)
    s.label(x + 340, 520, a, 40, SLATE)
    s.label(x + 340, 580, b, 40, NAVY)
tag(100, 720, "Gartner surveys, Dec 2025 and Jul 2024", color=SLATE, size=28)

# 05 Forecasts disagree
new_frame("Forecasts disagree")
title("Forecasts disagree")
s.text(100, 250, "80 %", 120, NAVY)
s.text(420, 270, "of common issues resolved by AI", 44, NAVY)
s.text(420, 330, "by 2029", 40, SLATE)
s.text(100, 470, "> $3", 120, ACC)
s.text(420, 490, "GenAI cost per resolution", 44, ACC)
s.text(420, 550, "by 2030, above many offshore agents", 40, SLATE)
tag(100, 720, "both are Gartner forecasts, not measurements", color=SLATE, size=28)

# 06 Voice is catching up
new_frame("Voice is catching up")
title("Voice is catching up", "same 278 tasks, scored on the final database state")
rows = [("voice, Aug 2025", 30, False), ("voice, Apr 2026", 67, True), ("best text agents", 85, False)]
for i, (n, v, hot) in enumerate(rows):
    y = 300 + i * 130
    s.text(100, y, n, 40, ACC if hot else NAVY)
    hbar(560, y + 4, 760, v / 100, ACC if hot else NAVY, ACC_L if hot else MID, h=44)
    s.text(1350, y, f"{v} %", 44, ACC if hot else NAVY)
tag(100, 720, "Sierra \u03c4-voice · vendor benchmark", color=SLATE, size=28)

# 07 Two architectures
new_frame("Two architectures")
title("Two architectures")
s.text(100, 210, "Cascade", 48, NAVY)
for i, t in enumerate(["speech to text", "LLM + tools", "text to speech"]):
    box(100 + i * 470, 290, 380, 110, t, 38)
    if i < 2:
        arr([(490 + i * 470, 345), (560 + i * 470, 345)], NAVY, sw=4)
s.text(100, 500, "Speech-to-speech", 48, ACC)
box(100, 580, 1320, 110, "one audio model + tools", 40, fill=ACC_L, stroke=ACC, color=ACC)
tag(100, 760, "inspectable and cheap  vs  fast and hears tone", color=SLATE, size=28)

# 08 A phone line is narrow
new_frame("A phone line is narrow")
title("A phone line is narrow")
s.rect(100, 260, 1400, 300, fill="#ffffff", stroke=MID, sw=3, round_=False)
s.rect(100 + 1400 * 300 / 8000, 262, 1400 * 3100 / 8000, 296, fill=ACC_L, stroke=ACC, sw=3, fillStyle="hachure", round_=False)
wave(180, 410, 600, 110, 16)
s.text(100, 590, "0 Hz", 32, SLATE)
s.text(1400, 590, "8 kHz", 32, SLATE)
s.label(420, 640, "300 - 3,400 Hz", 40, ACC)
s.text(100, 720, "8 kHz G.711 · 20 ms frames · noise", 44, NAVY)

# 09 The 200 ms bar
new_frame("The 200 ms bar")
title("The 200 ms bar")
hbar(420, 300, 1080, 0.2 / 2.5, NAVY, MID, h=70)
s.text(100, 310, "people", 48, NAVY)
s.text(560, 310, "~0.2 s", 48, NAVY)
hbar(420, 470, 1080, 1.0, ACC, ACC_L, h=70)
s.text(100, 480, "our agent", 48, ACC)
s.label(960, 645, "1.4 - 2.5 s to the first word", 52, ACC)
tag(100, 740, "Stivers et al. 2009 · our measurement, one CPU box", color=SLATE, size=28)

# 10 Where the time goes
new_frame("Where the time goes")
title("Where the time goes", "end of speech -> first agent audio, ms (Smart Turn, free LLM)")
parts = [("end of turn", 312, False), ("speech to text", 391, True), ("LLM 1st sentence", 391, True), ("TTS", 79, False), ("network*", 200, False)]
x = 100
tot = sum(p[1] for p in parts)
for n, v, hot in parts:
    w = 1400 * v / tot
    s.rect(x, 320, w, 120, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3, round_=False)
    s.label(x + w / 2, 380, str(v), 40, ACC if hot else NAVY)
    s.label(x + w / 2, 490 if parts.index((n, v, hot)) % 2 == 0 else 540, n, 30, ACC if hot else SLATE)
    x += w
s.label(800, 650, "= 1,373 ms", 60, NAVY)
tag(100, 750, "* 200 ms network is assumed · our measurement", color=SLATE, size=26)

# 11 Every tool call is dead air
new_frame("Every tool call is dead air")
title("Every tool call is dead air")
for i, t in enumerate(["verify_caller", "get_account_summary"]):
    gear(190 + i * 520, 360, 55)
    s.text(270 + i * 520, 330, t, 38, NAVY)
    s.text(270 + i * 520, 390, "+0.5 s", 44, ACC)
s.label(800, 560, "\u201cLet me check that for you.\u201d", 56, ACC)
s.label(800, 650, "say something first", 40, SLATE)

# 12 When is the caller done?
new_frame("When is the caller done")
title("When is the caller done?")
s.rect(100, 330, 520, 90, fill=LIGHT, stroke=NAVY, sw=3)
s.label(360, 375, "My account number is", 36, NAVY)
s.line([(640, 375), (900, 375)], stroke=SLATE, sw=4, style="dashed")
s.label(770, 300, "900 ms pause", 32, SLATE)
s.rect(920, 330, 580, 90, fill=LIGHT, stroke=NAVY, sw=3)
s.label(1210, 375, "four seven one, two nine...", 36, NAVY)
arr([(800, 560), (800, 440)], ACC, sw=6)
s.label(800, 620, "a 600 ms timeout talks here", 48, ACC)

# 13 Timeouts can't win
new_frame("Timeouts cant win")
title("Timeouts can't win", "16 turns with a hesitation pause")
rows = [("silence 600 ms", "15/16", "631 ms", False), ("silence 1,200 ms", "0/16", "1,256 ms", False), ("Smart Turn v3.2", "8/16", "312 ms", True)]
s.text(640, 240, "cut in", 34, SLATE)
s.text(1060, 240, "wait", 34, SLATE)
for i, (n, a, b, hot) in enumerate(rows):
    y = 310 + i * 130
    s.rect(100, y, 1400, 100, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.text(140, y + 25, n, 44, ACC if hot else NAVY)
    s.text(640, y + 25, a, 44, ACC if hot else NAVY)
    s.text(1060, y + 25, b, 44, ACC if hot else NAVY)
tag(100, 740, "our measurement · synthetic voices on a phone channel", color=SLATE, size=26)

# 14 Barge-in vs mm-hmm
new_frame("Barge-in vs mm-hmm")
title("Barge-in vs \u201cmm-hmm\u201d")
speech(100, 230, 600, 110, "\u201cMm-hmm.\u201d", 48, tail_left=True)
s.text(780, 250, "200 ms trigger: stops 10 of 10 times", 40, NAVY)
s.text(780, 320, "word filter: 3 of 10", 40, ACC)
speech(100, 470, 600, 110, "(silence + echo)", 44, hot=True)
s.text(780, 490, "-30 dB echo: stops on silence", 40, NAVY)
s.text(780, 560, "echo cancellation isn't optional", 40, ACC)
tag(100, 740, "our measurement", color=SLATE, size=26)

# 15 Hearing numbers
new_frame("Hearing numbers")
title("Hearing numbers")
s.text(100, 250, "said", 36, SLATE)
s.text(300, 240, "\u201cThe postcode is L S one, four A B.\u201d", 48, NAVY)
arr([(800, 340), (800, 430)], ACC, sw=6)
s.text(100, 470, "heard", 36, SLATE)
s.text(300, 460, "\u201cThe postcode is LS1 for a B.\u201d", 48, ACC)
s.text(300, 600, "Siobhan O'Callaghan  ->  Siobhan Okalikin", 40, NAVY)
tag(100, 740, "Whisper small.en on 8 kHz phone audio · our measurement", color=SLATE, size=26)

# 16 Noise eats entities
new_frame("Noise eats entities")
title("Noise eats entities", "entities heard right, of 20 (Whisper small.en)")
vals = [("clean", 16, False), ("phone", 15, False), ("street", 14, False), ("babble", 8, True), ("babble + CRM", 12, False)]
for i, (n, v, hot) in enumerate(vals):
    x = 140 + i * 280
    hgt = 360 * v / 20
    s.rect(x, 640 - hgt, 170, hgt, fill=ACC_L if hot else MID, stroke=ACC if hot else NAVY, sw=3, fillStyle="hachure", round_=False)
    s.label(x + 85, 640 - hgt - 40, str(v), 44, ACC if hot else NAVY)
    s.label(x + 85, 690, n, 32, ACC if hot else SLATE)
s.line([(110, 640), (1490, 640)], stroke=NAVY, sw=3)
tag(100, 760, "CRM = the caller's own details in the prompt · our measurement", color=SLATE, size=26)

# 17 Whisper hears ghosts
new_frame("Whisper hears ghosts")
title("It hears words in noise")
s.text(100, 260, "background talkers", 40, SLATE)
s.text(100, 320, "\u201cWe're going to the market.\u201d", 52, ACC)
s.text(100, 450, "DTMF tones", 40, SLATE)
s.text(100, 510, "\u201cI'm going to have to do that.\u201d", 52, ACC)
s.text(100, 660, "gate speech-to-text with VAD · never act on silence", 40, NAVY)

# 18 Resolve or hand off
new_frame("Resolve or hand off")
title("Resolve or hand off", "16 scripted callers, fake energy back end, 6 tools")
for i, (n, v, hot) in enumerate([("free model A", 15, True), ("free model B", 15, True), ("local 2B model", 8, False)]):
    y = 300 + i * 120
    s.text(100, y, n, 42, NAVY)
    hbar(560, y + 4, 760, v / 16, ACC if hot else NAVY, ACC_L if hot else MID, h=46)
    s.text(1350, y, f"{v}/16", 44, ACC if hot else NAVY)
s.text(100, 680, "with or without the tool guard", 40, SLATE)
tag(100, 760, "our measurement", color=SLATE, size=26)

# 19 What a guard can't see
new_frame("What a guard cant see")
title("What a guard can't see")
speech(100, 220, 680, 150, "\u201cI'm calling for my wife...\u201d", 42)
s.text(100, 430, "valid details", 40, SLATE)
s.text(100, 490, "-> plan set up", 44, ACC)
speech(820, 220, 680, 150, "\u201cI'm transferring you.\u201d", 42, tail_left=False)
s.text(820, 430, "no transfer tool call", 40, SLATE)
s.text(820, 490, "-> caller left alone", 44, ACC)
s.label(800, 660, "judgement fails, not rules", 52, NAVY)

# 20 Deterministic edges
new_frame("Deterministic edges")
title("Deterministic edges, generative middle")
edges = ["greeting + AI notice", "verify the caller", "card digits by keypad", "transfer + summary"]
for i, t in enumerate(edges):
    x = 100 + (i % 2) * 1060
    y = 250 + (i // 2) * 270
    s.rect(x, y, 340, 150, fill=LIGHT, stroke=NAVY, sw=3)
    s.label(x + 170, y + 50, "code", 32, SLATE)
    s.label(x + 170, y + 100, t, 30, NAVY)
s.ellipse(520, 280, 560, 380, fill=ACC_L, stroke=ACC, sw=4)
s.label(800, 470, "LLM", 80, ACC)

# 21 The rules
new_frame("The rules")
title("The rules", "general information, not legal advice")
rules = [("Say it's an AI", "EU AI Act Art. 50 · since 2 Aug 2026", True), ("Reach a human", "EU distance financial services · secondary", False),
         ("AI voices are artificial", "US TCPA · FCC, Feb 2024", False), ("Keep card digits out", "PCI DSS telephone guidance", False)]
for i, (a, b, hot) in enumerate(rules):
    x, y = 100 + (i % 2) * 720, 250 + (i // 2) * 260
    s.rect(x, y, 680, 220, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.text(x + 40, y + 50, a, 46, ACC if hot else NAVY)
    s.text(x + 40, y + 130, b, 28, SLATE)

# 22 What a minute costs
new_frame("What a minute costs")
title("What a minute costs", "USD per minute, 4-minute call, list prices 7 Dec 2026")
costs = [("realtime mini, cached", 0.024), ("own cascade", 0.028), ("Amazon Connect", 0.046), ("ElevenLabs + LLM", 0.092),
         ("Vapi", 0.105), ("realtime, no cache", 0.244)]
for i, (n, v) in enumerate(costs):
    y = 245 + i * 85
    hot = i == 5
    s.text(100, y, n, 36, ACC if hot else NAVY)
    hbar(600, y + 4, 700, v / 0.25, ACC if hot else NAVY, ACC_L if hot else MID, h=40)
    s.text(1330, y, f"{v:.3f}", 38, ACC if hot else NAVY)
tag(100, 770, "our cost model from list prices · not quotes", color=SLATE, size=26)

# 23 Escalations dominate
new_frame("Escalations dominate")
title("Escalations dominate", "cost per contact, USD (assumed $0.75 per human minute)")
for i, (n, v, hot) in enumerate([("humans only", 4.50, False), ("AI, 30 % contained", 3.26, False), ("AI, 70 % contained", 1.46, True)]):
    y = 300 + i * 125
    s.text(100, y, n, 42, ACC if hot else NAVY)
    hbar(600, y + 4, 700, v / 4.5, ACC if hot else NAVY, ACC_L if hot else MID, h=46)
    s.text(1330, y, f"{v:.2f}", 44, ACC if hot else NAVY)
s.text(100, 680, "measure cost per resolved contact, not per minute", 40, NAVY)

# 24 Measure the judge
new_frame("Measure the judge")
title("Measure the judge", "LLM judge vs back-end truth, 64 calls")
coin(300, 450, 150, "69 %", size=90)
s.text(560, 330, "agreement", 48, NAVY)
s.text(560, 420, "10 failed calls passed", 48, ACC)
s.text(560, 510, "10 good calls failed", 48, SLATE)
s.text(560, 640, "deterministic checks first", 40, NAVY)

# 25 Your Monday plan
new_frame("Your Monday plan")
title("Your Monday plan")
steps = ["Pick 3 call types with tools", "Hard rules in code", "Budget latency per stage", "Test turns with echo and noise",
         "Measure cost per resolved contact"]
for i, t in enumerate(steps):
    y = 225 + i * 105
    hot = i == 4
    s.ellipse(110, y + 12, 48, 48, fill=ACC if hot else ACC_L, stroke=ACC, sw=3)
    s.label(134, y + 36, str(i + 1), 28, "#ffffff" if hot else ACC)
    s.text(195, y, t, 50, ACC if hot else NAVY)

# 26 Honest limits
new_frame("Honest limits")
title("Honest limits")
lim = [("Synthetic", "voices, channel, callers"), ("Small samples", "16-32 per test, one box"),
       ("Free models", "they change every week"), ("Not legal advice", "rules differ by country")]
for i, (a, b) in enumerate(lim):
    x, y = 100 + (i % 2) * 740, 240 + (i // 2) * 270
    s.rect(x, y, 700, 230, fill=LIGHT, stroke=NAVY, sw=3)
    s.line([(x + 28, y + 40), (x + 30, y + 120), (x + 27, y + 190)], stroke=ACC, sw=6)
    s.text(x + 50, y + 55, a, 48, NAVY)
    s.text(x + 50, y + 130, b, 32, SLATE)

# 27 Try it yourself
new_frame("Try it yourself")
title("Try it yourself")
s.text(100, 250, REPO, 44, ACC)
s.text(100, 315, "→ voice-ai-contact-center/", 40, NAVY)
for i, t in enumerate(["Listen", "Wait", "Hear", "Act", "Prove"]):
    s.ellipse(110, 420 + i * 75 + 12, 26, 26, fill=ACC, stroke=ACC, sw=2)
    s.text(165, 418 + i * 75, t, 44, NAVY)
s.rect(1030, 230, 460, 460, fill="#ffffff", stroke=NAVY, sw=3)
s.image(os.path.join(ROOT, "qr.png"), 1050, 250, 420, 420)
s.label(1260, 740, "scan me", 38, SLATE)

# 28 Questions
new_frame("Questions")
s.label(800, 380, "Questions?", 140, NAVY)
s.line([(430, 480), (800, 486), (1170, 479)], stroke=ACC, sw=7)
s.label(800, 600, "Talk to me like a person", 40, SLATE)

finish()
