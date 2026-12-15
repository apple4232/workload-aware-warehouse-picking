# Reinsertion followed by Segment DP for large picking tasks

Source study: November 2026. This is an English restatement of the original A3 method/results document; translation does not constitute a new experiment.

## Method

Starting from the shared shortest-distance table:

1. Generate an NN route and improve it with 2-opt.
2. Process each location in the starting order once. Remove it, compare all insertion slots and accept a shorter whole route.
3. Exactly reorder windows of up to six consecutive visits with subset DP. Fix the predecessor/successor **outside** each window, including entry/exit costs. Advance by three and include the last window.
4. Accept only full-route decreases. Retain the last accepted order on interruption and reconstruct/validate its aisle path in the request runner.

S and C stay fixed. Duplicate and endpoint requests follow `Task` rules. A short task has one window; a DP resource-limited window is skipped with its termination reason recorded. Interruption during preparation may leave no feasible path. Cooperative checkpoints do not guarantee a strict execution-time ceiling.

The comparison replaces the second stage after one reinsertion pass: either another reinsertion pass or Segment DP. The original experiment did not establish relocation local optimality; see the separate later check.

## Fresh-task comparison

Seeds 3000-3029, sizes 15/20/50, five placement conditions and three starts yield 1,350 tasks. Item-set overlap with the original full study was checked. All thirty seed groups assess fixed methods; there is no new selector training in this dataset. Four methods run in randomized order with 200 ms full-request budgets.

| Method after NN + 2-opt | Mean distance | Median full-request time | p95 |
|---|---:|---:|---:|
| No further improvement | 228.317 m | 2.47 ms | 7.73 ms |
| Reinsertion once | 227.111 m | 2.71 ms | 9.09 ms |
| Reinsertion twice | 227.043 m | 2.92 ms | 10.45 ms |
| Reinsertion then Segment DP | 226.637 m | 3.44 ms | 11.26 ms |

All 5,400 runs completed with no recorded budget exceedance on macOS ARM/Python 3.13.5. Mean saving is 1.680 m versus NN + 2-opt and 0.406 m versus reinsertion twice; the latter's thirty-group bootstrap 95% interval is 0.290-0.527 m. By sizes 15/20/50, saving versus NN + 2-opt is 2.204/1.964/0.871 m. These are full-route savings, not distances of a single window. All proposed routes were no longer than the initial route and the one-pass reinsertion result; that is not a per-task dominance claim over two passes.

## Repeat timing sample

Sixty fixed tasks (twenty per size) were run ten times with each of the four methods, shuffling order at every repetition. All 2,400 runs completed below the recorded budget and repeated distances matched. Median/p95 full-request times in ms were 2.41/7.57 (NN + 2-opt), 2.64/8.95 (one pass), 2.84/10.15 (two passes), and 3.34/11.13 (proposed).

This repeat sample assesses timing stability on selected tasks, not a replacement for the thirty-group distance comparison. Main-table and repeat-table medians are separate measurements.

## Evidence and reproduction

- [Fresh raw requests](../results/two-stage-fresh/requests.jsonl) and [summary/environment](../results/two-stage-fresh/summary.json).
- [Repeated raw requests](../results/two-stage-repeat/requests.jsonl) and [summary](../results/two-stage-repeat/summary.json).
- [Main experiment](../experiments/two_stage.py), [repeat script](../experiments/two_stage_timing.py), [implementation](../picking/algorithms.py), [tests](../tests/test_two_stage.py).
- Run `python -m experiments.two_stage results/two-stage-rerun` with a fresh path.
- CLI: `python -m picking --algorithm nn+2opt+reinsert+segment-dp --budget-seconds 0.2`.

Scenario I in `python -m demo` compares reinsertion twice and the proposed method. The recorded illustration `101:20:random-stow-like:0` gives 248 m and 240 m; stored NN + 2-opt is 256 m. It illustrates one task, not the average effect.

## Interpretation and limits

Complementary short-window search can add an average distance improvement after one-location search. Its value must be weighed against extra computation. The study does not establish novelty, global optimality, optimal window/stride, other-layout generalization or an integrated policy that selects this method automatically. [Post-presentation relocation check](post-presentation-verification.md)
