"""Print and keep: every lab prints its tables and writes them (plus raw JSON) to results/ when run with --save."""
import datetime
import json

from .paths import RESULTS

TODAY = datetime.date.today().isoformat()


class Report:
    def __init__(self, name: str):
        self.name, self.lines = name, []

    def __call__(self, *a):
        s = " ".join(str(x) for x in a)
        print(s, flush=True)
        self.lines.append(s)

    def save(self, data: dict, stem: str | None = None):
        RESULTS.mkdir(exist_ok=True)
        stem = stem or self.name
        (RESULTS / f"{stem}_{TODAY}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
        (RESULTS / f"{stem}_output.txt").write_text("\n".join(self.lines) + "\n")
        print(f"\nsaved results/{stem}_{TODAY}.json and results/{stem}_output.txt")


def table(rows: list[list], head: list[str]) -> str:
    cols = [head] + [[str(c) for c in r] for r in rows]
    w = [max(len(r[i]) for r in cols) for i in range(len(head))]
    fmt = lambda r: "  ".join(c.ljust(w[i]) if i == 0 else c.rjust(w[i]) for i, c in enumerate(r))
    return "\n".join([fmt(head), fmt(["-" * x for x in w])] + [fmt(r) for r in cols[1:]])
