"""Merge result files of the same benchmark into one (repeats or systems run in parallel sessions).

    python -m eval.merge results/eval/rb_7b_full_r*.json --out results/eval/reviewbench_test_subset_7b.json

Rows of the same system are pooled and the metrics and 95% CIs are recomputed over all repeats.
Files must share benchmark, subset, profile and model.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from eval.metrics import aggregate


def merge(results: list[dict]) -> dict:
    first = results[0]
    key = lambda r: (r.get("benchmark"), r.get("subset"), r.get("profile"), (r.get("llm") or {}).get("model"))  # noqa: E731
    for r in results[1:]:
        if key(r) != key(first):
            raise ValueError(f"cannot merge different setups: {key(first)} vs {key(r)}")
    rows: dict[str, list[dict]] = {}
    seconds: dict[str, float] = {}
    for r in results:
        for name, s in r["systems"].items():
            rows.setdefault(name, []).extend(s["per_pr"])
            seconds[name] = seconds.get(name, 0.0) + s.get("seconds", 0.0)
    out = {k: v for k, v in first.items() if k not in ("systems", "skipped", "first_repeat")}
    out["repeats"] = max(len({x["rep"] for x in rs}) for rs in rows.values())
    out["systems"] = {n: aggregate(rs) | {"seconds": round(seconds[n], 1), "per_pr": rs} for n, rs in rows.items()}
    out["skipped"] = {k: v for r in results for k, v in r.get("skipped", {}).items()}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("results", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    from eval.run import to_markdown

    res = merge([json.loads(Path(p).read_text()) for p in a.results])
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1, default=float))
    out.with_suffix(".md").write_text(to_markdown(res))
    print(f"wrote {out} ({res['repeats']} repeat(s), {len(res['systems'])} system(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
