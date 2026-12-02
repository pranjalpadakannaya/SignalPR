# Evaluation: martian

50 PRs · 158 real known issues · LLM Qwen/Qwen2.5-Coder-32B-Instruct · judge llm · 1 repeat(s) · 2026-12-02 10:53

| System | Precision | Recall | F1 (95% CI) | Sev-weighted recall | Recall@3 | Comments / real issue |
|---|---:|---:|---:|---:|---:|---:|
| Code-analysis tools only | 0.042 | 0.063 | 0.050 (0.019–0.090) | 0.061 | 0.019 | 23.90 |
| – evidence collector | 0.128 | 0.241 | 0.167 (0.126–0.205) | 0.233 | 0.158 | 7.82 |
| – intent checker | 0.133 | 0.234 | 0.170 (0.127–0.212) | 0.222 | 0.114 | 7.51 |
| – risk ranker | 0.109 | 0.259 | 0.154 (0.118–0.191) | 0.260 | 0.127 | 9.15 |
| – self-consistency | 0.093 | 0.443 | 0.153 (0.124–0.182) | 0.452 | 0.158 | 10.79 |
| – verifier | 0.048 | 0.513 | 0.088 (0.069–0.109) | 0.537 | 0.076 | 20.86 |
| SignalPR (full) | 0.118 | 0.278 | 0.166 (0.127–0.207) | 0.294 | 0.146 | 8.45 |
| SignalPR, ranked by change size | 0.114 | 0.272 | 0.161 (0.127–0.196) | 0.274 | 0.095 | 8.74 |
