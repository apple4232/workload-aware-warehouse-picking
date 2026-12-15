# Experiment overview

The experiment work converts the routing implementation into a repeatable comparison: generate seeded tasks, extract workload features, benchmark exact/heuristic candidates, fit rules on development groups, freeze them, evaluate held-out groups and report both route quality and completion costs.

The original full study contains 4,050 tasks, split 2,025/2,025 by seed-group parity. Candidate-only and full-request measurements have different timing boundaries. Failure status, actual returned method and NN fallback provenance remain distinct.

The fitted count/numeric/pattern rules were the same DP-versus-NN+2-opt split. Extra features showed no additional benefit in this one-split class. That finding does not establish their universal irrelevance. [Method](08-role-b-experiments.md) and [results](09-role-b-results.md).

The later large-task comparison and post-presentation relocation check use different task/measurement stages: [two-stage study](15-two-stage-improvement.md), [follow-up](post-presentation-verification.md).
