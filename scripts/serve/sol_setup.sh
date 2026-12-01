#!/bin/bash
# One-time setup on a Sol login node (issues #9, #12). Work in /scratch, not home (home quota).
#   cd /scratch/$USER && git clone https://github.com/pranjalpadakannaya/SignalPR.git && cd SignalPR
#   git checkout dev/pranjal      # has the PR-Agent baseline until it is merged to main
#   bash scripts/serve/sol_setup.sh
# Three environments: PR-Agent pins its own litellm and vLLM pins torch, so they cannot share one.
#   signalpr  eval harness and the project        vllm    model server (sol_vllm.sbatch)
#   pragent   PR-Agent (Python >= 3.12, installed from GitHub: the PyPI release is stale)
set -euo pipefail
module load mamba/latest

mamba create -n signalpr python=3.12 -y
source activate signalpr && pip install -r requirements.txt && conda deactivate

mamba create -n vllm python=3.11 -y
source activate vllm && pip install vllm && conda deactivate

mamba create -n pragent python=3.12 -y
source activate pragent && pip install "git+https://github.com/qodo-ai/pr-agent.git" && conda deactivate

# Martian (dev set). The loader needs a GitHub token; easier: copy the file from a laptop that has it:
#   scp data/benchmarks/martian/prs.jsonl <asurite>@login.sol.rc.asu.edu:/scratch/<asurite>/SignalPR/data/benchmarks/martian/
if [ ! -f data/benchmarks/martian/prs.jsonl ]; then
  echo "NOTE: data/benchmarks/martian/prs.jsonl is missing. scp it (see above) or: export GITHUB_TOKEN=<your own>; python -m benchmarks download martian"
fi
echo "setup done. Next: mkdir -p logs && sbatch scripts/serve/sol_vllm.sbatch"
