# L-0054: Check each workflow's trigger against the branch name

Rule: Before a pre-registration of a CI result for a branch is written, read the `on:` trigger of every workflow in `.github/workflows/` and write down, for the exact branch name to be pushed, which workflows will run and how many runs there will be.

- Status: active
- Category: accuracy
- Binding: record only. Related: L-0004; decision D-8250.

## Pattern
The shape of the CI result was written before a push, with the run count taken from the main branch (two runs: aieos-checks and aieos-native). The branch `ci/rev38-previous-empty` was pushed, and only one run existed: aieos-native triggers on `push: branches: [main, 'task/**']` (aieos-native.yml :22-24) and does not run on a `ci/` branch.

## Occurrences
- 2026-12-02 (../History/2026-12/2026-12-02-1400-m8-stage-8-task-190-genesis-v5-and-the-governor-landed-def-0132-step-2-done-bd47a24b.md, session bd47a24b; CI revision 38, D-8250; mine): part A of the pre-registration expected two runs on the branch; one ran. The result was right and the wording of the expectation was wrong; the decision agent kept part A unamended and recorded the finding beside it.

## Why it happens
The expectation was copied from the main branch's shape and from the task branches (`task/**`), and the branch prefix `ci/` was not compared with the trigger.

## Prevention and detection
- Read each workflow's `on:` block when the pre-registration is written; list branch name, workflows that run, run count.
- The fetch script states the run count it expects from that list, not from the previous push.
