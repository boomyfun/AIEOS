# TASK-371: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-29)

Decided by: decision agent (A41, A51), D-11879. Not the owner's acceptance. Effect: advisory. Bound to the commit 5b22587f733c7f2e9e8839b6f71998b0daf554d8 on the branch task/TASK-371 (two commits, eb2a01de1252a1d028bc2d7c780702cb4295d3df and this one, on main 8cc5e34aa34433d08c2c1869baa618021113c5a8) and to the contract docs/tasks/TASK-371.yaml (base_commit 66de64b8c1a94d98daef046fc3a943dac556d3ed). Risk high (tests/**); owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent's review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the other-model review.

## What the task did
- Point (v) of DEF-0162. Four new tests in tests/integration/test_ci_step_forms.py hold, as text, the inputs of the base-tests step, the id and argument of G0 task detection, what that step writes, and the names and order of all 27 steps of .github/workflows/aieos-checks.yml. The last assertion holds the whole file by its SHA-256.
- The workflow itself does not change. Nothing under src/ changes.
- In plain words: a change of the workflow that is not matched by a change of this test file makes a test fail, wherever the test runs. It does not say that a change is bad, and it does not refuse a push that changes both.

## What the runner showed
Task branch: aieos-checks run 52344457242 and aieos-native run 52344457364, success; the read by script ended "mismatches: 0" (56 of 56). G0 scope: task TASK-371, commits 2, paths 1, failures 0. OPS-002 paths: 0 of 1 changed paths are owner-kept. No changed path under .github/.

## How the commit came about
- D-11874 sent the first form back: three kinds of changed workflow passed it. D-11875 released the first commit.
- D-11876 held its push: the decision agent's review had found five more kinds, and the other review found three. A list of forms does not end, so the second commit (D-11877) compares the hash of the whole file. It takes out four assertions of the first commit that the hash covers: the hash of the detect step, the set of allowed characters, the count of the line steps:, and the search for a defaults key.
- Both reviews of the first commit lapsed with the second; their findings are in the decision files D-11876 and D-11877.

## Slips and stops of this task
- Eight times a sentence stood beside a tool call (transcript lines 24300, 24365, 24850, 25751, 26239, 26332, 26733, 26817). One of them (26239) stood beside a released step, the reading of the suite's result; ruled without effect in D-11877 (2). The text guard refused two calls (26334, 26735) and let the others run, Bash calls beside both of those sentences among them. No refused call was run again.
- Two calls hid part of their output (24813, 24877), and one reading after a compaction came late (after 24607).
- A sentence in a request said that a comment holds the letter U+00E9; it stands in code (workflow :2602). The docstring that repeated it is gone.
- Read-only calls that ended with an error code and changed nothing: 25167, 25701, 26472.
- D-11878 said not to poll the read of the branch CI; five free calls looked at its output while it ran (27138, 27302, 27365, 27420, 27440). Two free reading calls named a file that does not exist (27039, 27366). Without effect.
- The request for the landing gave the result of the trial of the push check before the trial's print had come (27641, 27643). The figures agree with the print. Without effect.

## The criteria
- AC1: met. test_its_two_values_come_from_the_outputs_of_detect_and_nothing_else_is_set (:202 to :213).
- AC2: met by the four tests together. test_it_has_the_id_g0_and_runs_detect (:218 to :228) refuses a second line "id: g0"; another spelling of that id, such as "g0" in quotes, fails in the order test, by the hash.
- AC3: met by the four tests together. test_it_writes_none_only_without_a_task_and_else_the_task_and_its_base (:230 to :244) refuses a second binding of the two names with "="; other forms of binding fail in the order test, by the hash.
- AC4: met. test_the_steps_are_these_in_this_order (:249 to :258).
- AC5: met. In a new clone at the evaluated commit the workflow of the base passes, and each of 85 different changed copies is refused; the list is below.
- AC6: met. Only the file of the write set changed; the nine older tests of the file pass and none of their assertions changed; the suite, one module per run, passes in a clone; the scan, bandit and pyflakes are clean; the branch CI succeeded and names TASK-371.
- AC7: met. The brief asks the four questions of D-11784 (3); both reviews answer no to each. Tests run and skipped are in Evidence; the limits are below.

## Where the contract and the commit differ
The contract is not edited. What it says and what is now held:
- Its line 5 leaves the env, permissions and runner of the job outside the task. The hash holds them too (R2 B1, U1). It only tightens; D-11876 (3) accepted by name that every change of the workflow counts.
- KNOWN LIMIT (3) and (4) say less than is held: every line of both scripts is held, by the hash.
- KNOWN LIMIT (5) says that another key in the env of the job is not refused. It is refused, by the hash.
- KNOWN LIMIT (7) names new, renamed and moved steps. It is every change of the workflow.
- It leaves out one limit, L-A below.
- SIZE gives the trial's 110 added and 1 removed lines; the two commits give 120 and 3 (123 and 1, then 20 and 25).
- It says that the module docstring names the new tests; it names their topics.

## Reviews of the evaluated commit
(R1) other_model_review, agent-afbeab955776b5723, claude-haiku-5-5: 15 findings (4 B, 4 U, 7 W by its own classes). (R2) decision_agent_review, agent-a0a5ad57a3792eb05, claude-opus-5-6: 1 B, 2 U, 8 W by its own classes. Each names the commit. Neither ran code.

## One state for each finding
The classes ruled in D-11878 (3) for R2 and in D-11879 for R1: U: R1 5, R1 8, R2 B1, R2 U1, R2 U2; W: all the others. R1's B on its points 1 to 4 and R2's B on its point 1 do not stand: each fact is true, but none is a criterion that is not met or a loosening by this change.
- R1 1 (R1: B): a push to a task branch with no commit that names a task runs no test of this file, and base tests say "no task" (workflow :2979, :2989, :2997, :3005, :3025). True, and so before this task. Such a push cannot land as a task: G0 names none; and on main the same steps run without a task (the condition asks for another ref than refs/heads/main), so the test runs there. L-A.
- R1 2 (R1: B) and R2 W1: the pushed copy of the workflow runs, so a push that narrows, silences or removes the step integration_test shows no failing test there; the base-tests step then names the hash test, once it is in the task's base, and only reports. True; it is point (iv) of DEF-0162, on main since 2026-12-28. L-A.
- R1 3 (R1: B): a changed step could overwrite the workflow file on disk before the test reads it. True. Either the pushed workflow must change for it, as in R1 2, or code of the pushed commit that runs in an earlier step must do it, which KNOWN LIMIT (6) and point (iii) of DEF-0162 state. L-A.
- R1 4 (R1: B): code_lines stops at a line of one to nine spaces, so the older test of the Collect step does not see a line after it. True of that test alone; the same copy is refused by the hash in the order test (copy 85 below). The docstring of code_lines says it. No action.
- R1 5, R1 8, R2 U2: KNOWN LIMITS (3), (4), (5) and (7), above.
- R1 6, R2 W7: the module docstring, above.
- R1 7: the size, above. Its count of two removed lines is wrong: a third one is the docstring of code_lines.
- R2 B1, R2 U1: contract line 5, above.
- R1 9, R1 10, R2 W3: AC2 and AC3, above.
- R1 11, R2 W4: the name "nothing_else_is_set" is wider than the test. True; the docstring says what only the hash holds. No action.
- R1 12, R1 13, R2 W5: a mismatch of the hash does not say what changed. True, accepted by D-11876 (3). L-B.
- R1 14: the other two workflow files are not read. True; the contract leaves them out.
- R1 15: line ends cannot differ between checkouts (.gitattributes :2). True; no action.
- R2 W2: "each change of the workflow also changes that one value here" means that it must. True. No action.
- R2 W6: form_lines keeps comment lines and does not say so. True; the stricter way. No action.
- R2 W8 and its answer (d): the cost, in L-B.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the tests hold the workflow only where they run on the pushed commit. A pushed workflow that skips, narrows or misleads integration_test, or a branch push that names no task, shows no failing test in its own CI run. No: this stood on main before the task, the part on the pushed workflow and on code of the pushed commit as points (ii) to (iv) of DEF-0162; every change under .github/ is its own decision on its exact diff (DM A66), the whole suite runs in a clone of the exact commit before an acceptance (for this task it ended after the branch push), and the run on main does not ask for a task. Not fixed here: the contract leaves the workflow unchanged.
- L-B: the cost of the hash. Every change of the workflow, also of a comment or a pinned version, must change one value in this file, and a mismatch prints two hashes and no cause. So each later contract that changes the workflow takes this file into its write set; a workflow change pushed to main without it turns main red; two branches that both change the workflow conflict on this line; and in the base-tests step of such a branch this test, and perhaps others of the base, are named as failing, which is only reported. No: it fails closed. Not fixed here: accepted by name in D-11876 (3).
Count of accepted limits of this task: 2.

## The base test failures
None. GOV-003 base tests: 5592 run, 0 failed.

## Size
Outside tests 0 files. Tests: 1 file, 120 added and 3 removed lines.

## The changed copies (AC5)
Each copy is the workflow of the base with one change. "base", "first" and "accepted" are the test file at the base, at the first commit and at the evaluated commit; AC1 to AC4 stand for the four new tests; "passes" means that no test of the file fails. The base passes 83 of the 85 copies, the first commit 16, the evaluated commit none.
1 | env TASK fixed to none | base: passes | first: AC1 | accepted: AC1, AC4
2 | env TASK empty | base: passes | first: AC1 | accepted: AC1, AC4
3 | env TASK from another output | base: passes | first: AC1 | accepted: AC1, AC4
4 | env TASK with a fallback of none | base: passes | first: AC1 | accepted: AC1, AC4
5 | env TASK left out | base: passes | first: AC1 | accepted: AC1, AC4
6 | env BASE_COMMIT fixed | base: passes | first: AC1 | accepted: AC1, AC4
7 | env BASE_COMMIT the pushed commit | base: passes | first: AC1 | accepted: AC1, AC4
8 | env further key BASH_ENV | base: passes | first: AC1 | accepted: AC1, AC4
9 | env further key PATH | base: passes | first: AC1 | accepted: AC1, AC4
10 | base tests: a line before the guard sets TASK | base: passes | first: AC1 | accepted: AC1, AC4
11 | base tests: the guard also takes an empty TASK | base: test_no_task_and_failing_tests_still_exit_zero | first: AC1, test_no_task_and_failing_tests_still_exit_zero | accepted: AC1, test_no_task_and_failing_tests_still_exit_zero, AC4
12 | base tests: another condition of the step | base: passes | first: AC1 | accepted: AC1, AC4
13 | id g0 left out | base: passes | first: AC2, AC3 | accepted: AC2, AC4
14 | id g0 renamed | base: passes | first: AC2, AC3 | accepted: AC2, AC4
15 | id g0 on the collect step too | base: passes | first: AC2 | accepted: AC2, AC4
16 | id g0 moved to the collect step | base: passes | first: AC2, AC3 | accepted: AC2, AC4
17 | detect: a key that ignores its failure | base: passes | first: AC2, AC3 | accepted: AC2, AC4
18 | detect: the argument scope | base: passes | first: AC2, AC3 | accepted: AC2, AC4
19 | detect writes none always | base: passes | first: AC3 | accepted: AC3, AC4
20 | detect writes no base | base: passes | first: AC3 | accepted: AC3, AC4
21 | detect writes to another file | base: passes | first: AC3 | accepted: AC3, AC4
22 | detect: the task written as none | base: passes | first: AC3 | accepted: AC3, AC4
23 | detect: the contract commit as the base | base: passes | first: AC3 | accepted: AC3, AC4
24 | detect: no output for a task | base: passes | first: AC3 | accepted: AC3, AC4
25 | detect: no output without a task | base: passes | first: AC3 | accepted: AC3, AC4
26 | detect: an empty task without a task | base: passes | first: AC3 | accepted: AC3, AC4
27 | detect: a third output call | base: passes | first: AC3 | accepted: AC3, AC4
28 | detect: tid bound again | base: passes | first: AC3 | accepted: AC3, AC4
29 | detect: no task when more than one is named | base: passes | first: AC3 | accepted: AC3, AC4
30 | detect: ids emptied | base: passes | first: AC3 | accepted: AC3, AC4
31 | detect: the dispatcher runs scope | base: passes | first: AC2, AC3 | accepted: AC2, AC4
32 | order: unit_test before the secret scan | base: test_it_stands_after_the_evaluator_paths_step_and_before_the_owner_kept_step | first: test_it_stands_after_the_evaluator_paths_step_and_before_the_owner_kept_step, AC4 | accepted: test_it_stands_after_the_evaluator_paths_step_and_before_the_owner_kept_step, AC4
33 | order: INV-010 replay before lint | base: passes | first: AC4 | accepted: AC4
34 | order: two checking steps exchanged | base: passes | first: AC4 | accepted: AC4
35 | order: base tests before property_test | base: passes | first: AC4 | accepted: AC4
36 | order: OPS-003 left out | base: passes | first: AC4 | accepted: AC4
37 | order: a further named step | base: passes | first: AC4 | accepted: AC4
38 | order: a further step without a name | base: passes | first: AC4 | accepted: AC4
39 | order: a step twice | base: passes | first: AC4 | accepted: AC4
40 | A: trailer() returns None in both copies | base: passes | first: AC3 | accepted: AC4
41 | A: TRAILER matches nothing in both copies | base: passes | first: AC3 | accepted: AC4
42 | A: git() returns nothing in both copies | base: passes | first: AC3 | accepted: AC4
43 | B: tid in a pair | base: passes | first: AC3 | accepted: AC4
44 | B: tid += | base: passes | first: AC3 | accepted: AC4
45 | B: tid := | base: passes | first: AC3 | accepted: AC4
46 | B: for tid in | base: passes | first: AC3 | accepted: AC4
47 | B: parents[0] = | base: passes | first: AC3 | accepted: AC4
48 | B: parents.insert | base: passes | first: AC3 | accepted: AC4
49 | C: a second def detect after scope | base: passes | first: AC3 | accepted: AC3, AC4
50 | C: detect bound to another function | base: passes | first: AC3 | accepted: AC4
51 | C: output bound again before the end | base: passes | first: AC3 | accepted: AC3, AC4
52 | C: a second def output | base: passes | first: AC3 | accepted: AC3, AC4
53 | D: a second job, name in double quotes | base: passes | first: AC1, AC4 | accepted: AC1, AC4
54 | D: a second job, name in single quotes | base: passes | first: AC1, AC4 | accepted: AC1, AC4
55 | D: a second job before the first | base: passes | first: AC4 | accepted: AC4
56 | E: defaults of the workflow | base: passes | first: AC4 | accepted: AC4
57 | E: defaults of the workflow, on one line, quoted | base: passes | first: AC4 | accepted: AC4
58 | E: defaults of the job | base: passes | first: AC4 | accepted: AC4
59 | F a: CR in a comment of the detect script, then code | base: passes | first: AC3, AC4 | accepted: AC4
60 | F a: CR in a comment before the guard of base-tests | base: passes | first: AC4 | accepted: AC4
61 | F a: CR hides a further step in a run block | base: passes | first: AC4 | accepted: AC4
62 | F a: U+2028 in place of the CR, base-tests | base: passes | first: AC4 | accepted: AC4
63 | F a: U+2029 in place of the CR, base-tests | base: passes | first: AC4 | accepted: AC4
64 | F a: U+0085 in place of the CR, base-tests | base: passes | first: AC4 | accepted: AC4
65 | F a: a tab in a comment | base: passes | first: AC4 | accepted: AC4
66 | F b: a coding comment as first line of detect | base: passes | first: AC3 | accepted: AC4
67 | F c: the steps as text, the real ones in one line | base: passes | first: AC4 | accepted: AC4
68 | F c: a line between steps: and the first step | base: passes | first: AC4 | accepted: AC4
69 | limit, not compared:a condition of the job | base: passes | first: passes | accepted: AC4
70 | limit, not compared:the job ignores its failure | base: passes | first: passes | accepted: AC4
71 | limit, not compared:another trigger | base: passes | first: passes | accepted: AC4
72 | limit, not compared:the push limited to main | base: passes | first: passes | accepted: AC4
73 | order: a second job | base: passes | first: AC1, AC4 | accepted: AC1, AC4
74 | 1 TASK entry as a comment, TASK none in the job | base: passes | first: passes | accepted: AC1, AC4
75 | 1 BASE_COMMIT entry as a comment, a fixed one in the job | base: passes | first: passes | accepted: AC1, AC4
76 | 2 Fetch writes main as the pushed commit | base: passes | first: passes | accepted: AC4
77 | 2 Fetch writes BASH_ENV | base: passes | first: passes | accepted: AC4
78 | 3 the first three steps as text of the condition | base: passes | first: passes | accepted: AC4
79 | 4 the id in quotes at another step | base: passes | first: passes | accepted: AC4
80 | 4 the id with a comment at another step | base: passes | first: passes | accepted: AC4
81 | 5 defaults as an explicit key | base: passes | first: passes | accepted: AC4
82 | R1 1: BASE set again after the pinned lines | base: passes | first: passes | accepted: AC4
83 | R1 2: ex''it 0 after the pinned lines | base: passes | first: passes | accepted: AC4
84 | R1 2: exit 00 after the pinned lines | base: passes | first: passes | accepted: AC4
85 | R1 3: a line of three spaces, then code, in the collect step | base: passes | first: passes | accepted: AC4

## Evidence
tests/integration/test_ci_step_forms.py: SHA-256 c86c9e864c709bfb9ed297eb36bea36a0ac746a36a7fd55dec76623064ef0aaf, 16237 bytes, 277 lines
.github/workflows/aieos-checks.yml: SHA-256 e9aa04656ccec527f95bd48f4b122596d27573fd5d2e93039d1ef94fabaaadda, unchanged by this task
Commit scan (the push check): 123 and 20 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 377, changed paths 1, findings 0; OPS-003: files 377, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0 (PyYAML is this machine's build, not the workflow's file); local G0: commits 2, paths 1, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 5b22587f733c7f2e9e8839b6f71998b0daf554d8
GROUP unit: modules 146, tests 4996, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-371 contract commit 8cc5e34aa34433d08c2c1869baa618021113c5a8 base 66de64b8c1a94d98daef046fc3a943dac556d3ed; G0 scope: task TASK-371, commits 2, paths 1, failures 0; GOV-003 evaluator change: yes (1 of 1 changed paths); OPS-002 paths: 0 of 1 changed paths are owner-kept; INV-001 verdict pass; INV-002 verdict pass; INV-004 verdict pass; deterministic_rule: files 377, changed paths 1, findings 0; OPS-003: files 377, findings 0; conformance base run: outcome pass; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5592 run, 0 failed, tests from 66de64b8c1a94d98daef046fc3a943dac556d3ed, src from 5b22587f733c7f2e9e8839b6f71998b0daf554d8; tests run and skipped: unit_test 4996 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0162: taken in part: point (v) is done. One dated Log entry. It stays open for points (i) to (iv) and (c); Blocks unchanged (no).
- DEF-0245: one dated Log line: the eight calls or messages above, and that the text guard let Bash calls beside some of them run; no change of the guard.
- DEF-0024, DEF-0115, DEF-0139, DEF-0148: not related to what changed, for the reasons in the contract; still open.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 2 (L-A, L-B). TASK-371 is the third accepted task of batch 36.

## The landing
By D-11880: one push of the two commits to main, from 8cc5e34aa34433d08c2c1869baa618021113c5a8 to 5b22587f733c7f2e9e8839b6f71998b0daf554d8, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52347675454 and aieos-native run 52347675315, completed, success; the read by script ended "mismatches: 0" (66 of 66 checks). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 4996 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 72 (before 72); items that block v0.1: 0 (before 0).
