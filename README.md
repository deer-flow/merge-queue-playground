# Merge Queue Playground

A disposable, isolated GitHub Merge Queue experiment, not a DeerFlow extension.

The baseline has capacity 10 and demand 5. Each demo PR passes on that baseline:
- A lowers capacity to 6.
- B raises demand to 8.
- The combined change fails (8 > 6).

## Exercise
1. Wait for both PR Combination CI checks to pass. Both PRs are authored by the demo owner; GitHub does not permit self-approval, so this playground deliberately requires zero approvals. Production should require independent reviewers.
2. Add the `merge-ready` label to A and then B, while A is still in the queue. The isolated demo workflow accepts only the owner's label event on the two fixed same-repository branches and attempts to enqueue that precise head. If GitHub rejects the workflow token's queue access, use the native **Merge when ready** button instead.
3. Observe the merge queue and Actions: A can merge, B's combination must fail and be removed. The 60-second delay in merge-group CI is for observation only.
4. Do not bypass protections or force-merge B. Fix its demand and rerun CI, then reauthorize the new head.

The playground's label is a demo enqueue trigger, not an independent production authorization check. No deployments, secrets, packages, releases, or production resources are involved.
