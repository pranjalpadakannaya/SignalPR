# SignalPR
A Code Review Agent That Learns from Real Reviewers Which Comments Matter

SignalPR reviews pull requests with an LLM pipeline: it checks the PR against its intent, gathers
evidence (tests, static tools, call sites), runs specialist reviewers, verifies each comment, and
ranks the result by file risk, learned from what real reviewers comment on. It is evaluated against
single-prompt and PR-Agent baselines on two code-review benchmarks.

## Repository layout

| Path | What it is | Issue |
|---|---|---|
| `benchmarks/` | Martian (dev) and ReviewBench (test) loaded into one `PRExample` format, repo checkout | #4, #5 |
| `risk/` | File-level risk model trained on AIDev: which files reviewers comment on | #10 |
| `tools/` | Shared static-analysis runners (Ruff, ESLint, Semgrep, Lizard, built-in rules) and a diff parser | #10 |
| `agent/` | Review pipeline (intent → evidence → specialists → verifier → risk ranker), baselines, CLI; shared LLM client (`llm_client.py`) | #2, #11 |
| `scripts/serve/` | Serving Qwen-Coder with vLLM (ASU Sol) or Ollama (laptop / Kaggle); Sol setup and PR-Agent run scripts | #2, #9 |
| `eval/` | Evaluation harness: systems, baselines, ablations, metrics, LLM judge; `eval.breakdown` splits results by PR size, language and author | #7, #12 |
| `baselines/` | PR-Agent baseline (single-prompt and tools-only live in `agent/` and `eval/`) | #8, #9 |
| `tracking/` | `python -m tracking log`: saves every run under `results/runs/` and in the shared results sheet | #3 |
| `prompts/`, `configs/` | Versioned prompt files and an example run config | #3 |
| `app/` | Web dashboard (React) and GitHub App webhook | #13 |
| `notebooks/` | Kaggle notebook for serving the model | #2 |
| `results/` | Committed metrics and figures: `eval/` (result tables), `runs/` (logged runs + `runs.tsv`), `analysis/` (breakdowns), `risk/` | |
| `tests/` | `pytest` suite, one folder per package | |

Not committed (git-ignored): `data/` (datasets), `repos/` (checked-out benchmark repos), `models/`
(trained models), `.cache/` (LLM response cache), `.venv/`.

## Setup

Requires **Python 3.10–3.12** (the pinned numpy 1.26 has no wheels for newer versions), git, and the
GitHub CLI.

```bash
git clone https://github.com/pranjalpadakannaya/SignalPR.git && cd SignalPR
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
gh auth login        # or: export GITHUB_TOKEN=...   (needed to download the benchmarks)
```

macOS only: LightGBM needs OpenMP (`brew install libomp`). Without it, the risk model falls back to
scikit-learn.

PR-Agent (the open-source baseline) needs Python 3.12 or newer, so it lives in its own environment:
`pip install "git+https://github.com/qodo-ai/pr-agent.git"`, then set `SIGNALPR_PR_AGENT_BIN` to its
binary ([baselines/README.md](baselines/README.md)).

Run every command from the repository root.

## Quick start

**Benchmarks** ([benchmarks/README.md](benchmarks/README.md))
```bash
python -m benchmarks download martian reviewbench   # ~5 min → data/benchmarks/
python -m benchmarks stats martian reviewbench      # check counts against the published numbers
python -m benchmarks checkout martian --id <pr id>  # repo at the PR's head → repos/
```
```python
from benchmarks import load_benchmark
dev = load_benchmark("martian", purpose="tune")       # tune on this
test = load_benchmark("reviewbench", purpose="eval")  # final evaluation only
```

**Risk model and tool runners** ([risk/README.md](risk/README.md))
```bash
python -m risk download && python -m risk mine && python -m risk train && python -m risk report
```
Or copy `models/risk_model.joblib` from the team drive and call `risk.predict_risk(files, pr)`.

**Review a PR** ([agent/README.md](agent/README.md))
```bash
python -m agent review --sample flask-user-search            # demo PR; tool evidence only without a model
python -m agent review --url https://github.com/owner/repo/pull/123
```

**Evaluate** ([eval/README.md](eval/README.md))
```bash
python -m eval --bench martian --repeats 3                    # DEV set
python -m eval --bench reviewbench --subset test_subset       # TEST set, frozen config only
```

**Log a run and break it down** ([tracking/README.md](tracking/README.md))
```bash
python -m tracking log results/eval/martian.json --prompt-version v1 --notes "what this run was for"
python -m eval.breakdown results/eval/martian*.json --out results/analysis/breakdown.md   # by PR size, language, author
```

**Web app** ([app/README.md](app/README.md))
```bash
python -m app        # http://localhost:8000
```

**LLM serving and client** ([scripts/serve/README.md](scripts/serve/README.md))
```bash
bash scripts/serve/ollama_local.sh          # laptop, Qwen2.5-Coder 7B
sbatch scripts/serve/sol_vllm.sbatch        # ASU Sol, vLLM
```
```python
from agent.llm_client import LLMClient, LLMConfig
llm = LLMClient(LLMConfig.from_preset("qwen-7b", backend="ollama"))
```

## Running the experiments (ASU Sol)

Every scored run uses full-precision (bf16) Qwen2.5-Coder served by vLLM on a Sol A100, so all systems
share the same model; Ollama's 4-bit models are only for smoke tests. Setup and job scripts:
[scripts/serve/README.md](scripts/serve/README.md) and [baselines/README.md](baselines/README.md).
Sol needs the ASU VPN (`sslvpn.asu.edu/2fa`) and Duo. Class jobs use
`-A class_cse57268549fall2026 -q class -p public` (2 jobs per user, 1 day at most). Run several
`python -m eval` sessions at once against one server (use one `SIGNALPR_LLM_CACHE_DIR` per session on
node-local `/tmp`, because SQLite on the shared filesystem corrupts under concurrent writers).
`--repeats N` gives each repeat its own seed, so repeats are not replays of the cache.

## Results so far

F1 for every system, from `python -m eval` on Sol (Qwen2.5-Coder bf16 on vLLM). Martian is the dev set
(50 PRs, `--profile core`, LLM judge = the reviewer model, 1 run). ReviewBench is the test set
(25-PR `test_subset`, lexical judge, 3 repeats). Compare systems only within one column. The full tables
(precision, recall, CIs) are in `results/eval/`, the run sheet is `results/runs/runs.tsv`, and breakdowns
by PR size, language and author are in `results/analysis/breakdown.md`.

| System | Martian 7B | Martian 32B | ReviewBench 7B | ReviewBench 32B |
|---|---:|---:|---:|---:|
| SignalPR (full) | 0.092 | 0.166 | 0.089 | 0.115 |
| – verifier | 0.042 | 0.088 | 0.134 | 0.135 |
| – intent checker | 0.071 | 0.170 | 0.077 | 0.095 |
| – evidence collector | 0.053 | 0.167 | 0.072 | 0.114 |
| – self-consistency | 0.099 | 0.153 | 0.172 | 0.152 |
| – risk ranker | 0.073 | 0.154 | 0.088 | 0.112 |
| SignalPR, ranked by change size | 0.075 | 0.161 | 0.079 | 0.108 |
| Code-analysis tools only | 0.011 | 0.050 | 0.054 | 0.062 |
| Single-prompt LLM (same model) | 0.164 | 0.294 | 0.090 | 0.128 |
| PR-Agent (open source) | 0.048 | 0.252 | 0.007 | 0.094 |
| Single-prompt + SignalPR verifier | 0.123 | 0.303 | 0.074 | 0.117 |

What the table shows:

- **Wider coverage, then a filter.** Before verification the pipeline has the highest recall of any system in all four settings. The verifier turns that into a short review: on Martian it cuts the comment count 4.5 to 8 times and raises precision from 0.048 to 0.118 (32B) and from 0.022 to 0.077 (7B).
- **Level with a single prompt on the held-out test set.** On ReviewBench the full pipeline is within noise of the single prompt at both sizes, and without the agreement rule it reaches 0.172 against 0.090 at 7B (intervals do not overlap). That variant is an ablation, so it is a lead to confirm.
- **Ahead of code analysis, and robust at 7B.** SignalPR scores above the code-analysis tools in all four settings, and at 7B it keeps working where PR-Agent does not (ReviewBench 0.089 vs 0.007).
- **Where the single prompt leads.** On Martian the single prompt has the higher F1 at both sizes, clearly at 32B (0.294 vs 0.166). The loss happens in filtering: the verifier keeps 41% of the real issues in the pipeline's candidates at 7B and 54% at 32B. The proposal's hypothesis that the pipeline beats a single prompt on F1 is therefore not supported in our setup, and loosening the agreement rule is the next experiment.
- **Verifier on the single prompt's comments.** Running the single prompt's own comments through SignalPR's verifier (last row, scored on the same model replies as the plain single prompt) gives the highest precision of any system in all four settings, at a recall cost, and F1 is level on Martian 32B and lower elsewhere. Against the plain single prompt scored on the same replies (F1 0.149, 0.297, 0.096, 0.126 in the four columns) the change is −0.026, +0.006, −0.022 and −0.009, so the table's single-prompt row differs slightly because those runs were repeated.

What the ablations suggest, with the intervals, is in `results/analysis/findings.md`.
