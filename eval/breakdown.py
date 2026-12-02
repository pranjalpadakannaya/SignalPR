"""Break evaluation results down by PR size, language and author kind (issue #12).

    python -m eval.breakdown results/eval/martian_sol_7b.json results/eval/martian_single_prompt_sol_32b.json
    python -m eval.breakdown results/eval/*.json --out results/analysis/breakdown.md

Reads the `per_pr` rows that `python -m eval` already saves, so it needs no model and no benchmark data.
Rows from repeated runs are pooled. Small groups are shown with their PR count: read them with care.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from eval.metrics import _pool

DIMENSIONS = {"size_bucket": "by PR size", "language": "by language", "author_kind": "by author"}
SIZE_ORDER = ["xs", "s", "m", "l", "xl"]


def load_runs(paths: list[str]) -> list[dict]:
    """One entry per (file, system): label, model, benchmark and per-PR rows."""
    runs = []
    for p in paths:
        d = json.loads(Path(p).read_text())
        if "systems" not in d:
            continue
        model = (d.get("llm") or {}).get("model", "?").split("/")[-1]
        for name, s in d["systems"].items():
            rows = s.get("per_pr") or []
            if rows:
                runs.append({"file": Path(p).name, "system": name, "model": model, "bench": d.get("benchmark", "?"), "rows": rows})
    return runs


def group_metrics(rows: list[dict], key: str) -> dict[str, dict]:
    """Pooled metrics per value of `key`, plus the number of distinct PRs in the group."""
    groups = defaultdict(list)
    for r in rows:
        groups[str(r.get(key) or "unknown")].append(r)
    out = {}
    for g, rs in groups.items():
        m = _pool(rs)
        m["n_prs"] = len({r["id"] for r in rs})
        out[g] = m
    return out


def _order(key: str, groups) -> list[str]:
    if key == "size_bucket":
        return sorted(groups, key=lambda g: SIZE_ORDER.index(g) if g in SIZE_ORDER else 99)
    return sorted(groups)


def to_markdown(runs: list[dict]) -> str:
    lines = ["# Results by PR group", ""]
    by_context = defaultdict(list)
    for r in runs:
        by_context[(r["bench"], r["model"])].append(r)
    for (bench, model), rs in sorted(by_context.items()):
        lines += [f"## {bench} · {model}", ""]
        for key, title in DIMENSIONS.items():
            per_system = {f'{r["system"]}': group_metrics(r["rows"], key) for r in rs}
            groups = _order(key, {g for m in per_system.values() for g in m})
            if len(groups) < 2:
                continue  # one group only: nothing to compare
            lines += [f"### {title.capitalize()[:3]}{title[3:]}", "", "| Group | PRs | " + " | ".join(f"{s} (F1 / P / R)" for s in per_system) + " |",
                      "|---|---:|" + "---:|" * len(per_system)]
            for g in groups:
                n = max((m[g]["n_prs"] for m in per_system.values() if g in m), default=0)
                cells = []
                for m in per_system.values():
                    x = m.get(g)
                    cells.append(f'{x["f1"]:.3f} / {x["precision"]:.3f} / {x["recall"]:.3f}' if x else "–")
                lines.append(f"| {g} | {n} | " + " | ".join(cells) + " |")
            lines.append("")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("results", nargs="+", help="result JSON files from `python -m eval`")
    ap.add_argument("--out", help="write markdown here instead of printing")
    a = ap.parse_args(argv)
    md = to_markdown(load_runs(a.results))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(md + "\n")
        print(f"wrote {a.out}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
