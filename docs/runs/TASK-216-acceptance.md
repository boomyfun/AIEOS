TASK-216 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-05). Decided by: decision agent (A41, A51), the decision that approves this text. Bound to the commit b3027f0c281ae70467582e2948ed3b58ba931293 and to the contract docs/tasks/TASK-216.yaml (sha256 58766baa8ca34af86438937075dc834f1c55033b7852e08270ad0d15ecc73580, on main at 38f27bf558b2bbd4ec8ccf29199fc6cc8a750ee1, base 7a8b704cfc7cbc6887a498aba20373e5c2f83ed5). Risk high, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 38f27bf558b2bbd4ec8ccf29199fc6cc8a750ee1, with one AIEOS-Task: TASK-216 trailer: b3027f0c281ae70467582e2948ed3b58ba931293 (tree a4624e1037ed3ac1c1261e2266da10ca3e69c0ad), four paths, lines added only: tests/unit/test_runner_state_copies.py (new, 86), tests/integration/test_runner_risk_run.py (11), tests/integration/test_runner_run.py (3), tests/unit/test_runner.py (3); diff sha256 073e271c23962a52aabdcea522200573cf0d259542c0b776b88158990f963836. A clean-up task (master plan section 6 point (6) (c); D-8789, D-8922).

## The acceptance criteria
- AC0 scope and bytes: the four write-set paths; the committed blobs checked against the pins by the commit script. Met.
- AC1 drift guard and AC2 the changed fixture file: the code read by the other model and by the decision agent; the drift test failed on a copy changed on purpose and passed on the committed text in a scratch clone; the fixture test passes. Met.
- AC3 order: each module run alone in a fresh process in a scratch clone on Windows. Before: "ran 3 failures 3 errors 0" (test_runner_run.py; alone_1.txt, sha256 9c49bbb70f6205c5e82af731c82e65f25ae8088dbb5d2b5ef1b7ee53c0b0b200) and "ran 50 failures 3 errors 0" (unit/test_runner.py; alone_2.txt, 03202f4396566e58e677e5c53b0015dfa4cf8096dca6ec31b98723d73c8d0481). After: "ran 3 failures 0 errors 0" (alone_3.txt, 051afd12467b4d69c75ad6ab51adb76c0113cb0c3e499f3adec287aa8e7b37ed) and "ran 50 failures 0 errors 0" (alone_4.txt, e4394547bfdea88d566707ac672ce59b2a2de87c8188df9e8aa7533b3604fb4c). The files of those after-runs were not edited later and carry the AC0 hashes (checked by the commit script on the clone's files). alone_5.txt to alone_7.txt are development runs of earlier or partial states, not results of the commit. Met.
- AC4 what stays: no line of the three changed modules removed (the commit script's check and the reviews). Met.
- AC5 CI and whole-repo rules: deterministic_rule 310 files, changed paths 4, 0 findings; OPS-003 0; bandit "No issues identified." in every block; the lint step succeeded; unit 3837, integration 271, property 238 passed; conformance pass; replay 13 passed, 0 failed. Met.
- AC6 pre-registered CI: branch aieos-checks 47488862269 (26 success) and aieos-native 47488862236 (19 success), the lines of expected_shape_task_216.txt (sha256 f9c1dc1d7a560938f4ccfb05a01a31a5bcc60b090751fbb5ce1ef93c70c16652); GOV-003 base tests 4342 run, 0 failed. Met on the branch. The part on main is checked against the landing push's own pre-registered shape, and a departure there is brought back.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review216t_out.md, sha256 e496f2a718d2d40953c3e7560408e8d4f34bb1d5636b186f3f294be2bcdac2cf; the implementer claude-sonnet-5-5) and the decision_agent_review of D-8933.
- Review findings: finding 1 (the AC3 evidence not readable by the reviewer) answered by the runs above; findings 2 and 5 (forms and places of a copy the guard does not see) are DEF-0182, opened by this task; findings 3 and 4 are limits L2 and L3 below; finding 6 is the expected no-reply address. D-8933 had stated findings 2 and 5 as limits; D-8934 corrected that, since they could make a check give a wrong result (point (6) (a)).
- AC7 limits and L2, L3, each Blocks v0.1: no, none fixable inside this task without changing the bytes AC0 pins (a contract revision); the forms and places the guard does not see are DEF-0182, not limits:
  - (1) The copies stay; drift is detected, not prevented. Blocks v0.1: no (a test-side guard).
  - (2) With evaluation loaded first, a load of evaluation inside a hiding window is no longer exercised by the two modules. Blocks v0.1: no (test coverage of an import path).
  - (3) One early import ends the failures of the two modules run alone; the cause is not traced (DEF-0114 says the priming is not proven). Blocks v0.1: no (the suite passes in CI and alone).
  - (4) The guard compares syntax trees, docstrings included; comments and layout are not compared. Blocks v0.1: no (they do not change behaviour).
  - (5) Local runs are on Windows only; Linux rests on CI. Blocks v0.1: no (CI ran on Linux).
  - L2: the changed-copy self-test does not check the name in the finding; the agree test covers the same tree. Blocks v0.1: no (the guard's verdict on the tree is still checked).
  - L3: a doubled copy is reported by the code but has no test. Blocks v0.1: no (no defect known).

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-8931).
- E2: the forbidden list uses globs and relies on the write set in tests/unit and tests/integration (D-8926).
- E3: the contract was edited after the draft review and not reviewed again by the other model; the decision agent checked the edits (D-8928).
- E4: the first drift test missed three modules that carry copies (a narrow search); its own first run found it (D-8925; an occurrence of L-0019).

## The touch rule (point (6) (b))
DEF-0036, DEF-0046, DEF-0114: closed as done by this task. DEF-0029, DEF-0134: already done. DEF-0034: not addressed (its open point is in records.py, outside the write set); stays open. DEF-0182 is opened by this task (the guard's unseen forms and places).

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 4 of 25 were done; this task closes 3 (DEF-0036, DEF-0046, DEF-0114): 7 of 25, 18 remaining. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. TASK-216 is the eighth task of batch 9 (TASK-209 first), start 81; the open count after the records commit is 78, the one opened item included (revision 14 leaves accepted limits out of the comparison). Accepted limits in this task: 7; the batch's running total: 24.

## Counts (point (6) (d))
After the records commit: 182 deferred files, 78 open (80 before), 15 of them "Blocks v0.1: yes"; opened 1 (DEF-0182), closed as done 3, dropped 0, accepted limits 7. The records commit checks these counts by command.
