# DEF-0183: on a push of a new branch with no task, aieos-checks collects only the tip commit

- Status: done
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-1450-m8-stage-8-the-specification-push-and-a-ci-limit-def-0183-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8946 and the decision that approves the records commit
- Decision group: A (a change under .github/ needs its own decision, A66)
- Blocks v0.1: no (the push of main collects every new commit when the previous tip is an ancestor, and the push scripts scan every pushed commit)
- Scheduled in: with the next change of .github/workflows/aieos-checks.yml

## What
In the step "Collect the pushed commits and their changed paths" (.github/workflows/aieos-checks.yml:494-506), with no task and a new branch (BEFORE all zeros), commits.txt holds `git rev-parse HEAD` alone. The pattern checks that read it (SEC-001 to SEC-003 over the pushed commits, GOV-003 evaluator paths, OPS-002) do not look at earlier commits of the same push, and the run still succeeds. Seen on 2026-12-05: run 47494480837 on spec/rev-22-7-5 (two commits) covered only 324a6478, not 80cd1e32.

If this is not done: a branch run can pass while an earlier commit of the push holds a finding that those steps would report.

## Why deferred
A workflow change is its own decision (A66); the main push collects all new commits.

## Resume when
With the next change of .github/workflows/aieos-checks.yml.

## Depends on
Nothing.

## Log
- 2026-12-05: opened (session 3f15befe; D-8946). Until then a branch push of more than one commit with no task is split, or the earlier commits are pushed to their own branch first (D-8946, D-8947).
- 2026-12-05 (session 3f15befe; TASK-218, commit e52bdbd4f11b2c259ca8b9f993d78eb9e015946e, docs/runs/TASK-218-acceptance.md; decided by: decision agent (A41, A51, A66), D-8973, D-8978 and the decision that approves this records commit): closed, done: CI revision 43 makes the Collect step take every pushed commit that main does not hold, or the tip when there is none, when there is no task and no usable previous tip. Shown by trials on Windows (a new branch with two commits lists both); on Linux the changed path first runs on a records branch push (the acceptance's limit L1).
