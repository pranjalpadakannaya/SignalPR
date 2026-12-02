# Evaluation: reviewbench (test_subset)

25 PRs · 352 real known issues · LLM Qwen/Qwen2.5-Coder-7B-Instruct · judge lexical · 3 repeat(s) · 2026-12-02 08:11

| System | Precision | Recall | F1 (95% CI) | Sev-weighted recall | Recall@3 | Comments / real issue |
|---|---:|---:|---:|---:|---:|---:|
| Code-analysis tools only | 0.073 | 0.043 | 0.054 (0.039–0.073) | 0.035 | 0.017 | 13.76 |
| – evidence collector | 0.209 | 0.044 | 0.072 (0.050–0.100) | 0.038 | 0.027 | 4.78 |
| – intent checker | 0.137 | 0.053 | 0.077 (0.054–0.102) | 0.050 | 0.031 | 7.29 |
| – risk ranker | 0.126 | 0.067 | 0.088 (0.062–0.119) | 0.060 | 0.027 | 7.92 |
| – self-consistency | 0.161 | 0.184 | 0.172 (0.136–0.213) | 0.186 | 0.036 | 6.22 |
| – verifier | 0.091 | 0.256 | 0.134 (0.109–0.162) | 0.263 | 0.035 | 11.01 |
| SignalPR (full) | 0.126 | 0.069 | 0.089 (0.065–0.120) | 0.062 | 0.027 | 7.96 |
| SignalPR, ranked by change size | 0.112 | 0.061 | 0.079 (0.058–0.106) | 0.054 | 0.024 | 8.91 |
| Single-prompt LLM (same model) | 0.159 | 0.062 | 0.090 (0.068–0.112) | 0.062 | 0.048 | 6.29 |
