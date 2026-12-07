TASK-246 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9492, not the owner. Bound to the head 4a80a4197a40fc3a558e64c17b9e1381ff774880 of the branch task/TASK-246 (one task commit, tree d0397aff04c2afabc9ba3dd401b118c91d8a14c7, diff sha256 2e2f0f7929dcaec7a36a04e531d38fc1b5f70dc3e9e5e0def5bd67e34428873e) and to the contract docs/tasks/TASK-246.yaml (sha256 b3c6be2c9dcf9c4eaa18e0400770bd522dbb1df7e2e892012db3acb9c25ad8e4, on main at 3f2255ac3071521b8701e90d74bafd2ee2230781, base 5031a9325bfa23da6f513c99ee52a8fb95555a8c). Risk high, autonomy L1. No human reviewed this change. Both reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-246 trailer adding src/aieos_bootstrap/deferred_items.py (87 lines) and tests/unit/test_deferred_items.py (137 lines): a pure function that gives the deferred items of a log, their states, their numbers and its findings, by specification 2 section 6.2 (revision 27). No command calls it. Second code step of DEF-0158 (DM A83).

## The acceptance criteria
- AC1 to AC6: the function and its ten tests. Met, within the limits below.
- AC7 scope and bytes: G0 scope "task TASK-246, commits 1, paths 2, failures 0"; the two files at the bytes the contract pins (checked by the commit script). Met.
- AC8 CI of the task branch: aieos-checks run 47932778711 and aieos-native 47932778669, both success; Ran 3974, 282, 239 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; "GOV-003 base tests: 4485 run, 0 failed"; deterministic_rule and OPS-003: files 321, findings 0; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2. Met.
- AC9 pre-registered CI: expected_shape_task_246.txt (sha256 5de6a4ee7267d5f59ed3b2584c7eff1e3c682ad50a7e24f3fb7c0d1c9e977beb), compared by check_task246.sh; its output is below, unedited. Met on the branch, and on main after the landing (D-9493, with the erratum D-9494): expected_shape_main_246.txt (sha256 13730bd8eaf3145c56ca12c0ee1c95c15e8de99a12439aa9eae03ac954fa7379), compared by check_main246.sh; that output is below too, unedited.
- AC10 records: one Log line in DEF-0158, stated to the decision agent before the commit. AC11 limits: below.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 2d671cfc77ce180314b01a4b4e1c517448d5c1518d5abb861b1e37698b18b399; prompt file sha256 b4f42dcc038a63cd83490f2e3788d8a3598e42c1ac4f95ef4a5f310662d29a0d) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 faa079dc23c0351c28dd41253bf5f06ec166fb473d9eb83e5c0be41d1c7de4a0, result pass; prompt file sha256 e123895758cddb19c1c754a735375223c7e0c2feaef9d99ea0614422bfa579fe), each made without the other, both bound to the commit. The engine pin and the governor pin are unchanged.

## The comparison of the task branch's CI, unedited
```
6c7938ee67bed1ccc71e0205b84a9877a3417cee987a28b61c8f5d2cdd69ba8b *check_task246.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"4a80a4197a40fc3a558e64c17b9e1381ff774880"
count 1 (want 1): "headBranch":"task/TASK-246"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-246 contract commit 3f2255ac3071521b8701e90d74bafd2ee2230781 base 5031a9325bfa23da6f513c99ee52a8fb95555a8c
count 1 (want 1): G0 contract sha256 b3c6be2c9dcf9c4eaa18e0400770bd522dbb1df7e2e892012db3acb9c25ad8e4
count 1 (want 1): 4a80a4197a40 A	src/aieos_bootstrap/deferred_items.py
count 1 (want 1): 4a80a4197a40 A	tests/unit/test_deferred_items.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): G0 scope: task TASK-246, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 321, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 321, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4485 run, 0 failed, tests from 5031a9325bfa23da6f513c99ee52a8fb95555a8c, src from 4a80a4197a40fc3a558e64c17b9e1381ff774880
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 3974 tests
count 1 (want 1): Ran 282 tests
count 1 (want 1): Ran 239 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      27 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|27 25| (want 19 16|27 25|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The comparison of main's CI after the landing, unedited
```
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 4a80a4197a40 A	src/aieos_bootstrap/deferred_items.py
count 1 (want 1): 4a80a4197a40 A	tests/unit/test_deferred_items.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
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
count 1 (want 1):      27 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|27 25| (want 19 16|27 25|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## Limits
Each Blocks v0.1: no.
- (1) No command calls the function. Reason: it changes nothing until a command does. Blocks v0.1: no.
- (2) A record's class is its writer's statement, and whether the evidence concerns the item is not looked at. Reason: as specification 7 states for `close`. Blocks v0.1: no.
- (3) The function is correct only on a log its caller has checked: on a log not in section 6.1 form it can raise TypeError (an unhashable event_id or type), passes over every event without event_id after the first, and matches a record_id that is not a string by its text, so a closing can hold wrongly. Reason: every command refuses such a log before reading it; the next task that touches the module adds the guards. Blocks v0.1: no.
- (4) The state of an item can change when a later record repeats the id of its evidence; it is then shown open with a finding. Reason: a finding reports it. Blocks v0.1: no.
- (5) The trial ran on Python 3.14.0; the CI passed. Blocks v0.1: no.
- (6) A record with a fencing token, or one the checker refuses, can serve as a closing's evidence; the specification sets no such filter. Reason: nothing calls the reader yet, and an evidence record's class is the writer's statement anyway (limit 2). Open point for specification 2's next revision: whether evidence must come from a record without a fencing token and without checker findings. Blocks v0.1: no.
- (7) No test fails if the event-type filter on evidence records is removed. Reason: the behaviour is as specified; the test goes with the next change of the module. Blocks v0.1: no.
- (8) One test's name says "reopens" for an item that never closed. Reason: a name only. Blocks v0.1: no.
- (9) The docstring is looser than the code in places: it does not say that a missing event_id counts as an id, that a repeated event gives no finding, or that the match is on the text of record_id; "opened" excludes accepted limits only indirectly; the commit message says "by specification 2" without these. Reason: limits (3) and (6) state the behaviour; the texts are corrected with the next change. Blocks v0.1: no.

## Departures
- D-9485 and D-9486: a wrong docstring sentence and a line over 120 characters after the first trial run; both fixed and the whole suite run again before the commit.
- The review prompts were sent as one line naming the pinned prompt file.

## The touch rule and the items
Both files of the write set are new; no open item names them.

## The clean-up and the batches (point (6) (c))
This is not a task of the clean-up series; the series stands at 24 of 25 with batch 9's rise of 1 owed. TASK-246 is the fifth accepted task of batch 14 (TASK-241, TASK-242, TASK-244, TASK-245) and ends it. Accepted limits: this task 9; batch 14: 46 (left out of the comparison, revision 14).
Count at the end, by hand: 69 items open, resumed or waiting-owner, plus 5 dated task entries added to items since the batch began (DEF-0176 with TASK-241, TASK-242 and TASK-244; DEF-0158 with TASK-245 and this task), plus 0 dropped: 74. Count at the start: 70. Rise: 4. Batch 13's rise of 6 was deferred once, to this batch's end (D-9400), and is due now. DEF-0176 was closed as done during the batch by a specification revision, not by a clean-up task. What is done about the two rises is the decision agent's next decision on the subject; this record decides nothing about it.

## Counts (point (6) (d))
After the records commit (to be checked by command there): 192 deferred files, 69 open, resumed or waiting-owner, 12 of them "Blocks v0.1: yes"; by this task: opened 0, closed as done 0, dropped 0, accepted limits 9, entries added 1 (DEF-0158).
