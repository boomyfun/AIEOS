TASK-285 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-11). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10173, after the decisions D-10146 to D-10172; not the owner's acceptance and not a governor result. Bound to the head 25daa333ad1d7e89646dd0335868a49463d7d1d1 of the branch task/TASK-285 (one task commit, tree 94b1b4c853fdaaa33f0a094154183e818afd4d6e, diff sha256 e62893f5f616f412d3e54075d38257d47d2f56c97eca11261c44f2e16f547434) and to the contract docs/tasks/TASK-285.yaml (sha256 1fc61125f7ad303e035871355fb10cc31941053d78cb6d74a81f2b19fc8d46eb, on main at 0943cac02ebd3db3f179457cab3f5c0eefa97338, base 0dbf8db07c7f621095b04b19bc4d3e48b351eedd). Risk high, autonomy L1, owner_kept_act false (docs/tasks/TASK-285.yaml :207, :209, :219; the decision agent accepts, :11). No human reviewed this change. The high profile (AC14): an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-285 trailer and two files, both ADDED and both in the write set (docs/tasks/TASK-285.yaml :35-38): src/aieos_bootstrap/stale_trigger.py (numstat +139 -0), a new module with one public function, run_trigger, and tests/unit/test_stale_trigger.py (+463 -0), a new module of 33 tests. run_trigger reads the event log once and gives those bytes to reconcile_values.values_at and, through a stand-in read_log, to reconcile.reconcile, at the same trigger commit, through one counting read with a bound on the total reads and bytes; it refuses an explicit empty list of articles before reconcile, and it never raises. No existing file changes; no module imports the new one, and src/aieos_bootstrap/__init__.py is not changed (docs/tasks/TASK-285.yaml :6). This is revision 19's one product task after the clean-up task TASK-284, the second part of the stale-evidence trigger that DEF-0030 and DEF-0058 carry (the split of D-10086 and D-10146), and the second accepted task of batch 22. The contract was pushed in push 1 together with the records of TASK-284 (D-10163).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t285k/t285.diff, of the CI check t285k/check_out_t285.txt and of the trial outputs in t285f; D-10173 REASONS 1 to 15)
- AC1: met, with limit (j). The argument checks (t285.diff :83-98) run before any read (:104-109); the S1 tests are at :237-263, per both reviews; a check that itself raises gives the "unexpected" text (finding E).
- AC2: met. The log is read once (t285.diff :111-117); values_at gets those bytes (:120) and reconcile gets a stand-in read_log that returns them (:136); reconcile reads its log only through read_log (reconcile.py :419, :433). The mutant M1 fails S2Log (AC10).
- AC3: met, with limit (h). The behaviour is at t285.diff :120 and :123-126. The out-of-form branches cannot be told apart from the catch-all by the tests (R2 Q1), and the clause "articles not a list" is untested (R1 #2).
- AC4: met. The check is at t285.diff :131-133, before reconcile (:134-136); M3 gives 33 tests, failures 1, errors 0, failing in S4Articles (m3.txt :52-54).
- AC5: met, with limit (l). The call is at t285.diff :135-136; M2 gives 33 tests, failures 4, errors 0 (m2.txt :104-106); the counting read passes a timeout of 30 when its caller omits one (finding I).
- AC6: met, with limit (j). The keys come from _result (t285.diff :78-80); the catch-all is at :144-145 and catches Exception only (finding D); a reconcile mapping that lacks findings or result gives "unexpected KeyError" (R2 Q4), which cannot happen with the real reconcile.
- AC7: met, with limit (g). The counting read (t285.diff :66-75) refuses every call once the reads reach MAX_TRIGGER_READS or the bytes exceed MAX_TRIGGER_BYTES, without calling the given read; the constants are 50000 and 335544320 (:47-48); the bound is checked after values_at (:121) and after reconcile (:139). In reconcile every read comes before the computing and the appends (reconcile.py :432-462), so a crossing read that is the last of a run is not refused, and the run can end "reconciled" over the byte bound by that one read (finding A). M4, M5 and M6 fail S7Bound (m4.txt :125-127, m5.txt :59-61, m6.txt :50-52).
- AC8: met, with limit (o). The first run (t285m.txt): the empty log 15 reads and 636361 bytes, the log of two DONE tasks 44 reads and 949996 bytes, both "reconciled", nothing appended. The second run (t285a.txt): run_trigger "reconciled", step None and no finding on both logs, the totals equal to those of the first run (SAME), each log's sha256 unchanged, below the bounds. This is scratch evidence that the worker ran, not a test that the CI runs.
- AC9: met, with limit (k). The imports are at t285.diff :39-45 and S9Purity at :530-560; re.compile is an attribute, not the built-in compile (finding G); the docstring's file claim (:30-31) overstates when append is None (finding F).
- AC10: met, with limit (n). V0 ran 1 test with errors 1, the import error; M1 failures 2; M2 4; M3 1; M4 4 failures and 2 errors; M5 1; M6 1, each of 33 tests, as the contract states (docs/tasks/TASK-285.yaml :154). The mutant sources were not saved.
- AC11: met. The whole suite passes with unit 4319 in 134 modules, integration 287 in 50 and property 248 in 53, no module failing (t285f/trial_full_285.txt :2-4); the CI ran 4319, 287 and 248 (check_out_t285.txt :34-36).
- AC12: met. check_out_t285.txt :10-11 shows two A paths, exactly the write set; no path is under .github and __init__.py is not touched. The hunks are +139 and +463; both reviews' searches found no added line over 120 characters and no carriage return. The blob sha256 values and the tree are worker-supplied; the route checked them again at push time.
- AC13: met. Both workflows of the branch completed (check_out_t285.txt :2-9); SEC 0 0 0 (:12-14); "GOV-003 evaluator change: yes (2 of 2 changed paths)" with two path lines, 43 entries, and "OPS-002 paths: 0 of 2 changed paths are owner-kept" (:15-18); G0 scope 1, 2, 0, deterministic_rule files 351, changed paths 2, findings 0, and OPS-003 files 351, findings 0 (:23-25); the conformance base run passes, with no candidate run (:26-27); "GOV-003 base tests: 4821 run, 0 failed" with no failing line (:28-29); Ran 4319, 287 and 248 (:33-36); five "No issues identified." (:37); replay 21, 19, 0, 2 (:40); the comparison with the shape file made before the push printed "mismatches: 0" over 47 lines, with no lag case. The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC14: met. Both briefs reference AC14, AC15 and the pins (t285k/review_brief_t285.txt and t285k/review_g_brief_t285.txt); R1 is the other_model_review and R2 the decision_agent_review; both are bound to the tip through t285k/pins_ids_t285.txt and were made while main was the contract commit, before any fast-forward of main; R1 swapped the labels of the two lines of the pins file but reviewed the tip's diff (limit (p)) (section "The reviews").
- AC15: met by this record: DEF-0030 and DEF-0058 are not closed and each gets one dated Log line (section "The touched items"); every number of point (6) (d) is stated, the open items with "Blocks v0.1: yes" counted by command; the contract's limits (a) to (f) are stated, with (a) widened by (g), and (g) to (p) are added (section "Limits").

## Departures
None from the plan. The contract's own split, restated (docs/tasks/TASK-285.yaml :13; D-10086 and D-10146): the stale-evidence trigger is split; TASK-283 gave its producer and this task its composing step, run_trigger has no caller, and the call site is a later product task after the next clean-up task, with its own ruling and a revision of specification 7. The departures of the route are in section "Notes" (N1); none changed a committed byte.

## The reviews
Two read-only reviews of the tip 25daa333ad1d7e89646dd0335868a49463d7d1d1, each in its own instance and without sight of the other; each prompt is the text of a brief file; each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- R1, the other_model_review: claude-haiku-5-5, agent afaea33a8c905b89c; brief t285k/review_brief_t285.txt ae9728984a65dc543a70a2f22f7ce6111703aa1de55167b1fdf2df57d76d68ab; record t285k/review_out_raw_t285_t.txt (16528 bytes, sha256 5d206fe92a581cbf46054fdb6bd55a3ad1c4963d46b2c21b16658d4350ea1c2b).
- R2, the decision_agent_review: claude-opus-5-5, agent ae46a5d054ffa4648; brief t285k/review_g_brief_t285.txt 3574af3f814c31221549c58cf469cd2d46dc1077f96736b6cdb752ddf32cbea4; record t285k/review_out_raw_t285_g.txt (11336 bytes, sha256 15ccbb7fadf4b2941da0a7133d3f026fa2a4d5d868b7a1c35f76f170f49aba9d).
Both reviews found finding A, the byte bound overrun by one read; R2 alone states that no defect breaks an acceptance criterion as the callees behave today, and the decision agent agrees, with A ruled as limit (g) (D-10173); R1 alone swapped the labels of the two lines of the pins file. No finding is a breach of the contract, a wrong result, a lost record or a lost refusal; none can make a check or the governor give a wrong result today, because nothing calls run_trigger. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## The finding rulings (D-10173; R1 by finding number, R2 by question)
- A (R1 #1, R2 Q3 and Q6.5): true; limit (g). Not a breach of the contract: the contract's limit (a) states it and the mechanism of AC7 is met; not "Blocks v0.1: yes", since it is a resource overrun by one read and no wrong fact or lost record follows; the Log line of DEF-0030 names it.
- B (R1 #2, R2 Q1 and Q4): true; limit (h).
- C (R1 #3, R2 Q1): true; limit (i). Both callees treat a result that is not a dict, or an out that is not bytes, as a failed read.
- D and E (R1 #4 and #5, R2 Q4): true; limit (j).
- F and G (R1 #6, R2 Q6): true; limit (k). The meaning holds; the words overstate.
- H (R2 Q3): true, as wording; it goes into limit (g).
- I (R2 Q3): true; limit (l).
- J (R1 #7, R2 Q6): the size ceiling, the time and the self-build-only source of the articles: limit (m); no real values_at in the unit tests: limit (n); the log outside the bound and the unbounded computing work are not limits but the part of condition (2) of DEF-0030 that stays open, named in its Log line.
- K (R1 Q1, R2 Q1): true; limit (n).
- AC8 not seen by the reviewers: limit (o); the decision agent read both outputs.

## Limits, each "Blocks v0.1: no"
Each of (a) to (p) is "Blocks v0.1: no", with its reason on its own line below. The common reason: run_trigger has no caller and no module imports it (docs/tasks/TASK-285.yaml :6), so nothing runs it; every point is a test-strength, wording or evidence-scope point, or a refusal that fails closed. Not fixable in the task, in every case: the bytes are pinned by AC12 in a contract that is public on main.
- The contract's limits (AC15 of docs/tasks/TASK-285.yaml :193-199), copied by script: (a) the bound counts calls and the bytes of out, not time or the bytes of err, and the read that reaches the byte bound keeps its bytes; values_at keeps every result it reads in memory until it returns, so the byte bound is also about a bound on that memory; (b) the log is read once, but another writer may append between that read and reconcile's appends (reconcile's limit "one run at a time", inherited); (c) rule_results is always [], so every applicable article stays uncovered "no rule result" and the CI channel stays the drift source; (d) the measurement ran at one commit with two DONE tasks, not at the self-build's full count, so the sizing of the bounds of AC7 is an estimate from two tasks; (e) the unit tests replace values_at and reconcile with stand-ins except where a test says otherwise; (f) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04.
- Of the contract's limits, (b) to (f) are accepted as written; (a) is widened by (g); (g) to (p) are added at the acceptance (D-10173).
- (a) as copied above, widened by (g). Blocks v0.1: no: the common reason.
- (b) as copied above. Blocks v0.1: no: the common reason.
- (c) as copied above. Blocks v0.1: no: the common reason.
- (d) as copied above. Blocks v0.1: no: the common reason.
- (e) as copied above. Blocks v0.1: no: the common reason.
- (f) as copied above. Blocks v0.1: no: the common reason.
- (g) findings A and H: the byte bound is checked at the next call; the read that crosses it is served and counted, and a run whose last read crosses it is not refused. If that is the last walk read of reconcile, the run can end "reconciled" with appends, over MAX_TRIGGER_BYTES by at most that one read, whose size gitread does not cap; if it is the last read of values_at, reconcile is called and refuses at its first read: step "bound", the mapping of reconcile, no append. The read bound is never exceeded. AC7's "a bound reached inside values_at or reconcile", items 3 and 5 of the module docstring and BOUND_FINDING's "crossed MAX_TRIGGER_READS" hold only in the sense of a refused call. Blocks v0.1: no: the common reason.
- (h) finding B: the out-of-form test of S3 asserts the step, not the finding, so the branches at t285.diff :123-124 and :129-130 cannot be told from the catch-all; the clause "articles not a list" is untested; a missing "uncovered" key gives the "unexpected" text with step "values"; tasks out of form are refused by reconcile with step "reconcile". Blocks v0.1: no: the common reason.
- (i) finding C: the counting read returns a result that is not a dict uncounted and counts an out that is not bytes as 0, and a test pins that a str out is not refused; the guard for a result that is not a dict is untested, and so is a given read that raises. Blocks v0.1: no: the common reason.
- (j) findings D and E: "never raises" covers Exception, not BaseException (as in reconcile); an argument check that itself raises gives "run_trigger: an unexpected <type>", not "argument: "; a reconcile mapping that lacks findings or result gives "unexpected KeyError" with the mapping dropped. Blocks v0.1: no: the common reason.
- (k) findings F and G: the docstring's "opens no file but through the default read_log" overstates when append is None, since writer.append_event opens the log and the store (AC9's wording is right); AC9's "names no compile" means the built-in, and re.compile is used; the purity test does not forbid "today". Blocks v0.1: no: the common reason.
- (l) finding I: the counting read passes timeout 30 when its caller omits one, instead of the given read's own default. Blocks v0.1: no: the common reason.
- (m) finding J: by AC7's own sizing the byte bound refuses beyond about 2,100 to 2,200 DONE tasks and the read bound near 4,500, while max_tasks accepts 10000; the time is not quantified (up to 60 s per read and 50,000 reads); the articles come from the self-build's policy path only. Blocks v0.1: no: the common reason.
- (n) findings J and K: no unit test runs the real values_at; S5RealReconcile uses an empty log with no tasks, so the DONE-task and append paths and "no append because of the refusal" rest on code reading (reconcile.py :432-462), not on a test; the "appended == []" of S7 is vacuous; M5 is caught by two assertions only; the AssertionError of must_not_call is swallowed, so a skipped argument check shows as a step value; test_the_uncovered_is_a_copy is weak; the prose of AC10 names fewer failing classes than its figures do; the mutant sources were not saved. Blocks v0.1: no: the common reason.
- (o) AC8: both real-git runs took only the "reconciled, nothing appended" path, so no bound refusal and no append ran on real git; their outputs were given to neither reviewer; they ran on Windows at the base commit with the library of the scratch clone. Blocks v0.1: no: the common reason.
- (p) evidence: the sha256 values, the tree, the model strings, the agent ids and that each reviewer worked alone are worker-supplied; R1 swapped the labels of the two lines of the pins file; the reviews are other-model (R1) and same-lineage (R2) evidence, not proof. Blocks v0.1: no: the common reason; the CI ran the whole suite on the commit (AC13).

## Notes
- N1: routing notes, each ruled in the decision named, none changing a committed byte: slips and refusals of the worker's calls (text sent before a call, parallel calls, labels before calls) at D-10150 to D-10153, D-10155, D-10158, D-10159, D-10161, D-10162, D-10166, D-10168, D-10170 to D-10172, D-10174 and D-10176, each ruled with the rest of its chain released again; wrong figures at D-10160, D-10164 and D-10167; a text before the wait call of push 2 accepted without a redo at D-10173, and a stop report with a narrower list of refs accepted at D-10176. No CI read of TASK-285 needed the lag re-view.
- N2: the Log lines of DEF-0030 and DEF-0058 are the scheduling lines that AC15 asks for; they record no new finding and are not entries under point (6) (a) (D-10173).
- N3: the comment on line 4 of the landing route script (rec285l/route_t285m.sh) still names an older twin, an artefact of the sed that made it; it is a comment, changes no check, and was not hand-edited because the scripts are pinned (D-10175).

## Touched items not done
- DEF-0030 and DEF-0058: they stay open, for the reason given at docs/tasks/TASK-285.yaml :7 and :13: the call site of the trigger, the re-verify scheduler, the READY -> STALE alignment and rule results at the core are outside this task. The touch-list search found no other open item that names a file of the write set (docs/tasks/TASK-285.yaml :8).

## The touched items
- DEF-0030 (docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md): stays open, Status and "Blocks v0.1: yes" unchanged; the records commit appends one dated Log line, "scheduled again", which says what TASK-285 settles of the three conditions of its point (6) (a) entry, with limit (g), and what remains.
- DEF-0058 (docs/Deferred/DEF-0058-the-review-findings-and-limits-carried-from-task-031.md): stays open, Status and "Blocks v0.1: yes" unchanged; the records commit appends one dated Log line, "scheduled again", with its six points unchanged.

## Numbers (point (6) (d))
- Items opened 0; closed as done 0; dropped 0.
- Open (status open, resumed or waiting-owner) 69: the command `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`, run on the working tree at the contract commit, gave 69 (the list is saved in rec285l/open_items_285.txt); this commit opens and closes no item, so the number stays 69, and the same command is run again after this commit as a check of the records decision.
- Open with "Blocks v0.1: yes" 12 (DEF-0030, DEF-0058, DEF-0095, DEF-0101, DEF-0105, DEF-0117, DEF-0132, DEF-0137, DEF-0149, DEF-0152, DEF-0156 and DEF-0194), by the same command piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes' | wc -l` (rec285l/blocks_yes_285.txt); unchanged by this commit.
- Entries added under point (6) (a) to existing items by this task: 0. The two Log lines are scheduling lines (N2); neither is such an entry.
- Accepted limits of this acceptance 16 ((a) to (p)); batch 22's running total of limits 36 (20 at TASK-284 and 16 here).

## Closing
DEF-0030 and DEF-0058 are not closed: TASK-285 gives the composing step of the trigger only, with no call site (D-10086, D-10146), so each is scheduled again in the stale-evidence trigger and re-verify task and stays "Blocks v0.1: yes"; TASK-285 closes no item as done and counts toward no rise. The running totals owed, unchanged: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 3, batches 15 to 19 20 (4, 5, 5, 5, 1): 36 in all (docs/runs/TASK-284-acceptance.md :110). Batch 22: in progress, 2 of 5 accepted tasks (TASK-284 and TASK-285), counted entries 0, started with 70 items open; not ended, so no count script output is quoted; the lasting script is run after this commit and before any push, as a check of the records decision. The next accepted task is a clean-up task while a planned item remains (DEF-0035, DEF-0180).

## The CI of the task branch (the run list t285k/at_t285_branch/runs.json and check_out_t285.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48781825276,"event":"push","headBranch":"task/TASK-285","headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48781825151,"event":"push","headBranch":"task/TASK-285","headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1","status":"completed","workflowName":"aieos-native"}]
ids: tip 25daa333ad1d7e89646dd0335868a49463d7d1d1 contract commit 0943cac02ebd3db3f179457cab3f5c0eefa97338 contract base 0dbf8db07c7f621095b04b19bc4d3e48b351eedd contract sha256 1fc61125f7ad303e035871355fb10cc31941053d78cb6d74a81f2b19fc8d46eb log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t285k/at_t285_branch/log_48781825276.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1"
count 1 (want 1): "headBranch":"task/TASK-285"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-285 contract commit 0943cac02ebd3db3f179457cab3f5c0eefa97338 base 0dbf8db07c7f621095b04b19bc4d3e48b351eedd
count 1 (want 1): G0 contract sha256 1fc61125f7ad303e035871355fb10cc31941053d78cb6d74a81f2b19fc8d46eb
count 1 (want 1): 25daa333ad1d A	src/aieos_bootstrap/stale_trigger.py
count 1 (want 1): 25daa333ad1d A	tests/unit/test_stale_trigger.py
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
count 1 (want 1): G0 scope: task TASK-285, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 351, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 351, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4821 run, 0 failed, tests from 0dbf8db07c7f621095b04b19bc4d3e48b351eedd, src from 25daa333ad1d7e89646dd0335868a49463d7d1d1
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4319 tests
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

## The CI of main after the landing (the run list rec285l/at_main285/runs.json and check_out_main285.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48788235520,"event":"push","headBranch":"main","headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48788235510,"event":"push","headBranch":"main","headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1","status":"completed","workflowName":"aieos-native"}]
tip 25daa333ad1d7e89646dd0335868a49463d7d1d1 prefix 25daa333ad1d
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"25daa333ad1d7e89646dd0335868a49463d7d1d1"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 25daa333ad1d A	src/aieos_bootstrap/stale_trigger.py
count 1 (want 1): 25daa333ad1d A	tests/unit/test_stale_trigger.py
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
