# Fork CI pilot (isolated, advisory)
The original main branch and its merge queue rules are unchanged. This base
branch is only for the zhfeng fork's dedicated fork-ci-pilot/* demo branches.
The observer checks an exact push SHA and the canonical workflow blob, then
reports advisory evidence. Matching a workflow blob is not proof that the
contributor-controlled code/tests are trustworthy. An independent trusted
metadata-only demo checks the actual candidate merge's numeric data.
No privileged job checks out or executes fork code, reads artifacts, or uses
custom credentials. Neither status currently changes main's required checks.

## Real GitHub Actions results (2026-12-29)

| Scenario | PR | Fork run | Advisory evidence | Trusted numeric check |
| --- | --- | --- | --- | --- |
| Passing head `511a8a0` | [#10](https://github.com/deer-flow/merge-queue-playground/pull/10) | [success](https://github.com/zhfeng/merge-queue-playground/actions/runs/52486642364) | success | success |
| Failing test | [#11](https://github.com/deer-flow/merge-queue-playground/pull/11) | [failure](https://github.com/zhfeng/merge-queue-playground/actions/runs/52486654535) | failure | failure |
| Replaced test command | [#12](https://github.com/deer-flow/merge-queue-playground/pull/12) | [success](https://github.com/zhfeng/merge-queue-playground/actions/runs/52486681928) | failure (workflow blob mismatch) | failure |
| Missing run, valid data | [#13](https://github.com/deer-flow/merge-queue-playground/pull/13) | zero runs for exact SHA (deliberate skip) | failure after bounded wait | success |
| Updated #10 head `f4984e5`, no fresh test | [#10](https://github.com/deer-flow/merge-queue-playground/pull/10) | zero runs for new exact SHA | failure | failure |

- [Four-case observer](https://github.com/deer-flow/merge-queue-playground/actions/runs/52486882361) completed; successful jobs wrote the individual success/failure statuses. Normal observation jobs took 8–11 seconds. Missing result took 75 seconds including bounded polling.
- [Stale-head observer](https://github.com/deer-flow/merge-queue-playground/actions/runs/52487076756) completed; the old SHA retained its success, but the new SHA had no statuses until the observer evaluated it, then both statuses were failure.
- The initial event-driven observer was tested on the isolated base branch, but GitHub now loads pull_request_target workflow definitions from the default branch. See [GitHub's change](https://blog.github.com/changelog/2025-11-07-actions-pull_request_target-and-environment-branch-protections-changes/). A trusted push branch therefore drove these two runs. Automatic PR-event reconciliation remains untested; it requires a separately reviewed default-branch workflow or another trusted trigger.
- A matching workflow blob and green fork run are advisory only. A contributor can change scripts/tests while leaving the workflow unchanged. The independent toy numeric check is not a production security gate. For real merging, use independent trusted workflow verification and full/current-base merge-group checks. Missing and pending should be distinct in production, with bounded reconciliation and explicit fallback.
- The main SHA and existing required checks/merge queue settings were verified unchanged. All four pilot PRs remain drafts; none should be merged.

## Phase 2: PR event and retry

This proposal installs only the metadata-only observer on playground main.
It listens to PR activity targeting fork-ci-pilot-base from the existing
zhfeng fork and provides a manually triggered reconciliation on main only.
The existing main CI and merge queue protection are unchanged.
The observer binds event and live PR head/base, reports missing versus
running versus completed evidence separately, and verifies the candidate
merge's parents. It never executes fork-controlled code or artifacts.
The two pilot statuses remain advisory and are not required merge checks.
