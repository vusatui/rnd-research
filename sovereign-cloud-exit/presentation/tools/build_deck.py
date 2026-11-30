#!/usr/bin/env python3
"""Serious Excalidraw deck: "Leaving is a feature" (sovereign cloud and vendor exit, measured), 25 frames (1600x900),
same look as cra-sbom-pqc/presentation (Excalifont, roughness 1, navy + one orange accent).
   python3 make_qr.py && python3 build_deck.py     -> ../presentation.excalidraw
Facts on slides come from ../../research.md, ../../comparison.md and ../../workshop/results/ (2026-11-30)."""
import os
from kit import *


def pill(x, y, w, t, hot=False, size=34, h=64):
    s.rect(x, y, w, h, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + w / 2, y + h / 2, t, size, ACC if hot else NAVY)


def hbar(x, y, w, frac, color=NAVY, fill=MID, h=34):
    s.rect(x, y, w, h, fill="#ffffff", stroke=color, sw=3, round_=False)
    s.rect(x + 3, y + 3, max(4, (w - 6) * frac), h - 6, fill=fill, stroke=color, sw=2, fillStyle="hachure", round_=False)


def tick(x, y, label, sub, hot=False, up=True):
    s.ellipse(x - 18, y - 18, 36, 36, fill=ACC_L if hot else "#ffffff", stroke=ACC if hot else NAVY, sw=4)
    s.label(x, y - 70 if up else y + 70, label, 36, ACC if hot else NAVY)
    s.label(x, y + 62 if up else y - 62, sub, 26, ACC if hot else SLATE)


def door(x, y, k=1.0):
    s.rect(x, y, 170 * k, 300 * k, fill="#ffffff", stroke=NAVY, sw=4, round_=False)          # door frame (open)
    s.line([(x, y), (x - 90 * k, y + 40 * k), (x - 90 * k, y + 330 * k), (x, y + 300 * k)], stroke=NAVY, sw=4, fill=LIGHT, closed=True)  # door leaf
    s.ellipse(x - 70 * k, y + 160 * k, 16 * k, 16 * k, fill=NAVY, stroke=NAVY, sw=2)
    arr([(x + 40 * k, y + 170 * k), (x + 380 * k, y + 170 * k)], ACC, sw=7)


def pin(cx, y, color=NAVY):
    s.line([(cx, y + 110), (cx - 42, y + 50), (cx - 40, y + 20), (cx, y), (cx + 40, y + 20), (cx + 42, y + 50)], stroke=color, fill=LIGHT, closed=True, sw=4)
    s.ellipse(cx - 14, y + 22, 28, 28, fill="#ffffff", stroke=color, sw=3)


def mark(x, y, v):
    if v == "y":
        check(x, y, 0.8, ACC, 6)
    elif v == "n":
        cross(x + 4, y + 2, 0.75, SLATE, 5)
    else:
        s.line([(x, y + 26), (x + 50, y + 26)], stroke=SLATE, sw=6)


# 01 Title
new_frame("Title")
s.text(100, 210, "Leaving is a feature", 110, NAVY)
s.line([(104, 360), (700, 364), (1080, 359)], stroke=ACC, sw=7)
s.text(104, 395, "Sovereign cloud and vendor exit, measured", 50, SLATE)
door(1120, 520, 0.85)
tag(100, 700, "not legal advice", color=ACC, size=34)

# 02 Read this first
new_frame("Read this first")
title("Read this first")
cx = 330
s.line([(cx, 270), (cx, 490)], stroke=NAVY, sw=5)
s.line([(cx - 90, 490), (cx + 90, 490)], stroke=NAVY, sw=5)
s.line([(cx - 190, 300), (cx, 270), (cx + 190, 300)], stroke=NAVY, sw=5)
for sx in (-190, 190):
    s.line([(cx + sx, 300), (cx + sx - 60, 400)], stroke=SLATE, sw=3)
    s.line([(cx + sx, 300), (cx + sx + 60, 400)], stroke=SLATE, sw=3)
    s.line([(cx + sx - 70, 400), (cx + sx, 432), (cx + sx + 70, 400)], stroke=NAVY, sw=4, fill=LIGHT, closed=True)
s.rect(720, 270, 780, 330, fill=ACC_L, stroke=ACC, sw=4, style="dashed")
s.label(1110, 380, "General information.", 70, NAVY)
s.label(1110, 480, "Not legal advice.", 70, ACC)
s.label(1110, 560, "an engineer's reading of public sources", 32, SLATE)
s.text(720, 650, "as of 30 November 2026", 40, NAVY)
s.text(720, 710, "no real provider is rated", 34, SLATE)

# 03 Two requests
new_frame("One sentence two requests")
title("One sentence, two requests")
s.rect(100, 200, 1400, 120, fill="#ffffff", stroke=NAVY, sw=3)
s.line([(240, 320), (220, 370), (300, 320)], stroke=NAVY, sw=3, fill="#ffffff")
s.label(800, 260, "\u201cAn exit plan from our hyperscaler, and EU-hosted LLMs.\u201d", 44, NAVY)
for i, (h, a, b) in enumerate([("Can we leave?", "how fast", "at what cost"), ("Who's in control?", "whose law applies", "who can switch it off")]):
    x = 100 + i * 720
    hot = i == 1
    s.rect(x, 420, 680, 270, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.text(x + 40, 450, h, 60, ACC if hot else NAVY)
    s.text(x + 40, 550, a, 40, SLATE)
    s.text(x + 40, 610, b, 40, SLATE)
s.label(800, 780, "residency answers neither", 40, NAVY)

# 04 Why now
new_frame("Why now")
title("Why now")
y0 = 470
arr([(110, y0), (1500, y0)], NAVY, sw=5)
ev = [("Jan 2025", "DORA applies"), ("Sep 2025", "Data Act applies"), ("Oct 2025", "ICC → openDesk"),
      ("Jan 2026", "AWS EU partition"), ("Apr 2026", "EUR 180 m tender"), ("12 Jan 2027", "zero switch fees")]
for i, (a, b) in enumerate(ev):
    tick(190 + i * 250, y0, a, b, hot=i == 5, up=i % 2 == 0)
tag(100, 720, "Gartner: USD 80 bn sovereign cloud IaaS in 2026 · forecast", color=SLATE, size=28)

# 05 Where isn't who
new_frame("Where is not who")
title("Where isn't who")
pin(250, 230)
s.label(250, 390, "data in Frankfurt", 34, NAVY)
arr([(400, 290), (560, 290)], SLATE, sw=4)
s.text(590, 255, "residency ≠ jurisdiction", 56, ACC)
code_panel(100, 470, 1400, ["18 U.S.C. § 2713 (CLOUD Act)", "\u201c... possession, custody, or control, regardless of whether",
                            " such ... information is located within or outside", " of the United States.\u201d"], size=34, hl={1: ACC_L})
tag(100, 760, "FISA 702 sunset 12 Jun 2026 · certifications run on (reported to Mar 2027)", color=SLATE, size=26)

# 06 Sovereignty, officially
new_frame("Sovereignty officially")
title("Sovereignty, officially", "EC Cloud Sovereignty Framework v1.2.1 · 8 objectives, weighted")
obj = [("Strategic (ownership)", 15), ("Legal & jurisdictional", 10), ("Data & AI", 10), ("Operational", 15),
       ("Supply chain", 20), ("Technology", 15), ("Security & compliance", 10), ("Environmental", 5)]
for i, (n, w) in enumerate(obj):
    y = 250 + i * 70
    hot = w == 20
    s.text(100, y, n, 36, ACC if hot else NAVY)
    hbar(620, y + 6, 760, w / 20, ACC if hot else NAVY, ACC_L if hot else MID)
    s.text(1410, y, f"{w} %", 36, ACC if hot else NAVY)

# 07 SEAL ladder
new_frame("The SEAL ladder")
title("The SEAL ladder")
lv = [("SEAL-0", "non-EU control"), ("SEAL-1", "EU law applies"), ("SEAL-2", "data sovereignty"), ("SEAL-3", "digital resilience"), ("SEAL-4", "full EU control")]
for i, (a, b) in enumerate(lv):
    x, hgt = 100 + i * 280, 90 + i * 95
    hot = i in (2, 3)
    s.rect(x, 760 - hgt, 260, hgt, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3, round_=False)
    s.label(x + 130, 760 - hgt + 40, a, 40, ACC if hot else NAVY)
    s.label(x + 130, 800, b, 28, SLATE)
s.text(660, 225, "tender minimum", 32, ACC)
arr([(740, 270), (740, 468)], ACC, sw=3)
s.text(980, 185, "3 of 4 winners", 32, ACC)
arr([(1050, 230), (1050, 372)], ACC, sw=3)

# 08 The hyperscaler answer
new_frame("The hyperscaler answer")
title("The hyperscaler answer")
cols = ["Residency", "Operations", "Ownership", "Technology"]
rows = [("US provider, EU region", "ynnn"), ("Sovereign partition", "yynn"), ("EU partner, US tech", "yyy-"),
        ("EU provider, own stack", "yyyy"), ("Self-run, open source", "yyyy")]
for j, c in enumerate(cols):
    s.label(800 + j * 190, 225, c, 30, NAVY)
for i, (n, v) in enumerate(rows):
    y = 285 + i * 92
    hot = i == 1
    s.text(100, y, n, 38, ACC if hot else NAVY)
    for j, ch in enumerate(v):
        mark(775 + j * 190, y - 2, ch)
    s.line([(100, y + 74), (1540, y + 74)], stroke=MID, sw=2)
tag(100, 770, "our reading of the framework · not an official rating", color=SLATE, size=26)

# 09 Data Act clock
new_frame("The rights you already have")
title("The rights you already have", "EU Data Act, Chapter VI · since 12 Sep 2025")
y = 400
segs = [(100, 640, "notice ≤ 2 months", False), (740, 340, "switch ≤ 30 days", True), (1080, 340, "retrieve ≥ 30 days", False)]
for x, w, t, hot in segs:
    s.rect(x, y, w - 10, 110, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3, round_=False)
    s.label(x + (w - 10) / 2, y + 55, t, 30, ACC if hot else NAVY)
s.text(1430, y + 34, "erase", 32, SLATE)
s.text(740, 560, "up to 7 months if \u201ctechnically unfeasible\u201d", 30, SLATE)
s.text(740, 610, "(told within 14 working days)", 30, SLATE)
s.text(100, 560, "exhaustive list of exportable data", 34, NAVY)
s.text(100, 620, "on-premises counts too", 34, NAVY)

# 10 Zero from January
new_frame("Zero from January")
title("Zero from January")
coin(260, 380, 90, "€")
s.text(400, 300, "until 11 Jan 2027", 40, SLATE)
s.text(400, 360, "direct costs only", 52, NAVY)
coin(260, 600, 90, "0")
s.text(400, 520, "from 12 Jan 2027", 40, ACC)
s.text(400, 580, "zero switching charges, incl. egress", 52, ACC)
s.text(100, 760, "still billable: parallel multi-cloud egress (at cost) · early-termination fees", 28, SLATE)

# 11 DORA
new_frame("Banks must test the exit")
title("Banks must test the exit", "DORA Art. 28(8) · RTS 2024/1773 Art. 10")
for i, t in enumerate(["exit strategy per critical service", "a documented plan per contract", "reviewed and tested"]):
    y = 270 + i * 110
    check(110, y + 4, 0.8, ACC if i == 2 else NAVY, 6)
    s.text(200, y, t, 50, ACC if i == 2 else NAVY)
s.label(1310, 380, "19", 160, ACC)
s.label(1310, 520, "critical ICT providers", 32, NAVY)
s.label(1310, 570, "designated 18 Nov 2025", 28, SLATE)
s.text(100, 690, "incl. AWS, Google Cloud, Microsoft", 36, SLATE)

# 12 Four tiers
new_frame("Four tiers of lock-in")
title("Four tiers of lock-in")
tiers = [("T0", "open protocol", ["PostgreSQL", "Kafka", "Kubernetes"], 1), ("T1", "de facto standard", ["S3 API", "DNS", "load balancer"], 2),
         ("T2", "proprietary API", ["queues", "NoSQL", "functions"], 5), ("T3", "no equivalent", ["IAM", "KMS keys", "workflow DSL"], 8)]
for i, (t, d, ex, p) in enumerate(tiers):
    x = 100 + i * 355
    hot = i == 3
    s.rect(x, 210, 330, 520, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 165, 270, t, 64, ACC if hot else NAVY)
    s.label(x + 165, 345, d, 30, SLATE)
    for k, e in enumerate(ex):
        s.label(x + 165, 430 + k * 60, e, 34, NAVY)
    s.label(x + 165, 680, f"{p} pt", 40, ACC if hot else NAVY)
tag(100, 770, "our heuristic, not a standard", color=SLATE, size=26)

# 13 Our lock-in map
new_frame("Our lock-in map")
title("Our lock-in map", "fictional parcelhub · 31 Terraform resources · 9 SDK clients")
cnt = [("T0", 5), ("T1", 6), ("T2", 11), ("T3", 9)]
x = 100
for t, n in cnt:
    w = n / 31 * 1400
    hot = t == "T3"
    s.rect(x, 290, w - 6, 110, fill=ACC_L if hot else (MID if t == "T2" else LIGHT), stroke=ACC if hot else NAVY, sw=3, round_=False)
    s.label(x + (w - 6) / 2, 345, f"{t} · {n}", 38, ACC if hot else NAVY)
    x += w
s.text(100, 470, "45.7 %", 110, ACC)
s.text(100, 610, "openness", 40, NAVY)
s.text(720, 480, "4 hard-coded provider IDs", 40, NAVY)
s.text(720, 560, "decouple first", 40, SLATE)
s.text(1000, 560, "KMS key", 40, ACC)
tag(100, 770, "our measurement · 30 Nov 2026", size=26)

# 14 Decouple before notice
new_frame("Decouple before notice")
title("Decouple before notice")
s.text(100, 240, "openness", 40, SLATE)
gauge(100, 310, 600, 0.457)
s.text(720, 300, "45.7 %", 44, NAVY)
gauge(100, 400, 600, 0.664)
s.text(720, 390, "66.4 %", 44, ACC)
s.text(100, 500, "effort points 192 → 134", 44, NAVY)
ref = ["queues → Kafka you run", "events → PostgreSQL", "LLM → one client", "keys you control", "login → plain OIDC"]
for i, t in enumerate(ref):
    y = 230 + i * 92
    s.ellipse(1000, y + 14, 26, 26, fill=ACC, stroke=ACC, sw=2)
    s.text(1050, y, t, 38, NAVY)
tag(100, 770, "five refactors on the current cloud · scenario, not a project plan", color=SLATE, size=26)

# 15 S3-compatible
new_frame("S3-compatible is not one thing")
title("\u201cS3-compatible\u201d isn't one thing", "14 behaviour probes")
for i, (n, v) in enumerate([("moto (AWS emulator)", 14), ("SeaweedFS 4.56", 13), ("Garage v2.6.0", 8)]):
    y = 250 + i * 95
    s.text(100, y, n, 38, NAVY)
    hbar(560, y + 4, 640, v / 14, ACC if v == 8 else NAVY, ACC_L if v == 8 else MID, 40)
    s.text(1230, y, f"{v}/14", 40, ACC if v == 8 else NAVY)
s.rect(100, 560, 690, 180, fill=ACC_L, stroke=ACC, sw=3)
s.label(445, 620, "object lock accepted,", 38, ACC)
s.label(445, 680, "locked version deleted", 38, ACC)
s.rect(830, 560, 670, 180, fill=ACC_L, stroke=ACC, sw=3)
s.label(1165, 620, "If-None-Match ignored,", 38, ACC)
s.label(1165, 680, "silent overwrite", 38, ACC)
tag(100, 780, "our measurement · single node, default settings", size=26)

# 16 What a copy leaves behind
new_frame("What a copy leaves behind")
title("What a copy leaves behind", "300 photos, versioned and tagged")
stats = [("300/300", "verified by SHA-256", False), ("30", "old versions left behind", True), ("300", "tag sets lost on Garage", True)]
for i, (a, b, hot) in enumerate(stats):
    x = 100 + i * 480
    s.text(x, 260, a, 96, ACC if hot else NAVY)
    s.text(x, 390, b, 32, SLATE)
s.rect(100, 520, 1400, 150, fill=LIGHT, stroke=NAVY, sw=3)
s.label(800, 570, "cut-over · 0 code changes · 5 env vars", 44, NAVY)
s.label(800, 630, "then restart (cached credentials)", 34, ACC)
tag(100, 770, "our measurement · localhost", size=26)

# 17 Swap the model
new_frame("Swap the model in config")
title("Swap the model in config")
code_panel(100, 220, 920, ["openrouter-nemotron:", "  base_url: https://openrouter.ai/api/v1", "  model: nvidia/nemotron-3.5-lightning:free",
                           "local-ollama:", "  base_url: http://127.0.0.1:11434/v1", "  model: gemma4:e2b"], size=30, hl={3: ACC_L, 4: ACC_L, 5: ACC_L})
s.label(1290, 330, "0", 180, ACC)
s.label(1290, 480, "code changes", 40, NAVY)
s.text(100, 600, "24 tickets · 8 languages · 4 fields", 40, SLATE)

# 18 Prompt didn't travel
new_frame("The prompt did not travel")
title("The prompt didn't travel", "all 4 fields right")
res = [("Nemotron", 0.0, 70.8), ("ERNIE", 0.0, 79.2), ("Gemma local", 0.0, 62.5)]
for i, (n, a, b) in enumerate(res):
    y = 260 + i * 145
    s.text(100, y + 20, n, 40, NAVY)
    s.text(470, y, "as written", 26, SLATE)
    hbar(640, y, 640, a / 100, SLATE, MID, 34)
    s.text(1300, y - 4, "0 %", 34, SLATE)
    s.text(470, y + 50, "portable", 26, ACC)
    hbar(640, y + 50, 640, b / 100, ACC, ACC_L, 34)
    s.text(1300, y + 46, f"{b:.0f} %", 34, ACC)
tag(100, 760, "our measurement · 24 tickets, one run · drift, not rankings", size=26)

# 19 Who serves the model
new_frame("Who serves the model")
title("Who serves the model")
pairs = [("Nemotron", "NVIDIA · US"), ("Gemma 4 26B", "Google AI Studio · US"), ("ERNIE", "Baidu · CN"), ("Gemma 4 E2B", "you")]
for i, (m, h) in enumerate(pairs):
    y = 220 + i * 100
    hot = i == 3
    s.rect(100, y, 400, 74, fill=LIGHT, stroke=NAVY, sw=3)
    s.label(300, y + 37, m, 34, NAVY)
    arr([(520, y + 37), (640, y + 37)], SLATE, sw=3)
    s.text(670, y + 12, h, 40, ACC if hot else NAVY)
code_panel(100, 640, 1400, ["eu.openrouter.ai  ->  HTTP 403  (regional routing needs a Business plan)"], size=32, hl={0: ACC_L})

# 20 The plan as code
new_frame("The plan as code")
title("The plan as code", "exit_plan.yaml + check_plan.py")
code_panel(100, 210, 1400, ["-> 13/13 required elements present", "notice_given          2026-12-01", "switching_starts      2027-01-30",
                            "transitional_ends     2027-03-01", "data 6,680 GB -> bulk copy 1.0 days",
                            "runbook 20 weeks vs transitional period 30 days", "-> does NOT fit: 14 weeks must happen BEFORE notice"],
           size=34, hl={5: ACC_L, 6: ACC_L})
tag(100, 760, "our measurement · fictional plan", size=26)

# 21 Score the candidates
new_frame("Score the candidates")
title("Score the candidates", "EC weights + a minimum SEAL profile")
cand = [("C · EU-owned, own stack", 75.0, True), ("D · EU partner, US tech", 56.2, True), ("B · sovereign partition", 47.5, False), ("A · US, EU region", 31.2, False)]
for i, (n, v, ok) in enumerate(cand):
    y = 260 + i * 110
    s.text(100, y, n, 38, NAVY)
    hbar(620, y + 4, 600, v / 100, NAVY if ok else SLATE, MID)
    s.text(1250, y, f"{v:.0f} %", 38, NAVY)
    (check(1400, y - 4, 0.7, ACC, 6) if ok else cross(1405, y + 2, 0.7, SLATE, 5))
tag(100, 760, "fictional candidates · the method, not the numbers", size=26)

# 22 Monday plan
new_frame("Your Monday plan")
title("Your Monday plan")
steps = ["Map lock-in on one real repo", "Read notice, export list, fees", "Probe storage behaviour", "Eval set for every prompt", "Exit plan as a file, tested yearly"]
for i, t in enumerate(steps):
    y = 225 + i * 105
    hot = i == 4
    s.ellipse(110, y + 12, 48, 48, fill=ACC if hot else ACC_L, stroke=ACC, sw=3)
    s.label(134, y + 36, str(i + 1), 28, "#ffffff" if hot else ACC)
    s.text(195, y, t, 50, ACC if hot else NAVY)

# 23 Honest limits
new_frame("Honest limits")
title("Honest limits")
lim = [("Not legal advice", "scope and contracts: counsel"), ("Fictional", "product, plan and candidates"),
       ("Small samples", "emulator, localhost, 24 tickets"), ("Still open", "Omnibus, CADA, DPF appeal")]
for i, (a, b) in enumerate(lim):
    x, y = 100 + (i % 2) * 740, 240 + (i // 2) * 270
    s.rect(x, y, 700, 230, fill=LIGHT, stroke=NAVY, sw=3)
    s.line([(x + 28, y + 40), (x + 30, y + 120), (x + 27, y + 190)], stroke=ACC, sw=6)
    s.text(x + 50, y + 55, a, 48, NAVY)
    s.text(x + 50, y + 130, b, 32, SLATE)

# 24 Try it
new_frame("Try it yourself")
title("Try it yourself")
s.text(100, 250, REPO, 44, ACC)
s.text(100, 315, "→ sovereign-cloud-exit/", 40, NAVY)
for i, t in enumerate(["Map it", "Move it", "Switch it", "Prove it"]):
    s.ellipse(110, 440 + i * 85 + 12, 26, 26, fill=ACC, stroke=ACC, sw=2)
    s.text(165, 438 + i * 85, t, 48, NAVY)
s.rect(1030, 230, 460, 460, fill="#ffffff", stroke=NAVY, sw=3)
s.image(os.path.join(ROOT, "qr.png"), 1050, 250, 420, 420)
s.label(1260, 740, "scan me", 38, SLATE)

# 25 Questions
new_frame("Questions")
s.label(800, 380, "Questions?", 140, NAVY)
s.line([(430, 480), (800, 486), (1170, 479)], stroke=ACC, sw=7)
s.label(800, 600, "Leaving is a feature", 40, SLATE)

finish()
