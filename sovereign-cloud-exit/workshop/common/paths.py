import shutil
from pathlib import Path

WORKSHOP = Path(__file__).resolve().parent.parent
OUT = WORKSHOP / "out"
OUT.mkdir(exist_ok=True)
RESULTS = WORKSHOP / "results"
SAMPLE = WORKSHOP / "sample_infra"
TOOLS = WORKSHOP / ".tools" / "bin"


def tool(name: str) -> str | None:
    """Path of a helper binary: ./.tools/bin first (setup_tools.sh), then $PATH; None if missing."""
    p = TOOLS / name
    if p.exists():
        return str(p)
    return shutil.which(name)
