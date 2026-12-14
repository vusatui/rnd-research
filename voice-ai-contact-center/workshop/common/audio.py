"""Audio helpers shared by the labs: local TTS (piper), the telephone channel (G.711 mu-law at 8 kHz, 300-3400 Hz),
noise at a given SNR, 20 ms frames for VAD, wav I/O. Everything is mono float32 at 16 kHz unless stated."""
from __future__ import annotations

import time
import wave

import numpy as np
from scipy.signal import butter, resample_poly, sosfilt, sosfilt_zi

from .paths import MODELS

SR = 16000
FRAME_MS = 20
_voices: dict[str, object] = {}

AGENT_VOICE = "en_US-lessac-medium"
CALLER_VOICES = ("en_US-ryan-medium", "en_GB-alba-medium")


def voice(name: str):
    if name not in _voices:
        from piper_tts import PiperVoice
        p = MODELS / "piper" / f"{name}.onnx"
        if not p.exists():
            raise SystemExit(f"missing {p} - run ./setup_models.sh first")
        _voices[name] = PiperVoice.load(str(p))
    return _voices[name]


def _to16k(x: np.ndarray, sr: int) -> np.ndarray:
    if sr == SR:
        return x.astype(np.float32)
    if sr == 22050:
        return resample_poly(x, 320, 441).astype(np.float32)
    from math import gcd
    g = gcd(SR, sr)
    return resample_poly(x, SR // g, sr // g).astype(np.float32)


def tts(text: str, name: str = CALLER_VOICES[0], length_scale: float | None = None) -> np.ndarray:
    """Whole utterance, 16 kHz float32."""
    from piper_tts import SynthesisConfig
    chunks = list(voice(name).synthesize(text, syn_config=SynthesisConfig(length_scale=length_scale)))
    return _to16k(np.concatenate([c.audio_float_array for c in chunks]), chunks[0].sample_rate)


def tts_timed(text: str, name: str = AGENT_VOICE) -> tuple[np.ndarray, float, float]:
    """Synthesize sentence by sentence (piper streams one chunk per sentence).
    Returns (audio, seconds to the first chunk, seconds for everything)."""
    t0 = time.perf_counter()
    first = None
    parts = []
    for c in voice(name).synthesize(text):
        if first is None:
            first = time.perf_counter() - t0
        parts.append(_to16k(c.audio_float_array, c.sample_rate))
    total = time.perf_counter() - t0
    return (np.concatenate(parts) if parts else np.zeros(0, np.float32)), (first or total), total


def silence(ms: float) -> np.ndarray:
    return np.zeros(int(SR * ms / 1000), np.float32)


def concat(*parts) -> np.ndarray:
    return np.concatenate([np.asarray(p, np.float32) for p in parts])


def mulaw_roundtrip(x: np.ndarray, mu: int = 255) -> np.ndarray:
    """G.711-style mu-law companding to 8 bits and back (the quantisation a phone call applies)."""
    x = np.clip(x, -1, 1)
    y = np.sign(x) * np.log1p(mu * np.abs(x)) / np.log1p(mu)
    q = np.round((y + 1) / 2 * 255) / 255 * 2 - 1
    return (np.sign(q) * ((1 + mu) ** np.abs(q) - 1) / mu).astype(np.float32)


_BAND = butter(6, [300, 3400], btype="bandpass", fs=8000, output="sos")


def telephone(x: np.ndarray) -> np.ndarray:
    """16 kHz -> 8 kHz narrowband (300-3400 Hz) -> mu-law -> back to 16 kHz (what an STT behind the PSTN hears)."""
    n8 = resample_poly(x, 1, 2)
    n8, _ = sosfilt(_BAND, n8, zi=sosfilt_zi(_BAND) * n8[0])   # zi: no start-up click
    n8 = mulaw_roundtrip(n8 / max(1.0, float(np.max(np.abs(n8))) + 1e-9))
    return resample_poly(n8, 2, 1).astype(np.float32)


def pink(n: int, rng: np.random.Generator) -> np.ndarray:
    f = np.fft.rfftfreq(n, 1 / SR)
    spec = (rng.standard_normal(len(f)) + 1j * rng.standard_normal(len(f))) / np.sqrt(np.maximum(f, 20))
    x = np.fft.irfft(spec, n)
    return (x / (np.std(x) + 1e-9)).astype(np.float32)


def add_noise(x: np.ndarray, noise: np.ndarray, snr_db: float) -> np.ndarray:
    """Mix noise into x at the given SNR (speech power measured on the non-silent part)."""
    noise = np.resize(noise, len(x))
    act = x[np.abs(x) > 0.01]
    ps = np.mean((act if len(act) else x) ** 2)
    pn = np.mean(noise ** 2) + 1e-12
    y = x + noise * np.sqrt(ps / (pn * 10 ** (snr_db / 10)))
    return (y / max(1.0, float(np.max(np.abs(y))))).astype(np.float32)


def frames(x: np.ndarray, ms: int = FRAME_MS):
    n = SR * ms // 1000
    for i in range(0, len(x) - n + 1, n):
        yield i, x[i:i + n]


def pcm16(x: np.ndarray) -> bytes:
    return (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()


def write_wav(path, x: np.ndarray, sr: int = SR):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm16(x))


def vad_flags(x: np.ndarray, aggressiveness: int = 2) -> list[bool]:
    """webrtcvad speech/non-speech per 20 ms frame."""
    import webrtcvad
    v = webrtcvad.Vad(aggressiveness)
    return [v.is_speech(pcm16(f), SR) for _, f in frames(x)]
