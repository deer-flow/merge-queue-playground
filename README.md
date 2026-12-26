# Merge Queue Playground

A disposable, isolated GitHub Merge Queue experiment, not a DeerFlow extension.

The baseline has capacity 10 and demand 5. Each demo PR passes on that baseline:
- A lowers capacity to 6.
- B raises demand to 8.
- The combined change fails (8 > 6).

## Exercise
1. Wait for both PR Combination CI checks to pass. Both PRs are authored by the demo owner, so this isolated playground deliberately requires zero independent approvals. Production must require independent reviews.
2. On PR A, comment `/merge <full current head SHA>`. Once A is queued, do the same for B while A's merge-group CI runs.
3. The trusted default-branch `issue_comment` workflow validates the demo owner's numeric identity, exact current head, repository, branch and hold labels. It adds `ready-for-merge` for visibility and calls GitHub enqueue; it never checks out or executes PR-controlled code.
4. Observe the queue and Actions: A can merge, B's combination must fail and be removed. The 60-second delay in merge-group CI is only for observation.
5. If the Actions token cannot enqueue, use the native Merge when ready button instead. Never bypass the queue and do not force-merge B. Fix the demand, then reauthorize the precise new head.

The display label alone cannot authorize a merge, and it may remain visible after a head changes; the command is bound to the exact head. No deployments, secrets, packages, releases, or production resources are involved.
