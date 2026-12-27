# TASK-360: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11725. Not the owner's acceptance. Effect: advisory. Bound to the commit 1fb1bde0ddb4a59f923ef95952971b9fa072467c on the branch task/TASK-360 (one commit on main 166764093b98605a5908c3e75d74191fe8c5f9d1) and to the contract docs/tasks/TASK-360.yaml (SHA-256 00c1c70807605ecc235c1f1fa6ca5c18ffd384c97cf6e9bcea88028b86dcc325, base_commit 1f82e28f5838298f67a843226f13e8656656fa11). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; the decision agent review is of the worker's model family and is not independent.

## What the task did
The contract that `aieos import` writes now holds read_set paths [] in place of "**", so the Work Order's inputs of an imported task no longer grow with the repository past their bounds through the read set. The docstrings of import_task, run_task and _run_trace_ok and the finding text of _run_trace_findings say what the code does. No check, refusal or accepted input of `aieos run` or `aieos import` changes ("no refusal changes" means which inputs are refused and why, not the finding's text).

## Slips and stops of this task
- A trial of the push check of the contract stopped in scratch because a compaction had no reading step; the reading was done and the trial passed (D-11721). In the same chain 7 unpinned scratch outputs of my own were deleted to be made again, which scratch work does not cover; accepted as disclosed (D-11722).
- A changed copy of a script was made with sed and run in the same call, against section 5 of the sheet; scratch only; accepted as disclosed (D-11722).
- The first form of the AC1 test compared the test's own text and left the "**" mutant alive; it now reads the written contract (request of D-11722).
- D-11722 was MODIFY: one new docstring sentence was untrue; corrected before the commit, and a second sentence with it.
- After the push release a compaction was caught by the reading check before the decision was recorded; the reading was done (no slip by section 6 of the sheet).
- No refusal and no permission prompt.

## The criteria
- AC1: met. test_cli_import test_the_text_is_the_template (the whole text) and test_the_inputs_choose_no_file_outside_the_write_set (the written contract; base_inputs._files with a stubbed listing; 0, 1 and 2 write files exist). The compiler itself is not run by the second test.
- AC2: met. test_cli_run test_a_traced_entry_that_is_also_a_write_path; the read-set test names the kind of each case.
- AC3: met. The property test reads each written contract through base_inputs' reader and through task_contract.parse_contract (result "read", no finding, task, write set).
- AC4: met. Four tests in test_resume_check R14NarrowedReadSet (a read file; a write path; neither; "**"). All four also pass without the change, since resume_check.py is not changed: they pin what is there (D-11722 (4)).
- AC5: met. Mutants of the request of D-11722, each killed by its named test: "**" put back (test_the_inputs_choose_no_file_...); traced files dropped from the read set (test_the_read_set_is_the_traced_files_in_order_for_both_kinds); the old finding text (test_the_trace_argument_refusals). They ran on the bytes before the two docstring corrections; the tests and the code are unchanged since.
- AC6: met. The decision agent read the diff whole (D-11722, D-11723). Five paths, all of the write set.
- AC7: met, Evidence below.
- AC8: met, Evidence below; the expected shape was written before the push.
- AC9: met by the reviews, the findings and the limits below, with the dated line on DEF-0105.

## Reviews of the evaluated commit
(R1) other_model_review, agent-ab23c58802cd24027, claude-haiku-5-5 (every assistant record). (R2) decision_agent_review, agent-a5064a3781ed68815, claude-opus-5-6 (every assistant record). Each first line names the commit. Later commits that change only wording or tests: 0.

## One state for each finding (D-11724 and its addendum, agent-a6035c885fad77d81 :265)
- R2 U1 (U: limit (2) says an imported task's Resume Check takes "the recorded reads"): true. KNOWN LIMIT (2) was wrong. The true text: for an imported task, check 3 compares a change on main only with the declared read set and the derived paths. The template declares none. A change of any other file does not fire check 3, a file that a session read and a record holds included. Check 2 still stops on a change that meets the write set. The production reader gives observed_read_set as null by rule (resume_log_inputs.py), which DEF-0100 carries. TASK-208's AC7 (3) makes the same claim for `aieos run` in other words ("no session was observed to read"). The push went by a named exception to the stop rule (D-11724 (2)).
- R2 U2 and R1 2 (U: limit (1)): true. Corrected: the files layer of the Work Order holds only the write set's files that exist, and any derived ones. There is no component. The last handoff file and the applicable constitution blocks are carried too.
- R1 1 (B, low: the contract says no refusal changes and also names the new finding text): classed W; the sentence above says what "no refusal changes" means.
- R2 W1 (W: every article's scope in the self-build is prose and counts as applicable, so check 6 does not loosen here today): true; stated here.
- R2 W2 (W: a contract already written by `aieos import` keeps "**", the writer being create-only): accepted limit; no test.
- R2 W3 and R1 3 (W: the AC1 input test does not run the compiler): accepted limit.
- R2 W4 (W: a class docstring says "here one file" while its fourth test uses "**"): accepted limit.
- R2 W5 (W: a bare assert in a test helper): accepted limit.
- R1 4 (W: no test of check 3 or check 6 on a task made by `aieos import` itself): accepted limit; no test.
- R1 5 (W: "in the form of a trace" is brief): left; the docstring holds the rules.
- R1 6 (W: the contract cites specification lines past the file's end): not borne out; the contract holds no such citation (no "441" in it).
- R2, outside the change: the module docstring of launcher.py still says that the contract `aieos import` writes "is not yet read by launch or approve"; TASK-107 built the reading half (DEF-0105, the line of 2026-10-31). Older than this task; on the dated line.

## Known limits of the contract, as corrected
(1) The files layer of an imported task's Work Order holds only the write set's files that exist and any derived ones; it holds no component. Test: the new AC1 test (existing write files only); no test of components.
(2) For an imported task check 3 compares a change on main only with the declared read set (empty) and the derived paths; recorded reads do not reach it. Check 6 and the Work Order's articles no longer take an article whose structured scope lies outside the write set and the derived paths, unless the contract lists it. Test: R14 (check 6); check 3 by an entry is covered by the existing check 3 tests; no test of check 3 or of the Work Order's articles for an imported task.
(3) No test launches an imported task on a repository past the compiler's bound. No test.

## Accepted limits (each "Blocks v0.1: no")
- L-A: limits (1) to (3) above and R2 W2. Blocks v0.1: no: (1) and (3) loosen no check; (2) for check 3 loses a notice, not a stop (a path entry is non-breaking), and the missing source of reads is carried by DEF-0100; (2) for check 6 changes no result today, because the production reader gives every article's scope as text, which always applies (R2 W1), and with a structured scope the check takes an article by the declared sets, as it is made to; W2 leaves an old contract as it was. Not fixed inside: each needs files outside the write set or its own design.
- L-B: test strength and wording: R2 W3 to W5, R1 4 and 5. Blocks v0.1: no: words and test strength only.
Count of accepted limits of this task: 2 (L-A, L-B).

## The base test failures
5, the five that the contract's EXISTING TESTS line names: test_cli_import test_the_done_path, test_the_log_passes_check_log, test_the_text_is_the_template, test_the_append_refusals; test_cli_run test_the_trace_argument_refusals. They compare the old template, its hash or the old text.

## Size
Numstat, added and removed: 12 9 launcher.py; 8 2 test_run_read_set_properties.py; 17 2 test_cli_import.py; 15 3 test_cli_run.py; 26 0 test_resume_check.py. Outside tests 1 file, 21 changed lines (limits 8 files, 500 lines; the contract's estimate about 15; the excess is docstring text, D-11722 (6)).

## Evidence
src/aieos_bootstrap/launcher.py: SHA-256 e81a5164815ec20dba24fcedb0a24755b40f7866f8a2ece323ed9d6d42754870, 170970 bytes, 2655 lines
tests/property/test_run_read_set_properties.py: SHA-256 9f17d3bc851a0c48618b0577e8eb3055cb62e54ec06ded73254e1b228ae07ba5, 3243 bytes, 73 lines
tests/unit/test_cli_import.py: SHA-256 b6b9b736fb58c7317247c12ed8452abd970bc7f31159584294d8e8266ef1b7b5, 36009 bytes, 687 lines
tests/unit/test_cli_run.py: SHA-256 855ae6584aecc1f8e91c3e1fa65590ad902372195f2634aa534864bac91917fe, 104053 bytes, 1734 lines
tests/unit/test_resume_check.py: SHA-256 c432221b46ecba7140fefbca9b64ff4c539bb2a99af919501fbc30b9455ebbb1, 54116 bytes, 872 lines
The commit scan: 78 added lines, the message and the names: 0 hits.
Rule and lint runs: deterministic_rule: files 375, changed paths 5, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 1, paths 5, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 1fb1bde0ddb4a59f923ef95952971b9fa072467c
GROUP unit: modules 144, tests 4922, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52070174260 and aieos-native run 52070174174, completed, success; the read by script ended "mismatches: 0" (66 of 66 checks), and five replay test lines end "ok". G0 detect named TASK-360; scope commits 1, paths 5, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 5 of 5, lists equal with 44 entries; OPS-002 0 of 5; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 5, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; tests 4922, 333, 258; GOV-003 base tests 5507 run, 5 failed (above).

## The measurement (D-11616 number 2; section 8 of the sheet, D-11719 (4))
TASK-360: not measured by the script (it needs the records commit). By hand, from commit times and decision numbers: contract commit 2026-12-27T13:01:07+07:00; decisions of the task D-11720 to D-11725 (6), the landing to come. Accepted tasks before it, by p377 ms4.py: TASK-358 2.55 h and 13 rounds, TASK-359 1.49 h and 8 rounds. The bar: 10.5 rounds and 3.2 h per task. The ruling of section 8 waits for the records commit of this task (D-11725 (6)).

## Open items
- DEF-0105: open (points (1) and (2) of the entry of 2026-12-23 done; the other links stay). Dated line below.
- The others of the contract's search: as the contract states them.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 2 (L-A, L-B). Open items not recounted. Batch 34: TASK-360 is the third accepted task after TASK-358; batch running total of limits 8 (6 before, 2 of this task). The batch has three accepted tasks, so no count is due. Both numbers of master plan revision 24: owed in all 148 against 74 open (the count of batch 33, docs/runs/TASK-357-acceptance.md; not recounted), so the roadmap orders the tasks.

## Entries to add (master plan revision 24)
DEF-0105 takes one dated line. No new item. It counts: it corrects a stated limit of two contracts, and in doubt an entry counts.

## Dated line for DEF-0105 (one line)
- 2026-12-27 (session a8e50aac; TASK-360, docs/runs/TASK-360-acceptance.md; decided by: decision agent (A41, A51), D-11725): `aieos import` now writes read_set paths [] in place of "**", and the launcher.py sentences above _run_trace_ok are corrected; test_resume_check holds check 6 with a narrowed read set. KNOWN LIMIT (2) of the TASK-360 contract was wrong where it says "the recorded reads": for a task with no declared read set, check 3 compares a change on main only with the derived paths, because the reader gives no observed reads (DEF-0100); TASK-208's AC7 (3) makes the same claim in other words. Still carried: a contract already written by `aieos import` keeps "**"; the module docstring of launcher.py still says that such a contract is not yet read by launch or approve, though TASK-107 built that reading; docstrings of resume_log_inputs.py and reconcile_values.py. Status and Scheduled in unchanged.

## The landing
By D-11726: one push of the one commit to main, from 166764093b98605a5908c3e75d74191fe8c5f9d1 to 1fb1bde0ddb4a59f923ef95952971b9fa072467c, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52071810239 and aieos-native run 52071810273, completed, success; the read by script ended "mismatches: 0" (72 of 72 checks; tests 4922, 333 and 258; three verdict lines pass), five replay test lines end "ok", and the pinned Resume Check line holds RC-11 PASS.
