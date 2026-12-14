"""Lab 2 - When is the caller done? Endpointing and barge-in on synthetic phone audio, measured.

Part A (endpointing): 16 caller turns through the phone channel. 8 have a hesitation pause *inside* the turn
("My account number is ... four seven one ..."), 8 are complete. Policies: fixed silence timeouts (webrtcvad),
Smart Turn v3.2 (open audio turn model, BSD-2) and a transcript rule (whisper tiny.en + "does it trail off?").
We count cut-ins (the agent would start talking into the caller's pause) and the delay after the real end of the turn.

Part B (barge-in): the agent speaks a 9-second line; the caller interrupts, says a backchannel ("mm-hm"), or stays
silent, with perfect echo cancellation and with residual echo at -30 dB. We count missed interruptions, false stops
and how long the agent keeps talking over the caller.

    python ex2_turn_taking/turns.py --save        # offline, ~1-2 min on 8 CPUs
"""
from __future__ import annotations

import argparse
import statistics as st
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.audio import AGENT_VOICE, CALLER_VOICES, SR, add_noise, concat, pink, silence, telephone, tts, vad_flags, write_wav  # noqa: E402
from common.paths import MODELS, OUT  # noqa: E402
from common.report import Report, table  # noqa: E402
from common.stt import transcribe  # noqa: E402
from ex2_turn_taking.endpointing import (barge_in, is_backchannel, looks_incomplete, model_endpoint,  # noqa: E402
                                         silence_endpoint)

# (id, segments): a string is speech, a number is a pause in ms *inside* the turn
TURNS = [
    ("acct-pause", ["My account number is", 900, "four seven one, two nine, eight three."]),
    ("because-pause", ["I'm calling because", 700, "my power went off about an hour ago."]),
    ("but-pause", ["I'd like a payment plan, but", 800, "only if it's under fifty pounds a month."]),
    ("postcode-pause", ["The postcode is L S one", 600, "four A B."]),
    ("um-pause", ["Um", 1000, "I think my last bill is wrong."]),
    ("and-pause", ["I moved house last month, and", 700, "I need to update my address."]),
    ("in-pause", ["Can you check if there's an outage in", 900, "Leeds city centre?"]),
    ("date-pause", ["My date of birth is the", 700, "fourteenth of March."]),
    ("power-out", ["Hi, my power is out."]),
    ("yes", ["Yes, that's right."]),
    ("person", ["I want to speak to a person."]),
    ("bye", ["No, that's everything, thanks."]),
    ("balance", ["Can you tell me my balance?"]),
    ("postcode", ["My postcode is L S one four A B."]),
    ("started", ["It started this morning."]),
    ("thanks", ["Okay, thank you."]),
]
LEAD_MS, TAIL_MS = 300, 2500
SILENCES = [200, 400, 600, 800, 1200]

AGENT_LINE = ("Thanks, I can see your account. Your balance is forty two pounds and ten pence, and your next bill is due "
              "on the fourteenth of January. Is there anything else I can help with today?")
INTERRUPTS = ["Sorry, that's the wrong account.", "No, wait, I need a person.", "Hang on, it's flat two, not four.",
              "Stop, that's not what I asked."]
BACKCH = ["Mm-hm.", "Yeah.", "Okay.", "Right.", "Uh-huh."]
ONSET_MS = 2000
NOISE_RMS = 0.003     # about -50 dBFS line noise
ECHO_DB = -30         # residual echo after imperfect cancellation


def trim(x: np.ndarray, thr: float = 0.01) -> np.ndarray:
    idx = np.where(np.abs(x) > thr)[0]
    return x[idx[0]:idx[-1] + 1] if len(idx) else x


def build_turn(segs, voice, rng):
    parts, t, pauses, end = [silence(LEAD_MS)], LEAD_MS, [], None
    for s in segs:
        if isinstance(s, (int, float)):
            parts.append(silence(s)); pauses.append((t, t + s)); t += s
        else:
            a = trim(tts(s, voice)); parts.append(a); t += len(a) * 1000 / SR; end = t
    parts.append(silence(TAIL_MS))
    x = telephone(add_noise(concat(*parts), pink(sum(len(p) for p in parts), rng), 30))
    return x, end, pauses


class SmartTurn:
    """Smart Turn v3.2 CPU (8 MB ONNX, Whisper-tiny encoder + classifier). Input: the last 8 s of the turn, 16 kHz."""
    def __init__(self):
        import onnxruntime as ort
        from transformers import WhisperFeatureExtractor
        p = MODELS / "smart-turn" / "smart-turn-v3.2-cpu.onnx"
        if not p.exists():
            raise SystemExit(f"missing {p} - run ./setup_models.sh first")
        so = ort.SessionOptions(); so.inter_op_num_threads = 1; so.intra_op_num_threads = 2
        self.sess = ort.InferenceSession(str(p), sess_options=so)
        self.fe = WhisperFeatureExtractor(chunk_length=8)

    def prob(self, x: np.ndarray) -> float:
        n = 8 * SR
        x = x[-n:] if len(x) > n else np.pad(x, (n - len(x), 0))
        f = self.fe(x, sampling_rate=SR, return_tensors="np", padding="max_length", max_length=n, truncation=True,
                    do_normalize=True).input_features.astype(np.float32)
        return float(self.sess.run(None, {"input_features": f})[0].reshape(-1)[0])


def part_a(rep, rng, save_wavs):
    st_model = SmartTurn()
    rows, raw = [], []
    for voice in CALLER_VOICES:
        for tid, segs in TURNS:
            x, end, pauses = build_turn(segs, voice, rng)
            if save_wavs:
                write_wav(OUT / f"ex2_{voice.split('-')[1]}_{tid}.wav", x)
            flags = vad_flags(x)
            rec = {"voice": voice, "turn": tid, "has_pause": bool(pauses), "speech_end_ms": round(end), "fires": {}}
            for s in SILENCES:
                rec["fires"][f"silence {s} ms"] = (silence_endpoint(flags, s), 0.0)
            probes = []

            def j_smart(t):
                t0 = time.perf_counter(); p = st_model.prob(x[: int(t * SR / 1000)]); c = time.perf_counter() - t0
                probes.append(("smart", t, round(p, 3))); return p > 0.5, c

            def j_text(t):
                txt, c = transcribe(x[int(LEAD_MS * SR / 1000) - 1600: int(t * SR / 1000)], "tiny.en")
                probes.append(("text", t, txt)); return not looks_incomplete(txt), c
            rec["fires"]["Smart Turn v3.2"] = model_endpoint(flags, j_smart, 200, 2000)
            rec["fires"]["transcript rule"] = model_endpoint(flags, j_text, 200, 1500)
            rec["probes"] = probes
            raw.append(rec)
    pol = list(raw[0]["fires"])
    summary = {}
    for p in pol:
        early = lambda r: r["fires"][p][0] is not None and r["fires"][p][0] < r["speech_end_ms"]
        cut = sum(1 for r in raw if r["has_pause"] and early(r))
        cut_c = sum(1 for r in raw if not r["has_pause"] and early(r))
        npause = sum(1 for r in raw if r["has_pause"])
        delays = [r["fires"][p][0] - r["speech_end_ms"] for r in raw if r["fires"][p][0] and r["fires"][p][0] >= r["speech_end_ms"]]
        comp = [r["fires"][p][1] for r in raw if r["fires"][p][1]]
        summary[p] = {"cut_ins": cut, "turns_with_pause": npause, "cut_ins_complete_turns": cut_c, "complete_turns": len(raw) - npause, "median_delay_ms": round(st.median(delays)) if delays else None,
                      "p90_delay_ms": round(sorted(delays)[int(0.9 * (len(delays) - 1))]) if delays else None,
                      "compute_ms_per_turn": round(1000 * st.mean(comp), 1) if comp else 0}
        rows.append([p, f"{cut}/{npause}", f"{cut_c}/{len(raw) - npause}", summary[p]["median_delay_ms"], summary[p]["p90_delay_ms"],
                     summary[p]["compute_ms_per_turn"]])
    rep(f"Part A - endpointing: {len(raw)} turns ({len(CALLER_VOICES)} voices x {len(TURNS)}), phone channel + pink noise 30 dB")
    rep("cut-in = the policy fired inside a hesitation pause (the agent would talk over the caller)")
    rep("delay = ms from the true end of speech to the moment the agent may start (includes model compute)\n")
    rep(table(rows, ["policy", "cut-ins (pause turns)", "cut-ins (complete turns)", "median delay", "p90 delay", "compute ms/turn"]))
    return {"turns": raw, "summary": summary}


def part_b(rep, rng):
    agent = trim(tts(AGENT_LINE, AGENT_VOICE))
    agent_ms = len(agent) * 1000 / SR
    events = [("interrupt", t) for t in INTERRUPTS] + [("backchannel", t) for t in BACKCH] + [("silent", "")]
    policies = [("VAD 60 ms", 60), ("VAD 200 ms", 200), ("VAD 400 ms", 400), ("VAD 200 ms + backchannel filter", "bc")]
    raw = []
    for echo_db in (None, ECHO_DB):
        for kind, text in events:
            for voice in CALLER_VOICES:
                n = len(agent) + SR
                ch = pink(n, rng) * NOISE_RMS                      # the same line noise in every condition
                if text:
                    a = trim(tts(text, voice)); o = int(ONSET_MS * SR / 1000); ch[o:o + len(a)] += a
                if echo_db is not None:
                    ch[:len(agent)] += agent * 10 ** (echo_db / 20)  # what echo cancellation left behind
                ch = telephone(ch)
                flags = vad_flags(ch)
                rec = {"echo_db": echo_db, "kind": kind, "text": text, "voice": voice, "stops": {}}
                for name, ms in policies:
                    if ms == "bc":
                        t = barge_in(flags, 200)
                        if t is None:
                            rec["stops"][name] = None; continue
                        seg = ch[max(0, int((t - 400) * SR / 1000)): int((t + 600) * SR / 1000)]
                        txt, c = transcribe(seg, "tiny.en")
                        rec["stt"] = txt
                        rec["stops"][name] = None if is_backchannel(txt) else t + 600 + int(c * 1000)
                    else:
                        rec["stops"][name] = barge_in(flags, ms)
                raw.append(rec)
    rows, summary = [], {}
    for echo_db in (None, ECHO_DB):
        for name, _ in policies:
            sel = [r for r in raw if r["echo_db"] == echo_db]
            intr = [r for r in sel if r["kind"] == "interrupt"]
            missed = sum(1 for r in intr if r["stops"][name] is None or r["stops"][name] < ONSET_MS)
            lat = [r["stops"][name] - ONSET_MS for r in intr if r["stops"][name] and r["stops"][name] >= ONSET_MS]
            fbc = sum(1 for r in sel if r["kind"] == "backchannel" and r["stops"][name] is not None)
            fsil = sum(1 for r in sel if r["kind"] == "silent" and r["stops"][name] is not None)
            nb = sum(1 for r in sel if r["kind"] == "backchannel"); ns = sum(1 for r in sel if r["kind"] == "silent")
            key = f"{f'echo {ECHO_DB} dB' if echo_db else 'no echo'} | {name}"
            summary[key] = {"missed": missed, "interrupts": len(intr), "median_stop_ms": round(st.median(lat)) if lat else None,
                            "false_stop_backchannel": fbc, "backchannels": nb, "false_stop_silent": fsil, "silent": ns}
            rows.append([key, f"{missed}/{len(intr)}", summary[key]["median_stop_ms"], f"{fbc}/{nb}", f"{fsil}/{ns}"])
    rep(f"\nPart B - barge-in while the agent talks ({agent_ms / 1000:.1f} s line); caller event at {ONSET_MS} ms")
    rep("missed = interruption not detected (or 'stopped' before the caller spoke = echo); stop = ms of agent talk-over\n")
    rep(table(rows, ["condition | policy", "missed", "median stop ms", "false stop: backchannel", "false stop: silent"]))
    return {"agent_line_ms": round(agent_ms), "events": raw, "summary": summary}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--save", action="store_true", help="write results/ex2_turn_taking_<date>.json and _output.txt")
    ap.add_argument("--wavs", action="store_true", help="also write the turns as out/ex2_*.wav to listen to")
    a = ap.parse_args()
    rep = Report("ex2_turn_taking")
    rng = np.random.default_rng(7)
    t0 = time.time()
    A = part_a(rep, rng, a.wavs)
    B = part_b(rep, rng)
    rep(f"\n(run time {time.time() - t0:.0f} s; synthetic piper voices, not real callers)")
    if a.save:
        rep.save({"part_a": A, "part_b": B})


if __name__ == "__main__":
    main()
