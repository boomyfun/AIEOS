TASK-261 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-09). The 19 failing names of the GOV-003 base-tests step and the two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9758, after the review D-9757 and the decisions D-9743, D-9744 C5 and D-9747 to D-9757; not the owner's acceptance and not a governor result. Bound to the head 5848ed77e81f1f6b67d933fdcdb0ee613b0d8245 of the branch task/TASK-261 (one task commit, tree c60458d2fe37d17e0b1292a7fe821ca1b3b4b142, diff sha256 7216a0eceddebb688fc194d9cf5bfc53f40d8766610c2bfaa8434d95abd97b3c) and to the contract docs/tasks/TASK-261.yaml (sha256 eddc084e0a4b40f0327069313c4586c8798aea0b3c373fe8f5cb43999bd0e5ae, on main at 8bbbe3249e98dbba32b76020334a0eba460d14cb, base 71d7f6818664c86e06af1cec29990a7e59327bfc). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The other-model review is by claude-haiku-5-5 (report t261p/review_out_t261.txt, sha256 703c3c07aa5910d87fff5cb591689d9245414f09a1c1f9b3d6a3a1a7ec3e6a47) and the decision agent's own by claude-opus-5-5 (D-9757; under A97 (5), A98 (1) a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-261 trailer changing four files (27+13, 73+36, 9+0 and 160+40 lines): src/aieos_bootstrap/decision_replay.py (the matching loop of _manifest_finding moved out unchanged as _matched_manifests, which _manifest_finding calls and whose list it checks as before; two wording changes of the accepted-limit text), src/aieos_bootstrap/decision_replay_texts.py (check_texts compares the pin that the saved run logs print with the governor pin; takes the manifest only from the CI replay's list, among those whose files hold the SHA-256 of the saved files, the first whose reviews_sha256 is the wanted one, else the first; the entry has the -P guard before its other imports, checks every event file it reads with records.check_log and the canonical-form check, and prints its usage line as a FAIL line; the docstring says what the code does), tests/unit/test_decision_replay_acceptance.py (one test that _manifest_finding takes its candidates from the helper) and tests/unit/test_decision_replay_texts.py (the tests of the new behaviour). It follows TASK-260 (DEF-0137 point (1), the local replay mode) and closes findings of that task's Haiku review that D-9743 ruled limits. gov-AIEOS stays at L1; governor.py, the workflow, the pins and every other test are unchanged.

## The acceptance criteria
- AC1 (the pin): met. decision_replay_texts.py :99-104 reads the runs by _ci, calls evaluation_sources.pinned_governor over every run's log text and gives "texts: pin: <detail>" (no line of the job, no pin line, different pins) or "the pin that the saved run logs print differs from the governor pin". Tests in TheCheck and TheRealSteps (the real-steps fixture prints the pin line).
- AC2 (the extraction): met. _matched_manifests (decision_replay.py :579-618) is the old loop, line for line; _manifest_finding (:552-576) keeps its own parse and the record_id guard; the order and the strings are unchanged (D-9757, Haiku finding 1). Test: TheManifest.test_the_manifest_finding_takes_its_candidates_from_matched_manifests.
- AC3 (the selection): met. _manifest_of (decision_replay_texts.py :71-83) keeps only the replay's matched payloads whose files equal the saved files, prefers the first whose reviews_sha256 is the wanted one, else the first; :111-117 calls the real _matched_manifests over prepared['lines'] and loaded['provenance']. Tests in TheCheck and TheRealSteps, the last asserting that the real selection returns two.
- AC4 (the guard): met. The guard is at :48-50 after only "import sys" and before the other imports; the docstring gives python -B -P -m aieos_bootstrap.decision_replay_texts. It only detects a missing -P; the defence is the invocation (limit (a)).
- AC5 (F6, F9, F3): met. check_log and _form_findings run on every event file read (:224-231); the usage line is a FAIL line (:159); the read_ci_data test compares with the real step's findings.
- AC6 (wording): met in substance; the points that still overstate are limit (g). No clock is read on the path (D-9757's Grep of six modules).
- AC7 (scope and bytes): met. The task commit changes the four files of the write set and no other, with the bytes tried in the scratch clone: decision_replay.py 18a18d7c7ff796e9220594b9c511ac1a5dc35b5e1f7046adffdd8c7e0bbc4172, decision_replay_texts.py 43ce60604cbf053609304453acf04c104acbd82dc15abfd52ef95bb4e94c0309, test_decision_replay_acceptance.py 4cf982eedc2e92939232caa22a3500659a0b81b9ecc281188fbd019cac3fa192, test_decision_replay_texts.py 3639314ee65e0127ac8117674df30686ba7c2e354a7a5cedf8294e3a1bbba2c9 (D-9757 C1: `git show <tip>:<path> | sha256sum` and sha256sum of the clone, all eight equal AC7); numstat 27/13, 73/36, 9/0 and 160/40 as the contract's SIZE line.
- AC8 (CI): aieos-checks run 48251576940 and aieos-native run 48251576885 on the task branch, both success; Ran 4103, 287 and 246 tests; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; deterministic_rule and OPS-003: files 335, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4624 run, 19 failed, tests from 71d7f681, src from 5848ed77" with 19 failing names, pre-registered from the local run of that step (D-9750 E2; the 19 names and their causes are below); the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC9 (reviews): the Haiku 5.5 review (no false pass found; its findings are ruled in D-9757) and the decision agent's own review (D-9757, result pass as far as the commit goes), both bound to the evaluated commit before any fast-forward of main.
- AC10 (records and limits): below.

## The 19 failing tests of the GOV-003 base-tests step, with their causes (D-9757)
The step runs the tests of the contract's base_commit (71d7f681, TASK-260's suite) against the src of the change and reports failing tests without failing. All 19 are in the base's tests/unit/test_decision_replay_texts.py; each fails because a stand-in of that file has not the shape that the changed code reads, or because the entry's behaviour was changed on purpose. None of them shows a check of the base that the change no longer makes (D-9757); the task commit updates that test file (160 lines added, 40 removed), and the updated tests pass in the CI of the task branch (AC8).
- 13 tests of TheCheck (including the three subtests [none], [two] and [another commit] of test_no_manifest_and_two_manifests_give_a_finding): the base stand-in of evaluate_command._ci returns runs `[{'run': 1}]` (base test file :51) and the changed check_texts reads `run['log']` (decision_replay_texts.py :100): KeyError 'log', reported as "texts: the check raised KeyError".
- 3 tests of TheRealSteps: the real _ci gives runs with a log; the base fixture prints no pin line, so a pin finding is appended (:101-102); then `prepared['lines']` (:111) raises KeyError because the base's check builds `prepared` without 'lines' (base test file :207-209); the exception discards the findings gathered before it (limit (e)), so only "texts: the check raised KeyError" is returned.
- 3 tests of TheEntry: the base call does not stand in for records.check_log and decision_replay._form_findings, and its two-line stand-in event log is refused by the entry's new check (decision_replay_texts.py :225-231), as logged by the step.

## Limits, each "Blocks v0.1: no"
Limits of TASK-260 closed by this task: (3) the two-manifest case, (11) the stand-in wording of the test module's docstring, (12) the pin lines of the saved logs, (13) the read_ci_data test (it now compares with the real refusal's findings), (14) the -P guard of the entry (its detection only, see (a)), (15) in part (every event file is checked; the stop at the first event file that has a finding, where the CI entry goes on, stays: fail closed), (16) the usage line. Limits (1), (2) and (4) to (10) of TASK-260 stay. New limits:
- (a) The guard only detects a missing -P; the defence is the invocation from a fresh checkout. Under -m the package __init__ runs before the guard.
- (b) No test runs the guard as __main__ (the helper and the text positions are tested).
- (c) When several manifests of the replay fit, the first in log order is taken, and no test checks the order: a last-in-order selection passes every test.
- (d) The "unreadable" sub-case of the selection test feeds a payload that _matched_manifests cannot return.
- (e) When a later step raises (a refusal of _reviews, or a KeyError) check_texts returns only that exception's findings and discards those gathered before it (a pin finding, for example): the verdict is a failure either way.
- (f) Weak or missing tests (recommended for the next change of the module): the delegation test of _manifest_finding cannot detect a change of the matching rules (the old TheManifest tests do); two read_ci_data tests compare with the step's own output (they detect routing, not wording); the rejected-manifest TheCheck test is mock-backed (the real-steps test backs it); untested: several runs with different pins or one without a pin line, the "N different values" text, two or more event files and the early return, the real check_log and _form_findings on a bad line in the entry (mocked in every entry test), the reviews path with real steps, the early return after _reviews.
- (g) Wording that still overstates in committed files: decision_replay_texts.py :29 "checks every tracked event log as the CI entry does" (true for a pass only), :31 "prints the findings or TEXTS OK" (it omits the FAIL usage and argument lines and the LIMIT lines), :15 "whose files hold the SHA-256 of the saved files" (the code compares the whole files list, names and hashes); the docstring of the test module :2-4 (the class TheRealSteps runs the real steps, but its reviews step is not run: check passes None).
- (h) The Haiku review report is saved as written without the two-space indent that the harness shows (as accepted at D-9729); the hash binds the saved file.
- (i) The interim condition of D-9743 C3 ends as D-9757 C5 sets: a TEXTS OK may be cited only after the main CI run of the accepted commit has completed with success and matches its shape file, and then only as worker-supplied, same-lineage evidence with the limits above, never as a decision; the invocation with -B -P from a fresh checkout never ends.
- (j) The local base-tests run that made the shape file differs from the CI step in Python (3.14.0 on Windows against 3.12), in being a clone and not a worktree, in a time limit of 1500 s per group and in the tar option --force-local; its first script stopped on the tar defect (D-9755) and its output is kept.

## The count (master plan section 6 point (6) (c))
A product task. No planned clean-up item remains after D-9717; TASK-257 and TASK-258 were accepted without a clean-up task between them (a departure from revision 18 found at D-9716; this task does not repair it). Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0137 stays open until the first real use of the module (AC10 of TASK-260).

## The 19 failing tests of the GOV-003 base-tests step, unedited (the lines of the local run t261p/base_tests_261b_out.txt, which the branch CI printed again)
```
FAIL: test_a_ci_mapping_that_differs_from_the_manifests_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_ci_mapping_that_differs_from_the_manifests_gives_a_finding)
FAIL: test_a_ci_record_that_the_log_does_not_hold_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_ci_record_that_the_log_does_not_hold_gives_a_finding)
FAIL: test_a_manifest_that_names_reviews_with_no_reviews_text_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_manifest_that_names_reviews_with_no_reviews_text_gives_a_finding)
FAIL: test_a_refusal_of_the_inputs_gives_its_reason_and_detail (test_decision_replay_texts.TheCheck.test_a_refusal_of_the_inputs_gives_its_reason_and_detail)
FAIL: test_a_review_record_that_the_log_does_not_hold_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_review_record_that_the_log_does_not_hold_gives_a_finding)
FAIL: test_a_reviews_text_given_with_no_reviews_sha_in_the_manifest_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_reviews_text_given_with_no_reviews_sha_in_the_manifest_gives_a_finding)
FAIL: test_a_reviews_text_with_another_sha_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_reviews_text_with_another_sha_gives_a_finding)
FAIL: test_files_that_differ_from_the_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_files_that_differ_from_the_manifests_give_a_finding)
FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [none]
FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [two]
FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [another commit]
FAIL: test_no_reviews_text_and_no_reviews_in_the_manifest_is_a_pass (test_decision_replay_texts.TheCheck.test_no_reviews_text_and_no_reviews_in_the_manifest_is_a_pass)
FAIL: test_texts_that_agree_with_the_log_give_no_finding (test_decision_replay_texts.TheCheck.test_texts_that_agree_with_the_log_give_no_finding)
FAIL: test_a_finding_gives_a_fail_line_and_exit_one (test_decision_replay_texts.TheEntry.test_a_finding_gives_a_fail_line_and_exit_one)
FAIL: test_a_reviews_file_is_read_by_path_under_its_cap (test_decision_replay_texts.TheEntry.test_a_reviews_file_is_read_by_path_under_its_cap)
FAIL: test_the_named_line_is_checked_and_a_pass_prints_texts_ok (test_decision_replay_texts.TheEntry.test_the_named_line_is_checked_and_a_pass_prints_texts_ok)
FAIL: test_a_log_that_lacks_a_ci_record_gives_a_finding (test_decision_replay_texts.TheRealSteps.test_a_log_that_lacks_a_ci_record_gives_a_finding)
FAIL: test_one_changed_byte_of_a_saved_ci_file_gives_a_finding (test_decision_replay_texts.TheRealSteps.test_one_changed_byte_of_a_saved_ci_file_gives_a_finding)
FAIL: test_the_texts_that_made_the_records_give_no_finding (test_decision_replay_texts.TheRealSteps.test_the_texts_that_made_the_records_give_no_finding)
```

## The comparison of the task branch CI, unedited
```
85d514bc9183095c6232d12d959c654ab17a9b2a38be3a47d514801bedfa5c73 *check_task261.sh
ids: tip 5848ed77e81f1f6b67d933fdcdb0ee613b0d8245 contract commit 8bbbe3249e98dbba32b76020334a0eba460d14cb contract base 71d7f6818664c86e06af1cec29990a7e59327bfc contract sha256 eddc084e0a4b40f0327069313c4586c8798aea0b3c373fe8f5cb43999bd0e5ae log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t261p/at_t261_branch/log_48251576940.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"5848ed77e81f1f6b67d933fdcdb0ee613b0d8245"
count 1 (want 1): "headBranch":"task/TASK-261"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-261 contract commit 8bbbe3249e98dbba32b76020334a0eba460d14cb base 71d7f6818664c86e06af1cec29990a7e59327bfc
count 1 (want 1): G0 contract sha256 eddc084e0a4b40f0327069313c4586c8798aea0b3c373fe8f5cb43999bd0e5ae
count 1 (want 1): 5848ed77e81f M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): 5848ed77e81f M	src/aieos_bootstrap/decision_replay_texts.py
count 1 (want 1): 5848ed77e81f M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): 5848ed77e81f M	tests/unit/test_decision_replay_texts.py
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
count 1 (want 1): G0 scope: task TASK-261, commits 1, paths 4, failures 0
count 1 (want 1): deterministic_rule: files 335, changed paths 4, findings 0
count 1 (want 1): OPS-003: files 335, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4624 run, 19 failed, tests from 71d7f6818664c86e06af1cec29990a7e59327bfc, src from 5848ed77e81f1f6b67d933fdcdb0ee613b0d8245
lines starting FAIL: or ERROR: 19 (want 19, the failing names of the local base-tests run, D-9750 E2)
count 1 (want 1): FAIL: test_a_ci_mapping_that_differs_from_the_manifests_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_ci_mapping_that_differs_from_the_manifests_gives_a_finding)
count 1 (want 1): FAIL: test_a_ci_record_that_the_log_does_not_hold_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_ci_record_that_the_log_does_not_hold_gives_a_finding)
count 1 (want 1): FAIL: test_a_manifest_that_names_reviews_with_no_reviews_text_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_manifest_that_names_reviews_with_no_reviews_text_gives_a_finding)
count 1 (want 1): FAIL: test_a_refusal_of_the_inputs_gives_its_reason_and_detail (test_decision_replay_texts.TheCheck.test_a_refusal_of_the_inputs_gives_its_reason_and_detail)
count 1 (want 1): FAIL: test_a_review_record_that_the_log_does_not_hold_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_review_record_that_the_log_does_not_hold_gives_a_finding)
count 1 (want 1): FAIL: test_a_reviews_text_given_with_no_reviews_sha_in_the_manifest_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_reviews_text_given_with_no_reviews_sha_in_the_manifest_gives_a_finding)
count 1 (want 1): FAIL: test_a_reviews_text_with_another_sha_gives_a_finding (test_decision_replay_texts.TheCheck.test_a_reviews_text_with_another_sha_gives_a_finding)
count 1 (want 1): FAIL: test_files_that_differ_from_the_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_files_that_differ_from_the_manifests_give_a_finding)
count 1 (want 1): FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [none]
count 1 (want 1): FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [two]
count 1 (want 1): FAIL: test_no_manifest_and_two_manifests_give_a_finding (test_decision_replay_texts.TheCheck.test_no_manifest_and_two_manifests_give_a_finding) [another commit]
count 1 (want 1): FAIL: test_no_reviews_text_and_no_reviews_in_the_manifest_is_a_pass (test_decision_replay_texts.TheCheck.test_no_reviews_text_and_no_reviews_in_the_manifest_is_a_pass)
count 1 (want 1): FAIL: test_texts_that_agree_with_the_log_give_no_finding (test_decision_replay_texts.TheCheck.test_texts_that_agree_with_the_log_give_no_finding)
count 1 (want 1): FAIL: test_a_finding_gives_a_fail_line_and_exit_one (test_decision_replay_texts.TheEntry.test_a_finding_gives_a_fail_line_and_exit_one)
count 1 (want 1): FAIL: test_a_reviews_file_is_read_by_path_under_its_cap (test_decision_replay_texts.TheEntry.test_a_reviews_file_is_read_by_path_under_its_cap)
count 1 (want 1): FAIL: test_the_named_line_is_checked_and_a_pass_prints_texts_ok (test_decision_replay_texts.TheEntry.test_the_named_line_is_checked_and_a_pass_prints_texts_ok)
count 1 (want 1): FAIL: test_a_log_that_lacks_a_ci_record_gives_a_finding (test_decision_replay_texts.TheRealSteps.test_a_log_that_lacks_a_ci_record_gives_a_finding)
count 1 (want 1): FAIL: test_one_changed_byte_of_a_saved_ci_file_gives_a_finding (test_decision_replay_texts.TheRealSteps.test_one_changed_byte_of_a_saved_ci_file_gives_a_finding)
count 1 (want 1): FAIL: test_the_texts_that_made_the_records_give_no_finding (test_decision_replay_texts.TheRealSteps.test_the_texts_that_made_the_records_give_no_finding)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4103 tests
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
c3001824498c7e2df1ef8ba4040df14b56129ef68fb06986a639c268777bcad3 *check_main261.sh
tip 5848ed77e81f1f6b67d933fdcdb0ee613b0d8245 prefix 5848ed77e81f
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"5848ed77e81f1f6b67d933fdcdb0ee613b0d8245"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 5848ed77e81f M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): 5848ed77e81f M	src/aieos_bootstrap/decision_replay_texts.py
count 1 (want 1): 5848ed77e81f M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): 5848ed77e81f M	tests/unit/test_decision_replay_texts.py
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
