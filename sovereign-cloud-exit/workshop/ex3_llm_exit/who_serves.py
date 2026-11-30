"""Lab 3b - "the model" and "the host" are two different questions. For each OpenRouter model in providers.yaml, list which
provider endpoints actually serve it (GET /api/v1/models/{id}/endpoints - free, no inference), then optionally try the EU
in-region endpoint with your key (--probe-eu: ONE request; on a free account it is refused with HTTP 403, which is the point).

    python ex3_llm_exit/who_serves.py [--probe-eu]"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import llm  # noqa: E402,F401  (loads workshop/.env)

PROVIDERS = yaml.safe_load((Path(__file__).parent / "providers.yaml").read_text())


def endpoints(model_id: str) -> list[dict]:
    a, s = model_id.split("/", 1)
    d = json.load(urllib.request.urlopen(f"https://openrouter.ai/api/v1/models/{a}/{s}/endpoints", timeout=20))["data"]
    return [{"provider": e.get("provider_name"), "quantization": e.get("quantization"), "context": e.get("context_length"),
             "uptime_30m": e.get("uptime_last_30m")} for e in d.get("endpoints", [])]


def probe_eu(model_id: str) -> str:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        return "no OPENROUTER_API_KEY set"
    body = json.dumps({"model": model_id, "messages": [{"role": "user", "content": "Say OK"}], "max_tokens": 5}).encode()
    req = urllib.request.Request("https://eu.openrouter.ai/api/v1/chat/completions", data=body,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          "User-Agent": "rnd-workshop/1.0"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=60))
        return f"served in-region by {r.get('provider')}"
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            msg = json.loads(raw).get("error", {}).get("message", "")
        except ValueError:
            msg = raw
        return f"HTTP {e.code}: {msg[:140]}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--probe-eu", action="store_true")
    a = ap.parse_args(argv)
    for name, p in PROVIDERS.items():
        if "openrouter.ai" not in p["base_url"]:
            print(f"{name:22} {p['model']:40} self-hosted at {p['base_url']} -> you are the host")
            continue
        try:
            eps = endpoints(p["model"])
        except Exception as e:  # noqa: BLE001
            print(f"{name:22} {p['model']:40} endpoints lookup failed: {e}")
            continue
        for e in eps:
            print(f"{name:22} {p['model']:40} served by {e['provider']!s:20} quant={e['quantization']!s:8} uptime30m={e['uptime_30m']}")
    if a.probe_eu:
        first = next(p["model"] for p in PROVIDERS.values() if "openrouter.ai" in p["base_url"])
        print(f"\nEU in-region routing probe (eu.openrouter.ai, {first}): {probe_eu(first)}")


if __name__ == "__main__":
    main()
