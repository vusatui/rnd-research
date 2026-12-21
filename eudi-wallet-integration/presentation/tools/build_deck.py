#!/usr/bin/env python3
"""Serious Excalidraw deck: "Show me your wallet" (accepting the EU Digital Identity Wallet for login and KYC), 27 frames (1600x900),
same look as voice-ai-contact-center/presentation (Excalifont, roughness 1, navy + one orange accent).
   python3 make_qr.py && python3 build_deck.py     -> ../presentation.excalidraw
Facts on slides come from ../../research.md, ../../comparison.md and ../../workshop/results/ (21 Dec 2026)."""
import os
from kit import *


def pill(x, y, w, t, hot=False, size=34, h=64):
    s.rect(x, y, w, h, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + w / 2, y + h / 2, t, size, ACC if hot else NAVY)


def hbar(x, y, w, frac, color=NAVY, fill=MID, h=34):
    s.rect(x, y, w, h, fill="#ffffff", stroke=color, sw=3, round_=False)
    s.rect(x + 3, y + 3, max(4, (w - 6) * frac), h - 6, fill=fill, stroke=color, sw=2, fillStyle="hachure", round_=False)


def wallet(x, y, k=1.0, color=NAVY, fill=LIGHT):
    """doodle wallet: body + flap + clasp"""
    s.rect(x, y, 200 * k, 140 * k, fill=fill, stroke=color, sw=4)
    s.line([(x + 20 * k, y), (x + 30 * k, y - 30 * k), (x + 180 * k, y - 22 * k), (x + 185 * k, y)], stroke=color, sw=3)
    s.rect(x + 140 * k, y + 45 * k, 70 * k, 50 * k, fill="#ffffff", stroke=color, sw=3)
    s.ellipse(x + 165 * k, y + 60 * k, 20 * k, 20 * k, fill=ACC, stroke=ACC, sw=2)


def phone(x, y, w=150, h=280, color=NAVY, fill="#ffffff"):
    s.rect(x, y, w, h, fill=fill, stroke=color, sw=4)
    s.line([(x + w * 0.35, y + 16), (x + w * 0.65, y + 16)], stroke=color, sw=3)


def cal(x, y, w=260, h=230, hot=False):
    c = ACC if hot else NAVY
    s.rect(x, y, w, h, fill=ACC_L if hot else LIGHT, stroke=c, sw=4)
    s.line([(x, y + 55), (x + w, y + 55)], stroke=c, sw=3)
    for dx in (60, w - 60):
        s.line([(x + dx, y - 20), (x + dx, y + 18)], stroke=c, sw=5)


def card(x, y, w=150, h=100, color=NAVY):
    """certificate doodle"""
    s.rect(x, y, w, h, fill="#ffffff", stroke=color, sw=3, round_=False)
    for i in range(3):
        s.line([(x + 18, y + 26 + i * 22), (x + w - 50, y + 26 + i * 22)], stroke=SLATE, sw=3)
    s.ellipse(x + w - 42, y + h - 40, 26, 26, fill=ACC_L, stroke=ACC, sw=3)


def rejected_row(y, t, x=100, w=1400, h=64, size=34):
    s.rect(x, y, w, h, fill=LIGHT, stroke=NAVY, sw=3)
    cross(x + 22, y + h / 2 - 18, 0.7, ACC, 6)
    s.text(x + 90, y + (h - size * 1.25) / 2, t, size, NAVY)


# 01 Title
new_frame("Title")
s.text(100, 210, "Show me your wallet", 100, NAVY)
s.line([(104, 345), (560, 349), (980, 344)], stroke=ACC, sw=7)
s.text(104, 385, "Accepting the EU Digital Identity Wallet", 48, SLATE)
s.text(104, 450, "for login and KYC", 48, SLATE)
wallet(1150, 560, 1.5)
tag(100, 720, "regulatory parts: general information, not legal advice", color=ACC, size=30)

# 02 Read this first
new_frame("Read this first")
title("Read this first")
s.rect(100, 240, 1400, 330, fill=ACC_L, stroke=ACC, sw=4, style="dashed")
s.label(800, 340, "Demo Bank. Fictional PID.", 64, NAVY)
s.label(800, 450, "Local keys. No real wallet.", 64, ACC)
s.text(100, 650, "as of 21 December 2026 · no vendor is rated", 40, NAVY)
s.text(100, 715, "not legal advice", 34, SLATE)

# 03 The ask
new_frame("The ask")
title("The ask")
s.rect(100, 220, 1400, 130, fill="#ffffff", stroke=NAVY, sw=3)
s.line([(160, 350), (150, 392), (200, 350)], stroke=NAVY, sw=3, fill="#ffffff")
s.label(800, 285, "\u201cAccept EUDI Wallet for login and KYC.\u201d", 50, NAVY)
qs = [("Do we have to?", False), ("By when?", True), ("Can users present one?", False), ("Login or KYC?", False)]
for i, (t, hot) in enumerate(qs):
    x, y = 140 + (i % 2) * 700, 480 + (i // 2) * 160
    s.rect(x, y, 620, 120, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 310, y + 60, t, 46, ACC if hot else NAVY)

# 04 Two deadlines
new_frame("Two deadlines")
title("Two deadlines")
s.line([(120, 480), (1480, 480)], stroke=NAVY, sw=5)
marks = [(200, "24 Dec 2024", "acts in force", False), (760, "24 Dec 2026", "every Member State\nprovides a wallet", True), (1380, "24 Dec 2027", "private relying parties\naccept on request", True)]
for x, d, lab, hot in marks:
    c = ACC if hot else NAVY
    s.line([(x, 440), (x, 520)], stroke=c, sw=6)
    s.label(x, 390, d, 38, c)
    for j, ln in enumerate(lab.split("\n")):
        s.label(x, 570 + j * 48, ln, 32, SLATE if not hot else ACC)
s.label(560, 300, "3 days", 60, ACC)
arr([(400, 345), (720, 345)], ACC, sw=5)
s.line([(360, 462), (360, 498)], stroke=SLATE, sw=4)
s.label(360, 530, "today, 21 Dec", 28, SLATE)
s.label(1070, 300, "368 days", 60, NAVY)
arr([(800, 345), (1340, 345)], NAVY, sw=5)

# 05 Who has to accept?
new_frame("Who has to accept")
title("Who has to accept?")
box(100, 260, 620, 150, "strong authentication\nrequired by law or contract", 38)
arr([(720, 335), (860, 335)], ACC, sw=6)
box(860, 260, 640, 150, "must accept the wallet", 42, fill=ACC_L, stroke=ACC, color=ACC)
items = [("only on the user's voluntary request", True), ("micro and small enterprises exempt", False), ("very large platforms: minimum data", False)]
for i, (t, hot) in enumerate(items):
    y = 500 + i * 100
    check(120, y + 6, 0.8, ACC, 6)
    s.text(210, y, t, 44, ACC if hot else NAVY)

# 06 Uneven rollout
new_frame("Uneven rollout")
title("Uneven rollout", "national wallets, 14 December 2026")
tiles = [("2", "in production,\nbefore certification", False), ("0 / 27", "certified wallets\non the Commission list", True), ("2 Jan 2027", "Germany's\nplanned launch", False)]
for i, (big, lab, hot) in enumerate(tiles):
    x = 100 + i * 480
    s.rect(x, 260, 440, 380, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 220, 390, big, 100 if len(big) < 8 else 70, ACC if hot else NAVY)
    for j, ln in enumerate(lab.split("\n")):
        s.label(x + 220, 520 + j * 46, ln, 32, NAVY)
tag(100, 720, "secondary sources, a snapshot", color=SLATE, size=28)

# 07 The cast
new_frame("The cast")
title("The cast")
box(120, 230, 380, 110, "PID Provider", 40)
box(610, 380, 380, 130, "Wallet", 48, fill=ACC_L, stroke=ACC, color=ACC)
box(1100, 230, 380, 110, "Relying party", 40)
box(1100, 600, 380, 110, "Registrar", 40)
box(120, 600, 380, 110, "Trusted lists", 40)
arr([(420, 340), (610, 420)], NAVY, sw=4)
s.label(470, 335, "issues", 30, SLATE)
arr([(1100, 300), (990, 390)], ACC, sw=4)
s.label(1290, 205, "requests", 30, SLATE)
arr([(700, 510), (560, 600), (420, 600)], NAVY, sw=4)
s.label(640, 600, "trusts", 30, SLATE)
arr([(1100, 655), (500, 655)], NAVY, sw=4)
s.label(800, 700, "trusts", 30, SLATE)
arr([(1290, 340), (1290, 600)], ACC, sw=4)
s.label(1380, 470, "registers", 30, SLATE)
card(640, 240, 150, 100)
card(830, 240, 150, 100, ACC)

# 08 One presentation
new_frame("One presentation")
title("One presentation", "OpenID4VP 1.0")
s.text(230, 230, "verifier", 40, NAVY)
s.text(1230, 230, "wallet", 40, ACC)
s.line([(280, 290), (280, 760)], stroke=NAVY, sw=3, style="dashed")
s.line([(1290, 290), (1290, 760)], stroke=ACC, sw=3, style="dashed")
arr([(290, 360), (1280, 360)], NAVY, sw=4)
s.label(785, 325, "signed request: DCQL + nonce", 36, NAVY)
arr([(1280, 480), (290, 480)], ACC, sw=4)
s.label(785, 445, "who asks, and for what?", 36, ACC)
s.line([(290, 600), (1280, 600)], stroke=NAVY, sw=3, style="dashed")
s.label(785, 565, "user approves", 36, NAVY)
arr([(1280, 720), (290, 720)], ACC, sw=4)
s.label(785, 685, "encrypted response", 36, ACC)

# 09 The wallet checks you first
new_frame("The wallet checks you first")
title("The wallet checks you first")
phone(160, 250, 220, 440)
s.label(270, 330, "Demo Bank AG", 30, NAVY)
s.label(270, 380, "use: login", 30, SLATE)
for i, t in enumerate(["birth_place", "nationality", "address"]):
    s.text(195, 450 + i * 55, t, 28, ACC)
cross(215, 610, 1.0, ACC, 7)
arr([(420, 470), (600, 470)], ACC, sw=6)
s.text(640, 330, "KYC attributes asked", 46, NAVY)
s.text(640, 395, "under a login registration", 46, NAVY)
s.text(640, 500, "refused: over-asking", 60, ACC)
s.text(640, 610, "6 of 6 attacks and mistakes rejected", 38, SLATE)
tag(100, 760, "lab 3 · our measurement", color=SLATE, size=26)

# 10 Selective disclosure
new_frame("Selective disclosure")
title("Selective disclosure", "SD-JWT VC")
s.rect(100, 240, 520, 480, fill=LIGHT, stroke=NAVY, sw=3)
s.label(360, 285, "issuer-signed JWT", 36, NAVY)
for i in range(6):
    hot = i in (1, 3)
    s.rect(140, 330 + i * 62, 440, 48, fill=ACC_L if hot else "#ffffff", stroke=ACC if hot else SLATE, sw=2, round_=False)
    s.label(360, 354 + i * 62, "hash(salt, claim, value)" if i not in (2,) else "decoy", 26, ACC if hot else SLATE)
claims = ["given_name", "family_name"]
for i, t in enumerate(claims):
    y = 300 + i * 150
    s.rect(860, y, 560, 100, fill=ACC_L, stroke=ACC, sw=3)
    s.label(1140, y + 50, t, 40, ACC)
    arr([(600, 392 + i * 124), (850, y + 50)], ACC, sw=4)
s.rect(860, 600, 560, 100, fill="#ffffff", stroke=NAVY, sw=3)
s.label(1140, 650, "key binding JWT", 40, NAVY)
lock(690, 640, 0.9)
s.text(100, 760, "11 disclosures · verify 0.376 ms", 36, NAVY)

# 11 Seven ways to break it
new_frame("Seven ways to break it")
title("Seven ways to break it")
att = ["tampered disclosure", "stolen credential (wrong key)", "key binding stripped", "replayed to another verifier",
       "replayed in a new session", "extra disclosure appended", "issuer not on the trusted list"]
for i, t in enumerate(att):
    col, row = (0, i) if i < 4 else (1, i - 4)
    rejected_row(240 + row * 110, t, x=100 + col * 720, w=680, h=84, size=30)
s.label(1180, 640, "7 of 7 rejected", 64, ACC)
tag(100, 760, "lab 1 · our measurement", color=SLATE, size=26)

# 12 Same PID, other format
new_frame("Same PID, other format")
title("Same PID, other format")
wallet(700, 400, 1.0)
s.rect(100, 250, 480, 420, fill=LIGHT, stroke=NAVY, sw=3)
s.label(340, 320, "SD-JWT VC", 56, NAVY)
for j, ln in enumerate(["JSON / JWS", "salted hashes", "key binding JWT"]):
    s.label(340, 430 + j * 70, ln, 38, SLATE)
s.rect(1020, 250, 480, 420, fill=ACC_L, stroke=ACC, sw=3)
s.label(1260, 320, "mdoc", 56, ACC)
for j, ln in enumerate(["CBOR / COSE", "MSO digests", "device signature"]):
    s.label(1260, 430 + j * 70, ln, 38, SLATE)
arr([(690, 470), (590, 470)], NAVY, sw=5)
arr([(910, 470), (1010, 470)], ACC, sw=5)
s.label(800, 760, "PID_01: issue every PID in both formats", 40, NAVY)

# 13 Two formats, measured
new_frame("Two formats, measured")
title("Two formats, measured", "same PID, bytes on the wire")
cols = [(560, "2 claims"), (880, "7 claims"), (1200, "11 claims")]
for x, t in cols:
    s.text(x, 250, t, 36, SLATE)
rows = [("SD-JWT VC", [2929, 3355, 3670], False), ("mdoc (CBOR)", [1801, 2305, 2699], True), ("mdoc (base64url)", [2402, 3074, 3599], False)]
for i, (n, vals, hot) in enumerate(rows):
    y = 330 + i * 130
    s.rect(100, y - 20, 1400, 110, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.text(130, y + 10, n, 40, ACC if hot else NAVY)
    for (x, _), v in zip(cols, vals):
        s.text(x, y + 5, f"{v:,}".replace(",", " "), 48, ACC if hot else NAVY)
s.text(100, 730, "birthdate  vs  birth_date", 44, ACC)

# 14 Who do you trust?
new_frame("Who do you trust")
title("Who do you trust?")
box(100, 300, 340, 120, "issuer\ncertificate", 38)
box(560, 300, 340, 120, "intermediate", 38)
box(1020, 300, 420, 120, "trust anchor\non the trusted list", 36, fill=ACC_L, stroke=ACC, color=ACC)
arr([(440, 360), (555, 360)], NAVY, sw=4)
arr([(900, 360), (1015, 360)], NAVY, sw=4)
for i, t in enumerate(["issuer not on the list", "expired certificate", "revoked certificate"]):
    rejected_row(540 + i * 90, t, x=300, w=1000, h=72, size=34)
tag(100, 770, "chain check 0.084 ms · lab 4", color=SLATE, size=26)

# 15 Revocation and status
new_frame("Revocation and status")
title("Revocation and status", "Token Status List")
s.rect(100, 250, 380, 150, fill=LIGHT, stroke=NAVY, sw=3)
s.label(290, 305, "credential", 36, NAVY)
s.label(290, 355, "idx = 4242", 36, ACC)
arr([(490, 325), (640, 325)], NAVY, sw=5)
# bitstring grid
import random
rnd = random.Random(3)
for i in range(60):
    r_, c_ = divmod(i, 20)
    x, y = 660 + c_ * 42, 250 + r_ * 42
    hot = i == 35
    v = rnd.random() < 0.12
    s.rect(x, y, 34, 34, fill=ACC if hot else (MID if v else "#ffffff"), stroke=ACC if hot else NAVY, sw=2, round_=False)
s.label(1080, 410, "idx 4242", 34, ACC)
res = [("VALID", "accepted", False), ("SUSPENDED", "rejected", True), ("INVALID", "rejected", True)]
for i, (a, b, hot) in enumerate(res):
    x = 140 + i * 470
    s.rect(x, 560, 420, 150, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 210, 610, a, 42, ACC if hot else NAVY)
    s.label(x + 210, 665, b, 36, SLATE)
s.label(800, 775, "whole list downloaded: herd privacy", 30, SLATE)

# 16 Two revocation mechanisms
new_frame("Two revocation mechanisms")
title("Two revocation mechanisms")
box(100, 230, 600, 120, "status list", 44)
box(900, 230, 600, 120, "identifier list", 44)
s.label(800, 290, "+", 70, ACC)
s.label(800, 410, "relying parties must support both", 44, ACC)
bars_data = [("0.1 %", 2221), ("1 %", 13950), ("5 %", 45066)]
s.text(100, 470, "1 million credentials", 36, SLATE)
for i, (n, v) in enumerate(bars_data):
    x = 420 + i * 340
    hgt = 230 * v / 45066
    hot = i == 1
    s.rect(x, 750 - hgt, 200, hgt, fill=ACC_L if hot else MID, stroke=ACC if hot else NAVY, sw=3, fillStyle="hachure", round_=False)
    s.label(x + 100, 750 - hgt - 36, f"{v:,} B".replace(",", " "), 38, ACC if hot else NAVY)
    s.label(x + 100, 790, n + " revoked", 30, SLATE)
s.line([(400, 750), (1480, 750)], stroke=NAVY, sw=3)

# 17 Login is not KYC
new_frame("Login is not KYC")
title("Login is not KYC")
s.rect(100, 230, 680, 540, fill=LIGHT, stroke=NAVY, sw=3)
s.label(440, 300, "Login", 64, NAVY)
for j, (a, b) in enumerate([("goal", "same person as last time"), ("asks", "few attributes"), ("gives the app", "pairwise subject"), ("when", "every session")]):
    s.text(140, 380 + j * 95, a, 28, SLATE)
    s.text(140, 412 + j * 95, b, 38, NAVY)
s.rect(820, 230, 680, 540, fill=ACC_L, stroke=ACC, sw=3)
s.label(1160, 300, "KYC", 64, ACC)
for j, (a, b) in enumerate([("goal", "who is this person"), ("asks", "AML attributes"), ("gives the app", "evidence record"), ("when", "once, plus refresh")]):
    s.text(860, 380 + j * 95, a, 28, SLATE)
    s.text(860, 412 + j * 95, b, 38, NAVY)

# 18 No universal identifier
new_frame("No universal identifier")
title("No universal identifier")
box(100, 260, 420, 130, "PID", 52)
arr([(520, 290), (700, 240)], ACC, sw=5)
arr([(520, 360), (700, 470)], NAVY, sw=5)
box(710, 180, 780, 120, "personal number present: strong", 38, fill=ACC_L, stroke=ACC, color=ACC)
box(710, 410, 780, 120, "missing: names + birth date", 38)
s.label(1100, 380, "optional, Member-State specific", 30, SLATE)
arr([(1100, 530), (1100, 610)], NAVY, sw=5)
box(710, 610, 780, 120, "weak match: step up", 42, fill="#ffffff", stroke=ACC, color=ACC)
s.text(100, 560, "names change,", 40, NAVY)
s.text(100, 615, "twins share birthdays", 40, NAVY)

# 19 Same person, two formats
new_frame("Same person, two formats")
title("Same person, two formats")
box(100, 240, 360, 110, "SD-JWT VC", 40)
box(100, 420, 360, 110, "mdoc", 40, fill=ACC_L, stroke=ACC, color=ACC)
box(600, 330, 340, 110, "normalise", 40)
arr([(460, 295), (595, 360)], NAVY, sw=4)
arr([(460, 475), (595, 410)], ACC, sw=4)
box(1080, 330, 420, 110, "same account", 40)
arr([(940, 385), (1075, 385)], NAVY, sw=4)
s.text(100, 630, "5 205 B", 80, NAVY)
s.label(200, 760, "received", 36, SLATE)
arr([(640, 670), (860, 670)], ACC, sw=6)
s.text(900, 630, "903 B", 80, ACC)
s.label(1010, 760, "kept as evidence", 36, SLATE)
tag(660, 800, "lab 5 · our measurement", color=SLATE, size=26)

# 20 What goes wrong
new_frame("What goes wrong")
title("What goes wrong")
cards = [("Over-asking", "wallet refuses"), ("Replay", "2 variants rejected"), ("Registrars", "certificates may lag"), ("Pinned versions", "status list -20 vs -22")]
for i, (a, b) in enumerate(cards):
    x, y = 100 + (i % 2) * 740, 240 + (i // 2) * 270
    hot = i == 0
    s.rect(x, y, 700, 230, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    cross(x + 36, y + 40, 0.8, ACC, 6)
    s.text(x + 120, y + 40, a, 48, ACC if hot else NAVY)
    s.text(x + 120, y + 125, b, 36, SLATE)

# 21 Browsers disagree
new_frame("Browsers disagree")
title("Browsers disagree", "Digital Credentials API")
br = [("Chrome", "DC API since 141", False), ("Safari", "26, mdoc path", False), ("Firefox", "position: negative", True)]
for i, (a, b, hot) in enumerate(br):
    x = 100 + i * 480
    s.rect(x, 260, 440, 260, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.rect(x + 30, 290, 380, 40, fill="#ffffff", stroke=ACC if hot else NAVY, sw=2, round_=False)
    for d in range(3):
        s.ellipse(x + 45 + d * 26, 302, 16, 16, fill=MID, stroke=SLATE, sw=2)
    s.label(x + 220, 395, a, 52, ACC if hot else NAVY)
    s.label(x + 220, 470, b, 34, SLATE)
s.label(800, 620, "+ QR code fallback", 52, ACC)
s.label(800, 710, "one protocol won't reach every user", 40, NAVY)

# 22 Build, broker or buy
new_frame("Build, broker or buy")
title("Build, broker or buy")
opts = [("Build", ["full control", "you own everything"], False), ("Broker", ["behind your IdP", "apps keep OIDC"], True), ("Buy", ["fastest start", "vendor is an intermediary"], False)]
for i, (a, lines, hot) in enumerate(opts):
    x = 100 + i * 480
    s.rect(x, 240, 440, 440, fill=ACC_L if hot else LIGHT, stroke=ACC if hot else NAVY, sw=3)
    s.label(x + 220, 340, a, 72, ACC if hot else NAVY)
    for j, ln in enumerate(lines):
        s.label(x + 220, 480 + j * 70, ln, 34, NAVY)
s.label(800, 760, "keep apps on OIDC, put wallets behind the IdP", 40, NAVY)

# 23 Your Monday plan
new_frame("Your Monday plan")
title("Your Monday plan")
steps = ["Register one intended use per purpose", "Verifier behind your IdP", "Two formats, two revocation lists",
         "Get a sandbox access certificate", "Agree KYC evidence with compliance", "Test against national sandboxes"]
for i, t in enumerate(steps):
    y = 215 + i * 95
    hot = i == 5
    s.ellipse(110, y + 12, 48, 48, fill=ACC if hot else ACC_L, stroke=ACC, sw=3)
    s.label(134, y + 36, str(i + 1), 28, "#ffffff" if hot else ACC)
    s.text(195, y, t, 46, ACC if hot else NAVY)

# 24 Honest limits
new_frame("Honest limits")
title("Honest limits")
lim = [("Fictional", "bank, person, certificates"), ("Simplified", "registration certificate"),
       ("No real wallets", "no browser or OS tested"), ("Not legal advice", "rollout from secondary sources")]
for i, (a, b) in enumerate(lim):
    x, y = 100 + (i % 2) * 740, 240 + (i // 2) * 270
    s.rect(x, y, 700, 230, fill=LIGHT, stroke=NAVY, sw=3)
    s.line([(x + 28, y + 40), (x + 30, y + 120), (x + 27, y + 190)], stroke=ACC, sw=6)
    s.text(x + 50, y + 55, a, 48, NAVY)
    s.text(x + 50, y + 130, b, 32, SLATE)

# 25 Takeaways
new_frame("Takeaways")
title("Takeaways")
tk = ["24 Dec 2027 · an extra option", "One presentation, many checks", "Two formats are the real cost", "Login is not KYC"]
for i, t in enumerate(tk):
    y = 240 + i * 125
    check(120, y + 10, 0.9, ACC, 7)
    s.text(220, y, t, 54, NAVY)
s.text(220, 750, "Ask for less.", 48, ACC)

# 26 Try it yourself
new_frame("Try it yourself")
title("Try it yourself")
s.text(100, 250, REPO, 44, ACC)
s.text(100, 315, "→ eudi-wallet-integration/", 40, NAVY)
for i, t in enumerate(["SD-JWT VC", "mdoc", "OpenID4VP verifier", "Trust and revocation", "Login vs KYC"]):
    s.ellipse(110, 420 + i * 75 + 12, 26, 26, fill=ACC, stroke=ACC, sw=2)
    s.text(165, 418 + i * 75, t, 44, NAVY)
s.rect(1030, 230, 460, 460, fill="#ffffff", stroke=NAVY, sw=3)
s.image(os.path.join(ROOT, "qr.png"), 1050, 250, 420, 420)
s.label(1260, 740, "scan me", 38, SLATE)

# 27 Questions
new_frame("Questions")
s.label(800, 380, "Questions?", 140, NAVY)
s.line([(430, 480), (800, 486), (1170, 479)], stroke=ACC, sw=7)
s.label(800, 600, "Show me your wallet", 40, SLATE)

finish()
