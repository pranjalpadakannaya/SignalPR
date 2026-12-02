"""Charts from the saved evaluation results (issue #12): F1 per system with 95% CI, and F1 by PR size.

    python -m eval.charts results/eval/martian_*.json results/eval/rb_sub_*.json --out results/figures

One pair of PNGs per (benchmark, model). Only runs in full-precision vLLM are comparable with each
other: pass the files you mean to compare.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from eval.breakdown import SIZE_ORDER, group_metrics, load_runs  # noqa: E402

COLORS = ["#2a6fdb", "#e8743b", "#3aa675", "#8f5bd6", "#c9a227", "#d6457a", "#6b7280", "#1b9aaa", "#8c564b", "#111827"]


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def _f1_with_ci(rows: list[dict]) -> tuple[float, float, float]:
    """Pooled F1 and a 95% bootstrap interval over PRs."""
    import numpy as np

    from eval.metrics import _pool

    point = _pool(rows)["f1"]
    ids = sorted({r["id"] for r in rows})
    by = {i: [r for r in rows if r["id"] == i] for i in ids}
    rng = np.random.default_rng(0)
    boots = [
        _pool([r for i in rng.choice(ids, len(ids)) for r in by[i]])["f1"] for _ in range(500)
    ]
    return point, float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))


def f1_chart(runs: list[dict], title: str, path: Path) -> None:
    runs = sorted(runs, key=lambda r: -_f1_with_ci(r["rows"])[0])
    fig, ax = plt.subplots(figsize=(7.5, 0.55 * len(runs) + 1.4))
    for i, r in enumerate(runs):
        f, lo, hi = _f1_with_ci(r["rows"])
        ax.barh(i, f, xerr=[[f - lo], [hi - f]], color=COLORS[i % len(COLORS)], capsize=3, height=0.6)
        ax.text(hi + 0.005, i, f"{f:.3f}", va="center", fontsize=9)
    ax.set_yticks(range(len(runs)), [r["system"] for r in runs], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlabel("F1 (bars: 95% bootstrap CI over PRs)")
    ax.set_title(title, fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def size_chart(runs: list[dict], title: str, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for i, r in enumerate(runs):
        g = group_metrics(r["rows"], "size_bucket")
        xs = [s for s in SIZE_ORDER if s in g]
        ax.plot(xs, [g[s]["f1"] for s in xs], marker="o", label=r["system"], color=COLORS[i % len(COLORS)])
    ax.set_xlabel("PR size (xs = smallest)")
    ax.set_ylabel("F1")
    ax.set_title(title + " (groups hold 3 to 20 PRs)", fontsize=11)
    ax.legend(fontsize=8, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("results", nargs="+")
    ap.add_argument("--out", default="results/figures")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    groups: dict[tuple, list[dict]] = {}
    for r in load_runs(a.results):
        groups.setdefault((r["bench"], r["model"]), []).append(r)
    for (bench, model), rs in groups.items():
        name = _slug(f"{bench}-{model}")
        f1_chart(rs, f"{bench}: F1 per system ({model})", out / f"{name}-f1.png")
        size_chart(rs, f"{bench}: F1 by PR size ({model})", out / f"{name}-f1-by-size.png")
        print(f"wrote {name}-f1.png and {name}-f1-by-size.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
