# Reproduction and platform notes

## Checks and viewer

Use Python 3.10+ from the root. No third-party Python library is needed for algorithms/tests; Node.js is only for the JavaScript check.

```sh
python -m unittest discover -s tests -v
node tests/test_demo_filters.js
python -m picking --algorithm nn+2opt+reinsert+segment-dp --budget-seconds 0.2
python -m demo --port 8765
```

Open http://127.0.0.1:8765/ and stop with Ctrl+C. The viewer reads the committed full-study files and four `*-additional.jsonl` files. Recalculation never overwrites them.

## Measurement boundaries

Candidate-only measurements exclude shared preprocessing from search time. Full requests include input validation, preparation, NN safety route, search and path reconstruction/validation. Offline policies add feature extraction and selection, including duplicated preparation in this prototype. Do not directly compare these latency measures.

The [original protocol](08-role-b-experiments.md) gives generation, development, training, evaluation and report commands. Use fresh output paths. The historical source fingerprint guards the exact training/evaluation code, not just the Git revision: changing code, native paths or line endings may trigger it. Never bypass it to claim unchanged reproduction.

The historical full-study code checkpoint is `9c03abd7e3da0dbaa55c2bf06c297071a2dcf9c8` in the preserved Git history, before the newer route methods were added. Use a separate checkout of that checkpoint to reproduce the original candidate set and frozen-policy study. Running training on the current expanded candidate set is a new study and can produce a different fixed method or rule. Current saved-data inspection and the fixed two-stage rerun below do not require evaluating a copied historical rule.

```sh
python -m experiments.two_stage results/two-stage-rerun
```

The frozen large-task script creates a new output directory. The timing-repeat script writes a fixed `results/two-stage-repeat` path; use a separate checkout and fresh output rather than overwrite the archive. The convergence follow-up includes its own frozen source and [instructions](../verification/reinsertion-convergence/README.md).

## Platform constraints

Historical timings used macOS ARM/Python 3.13.5; the supplementary convergence check used Windows/Python 3.12.2. Different hardware, load and versions affect time.

The imported memory sampler uses Unix-only `resource` and cannot run on Windows. A prior patch used `GetProcessMemoryInfo`/`PeakWorkingSetSize`, but was reverted upstream and is not claimed restored here. Core routing and ordinary benchmarks do not depend on this sampler. Peak RSS describes the whole process, not DP buffers or a hard cap; OS interpretations differ.

Deadlines are cooperative. Finalization can exceed budget, early interruption may leave no route, and a returned NN fallback is not a successful exact search.

## Static export

```sh
python -m demo.export_static public
python -m http.server 8767 --directory public
```

The exporter requires a new directory and complete records. Static pages replay saved results only. `vercel.json` is an export configuration, not proof of a working or authorized deployment.
