"""List current OpenRouter ':free' models. The free list changes often; if the default vanished, pick another one
(with "tools" support for lab 4) and change the model in providers.yaml."""
import json
import urllib.request

data = json.load(urllib.request.urlopen("https://openrouter.ai/api/v1/models"))["data"]
for m in sorted(data, key=lambda m: m["id"]):
    if m["id"].endswith(":free"):
        print(f"{m['id']:60} ctx={m.get('context_length'):>8}  {'tools' if 'tools' in (m.get('supported_parameters') or []) else '-'}")
