# Reinsertion local optimality and an additional Segment DP pass

Archived follow-up produced on November 26, 2026. The script, raw JSONL, source snapshot, example and summary are copied from that local check; packaging does not rerun or strengthen its timing claims.

## Question and result

Does Segment DP still improve a route after repeated one-location reinsertion cannot shorten it?

| Pipeline | Mean route distance | Median total time in this Windows check |
|---|---:|---:|
| Two reinsertion passes | 227.042963 m | 7.60 ms |
| Original one pass + Segment DP | 226.637037 m | 8.81 ms |
| Reinsertion until no improvement | 227.042963 m | 7.14 ms |
| Then Segment DP | 226.613333 m | 8.92 ms |

All 1,350 two-pass routes match the converged routes in visit order. Additional Segment DP improves 89, ties 1,261, worsens none: **0.429630 m mean saving**, thirty-seed bootstrap interval **0.325926-0.542222 m**.

Convergence sweep counts are 1,154 tasks needing one, 182 needing two and 14 needing three, **including a final no-change sweep**. An exhaustive certificate checks the final one-location relocation neighborhood. Eighty-one small tasks cross-check the certificate by full route recomputation and the isolated Segment DP operation against the production combined operation. The example proof independently enumerates all relocations of a 160 m route before Segment DP reduces it to 148 m.

## Files

- `verify.py`: targeted experiment and summary code.
- `source/`: frozen upstream routing/generator modules from commit `870e2c1242156668b1eebe21ddfeaafb2dd1bc2e`.
- `records.jsonl`: every task and its four measured pipelines, orders, paths and certificates.
- `summary.json`: aggregate/size results, bootstrap, environment and per-source SHA-256 hashes.
- `example-proof.json`: full-route relocation enumeration for one additional-improvement example.

## Reproduce without overwriting the archive

Create a new directory, copy **only** `verify.py` and its `source/` directory into it, then run the copied script. It writes `records.jsonl` and `summary.json` next to itself and refuses an existing records file. For example, from the repository root in PowerShell:

```powershell
New-Item -ItemType Directory results/convergence-rerun
Copy-Item verification/reinsertion-convergence/verify.py results/convergence-rerun/verify.py
Copy-Item verification/reinsertion-convergence/source results/convergence-rerun/source -Recurse
python results/convergence-rerun/verify.py
```

Python 3.10+ and its standard library suffice. Leave the original archive intact.

## Interpretation limits

Seeds 3000-3029 were already inspected. This answers a targeted follow-up, not a fresh held-out test. The method uses a 10 s safety timeout, not strict 200 ms truncation; all 5,400 observed full-pipeline runs happened below 200 ms. Certification costs are outside algorithm timing, timings are not repeated and they belong to Windows/Python 3.12.2. The convergence version can stop early and was not shown too slow in this sample. No global-optimality, always-two-pass, novelty or field-productivity claim follows.
