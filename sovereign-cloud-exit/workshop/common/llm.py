"""One small OpenAI-compatible client for every provider in ex3 (OpenRouter free models, a local Ollama, any EU-hosted endpoint).

Rules baked in:
- a provider is just {base_url, key_env, model, extra_body, json_schema}: switching providers = switching config, never code;
- on openrouter.ai only ':free' models are allowed (the workshop never spends money);
- one attempt per call (a 429 answer - your per-minute limit or the free upstream being busy - is retried twice after 20 s), no silent fallbacks: you must know which model answered;
- the key is read from the environment / .env and never printed.
Free tier limits (OpenRouter, 2026): 20 requests/min; 50/day without credits, 1,000/day with >= $10 credits."""
from __future__ import annotations

import os
import threading
import time

from dotenv import load_dotenv

from .paths import WORKSHOP

load_dotenv(WORKSHOP / ".env")
_lock = threading.Lock()
_recent: dict[str, list[float]] = {}
_clients: dict[str, object] = {}
CALLS: dict[str, int] = {}


def check_free(p: dict):
    if "openrouter.ai" in p["base_url"] and not p["model"].endswith(":free"):
        raise SystemExit(f"refusing paid model {p['model']}: this workshop uses ':free' OpenRouter models only")


def _throttle(name: str, rpm: int):
    with _lock:
        now = time.time()
        r = _recent.setdefault(name, [])
        r[:] = [t for t in r if now - t < 60]
        if len(r) >= rpm:
            time.sleep(60 - (now - r[0]) + 0.5)
        r.append(time.time())


def client(name: str, p: dict):
    if name not in _clients:
        from openai import OpenAI
        key = os.environ.get(p["key_env"]) if p.get("key_env") else "not-needed"
        if not key:
            raise SystemExit(f"provider {name}: set {p['key_env']} in the environment or workshop/.env")
        _clients[name] = OpenAI(base_url=p["base_url"], api_key=key, timeout=p.get("timeout", 180), max_retries=0)
    return _clients[name]


def chat(name: str, p: dict, messages: list[dict], max_tokens=200, temperature=0.0, response_format: dict | None = None) -> str:
    from openai import RateLimitError
    check_free(p)
    kw = {"model": p["model"], "messages": messages, "max_tokens": max_tokens, "temperature": temperature,
          "extra_body": p.get("extra_body") or {}}
    if response_format:
        kw["response_format"] = response_format
    for attempt in range(3):
        _throttle(name, int(p.get("rpm", 18)))
        try:
            r = client(name, p).chat.completions.create(**kw)
            break
        except RateLimitError:
            if attempt == 2:
                raise
            time.sleep(20)
    with _lock:
        CALLS[name] = CALLS.get(name, 0) + 1
    if not r.choices:
        raise RuntimeError(f"no choices: {getattr(r, 'error', None)}")
    return r.choices[0].message.content or ""
