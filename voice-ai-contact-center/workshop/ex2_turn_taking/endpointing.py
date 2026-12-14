"""Pure endpointing / barge-in logic (no audio libraries), so it can be unit-tested with fake VAD flags.
A policy sees 20 ms frames one by one, like a live call, and decides when the caller's turn is over."""
from __future__ import annotations

FRAME_MS = 20
START_MS = 200   # speech must last this long before a turn counts as started (like a VAD's start_secs)
INCOMPLETE_WORDS = {"is", "are", "was", "and", "but", "because", "the", "a", "an", "to", "in", "of", "um", "uh", "er",
                    "erm", "so", "my", "for", "at", "with", "or", "if", "that", "it's", "its", "i", "i'm", "like", "about"}
BACKCHANNELS = {"mm-hm", "mm-hmm", "mmhm", "mhmm", "um-hum", "mm", "hmm", "uh-huh", "yeah", "yes", "okay", "ok", "right", "sure", "yep", "mhm", "aha"}


def words(text: str) -> list[str]:
    import re
    return re.findall(r"[a-z'\-]+", text.lower())


def looks_incomplete(text: str) -> bool:
    """Transcript rule: the turn is probably not over if it trails off (comma/ellipsis/dash) or ends on a function word."""
    t = text.strip()
    if not t:
        return True
    if t.endswith((",", "...", "…", "-", "—")):
        return True
    w = words(t)
    return not w or w[-1] in INCOMPLETE_WORDS


def is_backchannel(text: str) -> bool:
    w = words(text)
    return 0 < len(w) <= 3 and all(x in BACKCHANNELS for x in w)


def _armed(flags, i, state):
    """True once START_MS of continuous speech has been heard (noise blips don't start a turn)."""
    state["sp"] = state.get("sp", 0) + FRAME_MS if flags[i] else 0
    if state["sp"] >= START_MS:
        state["seen"] = True
    return state.get("seen", False)


def silence_endpoint(flags: list[bool], silence_ms: int) -> int | None:
    """Fixed silence timeout: fire after `silence_ms` of non-speech that follows speech. Returns the fire time in ms."""
    state, run = {}, 0
    for i, sp in enumerate(flags):
        seen = _armed(flags, i, state)
        if sp:
            run = 0
        elif seen:
            run += FRAME_MS
            if run >= silence_ms:
                return (i + 1) * FRAME_MS
    return None


def model_endpoint(flags: list[bool], judge, probe_ms: int = 200, fallback_ms: int = 2000) -> tuple[int | None, float]:
    """VAD + a turn model: after `probe_ms` of silence ask judge(t_ms) -> (complete?, compute_s); if complete, fire then
    (plus compute time); otherwise keep listening; fire anyway after `fallback_ms` of silence.
    Returns (fire time in ms incl. compute, total compute seconds)."""
    state, run, compute = {}, 0, 0.0
    for i, sp in enumerate(flags):
        t = (i + 1) * FRAME_MS
        seen = _armed(flags, i, state)
        if sp:
            run = 0
            continue
        if not seen:
            continue
        run += FRAME_MS
        if run == probe_ms:
            done, c = judge(t)
            compute += c
            if done:
                return t + int(c * 1000), compute
        if run >= fallback_ms:
            return t, compute
    return None, compute


def barge_in(flags: list[bool], min_speech_ms: int) -> int | None:
    """Stop the agent once the caller channel has `min_speech_ms` of continuous speech. Returns the stop time in ms."""
    run = 0
    for i, sp in enumerate(flags):
        run = run + FRAME_MS if sp else 0
        if run >= min_speech_ms:
            return (i + 1) * FRAME_MS
    return None
