# Evaluation: reviewbench (test_subset)

25 PRs · 352 real known issues · LLM Qwen/Qwen2.5-Coder-32B-Instruct · judge lexical · 3 repeat(s) · 2026-12-02 10:51

| System | Precision | Recall | F1 (95% CI) | Sev-weighted recall | Recall@3 | Comments / real issue |
|---|---:|---:|---:|---:|---:|---:|
| Code-analysis tools only | 0.080 | 0.050 | 0.062 (0.046–0.080) | 0.047 | 0.025 | 12.49 |
| – evidence collector | 0.217 | 0.078 | 0.114 (0.085–0.147) | 0.082 | 0.052 | 4.61 |
| – intent checker | 0.145 | 0.070 | 0.095 (0.074–0.120) | 0.072 | 0.031 | 6.88 |
| – risk ranker | 0.140 | 0.093 | 0.112 (0.088–0.145) | 0.094 | 0.038 | 7.12 |
| – self-consistency | 0.142 | 0.164 | 0.152 (0.122–0.188) | 0.165 | 0.035 | 7.06 |
| – verifier | 0.096 | 0.229 | 0.135 (0.111–0.164) | 0.240 | 0.037 | 10.45 |
| SignalPR (full) | 0.143 | 0.097 | 0.115 (0.091–0.149) | 0.100 | 0.038 | 6.98 |
| SignalPR, ranked by change size | 0.136 | 0.090 | 0.108 (0.085–0.140) | 0.090 | 0.045 | 7.35 |
| Single-prompt LLM (same model) | 0.286 | 0.082 | 0.128 (0.097–0.161) | 0.085 | 0.070 | 3.49 |
