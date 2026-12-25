# TASK-348: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11581; landed by D-11582; these records D-11584. Not the owner's acceptance. Effect: advisory. Bound to the commit 6477a5e4fd7a514242fca15f1184eaacb6b5abd3 on the branch task/TASK-348 (two commits on main 258d934743067c4b77b32ed183566f81b636b67c) and to the contract docs/tasks/TASK-348.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## The criteria
- AC1: met. evaluation._check_state_paths, called in evaluate_task after the changed paths are read and before the values check, refuses with reason git, one finding per path for the first 20, nothing appended by evaluate_task. The first segment is compared without dots and spaces at its end, in any letter case.
- AC2: met. A longer first segment and the name below another folder are evaluated (tests of test_evaluation.py).
- AC3: met for every claim the claim tool can write: mcp_server.py refuses a session id out of form (:146, :156) with the pattern unfiled_handoffs uses (base_inputs.py :89). Limit L-C below.
- AC4: met. At most 20 sessions and one count line, or between one and 20 "cannot be checked" findings; no raise.
- AC5: met. The launch adds the findings and changes neither result nor reason; with contract_at given and handoff_gaps None nothing is checked; a raising callee gives one finding. Edge: when writer.read_log raises, the check itself is not called and one finding says so (U2 of the decision agent review, below).
- AC6: met. The two pinned docstring phrases are replaced with the docstring; DEF-0101 no longer blocks v0.1 (D-11573).
- AC7: met, by the parts Reviews and Evidence below. The CI of main at the landed commit is read after the landing.

## The items of the contract's search: one state each
- DEF-0105: open (taken in part: link 1 is met for evaluate; the item's other links stay).
- DEF-0095: open (taken in part: the launch names a handoff with no file; the state commit is not automated).
- DEF-0101: open (taken in part: the docstring sentences; the other requirements stay).
- DEF-0030, DEF-0055, DEF-0056, DEF-0065, DEF-0071, DEF-0100, DEF-0115, DEF-0131, DEF-0137, DEF-0155, DEF-0190, DEF-0213, DEF-0233, DEF-0237, DEF-0256, DEF-0269: open (not taken, with the reasons of D-11575).

## The write-set finding (D-11575 (4), D-11577 (4))
evaluate_task compares none of a task's own paths with the write set (scratch run repro_ws2.py: the same answer with and without a path outside it, and no finding names the path). The contract's comment says that this check is named for its own item. No item is opened (D-11577 (4)): a wrong acceptance is not shown, the governor always asks for gate G0 and counts only CI records for gates, so such a change is not accepted without a passing G0 scope record of the CI. A second comparison in the evaluation would be a second guard. DEF-0077's reason of 2026-12-12 gets a dated Log entry with these records.

## Reviews
First commit 6d17fc52c9f050ee73011899a21a4d1cf442a12d (their first lines name it): decision agent (claude-opus-5-6, agent-a6f3d5f608c01a3db, same lineage as the worker) and other model (claude-haiku-5-5, agent-a6f726dc8062f135a). Their findings led to the second commit (D-11578, D-11579).
Second commit, the evaluated commit (both first lines name 6477a5e4fd7a514242fca15f1184eaacb6b5abd3): decision agent (claude-opus-5-6, agent-a55912063cec76e91, same lineage, not independent) and other model (claude-haiku-5-5, agent-a7b1792d8cd3e7582; every assistant message of its transcript is claude-haiku-5-5; claude-opus-5-6 stands there only in the request's tool list, which declares an advisor tool, and in the metadata field advisorModel; no call or result of that tool was found).
- No class B from the decision agent review. Its U1: the contract's KNOWN LIMITS (4) is untrue of `aieos evaluate` (below, L-A). Its U2: "is called once after a grant in form" does not hold when writer.read_log raises, the check is then not called and one finding says it raised (accepted: result, reason and the count of the finding are as contracted). W3 to W8.
- Other model, B1: a claim whose session id is out of form is skipped silently. DISSENT kept: the review classes it B. D-11581 (3) accepts it as limit L-C and rules that AC3 is met. U2: the docstring of unfiled_handoffs speaks of a session part out of form, true for a file name and not for a claim. U3: specification 7 section 7 still says no check reads the write-set rule (owed after the landing). W4.

## Accepted limits (each "Blocks v0.1: no")
Why no mend inside the task: D-11579 ruling (7) ends the polishing; a change of the code lapses both reviews.
- L-A. The contract's KNOWN LIMITS (4) is true of evaluate_task and not of `aieos evaluate`: the command appends the ci_fetch, CI, review and manifest records (evaluate_command.py :392) before it calls evaluate_task (:394). The task keeps its state. The command's own docstring says that a refusal in step 7 or 8 may leave records with no decision (:62). The place that refuses before any append, evaluation_sources.py, is outside the write set.
- L-B. An interrupt (BaseException) during the handoff check leaves launch_outside before its session end; contract_at has the same place at the base.
- L-C. A claim with a session id out of form is skipped without a finding. The claim tool is the only code that writes a claim with a handoffs/ reference (mcp_server.py :337) and refuses such an id before that (:156). The base skips such a claim in _handoff_rank too. The docstring of unfiled_handoffs says "a session part out of form" and means file names only.
- L-D. A tree name with a backslash is one longer first segment and is evaluated (AC2); what git for Windows does on checkout of such a name is not measured. Stream names, short names and look-alike characters are not compared.
- L-E. A session that abnormally ended writes no file, so the finding comes back at every later launch until a file is committed; the whole docs tree is listed, so one link or one name with a space there gives "cannot be checked" at every launch.
- L-F. AC3 does not hold for a session while another session's file is in both folders or out of form: the answer then says the handoffs cannot be checked.
- L-G. capture_submit compares the first segment without stripping dots and spaces; evaluation is stricter.
- L-H. Test strength: the first 20 is checked by count only for state paths; the unchanged result and reason are shown for a launch that ends "done" only; a grant out of form is not shown to skip the check; no test asserts the removed sentences are gone.
- L-I. Wording: the sentence about the declared tier and the root in launcher's limits; "They are the union" in evaluation's step 5; a test docstring names only the log case. From the review of the first commit: a line break inside "the project-state directory" in launcher's docstring; launcher's root limits now point to launch_outside and no longer say there that a point stays open; _launch_strs drops an answer that is no list and texts that are no strings, so a callee that returns None gives no finding.

## The replayed records
The log's four decision.acceptance records name TASK-233 (ad7eb871), TASK-332 (3fef66d3) and TASK-333 twice (f544d1da). Each task's own commit changes only files under docs/Deferred/ (`git log --name-only`), so the new refusal does not change their replay.
```
C ad7eb871f3ccdcae5e3d02431a37472f714e41ed | AIEOS-Task: TASK-233

docs/Deferred/DEF-0058-the-review-findings-and-limits-carried-from-task-031.md
C 3fef66d36c774ec7dc5d9945f375144c0346b5f3 | AIEOS-Task: TASK-332

docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md
docs/Deferred/DEF-0058-the-review-findings-and-limits-carried-from-task-031.md
C f544d1daef9591b70b435ad887cb727f7ec04ede | AIEOS-Task: TASK-333

docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md
docs/Deferred/DEF-0058-the-review-findings-and-limits-carried-from-task-031.md
```

## Evidence
By machine at the evaluated commit: src/aieos_bootstrap/base_inputs.py SHA-256 57c503962f74586dad1cf1d10ea0cb79f07bf2b161ea86274152662b40b56b7e, 42634 bytes, 907 lines, numstat from main 35 2; src/aieos_bootstrap/evaluation.py SHA-256 57ec208585cc54740231e3222af6a3304a099603e7ac2c1d1f0eb7618ff3516d, 62494 bytes, 996 lines, numstat from main 14 1; src/aieos_bootstrap/launcher.py SHA-256 53aeeca6617a65cabe884f73cdf43c90e959c2701a5c5d09b7666d44cc36a547, 168725 bytes, 2625 lines, numstat from main 24 8; tests/unit/test_base_inputs.py SHA-256 384c995d6c17c90a58c86dd3ae38841150ebdf44e9627f5b1a41fc7cbd9c3d53, 49193 bytes, 898 lines, numstat from main 31 0; tests/unit/test_cli_launch.py SHA-256 7fb0bb902044b183bf2a02d30bdefa32860a67cff9306eaefda2122cd5ac4e80, 99931 bytes, 1653 lines, numstat from main 39 6; tests/unit/test_evaluation.py SHA-256 a8d937516325dd460fe8e9d8ae528e5ddbe0fe66f7317296d5f1722ab4856b2f, 79736 bytes, 1337 lines, numstat from main 30 0; tests/unit/test_launcher.py SHA-256 dc48125a3d1de93b8b79d7b410e4ec8dcdc3b5ae291eb5c6bd8a7ce15743cc6b, 101710 bytes, 1717 lines, numstat from main 1 1; tests/unit/test_launcher_gone.py SHA-256 54a3a91b98fd268ed4416409aa3b627d39f3e52a527ba7272b9676dfa3d01307, 33093 bytes, 567 lines, numstat from main 1 1. Added lines: 175, of which with a byte outside printable ASCII (CR and tab among them): 0. Changed lines outside tests: 84.
Rule steps over both commits: deterministic_rule 363 files, 8 changed paths, 0 findings; OPS-003 363 files, 0 findings (p200r579/rules348m.txt). Lint: BANDIT-EXIT 0, PYFLAKES-EXIT 0 (p200r579/ana348m.txt).
Suite, one module per run, in a clone of the commit (p78t340/suite_d348_out.txt): unit 4776, integration 322, property 253; FAILING lines 0; SUITE-GATE-348M WRITER 0.
Branch CI (task/TASK-348): aieos-checks and aieos-native completed, success, in the shape written before the push (p200r579/expect_ci348m.md); p201ci348/check_out.txt: mismatches 0. Ran 4776, 322 and 253 tests; G0 scope commits 2, paths 8, failures 0; conformance base run outcome pass; GOV-003 base tests 5344 run, 3 failed (the three expected tests); replay line equal to main's run.

## The landing
By D-11582: one push of the two commits to main (258d934743067c4b77b32ed183566f81b636b67c to 6477a5e4fd7a514242fca15f1184eaacb6b5abd3), no force, after a secret and e-mail scan of each commit and a dry run, then a guarded fast-forward of the local main. No launched session was running (a process count of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51859060766 and aieos-native run 51859060768: both succeed, mismatches 0 (decided by: decision agent (A41, A51), D-11582; read before these records). Ran 4776 unit, 322 integration and 253 property tests; deterministic_rule: files 363, changed paths 0, findings 0; OPS-003: files 363, findings 0; five lines 'No issues identified.'; conformance base run outcome pass on base 258d934743067c4b77b32ed183566f81b636b67c; G0 scope and the GOV-003 base tests printed 'no task', as expected; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path).

## Entries added to existing items (master plan revision 24, D-11583)
Counting from batch 32 on: only an entry that records a new finding.
- TASK-347's records, DEF-0101 (D-11573 (2), it no longer blocks v0.1): counts. The status ruling alone would not, but the entry also records that two docstring sentences of launcher.py were out of date, and a search of docs found that in no earlier item or acceptance page; in doubt an entry counts (D-11584 (2)).
- TASK-347's records, DEF-0117 (done): does not count, a closing line.
- TASK-348's records, DEF-0105: does not count, progress.
- TASK-348's records, DEF-0095: does not count, progress.
- TASK-348's records, DEF-0101: does not count, progress.
- TASK-348's records, DEF-0077: counts, it records that the evaluation compares no write set, which no item and no acceptance page recorded before.
So far in batch 32: 6 entries, 2 that count and 4 that do not.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items 74 (74 before); with 'Blocks v0.1: yes' 7 (7 before). Accepted limits 9 (L-A to L-I); batch 32's running total of limits is 23. Owed in all 131, unchanged; open items 74, so both numbers of revision 24 stand at 131 owed against 74 open and the roadmap orders the tasks. Batch 32: second accepted task.
