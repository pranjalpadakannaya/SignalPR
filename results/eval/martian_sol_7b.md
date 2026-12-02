# Evaluation: martian

50 PRs · 158 real known issues · LLM Qwen/Qwen2.5-Coder-7B-Instruct · judge llm · 1 repeat(s) · 2026-12-01 18:09

| System | Precision | Recall | F1 (95% CI) | Sev-weighted recall | Recall@3 | Comments / real issue |
|---|---:|---:|---:|---:|---:|---:|
| SignalPR (full) | 0.077 | 0.114 | 0.092 (0.056–0.130) | 0.119 | 0.082 | 13.06 |
| Single-prompt LLM (same model) | 0.126 | 0.234 | 0.164 (0.125–0.209) | 0.263 | 0.146 | 7.95 |
| – verifier | 0.022 | 0.278 | 0.042 (0.031–0.052) | 0.263 | 0.089 | 44.48 |
| – self-consistency | 0.061 | 0.259 | 0.099 (0.074–0.128) | 0.249 | 0.127 | 16.34 |
