TASK-287 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-12). The output of the condition C-A, the B5b search and the two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command (the output of C-A without the carriage returns of Windows line ends). Decided by: decision agent (A41, A51), the acceptance decision D-10315 (a fresh instance, definition revision 16), after the decisions D-10256 to D-10314; the condition C-A was run under D-10316, the landing under D-10320, and these records under D-10322 and the decision that approves the records commit; not the owner's acceptance and not a governor result. Bound to the head b4f3f07e249b9e44178b08d3127d13dfd031ebef of the branch task/TASK-287 (one task commit, tree c8e9b3fec0a496b93d0bcd591ad69ecdd0f07705, diff sha256 d0ca3adb4d99364383db141a40baa717fb3fa14e4726b1371b72951686d3aecf) and to the contract docs/tasks/TASK-287.yaml (sha256 285594dcf26f506664e8300bce2e454781ce6be47d25934a6f17664f7f8a4d2c, on main at 6426e51ca584bd08877f30747c341d039c9e52d0, base 1e9d00f9291e46a80be6adb90a318630fffa35bb). Risk high; owner_kept_act false (docs/tasks/TASK-287.yaml :215; the decision agent accepts, :10). No human reviewed this change. The high profile (AC8): an other-model review and a separate decision-agent review, both read-only, written alone, and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-287 trailer and three files, all MODIFIED and all in the write set (docs/tasks/TASK-287.yaml :28-32): src/aieos_bootstrap/evaluation.py (numstat +119 -4: _contract_base, _walk_anchor and _check_walk_end, called by evaluate_task between the reading of the task's commits and the list of changed paths), tests/integration/test_evaluation_repo.py (+5 -1: the constant CONTRACT_COMMIT and the pin of the diff-tree reads of the TASK-026 test) and tests/unit/test_evaluation.py (+172 -0: the class R4bWalkEnd, 15 tests). It is the fix of DEF-0212 (rule 19 B5a (c), defect A3 of D-10254), the fourth accepted task of batch 22: the first-parent line from the commit that ended the walk down to the contract's base_commit must reach the base within max_commits commits (the base counted as one); a root, a failing read or a commit that changes a path of the write set refuses the evaluation with the reason git, a merge with the reason merge and the bound with the reason bound; a contract with no base key line that the reader does not show is not checked (P1).

## The acceptance criteria (numbering of the contract; D-10315)
- AC1: met in the dependency reading (no new module dependency; the function-local import copies evaluation.py's existing lazy import in _plan, as D-10269 agreed); on a literal reading it is not met. The import is "from aieos_bootstrap import base_inputs" in _walk_anchor (t287.diff :84). No state-folder name in the diff.
- AC2: met with a wording correction: test_the_base_by_the_line_form is ADDED (test_evaluation.py +172 -0), not "changed". 15 tests in R4bWalkEnd; CONTRACT_COMMIT and the pin in the integration test. "No test that cannot fail" holds with limit (m).
- AC3: met with limits: V0 and M0 to M8 as the contract states (the reviews read the saved runs: R1 15, R2 F7); M3 is "the walk loop always accepts" (it sets current = base); M4 is killed through the AttributeError path (reason git), and the branch "given != base" has no test and no mutant (limit (m)).
- AC4: met. check_out_t287.txt shows three M paths, exactly the write set; SEC-003 0; +119 -4, +5 -1, +172 -0; the blobs, sizes and tree are worker-supplied, checked by the route at push 2.
- AC5: met. The CI ran 4335, 287 and 248 tests on the tip.
- AC6: met: 'GOV-003 evaluator change: yes (3 of 3 changed paths)' with three path lines (src/aieos_bootstrap/**, tests/integration/** and tests/unit/** are on the EVALUATOR list: no departure); OPS-002 '0 of 3'; G0 scope 1, 3, 0; deterministic_rule 351, 3, 0; OPS-003 351, 0; the conformance base run passes; 'GOV-003 base tests: 4855 run, 1 failed' with exactly the one failing name test_the_evaluation_of_task_026; five 'No issues identified.'; replay 21, 19, 0, 2; the comparison with the shape file made before the push printed 'mismatches: 0' over 49 lines, with no lag case.
- AC7: first part met with limit (l): the ten tips TASK-277 to TASK-286 and the real cases TASK-233 and TASK-026 accepted, 'checked 243, unchecked (no base line) 0, stopped 24' (session transcript, two tool_results); second part met by condition C-A (section "Condition C-A"): TASK-287 itself is evaluated through the new check and accepted, 'checked 244, unchecked (no base line) 0, stopped 24'. The replay clause: the CI replay passed 19, failed 0.
- AC8: met. R1 and R2 both name the tip and were made while main was the contract commit (section "The reviews").
- AC9: met by this record: DEF-0212 is closed as done with a dated Log line that gives the true and the false refusals of the trial and names the remainder (DEF-0215); each touch-list item and each item of the B5b search has a state; limits (a) to (h) are the contract's with (c) and (e) corrected, and (i) to (m) are added.

## The six points set by D-10313 (D-10315)
(i) AC1: the dependency reading holds, the literal reading does not. (ii) AC2: "changed" reads "added". (iii) AC3: the labels of M3 and M4 as above. (iv) AC7: first part from tool_results only; second part by C-A. (v) AC9: the remainder was too narrow (it names only a trailer-less commit; the code never applies _belongs or the trailer-finding rule below the ended commit); limit (c) is incomplete and limit (e) understated, both corrected. (vi) The two false docstrings (t287.diff :16 and :114-115) do not bar acceptance: they misstate a control's coverage and change no result; they are DEF-0216, closed by the next task.

## Condition C-A (D-10315, run in D-10316)
A read-only run in a scratch clone of the tip of evaluation._task_commits and _check_walk_end for TASK-287 on the bytes of its contract at the tip (max_commits 1000), and the _walk_anchor scan of the clone's docs/tasks (t287ca/hist_ca287.py; output t287ca/out_ca287.txt, unedited but for the carriage returns):
```
code present: True True
tip b4f3f07e249b9e44178b08d3127d13dfd031ebef
== TASK-287
  task commits: 1 ended: 6426e51ca584bd08877f30747c341d039c9e52d0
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
docs/tasks contracts: checked 244, unchecked (no base line) 0, stopped 24
```

## The reviews
Two read-only reviews of the tip b4f3f07e249b9e44178b08d3127d13dfd031ebef, each in its own instance; each prompt is a one-line request naming a brief file bound to the tip, the contract and the pins; each record is the transcript's SubagentHandback input.message, extracted unchanged by a create-only script; the model was read from the assistant messages only.
- R1, the other_model_review: claude-haiku-5-5, agent ae8bbb3d1f7dd12d6; brief t287k/review_brief_t287.txt caf8c26007296e415db9823d2a26a82ce81bb8031343ccbde60f190b2287b6cd; record t287k/review_out_raw_t287_t.txt 18323005c2865c1e8bdd318a1618546583b1f18d687ea2800360211f8abcc6c8.
- R2, the decision_agent_review: claude-opus-5-5, agent a631f43846f194fad; brief t287k/review_g_brief_t287.txt e06a7de953b087b9ccfb2e6fe1d2655446d0ca343a24db70c699a320b38efa58; record t287k/review_out_raw_t287_g.txt bd226fb32e89f7beb143221136a710fadf199d3df457d22576ebd2b50b0f097a.
Both found independently the real gap (commits below the commit that ended the walk are not read for the task's trailer) and the wording errors. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 is the decision agent's own lineage. Both are advisory (A31). D-10313 chose option C: no fix on the task branch (AC3 to AC6 pin the bytes), the acceptance as built with the remainder stated truly, the closing step as the next task.

## The finding rulings (D-10313, D-10315)
- R1 1-3 = R2 F1 and F11 (the gap; the docstrings): true; DEF-0215 and DEF-0216.
- R1 4 = R2 F6 (AC2 "changed"): true; section "The six points". R1 5 = R2 F16 (AC1 import): true; AC1 above.
- R1 6 = R2 F12 (limit (e)) and R1 7 (limit (c)): true; limits (c) and (e) below.
- R1 8, 9, 10 and 12, R2 F2, F3 and F5 (weak kills, untested branches, tests with no failing run): true; DEF-0217 and limit (m).
- R1 13 and 17, R2 F4 and F14 (the docstrings of the tests and the ambiguous "that commit" of the module limit): DEF-0216. R2 F13 (the module Limits text does not name the write_set refusal or the non-UTF-8 handling): noted, with DEF-0216.
- R1 11 and R2 F10 (over-refusal; the old contracts): limits (i) and (k). R2 F9 (empty or unmatchable patterns): limit (j). R2 F8 (the path with no key line and no base shown): limit (a).
- R1 14, 15, 16, 18 and 20, R2 F7 and F15: confirmations, no action. R1 19 and the cite of aieos-checks.yml :453-454: limit (l) and the correction there.

## Limits, each 'Blocks v0.1: no'
Common reason: none can make a check or the governor give a wrong result that the item DEF-0215 (Blocks v0.1: yes) does not already name; the bytes are pinned by AC4 in a contract that is public on main, so none is fixable in the task.
- The contract's limits (AC9): (a) contracts with no base key line that the reader does not show are not checked (P1): the CLI path refuses them at policy_ref (evaluate_command.py lines 175-183); the acceptance replay of old tasks and direct callers (the conformance stand-ins, the unit fixtures) are not covered; (b) the stopped contracts of AC7 are refused if evaluated now; (d) evaluation_sources._walk is not changed and ends at the same commit without the check: evaluate_command step 7 can append CI, review and manifest records computed over the short path list before step 8 refuses (D-10315 C5: no item of its own; the refusal at step 8 prevails; the next task's contract states whether its change alters it); (f) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04; (g) the GOV-003 base tests fail one test by design, as measured; (h) DEF-0100 (A4) follows as its own task.
- (c) corrected: a task rebased onto a later main is refused when trailer-less commits between change write-set paths, or when its distance to the base exceeds max_commits.
- (e) corrected: the check costs up to 2*max_commits-1 extra git reads per evaluation (one diff-tree per visited commit, one cat-file per visited commit except the held ended commit), outside MAX_OBJECT_READS; the base counts as one of the max_commits commits.
- (i) A second or indented "base_commit:" key line anywhere (a block scalar, another section) gives 'bad' and refuses, and a task whose base is not on the first-parent line is refused (R1 11, R2 F10).
- (j) Empty or unmatchable write_set patterns pass the type check and are never hit (R2 F9).
- (k) The walk-end result of the old checked contracts other than TASK-277 to TASK-286, TASK-233 and TASK-026 is not measured (R2 F10).
- (l) Evidence: AC7's first part ran on the scratch clone t287d/c before the contract commit existed; its second part rests on the run of D-10315 C-A. The first part's output is in the session transcript only, and hist_a3d.py's header names hist_a3b.py and it scans the clone's working tree (R1 19). AC9's cite of aieos-checks.yml :453-454 is a comment, and G0 judges only commits outside origin/main (:455). The V0, mutant and suite figures and the AC4 blobs are worker-supplied.
- (m) Test strength: the value-disagreement branch has no test and no mutant; tests that assert only reason 'git' cannot tell the named refusal from a crash; the write_set check is tested for missing and empty only; three new tests have no run that fails (see DEF-0217).

## Notes
Stops and slips of the route, each ruled in the decision named, none changing a committed byte: D-10306, D-10310, D-10311, D-10318, D-10319, D-10321 (form slips of the worker's calls: text before a call, a self-released re-send, cd with relative names; cause named in the last request of the session). The commit 1e9d00f9 of rule 19 B5a names DEF-0077 in its subject with "(raised to Blocks yes)": only DEF-0100 was raised; DEF-0077 got a Log entry and keeps 'Blocks v0.1: no', as D-10254 ruled (checked by the records script before its writes).

## Touch list and B5b
- DEF-0212: done; one dated Log line; Status done.
- DEF-0030, DEF-0055, DEF-0071, DEF-0115, DEF-0117, DEF-0137, DEF-0156, DEF-0190: not done and not this task's defect (the task changes only the walk end); Status unchanged.
- B5b search of docs/Deferred (rule 19 B5b): the contract lists only the touch list by file names, not the B5b search that D-10257 asked for at the draft (a departure, found at the records); the search for the names the task changes or the walk uses, by the pattern of `grep -c -E '_task_commits|_belongs|evaluate_task|_check_walk_end|_walk_anchor|_contract_base' docs/Deferred/DEF-*.md | grep -v ':0$'`, was run as the same per-file count of matching lines by the records script make_records_287.py before its writes and printed in grep's path:count form, output unedited:
```
docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md:1
docs/Deferred/DEF-0055-the-review-findings-and-limits-carried-from-task-027.md:3
docs/Deferred/DEF-0056-the-review-findings-and-limits-carried-from-task-029.md:3
docs/Deferred/DEF-0117-the-conversion-gap-of-the-owner-kept-act-field-for-run-made-contracts.md:1
docs/Deferred/DEF-0149-the-loops-submission-path-cannot-be-completed-after-a-session-that-has-no-shell.md:1
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:2
docs/Deferred/DEF-0212-the-evaluators-walk-ends-at-the-first-commit-without-the-trailer-and-the-cli-path-has-no-g0.md:2
```
- DEF-0056: not related (its condition is the caller that runs record_evaluation and evaluate_task and their event ids; TASK-287 adds a check inside evaluate_task and changes no caller and no event id). DEF-0149: not related (the submission path after a session with no shell). DEF-0152: not related (the caller of the gate maker binds the steps to the task and the commit; the walk is not its condition). DEF-0030, DEF-0055, DEF-0117 and DEF-0212: as in the touch list above.
- New items: DEF-0215 (Blocks v0.1: yes), DEF-0216 (Blocks v0.1: yes), DEF-0217 (Blocks v0.1: no).

## Numbers
- Items opened 3 (DEF-0215, DEF-0216, DEF-0217); closed as done 1 (DEF-0212); dropped 0.
- Open 73 before this commit and 75 after it (counted by the records script make_records_287.py with the pattern of `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`; run again after the commit as a check of the records decision).
- Open with 'Blocks v0.1: yes' 16 before and 17 after (the same list piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes'`: DEF-0212 closes, DEF-0215 and DEF-0216 open).
- Accepted limits of this acceptance 13 ((a) to (m)); batch 22's running total of limits 63 (50 at TASK-286 and 13 here).

## Closing
DEF-0212 is closed as done with the remainder named (DEF-0215): TASK-287 narrows the hole (before it nothing below the ended commit was read at all) but does not close it. The running totals owed stay 35 in all (docs/runs/TASK-286-acceptance.md :70): DEF-0212 was opened under rule 19 B5a after revision 19 and is not one of its planned clean-up items. Batch 22: in progress, 4 of 5 accepted tasks (TASK-284, TASK-285, TASK-286, TASK-287). The next accepted task is the closing step (DEF-0215 and DEF-0216, with the tests of DEF-0217), one function, before DEF-0100 (A4), the fifth real run's planning, DEF-0213 (F1) and DEF-0214 (F3). The owner wrote in this session that the sign-in renewal is done (session transcript a8e50aac :140112); this record does not check it.

## The CI of the task branch (t287k/at_t287_branch/runs.json and check_out_t287.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48918703917,"event":"push","headBranch":"task/TASK-287","headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48918703913,"event":"push","headBranch":"task/TASK-287","headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef","status":"completed","workflowName":"aieos-native"}]
ids: tip b4f3f07e249b9e44178b08d3127d13dfd031ebef contract commit 6426e51ca584bd08877f30747c341d039c9e52d0 contract base 1e9d00f9291e46a80be6adb90a318630fffa35bb contract sha256 285594dcf26f506664e8300bce2e454781ce6be47d25934a6f17664f7f8a4d2c log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t287k/at_t287_branch/log_48918703917.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef"
count 1 (want 1): "headBranch":"task/TASK-287"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-287 contract commit 6426e51ca584bd08877f30747c341d039c9e52d0 base 1e9d00f9291e46a80be6adb90a318630fffa35bb
count 1 (want 1): G0 contract sha256 285594dcf26f506664e8300bce2e454781ce6be47d25934a6f17664f7f8a4d2c
count 1 (want 1): b4f3f07e249b M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): b4f3f07e249b M	tests/integration/test_evaluation_repo.py
count 1 (want 1): b4f3f07e249b M	tests/unit/test_evaluation.py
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
count 1 (want 1): G0 scope: task TASK-287, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 351, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 351, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4855 run, 1 failed, tests from 1e9d00f9291e46a80be6adb90a318630fffa35bb, src from b4f3f07e249b9e44178b08d3127d13dfd031ebef
lines starting FAIL: or ERROR: 1 (want 1)
count 1 (want 1): FAIL: test_the_evaluation_of_task_026 (
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4335 tests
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

## The CI of main after the landing (rec287l/at_main287/runs.json and check_out_main287.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48924605035,"event":"push","headBranch":"main","headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48924604967,"event":"push","headBranch":"main","headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef","status":"completed","workflowName":"aieos-checks"}]
tip b4f3f07e249b9e44178b08d3127d13dfd031ebef prefix b4f3f07e249b
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b4f3f07e249b9e44178b08d3127d13dfd031ebef"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): b4f3f07e249b M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): b4f3f07e249b M	tests/integration/test_evaluation_repo.py
count 1 (want 1): b4f3f07e249b M	tests/unit/test_evaluation.py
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
