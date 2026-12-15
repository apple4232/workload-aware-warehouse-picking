# Multi-picker extension: prototype and closure

The primary deliverable remains single-picker routing. A separate prototype considered ten/twenty workers, U-shaped boundary conveyor access, repeated tasks and pickup-zone waiting. Each next task starts at the previous unloading location. It combines batching, assignment and routing to minimize last-unloading completion time.

Handling times were modeled as 10/30 s per easy/wrapped unit, in a 40/60 mix, plus five seconds unloading. These are assumptions, not field measurements. A task cap counts request records, not units, unique shelf visits or physical basket capacity.

In the recorded default-layout/ten-picker/480-request case, cap24/balanced/NN-2opt-reinsertion improved makespan by about 3.84% (64.7 s/run) against cap12/spatial/NN. Most of the tested ladder's gain came from cap expansion, not an isolated 2-opt effect. Completion scheduling added about 0.845% in fixed mode and 2.912% in measured mode, but worsened twenty-picker/480-request cases by about 4.865% and 3.363%. The timing models differ and cannot be pooled.

Less travel/waiting did not consistently improve last-finisher time. Planning exceeded the 15 s criterion in some cases, reaching about 79.4 s in a measured large-layout condition. Evaluation seeds were reused, identical-input timing was not repeated, and LNS propagation consistency remained unresolved. Basket capacity and physical aisle collision/detour effects were omitted.

PR #7 was closed **without merging**. The preserved 2,280 records are not independent workloads. Its 88-test result does not certify later single-picker changes or erase model/implementation limitations.

- [Complete original archive](https://github.com/apple4232/Team_A3_Algorithm-project/blob/project-expansion/docs/20-expansion-study-record.md)
- [Prototype code](https://github.com/apple4232/Team_A3_Algorithm-project/tree/project-expansion/simulation)
- [Closure PR](https://github.com/apple4232/Team_A3_Algorithm-project/pull/7)

Code and raw extension results remain in that repository instead of being mixed into this executable. Resuming requires consistency checks, physical constraints, reduced planning cost, frozen settings, new seeds and repeated timing.
