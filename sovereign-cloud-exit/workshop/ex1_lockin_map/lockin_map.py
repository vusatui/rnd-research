"""Lab 1 - lock-in map: read the Terraform and the app code of the fictional "parcelhub", classify every resource and every SDK
client by how hard it is to leave, and list what to decouple first. Offline, deterministic, no cloud account needed.

    python ex1_lockin_map/lockin_map.py [--tf sample_infra/terraform] [--app sample_infra/app]

Tiers and points come from catalog.yaml (our heuristic, see the comment at its top). The output is a ranking for discussion,
not an effort estimate."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import hcl2
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import RESULTS, SAMPLE, WORKSHOP  # noqa: E402

POINTS = {"T0": 1, "T1": 2, "T2": 5, "T3": 8}
CATALOG = yaml.safe_load((Path(__file__).parent / "catalog.yaml").read_text())
REF = re.compile(r"(?<![\w.:\"-])(aws_[a-z0-9_]+)\.([a-z0-9_-]+)\.")  # aws_x.name.attr inside expressions
HARDCODED = re.compile(r"arn:aws:[a-z0-9-]+:|\.amazonaws\.com|eu-central-1_[A-Za-z0-9]+")


def load_resources(tf_dir: Path) -> list[dict]:
    """[{type, name, file, refs:set[(type,name)]}] for every `resource` block."""
    out = []
    for f in sorted(tf_dir.glob("*.tf")):
        doc = hcl2.loads(f.read_text())
        for block in doc.get("resource", []):
            for rtype, named in block.items():
                for name, body in named.items():
                    rtype_c, name_c = rtype.strip('"'), name.strip('"')
                    refs = {(t, n) for t, n in REF.findall(json.dumps(body))}
                    out.append({"type": rtype_c, "name": name_c, "file": f.name, "refs": refs})
    return out


def classify(resources: list[dict]) -> list[dict]:
    rows = []
    incoming = Counter()
    for r in resources:
        for ref in r["refs"]:
            incoming[ref] += 1
    for r in resources:
        c = CATALOG.get(r["type"])
        if c is None:
            c = {"tier": "T2", "category": "unknown", "exit": "NOT IN CATALOG - classify by hand (counted as T2)"}
        rows.append({"resource": f'{r["type"]}.{r["name"]}', "file": r["file"], "tier": c["tier"], "points": POINTS[c["tier"]],
                     "category": c.get("category", ""), "data": bool(c.get("data")), "exit": c["exit"],
                     "depends_on": sorted(f"{t}.{n}" for t, n in r["refs"]),
                     "referenced_by": incoming[(r["type"], r["name"])]})
    return rows


def scan_code(app_dir: Path) -> dict:
    clients, hard, portable = [], [], []
    for f in sorted(app_dir.glob("*.py")):
        text = f.read_text()
        for m in re.finditer(r'boto3\.client\(\s*"([a-z0-9-]+)"([^\n]*)', text):
            svc, args = m.group(1), m.group(2)
            c = CATALOG["sdk"].get(svc, {"tier": "T2", "exit": "not in catalog"})
            clients.append({"file": f.name, "service": svc, "tier": c["tier"], "points": POINTS[c["tier"]], "exit": c["exit"],
                            "endpoint_from_config": "endpoint_url" in args})
            if "endpoint_url" in args:
                portable.append(f"{f.name}: {svc} endpoint comes from config")
        for i, line in enumerate(text.splitlines(), 1):
            if HARDCODED.search(line):
                hard.append(f"{f.name}:{i}: {line.strip()[:110]}")
    return {"clients": clients, "hardcoded_provider_ids": hard, "portable_hints": portable}


def summarize(rows: list[dict], code: dict) -> dict:
    tiers = Counter(r["tier"] for r in rows)
    pts = sum(r["points"] for r in rows) + sum(c["points"] for c in code["clients"])
    max_pts = 8 * (len(rows) + len(code["clients"]))
    min_pts = 1 * (len(rows) + len(code["clients"]))
    # "openness": 100 % = everything T0, 0 % = everything T3 (linear in points)
    openness = round(100 * (max_pts - pts) / (max_pts - min_pts), 1) if max_pts > min_pts else 100.0
    data_rows = [r["resource"] for r in rows if r["data"]]
    first = sorted([r for r in rows if r["tier"] in ("T3", "T2")], key=lambda r: (-r["points"], -r["referenced_by"], r["resource"]))
    return {"resources": len(rows), "tiers": dict(sorted(tiers.items())), "sdk_clients": len(code["clients"]),
            "sdk_tiers": dict(sorted(Counter(c["tier"] for c in code["clients"]).items())),
            "effort_points": pts, "openness_pct": openness, "data_holding_resources": data_rows,
            "hardcoded_provider_ids": len(code["hardcoded_provider_ids"]),
            "decouple_first": [f'{r["resource"]} ({r["tier"]}, referenced by {r["referenced_by"]})' for r in first[:8]]}


def apply_scenario(rows: list[dict], code: dict, sc: dict) -> dict:
    """Summary after hypothetical tier overrides (rows/code are not modified)."""
    r2 = [dict(r, tier=sc.get("resources", {}).get(r["resource"].split(".")[0], r["tier"])) for r in rows]
    for r in r2:
        r["points"] = POINTS[r["tier"]]
    c2 = {**code, "clients": [dict(c, tier=sc.get("sdk", {}).get(c["service"], c["tier"])) for c in code["clients"]]}
    for c in c2["clients"]:
        c["points"] = POINTS[c["tier"]]
    return summarize(r2, c2)


def render(rows, code, s) -> str:
    L = [f"Lock-in map of {SAMPLE.name} - {s['resources']} Terraform resources, {s['sdk_clients']} SDK clients in app code", ""]
    L.append(f"{'tier':4}  {'pts':>3}  {'resource':52} exit path")
    for r in sorted(rows, key=lambda r: (r["tier"], r["resource"])):
        L.append(f"{r['tier']:4}  {r['points']:>3}  {r['resource'][:52]:52} {r['exit'][:95]}")
    L += ["", "App code (boto3 clients):"]
    for c in code["clients"]:
        flag = "  [endpoint from config]" if c["endpoint_from_config"] else ""
        L.append(f"  {c['tier']}  {c['file']:14} {c['service']:16}{flag}")
    L += ["", f"Hard-coded provider identifiers in code: {len(code['hardcoded_provider_ids'])}"]
    L += [f"  {h}" for h in code["hardcoded_provider_ids"]]
    L += ["", f"Tiers (Terraform): {s['tiers']}   tiers (SDK): {s['sdk_tiers']}",
          f"Effort points: {s['effort_points']}   openness: {s['openness_pct']} % (100 = all T0, 0 = all T3)",
          f"Resources holding customer data: {len(s['data_holding_resources'])} -> {', '.join(s['data_holding_resources'])}",
          "", "Decouple first (highest tier, most referenced):"]
    L += [f"  {i}. {x}" for i, x in enumerate(s["decouple_first"], 1)]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tf", default=str(SAMPLE / "terraform"))
    ap.add_argument("--app", default=str(SAMPLE / "app"))
    ap.add_argument("--scenario", default=str(Path(__file__).parent / "scenario_decouple.yaml"),
                    help="YAML with tier overrides for a 'what if we refactor first' comparison ('' to skip)")
    a = ap.parse_args(argv)
    rows = classify(load_resources(Path(a.tf)))
    code = scan_code(Path(a.app))
    s = summarize(rows, code)
    print(render(rows, code, s))
    after = None
    if a.scenario:
        after = apply_scenario(rows, code, yaml.safe_load(Path(a.scenario).read_text()))
        print(f"\nScenario {Path(a.scenario).name} (hypothetical refactors before exit): effort points {s['effort_points']} -> "
              f"{after['effort_points']}, openness {s['openness_pct']} % -> {after['openness_pct']} %, "
              f"T3 resources {s['tiers'].get('T3', 0)} -> {after['tiers'].get('T3', 0)}")
    out = RESULTS / f"ex1_lockin_{date.today().isoformat()}.json"
    out.write_text(json.dumps({"summary": s, "scenario_after": after, "resources": rows, "code": code}, indent=1, default=list))
    print(f"\nwrote {out.relative_to(WORKSHOP)}")
    return s


if __name__ == "__main__":
    main()
