"""Offline unit tests (no key, no network). The S3 test starts moto only and skips itself if moto_server is missing."""
import shutil
import sys
from datetime import date
from pathlib import Path

import pytest
import yaml

from common.paths import SAMPLE
from ex1_lockin_map import lockin_map as lm
from ex3_llm_exit.llm_exit import parse, score
from ex4_exit_plan import check_plan as cp
from ex4_exit_plan import sov_score as ss


# ---- ex1 ----------------------------------------------------------------------------------------------------------
def test_lockin_map_counts_and_scenario():
    rows = lm.classify(lm.load_resources(SAMPLE / "terraform"))
    code = lm.scan_code(SAMPLE / "app")
    s = lm.summarize(rows, code)
    assert s["resources"] == 31 and s["sdk_clients"] == 9
    assert s["tiers"] == {"T0": 5, "T1": 6, "T2": 11, "T3": 9}
    assert s["decouple_first"][0].startswith("aws_kms_key.data")          # referenced by the DB and the IAM policy
    assert len(code["hardcoded_provider_ids"]) == 4
    assert any("endpoint comes from config" in h for h in code["portable_hints"])
    after = lm.apply_scenario(rows, code, yaml.safe_load((Path(lm.__file__).parent / "scenario_decouple.yaml").read_text()))
    assert after["openness_pct"] > s["openness_pct"] and after["effort_points"] < s["effort_points"]


def test_unknown_resource_is_flagged(tmp_path):
    (tmp_path / "x.tf").write_text('resource "aws_glue_job" "etl" {\n  name = "etl"\n}\n')
    rows = lm.classify(lm.load_resources(tmp_path))
    assert rows[0]["tier"] == "T2" and "NOT IN CATALOG" in rows[0]["exit"]


# ---- ex3 ----------------------------------------------------------------------------------------------------------
def test_parse_strict_lenient_invalid():
    assert parse('{"a": 1}') == ({"a": 1}, "strict")
    assert parse('```json\n{"a": 1}\n```')[1] == "lenient"
    assert parse("no json here") == (None, "invalid")


def test_score_off_list_and_bool_strings():
    t = {"category": "lost", "priority": "high", "language": "en", "personal_data": True}
    s = score({"category": "Lost", "priority": "urgent", "language": "en", "personal_data": "true"}, t)
    assert s["category"] and not s["priority"] and s["priority_off_list"] and s["personal_data"]


# ---- ex4 ----------------------------------------------------------------------------------------------------------
def test_data_act_clock_and_charges():
    c = cp.clock(date(2026, 12, 1), {"notice_period_days": 60, "transitional_period_days": 30, "retrieval_period_days": 30})
    assert c["switching_starts"] == date(2027, 1, 30)
    assert c["transitional_ends"] == date(2027, 3, 1)
    assert c["retrieval_ends_earliest"] == date(2027, 3, 31)
    assert c["alternative_transitional_max_end"] == date(2027, 8, 30)
    assert c["switching_charges"].startswith("none")
    early = cp.clock(date(2026, 10, 1), {"notice_period_days": 30})
    assert early["switching_charges"].startswith("reduced")
    too_long = cp.clock(date(2026, 12, 1), {"notice_period_days": 90})
    assert "exceeds the 2-month maximum" in too_long["note"]


def test_working_days_skip_weekends():
    assert cp.add_working_days(date(2026, 11, 27), 1) == date(2026, 11, 30)    # Friday + 1 working day = Monday


def test_completeness_flags_missing_and_stale():
    p = yaml.safe_load((Path(cp.__file__).parent / "exit_plan.yaml").read_text())
    p["scenarios"].remove("unexpected_contract_termination")
    p["last_tested"] = date(2025, 1, 1)
    rows = {n: ok for n, ok, _ in cp.completeness(p, date(2026, 11, 30))}
    assert rows["scenario: unexpected_contract_termination"] is False
    assert rows["tested within 12 months"] is False
    assert rows["alternative solution identified"] is True


def test_sovereignty_score_formula_and_gate():
    full = {k: 4 for k in ss.WEIGHTS}
    r = ss.evaluate({"seal": full, "score": full}, {k: 2 for k in ss.WEIGHTS})
    assert r["sovereignty_score"] == 100.0 and r["seal_gate"]
    half = {k: 2 for k in ss.WEIGHTS}
    low = dict(full, **{"SOV-1": 1})
    r = ss.evaluate({"seal": low, "score": half}, {k: 2 for k in ss.WEIGHTS})
    assert r["sovereignty_score"] == 50.0 and not r["seal_gate"] and r["failed_objectives"] == ["SOV-1"]


# ---- ex2 (needs moto_server; starts it on a free port) -------------------------------------------------------------
def test_s3_probe_against_moto():
    exe = shutil.which("moto_server") or str(Path(sys.executable).parent / "moto_server")
    if not Path(exe).exists():
        pytest.skip("moto_server not installed")
    from ex2_s3_exit import s3_exit, stores
    stores.LAB.mkdir(parents=True, exist_ok=True)
    s = stores.start_moto(port=5099)
    try:
        c = stores.client(s)
        c.create_bucket(Bucket="tst1")
        assert s3_exit.p_conditional_write(c, "tst1")[0] == "ok"
        c.create_bucket(Bucket="tst2")
        assert s3_exit.p_versioning(c, "tst2")[0] == "ok"
        seed = s3_exit.seed_source(c, "mig", 12)
        assert seed["objects"] == 12 and seed["old_versions"] == 2
    finally:
        stores.stop_all([s])
