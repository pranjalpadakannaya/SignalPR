# baselines/ — PR-Agent (issue #9)

The open-source [Qodo PR-Agent](https://github.com/qodo-ai/pr-agent) `review` command, run **offline** on a
PR's diff (its `plain-diff` mode, no GitHub access) against the same Qwen server as every other system.
Its `key_issues_to_review` are converted to our `Comment` format (`baselines/pr_agent.py`), so it is scored
by the same `eval/` harness and logged by `tracking/`.

## Where to run it: ASU Sol (vLLM, full precision)

Run PR-Agent on the **same model and server as every other system** so scores compare: the full-precision
`Qwen/Qwen2.5-Coder-7B-Instruct` (and the 32B) served by vLLM on a Sol A100. Ollama's 4-bit `qwen2.5-coder:7b`
(laptop or Kaggle) gives different outputs, and the judge is the same model, so never compare across the two.

```bash
# once, on a Sol login node (needs the ASU VPN): clones into /scratch, builds the signalpr/vllm/pragent envs
cd /scratch/$USER && git clone https://github.com/pranjalpadakannaya/SignalPR.git && cd SignalPR
git checkout dev/pranjal                    # until this is merged to main
bash scripts/serve/sol_setup.sh
# copy Martian from a laptop that has it (it is git-ignored):
#   scp data/benchmarks/martian/prs.jsonl <asurite>@login.sol.rc.asu.edu:/scratch/<asurite>/SignalPR/data/benchmarks/martian/

mkdir -p logs && sbatch scripts/serve/sol_vllm.sbatch          # 7B; MODEL=Qwen/Qwen2.5-Coder-32B-Instruct for 32B
cat logs/vllm_endpoint.txt                                      # node=<node> port=8000

source activate pragent && export SIGNALPR_PR_AGENT_BIN=$(which pr-agent) && conda deactivate
source activate signalpr
export SIGNALPR_LLM_PRESET=qwen-7b SIGNALPR_LLM_BACKEND=vllm SIGNALPR_LLM_BASE_URL=http://<node>:8000/v1
python -m agent health                                          # must show "available": true
python -m eval --bench martian --profile core --systems "PR-Agent (open source)" \
    --out results/eval/martian_pr_agent_sol_7b.json
python -m tracking log results/eval/martian_pr_agent_sol_7b.json --prompt-version pr-agent-0.49 \
    --notes "#9, Qwen2.5-Coder-7B-Instruct bf16, vLLM on Sol A100"
scancel <jobid>                                                 # free the GPU
```

For 32B: serve with `MODEL=Qwen/Qwen2.5-Coder-32B-Instruct sbatch scripts/serve/sol_vllm.sbatch` and use
`SIGNALPR_LLM_PRESET=qwen-32b`; everything else is the same. `scripts/serve/sol_pr_agent.sbatch` does serve +
run in one job if you prefer. Add other systems to `--systems` to run them in the same session.

## Elsewhere (laptop or Kaggle, Ollama)

Works for smoke tests only: install PR-Agent into its own virtualenv (Python >= 3.12, from GitHub, not PyPI)
with `pip install "git+https://github.com/qodo-ai/pr-agent.git"`, set `SIGNALPR_PR_AGENT_BIN` to its binary,
run `bash scripts/serve/ollama_local.sh`, then the same `python -m eval ...` command with
`SIGNALPR_LLM_BACKEND=ollama`.

## Results (Martian, core profile, 50 PRs, LLM judge, 1 run, vLLM bf16 on a Sol A100)

| System | Model | Precision | Recall | F1 (95% CI) | Comments | PRs with no comments |
|---|---|---:|---:|---|---:|---:|
| PR-Agent 0.49 | Qwen2.5-Coder-7B-Instruct | 0.098 | 0.032 | 0.048 (0.011–0.090) | 51 | 30 |
| PR-Agent 0.49 | Qwen2.5-Coder-32B-Instruct | 0.264 | 0.241 | 0.252 (0.191–0.313) | 144 | 1 |
| Single-prompt (#8) | Qwen2.5-Coder-32B-Instruct | 0.248 | 0.361 | 0.294 (0.231–0.358) | 230 | 0 |

Run folders are in `results/runs/` (`runs.tsv`). The judge is the same model as the reviewer, so compare systems
only within one model. The 7B model often has PR-Agent list no issues at all (30 of 50 PRs); at 32B it almost never does.
PR-Agent's prompt budget is 14,000 tokens (`SIGNALPR_PR_AGENT_CTX`) because the server's context was 16,384.

## Notes

- PR-Agent keeps its own prompts, so there is no `prompts/` file; log its version as `--prompt-version pr-agent-<version>`.
- Replies are cached in `.cache/pr_agent/` (keyed by diff, model and settings); delete it or set
  `SIGNALPR_LLM_CACHE=refresh` to re-run.
- A PR where PR-Agent fails (bad YAML from a small model, timeout) scores as no comments and the error is
  kept in the run output, like the single-prompt baseline.
- PR-Agent sees only the patch (no repo checkout), the same view SignalPR's single-prompt baseline gets.
- ReviewBench is run at final-run time with the frozen config (`--bench reviewbench`).
