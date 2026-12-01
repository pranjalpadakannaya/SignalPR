#!/bin/bash
# One-time setup on a Sol login node (issue #9). Creates three environments, because PR-Agent pins its own
# litellm and vLLM pins torch:
#   vllm      serves the model (sol_vllm.sbatch uses it)
#   signalpr  runs the eval harness
#   pragent   runs PR-Agent (needs Python >= 3.12; installed from GitHub, the PyPI release is stale)
# Run from the repo root:  bash scripts/serve/sol_setup.sh
set -euo pipefail
module load mamba/latest

mamba create -n vllm python=3.11 -y
source activate vllm && pip install vllm && conda deactivate

mamba create -n signalpr python=3.12 -y
source activate signalpr
pip install numpy pandas scipy scikit-learn lightgbm pyyaml langgraph langchain-core unidiff lizard ruff pytest httpx \
    pyarrow datasets huggingface_hub
conda deactivate

mamba create -n pragent python=3.12 -y
source activate pragent && pip install "git+https://github.com/qodo-ai/pr-agent.git" && conda deactivate

# Fetch the benchmarks here (login nodes have internet; compute nodes may not).
source activate signalpr
python -m benchmarks download martian
echo "setup done. Next: sbatch scripts/serve/sol_pr_agent.sbatch"
