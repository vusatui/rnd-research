"""Lab 4a - check an exit plan and do the arithmetic the lawyers and the network will ask about.

    python ex4_exit_plan/check_plan.py [--plan ex4_exit_plan/exit_plan.yaml] [--notice 2026-12-01] [--egress-usd-per-gb 0.09]

1. Completeness against the elements named in DORA Art. 28(8), Delegated Regulation (EU) 2024/1773 Art. 10 and Data Act Art. 25(2).
2. Data Act switching clock from a notice date: notice (<= 2 months) -> transitional period (30 days; up to 7 months if the provider
   justifies technical unfeasibility within 14 working days) -> data retrieval (>= 30 days) -> erasure.
3. Does the runbook fit the window? Bulk-copy time from size and bandwidth. Switching charges by date (Data Act Art. 29).
4. Evidence: pulls the latest results of labs 1-3 if they exist.
General information, not legal advice. The 12-month test interval is our policy assumption; the texts say "periodic"."""
from __future__ import annotations

import argparse
import glob
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common.paths import RESULTS, WORKSHOP  # noqa: E402

CHARGES_END = date(2027, 1, 12)        # Data Act Art. 29(1): no switching charges from this date
REQUIRED_SCENARIOS = {                 # element -> where it comes from
    "provider_failure": "DORA Art. 28(8) 'possible failure on their part'",
    "service_quality_deterioration": "DORA Art. 28(8) 'deterioration of the quality'",
    "persistent_service_interruption": "RTS 2024/1773 Art. 10(a) 'unforeseen and persistent service interruptions'",
    "failed_service_delivery": "RTS 2024/1773 Art. 10(b) 'inappropriate or failed service delivery'",
    "unexpected_contract_termination": "RTS 2024/1773 Art. 10(c) 'unexpected termination'",
    "termination_by_us": "DORA Art. 28(7)/(8) termination circumstances",
}
OPTIONAL_SCENARIOS = {"sanctions_or_forced_suspension": "not named in the texts; the risk behind most sovereignty requests",
                      "price_or_licence_shock": "not named in the texts; e.g. licence changes after an acquisition"}


def add_working_days(d: date, n: int) -> date:
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def add_months(d: date, m: int) -> date:
    y, mo = divmod(d.month - 1 + m, 12)
    y, mo = d.year + y, mo + 1
    import calendar
    return date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))


def clock(notice: date, c: dict) -> dict:
    notice_days = c.get("notice_period_days", 60)
    switch_start = notice + timedelta(days=notice_days)
    if switch_start > add_months(notice, 2):
        switch_start_note = "contract notice period exceeds the 2-month maximum of Art. 25(2)(d)"
    else:
        switch_start_note = ""
    trans = c.get("transitional_period_days", 30)
    trans_end = switch_start + timedelta(days=trans)
    alt_max_end = add_months(switch_start, 7)
    retrieval_end = trans_end + timedelta(days=max(30, c.get("retrieval_period_days", 30)))
    return {"notice_given": notice, "switching_starts": switch_start, "unfeasibility_notice_by": add_working_days(notice, 14),
            "transitional_ends": trans_end, "alternative_transitional_max_end": alt_max_end,
            "retrieval_ends_earliest": retrieval_end, "note": switch_start_note,
            "switching_charges": "none (Art. 29(1))" if switch_start >= CHARGES_END else
            f"reduced: at most the provider's direct costs (Art. 29(2)-(3)); none from {CHARGES_END}"}


def completeness(p: dict, today: date) -> list[tuple[str, bool, str]]:
    out = []
    sc = set(p.get("scenarios", []))
    for k, why in REQUIRED_SCENARIOS.items():
        out.append((f"scenario: {k}", k in sc, why))
    for k, why in OPTIONAL_SCENARIOS.items():
        out.append((f"scenario (recommended): {k}", k in sc, why))
    alt = p.get("alternatives", {})
    out.append(("alternative solution identified", bool(alt.get("primary")), "DORA Art. 28(8) 'identify alternative solutions'"))
    out.append(("second alternative (incl. insourcing/on-prem)", bool(alt.get("fallback")), "DORA Art. 28(8) 'or reincorporate in-house'; Data Act on-premises switch"))
    data = p.get("data", [])
    out.append(("every dataset has method + verification", bool(data) and all(d.get("method") and d.get("verify") for d in data),
                "DORA Art. 28(8) 'transfer the relevant data securely'; Data Act Art. 25(2)(e) exportable data"))
    keys = p.get("keys", [])
    out.append(("key material plan", all(k.get("plan") for k in keys) and bool(keys), "data encrypted under non-exportable keys must be re-encrypted"))
    lt = p.get("last_tested")
    tested = isinstance(lt, date) and (today - lt).days <= 365
    out.append(("tested within 12 months", tested, f"RTS 2024/1773 Art. 10 'periodic review and testing' (last test: {lt}; 12 months is our policy)"))
    out.append(("owner named", bool(p.get("owner")), "accountability"))
    out.append(("RTO/RPO stated", bool(p.get("recovery", {}).get("rto_hours")), "continuity of service to clients, DORA Art. 28(8)(c)"))
    return out


def evidence() -> list[str]:
    lines = []
    f = sorted(glob.glob(str(RESULTS / "ex1_lockin_*.json")))
    if f:
        s = json.loads(Path(f[-1]).read_text())["summary"]
        lines.append(f"ex1 lock-in map: openness {s['openness_pct']} %, {s['tiers'].get('T3', 0)} T3 resources, decouple first: {s['decouple_first'][0]}")
    f = sorted(glob.glob(str(RESULTS / "ex2_s3_exit_*.json")))
    if f:
        r = json.loads(Path(f[-1]).read_text())
        for name, m in r["migration"].items():
            gaps = [k for k, v in r["probe"][name].items() if v[0] != "ok"]
            lines.append(f"ex2 {name}: {m['verified_ok']}/{m['objects']} objects verified, tags lost {m['tag_errors']}, "
                         f"old versions left {m['left_behind_old_versions']}; feature gaps: {', '.join(gaps) or 'none'}")
    f = sorted(glob.glob(str(RESULTS / "ex3_llm_exit_2*.json")))
    if f:
        r = json.loads(Path(f[-1]).read_text())["summary"]
        lines.append("ex3 LLM switch (all 4 fields right): " + ", ".join(f"{k} {v['all_fields_pct']}%" for k, v in r.items()))
    return lines or ["(no lab results yet - run labs 1-3 first)"]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", default=str(Path(__file__).parent / "exit_plan.yaml"))
    ap.add_argument("--notice", default=None, help="date the switching notice is given (default: today)")
    ap.add_argument("--today", default=None, help="evaluation date (default: today)")
    ap.add_argument("--egress-usd-per-gb", type=float, default=0.09,
                    help="list price used for the 'if you had to pay' line (default 0.09 = a common first-tier internet egress list price)")
    a = ap.parse_args(argv)
    p = yaml.safe_load(Path(a.plan).read_text())
    today = date.fromisoformat(a.today) if a.today else date.today()
    notice = date.fromisoformat(a.notice) if a.notice else today

    print(f"Exit plan check: {p['service']} (owner: {p.get('owner')}, evaluated {today})\n\n1. Completeness")
    rows = completeness(p, today)
    for name, ok, why in rows:
        print(f"  [{'x' if ok else ' '}] {name:48} {why}")
    must = [r for r in rows if "recommended" not in r[0]]
    print(f"  -> {sum(r[1] for r in must)}/{len(must)} required elements present")

    c = clock(notice, p["current_provider"]["contract"])
    print("\n2. Data Act switching clock (Art. 25, 29)")
    for k in ("notice_given", "unfeasibility_notice_by", "switching_starts", "transitional_ends", "alternative_transitional_max_end", "retrieval_ends_earliest"):
        print(f"  {k:34} {c[k]}")
    if c["note"]:
        print(f"  !! {c['note']}")
    print(f"  switching charges                  {c['switching_charges']}")

    gb = sum(d["size_gb"] for d in p["data"])
    net = p["network"]
    copy_days = gb * 8 / (net["bandwidth_gbps"] * net["usable_share"]) / 86400
    weeks = sum(s["weeks"] for s in p["runbook"])
    window_days = (c["transitional_ends"] - c["switching_starts"]).days
    print("\n3. Does it fit?")
    print(f"  data to move {gb:,.0f} GB -> bulk copy {copy_days:.1f} days at {net['bandwidth_gbps']} Gbit/s x {net['usable_share']}")
    print(f"  runbook {weeks} weeks ({weeks * 7} days) vs transitional period {window_days} days")
    pre = [s for s in p["runbook"] if s["phase"].startswith(("freeze", "build", "decouple"))]
    pre_w = sum(s["weeks"] for s in pre)
    post_w = weeks - pre_w
    fits = post_w * 7 <= window_days
    print(f"  -> {'fits' if fits else 'does NOT fit'}: {pre_w} weeks must happen BEFORE notice (build + decouple), "
          f"{post_w} weeks ({post_w * 7} days) after it; " + ("" if fits else "ask for the one-time extension (Art. 25(5)) or move more work before notice"))
    if c["switching_starts"] < CHARGES_END:
        print(f"  egress if billed at list price: {gb:,.0f} GB x ${a.egress_usd_per_gb}/GB = ${gb * a.egress_usd_per_gb:,.0f} "
              f"(before {CHARGES_END} only direct costs may be charged; several providers waive it on request)")
    else:
        print(f"  egress: switching after {CHARGES_END} -> no switching charges for the switch; parallel multi-cloud egress may still be billed at cost (Art. 34(2))")
    end = p["current_provider"]["contract"].get("fixed_term_end")
    if end and c["transitional_ends"] < end:
        print(f"  note: contract is fixed-term until {end}: early-termination penalties are not switching charges (Art. 2(36))")

    print("\n4. Evidence from the labs")
    for line in evidence():
        print(f"  {line}")
    out = RESULTS / f"ex4_plan_check_{today.isoformat()}.json"
    out.write_text(json.dumps({"completeness": rows, "clock": c, "gb": gb, "copy_days": copy_days, "runbook_weeks": weeks,
                               "fits_after_notice": fits}, indent=1, default=str))
    print(f"\nwrote {out.relative_to(WORKSHOP)}")


if __name__ == "__main__":
    main()
