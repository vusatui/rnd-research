"""Local speech-to-text with faster-whisper (CTranslate2, int8 on CPU). Models are downloaded by setup_models.sh."""
from __future__ import annotations

import time

import numpy as np

from .paths import MODELS

_models: dict[str, object] = {}


def model(name: str = "base.en"):
    if name not in _models:
        from faster_whisper import WhisperModel
        _models[name] = WhisperModel(name, device="cpu", compute_type="int8", cpu_threads=4,
                                     download_root=str(MODELS / "whisper"))
    return _models[name]


def transcribe(x: np.ndarray, name: str = "base.en", vad_filter: bool = False, prompt: str | None = None) -> tuple[str, float]:
    """Returns (text, seconds). Greedy decoding (beam 1), English, no timestamps: the cheapest realistic setting."""
    t0 = time.perf_counter()
    segs, _ = model(name).transcribe(x, language="en", beam_size=1, vad_filter=vad_filter, initial_prompt=prompt,
                                     condition_on_previous_text=False, without_timestamps=True)
    text = " ".join(s.text.strip() for s in segs).strip()
    return text, time.perf_counter() - t0
