# L-0056: Check a new or changed line against the analyser rules that the CI runs and that are not installed locally

Rule: Before a task commit, list the analysers that the CI runs on the changed files (bandit, pyflakes, the deterministic_rule step) and, for each one that is not installed on the worker's machine, check the changed lines against its rules by reading the rule or by a script, and say in the request which analysers did not run.

- Status: active
- Category: verification
- Binding: record only. Related: L-0021, L-0039, L-0053; decisions D-8288, D-8292.

## Pattern
In TASK-192 two rules of the CI refused the first drafts. The deterministic_rule step refused eight places (a new test module imported subprocess and tempfile; six modules imported a helper module that is not the standard library or the own package); the worker found them because the local run of the workflow's own blocks covers that step (D-8288). The bandit step refused eight uses of hashlib.sha1 without usedforsecurity=False (B324) on the first task commit; bandit is not installed on the worker's machine, the worker said so, and did not look at the rule or at the one existing use of the safe form in tests/unit/test_evaluation_sources.py (D-8292).

## Occurrences
- 2026-12-02 (../History/2026-12/2026-12-02-2200-m8-stage-8-task-192-the-changed-path-list-fails-closed-def-0164-landed-bd47a24b.md, session bd47a24b; TASK-192, D-8288 and D-8292; mine): the two cases above. The correction was one commit of eight lines (route A).

## Why it happens
The local blocks cover the steps that are plain Python in the workflow text; the analysers that are pinned packages in CI are not on the machine, and the contract names them as evidence ("static_security_analysis (CI)"), which reads as "the CI will check", not as "check it now".

## Prevention and detection
- For each new or changed line that calls hashlib.sha1 or hashlib.md5, pass usedforsecurity=False when the hash is not a security use.
- Before the task commit, read the pinned analyser list in the workflow and name in the request each analyser that did not run locally.
- Grep the changed files for the forms that the analyser refuses that the repository already treats (sha1, md5, subprocess, tempfile, open, a non-package import in tests) and show the grep.
