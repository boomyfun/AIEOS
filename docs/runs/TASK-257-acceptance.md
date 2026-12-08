TASK-257 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-09). Decided by: decision agent (A41, A51), D-9673, resting on the owner's answers "1 có, 2 có, 3 có" (DM row A102, transcript :159571; questions 2 and 3) and on CR-003 entry Đ1; not the owner's acceptance and not a governor result. Bound to the head d80e15d584080e47fc645073fbbfa8faaf8dd129 of the branch task/TASK-257 (one task commit, tree ffce859d644428bf171efdeaef7584cfb26a26d1, diff sha256 3f494bff2dcd91cde6cb0744455a2e32a7fb4640ae0288679f0b5618a5835acd) and to the contract docs/tasks/TASK-257.yaml (sha256 48b1d90b77698d3349b3221ab46588046938cc349497711bae68284110f2536f, on main at ef39f1df695c8a7e6dd48a8dc3d3379ff3c0ee82, base fae7853872ec39d96bac6d03be5c38ac6d52cd0d). Risk high, autonomy L1, owner_kept_act true. No human reviewed this change. Both reviews and this acceptance are by Claude models (the other-model review by claude-haiku-5-5, the decision agent's by claude-opus-5-5; under A97 (5), A98 and A100 a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-257 trailer changing four files: src/aieos_bootstrap/autonomy.py (the function auto_accept_allowed no longer lists the reason "risk above medium" for a high or critical class at level L2; the docstring items are renumbered 1 to 6 and Reading R1 says that the risk class is no reason once the level is "L2" and that a class needs its own level entry and its own allowance) and the three test modules that follow it (tests/unit/test_autonomy.py, tests/property/test_autonomy_properties.py, tests/unit/test_governor.py). The reasons "risk", "level", "L1", "policy", "P-CRED" and "touches policy" stay, in their order. governor.py is not changed (its pin e6341b7bff680cb08bbbc45b0b56be823e08b1fd0bdd7d9f99b4b840fb59de6e is as before). This is the product half of the owner's answers to questions 2 and 3 of the single owner message (DM row A102; DEF-0196). No class is raised, no threshold is set and nothing is auto-accepted by it; gov-AIEOS stays at L1.

## The acceptance criteria
- AC1 to AC4 (the function, the high and critical cases, the changed expectations): met, within the limits below. Exactly one unit test and one governor case were replaced and two generator draws dropped, each testing only the removed reason; three tests state the new behaviour (allowed True with the allowance and a passing P-CRED, ["policy"] without the allowance, ["level", "L1"] without a level, and the governor's derived input True for high and critical).
- AC5 governor unchanged: governor.py is not in the write set; its call autonomy.auto_accept_allowed(levels, allowance, risk, status, touches) still matches the unchanged signature; the pin check passes. Met.
- AC6 scope and bytes: G0 scope "task TASK-257, commits 1, paths 4, failures 0"; the four files at the bytes the contract pins (checked by the commit script, the blob hashes after it and the push scripts' diff hash); no added line over 120. Met.
- AC7 CI of the task branch: aieos-checks run 48143624767 and aieos-native run 48143624739, both success; Ran 4018, 287, 243 tests; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; "GOV-003 base tests: 4547 run, 5 failed" (reported only: the step does not fail on failing tests), the five failing lines being exactly the five the contract names, each once, none other; deterministic_rule and OPS-003: files 330, findings 0; static_security_analysis and lint success; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2; "real git file modes: 5 cases as expected". Met.
- AC8 pre-registered CI: on the branch, expected_shape_task_257.txt compared by check_task257.sh; on main after the landing (D-9674), expected_shape_main_257.txt compared by check_main257.sh. Both comparisons are below, unedited. The documents push of the contract (D-9670; aieos-checks and aieos-native on main at ef39f1df695c) matched its own shape with mismatches: 0. Met.
- AC9 records: a Log line in DEF-0196 and DEF-0132, as AC9 asks; beyond AC9, a Log line in DEF-0197 and DEF-0165 and the new deferred item DEF-0199 (D-9673, D-9675). Met by this records commit.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (a read-only reviewer in its own session; findings, no result word) and decision_agent_review by claude-opus-5-5 (RESULT pass, no condition), each made without the other, both bound to the commit d80e15d5; the findings of the first (N1 to N6) are ruled in D-9673 and appear below as limits or as the erratum. The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) Specification 4 still says, in its line 94, that L2 is "Auto-accept task ≤ medium risk khi đủ assurance" and that "`auto_accept` cannot be expressed while C13 is not PASS", and its open point (o6) at line 114 names C13; it is a delegated text and is changed by its own change-set (DEF-0199). Reason: the text is a later decision's, not this task's.
- (2) As built, only a task that changes the narrative record folders alone can be auto-accepted (governor-spec.md section 3.2, the open list; DEF-0194, DEF-0195); this task widens nothing and sets no threshold: the thresholds per class, the allow-list of product code and each raise of a class are the decision agent's own decisions, each told to the owner afterwards (A98 (2), A100 (2)). Reason: this task removes one reason only.
- (3) The policy chain (DEF-0132 step 3) is not built. Reason: a later step.
- (4) The trial ran on Windows with Python 3.14.0; the CI runs on its own. Reason: the CI of the branch and of main passed.
- (5) Given the contract's owner_kept_act true, the governor counts neither a delegated acceptance nor a decision agent review for a human entry, and the held acceptance record refuses one; this acceptance stands on the owner's answers of A102 (questions 2 and 3) and CR-003 entry Đ1 in the decision agent's record (D-9673), not on a governor result. Reason: the text in force.
- (6) (N1) src/aieos_bootstrap/__init__.py:84-86 still says that the function has no caller (false: governor.py calls it) and the docstring of autonomy.py still calls the Genesis texts "drafts when this reading was written" (they are ratified: A102). Both were so before this task; autonomy.py's paragraph was edited by it and the word was kept. Reason: text only, behaviour unaffected; DEF-0197 stays open and gets a Log line.
- (7) (N2) The docstring and the commit message say that the high and critical classes are within the L2 bound ("The owner decided that the L2 bound covers every class"); the owner's yes (A102, question 3, reading (a)) is that they are within the bound BY DEFAULT in every AIEOS project, each project's owner may narrow it, and each raise of a class is its own decision (A98 (2), A100 (2)). The function states its mechanism (a class needs its own level entry and its own allowance); the default and the narrowing are policy. The commit is not rewritten. Reason: the words of A102 govern.
- (8) (N3, an erratum of the contract) TASK-257.yaml line 9 says that no open item names these files except the two logs. That is wrong: DEF-0197 (open) names src/aieos_bootstrap/autonomy.py and src/aieos_bootstrap/__init__.py, and DEF-0165 (open) Part A names src/aieos_bootstrap/autonomy.py and tests/unit/test_autonomy.py. This task serves and closes neither; both stay open and each gets a Log line. Reason: their subjects are outside the objective and do not conflict with the change.
- (9) (N4) The status line of CR-003 (line 3) still reads "DỰ THẢO, chưa có hiệu lực"; the same line says that the text takes effect on the owner's "có" and that the ratification record, outside the document, records that answer; DM row A102 is that record. Reason: CR-003 is bound by hash in the Genesis charters; a change needs its own amendment, which this task does not make.
- (10) (N6) Row 4 of the governor has no risk-class condition of its own: the function's allowed value is the only class gate, by design (A102). Reason: noted; the governor is unchanged (AC5).
- (11) (N5) The property oracle's docstring says it is "written apart from the module" while it takes autonomy.CLASSES (the contract's wording); "the risk class is no reason once the level is L2" means the high and critical classes, not the reason "risk"; no unit test states that another class's allowance does not allow a high class (the property test covers it over generated inputs). Reason: enough coverage; wording.

## The count (master plan section 6 point (6) (c))
A product task that closes DEF-0196 (see its Log line); DEF-0132 stays open (step 3 and the L2 policy open). One new deferred item, DEF-0199.

## The comparison of the task branch CI, unedited
```
6587f864e794a8e3b427a3bfa3c7d3f1899d81f512e69c6f3887a4ebc7b9cbfd *check_task257.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"d80e15d584080e47fc645073fbbfa8faaf8dd129"
count 1 (want 1): "headBranch":"task/TASK-257"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-257 contract commit ef39f1df695c8a7e6dd48a8dc3d3379ff3c0ee82 base fae7853872ec39d96bac6d03be5c38ac6d52cd0d
count 1 (want 1): G0 contract sha256 48b1d90b77698d3349b3221ab46588046938cc349497711bae68284110f2536f
count 1 (want 1): d80e15d58408 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): d80e15d58408 M	tests/property/test_autonomy_properties.py
count 1 (want 1): d80e15d58408 M	tests/unit/test_autonomy.py
count 1 (want 1): d80e15d58408 M	tests/unit/test_governor.py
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
count 1 (want 1): G0 scope: task TASK-257, commits 1, paths 4, failures 0
count 1 (want 1): deterministic_rule: files 330, changed paths 4, findings 0
count 1 (want 1): OPS-003: files 330, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4547 run, 5 failed, tests from fae7853872ec39d96bac6d03be5c38ac6d52cd0d, src from d80e15d584080e47fc645073fbbfa8faaf8dd129
lines starting FAIL: or ERROR: 5 (want 5)
lines starting ERROR: 0 (want 0)
count 1 (want 1): FAIL: test_a_failing_condition_never_allows (test_autonomy_properties.Properties.test_a_failing_condition_never_allows)
count 1 (want 1): FAIL: test_allowed_only_when_every_condition_holds (test_autonomy_properties.Properties.test_allowed_only_when_every_condition_holds)
count 1 (want 1): FAIL: test_reasons_in_order (test_autonomy.Rule.test_reasons_in_order)
count 1 (want 1): FAIL: test_risk_above_medium_at_l2 (test_autonomy.Rule.test_risk_above_medium_at_l2)
count 1 (want 1): FAIL: test_each_autonomy_reason_alone_blocks_the_derived_input (test_governor.R10AutonomyRow4.test_each_autonomy_reason_alone_blocks_the_derived_input)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4018 tests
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
b8c2d789c873a17650cb7295eba903127e238d39dd1751e6ea6a75b32e6d6f70 *check_main257.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): d80e15d58408 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): d80e15d58408 M	tests/property/test_autonomy_properties.py
count 1 (want 1): d80e15d58408 M	tests/unit/test_autonomy.py
count 1 (want 1): d80e15d58408 M	tests/unit/test_governor.py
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
