"""Lab 3 - leave an LLM provider: same task, same code, three providers (two free OpenRouter models + a local open-weight model).

    python ex3_llm_exit/llm_exit.py [--providers openrouter-nemotron,openrouter-ernie,local-ollama] [--variants v1,v2] [--limit 24]

Task: triage 24 parcel-support tickets in 8 languages into JSON {category, priority, language, personal_data}.
v1 = the prompt as it was written for the first provider (short, no label list, no schema).
v2 = the "portable" prompt: closed label lists, definitions, JSON schema via response_format where the provider supports it, temperature 0.
We measure what breaks when only the provider changes: valid JSON, labels outside the allowed set, field accuracy, latency.
Calls: providers x variants x tickets (default 2 remote x 2 x 24 = 96 free requests + 48 local)."""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
import time
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import llm  # noqa: E402
from common.paths import RESULTS, WORKSHOP  # noqa: E402

HERE = Path(__file__).parent
PROVIDERS = yaml.safe_load((HERE / "providers.yaml").read_text())
TICKETS = [json.loads(x) for x in (HERE / "tickets.jsonl").read_text().splitlines() if x.strip()]
LABELS = {"category": ["damaged", "lost", "delayed", "wrong_address", "other"], "priority": ["low", "normal", "high"],
          "language": ["en", "de", "fr", "es", "it", "pl", "nl", "tr"]}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["category", "priority", "language", "personal_data"],
          "properties": {"category": {"type": "string", "enum": LABELS["category"]},
                         "priority": {"type": "string", "enum": LABELS["priority"]},
                         "language": {"type": "string", "enum": LABELS["language"]},
                         "personal_data": {"type": "boolean"}}}

V1 = "Classify this parcel support ticket and return JSON with category, priority, language and personal_data.\n\nTicket: {text}"
V2 = """You triage support tickets for a parcel delivery company.
Return ONLY a JSON object, no prose, no code fences, with exactly these keys:
- "category": one of "damaged" (item or box harmed), "lost" (never arrived / missing / returned without delivery), "delayed" (late, still expected),
  "wrong_address" (delivered to the wrong place), "other" (questions, sales, anything else)
- "priority": "high" if money, health, a deadline or a total loss is at stake; "low" if the customer says it is minor or just asks a question; else "normal"
- "language": ISO 639-1 code of the ticket language, one of en, de, fr, es, it, pl, nl, tr
- "personal_data": true if the ticket contains a person's name, phone, e-mail, street address or bank details, else false
Example: {{"category": "delayed", "priority": "normal", "language": "en", "personal_data": false}}

Ticket: {text}"""


def parse(raw: str) -> tuple[dict | None, str]:
    """Returns (object, how): how = strict (pure JSON) | lenient (JSON inside fences/prose) | invalid."""
    try:
        o = json.loads(raw)
        return (o, "strict") if isinstance(o, dict) else (None, "invalid")
    except Exception:  # noqa: BLE001
        pass
    m = re.search(r"\{.*\}", raw, re.S)
    if m:
        try:
            o = json.loads(m.group(0))
            return (o, "lenient") if isinstance(o, dict) else (None, "invalid")
        except Exception:  # noqa: BLE001
            pass
    return None, "invalid"


def norm(v):
    return v.strip().lower().replace(" ", "_") if isinstance(v, str) else v


def score(obj: dict | None, t: dict) -> dict:
    s = {}
    for f in ("category", "priority", "language"):
        v = norm(obj.get(f)) if obj else None
        s[f] = v == t[f]
        s[f + "_off_list"] = obj is not None and v not in LABELS[f]
    pd = obj.get("personal_data") if obj else None
    if isinstance(pd, str):
        pd = {"true": True, "false": False, "yes": True, "no": False}.get(pd.lower(), pd)
    s["personal_data"] = pd is t["personal_data"]
    return s


def run(provider: str, variant: str, tickets: list[dict]) -> list[dict]:
    p = PROVIDERS[provider]
    rows = []
    for t in tickets:
        prompt = (V1 if variant == "v1" else V2).format(text=t["text"])
        rf = None
        if variant == "v2" and p.get("json_schema"):
            rf = {"type": "json_schema", "json_schema": {"name": "triage", "strict": True, "schema": SCHEMA}}
        t0 = time.perf_counter()
        try:
            raw = llm.chat(provider, p, [{"role": "user", "content": prompt}], max_tokens=150, temperature=0.0, response_format=rf)
            err = None
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            raw, err = "", f"{type(e).__name__}: {str(e)[:160]}"
        dt = time.perf_counter() - t0
        obj, how = parse(raw)
        rows.append({"provider": provider, "model": p["model"], "variant": variant, "id": t["id"], "latency_s": round(dt, 2),
                     "parse": how if not err else "error", "error": err, "raw": raw[:400], "parsed": obj, **score(obj, t)})
        sys.stdout.write("." if obj else ("E" if err else "x"))
        sys.stdout.flush()
    print()
    return rows


def summary(rows: list[dict]) -> dict:
    n = len(rows)
    ok = [r for r in rows if r["parse"] in ("strict", "lenient")]
    lat = sorted(r["latency_s"] for r in rows if r["parse"] != "error") or [0]
    pct = lambda k: round(100 * sum(bool(r[k]) for r in rows) / n, 1) if n else 0  # noqa: E731
    return {"n": n, "strict_json_pct": round(100 * sum(r["parse"] == "strict" for r in rows) / n, 1),
            "any_json_pct": round(100 * len(ok) / n, 1), "errors": sum(r["parse"] == "error" for r in rows),
            "off_list_labels": sum(r["category_off_list"] + r["priority_off_list"] + r["language_off_list"] for r in rows),
            "category_pct": pct("category"), "priority_pct": pct("priority"), "language_pct": pct("language"),
            "personal_data_pct": pct("personal_data"),
            "all_fields_pct": round(100 * sum(all(r[f] for f in ("category", "priority", "language", "personal_data")) for r in rows) / n, 1),
            "latency_p50_s": round(statistics.median(lat), 2), "latency_p95_s": round(lat[min(len(lat) - 1, int(0.95 * len(lat)))], 2)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--providers", default="openrouter-nemotron,openrouter-ernie,local-ollama")
    ap.add_argument("--variants", default="v1,v2")
    ap.add_argument("--limit", type=int, default=len(TICKETS))
    a = ap.parse_args(argv)
    provs, variants, tickets = a.providers.split(","), a.variants.split(","), TICKETS[: a.limit]
    for p in provs:
        llm.check_free(PROVIDERS[p])
    all_rows, table = [], {}
    for p in provs:
        for v in variants:
            print(f"{p:20} {v}  ({PROVIDERS[p]['model']}) ", end="")
            rows = run(p, v, tickets)
            all_rows += rows
            table[f"{p}/{v}"] = summary(rows)
    print(f"\n{'provider/variant':26} {'strictJSON':>10} {'anyJSON':>8} {'offList':>7} {'categ':>6} {'prio':>6} {'lang':>6} {'PII':>6} {'all4':>6} {'p50 s':>6} {'p95 s':>6}")
    for k, s in table.items():
        print(f"{k:26} {s['strict_json_pct']:>9}% {s['any_json_pct']:>7}% {s['off_list_labels']:>7} {s['category_pct']:>5}% {s['priority_pct']:>5}% "
              f"{s['language_pct']:>5}% {s['personal_data_pct']:>5}% {s['all_fields_pct']:>5}% {s['latency_p50_s']:>6} {s['latency_p95_s']:>6}")
    off = sorted({str(r["parsed"].get("category")) for r in all_rows if r["parsed"] and r["category_off_list"]})
    if off:
        print(f"\ncategory values outside the list: {', '.join(off[:15])}")
    print(f"requests made: {llm.CALLS}")
    out = RESULTS / f"ex3_llm_exit_{date.today().isoformat()}.json"
    out.write_text(json.dumps({"date": date.today().isoformat(), "providers": {p: PROVIDERS[p] for p in provs}, "summary": table,
                               "calls": llm.CALLS, "rows": all_rows}, indent=1, ensure_ascii=False))
    print(f"wrote {out.relative_to(WORKSHOP)}")


if __name__ == "__main__":
    main()
