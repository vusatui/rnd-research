"""One small OpenAI-compatible client for every model in the labs (OpenRouter free models, a local Ollama).

Rules baked in:
- a provider is just {base_url, key_env, model, extra_body} in providers.yaml: switching models = switching config;
- on openrouter.ai only ':free' models are allowed (the workshop never spends money);
- chat() caches every answer on disk (llm_cache/, keyed by the full request), so re-running a lab costs no quota;
  stream_timed() is never cached because it measures latency;
- a 429 (your per-minute limit or a busy free upstream) is retried twice after 20 s; no silent fallbacks;
- the key is read from the environment / .env and never printed.
Free tier limits (OpenRouter, 2026): 20 requests/min; 50/day without credits, 1,000/day with >= $10 credits."""
from __future__ import annotations

import hashlib
import json
import os
import threading
import time

import yaml
from dotenv import load_dotenv

from .paths import WORKSHOP

load_dotenv(WORKSHOP / ".env")
CACHE = WORKSHOP / "llm_cache"
PROVIDERS = yaml.safe_load((WORKSHOP / "providers.yaml").read_text())
_lock = threading.Lock()
_recent: dict[str, list[float]] = {}
_clients: dict[str, object] = {}
CALLS: dict[str, int] = {}      # real (uncached) requests per provider in this process
HITS: dict[str, int] = {}       # cache hits


def provider(name: str) -> dict:
    if name not in PROVIDERS:
        raise SystemExit(f"unknown provider {name!r}; known: {', '.join(PROVIDERS)}")
    p = PROVIDERS[name]
    if "openrouter.ai" in p["base_url"] and not p["model"].endswith(":free"):
        raise SystemExit(f"refusing paid model {p['model']}: this workshop uses ':free' OpenRouter models only")
    return p


def _throttle(name: str, rpm: int):
    with _lock:
        now = time.time()
        r = _recent.setdefault(name, [])
        r[:] = [t for t in r if now - t < 60]
        if len(r) >= rpm:
            time.sleep(60 - (now - r[0]) + 0.5)
        r.append(time.time())


def client(name: str):
    if name not in _clients:
        from openai import OpenAI
        p = provider(name)
        key = os.environ.get(p["key_env"]) if p.get("key_env") else "not-needed"
        if not key:
            raise SystemExit(f"provider {name}: set {p['key_env']} in the environment or workshop/.env")
        _clients[name] = OpenAI(base_url=p["base_url"], api_key=key, timeout=p.get("timeout", 120), max_retries=0)
    return _clients[name]


def _create(name: str, **kw):
    from openai import RateLimitError
    p = provider(name)
    for attempt in range(3):
        _throttle(name, int(p.get("rpm", 18)))
        try:
            return client(name).chat.completions.create(model=p["model"], extra_body=p.get("extra_body") or {}, **kw)
        except RateLimitError:
            if attempt == 2:
                raise
            time.sleep(20)


def chat(name: str, messages: list[dict], tools: list[dict] | None = None, max_tokens: int = 300,
         temperature: float = 0.0, response_format: dict | None = None, use_cache: bool = True) -> dict:
    """Returns {content, tool_calls: [{id, name, arguments}], usage: {prompt, completion}, latency_s, cached}."""
    p = provider(name)
    req = {"model": p["model"], "messages": messages, "tools": tools, "max_tokens": max_tokens,
           "temperature": temperature, "response_format": response_format, "extra_body": p.get("extra_body")}
    key = hashlib.sha256(json.dumps(req, sort_keys=True).encode()).hexdigest()[:32]
    f = CACHE / f"{key}.json"
    if use_cache and f.exists():
        with _lock:
            HITS[name] = HITS.get(name, 0) + 1
        return {**json.loads(f.read_text()), "cached": True}
    kw = {"messages": messages, "max_tokens": max_tokens, "temperature": temperature}
    if tools:
        kw["tools"] = tools
    if response_format:
        kw["response_format"] = response_format
    t0 = time.perf_counter()
    r = _create(name, **kw)
    lat = time.perf_counter() - t0
    with _lock:
        CALLS[name] = CALLS.get(name, 0) + 1
    if not r.choices:
        raise RuntimeError(f"no choices: {getattr(r, 'error', None)}")
    m = r.choices[0].message
    out = {"content": m.content or "",
           "tool_calls": [{"id": tc.id, "name": tc.function.name, "arguments": tc.function.arguments or "{}"}
                          for tc in (m.tool_calls or [])],
           "usage": {"prompt": getattr(r.usage, "prompt_tokens", 0) if r.usage else 0,
                     "completion": getattr(r.usage, "completion_tokens", 0) if r.usage else 0},
           "latency_s": round(lat, 3)}
    CACHE.mkdir(exist_ok=True)
    f.write_text(json.dumps(out))
    return {**out, "cached": False}


def stream_timed(name: str, messages: list[dict], max_tokens: int = 120, temperature: float = 0.0) -> dict:
    """Streams one answer and times it: time to first token, to the end of the first sentence, and to the end."""
    import re
    t0 = time.perf_counter()
    r = _create(name, messages=messages, max_tokens=max_tokens, temperature=temperature, stream=True)
    with _lock:
        CALLS[name] = CALLS.get(name, 0) + 1
    text, ttft, ttfs = "", None, None
    for ev in r:
        if not ev.choices:
            continue
        d = ev.choices[0].delta.content or ""
        if d and ttft is None:
            ttft = time.perf_counter() - t0
        text += d
        if ttfs is None and re.search(r"[.!?](\s|$)", text.strip() + " ") and len(text.strip()) > 3:
            ttfs = time.perf_counter() - t0
    total = time.perf_counter() - t0
    return {"text": text.strip(), "ttft_s": round(ttft or total, 3), "ttfs_s": round(ttfs or total, 3), "total_s": round(total, 3)}
