# Merge Queue Playground

A disposable, isolated GitHub Merge Queue experiment, not a DeerFlow extension or production repository.

## Verified workflow (current)

Use GitHub's native **Merge when ready** button on the pull request page. This is the supported way to express merge intent and enter the queue once the required checks are satisfied. The playground deliberately requires zero independent approvals because the demo owner authors the PRs; production must require independent review.

1. Open two independent PRs that pass their individual PR CI checks against the same starting baseline.
2. Click **Merge when ready** on PR A. While its merge-group validation runs, click **Merge when ready** on PR B.
3. Observe the merge queue and GitHub Actions. GitHub validates the actual combined candidate against the latest base branch and earlier queued changes. A passing candidate can merge automatically; a failing candidate is removed from the queue. The 60-second delay in merge-group CI is only for observation.
4. If a candidate fails, inspect its merge-group check and the PR's failure notification/retry gate. Fix the underlying problem before requesting merge again. Do not bypass the queue or force-merge a failing candidate.

**Ready for review** converts a draft PR into a regular PR; it is not the merge-queue action.

## Reproduced integration failures

The original demonstration ([PR A #1](https://github.com/deer-flow/merge-queue-playground/pull/1), [PR B #2](https://github.com/deer-flow/merge-queue-playground/pull/2)) used capacity 10 and demand 5. A lowered capacity to 6; B raised demand to 8. Each passed independently, but the combined change failed (8 > 6). A merged and B was removed from the queue.

A second demonstration used a real fork PR ([PR A #8](https://github.com/deer-flow/merge-queue-playground/pull/8), [PR B #6](https://github.com/deer-flow/merge-queue-playground/pull/6)). Their starting baseline was capacity 6 and demand 5; A lowered capacity to 5, B raised demand to 6. The combination failed and the fork PR was removed. These links are records of the completed experiments. To repeat the exercise, create fresh equivalent demo PRs against the current baseline.

## Experimental `/merge` command (not supported for automatic enqueue)

The trusted default-branch comment workflow is an experimental prototype. It checks the authorized demo owner's identity, full current head SHA, repository, branch, and hold labels, and may add `ready-for-merge` for visibility. It never checks out or executes PR-controlled code.

**In the experiments, commenting `/merge <full current head SHA>` did not reliably trigger merge-group CI through the Actions token.** A successful enqueue API response or a `ready-for-merge` label is not evidence that merge-group validation started. For now, click **Merge when ready** in the GitHub UI. Do not rely on the comment or the label to merge a PR.

Future work: investigate a safe, native-compatible way to express merge intent from an approved review or comment, especially where installing a GitHub App is impractical. Test exact-head authorization, duplicate events, fork PRs, and actual merge-group CI triggering before recommending automation. See the [upstream Merge Queue RFC #9862](https://github.com/bytedance/deer-flow/issues/9862) and [testing/CI strategy discussion #9898](https://github.com/bytedance/deer-flow/discussions/9898).

No deployments, secrets, packages, releases, or production resources are involved.
