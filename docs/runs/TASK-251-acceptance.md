TASK-251 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51, A66), D-9553, not the owner. Bound to the head 19bc458716ad31808e7908b6cdecffdb4773ac77 of the branch task/TASK-251 (one task commit, tree 82b1d37c29ec2b50d700a0d16781215240f0e5a5, diff sha256 c242fd2ff13fecbc6145aa515e723677d91fc6a6d02e1b407f171b74bb7f188c) and to the contract docs/tasks/TASK-251.yaml (sha256 0e530d8551882e754e610a51b098e0c0c3ecff81f8b4c16da2e1355603cdacf7, on main at 40732b4908db494e0bb976c4890e261134115ac4, base 45b7c09c4fd619bc7242b8e784365f08e42679ba). Risk critical, autonomy L1. No human reviewed this change. All reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-251 trailer: CI workflow revision 48 adds the step "real git file modes (every push)" to .github/workflows/aieos-checks.yml (the decision on the exact diff under DM A66 is D-9551) and the test file tests/integration/test_ci_real_git_step.py. It adds a check and loosens none; no write access, secret, token or setting; the EVALUATOR lists are unchanged. Second of the two tasks of DEF-0166.

## The acceptance criteria
- AC0 scope and bytes: G0 scope "task TASK-251, commits 1, paths 2, failures 0"; the two files at the bytes the contract pins (checked by the commit script). Met.
- AC1 to AC4: met, within the limits below.
- AC5 CI of the task branch: aieos-checks run 47984646630 and aieos-native 47984646632, both success; Ran 3987, 287, 239 tests; the new step printed "real git file modes: 5 cases as expected"; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; "GOV-003 base tests: 4509 run, 0 failed"; deterministic_rule and OPS-003: files 322, findings 0; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2. Met.
- AC6 pre-registered CI: on the branch, expected_shape_task_251.txt (sha256 f21001d5bae91bce2e21bf32e361c0e78ccc3e6c06b9ef10b44544b3b27341ef), compared by check_task251.sh. On main after the landing (D-9554; aieos-checks run 47986261745, aieos-native 47986261716), expected_shape_main_251.txt (sha256 c27f70f25094fa0afc5c05db1702ec2d06d10aa0d5497492f7787cd8023a6fd2), compared by check_main251.sh. Both comparisons are below, unedited. Met.
- AC7 records: DEF-0166 gets a Log line and the status done. AC8 limits: below, with the additions of D-9553.
- Evidence profile for critical: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 7335f8d1eddef1d2a005899bad8fdedaa81ec54541385a7f7bafadcc5b5be203; prompt file sha256 1ffdb2389b1de7d8ca7a71a6fc251800d176540ce93189bdc331fa16967cb7eb) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 a9a900ea0f16e06da02a974e38b3614552031bbd969214b2d6fe608bb1a02d53, pass; prompt file sha256 76cc1999030d0e4e28f3edb9984aa3a92151187114da22985678e788b2ef2874) as the cross-model pair; a second decision_agent_review by claude-opus-5-5 standing for human_review (review_h_out.md, sha256 d275cf8e1161164108e199ee9be0150f7fa79eeac0092e8ac2b9fbcc6aa84f0b, pass; prompt file sha256 80f384df6f2cb7ad395ce43f3a840eef140881b080d917d53a42bd6b6299ebd8); each made without the others, all bound to the commit; and the CI's property_test (239 tests). Two earlier pre-reviews by claude-haiku-5-5 read the change before the contract; the first led to stricter matching (D-9548). The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) The step calls one private function, not a whole evaluation: the walk of the task commits is not run over the made repository. Reason: the walk has its own tests, one of them over this repository.
- (2) The code under test runs in the step's own process, so a commit could make it print the success line, as it could change a test. Reason: the same standing as the unit tests.
- (3) It shows the git of the runner image only. Reason: the CI runs one image.
- (4) A commit whose tree line names a commit is not tried against git. Reason: a unit test covers the refusal.
- (5) No SHA-256 repository is made. Reason: the project's repository is SHA-1.
- (6) The test file compares text only. Reason: a test module may start no process.
- (7) The failure of an earlier step skips the step; the job has then failed already. Reason: the form of the set-hash step.
- (8) The trial ran on Windows; Linux rests on CI. Reason: the step passed on the runner, on the branch and on main.
- (9) That git follows a commit id to its tree is shown on real git; for a tag id it is not shown. Reason: a tag id is refused by the type check either way.
- (10) Only refusals of the new side are tried: no old side, and no mode 100755. Reason: unit tests cover them.
- (11) The step's own git calls have no time limit of their own; the job's 15 minutes bound them. Reason: five small repositories' worth of objects.
- (12) The test compares code lines, not comment lines. Reason: a comment does not change what the step does.

## Nits, not fixed
"Names that git quotes" includes a name with a space, which git does not quote, and the check itself reads with -z; the commit message does not say that an earlier failure skips the step (the header does); the step builds the objects itself, and git stores and reads them; the new step is in no entry of the gate-record check map, so gate evidence does not judge it by name (the job's success covers it); AC3's words "beside a name that is not UTF-8, are listed" could be read as saying that name is listed, while it is unchanged and only parsed.

## The count (master plan section 6 point (6) (c), revision 18)
With TASK-250 and TASK-251 DEF-0166 is closed: batch 13's rise is 2 of 6; batch 14's stays 0 of 4.

## The comparison of the task branch CI, unedited
```
5bb0aedd6b5ac5804aea906dc6074e29743c667f6e90e2f1c6e84091d859bbb7 *check_task251.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"19bc458716ad31808e7908b6cdecffdb4773ac77"
count 1 (want 1): "headBranch":"task/TASK-251"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-251 contract commit 40732b4908db494e0bb976c4890e261134115ac4 base 45b7c09c4fd619bc7242b8e784365f08e42679ba
count 1 (want 1): G0 contract sha256 0e530d8551882e754e610a51b098e0c0c3ecff81f8b4c16da2e1355603cdacf7
count 1 (want 1): 19bc458716ad M	.github/workflows/aieos-checks.yml
count 1 (want 1): 19bc458716ad A	tests/integration/test_ci_real_git_step.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 1
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 1 (want 1): G0 scope: task TASK-251, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 322, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 322, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4509 run, 0 failed, tests from 45b7c09c4fd619bc7242b8e784365f08e42679ba, src from 19bc458716ad31808e7908b6cdecffdb4773ac77
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 3987 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 239 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The comparison of the CI of main after the landing, unedited
```
6f392df45bd3eaa65892afb19e41fe3119f48fe513e744d49ce9895dd02d7437 *check_main251.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 19bc458716ad M	.github/workflows/aieos-checks.yml
count 1 (want 1): 19bc458716ad A	tests/integration/test_ci_real_git_step.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 1
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 1 (want 1): G0 scope: no task
count 1 (want 1): GOV-003 base tests: no task
count 1 (want 1): G1 build: no task
count 1 (want 1): unit_test: no task
count 1 (want 1): integration_test: no task
count 1 (want 1): property_test: no task
count 1 (want 1): deterministic_rule: no task
count 1 (want 1): OPS-003: no task
count 1 (want 1): static_security_analysis: no task
count 1 (want 1): lint: no task
count 1 (want 1): conformance base run: outcome pass, record conformance-run-
count 1 (want 1): conformance candidate run: a push to main; no candidate run
count 0 (want 0): Ran 
count 0 (want 0): G0 FAIL
count 0 (want 0): FAIL
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```
