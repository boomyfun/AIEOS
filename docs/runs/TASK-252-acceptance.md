TASK-252 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9561, not the owner. Bound to the head c8f0fcdf61faebdda2432d5c0b3b3695a25454c4 of the branch task/TASK-252 (one task commit, tree b4adbbd98b50e996bda446fdddb0e6801178149d, diff sha256 f80d536d1fd45e387b441b21b6a7552b99642c972df6eb9087332f35f846bf12) and to the contract docs/tasks/TASK-252.yaml (sha256 ad9aef32c043c64bbb9360eba347ad7866335c764a7011f9dff41f4e6b4ac213, on main at 986c8ec0538533d6869a6c82eebdfdd33904a523, base d172c16f3ddc54fac4de40cd8f545b8e61f4a51d). Risk high, autonomy L1. No human reviewed this change. Both reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-252 trailer adding src/aieos_bootstrap/deferred_item_record.py and two test modules: one function appends one deferred_item record (opened, accepted limit, closed or dropped) after checking the log, the record's form, that its record_id is new, and the state as the reader of deferred items gives it. No command calls it. Fourth code step of DEF-0158 (DM A83).

## The acceptance criteria
- AC1 to AC7: met, within the limits below. AC4's words "the recorder and the reader cannot differ" hold at the time of the append, over the log read.
- AC8 scope and bytes: G0 scope "task TASK-252, commits 1, paths 3, failures 0"; the three files at the bytes the contract pins (checked by the commit script). Met.
- AC9 CI of the task branch: aieos-checks run 47990488438 and aieos-native 47990488515, both success; Ran 3995, 287, 240 tests; "GOV-003 evaluator change: yes (3 of 3 changed paths)"; "GOV-003 base tests: 4513 run, 0 failed"; deterministic_rule and OPS-003: files 325, findings 0; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2; "real git file modes: 5 cases as expected". Met.
- AC10 pre-registered CI: on the branch, expected_shape_task_252.txt (sha256 fcd1095e60437f4ebb327fab857d73bf69739455383838bf3d810e1ab123ae4b), compared by check_task252.sh. On main after the landing (D-9562; aieos-checks run 47992140621, aieos-native 47992140977), expected_shape_main_252.txt (sha256 8e46aab8efa5975572798ee617f016f94c9ded10f27c31582e455a282b290714), compared by check_main252.sh. Both comparisons are below, unedited. Met.
- AC11 records: one Log line in DEF-0158. AC12 limits: below, with the additions of D-9561.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 414974db31c19357e3aa77725b3dbb4c16f1e426fbe8f39bfc6ec9f1a4de47f7; prompt file sha256 9d599b48f80d2100b6f49fd53cd23964d16e021d0e05abd8b7386904d6eec4be) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 4df3fa04fb1d15b672a24713f88aa380d83e7eac5527fa113f932d5bbee1ddd2, pass; prompt file sha256 c9f385d8093b5972747f011e61cbff80616bdf97b3731c739a248bee0740fe03), each made without the other, both bound to the commit. The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) No command calls the function. Reason: the command line is a later step of DEF-0158.
- (2) The content is the caller's statement, blocks_release among it; a writer of the log can write these records without the recorder. Reason: specification 7 section 3 says so.
- (3) A read_log or an append that raises is not caught: the exception reaches the caller. Reason: the command line that calls it will report it.
- (4) The run-inside-a-runtime refusal is the caller's, not built here. Reason: it belongs to the command.
- (5) The state is read from the log read; a change between the read and the append is refused by the writer's guard, not by this module. Reason: expected_log_sha256 is the form of the other recorders.
- (6) The trial ran on Python 3.14.0; the CI runs on its own. Reason: the CI of the branch and of main passed.
- (7) A record written to the log outside the recorder that takes an item's record_id (a closing whose evidence does not hold, an opening in a fenced event, an event of another type) leaves an item that the recorder can no longer open, drop or close. Reason: specification 7 gives one record_id per end; its next revision is to say how such an item is ended.
- (8) An event in the log that already has the derived event id gives the reason "state", not a conflict. Reason: it refuses either way.
- (9) The recorder's answer is the reader's at the time of the append; a later second record with the evidence's record_id makes that closing a finding for the reader. Reason: specification 2 judges evidence over the whole log.
- (10) The state check alone does not show that the reader acts; the check of the record_id, which runs first, completes it. Reason: the two run together.
- (11) A missing or wrong root and the writer's documented store errors raise out of record(), and the writer may change the store file's bytes by rolling back a left journal. Reason: the writer's own behaviour, unchanged.
- (12) The property test checks done or not done, not the reason, and the log test asserts the reason only. Reason: unit tests assert each reason.

## Nit, not fixed
The module text says a drop or a closing of an item that is not open is refused with "state", while a second end of an ended item answers "repeated".

## The count (master plan section 6 point (6) (c), revision 18)
The one product task between the clean-up task TASK-251 and the next clean-up task. Batch 13's rise: 2 of 6; batch 14's: 0 of 4. DEF-0158 stays open.

## The comparison of the task branch CI, unedited
```
c2de3ae5b38465e9ab86109a8caf085e48d9094d3e547b951f6ebcd864176256 *check_task252.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"c8f0fcdf61faebdda2432d5c0b3b3695a25454c4"
count 1 (want 1): "headBranch":"task/TASK-252"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-252 contract commit 986c8ec0538533d6869a6c82eebdfdd33904a523 base d172c16f3ddc54fac4de40cd8f545b8e61f4a51d
count 1 (want 1): G0 contract sha256 ad9aef32c043c64bbb9360eba347ad7866335c764a7011f9dff41f4e6b4ac213
count 1 (want 1): c8f0fcdf61fa A	src/aieos_bootstrap/deferred_item_record.py
count 1 (want 1): c8f0fcdf61fa A	tests/property/test_deferred_item_record_properties.py
count 1 (want 1): c8f0fcdf61fa A	tests/unit/test_deferred_item_record.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 1 (want 1): G0 scope: task TASK-252, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 325, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 325, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4513 run, 0 failed, tests from d172c16f3ddc54fac4de40cd8f545b8e61f4a51d, src from c8f0fcdf61faebdda2432d5c0b3b3695a25454c4
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 3995 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 240 tests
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
83583d42121179e25a48a7ff7708eb21e01de37a17d93ef14b2bdcfba9972661 *check_main252.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): c8f0fcdf61fa A	src/aieos_bootstrap/deferred_item_record.py
count 1 (want 1): c8f0fcdf61fa A	tests/property/test_deferred_item_record_properties.py
count 1 (want 1): c8f0fcdf61fa A	tests/unit/test_deferred_item_record.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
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
