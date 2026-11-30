"""Lab 4b - score candidate providers the way the European Commission's Cloud Sovereignty Framework (v1.2.1, Oct 2025) does.

    python ex4_exit_plan/sov_score.py [--candidates ex4_exit_plan/candidates.yaml]

Two complementary results, as in the framework:
- SEAL gate: each Sovereignty Objective (SOV-1..SOV-8) must reach your minimum SEAL level, else the candidate is out;
- Sovereignty Score = sum over objectives of score/max_score x weight (weights from section 5 of the framework).
The candidates in candidates.yaml are fictional. The point of the lab is the mechanics: which objectives decide, and how a
weighted score can hide a failed gate."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import RESULTS, WORKSHOP  # noqa: E402

WEIGHTS = {"SOV-1": 15, "SOV-2": 10, "SOV-3": 10, "SOV-4": 15, "SOV-5": 20, "SOV-6": 15, "SOV-7": 10, "SOV-8": 5}  # % (framework section 5)
NAMES = {"SOV-1": "Strategic", "SOV-2": "Legal & jurisdictional", "SOV-3": "Data & AI", "SOV-4": "Operational",
         "SOV-5": "Supply chain", "SOV-6": "Technology", "SOV-7": "Security & compliance", "SOV-8": "Environmental"}
MAX_SCORE = 4


def evaluate(c: dict, minimum: dict) -> dict:
    fails = [k for k, need in minimum.items() if c["seal"].get(k, 0) < need]
    score = sum(c["score"][k] / MAX_SCORE * w for k, w in WEIGHTS.items())
    return {"seal_gate": not fails, "failed_objectives": fails, "sovereignty_score": round(score, 1),
            "lowest_seal": min(c["seal"].values())}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--candidates", default=str(Path(__file__).parent / "candidates.yaml"))
    a = ap.parse_args(argv)
    d = yaml.safe_load(Path(a.candidates).read_text())
    assert sum(WEIGHTS.values()) == 100
    res = {n: evaluate(c, d["minimum_seal"]) for n, c in d["candidates"].items()}
    print("Minimum SEAL profile: " + ", ".join(f"{k} {NAMES[k]} >= {v}" for k, v in d["minimum_seal"].items()))
    print(f"\n{'candidate':70} {'score':>6}  gate")
    for n, r in sorted(res.items(), key=lambda kv: (-kv[1]["seal_gate"], -kv[1]["sovereignty_score"])):
        gate = "pass" if r["seal_gate"] else "FAIL: " + ", ".join(f"{k} {NAMES[k]}" for k in r["failed_objectives"])
        print(f"{n[:70]:70} {r['sovereignty_score']:>5}%  {gate}")
    print("\nWeights: " + ", ".join(f"{k} {w}%" for k, w in WEIGHTS.items()) + " (supply chain weighs most)")
    out = RESULTS / f"ex4_sov_score_{date.today().isoformat()}.json"
    out.write_text(json.dumps(res, indent=1))
    print(f"wrote {out.relative_to(WORKSHOP)}")
    return res


if __name__ == "__main__":
    main()
