# Workload-Aware Warehouse Picking

**A3 team project: final submission and reproducible research snapshot.**

[Presentation video](https://drive.google.com/file/d/1-xmgqgTwKIK-8sQXdgv6diA5KNJoIU7X/view) | [Presentation slides](assets/presentation.pdf) | [Published demonstration](https://warehouse-picking-lab-demo.didtlcks0228.chatgpt.site/) | [Run locally](#run-the-project) | [Original development repository](https://github.com/apple4232/Team_A3_Algorithm-project)

The project began with a question from hands-on outbound picking: when one worker collects items from several shelves and finishes at a conveyor, should every task use the same routing algorithm? We compare exact and heuristic methods, learn a simple selection rule, and improve large-task routes with reinsertion followed by short-window dynamic programming.

This repository preserves the team's original Git history through [`Sichan` at `870e2c1`](https://github.com/apple4232/Team_A3_Algorithm-project/tree/870e2c1242156668b1eebe21ddfeaafb2dd1bc2e), then adds submission documentation and an archived post-presentation check. It is a team deliverable, not a claim of sole authorship. [Provenance and contributions](docs/provenance.md)

## What improved?

| Study | Comparison | Observed result | Scope |
|---|---|---|---|
| Local improvement | NN + 2-opt versus NN | **7.43% mean per-task relative distance reduction** | 2,025 held-out candidate comparisons |
| Algorithm selection | Count rule versus fixed NN + 2-opt | **1.426 m shorter per task**, about **0.85%** of baseline mean distance | 2,025 held-out tasks; 15 seed groups |
| Large-task improvement | Reinsertion then Segment DP versus reinsertion twice, both after NN + 2-opt | **0.406 m shorter per task**; seed-group 95% interval **0.290-0.527 m** | 1,350 fresh tasks; 30 seed groups |
| Post-presentation check | Segment DP after reinsertion reaches a relocation local optimum | **0.430 m further reduction**; 89/1,350 tasks improved | Reuses large-task seeds; supplementary evidence |

These have different comparison sets and aggregation rules. **Do not add the improvements.** Distances describe synthetic aisle routes, not measured field productivity or physical picking time.

## Problem and model

A task starts at `S`, visits every required location in `P`, and ends at conveyor `C`, without returning to `S`. Several requested units at one shelf share a visit: `n` counts **distinct locations**, not units. Each task is assumed to fit in one basket.

The fixed warehouse has ten vertical aisles, 40 m long and 4 m apart, joined at `y = 0, 20, 40 m`. Its graph has **210 nodes, 227 undirected edges and 180 shelf locations**, with `C = (36,0)`. Distances follow walkable aisle centerlines, never shortcuts through shelves. This is a controlled synthetic picking zone inspired by operations, not a replica of a Coupang facility. Storage, layout, batching and routing interact in actual systems; the initial model isolates routing and task characteristics.[1][2]

### Two separate questions

```text
Fixed warehouse + task (S, P, C)
    -> validate inputs and consolidate duplicate requests
    -> Dijkstra: shared shortest distances and path predecessors
    -> visit-order algorithm and optional local improvement
    -> reconstruct and validate the actual aisle path
    -> distance, stage timings, execution status and fallback provenance
```

**Dijkstra answers how far apart locations are; it does not choose their complete visit order.** Candidate-only comparisons share a prepared distance table. Full-request measurements include their own preparation and final path checks.

## Algorithms and trade-offs

| Method | Role | Guarantee or limitation |
|---|---|---|
| Given Order | Preserve input visit order | Basic reference, no optimality guarantee |
| Exhaustive Search | Enumerate visit permutations | Exact if completed; factorial growth |
| Subset DP | Reuse visited-set / last-location subproblems | Exact if completed; `O(n^2 * 2^n)` time, `O(n * 2^n)` array storage |
| Nearest Neighbor (NN) | Choose the nearest unvisited location | Fast initial route; may be suboptimal |
| Conveyor-Aware plus/minus | Minimize `d(current,p) +/- beta*d(p,C)` | Neither direction guarantees improvement |
| 2-opt | Reverse an internal route segment | Local improvement; S/C fixed; deadline/evaluation limits |
| Reinsertion | Remove each location and test insertion positions | One-location neighborhood; one pass need not reach a local optimum |
| Segment DP | Exactly reorder a short window | Exact only with its outside neighbors fixed; whole-route method remains heuristic |

Subset DP adapts Held-Karp's sequencing approach.[3] Classical warehouse-specific exact algorithms exploit particular layouts; their guarantees do not automatically apply to arbitrary aisle graphs.[4]

### Why test a plausible heuristic?

On a straight aisle, take `S=8`, required locations `{1,9}`, and `C=0`. NN produces `8 -> 9 -> 1 -> 0`, distance **10**. CA-plus with coefficient 1 can choose `8 -> 1 -> 9 -> 0`, distance **24**. Favoring conveyor-near items early can leave an expensive return trip. 2-opt repairs this example, without making that heuristic universally best.

We implement both score directions and test them. With beta 0.5, CA-minus + 2-opt beat NN + 2-opt on 282 evaluation tasks, tied 1,357 and lost 386; its routes were about **0.99 m longer on average**. [Detailed results](docs/09-role-b-results.md)

## Workload and fair comparison

The environment stays fixed while tasks vary. Features can be correlated; a synthetic pattern is not a real-world classification of orders.

| Feature | Definition |
|---|---|
| `n` | Number of distinct required locations |
| `dispersion` | Mean shortest aisle distance between required-location pairs |
| `start_mean` | Mean distance from S to required locations |
| `conveyor_mean` | Mean distance from required locations to C |
| `pattern` | Item-placement label, not warehouse geometry |

The original study has **4,050 tasks**: nine sizes (`3,5,7,8,10,12,15,20,50`), five placement conditions (three base patterns and a mirrored pair), three starts and thirty seed groups. Even seeds 100-128 are development; odd seeds 101-129 are evaluation: **2,025 tasks each**. Random-stow-like means uniform sampling here, not a company's actual storage policy.

Related seed variants stay in the same split. Rules are fitted on development data and frozen before evaluation; a source fingerprint guards compatibility. Methods run in randomized order and returned routes are validated. Bootstrap intervals resample seed groups, not correlated individual tasks. The 0.2 s budget and beta 0.5 are exploratory settings, not an operational SLA. [Full protocol](docs/08-role-b-experiments.md)

## Result 1: select exact methods where they finish

DP completed all 1,350 evaluation tasks up to twelve locations, timed out on all 225 fifteen-location tasks, and hit configured size guards at twenty and fifty. Exhaustive Search and DP agreed on all **675** tasks where both completed.

The learned rule is `n <= 13.5 -> DP; otherwise NN + 2-opt`. **13.5 is a fitted split between observed sizes 12 and 15, not a universal computational boundary.** The original archived study did not contain sizes 13 and 14.

| Policy on the same 2,025 tasks | Mean distance | Median full-policy time | Within-budget completions |
|---|---:|---:|---:|
| Fixed NN + 2-opt | 168.290 m | 2.41 ms | 2,025/2,025 |
| Count rule | 166.864 m | 3.47 ms | 2,025/2,025 |

Mean paired saving is **1.426 m**, with a 95% seed-group interval **1.229-1.630 m**. It improved 295 tasks, tied 1,730 and worsened none in this set. Gains came from small tasks; both policies use the same large-task branch.

Adding numeric features or the pattern label produced the same split. There was no extra gain **in this dataset and one-split model class**, not proof that spatial features are useless. Choosing a method before solving is different from selecting the best result after running all candidates.[5]

![Completed-task median distance by location count](results/full/eval-candidate.svg)

The plot contains **completed candidate medians**, excluding failures from distance statistics. Read it alongside [attempt/completion counts](results/full/eval-candidate-summary.json). It is not the mean-distance policy table above.

## Result 2: combine complementary local improvements

The proposed pipeline is **NN -> 2-opt -> one reinsertion pass -> one Segment DP sweep**. A window contains six consecutive visits; the predecessor and successor **outside** it stay fixed. Windows advance by three and include the last window. Entry/exit costs count, and only full-route decreases are accepted.

The frozen experiment uses **1,350 fresh tasks**: seeds 3000-3029, sizes 15/20/50, five placement conditions and three starts. Earlier full-study item-set duplicates were checked.

| Pipeline | Mean distance | Median full-request time | p95 full-request time |
|---|---:|---:|---:|
| NN + 2-opt | 228.317 m | 2.47 ms | 7.73 ms |
| + one reinsertion pass | 227.111 m | 2.71 ms | 9.09 ms |
| + two reinsertion passes | 227.043 m | 2.92 ms | 10.45 ms |
| + reinsertion then Segment DP | **226.637 m** | **3.44 ms** | **11.26 ms** |

All **5,400 runs** completed within the recorded 200 ms budget. The proposed method saved **1.680 m** versus NN + 2-opt and **0.406 m** versus reinsertion twice, with a **0.290-0.527 m** seed-group interval for the latter. The difference between time medians is approximately **0.52 ms**. A separate 60-task, ten-repeat, four-method timing sample recorded 2,400 completions and no budget exceedance.

![Mean distance savings versus NN + 2-opt for four large-task pipelines](assets/two-stage-distance.svg)

Timings were recorded on macOS ARM / Python 3.13.5. Average superiority does not imply winning every task, a strict real-time deadline, optimal window settings or a novel algorithm family. [Method, data and repeated timings](docs/15-two-stage-improvement.md)

## Post-presentation check: after reinsertion stops improving

The original two-pass comparison did **not** certify relocation local optimality. A later Windows check reused those 1,350 tasks, repeated reinsertion until a full sweep made no improvement, and separately checked every one-location relocation. All two-pass routes matched the final routes in visit order.

Segment DP then improved **89 tasks**, tied **1,261** and worsened none: mean further saving **0.430 m**, seed-group interval **0.326-0.542 m**. One fully enumerated example improves from 160 m to 148 m although no single relocation helps.

This is **supplementary verification on inspected seeds**, not fresh independent evaluation. Its safety timeout was 10 s; no observed run exceeded 200 ms, but it did not test a strict 200 ms stopping policy. Certification overhead is outside pipeline timing, and timings were not repeated. [Archived source, script and records](verification/reinsertion-convergence/README.md) | [Q&A evidence boundaries](docs/post-presentation-verification.md)

## Why stop the multi-picker extension?

A separate prototype studied U-shaped conveyor access, repeated tasks, batching, assignment and pickup-zone waiting. Some conditions improved, others worsened, and planning costs exceeded the declared budget. Less distance or waiting does not automatically shorten the last worker's completion time. Physical capacity, fresh evaluation, repeated timing and some LNS propagation checks remained unresolved.

PR #7 was **closed without merging**; this is research potential, not the default scheduler in this submission. [Extension summary](docs/extension-summary.md) | [Full original archive](https://github.com/apple4232/Team_A3_Algorithm-project/blob/project-expansion/docs/20-expansion-study-record.md)

## Run the project

Python 3.10+ and the standard library are sufficient for routing, tests and the demo. Historical environment versions remain in the result metadata. Node.js is only needed for the JavaScript regression check.

```sh
git clone https://github.com/apple4232/workload-aware-warehouse-picking.git
cd workload-aware-warehouse-picking
python -m unittest discover -s tests -v
node tests/test_demo_filters.js
python -m picking --algorithm nn+2opt+reinsert+segment-dp --budget-seconds 0.2
python -m demo
```

Open **http://127.0.0.1:8765/**, or use `python -m demo --port 8766`. Stop with Ctrl+C. Local recalculation leaves archived records intact. Animation illustrates a route, not walking time. The linked published demo is a separate presentation companion and may not include later checks.

To rerun the frozen experiment, choose a **new** output directory:

```sh
python -m experiments.two_stage results/two-stage-rerun
```

For a static saved-results build, run `python -m demo.export_static public`, then `python -m http.server 8767 --directory public`. This version cannot execute Python recalculations. [Reproduction and platform details](docs/reproduction.md)

## Limitations

- One synthetic warehouse; no measured field-productivity claim.
- The selector is evaluated offline. The ordinary runner takes an explicit algorithm; a combined selector including the proposed method has not been evaluated end to end.
- Policy evaluation duplicates some preparation. Candidate search time is not full-policy latency.
- Deadlines are cooperative. A fallback does not make an interrupted exact search successful or optimal; early timeouts may return no route.
- The preserved `experiments/memory.py` imports Unix-only `resource`, so **the memory sampler does not run on Windows**. Core routing does. A separately tested patch was reverted upstream and is not silently claimed restored here.
- Saved rule fingerprints include native paths/source bytes. Windows paths, CRLF and real code changes can trigger the guard; do not bypass it to claim historical reproduction.
- Window size 6, stride 3, beta and the budget are exploratory settings. Reported later sweeps without archived raw evidence are kept separate from validated claims.

## Evidence map

| Location | Contents |
|---|---|
| `picking/` | Graph, shared distances, routing and request execution |
| `experiments/`, `analysis/` | Generation, measurements, training and reporting |
| `results/full/` | Original workload, development/evaluation records and frozen rules |
| `results/two-stage-fresh/`, `results/two-stage-repeat/` | Fresh-task comparison and timing repeat sample |
| `verification/reinsertion-convergence/` | Supplementary verification and frozen source |
| `demo/`, `tests/` | Local/static viewer and regression checks |
| `docs/` | English methods, results, provenance and historical checkpoints |

Historical documents retain their dated scope; an early 'planned' status is not the final state. [Document index](docs/README.md) | [Development and contribution areas](docs/provenance.md)

Submission packaging checks: **44 Python tests passed**, JavaScript regression passed, full saved-data static export completed, and archive reaggregation/local-link checks passed. These are code/data checks, not repeated historical performance measurements. [Check record and remaining limits](docs/submission-checks.md)

## References

1. Coupang. *The Secrets of the WMS Logistics Technology That Powers Coupang.* [Official background](https://www.coupang.jobs/kr/life-at-coupang/coupang-news/%EC%BF%A0%ED%8C%A1%EC%9D%84-%EC%9B%80%EC%A7%81%EC%9D%B4%EB%8A%94-wms-%EB%AC%BC%EB%A5%98-%EA%B8%B0%EC%88%A0%EC%9D%98-%EB%B9%84%EB%B0%80/). Motivation, not validation of our dimensions or algorithms.
2. de Koster, R., Le-Duc, T., & Roodbergen, K. J. (2007). *Design and control of warehouse order picking: A literature review.* EJOR, 182(2), 481-501. [DOI](https://doi.org/10.1016/j.ejor.2006.07.009).
3. Held, M., & Karp, R. M. (1962). *A Dynamic Programming Approach to Sequencing Problems.* J. SIAM, 10(1), 196-210. [DOI](https://doi.org/10.1137/0110015).
4. Ratliff, H. D., & Rosenthal, A. S. (1983). *Order-Picking in a Rectangular Warehouse: A Solvable Case of the Traveling Salesman Problem.* Operations Research, 31(3), 507-521. [DOI](https://doi.org/10.1287/opre.31.3.507).
5. Kerschke, P., Hoos, H. H., Neumann, F., & Trautmann, H. (2019). *Automated Algorithm Selection: Survey and Perspectives.* Evolutionary Computation, 27(1), 3-45. [DOI](https://doi.org/10.1162/evco_a_00242).
