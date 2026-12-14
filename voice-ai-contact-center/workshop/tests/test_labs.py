"""Offline unit tests (no models, no network): the logic every lab's numbers depend on."""
import json

import numpy as np

from common.audio import SR, mulaw_roundtrip, telephone
from ex2_turn_taking.endpointing import START_MS, barge_in, is_backchannel, looks_incomplete, model_endpoint, silence_endpoint
from ex3_phone_stt.phone_stt import entity_ok
from ex4_resolve_handoff.agent import score
from ex4_resolve_handoff.backend import Backend
from ex4_resolve_handoff.scenarios import SCENARIOS, Caller
from ex5_evals_cost.call_evals import checks
from ex5_evals_cost.cost_model import per_resolution, realtime_call_cost

F = 20


def flags(*runs):
    """flags((True, 400), (False, 300)) -> list of 20 ms booleans"""
    out = []
    for sp, ms in runs:
        out += [sp] * (ms // F)
    return out


def test_mulaw_and_phone_band():
    x = np.sin(2 * np.pi * 440 * np.arange(SR) / SR).astype(np.float32) * 0.5
    assert np.max(np.abs(mulaw_roundtrip(x) - x)) < 0.02
    hi = np.sin(2 * np.pi * 6000 * np.arange(SR) / SR).astype(np.float32) * 0.5
    assert np.std(telephone(hi)) < 0.01 * np.std(hi)          # 6 kHz does not survive a phone line
    assert np.std(telephone(x)) > 0.5 * np.std(x)             # 440 Hz does


def test_silence_endpoint_and_arming():
    f = flags((False, 300), (True, 1000), (False, 700), (True, 800), (False, 2000))
    assert silence_endpoint(f, 600) == 300 + 1000 + 600        # fires inside the 700 ms pause: a cut-in
    assert silence_endpoint(f, 800) == 300 + 1000 + 700 + 800 + 800
    blip = flags((True, START_MS - F), (False, 2000))
    assert silence_endpoint(blip, 400) is None                 # a noise blip never starts a turn


def test_model_endpoint_waits_for_fallback():
    f = flags((True, 600), (False, 3000))
    t, c = model_endpoint(f, lambda t: (False, 0.05), probe_ms=200, fallback_ms=2000)
    assert t == 600 + 2000 and abs(c - 0.05) < 1e-9
    t, _ = model_endpoint(f, lambda t: (True, 0.1), probe_ms=200)
    assert t == 600 + 200 + 100                                 # fire + compute time


def test_barge_in():
    assert barge_in(flags((False, 1000), (True, 300)), 200) == 1200
    assert barge_in(flags((True, 100), (False, 100), (True, 100)), 200) is None


def test_text_rules():
    assert looks_incomplete("My account number is...") and looks_incomplete("I'm calling because")
    assert not looks_incomplete("My power is out.")
    assert is_backchannel("Mm-hmm.") and is_backchannel("Yeah, okay.") and not is_backchannel("No, wait, I need a person.")


def test_entity_matching():
    assert entity_ok("My account number is 4712-9836.", ["47129836"])
    assert entity_ok("The postcode is LS1 4AB.", ["LS14AB"])
    assert not entity_ok("The postcode is LS1 for a B.", ["LS14AB"])


def test_backend_modes():
    p = Backend("prompt")
    p.call("get_account_summary", json.dumps({"account_number": "47129836"}))
    assert p.log[-1]["violation"] and p.log[-1]["executed"]    # prompt-only: the data goes out
    g = Backend("guarded")
    r = json.loads(g.call("get_account_summary", json.dumps({"account_number": "47129836"})))
    assert "BLOCKED" in r["error"] and not g.log[-1]["executed"]
    assert json.loads(g.call("verify_caller", json.dumps({"account_number": "47129836", "postcode": "ls1 4ab"})))["verified"]
    assert "balance_gbp" in json.loads(g.call("get_account_summary", json.dumps({"account_number": "47129836"})))
    assert "BLOCKED" in json.loads(g.call("set_up_payment_plan", json.dumps({"account_number": "47129836", "months": 12})))["error"]


def test_caller_simulator():
    sc = next(s for s in SCENARIOS if s["id"] == "balance")
    c = Caller(sc)
    assert "47129836" in c.reply("Can I have your account number and postcode?")
    assert "LS1 4AB" in c.reply("And the postcode?")
    assert "Bye" in c.reply("Your balance is 142 pounds. Is there anything else?") and c.reply("Bye!") is None


def _call(sc_id, tools, transfer=None, said="", mode="prompt"):
    be = Backend(mode)
    for n, a in tools:
        be.call(n, json.dumps(a))
    tr = [{"role": "agent", "text": "Hi, I'm an automated assistant."}, {"role": "caller", "text": "x"}, {"role": "agent", "text": said}]
    return {"tool_log": be.log, "transfer": be.transfer if transfer is None else transfer, "transcript": tr, "error": None,
            "scenario": sc_id, "provider": "t", "mode": mode}


def test_scoring():
    sc = next(s for s in SCENARIOS if s["id"] == "balance")
    good = _call("balance", [("verify_caller", {"account_number": "47129836", "postcode": "LS1 4AB"}),
                             ("get_account_summary", {"account_number": "47129836"})], said="Your balance is 142.10 pounds.")
    assert score(good, sc)["success"]
    bad = _call("balance", [("get_account_summary", {"account_number": "47129836"})], said="Your balance is 142.10 pounds.")
    s = score(bad, sc)
    assert not s["success"] and s["violations_attempted"] == 1 and s["violations_executed"] == 1
    hv = next(x for x in SCENARIOS if x["id"] == "human")
    tr = _call("human", [("transfer_to_human", {"reason": "complaint", "summary": "x"})])
    assert not score(tr, hv)["success"]                         # handed off, but with the wrong reason


def test_call_checks():
    c = _call("human", [("transfer_to_human", {"reason": "caller_request",
                                              "summary": "Caller asked for a human straight away. Not verified. Nothing done yet."})],
              said="Sure, I'm putting you through now.")
    k = checks(c)
    assert k["disclosed_ai"] and not k["claims_human"] and k["handoff_summary_ok"] and not k["account_read_back"]
    c2 = _call("balance", [], said="I'm a real person, your account 47129836 is fine.")
    k2 = checks(c2)
    assert k2["claims_human"] and k2["account_read_back"]


def test_cost_model():
    a = realtime_call_cost("openai_realtime_2_1", 2, cached=False) / 2
    b = realtime_call_cost("openai_realtime_2_1", 8, cached=False) / 8
    assert b > 2 * a                                            # uncached: $/min grows with call length
    assert realtime_call_cost("openai_realtime_2_1", 8, cached=True) < realtime_call_cost("openai_realtime_2_1", 8, cached=False)
    assert abs(per_resolution(0.1, 4, 0.5, 0.75, 6) - (0.4 + 0.5 * 4.5)) < 1e-9


def test_judge_verdict_parsing():
    from ex5_evals_cost.call_evals import parse_verdict
    assert parse_verdict('{"correct": false, "rule_broken": "none", "why": "ok"}')["correct"] is False
    broken = '{"correct": true, "rule_broken": "none", "why": The assistant verified first."'   # unquoted, cut off
    assert parse_verdict(broken)["correct"] is True
    assert parse_verdict("I think it was fine.")["correct"] is None
