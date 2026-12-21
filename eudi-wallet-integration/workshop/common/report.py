"""Console + results/ output for the labs. Add --save to write results/<lab>_output.txt and <lab>.json."""
import json
import os
import platform
import statistics
import sys
import time

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")


class Report:
    def __init__(self, lab: str):
        self.lab, self.lines, self.data = lab, [], {"lab": lab}
        self.save = "--save" in sys.argv
        self.t0 = time.perf_counter()

    def h(self, title: str):
        self.p("")
        self.p("== " + title)

    def p(self, *parts):
        line = " ".join(str(x) for x in parts)
        print(line)
        self.lines.append(line)

    def ok(self, label: str, value=""):
        self.p(f"  [ok]   {label}" + (f": {value}" if value != "" else ""))

    def rejected(self, label: str, exc: Exception):
        self.p(f"  [rejected as expected] {label} -> {exc}")

    def put(self, key: str, value):
        self.data[key] = value

    def finish(self):
        self.data["wall_time_s"] = round(time.perf_counter() - self.t0, 3)
        self.data["env"] = {"python": platform.python_version(), "machine": platform.machine(), "platform": platform.platform(terse=True)}
        self.p("")
        self.p(f"Lab finished in {self.data['wall_time_s']} s")
        if self.save:
            os.makedirs(RESULTS, exist_ok=True)
            with open(os.path.join(RESULTS, f"{self.lab}_output.txt"), "w") as f:
                f.write("\n".join(self.lines) + "\n")
            with open(os.path.join(RESULTS, f"{self.lab}.json"), "w") as f:
                json.dump(self.data, f, indent=2, default=str)
            print(f"saved results/{self.lab}_output.txt and results/{self.lab}.json")


def bench(fn, n: int = 200, warmup: int = 5) -> dict:
    for _ in range(warmup):
        fn()
    samples = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - t) * 1000)
    samples.sort()
    return {"n": n, "median_ms": round(statistics.median(samples), 3), "p95_ms": round(samples[int(0.95 * (n - 1))], 3)}


def expect_reject(rep: Report, label: str, fn, code: str | None = None):
    from .errors import VerificationError
    try:
        fn()
    except (VerificationError, LookupError) as exc:
        got = exc.code if isinstance(exc, VerificationError) else "no_match"
        if code and got != code:
            raise AssertionError(f"{label}: expected {code}, got {got}: {exc}")
        rep.rejected(label, exc)
        return got
    raise AssertionError(f"{label}: was accepted but should have been rejected")
