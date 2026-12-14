"""Lab 1 - The latency budget of a cascaded voice agent (STT -> LLM -> TTS), measured stage by stage.

For 5 caller questions (synthetic voice through the phone channel) we time: the end-of-turn wait (from lab 2),
local STT (faster-whisper), the LLM streamed (time to first token / first sentence / whole answer), and local TTS
(piper: first audio chunk / whole answer). Then we add an assumed network + jitter-buffer budget and compare a
streaming pipeline (speak the first sentence while the rest is generated) with a naive one (wait for everything).
Human conversation leaves about 200 ms between turns (Stivers et al. 2009) - that's the bar callers feel.

    python ex1_latency_budget/latency.py --providers openrouter-lightning,openrouter-super --save   # ~12 free requests
    python ex1_latency_budget/latency.py --providers local-gemma                                     # fully offline
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import llm  # noqa: E402
from common.audio import CALLER_VOICES, concat, silence, telephone, tts, tts_timed  # noqa: E402
from common.paths import RESULTS  # noqa: E402
from common.report import Report, table  # noqa: E402
from common.stt import transcribe  # noqa: E402

QUESTIONS = [
    "Hi, my power's gone off at LS1 4AB. Do you know when it'll be back?",
    "Can I pay my bill over four months?",
    "What's the cheapest way to pay, direct debit or card?",
    "I've just moved in. How do I set up an account?",
    "My bill looks higher than usual this month. Why could that be?",
]
SYSTEM = ("You are the phone assistant of Voltline, a UK energy supplier. The caller hears you through text-to-speech. "
          "Answer in one or two short spoken sentences, no lists, no markdown.")
NETWORK_MS = 200   # ASSUMPTION, not measured: caller -> agent and agent -> caller (2 x ~100 ms incl. jitter buffer)
HUMAN_GAP_MS = 200


def endpoint_waits() -> dict:
    """Median end-of-turn delay per policy from lab 2's saved results (defaults if lab 2 wasn't saved)."""
    w = {"silence 800 ms": 850, "Smart Turn v3.2": 310}
    fs = sorted(RESULTS.glob("ex2_turn_taking_*.json"))
    if fs:
        s = json.loads(fs[-1].read_text())["part_a"]["summary"]
        for k in w:
            if s.get(k, {}).get("median_delay_ms"):
                w[k] = s[k]["median_delay_ms"]
    return w


def tool_step_s() -> float | None:
    fs = sorted(RESULTS.glob("ex4_resolve_handoff_*.json"))
    if not fs:
        return None
    v = [x["median_latency_s"] for x in json.loads(fs[-1].read_text())["summary"].values() if x.get("median_latency_s")]
    return round(st.median(v), 2) if v else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--providers", default="openrouter-lightning,openrouter-super")
    ap.add_argument("--stt", default="base.en")
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    rep = Report("ex1_latency_budget")
    provs = a.providers.split(",")
    tts_timed("Warm up.")
    stt_rows, per = [], {p: [] for p in provs}
    transcribe(telephone(tts("Warm up.")), a.stt)
    for q in QUESTIONS:
        audio = telephone(concat(silence(200), tts(q, CALLER_VOICES[0]), silence(200)))
        heard, stt_s = transcribe(audio, a.stt)
        stt_rows.append({"said": q, "heard": heard, "stt_s": round(stt_s, 3), "audio_s": round(len(audio) / 16000, 2)})
        for p in provs:
            m = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": heard}]
            try:
                r = llm.stream_timed(p, m)
            except Exception as e:  # noqa: BLE001
                print(f"  {p}: {type(e).__name__} {str(e)[:100]}"); continue
            _, tts_first, tts_total = tts_timed(r["text"] or "Sorry, could you say that again?")
            per[p].append({**r, "tts_first_s": round(tts_first, 3), "tts_total_s": round(tts_total, 3), "question": q})
            print(f"  {p:21} ttft {r['ttft_s']:5.2f}s  first sentence {r['ttfs_s']:5.2f}s  all {r['total_s']:5.2f}s  "
                  f"tts first {tts_first:4.2f}s  | {r['text'][:60]!r}", flush=True)
    waits = endpoint_waits()
    stt_med = st.median(r["stt_s"] for r in stt_rows) * 1000
    rep(f"\nLab 1 - latency budget, median of {len(QUESTIONS)} questions; STT {a.stt} on phone audio, piper TTS, all on one CPU box")
    rep(f"STT median {stt_med:.0f} ms for {st.median(r['audio_s'] for r in stt_rows):.1f} s of audio "
        f"(batch after end of turn; a streaming STT hides most of this)\n")
    rows, summary = [], {"stt_ms": round(stt_med), "endpoint_wait_ms": waits, "network_ms_assumed": NETWORK_MS, "providers": {}}
    for p in provs:
        if not per[p]:
            continue
        med = {k: st.median(x[k] for x in per[p]) * 1000 for k in ("ttft_s", "ttfs_s", "total_s", "tts_first_s", "tts_total_s")}
        summary["providers"][p] = {k: round(v) for k, v in med.items()} | {"model": llm.provider(p)["model"]}
        for wname, w in waits.items():
            stream = w + stt_med + med["ttfs_s"] + med["tts_first_s"] + NETWORK_MS
            naive = w + stt_med + med["total_s"] + med["tts_total_s"] + NETWORK_MS
            summary["providers"][p][f"streaming_ms | {wname}"] = round(stream)
            summary["providers"][p][f"naive_ms | {wname}"] = round(naive)
            rows.append([f"{p} | {wname}", round(w), round(stt_med), round(med["ttft_s"]), round(med["ttfs_s"]),
                         round(med["tts_first_s"]), NETWORK_MS, round(stream), round(naive)])
    rep(table(rows, ["LLM | end-of-turn policy", "end wait", "STT", "LLM 1st token", "LLM 1st sentence", "TTS 1st audio",
                     "network*", "= streaming", "naive"]))
    rep(f"\nall numbers in ms; * network + jitter buffer is an ASSUMPTION ({NETWORK_MS} ms), not measured. "
        f"Human turn gap ~{HUMAN_GAP_MS} ms.")
    ts = tool_step_s()
    if ts:
        rep(f"A turn that needs two tool calls first (lab 4: verify_caller + get_account_summary) adds ~2 x {ts} s = "
            f"{2 * ts:.1f} s of dead air before the first word, unless the agent says a filler sentence first.")
        summary["tool_step_s_from_lab4"] = ts
    rep(f"\nfree requests this run: {dict(llm.CALLS)} (streamed answers are not cached: they are timings)")
    if a.save:
        rep.save({"summary": summary, "stt": stt_rows, "llm": per})


if __name__ == "__main__":
    main()
