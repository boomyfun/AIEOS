TASK-256 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9630, resting on DM row A99 (the owner's own words "đồng ý, bỏ C13 và sản phẩm cũng phải bỏ C13"); not the owner's acceptance and not a governor result. Bound to the head 0c275b9b1c09f5af99972881127848e438829de5 of the branch task/TASK-256 (one task commit, tree 5491d473da508a24635dc2d465988e4c8519a62f, diff sha256 9d2e6e83f9d39d3b6238926d450ff1f52bb6f2f8fa5502b8555a3f5a8c50784f) and to the contract docs/tasks/TASK-256.yaml (sha256 df8acacb84d2a78d0ef1058070ee012f58baed224530a3eca5160ba1ef1fa290, on main at 643497862bf27a65e26254091d902d15eb755ecf, base de04c1755e517ce0558906198cf5abddcd2a78ba). Risk high, autonomy L1, owner_kept_act true. No human reviewed this change. Both reviews and this acceptance are by Claude models (the other-model review by claude-haiku-5-5, the decision agent's by claude-opus-5-5; under A100 and A98 a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-256 trailer changing four files: src/aieos_bootstrap/autonomy.py (the function auto_accept_allowed no longer reads the status of C13 and no longer lists the reason "C13"; the docstring items are renumbered and Reading R1 says C13 is no condition) and the three test modules that follow it (tests/unit/test_autonomy.py, tests/property/test_autonomy_properties.py, tests/unit/test_governor.py). P-CRED and every other reason stay, in their order. governor.py is not changed (its pin e6341b7bff680cb08bbbc45b0b56be823e08b1fd0bdd7d9f99b4b840fb59de6e is as before). This is the product half of DM row A99 (DEF-0132).

## The acceptance criteria
- AC1 to AC4 (the function, the C13 and P-CRED cases, the changed expectations): met, within the limits below. Exactly two cases were removed (the C13 "FAIL" case of test_each_condition_alone_fails and the 'C13' case of test_governor.py), each tested C13 alone; the strictness assertions that used C13 were moved to P-CRED; three tests were added that fail if C13 is read again.
- AC5 governor unchanged: governor.py is not in the write set; its call autonomy.auto_accept_allowed(levels, allowance, risk, status, touches) still matches the unchanged signature; the pin check passes. Met.
- AC6 scope and bytes: G0 scope "task TASK-256, commits 1, paths 4, failures 0"; the four files at the bytes the contract pins (checked by the commit script and by the push scripts' diff hash); no added line over 120. Met.
- AC7 CI of the task branch: aieos-checks run 48085713630 and aieos-native 48085713395, both success; Ran 4017, 287, 243 tests; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; "GOV-003 base tests: 4544 run, 11 failed" (reported only: the step does not fail on failing tests), the eleven failing lines being exactly the eleven the contract names, each once, none other (each is a test of the three changed modules whose expectation AC3 or AC4 changes); deterministic_rule and OPS-003: files 330, findings 0; static_security_analysis and lint success; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2; "real git file modes: 5 cases as expected". Met.
- AC8 pre-registered CI: on the branch, expected_shape_task_256.txt (sha256 2a0c54bd9d132bc078c64ebc20f03a59e22b4e07d74aebbdf456f7450c76538f) compared by check_task256.sh; on main after the landing (D-9631; aieos-checks run 48087735006, aieos-native 48087735082), expected_shape_main_256.txt (sha256 f9e291ed1c22ed8082cf4c2f0bafea62e4cbdc19696261b03780f9285d56aeea) compared by check_main256.sh. Both comparisons are below, unedited. The documents push before the task (D-9625; aieos-checks and aieos-native on main at 643497862bf2) matched its own shape with mismatches: 0. Met.
- AC9 records: one Log line in DEF-0132; the L-0040 occurrence line; the new deferred item DEF-0197.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (a read-only reviewer in its own session; findings, no result word) and decision_agent_review by claude-opus-5-5 (RESULT pass, three informational findings F1 to F3), each made without the other, both bound to the commit 0c275b9b; their findings are settled in D-9627 Part B as the limits below and one deferred item. The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) The Genesis amendment that the docstring cites (INV-011 revision 5, assurance-model.md section 6 revision 6, governor-spec.md revision 7) is a draft until the owner ratifies it. Specification 4 still names C13 in its lines 94 (the first bound of section 9, "auto_accept cannot be expressed while C13 is not PASS") and 114 (the open point (o6)), unchanged by version 6 (a delegated text, changed by its own decision). Reason: the amendment and the specification text are the owner's or a later decision's.
- (2) As built, only a task that changes the narrative record folders alone can be auto-accepted (governor-spec.md section 3.2, the open list; DEF-0194, DEF-0195); this task widens nothing. Reason: it removes one condition only.
- (3) The high and critical classes are still refused at L2 by the reason "risk above medium" (concept line 622; DEF-0196, the owner's question and the concept erratum, not yet made). Reason: the owner's later answer.
- (4) The policy chain (DEF-0132 step 3) is not built. Reason: a later step.
- (5) The trial ran on Windows with Python 3.14.0; the CI runs on its own. Reason: the CI of the branch and of main passed.
- (6) Given the contract's owner_kept_act true, the governor counts neither a delegated acceptance nor a decision agent review for a human entry, and the held acceptance record refuses one; this acceptance stands on DM row A99 in the decision agent's record (D-9630), not on a governor result. Reason: the text in force.
- (7) (review finding F1) The module header still cites specification 4 section 9, whose lines 94 and 114 still name C13; the removed docstring sentence "stricter than specification 4 section 9" was the only place saying how the function differs, so the function is now looser than that text and the docstring does not say so. Reason: the bytes are pinned by AC6; the wording is deferred as DEF-0197.
- (8) (F2) The draft note in Reading R1 names INV-011 revision 5 and assurance-model.md section 6 revision 6 but not governor-spec.md revision 7. Reason: as (7).
- (9) (F3) test_c13_changes_nothing generates dict statuses only; the other statuses are covered by test_status_reasons and test_odd_values_for_every_parameter. Reason: enough coverage.
- (10) (other-model finding (5b)) The docstring says the owner "removed it from L2 and from auto-accept" although the code has no L2 check of its own, and "drafts when this reading was written" does not say that the texts are not in force now (the commit message says "a draft until the owner ratifies it"). Reason: as (7).
- (11) (other-model finding (5c)) Two test docstrings say "any value" for 11 and 5 sample values. Reason: as (7).
- (12) The line src/aieos_bootstrap/__init__.py:86, "it has no caller", is stale (governor.py calls the function); it was already so before this task and is not in the write set. Reason: DEF-0197.
- (13) The product default for L2 (the owner's words at :154622, DM row A101) stays TBD, the Genesis amendment version 6 stays a draft and the concept erratum is not made. Reason: they wait for the owner's yes on the exact texts.

## The count (master plan section 6 point (6) (c))
A product task that closes no deferred item; DEF-0132 stays open (step 3 and the L2 policy open). One new deferred item, DEF-0197.

## The comparison of the task branch CI, unedited
```
af0d93f1d69733b7ecfe0ebe8671ebec40a534e836b4d79f7eee9cbdaca2f8f4 *check_task256.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"0c275b9b1c09f5af99972881127848e438829de5"
count 1 (want 1): "headBranch":"task/TASK-256"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-256 contract commit 643497862bf27a65e26254091d902d15eb755ecf base de04c1755e517ce0558906198cf5abddcd2a78ba
count 1 (want 1): G0 contract sha256 df8acacb84d2a78d0ef1058070ee012f58baed224530a3eca5160ba1ef1fa290
count 1 (want 1): 0c275b9b1c09 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): 0c275b9b1c09 M	tests/property/test_autonomy_properties.py
count 1 (want 1): 0c275b9b1c09 M	tests/unit/test_autonomy.py
count 1 (want 1): 0c275b9b1c09 M	tests/unit/test_governor.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-256, commits 1, paths 4, failures 0
count 1 (want 1): deterministic_rule: files 330, changed paths 4, findings 0
count 1 (want 1): OPS-003: files 330, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4544 run, 11 failed, tests from de04c1755e517ce0558906198cf5abddcd2a78ba, src from 0c275b9b1c09f5af99972881127848e438829de5
lines starting FAIL: or ERROR: 11 (want 11)
lines starting ERROR: 0 (want 0)
count 1 (want 1): FAIL: test_a_failing_condition_never_allows (test_autonomy_properties.Properties.test_a_failing_condition_never_allows)
count 1 (want 1): FAIL: test_allowed_only_when_every_condition_holds (test_autonomy_properties.Properties.test_allowed_only_when_every_condition_holds)
count 1 (want 1): FAIL: test_dict_with_non_str_keys (test_autonomy.NeverRaises.test_dict_with_non_str_keys)
count 1 (want 1): FAIL: test_odd_values_for_every_parameter (test_autonomy.NeverRaises.test_odd_values_for_every_parameter)
count 1 (want 1): FAIL: test_each_condition_alone_fails (test_autonomy.Positive.test_each_condition_alone_fails)
count 1 (want 1): FAIL: test_reasons_in_order (test_autonomy.Rule.test_reasons_in_order)
count 1 (want 1): FAIL: test_status_reasons (test_autonomy.Rule.test_status_reasons)
count 1 (want 1): FAIL: test_present_facts_give_false_for_every_class (test_autonomy.SelfBuildFacts.test_present_facts_give_false_for_every_class)
count 1 (want 1): FAIL: test_status_must_be_the_str_pass (test_autonomy.Strict.test_status_must_be_the_str_pass)
count 1 (want 1): FAIL: test_subclasses_are_not_dict_or_str (test_autonomy.Strict.test_subclasses_are_not_dict_or_str)
count 1 (want 1): FAIL: test_each_autonomy_reason_alone_blocks_the_derived_input (test_governor.R10AutonomyRow4.test_each_autonomy_reason_alone_blocks_the_derived_input)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4017 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 243 tests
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
1a6cb19b7d390aa60013462101681ef83e4720ea532c290c505366eff610b481 *check_main256.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 0c275b9b1c09 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): 0c275b9b1c09 M	tests/property/test_autonomy_properties.py
count 1 (want 1): 0c275b9b1c09 M	tests/unit/test_autonomy.py
count 1 (want 1): 0c275b9b1c09 M	tests/unit/test_governor.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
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
