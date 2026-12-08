# L-0056: Check a new or changed line against the analyser rules that the CI runs and that are not installed locally

Rule: Before a task commit, list the analysers that the CI runs on the changed files (bandit, pyflakes, the deterministic_rule step) and, for each one that is not installed on the worker's machine, check the changed lines against its rules by reading the rule or by a script, and say in the request which analysers did not run.

- Status: active
- Category: verification
- Binding: record only. Related: L-0021, L-0039, L-0053; decisions D-8288, D-8292.

## Pattern
In TASK-192 two rules of the CI refused the first drafts. The deterministic_rule step refused eight places (a new test module imported subprocess and tempfile; six modules imported a helper module that is not the standard library or the own package); the worker found them because the local run of the workflow's own blocks covers that step (D-8288). The bandit step refused eight uses of hashlib.sha1 without usedforsecurity=False (B324) on the first task commit; bandit is not installed on the worker's machine, the worker said so, and did not look at the rule or at the one existing use of the safe form in tests/unit/test_evaluation_sources.py (D-8292).

## Occurrences
- 2026-12-02 (../History/2026-12/2026-12-02-2200-m8-stage-8-task-192-the-changed-path-list-fails-closed-def-0164-landed-bd47a24b.md, session bd47a24b; TASK-192, D-8288 and D-8292; mine): the two cases above. The correction was one commit of eight lines (route A).
- 2026-12-03 (../History/2026-12/2026-12-03-0600-m8-stage-8-task-193-the-derived-channel-check-landed-def-0051-task-1-done-bd47a24b.md, session bd47a24b; TASK-193, D-8352, D-8354, D-8355 and D-8356; mine): the first task commit's aieos-checks run failed on the bandit step with two B105 findings (a dict key 'pass' and a constant under a key that contains 'token'); bandit's name-pattern checks B105, B106 and B107 read a name or a key that contains pass, pwd, token or secret and a constant beside it, and the workflow runs bandit with --ignore-nosec, so no comment turns them off. I then installed the CI's own pinned bandit and pyflakes in a scratch environment from the workflow's pins (the PyYAML pin carries the hash of the Linux wheel, which the Windows wheel does not have: the sha256 that the package index publishes for the Windows wheel replaced it, checked against the hash that pip itself printed for its download; D-8354, D-8355); the local tool reproduced the two findings and found a third on my corrected draft that my own reading of the rule had missed: a number (7) under a key that contains 'token' is read as a password too; the test value became an empty list (D-8356). Before a task commit, run the analysers with the CI's pins; a reading of their rules misses cases.
- 2026-12-03 (session 3f15befe; TASK-199; D-8530; mine): the first task commit was pushed without any analyser run or scan, and the request did not say that no analyser had run, although the CI's pinned bandit and pyflakes had been installed in a scratch folder since D-8355; the branch run failed only the bandit step (B105: a test value None under a key that contains "token"); a second commit fixed it. The same local bandit run reproduced the finding on the first commit's tree.
- 2026-12-08 (session 3f15befe; TASK-253; D-9576 and D-9578; mine): the task commit's aieos-checks run failed the deterministic_rule step (two new test modules imported other test modules). No trial of the task had run the workflow's task-bound rule steps or the pinned analysers, although both could be run on the machine (the standing step of D-8530), and a later request wrongly said that the analysers were not installed (D-9577). TASK-253 is superseded. The trial of its successor ran the two rule steps cut from the workflow text, then the pinned analysers.

## Why it happens
The local blocks cover the steps that are plain Python in the workflow text; the analysers that are pinned packages in CI are not on the machine, and the contract names them as evidence ("static_security_analysis (CI)"), which reads as "the CI will check", not as "check it now".

## Prevention and detection
- For each new or changed line that calls hashlib.sha1 or hashlib.md5, pass usedforsecurity=False when the hash is not a security use.
- Before the task commit, read the pinned analyser list in the workflow and name in the request each analyser that did not run locally.
- Grep the changed files for the forms that the analyser refuses that the repository already treats (sha1, md5, subprocess, tempfile, open, a non-package import in tests) and show the grep.
- Standing step (D-8530): every task's local chain runs the CI's pinned analysers (the scratch script ci_analysers_run_b.sh, or one that runs the workflow's own commands) over the job tree and expects "DONE analysers 0 0" before the CI shape is made.
