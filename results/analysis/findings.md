# What the Martian runs show so far (issue #12)

Martian dev set, 50 PRs, Qwen2.5-Coder-7B-Instruct (bf16, vLLM on Sol), LLM judge, 1 run. These are
observations from one run, so treat them as leads to test, not conclusions. The groups are small
(3 to 20 PRs).

## 1. SignalPR loses its true positives on large PRs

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

## 2. Single-prompt beats SignalPR at 7B overall, and the gap is on medium and large PRs

F1 0.164 (CI 0.125–0.209) vs 0.092 (0.056–0.130). On xs and s the two are close (0.27 vs 0.24, 0.16
vs 0.17); the gap opens from m upwards, which is consistent with finding 1.

## 3. The verifier does its main job: precision

Without it, the pipeline posts about 39 comments per PR at 0.022 precision. With it, 4.7 comments at 0.077.
Dropping it is the wrong fix; loosening its agreement rule is the one to test.

## 4. PR-Agent

At 7B it returns no issues on 30 of 50 PRs (F1 0.048). At 32B it is close to single-prompt on
medium and large PRs and clearly behind on xs and s. On ReviewBench (25-PR subset) its recall is very low:
0.004 at 7B and 0.056 at 32B.

Charts: `results/figures/`. Tables by group: `results/analysis/breakdown.md`.
