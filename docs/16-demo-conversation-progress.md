# Demo behavior and development record

English submission summary of the original November 20, 2026 progress record. It is not a complete conversation transcript or proof that every UI path was checked.

## Saved data and filtering

- Development/evaluation groups and synthetic placement labels are explicit.
- Task maps display the selected task; an aggregate table covers all matching seeds, not just the displayed seed.
- F/H scenarios load matching paired tasks on the second map. A-H are overlapping descriptive views; I introduces the proposed pipeline.
- Distance/time aggregate medians use within-budget completed records. NN remains a baseline, never an assumed optimum.
- Animation illustrates aisle paths and visit order; it does not measure physical picking time.

## Recalculation

Local recalculation runs methods over the seeds matching other filters, reports progress and retains results in page memory. Cancellation waits for the active individual run and does not adopt an unfinished batch. Saved JSONL records remain unchanged. New measurements are labeled separately from the older archived measurements.

The default 0.2 s limit applies per task-method request, not to the entire UI batch. Checks are cooperative. Beta affects Conveyor-Aware scoring and zero removes its destination term.

Four `*-additional.jsonl` files preserve the three newer methods separately from original full-study records. Their 24,300 rows cover 4,050 tasks, candidate/request modes and three methods. Different recording times/environments limit direct timing comparisons with the older rows.

## NN comparison provenance

Budgeted improvement statistics pair only tasks where both methods completed within budget. Full requests with a validated NN path after timeout can enter a separately labeled reference comparison with pair and NN-timeout counts. Candidate-only records do not provide the stored validated path for that reference.

The distinction prevents a feasible fallback from silently becoming a completed exact result. Code paths, filtering and comparison behavior have regression checks; those do not substitute for every browser/viewport/accessibility check.

## Local and static versions

Run `python -m demo` from the root, open http://127.0.0.1:8765/, stop with Ctrl+C. Python/data changes require a server restart. Use `--port 8766` for a busy port.

`python -m demo.export_static public` builds a new saved-results directory; the static interface cannot recalculate Python routes. Export fails on missing method records. Configuration for Vercel is preserved, but the original progress record reported a deployment permission problem. A build configuration does not establish that the deployment is live.

The published presentation companion is linked in the root README. Its availability and content are external to this checkout. Core source, all saved method rows and the final method explanation are available locally.

## Key files

[Server](../demo/__main__.py), [UI](../demo/index.html), [UI logic](../demo/app.js), [static export](../demo/export_static.py), [UI regression](../tests/test_demo_filters.js), [two-stage method](15-two-stage-improvement.md).
