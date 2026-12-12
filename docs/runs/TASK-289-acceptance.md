TASK-289 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-12). The output of condition C-A and the two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command (the output of C-A without the carriage returns of Windows line ends). Decided by: decision agent (A41, A51), the acceptance decision D-10391 (a fresh instance, definition revision 16, separate from both reviewers by the worker's report), after the decisions D-10368 to D-10390; the landing under D-10393 and these records under D-10394; not the owner's acceptance and not a governor result. Bound to the head 19a6b78150f7594551a1e557acdaf847e8244c7f of the branch task/TASK-289 (one task commit, tree 1469591c8cd739d525e42f49c6f5d9685ff6e10a, diff sha256 a71578a5bcdc73cbcbe22a6dee1baa38a849525cce8c871345df76c170989960) and to the contract docs/tasks/TASK-289.yaml (sha256 a65cac9d650b661287eb02bee8068508da1af9b86962e792e8def1712b30516f, on main at 75c2a94139db29a8f3ebc292670896ac0d563ab0, base 81deb06e10cca923920da2424af8c66336b48943). Risk high; owner_kept_act false (docs/tasks/TASK-289.yaml :246; the decision agent accepts, :10). No human reviewed this change. The high profile (AC8): an other-model review and a separate decision-agent review, both read-only and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31). Accepted as built; DEF-0213 is NOT closed as done (section "Why DEF-0213 is not closed").

## The change
One task commit with one AIEOS-Task: TASK-289 trailer and two files, both MODIFIED and both in the write set (docs/tasks/TASK-289.yaml :30-33): src/aieos_bootstrap/recovery.py (numstat +27 -4: reconcile builds what each given commit's own trailer gives, a task and a token text, and names a commit only from a task.submitted line that agrees with it; the module docstring states the rule and its limits) and tests/unit/test_recovery.py (+55 -0: the class StepTwoAgreementTest of 7 tests, :318-370; no line removed). It is a partial fix of DEF-0213 under rule 19 B5a (c), the first task of the clean-up series that D-10368 set for batch 22's rise of 9, and the first accepted task of batch 23: a first task.submitted line names its commit only when it carries a token and the commit's own trailer gives the same task and token (recovery.py :251-269); a line that names a given commit and disagrees adds one step 2 finding, appends nothing and names nothing, so its commit is judged by step 1 (:264-267); the finding for a commit that is not given is unchanged (:261-263); the used task and token pairs are still taken from every first line (:270; D2). Every line number of recovery.py and test_recovery.py in this record is at the task commit, which is main after the landing.

## The acceptance criteria (numbering of the contract; D-10391)
- AC1: met in substance. The code is the stated rule (recovery.py :251-270): the map of what each trailer gives is built only from commits with a task and no trailer finding (:253-257), a line names its commit only with a token and an equal pair (:268-269), and a disagreeing line adds one step 2 finding and names nothing (:264-267); there is no new import. Defects in the text, not in the code: the docstring cites specification 1 section 8 as a source (:13-15) while spec-01 :114 marks that sentence "(proposed; spelling: specification 2)", and AC1 cites it the same way (R1 F3); the docstring's limits (:49-52) are inexact (section "Limits"); both go to DEF-0219.
- AC2: met. StepTwoAgreementTest follows StepTwoAndFourTest directly and holds the 7 tests AC2 names (test_recovery.py :318-370); the four reported cases and the D2 test call assert_one_step_two (:321-325), which checks exactly one step 2 finding that names the commit; the control (:349-351) is the same check as test_a_commit_already_submitted_is_skipped (:285-287) and adds no coverage, but it can fail, so "no test that cannot fail" holds (R2 F4); the phrase test (:367-370) failed on V0 (R1 F6); the module runs 57 tests.
- AC3: met, with M1's wording narrowed: M1 removes the agreement check from the naming only and keeps its step 2 finding (mutants289.py :17-18; R2 F6), which is why M1 does not kill the trailer-finding test. The V0 and mutant figures are worker-supplied and pinned by pin_3_289.txt; both reviews read summaries equal to AC3 (R1; R2 F8). M7 and M8 are equivalent as AC3 says, M7 with R2 F7's caveat (limit (e)).
- AC4: met by worker-supplied pins and by the CI: check_out_t289.txt shows exactly the two M paths and SEC-003 0; the numstat +27 -4 and +55 -0 and the absence of tabs and non-ASCII characters in added lines were confirmed by both reviews (R1; R2 F11); the blob hashes and the tree are worker-supplied, checked by the route at push 2.
- AC5: met: the CI ran 4345, 287 and 248 tests on the tip; the local manifests and the run of the changed module are worker-supplied and pinned.
- AC6: met: both workflows succeeded; deterministic_rule 351, 2, 0; OPS-003 351, 0; 'GOV-003 evaluator change: yes (2 of 2 changed paths)' with two path lines; OPS-002 '0 of 2'; 'GOV-003 base tests: 4873 run, 0 failed', the figure of the contract's BASE TESTS line; five 'No issues identified.'; replay 21, 19, 0, 2; the comparison with the shape file made before the push printed 'mismatches: 0'.
- AC7: met, with limits of the evidence (R2 F9, F10): the "agrees" column of hist289.py is computed by a copy of the code's formula; its walk is `git log HEAD`, not startup's walk; it runs with no leases, so the compensation and D2 paths are not exercised on real data; its label "disagreeing: 5" counts the not-given lines; the trials ran on uncommitted files over the base, bound to the AC4 blob by their start and end hashes. The figures (9 lines, 4 agreeing, 5 not given, 0 new findings, 361 events and 50 findings with both modules) are worker-supplied and were read by R2.
- AC8: met: R2 names the tip, and R1's brief binds R1 to line 2 of pins_ids_t289.txt, the tip; both were made while main was the contract commit; the reviewers' models and launch checks are worker-supplied.
- AC9: NOT met in its first clause ("DEF-0213 is closed as done"), for the reason of the next section; met in its other clauses: DEF-0214 stays open with the entry of D-10369's answer to Q2, each item of the B5b list and of the touch list has a state (section "Touch list and B5b"), and the limits are stated (section "Limits"). The contract's touch-list rule (docs/tasks/TASK-289.yaml :7, "each is done or the acceptance says why not") allows this, and the objective (:16-22), a line edited to name a commit whose trailer does not give its task and token, is met.

## Why DEF-0213 is not closed (D-10391 point (i))
DEF-0213's title condition is a hand-edited, form-valid task.submitted line that suppresses the unfenced-write observation of its commit. Condition C-A (below) shows that it still reproduces: a fenced commit with no lease (case A) or with an expired lease (case E) gets the observation, and with one form-valid line added that copies the commit's own task and token (cases B and F) it gets none, with no finding (R2 F1). The code reads only the log and the trailer (recovery.py :251-269), and a pusher can write both, so no change inside reconcile can tell an added line from a genuine one; the remainder needs a tamper-evident log (specification 1 section 10 point 3) or a core record that ties a submission to its lease (DEF-0214). Closing DEF-0213 as done would turn an open item into an accepted limit, which rule 18 B1 forbids, and would count a close toward batch 22's rise for a condition that is not fixed. DEF-0213 stays open with 'Blocks v0.1: yes', with a dated entry and a new 'Resume when'; lowering its 'Blocks v0.1' needs its own decision.

## Departures
AC9's first clause is not met (above). The contract's wording errors found by the reviews: AC1 and the docstring cite a proposed sentence of specification 1 section 8 as settled (R1 F3); AC3's "the agreement check removed" for M1 is true of the naming only (R2 F6); limits (a), (b) and (d) are inexact (corrected below). The order of the landing and the records departs from D-10391 NEXT as at TASK-288 (D-10392 (b)): the landing came first, and these records are built on main at the task commit. The search section of DEF-0219 cites the matches of the rule 19 B5c search by file and line, with the sha256 and the line count of its unedited output, instead of copying the matched texts: a departure from D-10391 C-B R4, ruled by the records decision D-10394, so that later searches of docs/Deferred do not match that item on other items' words (rule 18 B4).

## Condition C-A (D-10391, run in D-10390)
A read-only run, in a scratch clone at the tip, of t289m/repro289.py (sha256 b04e57db2fae971c3fcf33403ed5f56462aa4b68f3b44c07c44bc49dbf4c4fed), which builds every case with the unit module's own helpers (tests/unit/test_recovery.py :28-72) and calls recovery.reconcile: A, a fenced commit C1 (TASK-009, fence store-1:3), no line and no lease; B, as A with one form-valid task.submitted line added that copies C1's own task and token; C, as A with a held, unexpired lease of that task and token; D, the line of B and the lease of C; E, as A with the lease expired at the recovery time; F, the line of B and the expired lease of E. Its output (t289m/repro_out_289.txt), equal to the expected file by cmp (worker-supplied):
```
MODULE-IN-CLONE True True
A events [('record.added', 'TASK-009', 'appended')] findings [] expired 0
B events [] findings [] expired 0
C events [('task.submitted', 'TASK-009', 'appended')] findings [] expired 0
D events [] findings [] expired 0
E events [('record.added', 'TASK-009', 'appended')] findings [] expired 1
F events [] findings [] expired 1
DONE
```

## The reviews
Two read-only reviews of the tip 19a6b78150f7594551a1e557acdaf847e8244c7f, each in its own instance; each prompt is a one-line request naming a brief file bound to the tip, the contract and the pins; each record is the transcript's SubagentHandback input.message, extracted unchanged by a create-only script; the model was read from the assistant messages only.
- R1, the other_model_review: claude-haiku-5-5, agent a1fa9f644ea83985d; brief t289k/review_brief_t289.txt 015ab8de9c575f8c8fcd30db8d78903561485f16a026a45b2dc84c9bb2675227; record t289k/review_out_raw_t289_t.txt c85a2dd14773a5d7b6feb7e9db2215480cfa01a84731627218a33853e4f7f14a.
- R2, the decision_agent_review: claude-opus-5-5, agent a1dc13f608e4ca0f1; brief t289k/review_g_brief_t289.txt dd8de9f6b0a31cedc84dbf5f27d8b1070937d04b2116c8b320dd70098a9771ce; record t289k/review_out_raw_t289_g.txt 0c32bf5962a07059e83355fdc9cf0b1508e357911bce90f97dbcd03c61b85de1.
R2 found the one input that passes where DEF-0213 says it should not (F1: a form-valid line, added or edited, that copies the named commit's own trailer); both found limits (b) and (d) inexact (R1 F1 = R2 F2, R1 F2 = R2 F3); neither found a branch of the agreement rule that fails open. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 is the decision agent's own lineage. Both are advisory (A31).

## The finding rulings (D-10391)
- R2 F1 (limit (a) narrower than the truth): correct; it bars closing DEF-0213 as done (section "Why DEF-0213 is not closed"); limit (a) is corrected, and the condition is in DEF-0213's entry (D-10391 points (i) and (ii)).
- R1 F1 = R2 F2 (limit (b): a cut log can give a compensating submission): correct (recovery.py :296-306; C-A case C); limit (b) corrected; DEF-0213's entry.
- R1 F2 = R2 F3 (limit (d): startup releases a lease by a disagreeing line): correct (startup.py :230-239, :335-350); limit (d) corrected; DEF-0213's entry.
- R1 F3 (the proposed sentence cited as settled), R1 F4 (a) (the D2 effect not stated), R1 F5 = R2 F5 (no test of a commit with no task or of a finding on the task key), R1 F7 (no test of an integer epoch in the agreement check), R1 F8 = R2 F7 (a commit id given twice), R2 F4 (the control repeats a test) and R2 F5 (two tests without docstrings; the other-token test asserts the kinds only): correct; none gives a wrong result; DEF-0219.
- R1 F4 (b) (DEF-0214 not named among the docstring's limits; the agreement check passes trivially for a commit whose own trailer carries a live lease's fence): correct; DEF-0214's entry.
- R1 F6 and R2 F6: as AC2 and AC3 above. R2 F9 and F10: limits of the evidence, AC7 above. R2 F8, F11 and F12 and R1's consistent checks: consistent with the code and the saved runs; no action.

## Limits (D-10391 point (ii))
Limits (a), (b) and (d) of the contract, in the corrected words of D-10391, are DEF-0213's remaining condition, which stays open with 'Blocks v0.1: yes'; a gap that would be marked 'Blocks v0.1: yes' is never an accepted limit (master plan section 6 point (6) (a)), so they are stated here and are not counted as accepted limits:
- (a) corrected: a form-valid line, edited or added, whose task and token copy the named commit's own trailer still names it; a fenced commit under an expired or lost lease then loses its observation with no finding (R2 F1; C-A cases B and F).
- (b) corrected: a cut log gives the commits it no longer names the observation, or a compensating task.submitted when a held, unexpired lease of that task and token exists (R1 F1; recovery.py :296-306; C-A case C).
- (d) corrected: startup._submissions releases every held lease whose (task, token) any logged task.submitted carries, including a line that recovery reports as disagreeing (startup.py :230-239, :335-350).
Accepted limits, each 'Blocks v0.1: no'; common reason: none lets a wrong change pass or loses a record (each is a fail-closed branch, an input Git cannot produce, or a fact of the evidence), and the bytes are pinned by AC4 in a contract that is public on main, so none is fixable in the task:
- (c) kept: a line whose fencing token's epoch is an integer never agrees with a trailer, whose epoch is always text (recovery.py :180; _token_text keeps an int and a str apart; decision D-391 C4 (i)): it is reported and names nothing (fails closed).
- (e) kept, with R2 F7's caveat: M7 and M8 survive as equivalent (AC3); recovery._check_arguments (:193-215) does not refuse one commit id given twice, and under M7 a later copy with a trailer finding would overwrite the good copy's entry, so M7's equivalence holds for every input Git can produce, not for every input the function accepts (DEF-0219 (5)).
- (g) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04; (h) the GOV-003 base tests fail no test, as measured (check_out_t289.txt: 4873 run, 0 failed).
- (f) decided: (a) and (b) need no item of their own: both are DEF-0213's own condition (the log is not tamper-evident, and DEF-0213 :12 names truncation), recorded in its entry (D-10391 point (x)); the rule 19 B5c search of the new item is in DEF-0219.

## Notes
Stops and slips of the route, from the planning to the landing, are each ruled in the decision that followed them (D-10368 to D-10394) and are not restated here (rule 18 B4). Condition C-A was set and read by D-10391 after the run of D-10390.

## Touch list and B5b
- DEF-0213 (the task's item; touch list): still open, 'Blocks v0.1: yes': partly done by TASK-289 (the no-fence, other-task, other-token and trailer-finding shapes; M1 to M4 and M6 killed; the test of the REPRO F1 shape); its remainder (limits (a), (b) and (d)) cannot be fixed inside reconcile; one dated entry; 'Resume when' changed (D-10391 C-B R2).
- DEF-0214 (touch list): still open, 'Blocks v0.1: yes'; not changed by TASK-289; one dated entry with D-10369's answer to Q2 and R1 F4 (b).
- DEF-0030 (touch list): still open, not related: its recovery.py text is the damaged or half-written log path (recovery.py :240-245), which TASK-289 does not change.
- DEF-0063 (touch list): still open, not related: round 2 of the stack benchmarks ports recovery.py as a whole, and the round's expected output, when made, is taken from the code as it then is.
- The rule 19 B5b list is the contract's (docs/tasks/TASK-289.yaml :216; b5b_list.txt sha256 74174ae073b51ce3c329d17553de34a555560a6ba583e9cdb06c604ab7617625, checked against the contract by the records script make_records_289.py): DEF-0030, DEF-0063, DEF-0213 and DEF-0214 as above; each other item is not related, because TASK-289 changes only which commit a task.submitted line names in recovery.reconcile, and each item's match is elsewhere:
- DEF-0042, DEF-0050, DEF-0055, DEF-0056, DEF-0057, DEF-0059 and DEF-0071: their match is the name of the verification-path fix task in their schedule, whose list names the module reconcile.py; DEF-0042 also names the trailer AIEOS-Implementer, DEF-0055 its point P9 (the evaluator's first commit below the task) and DEF-0057 the code of reconcile.py.
- DEF-0058: the stale-evidence limits stated in the docstring of reconcile.py, another module.
- DEF-0095: the handoff file finds its commit by submitted_commit, which reads the task.submitted events of the grant's token; TASK-289 does not change it, and its trust in the log is DEF-0213's condition, not a new one.
- DEF-0101: the launcher's open requirements (the read-set record before a lease release, the lease length); TASK-289 changes no lease release.
- DEF-0115: the CI's G0 detect reads the AIEOS-Task trailer of commits outside origin/main, and reconcile.py writes CI-class records; neither is recovery.
- DEF-0149: the loop's submission path after a session with no shell (the fence trailer of a released lease); TASK-289 changes no submission.
- DEF-0152: the caller of the gate maker binding the steps to the task and the commit; not recovery.
- DEF-0168: scope_reconcile.evaluator_from_workflow and the reading of the evaluator list; not recovery.
- DEF-0181: commit_models (derived_facts.py) takes the model from the requested_model of task.submitted; TASK-289 changes no field of the event.
- New item: DEF-0219 (Blocks v0.1: no), after the rule 19 B5c search cited in it; no match names one of its conditions, so none goes under B5a (a) (the ruling is in DEF-0219).

## Numbers
- Items opened 1 (DEF-0219); closed as done 0; dropped 0.
- Open 74 before this commit and 75 after it (counted by the records script make_records_289.py with the pattern of `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`; run again after the commit as a check of the records decision).
- Open with 'Blocks v0.1: yes' 15 before and 15 after (the same list piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes'`: DEF-0213 stays yes; DEF-0219 opens with no).
- Entries added under point (6) (a) to existing items by this task: 2 (the DEF-0213 entry, which adds the findings R2 F1, R1 F1 and R1 F2 besides its progress, and the DEF-0214 entry); how the count of batch 23 treats them is stated with that count.
- Accepted limits of this acceptance 4 ((c), (e), (g) and (h); (a), (b) and (d) are DEF-0213's, above); batch 23's running total of limits 4.

## Batches and running totals
TASK-289 closes no item as done toward batch 22's rise of 9: 0 of 9 after this task, so the clean-up series that D-10368 set goes on, one clean-up task after another with no other task between them (point (6) (c)). DEF-0219 was opened inside that series; a later close of it is reported as an item opened inside the series. The running totals owed are unchanged: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 2, batches 15 to 19 20 (4, 5, 5, 5, 1) and batch 22 9: 44 in all (docs/runs/TASK-288-acceptance.md, section "Point (6) (f) and the running totals"). Batch 23 began with this task (1 of 5 accepted tasks); its count under point (6) (c) is made at the acceptance of its fifth task, so no count commit follows this one. The next clean-up task of the series is chosen by its own decision.

## The CI of the task branch (t289k/at_t289_branch/runs.json and check_out_t289.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48966427005,"event":"push","headBranch":"task/TASK-289","headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48966426987,"event":"push","headBranch":"task/TASK-289","headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f","status":"completed","workflowName":"aieos-checks"}]
ids: tip 19a6b78150f7594551a1e557acdaf847e8244c7f contract commit 75c2a94139db29a8f3ebc292670896ac0d563ab0 contract base 81deb06e10cca923920da2424af8c66336b48943 contract sha256 a65cac9d650b661287eb02bee8068508da1af9b86962e792e8def1712b30516f log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t289k/at_t289_branch/log_48966426987.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f"
count 1 (want 1): "headBranch":"task/TASK-289"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-289 contract commit 75c2a94139db29a8f3ebc292670896ac0d563ab0 base 81deb06e10cca923920da2424af8c66336b48943
count 1 (want 1): G0 contract sha256 a65cac9d650b661287eb02bee8068508da1af9b86962e792e8def1712b30516f
count 1 (want 1): 19a6b78150f7 M	src/aieos_bootstrap/recovery.py
count 1 (want 1): 19a6b78150f7 M	tests/unit/test_recovery.py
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
count 1 (want 1): G0 scope: task TASK-289, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 351, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 351, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4873 run, 0 failed, tests from 81deb06e10cca923920da2424af8c66336b48943, src from 19a6b78150f7594551a1e557acdaf847e8244c7f
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4345 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 248 tests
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

## The CI of main after the landing (rec289l/at_main289/runs.json and check_out_main289.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48970992859,"event":"push","headBranch":"main","headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48970992809,"event":"push","headBranch":"main","headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f","status":"completed","workflowName":"aieos-native"}]
tip 19a6b78150f7594551a1e557acdaf847e8244c7f prefix 19a6b78150f7
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"19a6b78150f7594551a1e557acdaf847e8244c7f"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 19a6b78150f7 M	src/aieos_bootstrap/recovery.py
count 1 (want 1): 19a6b78150f7 M	tests/unit/test_recovery.py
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
