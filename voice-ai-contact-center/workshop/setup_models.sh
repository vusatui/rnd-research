#!/usr/bin/env bash
# Downloads the local open models used by the labs into ./.models (no root, no Docker, nothing global, ~0.9 GB):
#   piper voices (TTS, MIT code; voices from rhasspy/piper-voices), faster-whisper tiny.en/base.en/small.en (STT, MIT),
#   Smart Turn v3.2 CPU (turn detection, BSD-2-Clause). Tested 2026-12-07 with piper-tts 1.9.0, faster-whisper 1.2.1.
set -euo pipefail
cd "$(dirname "$0")"
M="${VOICE_MODELS_DIR:-$PWD/.models}"; mkdir -p "$M/piper" "$M/whisper" "$M/smart-turn"
HF=https://huggingface.co
for v in en_US-ryan-medium en_US-lessac-medium en_GB-alba-medium; do
  [ -s "$M/piper/$v.onnx" ] || python -m piper.download_voices --download-dir "$M/piper" "$v"
done
[ -s "$M/smart-turn/smart-turn-v3.2-cpu.onnx" ] || curl -sSfL -o "$M/smart-turn/smart-turn-v3.2-cpu.onnx" "$HF/pipecat-ai/smart-turn-v3/resolve/main/smart-turn-v3.2-cpu.onnx"
python - "$M" <<'PY'
import sys
from faster_whisper import WhisperModel
for n in ("tiny.en", "base.en", "small.en"):
    WhisperModel(n, device="cpu", compute_type="int8", download_root=sys.argv[1] + "/whisper")
    print("whisper", n, "ok")
PY
ls -la "$M/piper" "$M/smart-turn" | grep -E 'onnx$'
command -v ollama >/dev/null && echo "ollama: $(ollama --version 2>/dev/null | tail -1)" || echo "ollama: not installed (optional local LLM: https://ollama.com/download)"
