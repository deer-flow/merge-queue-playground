# Fork CI pilot (isolated, advisory)
The original main branch and its merge queue rules are unchanged. This base
branch is only for the zhfeng fork's dedicated fork-ci-pilot/* demo branches.
The observer checks an exact push SHA and the canonical workflow blob, then
reports advisory evidence. Matching a workflow blob is not proof that the
contributor-controlled code/tests are trustworthy. An independent trusted
metadata-only demo checks the actual candidate merge's numeric data.
No privileged job checks out or executes fork code, reads artifacts, or uses
custom credentials. Neither status currently changes main's required checks.
