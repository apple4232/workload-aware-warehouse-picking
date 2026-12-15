# Post-presentation verification and claim boundaries

The presentation and the original papers/results are not silently rewritten by later checks. Follow-up questions distinguish what was already demonstrated, what was tested afterward and what remains open.

## Archived follow-up: reinsertion local optimality

The original large-task experiment compared two reinsertion passes with one pass followed by Segment DP. It did not certify that additional reinsertion could not help. The November 26, 2026 check in [verification/reinsertion-convergence](../verification/reinsertion-convergence/README.md) addresses exactly that question.

On the same 1,350 tasks, two-pass orders matched the relocation-local-optimum orders. Segment DP then improved 89 and tied 1,261, with mean saving 0.429630 m and seed-group interval 0.325926-0.542222 m. Conditional mean saving among the 89 improvements is about 6.52 m. The converged-plus-segment pipeline is 0.023704 m shorter on average than the original one-pass-plus-segment pipeline; this is a different comparison from its 0.429630 m saving versus converged reinsertion alone.

The maximum of three convergence sweeps includes the final no-change confirmation; no task gained further distance reduction after two sweeps. Final local-optimality certificates enumerate every single relocation. A separate fully enumerated example confirms 160 m -> 148 m with no improving single relocation beforehand.

This certifies a neighborhood property of those routes, not a globally optimal route, nor a theorem that two passes always suffice. It reuses previously inspected seeds. Timings use Windows/Python 3.12.2, one run per method/task, randomized order, a 10 s safety timeout and no 200 ms stopping-policy enforcement. Certification cost is outside pipeline timing. Do not compare these numbers directly with historical macOS medians.

## Other Q&A topics

The following questions are valuable but their later reported LMS figures are not supported here by newly imported raw runs and source. They are documented as reported follow-up topics, not independently reproduced numerical claims:

- Does caching/indexing distances reduce DP search time, given that Dijkstra preprocessing already existed?
- How often do thirteen/fourteen-location tasks finish under a particular budget, rather than assuming the fitted 13.5 split is a hard boundary?
- Does first securing NN + 2-opt then attempting DP with remaining budget beat a fixed count threshold, and at what response-time cost?
- Do alternate window sizes/strides, changed operation order, or another aisle geometry improve results? Testing all settings and picking the shortest is not the same as learning a pre-solve configuration selector.

Before adding their numeric claims, preserve workload generation, code/configuration, per-task results, environment, repeated timing where relevant, and the actual training/evaluation boundary.

## Clarifications retained from review

- A 312 m route displayed after DP timeout is an NN fallback, not the DP optimum.
- Large-task savings by size are differences from NN + 2-opt, not evidence that larger orders have shorter absolute routes.
- A change in item placement is not generally equivalent to changing S. Both a per-task endpoint and the neighbors outside a local window must be described correctly.
- Repeated reinsertion and NN are different operations. A relocation local optimum need not be globally optimal.
- Operational relevance needs a justified time budget and physical model; synthetic distance savings alone are not a facility-wide productivity estimate.
