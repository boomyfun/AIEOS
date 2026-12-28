# TASK-367: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11821. Not the owner's acceptance. Effect: advisory. Bound to the commit 88f73ac4ec5d37b94ea16a8e9205867708c26099 on the branch task/TASK-367 (two commits on main 09d071b9763fe06859f09bf0c2bbb41825e73470: 365f155369d0795002fab3962645ebaed5646fb5 and its mend) and to the contract docs/tasks/TASK-367.yaml (base_commit 824bf526dbeb4f80d5b50b0a9b79dc219ec6c861). Risk high (tests/**); owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent's review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the other-model review.

## What the task did
Two tests that DEF-0194 asked for before any class is raised above L1. One runs `aieos evaluate` in memory on the repository's own policy text, changed in three places, to row 4 with the evidence profile the governor derives; two more runs of it do not accept. The other shows that one lowered external CI record among two gives no CI_CLASS_VERIFIED. No file under src/, no policy value and no class changed.

## What the runner showed
Task branch: aieos-checks run 52246208416 and aieos-native run 52246208373, success; the read by script ended "mismatches: 0" (59 of 59). G0 named TASK-367, commits 2, paths 2, failures 0; no changed path under .github/.

## Slips and stops of this task
- D-11817 (1): the session moved to the project folder before that was brought to the decision agent; text beside a tool call; shell searches with "|" or "(" in free calls.
- D-11818 (5): text beside a tool call at transcript lines 672, 764 and 1010, the last one knowing; one call refused by the text guard at line 683 (nothing ran); shell searches with "|" again.
- D-11819 (7): a wrong expected type name in a first draft of the mend (corrected from the policy's own word); the request said 26 pinned files where there are 27; one extra run of the compaction check at line 1411.
- D-11820 to D-11821: shell searches with "|" or "(" in three free calls (transcript lines 1782, 1996 and 1997), after D-11818 (5) had named the same; the reading step after a compaction was sent before its check had printed nothing (transcript line 1849; it only read, and the reading had been done).
- One stop: the decision agent's review of the first commit found that the made-up task commit changed two files where AC1 asks for one (F1); the Haiku review of that commit did not. D-11818 held the first push and ordered one mend.

## The criteria
- AC1: met. test_evaluation_sources.py, class TASK367TheCommandAtL2: test_the_command_reaches_row_4 asserts ACCEPT, ACCEPTED, row 4, the six dimensions and one id in ci_read_in_run, equal to the record id of the ci_fetch record in the test's log; test_without_the_reviews_the_same_command_does_not_accept asserts INSUFFICIENT_EVIDENCE at row 3 with no missing gate and the five missing types; test_with_the_switch_left_off_the_same_command_does_not_accept asserts NEEDS_REVIEW at row 5. The profile, plan, articles, governor and channel check are the real ones.
- AC2: met. test_ci_verified.py test_one_lowered_record_among_two_gives_no_status. In a scratch clone at the accepted commit both files' 179 tests pass, and with "all" turned into "any" in evaluation.py _ci_verified exactly that test fails.
- AC3: met. The command reached row 4 under AC1's terms; no product code and no stand-in was changed to get the result. The mend changed the made-up commits because they did not have the shape of a real task.
- AC4: met. Only the two files of the write set changed; the suite, one module per run, passes in a clone; the base's tests pass over this commit's source in the branch CI; the scans, bandit and pyflakes are clean; the branch CI succeeded and names TASK-367.
- AC5: met: the limits are stated below.
- AC6: met. The two reviews are below; each brief asks the question of D-11784 (3), and each answers that no added line ends the process early, prints test-result lines, replaces the runner or writes a file a later step reads. Tests run and skipped are in Evidence.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a83757a49f8040f6c, claude-haiku-5-5: 7 findings, all W. (R2) decision_agent_review, agent-abfc96a737689a632, claude-opus-5-6: 9 findings, all W. Each names the commit. Neither ran code. No finding of class B or U.
The two reviews of the first commit 365f1553 (agent-a1ac85c155b7d6bca, claude-haiku-5-5; agent-a50a6b490ad78acd9, claude-opus-5-6) lapsed with the mend. Their one holding finding was F1 (class B): the made-up contract and the changed record stood in one commit, and a typed diff answer hid it; with a true diff two of the three runs gave row 3. The mend puts the contract in its own commit below the task's and computes each diff from the two trees.

## One state for each finding
- The CI intake is a stand-in: its file hash is 64 times "f", the CI text is "x" and the run's log is a third text, and the log's steps and jobs are not those of the run (R2 W1, W2; R1 2). AC1 allows the stand-in. L-A.
- The stand-ins do not look at all their arguments: read_ci_data takes any, read_log and append pass over the root, fetch passes over the run id, and the append compares the log's hash only when one is given (R2 W3, W4; R1 1). L-A. tests/unit/test_evaluate_command.py line 72 compares the hash strictly.
- The change request CHG-0001, docs/m.md and docs/measurements/made-up.md that the policy lines name do not exist (R2 W6): the product checks their form only. autonomy.py lines 37 to 39 say so of the change request and the metrics, and evaluation_policy.py line 18 says that no code opens the record of p_cred. Whether they are approved is the approver's. L-B.
- The two runs that do not accept do not assert next_task_state (R2 W5). AC1 does not ask for it. No action.
- A failed comparison in the stand-in append shows only the exception's name, not the two hashes (R1 6; R2 answer (i)). That it makes the test fail is known by reading (evaluate_command.py lines 306 to 311 make it a refusal, and the test then fails on the result), not by a run. No action.
- The run with the switch off keeps the levels and p_cred lines, while the repository holds neither (R1 3). AC1 asks for "the same command" with auto_accept of low "as the repository holds it"; that is what the run does. No action.
- The levels block also writes medium, high and critical at L1 (R1 4). The policy form asks for one line per risk class; it is part of the second named change. No action.
- "The mixed case of D-11804 (2) and (4)" (R1 5; R2 could not check it): checked at the decision: (2) says the code requires all records, (4) names the mixed case. True.
- AC5 does not name the limits of the stand-ins (R1 7, R2 W1, W6): they are stated here. L-A, L-B.
- The contract's SIZE line gives the trial's counts (R2 W7): the true counts are under Size.
- "the code asks this of all the records" does not say what "this" is (R2 W8), and the class docstring speaks of three changes where the run with the switch off has two (R2 W9): wording. DEF-0165 Log, for the clean-up task.

## Known limits, in full
- The held decision and the reviews of the test are made up; nothing shows that a review happened.
- Row 4 is reached with decision-agent reviews standing for the three human reviews and with two model reviews, without an approval record.
- No real CI run is read. The repository's policy holds auto_accept false for every class (the owner's value), no level and no p_cred line; no value was changed and no class is raised. The command line itself is not run.
- The evaluation is dated 2026-11-26 while the CI lines of the made-up log carry another date; nothing compares them.
- The older helper scenario() of test_evaluation_sources.py (lines 152 to 165) still types its diff answer and puts the contract and the change in one commit; it serves many older tests and stays as it is.
- L-A, L-B below.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the command test does not exercise the binding of the real CI intake and would not notice a wrong root, commit or run id handed to its stand-ins. Blocks v0.1: no: the intake, the reader and the writer have their own tests, and no class is above L1.
- L-B: an L2 line and a p_cred line that name records which do not exist reach row 4. Blocks v0.1: no: stated in the two modules; the policy holds neither line and both values are the owner's. Before any class is raised, whoever approves it checks that the named records exist (DEF-0194 Log).
Count of accepted limits of this task: 2.

## The base test failures
None: GOV-003 base tests 5554 run, 0 failed.

## Size
Numstat, main to the commit, added and removed: 9 0 test_ci_verified.py; 129 3 test_evaluation_sources.py; in all 138 added and 3 removed. Outside tests 0 files. The contract's comment says 124 and 2, the counts of its trial; the mend added the rest.

## Evidence
tests/unit/test_ci_verified.py: SHA-256 04b1d2b083eb006b5a1bb1e1d519092c022a0c9b1b4ea89fc23df310cc403c5a, 22642 bytes, 498 lines
tests/unit/test_evaluation_sources.py: SHA-256 d8d4e5008a0acc43619325c733cb69f79b7a349163ddb280a45e974c770c1ded, 119444 bytes, 1910 lines
Commit scans (the push check): 124 and 22 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 376, changed paths 2, findings 0; OPS-003: files 376, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 2, paths 2, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 88f73ac4ec5d37b94ea16a8e9205867708c26099
GROUP unit: modules 145, tests 4966, modules not exit 0: 0
GROUP integration: modules 56, tests 334, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect named TASK-367; scope commits 2, paths 2, failures 0; GOV-003 2 of 2; OPS-002 0 of 2; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 376, changed paths 2, findings 0; OPS-003 files 376, findings 0; conformance base run: outcome pass; replay: 33 decision records, 30 replayed and passed, failed 0, 3 not replayed; tests run and skipped: unit_test 4966 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped; GOV-003 base tests 5554 run, 0 failed.

## Open items
- DEF-0194: taken, its two tests are in: the path to row 4 (class TASK367TheCommandAtL2) and the mixed case (test_one_lowered_record_among_two_gives_no_status). Row 4 can be reached with the real evidence profile, in memory and with made-up evidence; no real run has used it. So its condition for "blocks v0.1: yes" (D-11808) does not arise. The item stays open; the M8 exit review gives it its state.
- DEF-0165: taken in part: "no test goes from the command to the status with a newly read answer" is answered by the first test. Its other points stay, and the two wording points above are added to its Log.
- DEF-0030, DEF-0163, DEF-0185, DEF-0271: still open, not related: none names a test this task adds.
- Specification 7 section 10 point 28 says of the two statuses "never run end to end". A test now runs the command to row 4 in memory; no real run does. For that specification's next revision; the note stands in the Log of DEF-0194.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 2 (L-A, L-B).

## The landing
By D-11822: one push of the two commits to main, from 09d071b9763fe06859f09bf0c2bbb41825e73470 to 88f73ac4ec5d37b94ea16a8e9205867708c26099, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52248663946 and aieos-native run 52248663910, completed, success; the read by script ended "mismatches: 0" (69 of 69 checks). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. Tests run and skipped: unit_test 4966 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 73; items that block v0.1: 0.
