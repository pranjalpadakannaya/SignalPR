#!/bin/bash
# vLLM + the PR-Agent baseline on Martian, in one job on a Sol A100 (issue #9). No tunnel needed.
#   mkdir -p logs
#   MODEL=Qwen/Qwen2.5-Coder-32B-Instruct PRESET=qwen-32b TAG=32b sbatch scripts/serve/sol_pr_agent.sbatch
#   MODEL=Qwen/Qwen2.5-Coder-7B-Instruct  PRESET=qwen-7b  TAG=7b  sbatch scripts/serve/sol_pr_agent.sbatch
# Result: results/eval/martian_pr_agent_<TAG>.json (+ .md). Log it afterwards with `python -m tracking log`.
#SBATCH -J signalpr-pragent
#SBATCH -p public
#SBATCH -q public
#SBATCH -G a100:1
#SBATCH -C a100_80
#SBATCH -c 8
#SBATCH --mem=64G
#SBATCH -t 0-08:00
#SBATCH -o logs/pragent.%j.out
#SBATCH -e logs/pragent.%j.err

set -euo pipefail
MODEL="${MODEL:-Qwen/Qwen2.5-Coder-32B-Instruct}"
PRESET="${PRESET:-qwen-32b}"
TAG="${TAG:-32b}"
PORT="${PORT:-8000}"
BENCH="${BENCH:-martian}"
export HF_HOME="${HF_HOME:-/scratch/$USER/hf}"
mkdir -p "$HF_HOME" logs results/eval
module load mamba/latest

# 1. serve the model (--max-model-len has headroom over PR-Agent's 16k prompt budget plus the reply)
source activate vllm
vllm serve "$MODEL" --host 127.0.0.1 --port "$PORT" --served-model-name "$MODEL" \
  --max-model-len 32768 --gpu-memory-utilization 0.92 --seed 0 --disable-log-requests \
  > "logs/vllm.$SLURM_JOB_ID.log" 2>&1 &
VLLM_PID=$!
trap 'kill $VLLM_PID 2>/dev/null || true' EXIT
conda deactivate

for i in $(seq 1 120); do   # up to 20 min: the first run downloads the weights
  curl -s -o /dev/null "http://127.0.0.1:$PORT/v1/models" && break
  kill -0 $VLLM_PID 2>/dev/null || { echo "vLLM died; see logs/vllm.$SLURM_JOB_ID.log"; exit 1; }
  sleep 10
done
curl -s "http://127.0.0.1:$PORT/v1/models" | head -c 200; echo

# 2. run the eval
source activate pragent; export SIGNALPR_PR_AGENT_BIN="$(which pr-agent)"; conda deactivate
source activate signalpr
export SIGNALPR_LLM_PRESET="$PRESET" SIGNALPR_LLM_BACKEND=vllm SIGNALPR_LLM_BASE_URL="http://127.0.0.1:$PORT/v1"
python -m eval --bench "$BENCH" --profile core --systems "PR-Agent (open source)" \
  --out "results/eval/${BENCH}_pr_agent_${TAG}.json"
echo "done: results/eval/${BENCH}_pr_agent_${TAG}.json"
