import os
from pathlib import Path

WORKSHOP = Path(__file__).resolve().parent.parent
OUT = WORKSHOP / "out"            # generated audio (wav) - gitignored, rebuildable
OUT.mkdir(exist_ok=True)
RESULTS = WORKSHOP / "results"     # committed measurements
MODELS = Path(os.environ.get("VOICE_MODELS_DIR", WORKSHOP / ".models"))   # setup_models.sh downloads here
