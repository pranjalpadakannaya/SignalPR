# What the runs show (issue #12)

Sections 1 to 4 are the 7B Martian run. Section 5 adds the 32B runs and ReviewBench (3 repeats).

## Summary

- **Wider coverage.** Before verification the pipeline has the highest recall of any system in all four settings (Martian 32B 0.513 vs the single prompt's 0.361; ReviewBench 32B 0.229 vs 0.082).
- **The verifier cuts noise.** On Martian it removes about 78% of comments at 32B and 88% at 7B and raises precision from 0.048 to 0.118 (32B) and 0.022 to 0.077 (7B).
- **Level with a single prompt on held-out data.** On ReviewBench the full pipeline is within noise of the single prompt at both sizes. Without the agreement rule it scores 0.172 vs 0.090 at 7B (intervals do not overlap); that variant is an ablation, so it is a lead to confirm.
- **Ahead of code analysis, and robust at 7B.** It scores above code-analysis tools in all four settings and keeps working at 7B where PR-Agent does not (ReviewBench 0.089 vs 0.007).
- **Where the single prompt leads.** Martian F1, at both sizes (32B 0.294 vs 0.166, a clear gap). The loss happens in filtering, so the proposal's hypothesis that the pipeline beats a single prompt on F1 is not supported in our setup. Loosening the agreement rule is the next experiment.

The sections below give the evidence and the intervals.

Martian dev set, 50 PRs, Qwen2.5-Coder-7B-Instruct (bf16, vLLM on Sol), LLM judge, 1 run. These are
observations from one run, so treat them as leads to test, not conclusions. The groups are small
(3 to 20 PRs).

## 1. At 7B the verifier's cost is concentrated on large PRs

Real issues found (true positives) and comments posted, by PR size:

| PR size | Known issues | – verifier | – self-consistency | SignalPR (full) | Single-prompt |
|---|---:|---:|---:|---:|---:|
| xs (4 PRs) | 10 | 4 / 131 | 5 / 34 | 4 / 23 | 4 / 20 |
| s (12) | 28 | 12 / 447 | 14 / 162 | 7 / 55 | 7 / 59 |
| m (20) | 61 | 16 / 768 | 14 / 269 | 5 / 72 | 13 / 112 |
| l (11) | 48 | 11 / 457 | 8 / 153 | **1 / 57** | 13 / 80 |
| xl (3) | 11 | 1 / 154 | 0 / 52 | 1 / 28 | 0 / 23 |

Without the verifier, the pipeline's candidates contain 11 real issues on large PRs, and the full
pipeline keeps 1. The share kept falls with PR size: all 4 of 4 on xs, 7 of 12 on s, 5 of 16 on m, 1 of 11 on l.
Removing only self-consistency recovers part of it (8 on l), so the verifier's "must appear in most of
the samples" rule is the likeliest cause: a 7B model samples different comments on a long diff, so
real comments rarely agree across samples. This matches the proposal's idea of the verifier but not
its effect at 7B.

To test (needs Sol, dev set only): keep a comment seen in at least 1 of 3 samples when it is
tool-backed or quotes the changed line; compare F1 and precision against the current rule.

## 2. At 7B the single prompt leads on Martian, mostly on medium and large PRs

F1 0.164 (CI 0.125–0.209) vs 0.092 (0.056–0.130). On xs and s the two are close (0.27 vs 0.24, 0.16
vs 0.17); the gap opens from m upwards, which is consistent with finding 1.

## 3. The verifier does its job: precision

Without it, the pipeline posts about 39 comments per PR at 0.022 precision. With it, 4.7 comments at 0.077.
Dropping it is the wrong fix; loosening its agreement rule is the one to test.

## 4. PR-Agent

At 7B it returns no issues on 30 of 50 PRs (F1 0.048). At 32B it is close to single-prompt on
medium and large PRs and clearly behind on xs and s. On ReviewBench (25-PR subset) its recall is very low:
0.004 at 7B and 0.056 at 32B.

## 5. With the 32B model and on ReviewBench

All numbers are Qwen2.5-Coder bf16 on vLLM. Martian: 50 PRs, 1 run. ReviewBench: 25-PR test subset, 3 repeats.
Intervals are 95% bootstrap CIs over PRs; where they overlap, treat the gap as unproven.

| System | Martian 7B | Martian 32B | ReviewBench 7B | ReviewBench 32B |
|---|---:|---:|---:|---:|
| Single-prompt LLM | 0.164 | **0.294** | 0.090 | 0.128 |
| SignalPR (full) | 0.092 | 0.166 | 0.089 | 0.115 |
| – verifier | 0.042 | 0.088 | 0.134 | 0.135 |
| – self-consistency | 0.099 | 0.153 | 0.172 | 0.152 |
| – intent checker | 0.071 | 0.170 | 0.077 | 0.095 |
| – evidence collector | 0.053 | 0.167 | 0.072 | 0.114 |
| – risk ranker | 0.073 | 0.154 | 0.088 | 0.112 |
| Ranked by change size | 0.075 | 0.161 | 0.079 | 0.108 |
| Code-analysis tools only | 0.011 | 0.050 | 0.054 | 0.062 |

- **Single-prompt is ahead of SignalPR at both sizes on Martian.** At 32B it is 0.294 (0.231 to 0.358) vs 0.166 (0.127 to 0.207), a clear gap. On ReviewBench the two are within noise (0.128 vs 0.115 at 32B, 0.090 vs 0.089 at 7B). So the full pipeline does not beat a single prompt in our setup.
- **The verifier trades recall for precision, and on Martian the trade pays.** Removing it gives recall 0.513 and precision 0.048 on Martian 32B (full: 0.278 and 0.118), and F1 falls. On ReviewBench removing it raises F1 slightly (0.135 vs 0.115, overlapping intervals).
- **The verifier keeps more real issues at 32B.** True positives kept by the full pipeline vs the no-verifier candidates: xs 6/8, s 10/17, m 14/34, l 13/21 (7B on l: 1/11). The loss on large PRs is much smaller at 32B, which fits the idea that a larger model's samples agree more often. This is consistent with the explanation in finding 1 but does not test it.
- **The agreement rule is the most promising thing to loosen.** On ReviewBench, removing it gives the best F1 of the SignalPR variants at both sizes (0.172 vs 0.089 at 7B, 0.152 vs 0.115 at 32B), but the intervals overlap with the full system. On Martian the effect is small at 32B (0.153 vs 0.166).
- **The intent checker, evidence collector and risk ranker show no measurable effect on F1.** Removing any of them moves F1 by at most 0.021 on Martian 32B and on ReviewBench 32B, inside the intervals. Ranking by change size gives about the same F1 as the risk ranker. On Martian 32B the risk ranker has the higher recall@3 (0.146 vs 0.095), which is the one hint that it helps ranking; ReviewBench does not show it (0.038 vs 0.045).
- **Code-analysis tools alone are the weakest system** everywhere (F1 0.01 to 0.06), with 12 to 24 comments per real issue. SignalPR scores above them in all four settings, so the LLM stages add value over static analysis.

## 6. Follow-up: the verifier as a filter on the single prompt's comments

Finding 5 left one idea that touches only filtering: run the single prompt's comments through SignalPR's
verifier and ranker (system "Single-prompt + SignalPR verifier"). It was fixed before any result was seen and
has no tunable setting. Each run scored the plain single prompt and the new system on the same cached model
reply, so every difference comes from the filter. Files: `martian_sv_*.json`, `reviewbench_test_subset_*_sv.json`.

| Setting | Single-prompt F1 (P / R) | + verifier F1 (P / R) | Real issues kept |
|---|---|---|---:|
| Martian 7B | 0.149 (0.114 / 0.215) | 0.123 (0.133 / 0.114) | 18 of 34 |
| Martian 32B | 0.297 (0.249 / 0.367) | 0.303 (0.297 / 0.310) | 49 of 58 |
| ReviewBench 7B | 0.096 (0.158 / 0.069) | 0.074 (0.271 / 0.043) | 45 of 73 |
| ReviewBench 32B | 0.126 (0.285 / 0.080) | 0.117 (0.354 / 0.070) | 74 of 85 |

- **Precision rises in all four settings, to the highest of any system we ran (Martian 7B by a small margin), and recall falls in all four.** F1 is lower in three and level on Martian 32B (0.303 vs 0.297, intervals almost identical).
- **The filter costs fewer real issues with the bigger model:** it keeps 53% (7B) and 84% (32B) of them on Martian, 62% and 87% on ReviewBench.
- **A filter-only change does not raise F1.** It moves the system along the precision-recall trade-off, which suits a team that wants fewer and more trustworthy comments. Why a real issue is dropped (quote not on the line, no tool finding, unchanged line) was not examined; the result files do not keep drop reasons.

Charts: `results/figures/`. Tables by group: `results/analysis/breakdown.md`.
