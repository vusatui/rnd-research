"""Lab 3 - What does the agent actually hear? Local STT (faster-whisper) on phone audio, measured on the things a
contact centre needs: account numbers, postcodes, amounts, names, references - not just word error rate.

Conditions: clean 16 kHz, phone channel (8 kHz G.711 mu-law, 300-3400 Hz), phone + street noise at 10 dB SNR,
phone + babble (other voices) at 5 dB SNR. Models: tiny.en, base.en, small.en (int8, CPU). Then: does a domain
prompt ("keyterms") help, and does the model invent words when there is no speech at all (hold music, DTMF, noise)?

    python ex3_phone_stt/phone_stt.py --save       # offline, ~3-5 min on 8 CPUs
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.audio import CALLER_VOICES, SR, add_noise, concat, pink, silence, telephone, tts  # noqa: E402
from common.report import Report, table  # noqa: E402
from common.stt import transcribe  # noqa: E402

# (id, what the caller says, accepted written forms of the entity)
UTTS = [
    ("account", "My account number is four seven one two nine eight three six.", ["47129836"]),
    ("postcode", "The postcode is L S one, four A B.", ["LS14AB"]),
    ("amount", "I paid fifty two pounds forty last Tuesday.", ["52.40", "fifty-two pounds forty", "52 pounds 40", "fifty two pounds forty"]),
    ("name", "My name is Siobhan O'Callaghan.", ["Siobhan O'Callaghan"]),
    ("meter", "My meter reading is zero four five one two.", ["04512", "zero four five one two", "oh four five one two"]),
    ("email", "My email is anna dot k at mailbox dot com.", ["anna.k@mailbox.com", "anna dot k at mailbox dot com", "anna.k at mailbox.com"]),
    ("reference", "The reference is B seven X four two.", ["B7X42", "B seven X four two"]),
    ("phone", "My mobile is oh seven seven zero zero, nine zero zero one two three.", ["07700900123"]),
    ("intent-debit", "I want to cancel my direct debit.", ["cancel my direct debit"]),
    ("intent-complaint", "Can I speak to someone about a complaint?", ["complaint"]),
]
MODELS = ["tiny.en", "base.en", "small.en"]
PROMPTS = {  # whisper initial_prompt ("keyterm prompting"); "crm" knows the caller's details, as a caller-ID lookup would
    "generic": "Voltline energy customer service call: account numbers, UK postcodes, meter readings, direct debits, "
               "payment plans, email addresses, reference codes.",
    "crm": "Voltline customer service call. Account number, postcode LS1 4AB, meter reading, direct debit, "
           "payment plan, reference B7X42, Siobhan O'Callaghan, anna.k@mailbox.com."}
BABBLE_TEXT = ["We were going to the market on Saturday morning anyway.", "He said the delivery would come after lunch.",
               "Have you seen the new timetable for the trains?", "I don't think they'll finish the roadworks this year."]


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", s.lower())


def entity_ok(hyp: str, accepted: list[str]) -> bool:
    h = norm(hyp)
    return any(norm(a) in h for a in accepted)


_babble = {}


def noises(rng, n):
    if "b" not in _babble:
        _babble["b"] = concat(*[tts(t, v) for t, v in zip(BABBLE_TEXT, ["en_US-lessac-medium", "en_GB-alba-medium",
                                                                         "en_US-ryan-medium", "en_US-lessac-medium"])])
    b = _babble["b"]
    babble = sum(np.roll(np.resize(b, n), k * len(b) // 4) for k in range(4))   # four overlapping talkers
    return {"street": pink(n, rng), "babble": babble / (np.std(babble) + 1e-9)}


def no_speech_clips(rng):
    n = 4 * SR
    t = np.arange(n) / SR
    music = sum(np.sin(2 * np.pi * f * t) for f in (261.6, 329.6, 392.0)) * 0.08 * (1 + 0.5 * np.sin(2 * np.pi * 0.5 * t))
    dtmf = np.zeros(n, np.float32)
    for k, (lo, hi) in enumerate([(697, 1209), (770, 1336), (852, 1477), (941, 1336)]):
        a = int((0.3 + k * 0.8) * SR); seg = np.arange(int(0.25 * SR)) / SR
        dtmf[a:a + len(seg)] = 0.2 * (np.sin(2 * np.pi * lo * seg) + np.sin(2 * np.pi * hi * seg))
    nz = noises(rng, n)
    return {"line noise": telephone(pink(n, rng) * 0.003), "street noise": telephone(nz["street"] * 0.05),
            "background talkers": telephone(nz["babble"] * 0.05), "hold music": telephone(music.astype(np.float32)),
            "DTMF keypad": telephone(dtmf)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--models", default=",".join(MODELS))
    a = ap.parse_args()
    models = a.models.split(",")
    rep = Report("ex3_phone_stt")
    rng = np.random.default_rng(3)
    t_start = time.time()
    clips = []
    for voice in CALLER_VOICES:
        for uid, text, acc in UTTS:
            x = concat(silence(200), tts(text, voice), silence(300))
            nz = noises(rng, len(x))
            clips.append({"id": uid, "voice": voice, "accepted": acc, "said": text, "audio": {
                "clean 16 kHz": x, "phone": telephone(x), "phone + street 10 dB": telephone(add_noise(x, nz["street"], 10)),
                "phone + babble 5 dB": telephone(add_noise(x, nz["babble"], 5))}})
    conds = list(clips[0]["audio"])
    rows_raw, summary = [], {}
    for m in models:
        transcribe(clips[0]["audio"]["phone"], m)   # warm-up / load
        for c in conds:
            for pk in (["none", "generic", "crm"] if c in ("phone + street 10 dB", "phone + babble 5 dB") else ["none"]):
                prompt = PROMPTS.get(pk)
                ok = 0; secs = 0.0; dur = 0.0
                for cl in clips:
                    hyp, s = transcribe(cl["audio"][c], m, prompt=prompt)
                    good = entity_ok(hyp, cl["accepted"])
                    ok += good; secs += s; dur += len(cl["audio"][c]) / SR
                    rows_raw.append({"model": m, "condition": c, "prompt": pk, "id": cl["id"], "voice": cl["voice"],
                                     "said": cl["said"], "heard": hyp, "entity_ok": good, "stt_s": round(s, 3)})
                key = f"{m} | {c}{'' if pk == 'none' else ' | ' + pk}"
                summary[key] = {"entity_ok": ok, "n": len(clips), "rtf": round(secs / dur, 3), "mean_s": round(secs / len(clips), 3)}
    rep(f"Entity accuracy: {len(clips)} utterances ({len(UTTS)} sentences x {len(CALLER_VOICES)} synthetic voices) per cell")
    rep("an utterance counts if the entity (number, postcode, name, email, intent phrase) is in the transcript in any accepted form\n")
    rows = []
    for m in models:
        row = [m] + [f"{summary[f'{m} | {c}']['entity_ok']}/{len(clips)}" for c in conds]
        row += [summary[f"{m} | phone"]["mean_s"], summary[f"{m} | phone"]["rtf"]]
        rows.append(row)
    rep(table(rows, ["model"] + conds + ["s/utterance", "RTF"]))
    rep("\nDomain prompt (whisper initial_prompt with keyterms), noisy phone audio:")
    prow = []
    for m in models:
        for c in ("phone + street 10 dB", "phone + babble 5 dB"):
            prow.append([f"{m} | {c}", f"{summary[f'{m} | {c}']['entity_ok']}/{len(clips)}",
                         f"{summary[f'{m} | {c} | generic']['entity_ok']}/{len(clips)}",
                         f"{summary[f'{m} | {c} | crm']['entity_ok']}/{len(clips)}"])
    rep(table(prow, ["model | condition", "no prompt", "generic domain prompt", "prompt with the caller's CRM details"]))
    rep("\nPer entity type, phone channel (both voices):")
    erow = []
    for uid, _, _ in UTTS:
        cells = [uid]
        for m in models:
            sel = [r for r in rows_raw if r["id"] == uid and r["model"] == m and r["condition"] == "phone" and r["prompt"] == "none"]
            cells.append(f"{sum(r['entity_ok'] for r in sel)}/{len(sel)}")
        erow.append(cells)
    rep(table(erow, ["entity"] + models))
    sm = [r for r in rows_raw if r["model"] == models[-1] and r["condition"] == "phone" and not r["entity_ok"]]
    for r in sm[:6]:
        rep(f"  {models[-1]} missed {r['id']:10} said {r['said']!r} -> heard {r['heard']!r}")
    hall, hrows = [], []
    clips_ns = no_speech_clips(rng)
    for m in models:
        for vad in (False, True):
            n_txt = 0
            for name, x in clips_ns.items():
                hyp, _ = transcribe(x, m, vad_filter=vad)
                hall.append({"model": m, "vad_filter": vad, "clip": name, "heard": hyp})
                n_txt += bool(hyp.strip())
            hrows.append([f"{m} | vad_filter={vad}", f"{n_txt}/{len(clips_ns)}"])
    rep("\nNo caller speech (line noise, street noise, background talkers, hold music, DTMF): clips where the model still wrote text")
    rep(table(hrows, ["model | setting", "clips with text"]))
    for h in [h for h in hall if h["heard"].strip() and not h["vad_filter"]][:6]:
        rep(f"  {h['model']:9} {h['clip']:18} -> {h['heard'][:70]!r}")
    rep(f"\n(run time {time.time() - t_start:.0f} s; synthetic piper voices, simulated channel and noise - not real calls)")
    if a.save:
        rep.save({"summary": summary, "rows": rows_raw, "no_speech": hall, "prompts": PROMPTS})


if __name__ == "__main__":
    main()
