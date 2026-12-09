TASK-266 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-09). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9841, after the decisions D-9834 to D-9840; not the owner's acceptance and not a governor result. Bound to the head 8bc7944f89ae42b2f0fad25ce8121d949fa3b543 of the branch task/TASK-266 (one task commit, tree 2366277b5fed697c7a624cf3076483e81e16155a, diff sha256 aa208f27352395b4ecaf62be4527e8272fc354b044fd672680b09cdba0286626) and to the contract docs/tasks/TASK-266.yaml (sha256 10eedfa3ea3b4b36019a0afa1ed3784a6e0962003ec7f3d2bd497cc9a1afc112, on main at 2a122219d6989f98c891623b386c6e55e430f248, base 17e42fd27d37e1677c991d8cd9dd9a5a1d0c741e). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The other-model review is by claude-haiku-5-5; its record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script to t266p/review_out_raw_t266.txt (sha256 1fb6f53fa13ac46b212443144a12d9252f0139ca15a3fa769009b8a77efaaae9); the decision agent's own review is by claude-opus-5-5 (under A97 (5), A98 (1) a different model is the independence that counts); both are bound to the evaluated commit; the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-266 trailer changing two files (1+1 and 13+0 lines): src/aieos_bootstrap/cli.py: in _run the condition that hands an argv to defer_command.run reads `type(argv) is list and argv and argv[0] == 'defer'` instead of `isinstance(argv, list) and argv and argv[0] == 'defer'`, so that an instance of a subclass of list takes cli's own parse, which refuses it with exit 2 and cli.USAGE, as a tuple and None already did; a plain list is unchanged. tests/unit/test_cli_defer.py gains the class TASK266Entry with one test, test_a_list_subclass_is_not_taken_for_defer. It closes limit (g) of TASK-263. defer_command.py, execution.py, the workflow, governor.py and every other test are unchanged; gov-AIEOS stays at L1.

## The acceptance criteria (the lines are those of the diff t266p/t266.diff and of the tip files in the clone t266/c, whose files have the bytes of the task commit)
- AC1 (the entry): met. A list subclass whose first word is defer, with the words of `defer list` and of `defer drop`, gives exit 2 and cli.USAGE with the recorder, the reader and the clock not called; the same words as a plain list reach the reader (exit 0). The test fails on the code before the change (trial: on the clone with the new test and the old cli.py, exactly the new test fails: the list subclass reached the reader and gave exit 0 and the text form of an empty log).
- AC2 (nothing else changes): met. The diff holds one changed line of cli.py and the 13 added lines of the test; the other tests of test_cli_defer.py and of test_cli.py pass unchanged (suite and CI).
- AC3 (scope and bytes): met. The task commit changes the two files of the write set and no other, with the bytes tried in the scratch clone (the commit script read the contract's hashes by command and checked the clone's bytes, the working files and the committed blobs); numstat 1/1 and 13/0; the tree of the task commit equals the clone's tree plus the contract (the commit script's ls-tree comparison).
- AC4 (CI): the runs of the task branch (in the comparison below), both success; Ran 4133, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 337, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4665 run, 0 failed, tests from 17e42fd2, src from the tip" and no FAIL or ERROR line; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC5 (reviews): the Haiku 5.5 review (its six answers, in the review record cited in the header) and the decision agent's own review, both bound to the evaluated commit before any fast-forward of main.
- AC6 (records and limits): below.

## Limits, each "Blocks v0.1: no"
- (a) The elements of the argv are not checked in cli._run: defer_command.run checks its own form.
- (b) A str subclass equal to defer as the first word is still handed to defer_command.run (the test is on the type of argv only).
- (c) The other isinstance uses of cli.py (:452 and :544 over a step's findings, :899 and :944 over the answers of the recorders) do not concern argv and are not changed; that a dict subclass from an internal recorder would pass :899 and :944 is a separate low-value limit and no DEF item is opened for it (D-9834).
- (d) The touch and the flow limit of specification 7 revision 27 are not part of this task; DEF-0158 stays open for them.
- (e) The base-tests run was made one module per process.
- (f) Departures of the trial steps, ruled in the decisions: a script copy made by chained global substitutions rewrote one constant wrongly before it ran (the assembler's T1 path; D-9836 ruled that a copy is made only by the substitutions listed one by one); a stale comment in check_task266.sh :2 and the route's header comments (no effect); a Python syntax check written with `python -c` that the command guard refused before it ran, in a call that also created files (rule 14), and its re-send, which ran a `bash -n` check in the creating call (rule 14); ruled at D-9841.
- (g) The module docstring of cli.py (lines 24-29) says that _run hands argv[1:] to defer_command.run and that a wrong form is exit 2 and defer_command.USAGE; it does not say that a list subclass takes cli's own parse and gives cli.USAGE (the Haiku review's finding 6: an omission, not a wrong statement; line 36 says argv is exactly a list of str). A follow-up candidate under DEF-0158 at the module's next change.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open: the touch and the flow limit remain.

## The comparison of the task branch CI, unedited
```
6f237947e649d30ddfaa3af57dd95c94c4fb0fbf9792d15f17120bad375f30f9 *check_task266.sh
ids: tip 8bc7944f89ae42b2f0fad25ce8121d949fa3b543 contract commit 2a122219d6989f98c891623b386c6e55e430f248 contract base 17e42fd27d37e1677c991d8cd9dd9a5a1d0c741e contract sha256 10eedfa3ea3b4b36019a0afa1ed3784a6e0962003ec7f3d2bd497cc9a1afc112 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t266p/at_t266_branch/log_48338312282.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"8bc7944f89ae42b2f0fad25ce8121d949fa3b543"
count 1 (want 1): "headBranch":"task/TASK-266"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-266 contract commit 2a122219d6989f98c891623b386c6e55e430f248 base 17e42fd27d37e1677c991d8cd9dd9a5a1d0c741e
count 1 (want 1): G0 contract sha256 10eedfa3ea3b4b36019a0afa1ed3784a6e0962003ec7f3d2bd497cc9a1afc112
count 1 (want 1): 8bc7944f89ae M	src/aieos_bootstrap/cli.py
count 1 (want 1): 8bc7944f89ae M	tests/unit/test_cli_defer.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-266, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 337, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 337, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4665 run, 0 failed, tests from 17e42fd27d37e1677c991d8cd9dd9a5a1d0c741e, src from 8bc7944f89ae42b2f0fad25ce8121d949fa3b543
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4133 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 246 tests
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
f3afbf893b8dcc93c985ce3aff1b433cb771644e2afb3d848e946df32ee524dc *check_main266.sh
tip 8bc7944f89ae42b2f0fad25ce8121d949fa3b543 prefix 8bc7944f89ae
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"8bc7944f89ae42b2f0fad25ce8121d949fa3b543"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 8bc7944f89ae M	src/aieos_bootstrap/cli.py
count 1 (want 1): 8bc7944f89ae M	tests/unit/test_cli_defer.py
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
