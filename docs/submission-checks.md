# Submission packaging checks

Checked December 15, 2026 on Windows / Python 3.12.2. These checks package and inspect existing evidence; they are not a new optimization benchmark or field evaluation.

## Executed checks

- Python regression suite: **44 tests passed**.
- `node tests/test_demo_filters.js`: passed (exit 0).
- CLI smoke run of `nn+2opt+reinsert+segment-dp`: completed, validated route returned, `optimal=false` as expected.
- Full static export using committed tasks and all twelve methods' saved candidate/request records: completed for all thirty seeds and both modes. Output is temporary, not committed.
- `python tools/check_archive.py`: reaggregated 5,400 fresh-task rows / 1,350 tasks and 1,350 follow-up task records; mean savings match; all two-pass orders match converged orders; frozen follow-up source hashes match; no broken relative Markdown links.
- New savings graph generated directly from the saved summary and visually inspected. The presentation PDF is copied unedited.
- Git whitespace check passed, treating archive CRLF as line endings and preserving frozen source trailing blank lines for hash integrity. The imported routing, distance, graph, experiment and analysis production modules were not modified.

## Small packaging changes

One test now explicitly reads exported HTML as UTF-8, fixing a Windows cp949 decoding failure. The static demo's local-download link points to this final snapshot. A stale historical document link is redirected to the English overview. `.DS_Store` is excluded from the submitted tree.

The first HTTP test attempt was also affected by an inherited SSL key-log environment setting pointing to an inaccessible machine-specific path. The successful run cleared that variable only in the test process. No certificate verification was disabled and the application was not modified for that environment artifact.

## Not established by these checks

- The original macOS performance measurements were not rerun during packaging.
- The Windows memory sampler remains unsupported in the imported implementation; the earlier patch is not claimed restored.
- Historical source fingerprints may reject the current expanded code or native Windows paths. See reproduction notes for the original full-study checkpoint.
- Browser automation across every UI path/viewport, and anonymous access to the external video/demo, were not independently verified. Presentation links are the provided URLs; check sharing permissions before submission.
- Reported LMS experiments beyond the archived convergence follow-up are not promoted to independently reproduced claims without their source and raw artifacts.
