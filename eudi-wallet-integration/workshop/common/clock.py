"""A fixed lab clock so results and tests do not depend on the day you run them.

Override with EUDI_LAB_NOW=2027-06-01T10:00:00+00:00 to experiment with expiry.
"""
import os
from datetime import datetime, timezone

_DEFAULT = "2026-12-21T09:00:00+00:00"


def now() -> datetime:
    return datetime.fromisoformat(os.environ.get("EUDI_LAB_NOW", _DEFAULT)).astimezone(timezone.utc)


def ts(dt: datetime | None = None) -> int:
    return int((dt or now()).timestamp())
