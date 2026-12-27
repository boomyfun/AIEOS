# TASK-364: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11782. Not the owner's acceptance. Effect: advisory. Bound to the commit 06d515efe60bc7be28506829adcac4f8faed1153 on the branch task/TASK-364 (two commits on main 4ddc25d83ac9bea78e07a9c450340d122cd3969f) and to the contract docs/tasks/TASK-364.yaml (base_commit be0004961a01d6bfcc55ef524983d2d40004ef7b). Risk critical (.github/**); owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; two of the three reviews are of the worker's and the decision agent's model family and are not independent.

## What the task did
CI revision 56. Every step that only checks now runs before every step that runs code of the pushed commit; the GOV-003 base tests step takes "no task" and the base commit from the outputs of G0 task detection, no longer from ../task.json; SEC-001 fails when the collect step did not succeed. No pattern, list, pin, permission, secret, token or trigger changed or added. One change of reach: the real git file modes step now also does not run when a check step before it failed (the job is red then). The two commits: 6dbc6016284b234dbdb32d2d881a0eda31f7763b (workflow, DM A66, D-11780) and 06d515efe60bc7be28506829adcac4f8faed1153 (tests).

## What the runner showed
Task branch: aieos-checks run 52153004326 and aieos-native run 52153004304, success; the read by script ended "mismatches: 0" (72 of 72). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. SEC-001's new failure and the case of empty outputs of G0 detect are shown in scratch only.

## Slips and stops of this task
- A free call held "2>&1" (D-11779 (2)).
- Five free calls searched with a shell grep whose pattern held "|" or "(", one also with "2>&1", and one call wrote a script and ran it (D-11780 (6)).
- A wrong count in a prompt to the decision agent (one Read and one Grep, not two Reads; D-11781).
- Two free calls used a shell grep with "(" and "|" after the mend of D-11780 (6) (D-11782 (2)); free_calls.py gets a CHECK line for it before batch 35 ends.
- No stop in the chains of D-11780 and D-11781.

## The criteria
- AC1: met. A script shows 27 steps in the order of the contract, 21 blocks byte-identical and every differing line of the others; each is one that a work item names (two G0 detect lines count as W3, D-11781 (3)).
- AC2: met in scratch, 14 of 14 cases as wanted (with AC3).
- AC3: met in scratch.
- AC4: met with a reading (D-11780 (3)): one moved line holds a non-ASCII character; it stands once in the base and once in the new file and no commit brings it in. Not "met as written".
- AC5: the branch part is met (above and Evidence). The part on main is checked after the landing.
- AC6: met by the reviews and limits below; the dated line on DEF-0162 is added with the records.

## Reviews of the evaluated commit
(R1) other_model_review, agent-aadc5d3e33347e86e, claude-haiku-5-5. (R2) decision_agent_review, agent-afe75334c7d4acb6b, claude-opus-5-6. (R3) second decision_agent_review for human_review, agent-a02ea8077acaaefd2, claude-opus-5-6. Each names both commits.
R1's gap (D-11782 (3)): it did not read G0 scope, the base run, the candidate script and deterministic_rule to lint line by line, against its brief. It read every changed line, the whole order and the five test files. The unread text is old text, byte-identical or with its differing lines printed by script. So R1 gives no other-model opinion on whether an unread moved step needs something from its old place; the runner, where all 27 steps succeeded in the new order, and R2 and R3, which looked for that and found none, answer it. R2 and R3 are of the acceptor's lineage.

## One state for each finding
(workflow lines are of the file at the evaluated commit; tests under tests/integration)
- Workflow :273-274 (revision 48, the file-mode step "before the G0 scope step"), :321-323 (revision 51, SEC-001 "can pass while the run is red"), :394-395 (revision 55, SEC-001 does not judge the collect step) (U; R1, R2, R3): true; each understates today's check. To the next workflow revision.
- Workflow :406 ("task O" and not TASK-364) and :505-506 (the description of detect does not list its two outputs) (W): to the next workflow revision.
- Workflow :253-254 (revision 45, set hash "before the replay step") (W): still true. No action.
- Workflow :1280 (the comment says "this step" in the G0 scope copy) (U): true. Clean-up task.
- test_ci_real_git_step.py:113-115 and test_ci_set_hash_step.py:118-120 (names and two docstring criterion references) (U): true. Clean-up task.
- test_ci_lint_step.py:3 and :69 (W): still literally true. Clean-up task.
- No test pins the base tests step's env values, any further env key such as BASH_ENV, "id: g0", the values detect writes or the whole order (test_ci_step_forms.py:95-104, :126) (test strength; B by R1): true; the committed values are right. A point of DEF-0162, never a mere limit; a criterion of the next clean-up task.
- G1 build and the three test steps take "no task" from ../task.json (:2979, :2989, :2997, :3005) (B by R1): true, not new, the contract names it. DEF-0162.
- The workflow that runs is the pushed commit's own (R2, R3): true, not new. DEF-0162.
- "it decides nothing" (:1416-1417, :2659-2660) and the sentence at :2654: ruled true (D-11780 (4), D-11781 addendum). No action.
- The comment :3018 and the message :3027 about G0 detect: follow from W3. No action.
- Base tests also run pushed code and are not listed at :408-409; SEC-001 may end before the new sentence when commits.txt is missing (:875-879); step is red either way (W). No action.
- The moved line with a non-ASCII character (:2602): AC4 reading above.

## Known limits, in full
- The contract's (1) to (5).
- G1 build, unit_test, integration_test and property_test still take "no task" from ../task.json.
- The workflow that runs is the pushed commit's own copy, so a push that changes it can reorder or silence a check; the objective's sentence holds only for a push that leaves it as it is.
- SEC-001's new failure and the empty-output case of G0 detect are not tried on the runner.
- The changed tests compare text only.

## Accepted limits (each "Blocks v0.1: no")
- L-A: SEC-001's new failure and the empty-output case of G0 detect are not tried on the runner. Blocks v0.1: no: a failed collect step already makes the job red, and empty outputs end the base tests step with 1.
- L-B: wording (the old header sentences, test names, docstrings, the comment). Blocks v0.1: no: words only.
The ../task.json point, the shared runner and the pushed commit's own workflow are not limits; they belong to DEF-0162.
Count of accepted limits of this task: 2 (L-A, L-B).

## The base test failures
7, the seven that the contract's BASE TESTS line names: test_the_step_stands_once_between_the_bandit_step_and_the_last_step, test_it_stands_once_between_the_replay_step_and_the_scope_step, test_the_secret_scan_is_this_text, test_it_stands_once_between_the_owner_kept_step_and_the_replay_step, test_each_broken_run_line_exits_one, test_no_task_and_failing_tests_still_exit_zero, test_the_step_does_not_ignore_its_failure_and_has_its_limit.

## Size
Numstat by git's patience count, added and removed: 566 533 aieos-checks.yml; 3 3 test_ci_lint_step.py; 2 2 test_ci_real_git_step.py; 1 1 test_ci_secret_scan.py; 2 2 test_ci_set_hash_step.py; 4 4 test_ci_step_forms.py. Outside tests 1 file, 1099 changed lines, above the limit of 500 by the contract (rule 15, D-11753 (7)).

## Evidence
.github/workflows/aieos-checks.yml: SHA-256 e9aa04656ccec527f95bd48f4b122596d27573fd5d2e93039d1ef94fabaaadda, 232704 bytes, 3049 lines
tests/integration/test_ci_lint_step.py: SHA-256 82ae083eda0f2cc7b2b1fa0cf7ff9f6ba6fd2cb4a3bc6d88c535c744d4836d8e, 8291 bytes, 161 lines
tests/integration/test_ci_real_git_step.py: SHA-256 dd18afe7b89f92385c42a002745c471fbe328c2eaee88057d3518855dd7abea8, 6955 bytes, 140 lines
tests/integration/test_ci_secret_scan.py: SHA-256 a42b4dcf8e5fdf983941045f6ad5a5098d29649fa36cac42e6b7773552cd6767, 3712 bytes, 87 lines
tests/integration/test_ci_set_hash_step.py: SHA-256 12b2f8e3a7588f3ad11982f02165744b41d3c4ea4a6ea8fa76cbd177e41eb254, 8262 bytes, 181 lines
tests/integration/test_ci_step_forms.py: SHA-256 16f3aca8a89d2a9a23f09ea25af41d9cebca81ba594b0e28e34724146deed278, 8847 bytes, 160 lines
Commit scan (the push check): 1207 and 12 added lines, the messages and the names: 0 hits.
Rule and lint runs: deterministic_rule: files 375, changed paths 6, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 2, paths 6, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 06d515efe60bc7be28506829adcac4f8faed1153
GROUP unit: modules 144, tests 4922, modules not exit 0: 0
GROUP integration: modules 56, tests 334, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect named TASK-364; scope commits 2, paths 6, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 1; GOV-003 6 of 6, lists equal with 44 entries; OPS-002 0 of 6; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 6, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 33 decision records, 30 replayed and passed, failed 0, 3 not replayed; tests run and skipped: unit_test 4922 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped; GOV-003 base tests 5514 run, 7 failed (above).

## The measurement (section 8 of the sheet)
TASK-364 is the second task accepted under version 3 of the rules; the comparison is due after three.

## Open items
- DEF-0162: open, taken in part (the order and the input of the base tests). Dated line with the records. Whether it still blocks v0.1 is ruled with the records (D-11782 (9)).
- DEF-0030: open; the collect-step point of TASK-363 is done. Dated line with the records.
- DEF-0024, 0031, 0101, 0115, 0121, 0137, 0139, 0148, 0155, 0168, 0211, 0213: still open, not related.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 2 (L-A, L-B).
Open items 73; items that block v0.1: 4 at the acceptance and 3 after D-11784. TASK-364 is the first accepted task of batch 35, whose running total of limits is 2. Owed in all 152 (the count of batch 34) against 73 open, so the roadmap orders the tasks. Entries: the line on DEF-0162 counts, because point (v) is a new finding; the line on DEF-0030 does not, because it records progress and a point already recorded under D-11778.

## The landing
By D-11783: one push of the two commits to main, from 4ddc25d83ac9bea78e07a9c450340d122cd3969f to 06d515efe60bc7be28506829adcac4f8faed1153, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52156954889 and aieos-native run 52156954886, completed, success; the read by script ended "mismatches: 0" (75 of 75 checks), five replay test lines end "ok", and the pinned Resume Check line holds RC-11 PASS. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. Tests run and skipped: unit_test 4922 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped. AC5's part on main: met: the run succeeded, G0 names no task there, the base tests step says "no task" from the output of G0 task detection, SEC-001 and SEC-002 count 0 and the rule steps report 0 findings.
