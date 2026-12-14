"""Lab 5b - What does a minute cost? Per-minute cost of a voice agent for several stacks (list prices in prices.yaml),
the speech-to-speech token effect (context re-read on every turn), and cost per *resolved* contact once you add the
humans who take the escalations. All prices are list prices read on 2026-12-07; all "assumption" values are ours.

    python ex5_evals_cost/cost_model.py --save
    python ex5_evals_cost/cost_model.py --containment 0.3,0.5,0.7 --human-cost 0.5,0.75,1.0
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import RESULTS  # noqa: E402
from common.report import Report, table  # noqa: E402

P = yaml.safe_load((Path(__file__).parent / "prices.yaml").read_text())


def realtime_call_cost(model: str, call_min: float, cached: bool, system_text_tokens: int = 1500) -> float:
    """Speech-to-speech session cost. Each agent response re-reads the whole conversation so far (audio tokens of both
    sides + instructions/tools as text). With caching, everything but the newest caller audio is billed at the cached
    rate. Our approximation of the documented token accounting, not a vendor calculator."""
    pr, tok = P[model], P["openai_audio_tokens_per_s"]
    turns = max(1, int(call_min * 60 / P["turn_every_s"]["value"]))
    user_s = call_min * 60 * P["talk_share"]["caller"] / turns
    agent_s = call_min * 60 * P["talk_share"]["agent"] / turns
    hist, cost = 0.0, 0.0
    for _ in range(turns):
        new_in = user_s * tok["user"]
        if cached:
            cost += (hist * pr["audio_cached_per_m"] + new_in * pr["audio_in_per_m"] + system_text_tokens * pr["audio_cached_per_m"]) / 1e6
        else:
            cost += ((hist + new_in) * pr["audio_in_per_m"] + system_text_tokens * pr["text_in_per_m"]) / 1e6
        out = agent_s * tok["assistant"]
        cost += out * pr["audio_out_per_m"] / 1e6
        hist += new_in + out
    return cost


def lab4_tokens_per_call() -> tuple[float, float] | None:
    fs = sorted(RESULTS.glob("ex4_resolve_handoff_*.json"))
    if not fs:
        return None
    s = json.loads(fs[-1].read_text())["summary"]
    v = [x for k, x in s.items() if k.startswith("openrouter") and x["prompt_tokens"]]
    if not v:
        return None
    n = sum(x["n"] for x in v)
    return sum(x["prompt_tokens"] for x in v) / n, sum(x["completion_tokens"] for x in v) / n


def stacks(call_min: float, tokens) -> dict:
    tel = P["telephony_inbound_min"]["usd"]
    agent_min = P["talk_share"]["agent"]
    tts_chars = P["tts_chars_per_agent_min"]["value"] * agent_min
    llm_min = (tokens[0] * P["text_llm_per_m"]["in"] + tokens[1] * P["text_llm_per_m"]["out"]) / 1e6 / call_min if tokens else 0.03
    out = {
        "self-built cascade (Deepgram STT + text LLM + Aura-2 TTS)": P["deepgram_nova3_stream_min"]["usd"] + llm_min
        + tts_chars / 1000 * P["deepgram_aura2_per_1k_chars"]["usd"] + tel,
        "Twilio ConversationRelay + text LLM": P["twilio_conversation_relay_min"]["usd"] + llm_min + tel,
        "Deepgram Voice Agent API (Standard)": P["deepgram_voice_agent_min"]["usd"] + tel,
        "Retell (infra + platform voice + GPT 5.4 mini)": P["retell_infra_min"]["usd"] + P["retell_tts_min"]["usd"] + P["retell_llm_min"]["usd"] + tel,
        "Vapi (hosting + models at cost)": P["vapi_hosting_min"]["usd"] + P["vapi_models_min"]["usd"] + tel,
        "ElevenLabs Agents (+ text LLM)": P["elevenlabs_agents_min"]["usd"] + llm_min + tel,
        "Amazon Connect voice (Nova Sonic incl.)": P["amazon_connect_voice_min"]["usd"] + tel,
        "OpenAI gpt-realtime-2.1, no cache": realtime_call_cost("openai_realtime_2_1", call_min, False) / call_min + tel,
        "OpenAI gpt-realtime-2.1, cached history": realtime_call_cost("openai_realtime_2_1", call_min, True) / call_min + tel,
        "OpenAI gpt-realtime-2.1-mini, cached history": realtime_call_cost("openai_realtime_2_1_mini", call_min, True) / call_min + tel,
    }
    return {k: round(v, 4) for k, v in out.items()}, round(llm_min, 4)


def per_resolution(ai_min_cost: float, call_min: float, containment: float, human_min: float, aht: float) -> float:
    """Expected cost per contact: every call starts with the AI; (1 - containment) also need a human for the full AHT."""
    return ai_min_cost * call_min + (1 - containment) * human_min * aht


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--containment", default="0.3,0.5,0.7")
    ap.add_argument("--human-cost", default=str(P["human_agent_cost_min"]["usd"]))
    ap.add_argument("--save", action="store_true")
    a = ap.parse_args()
    rep = Report("ex5_cost_model")
    cm, aht = P["call_min"]["value"], P["human_aht_min"]["value"]
    tok = lab4_tokens_per_call()
    st_, llm_min = stacks(cm, tok)
    rep(f"Per-minute cost of a {cm:.0f}-minute AI call (list prices read 2026-12-07 + inbound telephony "
        f"${P['telephony_inbound_min']['usd']}/min; assumptions in prices.yaml)")
    if tok:
        rep(f"text-LLM share uses lab 4's measured tokens per call: {tok[0]:.0f} prompt + {tok[1]:.0f} completion "
            f"-> ${llm_min:.4f}/min at ${P['text_llm_per_m']['in']}/${P['text_llm_per_m']['out']} per 1M\n")
    rows = [[k, f"{v:.3f}", f"{v * cm:.2f}"] for k, v in sorted(st_.items(), key=lambda kv: kv[1])]
    rep(table(rows, ["stack", "$/min", f"$/call ({cm:.0f} min)"]))
    rep("\nSpeech-to-speech, model only (no telephony): cost per minute grows with call length (each answer re-reads the conversation)")
    grow = []
    for m in (1, 2, 4, 8, 12):
        grow.append([f"{m} min call", f"{realtime_call_cost('openai_realtime_2_1', m, False) / m:.3f}",
                     f"{realtime_call_cost('openai_realtime_2_1', m, True) / m:.3f}",
                     f"{realtime_call_cost('openai_realtime_2_1_mini', m, True) / m:.3f}"])
    rep(table(grow, ["call length", "realtime-2.1 no cache $/min", "realtime-2.1 cached $/min", "2.1-mini cached $/min"]))
    hum = [float(x) for x in a.human_cost.split(",")]
    cont = [float(x) for x in a.containment.split(",")]
    rep(f"\nCost per contact incl. escalations (AI call {cm:.0f} min; escalated calls also take a human AHT of {aht:.0f} min)")
    pick = ["self-built cascade (Deepgram STT + text LLM + Aura-2 TTS)", "ElevenLabs Agents (+ text LLM)",
            "OpenAI gpt-realtime-2.1, cached history"]
    res, rr = {}, []
    for h in hum:
        for c in cont:
            row = [f"human ${h}/min | containment {int(c * 100)}%", f"{h * aht:.2f}"]
            for k in pick:
                v = per_resolution(st_[k], cm, c, h, aht); row.append(f"{v:.2f}")
                res[f"{h}|{c}|{k}"] = round(v, 3)
            rr.append(row)
    rep(table(rr, ["scenario", "human only $", "self-built $", "ElevenLabs $", "realtime cached $"]))
    rep("\nBreak-even containment (AI cheaper than human-only when containment is above this):")
    be = []
    for h in hum:
        for k in pick:
            x = st_[k] * cm / (h * aht)
            be.append([f"human ${h}/min | {k[:40]}", f"{100 * x:.0f}%"])
    rep(table(be, ["case", "break-even containment"]))
    rep("\nGartner forecasts GenAI cost per resolution above $3 by 2030 (forecast, not a measurement).")
    if a.save:
        rep.save({"stacks_usd_per_min": st_, "llm_usd_per_min": llm_min, "lab4_tokens_per_call": tok, "per_contact": res, "prices": P})


if __name__ == "__main__":
    main()
