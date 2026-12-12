TASK-288 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-12). The output of the condition C-A, the B5b search and the two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command (the output of C-A without the carriage returns of Windows line ends). Decided by: decision agent (A41, A51), the acceptance decision D-10362 (a fresh instance, definition revision 16, separate from both reviewers), after the decisions D-10329 to D-10361; the condition C-A was run under D-10363, the landing under D-10365, and these records under D-10366; not the owner's acceptance and not a governor result. Bound to the head c91b8518b14027d0bc199b219ee03a5528c7dcb5 of the branch task/TASK-288 (one task commit, tree 5e36636644ef114fad9224e72773025ea925c4ca, diff sha256 9702e4d9cf9f6f52c31722802e001702648eff56e653b2d389bc23967493f0ac) and to the contract docs/tasks/TASK-288.yaml (sha256 e4515b064bed31567b8a9c3f210f902f6d8e29147d62bf27eecb6a29caf96d99, on main at ce7306b0305dcd8e97d7d5a801f484b7b01523a1, base eb5f2bcbd7b46eb67429ef79c6f348f353fb9801). Risk high; owner_kept_act false (docs/tasks/TASK-288.yaml :255; the decision agent accepts, :10). No human reviewed this change. The high profile (AC8): an other-model review and a separate decision-agent review, both read-only, written alone, and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-288 trailer and three files, all MODIFIED and all in the write set (docs/tasks/TASK-288.yaml :34-38): src/aieos_bootstrap/evaluation.py (numstat +25 -15: _check_walk_end takes the task id and reads each commit it visits by _belongs, evaluate_task passes the task id, and the docstring of _check_walk_end and the module limit are rewritten), tests/integration/test_evaluation_repo.py (+9 -6: two docstrings only) and tests/unit/test_evaluation.py (+45 -4: three new tests in R4bWalkEnd, now 18 tests, finding-text assertions in three of its tests, and docstrings). It is the fix of DEF-0215 (rule 19 B5a (c), the remainder of DEF-0212 that TASK-287 left), with DEF-0216 and the parts of DEF-0217 named in its entry, the fifth accepted task of batch 22: on the first-parent line from the commit that ended the walk down to the contract's base_commit (the ended commit included, the base not), a commit that carries the task's AIEOS-Task trailer refuses the evaluation with reason git and a finding that names the commit and the trailer (evaluation.py :529-531), and a commit whose trailers give a finding, or whose message of one paragraph holds the task's exact AIEOS-Task line, refuses with reason git and the finding of _belongs (:391, :396); the merge, root, bound, failing-read and write-set rules of TASK-287 are unchanged. Every line number of evaluation.py and of test_evaluation_repo.py in this record is at the task commit.

## The acceptance criteria (numbering of the contract; D-10362)
- AC1: met in substance, with a wording correction: the contract's "whose message of one paragraph names the task" reads "whose message of one paragraph holds the task's exact AIEOS-Task line" (evaluation.py :393-396; R2 F6), as AC1 itself says these refuse with the finding of _belongs. The task id is passed with no default; _belongs runs after the merge check and before the paths are read (:526-531); the merge, root, bound, read and write-set rules are unchanged, and there is no new import and no state-folder name. The docstring and the module limit state what the check does, with the gaps that DEF-0218 takes (R2 F3, F4, F8); the one-paragraph branch below the ended commit has no test (DEF-0217's entry).
- AC2: met. R4bWalkEnd holds 18 tests (15 at the base and 3 new; R2 Q1); test_a_task_commit_below_the_ended_commit_is_refused, test_a_trailer_finding_below_the_ended_commit_is_refused and test_a_write_set_with_a_non_string_entry_is_refused match their docstrings and tables; the four finding-text assertions check texts the code produces ("no parent", "write_set.paths" and the key of the failing read); the docstrings DEF-0216 names are corrected and no test is removed; test_evaluation_repo.py changes docstrings only. "No test that cannot fail" holds with DEF-0217's entry.
- AC3: met with a stated limit. V0 and M0 to M16 are as the contract states (the reviews read the saved runs: R1 5, R2 Q1; the figures are worker-supplied). M11 survives, and AC3's reason for it is false: the line form reads a base_commit plain scalar continued on a more-indented line as A, the contract reader as "A x", and only the value comparison of the reader cross-check (evaluation.py :484) refuses it (R2 F1; D-10358 REASONS 1). The code refuses that input; no test covers it, so M11 is not killed (DEF-0217's entry).
- AC4: met. check_out_t288.txt shows three M paths, exactly the write set, and SEC-003 0; the numstat +25 -15, +9 -6, +45 -4 was counted by both reviews (R1 10, R2 Q5); the blobs, sizes and tree are worker-supplied, checked by the route at push 2.
- AC5: met. The CI ran 4338, 287 and 248 tests on the tip; the local manifests and the runs of the two changed modules are worker-supplied.
- AC6: met: both workflows succeeded; 'GOV-003 evaluator change: yes (3 of 3 changed paths)' with three path lines; OPS-002 '0 of 3'; G0 scope 1, 3, 0; deterministic_rule 351, 3, 0; OPS-003 351, 0; the conformance base run passes; 'GOV-003 base tests: 4870 run, 0 failed', the figure of the contract's BASE TESTS line; five 'No issues identified.'; replay 21, 19, 0, 2; the comparison with the shape file made before the push printed 'mismatches: 0', with no lag case.
- AC7: first part met with a limit: the saved run t288c/hist_288.txt (its sha256 equals TASK-288.yaml :199 by the check HIST-SAME of D-10363, worker-supplied output) shows the tips TASK-277 to TASK-287 and the real cases TASK-233 and TASK-026 accepted, 'refused or not found: 0', and the scan of docs/tasks at the base 'checked 244, unchecked (no base line) 0, stopped 24' with the 24 stops the contract names; which clone it ran on is worker-supplied. Second part: unevidenced at acceptance; it rests on the run of D-10362 C-A (section "Condition C-A"): TASK-288 is evaluated through the check and accepted, the walk ends at the contract commit, and the scan at the tip gives 'checked 245, unchecked (no base line) 0, stopped 24'. The replay clause: the CI replay passed 19, failed 0.
- AC8: met with a limit: R1 and R2 both name the tip and were made while main was the contract commit (section "The reviews"); R1 did not read the DEF texts (R1, "Could not check"), and R2 Q3 covered DEF-0216; the reviewers' launch checks are worker-supplied.
- AC9: met by this record, with a departure stricter than the contract: DEF-0215 and DEF-0216 are closed as done with dated Log lines; DEF-0217 is NOT closed as done: its value-branch part is not done (DEF-0217 :13), and rule 18 B1 forbids turning an open item into an accepted limit, so it stays open with a dated entry; limit (g) is withdrawn as false; limits (e), (f) and (j) are corrected; limit (n) is added; each touch-list item and each item of the B5b search has a state.

## The nine points set by D-10358 (D-10362)
(i) R2 F1 does not bar acceptance: the code refuses the continuation input, so there is no wrong result; the test (M11's kill) and the contract's reason are wrong, and DEF-0217 stays open with its entry. (ii) AC1 is met in substance, with the wording correction above. (iii) AC7's second part was unevidenced at acceptance; condition C-A was set and passed. (iv) Limits (e), (f) and (j) are corrected, (g) is withdrawn, (n) is added (R1 3, R2 F3), and R1 9 is not a gap. (v) DEF-0215 is done (M9, M10, M16), and DEF-0216 is done (R1 1 is incorrect: test_evaluation_repo.py :25 names CONTRACT_COMMIT below BELOW and :92-95 assert its reads; R2 Q3). (vi) One new item, DEF-0218, Blocks v0.1: no. (vii) Each item has a rule 19 B5b state (section "Touch list and B5b"). (viii) Option L2: a stated limit only, limit (f), with the reason given there. (ix) D-10362 names DEF-0100 (AC9 (m)) as the next task after the landing, and DEF-0217 and DEF-0218 go to one clean-up task under rule 18 B1; a third remainder task in a row on this function would be drift; the count of batch 22 (section "Closing") comes first.

## Departures
The contract's wording errors found by the reviews: AC1's "whose message of one paragraph names the task" (AC1 above); AC3's reason for M11's survival and AC9 (g) (false: R2 F1); AC9 (e), (f) and (j) (corrected below). The module text left at evaluation.py :138-140 ("The first commit below the task's commits is read by the same trailer rule"), now incomplete because every commit down to the base is read (DEF-0218 (1); R1 3, R2 F3). The contract's own DEPARTURE (TASK-288.yaml :12): the real-repository test of stage 2b was dropped because the CI's rules refuse it (D-10336). The contract lists only the touch list by file names (TASK-288.yaml :7), not the B5b search of rule 19 for the names the task changes (a departure, as at TASK-287, found at the records; section "Touch list and B5b").

## Condition C-A (D-10362, run in D-10363)
A read-only run in a scratch clone of the tip of evaluation._task_commits and _check_walk_end for TASK-288 on the bytes of its contract at the tip (max_commits 1000), and the _walk_anchor scan of the clone's docs/tasks (t288ca/hist_ca288.py; output t288ca/out_ca288.txt, unedited but for the carriage returns); its lines were compared by machine with the expected lines and with the 24 stops of hist_288.txt (D-10363 (7)):
```
code present: True True
tip c91b8518b14027d0bc199b219ee03a5528c7dcb5
== TASK-288
  task commits: 1 ended: ce7306b0305dcd8e97d7d5a801f484b7b01523a1
  ACCEPTED
task refused or not found: 0
  _walk_anchor stops: TASK-028.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-036.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-114.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-117.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-118.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-119.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-120.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-121.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-122.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-123.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-124.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-139.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-146.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-147.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-149.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-150.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-151.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-156.yaml ['git: the contract reader does not show the base_commit that the line form shows; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-198.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-200.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-202.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-203.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-208.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
  _walk_anchor stops: TASK-222.yaml ['git: the approved contract has a base_commit line out of the exact form; the end of the walk cannot be checked']
docs/tasks contracts: checked 245, unchecked (no base line) 0, stopped 24
```

## The reviews
Two read-only reviews of the tip c91b8518b14027d0bc199b219ee03a5528c7dcb5, each in its own instance; each prompt is a one-line request naming a brief file bound to the tip, the contract and the pins; each record is the transcript's SubagentHandback input.message, extracted unchanged by a create-only script; the model was read from the assistant messages only.
- R1, the other_model_review: claude-haiku-5-5, agent a4e3ea3ed251f7150; brief t288k/review_brief_t288.txt fca64bc2caf89acdf3c083124971eef30be104fd420e09dea6e75b135146ae40; record t288k/review_out_raw_t288_t.txt a4454896529000549b28751bdb1c8dff5f18088823caf0d45713f612585742c5.
- R2, the decision_agent_review: claude-opus-5-5, agent ad49435cb237444df; brief t288k/review_g_brief_t288.txt e2ec3358adaed5d2d117f3dedf763ee18aff3d842e28e47d81c9a2040e1d0cca; record t288k/review_out_raw_t288_g.txt 7da6f90f6868eba9a3f8cba9bd4a20ee72240bb0cfa3e9ee6f4c824ca957071b.
Neither found a defect by which the check lets a wrong change pass (D-10358 option (3)). R2 found that the value branch of the reader cross-check can be reached (F1), so AC3's reason for M11 and limit (g) are false; both found limit (e) understated and the over-refusal of limit (n). Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 is the decision agent's own lineage. Both are advisory (A31). D-10358 chose the form of D-10313: no rework on the task branch (AC3 to AC6 pin the bytes), the acceptance as built by a fresh decider, with the remainder stated truly.

## The finding rulings (D-10358, D-10362)
- R2 F1 (the value branch reachable; AC3's reason for M11 and limit (g) false): correct (D-10358 REASONS 1); DEF-0217's entry; (g) withdrawn. R1 4 (the wording of (g)): subsumed by F1.
- R1 1 (the integration docstrings): incorrect; the walk-end check reads the ended commit BELOW and the contract commit below it (test_evaluation_repo.py :24-25, :92-95; D-10358 REASONS 2; R2 Q3). R1 2 = R2 F2 (limit (e)), R2 F4 (limit (f)) and R2 F5 (limit (j)): correct; the limits below. R1 3 = R2 F3 (the over-refusal; the module sentence): correct; limit (n) and DEF-0218 (1).
- R2 F6 (AC1's wording; no test below the ended commit): correct; AC1 above and DEF-0217's entry. R2 F7 (findings that do not name the commit) and R2 F8 (the module sentence on bytes that are not UTF-8): correct; DEF-0218 (4) and (3). R2 F9 (the three tests now have failing runs; the line-form test asserts the reason only): correct; DEF-0217's entry. R2 F10 (AC7's TASK-288 line not evidenced): correct; condition C-A.
- R1 9 (a base that carries the task's trailer): not a gap (the limits below). R1 5 to 8, R1 10 and R2 Q1 to Q5: consistent with the code and the saved runs; no action.

## Limits, each 'Blocks v0.1: no'
Common reason: none lets a wrong change pass on the route of record (D-10362: (f) by its point (viii); the others fail closed, are costs, or are facts of the evidence); the bytes are pinned by AC4 in a contract that is public on main, so none is fixable in the task.
- The contract's limits (AC9), as written: (a) contracts with no base key line that the reader does not show are not checked (P1), and the CLI path refuses them at its policy_ref step; the acceptance replay of old tasks and direct callers (the conformance stand-ins, the unit fixtures) are not covered; (b) the stopped contracts of AC7 are refused if evaluated now; (c) a task rebased onto a later main with trailer-less commits that change write-set paths, or farther than max_commits from its base, is refused; (d) evaluation_sources._walk is not changed and ends at the same commit without the check, so evaluate_command step 7 can append CI, review and manifest records computed over the short path list before step 8 refuses; (h) among the probe paths src/x.py, docs/a.md and the empty path, an empty write_set pattern matched only the empty path and the pattern ** matched all three (the exploration of AC3), so a write set can make the hit rule match nothing or everything; (i) a write_set.paths given as a plain scalar is refused by the list check, not by the str check; (k) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04; (l) the GOV-003 base tests fail no test, as measured; (m) DEF-0100 (A4) follows as its own task.
- (e) corrected: the check costs up to 2*max_commits-1 extra git reads per evaluation (one diff-tree per visited commit, one cat-file per visited commit except the held ended commit); the base costs no read and counts as one of the max_commits commits (R1 2, R2 F2).
- (f) corrected: a commit between the ended commit and the base that has no trailer or the exact trailer of another task and changes only paths outside write_set.paths is accepted, and its paths do not reach the governor on the CLI path; the CI's G0 refuses both outside origin/main and does not judge commits already on origin/main; option L2 is not taken (R2 F4). It needs no item of its own (D-10362 point (viii), option (A)): such a commit is neither the task's by trailer nor in write_set; outside origin/main the CI's G0 refuses it (.github/workflows/aieos-checks.yml :521-523), and the exit condition requires the aieos-checks run of the accepted commit (TASK-288.yaml :253), so on the route of record it cannot pass; on origin/main the commit is main's, gated by its own task; L2 was an option in DEF-0215, not its closing step.
- (g) withdrawn: the value branch of the reader cross-check is reachable and the code refuses it (R2 F1; DEF-0217's entry).
- (j) corrected: no real-repository test of the hidden task commit lands; no landed test over real git objects detects M9; test_the_evaluation_of_task_026 detects only a missing task id (M10 passes None; a mutant that passes another string id to the check would pass it) (R2 F5).
- (n) added (fails closed): the trailer rule reads every commit from the ended commit down to the base, so a commit there whose trailers give a finding (an AIEOS-Task or AIEOS-Fence line outside the last paragraph, in another letter case, or doubled; recovery.py :133-153) refuses every evaluation of the task whatever its paths, also after a rebase onto such a main; none of the tips TASK-277 to TASK-287 or the real cases TASK-233 and TASK-026 is affected (hist_288.txt :2-56); the rest of main's history was not scanned for such commits (R1 3, R2 F3).
- Not a gap: a base that carries the task's trailer is walked through by _task_commits and ends in a root or bound refusal; it fails closed (R1 9, R2 Q2).

## Notes
Stops and slips of the route, each ruled in the decision named, none changing a committed byte: D-10333, D-10334, D-10337, D-10340, D-10343, D-10344, D-10346, D-10349, D-10352, D-10354, D-10355 and D-10356 (text before a call); D-10339 (the owner's command guard refused a released command); D-10353 (a stop at D-10351 (6.1): a sed file of the decision agent left one line of a twin unchanged). The classifier stop and the command-guard refusal ruled in D-10360 and D-10361 concerned the rules-book write of D-10359, not this task. The order of the landing and the records departs from D-10363 (9) as at TASK-287 (D-10364): the landing came first, and these records are built on main at the task commit.

## Touch list and B5b
- DEF-0215: done (evaluation.py :529-531 and the call in evaluate_task; M9 and M16 killed by unit tests); one dated Log line; Status done.
- DEF-0216: done (the module limit and the docstring of _check_walk_end in evaluation.py, the two docstrings of test_evaluation_repo.py, the unit docstrings it names; R2 Q3); one dated Log line; Status done.
- DEF-0217: still open (the value branch has no test and no kill, M11; the one-paragraph branch below the ended commit has no test; the line-form test asserts the reason only; the failing-read and M4 kill points are unchanged); one dated entry; 'Scheduled in' changed to the clean-up task under rule 18 B1, with DEF-0218; Status open.
- DEF-0030, DEF-0055, DEF-0071, DEF-0115, DEF-0117, DEF-0137, DEF-0156, DEF-0190: still open and not this task's subject: TASK-288 changes only _check_walk_end, its call and docstrings, and none of their conditions; they are named only because evaluation.py appears in their text; Status unchanged.
- B5b search of docs/Deferred (rule 19 B5b), by the pattern of `grep -c -E '_task_commits|_belongs|evaluate_task|_check_walk_end|_walk_anchor|_contract_base' docs/Deferred/DEF-*.md | grep -v ':0$'`, run as the same per-file count of matching lines by the records script make_records_288.py before its writes and printed in grep's path:count form, output unedited:
```
docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md:1
docs/Deferred/DEF-0055-the-review-findings-and-limits-carried-from-task-027.md:3
docs/Deferred/DEF-0056-the-review-findings-and-limits-carried-from-task-029.md:3
docs/Deferred/DEF-0117-the-conversion-gap-of-the-owner-kept-act-field-for-run-made-contracts.md:1
docs/Deferred/DEF-0149-the-loops-submission-path-cannot-be-completed-after-a-session-that-has-no-shell.md:1
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:2
docs/Deferred/DEF-0212-the-evaluators-walk-ends-at-the-first-commit-without-the-trailer-and-the-cli-path-has-no-g0.md:3
docs/Deferred/DEF-0215-the-evaluators-walk-end-check-does-not-read-the-trailers-of-the-commits-below-the-ended-commit.md:2
docs/Deferred/DEF-0216-two-docstrings-of-evaluation-misstate-the-walk-end-check-and-the-docstrings-of-its-tests-are-incomplete.md:1
```
- DEF-0056, DEF-0149 and DEF-0152: not related, as at TASK-287 (docs/runs/TASK-287-acceptance.md :98): the caller of record_evaluation and evaluate_task and their event ids, the submission path after a session with no shell, and the binding of the gate maker's steps; TASK-288 changes none of them. DEF-0212: done at TASK-287. DEF-0030, DEF-0055, DEF-0117, DEF-0215 and DEF-0216: as above.
- New item: DEF-0218 (Blocks v0.1: no), after the search of rule 19 B5c printed in it; the match in DEF-0055 (its point P9, the fail-closed refusal of a trailer finding in the first commit below the task) is the condition that limit (n) extends, not that of DEF-0218, and the matches in DEF-0212 and DEF-0215 are the walk-end check's own items.

## Numbers
- Items opened 1 (DEF-0218); closed as done 2 (DEF-0215, DEF-0216); dropped 0.
- Open 75 before this commit and 74 after it (counted by the records script make_records_288.py with the pattern of `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`; run again after the commit as a check of the records decision).
- Open with 'Blocks v0.1: yes' 17 before and 15 after (the same list piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes'`: DEF-0215 and DEF-0216 close; DEF-0218 opens with no).
- Entries added under point (6) (a) to existing items by this task: 1 (the DEF-0217 entry); how the count of batch 22 treats it is stated with that count.
- Accepted limits of this acceptance 13 ((a) to (n) without (g)); batch 22's running total of limits 76 (63 at TASK-287 and 13 here).

## Closing
DEF-0215 and DEF-0216 are closed as done; DEF-0217 stays open with a dated entry and goes with DEF-0218 to one clean-up task under rule 18 B1 (D-10362 point (ix)). The running totals owed stay 35 in all: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 2, batches 15 to 19 20 (4, 5, 5, 5, 1) (docs/runs/TASK-286-acceptance.md :70, unchanged at TASK-287); DEF-0215 and DEF-0216 were opened in batch 22 under rule 19 B5a and are not planned clean-up items of revision 19, and TASK-288 is not a clean-up task. Batch 22: 5 of 5 accepted tasks (TASK-284, TASK-285, TASK-286, TASK-287, TASK-288), so batch 22 ends at this records commit. Its count under point (6) (c) (revision 19: the command of the count script with its lasting path, its output, which entries count and why, and the rise) is made by the lasting script after this commit, which it reads, and is appended to this record by the next commit, before any push; the next task is chosen after that count.

## The CI of the task branch (t288k/at_t288_branch/runs.json and check_out_t288.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48943310514,"event":"push","headBranch":"task/TASK-288","headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48943310503,"event":"push","headBranch":"task/TASK-288","headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5","status":"completed","workflowName":"aieos-checks"}]
ids: tip c91b8518b14027d0bc199b219ee03a5528c7dcb5 contract commit ce7306b0305dcd8e97d7d5a801f484b7b01523a1 contract base eb5f2bcbd7b46eb67429ef79c6f348f353fb9801 contract sha256 e4515b064bed31567b8a9c3f210f902f6d8e29147d62bf27eecb6a29caf96d99 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t288k/at_t288_branch/log_48943310503.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5"
count 1 (want 1): "headBranch":"task/TASK-288"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-288 contract commit ce7306b0305dcd8e97d7d5a801f484b7b01523a1 base eb5f2bcbd7b46eb67429ef79c6f348f353fb9801
count 1 (want 1): G0 contract sha256 e4515b064bed31567b8a9c3f210f902f6d8e29147d62bf27eecb6a29caf96d99
count 1 (want 1): c91b8518b140 M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): c91b8518b140 M	tests/integration/test_evaluation_repo.py
count 1 (want 1): c91b8518b140 M	tests/unit/test_evaluation.py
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
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-288, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 351, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 351, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4870 run, 0 failed, tests from eb5f2bcbd7b46eb67429ef79c6f348f353fb9801, src from c91b8518b14027d0bc199b219ee03a5528c7dcb5
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4338 tests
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

## The CI of main after the landing (rec288l/at_main288/runs.json and check_out_main288.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48949706439,"event":"push","headBranch":"main","headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48949706428,"event":"push","headBranch":"main","headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5","status":"completed","workflowName":"aieos-checks"}]
tip c91b8518b14027d0bc199b219ee03a5528c7dcb5 prefix c91b8518b140
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"c91b8518b14027d0bc199b219ee03a5528c7dcb5"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): c91b8518b140 M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): c91b8518b140 M	tests/integration/test_evaluation_repo.py
count 1 (want 1): c91b8518b140 M	tests/unit/test_evaluation.py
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

## The count of batch 22 (master plan section 6 point (6) (c), revision 19; decided by: decision agent (A41, A51), D-10367)
This section is appended by the commit after the records commit of this acceptance, before any push (D-10366 (c)): the count script reads the records commit itself, so the end state of batch 22 could be counted only after that commit.
- The command, with its lasting path: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py < /dev/null`, run read-only on the repository after the records commit (D-10366 (14)). The script's sha256 is stated in docs/runs/batches-15-to-19-count.md :25 and was checked by `sha256sum -c` before the run. No twin and no trial commit were used.
- The output for batch 22 is quoted at the end of this section: lines 101 to 123 of the run's output (the lines of batch 22 and the script's end line), unedited but for the removal of the CR bytes that a Windows run prints. Lines 1 to 100, for batches 15 to 21, are not repeated here (rule 18 B4).
- The counts: at the start of batch 22, 70 items open, resumed or waiting-owner (the end state of batch 21, the records commit of TASK-283; docs/runs/TASK-283-acceptance.md :94); at its end 84 by the script's raw reading (74 open + 10 entries + 0 dropped), a raw rise of 14; without entries, 4.
- Which entries count, and why (D-10002 REASONS 5, D-10003 REASONS 3 and 5): an entry counts only if it is a finding or a limit added to an existing item, or if there is doubt; a closing, a task-acceptance progress line, a touch-list status line, a triage, planning or scheduling line, a point opened as its own item and a wording line count nothing; accepted limits are left out under revision 14. The ten listed entries, by the item's Log line:
  - DEF-0030 :51 (TASK-285): a scheduling line ("scheduled again"; it settles the conditions of the entry above it for the trigger's caller and restates what remains); counts nothing (docs/runs/TASK-285-acceptance.md :81).
  - DEF-0030 :52 (REPRO A1) and DEF-0030 :53 (REPRO A6F2): findings verified by run and added to an existing item under point (6) (a) and rule 19 B5a (a) (D-10250, D-10254); they COUNT ONE EACH.
  - DEF-0035 :40 (D-10185, D-10186): a planning line (no longer a planned clean-up item of revision 19; it closes, drops or moves nothing); the condition it records, that the item's engine points wait on a historical-engine loader, was opened as its own item, DEF-0210, which is in the open count; counts nothing.
  - DEF-0058 :36 (TASK-285): a scheduling line, its six points unchanged; counts nothing (docs/runs/TASK-285-acceptance.md :81).
  - DEF-0077 :22 (REPRO A2): a finding verified by run and added under point (6) (a) and rule 19 B5a (a); COUNTS ONE.
  - DEF-0100 :58 (REPRO A4): a finding verified by run and added under point (6) (a) and rule 19 B5a (a) and (c), which raises its 'Blocks v0.1' to yes; COUNTS ONE.
  - DEF-0139 :39 (TASK-286): a touch-list status line ("none of items 1 to 11 is done"); counts nothing (docs/runs/TASK-286-acceptance.md :66).
  - DEF-0180 :32 (TASK-286) and DEF-0193 :32 (TASK-284): closings; they count nothing (docs/runs/TASK-284-acceptance.md :106 for DEF-0193).
  - Listed entries counted: 4 (DEF-0030 twice, DEF-0077 and DEF-0100).
- The entry the script does not list: the script compares the Log lines only of items that existed at the batch's start (records-route/count_batches.py :88-94), while point (6) (c) counts every entry added under (a) to an existing item since the batch began. Read by hand (D-10367), the dated Log lines of the nine items opened in batch 22, DEF-0210 to DEF-0218, are their opening lines, the closings of DEF-0212 (:28), DEF-0215 (:32) and DEF-0216 (:32), and one entry: DEF-0217 :33, added by the records commit of this acceptance, which adds to an existing item the findings R2 F1, F6 and F9 of TASK-288's reviews besides its progress; it COUNTS ONE (section "Numbers" above). Counted entries in all: 5.
- The rise of batch 22: open 74 + dropped 0 - start 70 + counted entries 5 = 9. Batch 22 has a rise of 9: under point (6) (c) the next task is a clean-up task that closes as done, with cited evidence, at least 9 items before new feature work (a series of clean-up tasks, one after another, is allowed), unless the one deferral that point (6) (c) allows is used, with its reason, and the owner is told.
- The output of the count script for batch 22 (lines 101 to 123, as above):
```
batch 22 (ended): tasks TASK-284 TASK-285 TASK-286 TASK-287 TASK-288
  start 5df62ced47d9 end 0ac797c38749
  count at start 70; count at end 84 (open 74 + entries 10 + dropped 0); rise 14; rise without entries 4
    new: DEF-0210-a-p (open)
    new: DEF-0211-the (open)
    new: DEF-0212-the (done)
    new: DEF-0213-a-h (open)
    new: DEF-0214-a-f (open)
    new: DEF-0215-the (done)
    new: DEF-0216-two (done)
    new: DEF-0217-the (open)
    new: DEF-0218-the (open)
    entry: DEF-0030-eve: - 2026-12-11 (session a8e50aac; TASK-285 accepted, task commit 25daa333ad1d7e89646dd0335868a49463d7d
    entry: DEF-0030-eve: - 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a); de
    entry: DEF-0030-eve: - 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a); de
    entry: DEF-0035-the: - 2026-12-11 (session a8e50aac; decided by: decision agent (A41, A51), D-10185 and D-10186): no long
    entry: DEF-0058-the: - 2026-12-11 (session a8e50aac; TASK-285 accepted, task commit 25daa333ad1d7e89646dd0335868a49463d7d
    entry: DEF-0077-int: - 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a); de
    entry: DEF-0100-the: - 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a) and
    entry: DEF-0139-the: - 2026-12-12 (session a8e50aac; TASK-286, accepted at D-10251, commit e507345d53bf9fe7f4e820c6697cac
    entry: DEF-0180-a-l: - 2026-12-12 (session a8e50aac; decided by: decision agent (A41, A51), D-10251 and the decision that
    entry: DEF-0193-thr: - 2026-12-11 (session a8e50aac; TASK-284, task commit 70b3ddc9b05025bc8ae3cebf978afd571c43004a, acce
DONE count
```

## Point (6) (f) and the running totals (D-10367)
- Point (6) (f), M8's load: DEF-0217 and DEF-0218 do not block v0.1 and were scheduled before the M8 exit review (one clean-up task under rule 18 B1; D-10362 point (ix)). Neither names a concrete wrong result of the kind of point (6) (a) (DEF-0217 :7: "test strength of fail-closed branches; no wrong result is shown"; DEF-0218 :7: "texts and a diagnosis gap; no wrong result"), so this commit moves each to "v0.2 or later (concept section 16)", with a dated Log line that gives the reason; this is the recorded why-not of point (2), and it replaces their schedule in the Closing above. Both stay open with 'Blocks v0.1: no'; their Status and Resume when are unchanged, and when they are taken up they stay grouped under rule 18 B1.
- Numbers of this commit: items opened 0, closed as done 0, dropped 0; open 74 and open with 'Blocks v0.1: yes' 15, unchanged (the commands of section "Numbers" above, run again after this commit). Entries added under point (6) (a): 0 (the two Log lines are scheduling lines).
- The running totals owed: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 2, batches 15 to 19 20 (4, 5, 5, 5, 1) and batch 22 9: 44 in all. Batches 20 and 21 had no rise (docs/runs/TASK-278-acceptance.md :56, docs/runs/TASK-283-acceptance.md :90). Batch 23 begins with the next accepted task, which is chosen by its own decision; batch 22's clean-up and rule 19 B5a (c) (DEF-0100 point A4, DEF-0213 and DEF-0214) both bear on it, and DEF-0210 comes before any task that changes src/aieos_bootstrap/resume_check.py (DEF-0210 :8).
