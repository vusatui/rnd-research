#!/usr/bin/env bash
# Fresh venv -> install pinned deps -> run every lab with --save -> run pytest -> write results/summary.json.
# Usage: ./run_all.sh            (creates .venv-check, leaves your .venv alone)
set -euo pipefail
cd "$(dirname "$0")"
VENV=.venv-check
rm -rf "$VENV"
python3 -m venv "$VENV"
. "$VENV/bin/activate"
pip install -q --disable-pip-version-check -r requirements.txt
mkdir -p results
labs=(ex1_sd_jwt_vc/sd_jwt_vc.py ex2_mdoc_cbor/mdoc_lab.py ex3_oid4vp_verifier/verifier.py ex4_trust_revocation/trust_status.py ex5_login_kyc_flow/flow.py)
: > results/run_all_timings.txt
for lab in "${labs[@]}"; do
  start=$(date +%s%N)
  python "$lab" --save > /dev/null
  end=$(date +%s%N)
  echo "$lab $(( (end - start) / 1000000 )) ms" | tee -a results/run_all_timings.txt
done
start=$(date +%s%N)
python -m pytest -p no:cacheprovider --durations=5 tests | tee results/pytest_output.txt
end=$(date +%s%N)
echo "pytest $(( (end - start) / 1000000 )) ms" | tee -a results/run_all_timings.txt
python - <<'PY'
import json, glob, os, platform
import cryptography, cbor2, pytest
s = {"python": platform.python_version(), "platform": platform.platform(terse=True), "machine": platform.machine(),
     "cpu_count": os.cpu_count(), "cryptography": cryptography.__version__, "cbor2": __import__("importlib.metadata").metadata.version("cbor2"),
     "pytest": pytest.__version__, "labs": {}}
for f in sorted(glob.glob("results/ex*.json")):
    d = json.load(open(f)); s["labs"][d["lab"]] = {k: v for k, v in d.items() if k not in ("lab", "env")}
s["pytest_summary"] = [l for l in open("results/pytest_output.txt").read().splitlines() if " passed" in l or " failed" in l][-1].strip("= ")
s["wall_times"] = open("results/run_all_timings.txt").read().strip().splitlines()
json.dump(s, open("results/summary.json", "w"), indent=2)
print("wrote results/summary.json")
PY
deactivate
rm -rf "$VENV"
