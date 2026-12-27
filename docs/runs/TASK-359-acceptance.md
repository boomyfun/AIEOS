# TASK-359: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11716. Not the owner's acceptance. Effect: advisory. Bound to the commit 224d5504671de3d6a057e25ddf7770f8fe237211 on the branch task/TASK-359 (two commits on main ff2901910e8f71825964452b81aa8fc4afa6bd99: 091b929f56f4c58c7b2cf8c430d25c418c5b6a21 and 224d550) and to the contract docs/tasks/TASK-359.yaml (SHA-256 860e331f90a2f1add1cd15f4b526b2edd09d5a5ace23c9eeb7250052b873f2c1, base_commit e583573443f838470d9371752b1d225cd96c2d16). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; the decision agent review is of the worker's model family and is not independent.

## What the task did
An evaluation now refuses, with the reason intent, a task whose traces_to holds an entry that is a text, is no id, and names no file that is read at the evaluated commit. The entry is cut at its first "#". Nothing is added to the provenance. This is the general mend of DEF-0105 point (c) that TASK-358 left open (its limit L-A).

## Slips and stops of this task
- A compaction fell between the first reading check and the steps W1b, MK and MAKE of D-11714; the second check caught it before TAKE and the reading was done (D-11715 (2): no slip).
- The first trial of the kit of the second commit stopped in scratch ("the numstat"); the kit was corrected. Nothing outside scratch. Before the first commit, a scratch run of its kit stopped on a text of the old brief, and a check command failed on the locale; both were corrected in scratch (D-11712 (1)).
- No refusal and no permission prompt.

## The criteria
- AC1: met. test_evaluation_sources TASK359NamedEntries: an_entry_that_names_no_file_is_refused (missing file, folder, pattern, REQ_1, REQ-1/, file:///, ~/, absolute drive path, a name with a space, an empty part before "#"), an_entry_that_names_no_file_is_refused_with_intent_versions_too, a_file_that_stands_at_the_policy_ref_only_is_refused.
- AC2: met. a_file_of_the_evaluated_commit_is_accepted_and_adds_no_provenance (with and without "#"; a file at the evaluated commit only; provenance length, sources and changed paths as without the entry); test_the_provenance wants exactly six entries. This test must pass without the change and does: it proves that nothing changed for a good entry (D-11712 (4)).
- AC3: met. Existing tests changed only as the EXISTING TESTS line says (test_evaluation_sources.py) and the stand-in of test_reconcile_values.py; the second commit adds tests, one assertion to a test of the first commit and one comment. The docstring of evaluation_sources.py was read against the code.
- AC4: met. test_a_traced_path_into_the_intent_folder_is_refused (test_base_inputs) is killed by the mutant that removes the compile's refusal (57 tests, 1 failure); the module of test_reconcile_values passes in the suite.
- AC5: met as read by D-11712 (4). The tests of a refusal fail without the change (mutant "refusal dropped": 3 failures). Guards that also pass without the new check, each with the mutant that kills it: the accept test (the "#" part left on, a provenance entry added, read at policy_ref); the policy-ref bytes-and-size test (the refusal of the read at policy_ref dropped, 5 failures); the non-text test (the type guard dropped, 1 failure). Mutants of the first commit: refusal dropped 3 failures; read at policy_ref 24 failures and 9 errors; "#" left on 2; provenance entry added 3; compile refusal removed 1. Mutants of the second commit: policy-ref refusal dropped 5 failures; type guard dropped 1; names before forms 4; names after ids 1.
- AC6: met. The decision agent read both diffs (D-11712, D-11714). Four paths, all of the write set.
- AC7: met, Evidence below.
- AC8: met, Evidence below; the expected shape was written before each push.
- AC9: met by the reviews, the findings and the limits below, with the dated line on DEF-0105.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a1cc36497b9bc32d7, claude-haiku-5-5 (every assistant record). (R2) decision_agent_review, agent-aaf522b94b54741f8, claude-opus-5-6 (every assistant record). Each first line names both commit ids. The reviews of the first commit (agent-ae909e47ea2382595, agent-aa7cd20bbbc1e7e0a) lapsed with the second commit; their findings are ruled at D-11713 and D-11714.

## One state for each finding of the reviews of the evaluated commit
- R1 F3 (B: a recorded decision whose contract holds an entry that is not read would now replay as refused): true as a description, named by the contract (limit 5, the measurement); no recorded decision holds such an entry today; the INV-010 step of CI shows failed: 0. Accepted, named under limit (5).
- R2 1 (U: limit (3) of the contract is too wide): true. The three refusals of form run before the new check, so a writing of an id that they catch (a committed REQ-1.md) is refused, not read as a file. Specification 2 section 10a says it rightly. The code is stricter than the sentence. The contract is not edited; corrected here and in the dated line.
- R1 F1 (U: limit (2) is incomplete): true. The reader also refuses a name with a double quote or a backslash, a ".", ".." or empty segment, a control character, and a submodule. Corrected here and in the dated line. R1 says the same of specification 2 :306; true but for the submodule, which :306 names; corrected with the records (revision 48).
- R1 F2 (U: limit missing, cat-file honours refs/replace): true; inherited from the reader (base_files.py, its module docstring), not of this change. Named as limit (7) below and carried by DEF-0105, because it could give a wrong pass (D-11716 (5)).
- R1 F4 (W): the entry is read as written, while the intent-folder rule of intent_files strips spaces and turns backslashes; accepted limit.
- R1 F5 and R2 2 (W: the non-text test asserts only that the loader passes the entry on; the refusal of the next step is not tested here): accepted limit; no test in these modules of this task.
- R1 F6 (W: a guard test checks one field), R2 3 (W: two new tests also pass without the check and do not say so), R2 4 (W: the order test uses only the ADR form), R2 5 (W: the assertion on the keys compares no values), R2 6 (W: two helper docstrings do not say that the task commit holds docs/a.md): accepted limits.

## Findings of the reviews of the first commit
W1 is in limit (2), W2 is limit (6), W3, W4 and W5 are in the "Also" line, and R1 2 is in limits (2) and (6). U1 (two cases of an old test no longer reach the read at policy_ref): mended by a new test. W6 (order unpinned) and W7 (type guard untested): mended by new tests. W8 (a provenance entry without a path key would pass the accept test alone): stands; covered by test_the_provenance. W9 (guard): D-11712 (4). W10 (the else branch of the stand-in is not reached): stands. W11 and R1 1 (specification 2 section 10a still says "Not built"): with the records. R1 3 (a test list did not say which file is committed): mended by a comment. R1 4: limit (5). R1 5 to 11: no finding to act on.

## Known limits of the contract
(1) A task that removes or renames a file it traces is refused. Test: an_entry_that_names_no_file_is_refused (a missing file); no test of a rename.
(2) A file whose path has a space, a character outside ASCII, a control character or a tab, a double quote or a backslash, or a ".", ".." or empty segment; a file that is not UTF-8 text, a symbolic link, a submodule or over the reader's size limits: cannot be traced. Test: a space (an_entry_that_names_no_file_is_refused); the reader's refusals in test_base_files; no test of the others through this check.
(3) Corrected: a committed file of a name the reader takes is read as a file only where none of the three refusals of form catches the entry (for example a committed REQ_1). No test of a committed file named like an id writing.
(4) The check is of existence; the bytes are bound only by intent_versions. No test.
(5) A contract with a part in parentheses after a path (TASK-132 to TASK-134) would be refused if evaluated again, and a recorded decision whose contract holds such an entry would replay as refused; none exists today. No test.
(6) A committed file whose own name holds "#" cannot be traced; where a file of the shorter name exists, that one is read. No test (D-11712 (6)).
(7) The new check asks git cat-file, which honours refs/replace, as the reader does. No test.
Also: the part after "#" is not checked; an entry written N times is read N times (W4 of the first review; no test); the detail is cut at 200 characters and may lose the finding (no test).

## Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the reviews and the branch CI)
- L-A: limits (1) to (6) and the "Also" line above. Blocks v0.1: no: (1), (2) and (5) only refuse more; (3), (4) and the unchecked part after "#" are the scope the contract sets, a check that a file exists; in (6) the entry is cut at "#" as the compile cuts it; the rest costs time or the end of a message. None lets an entry pass that, cut at its first "#", names no file of the commit. Not fixed inside: each needs its own words in the specification or is outside the write set. Limit (7) is no accepted limit and is not counted: DEF-0105 carries it (D-11716 (5)).
- L-B: test strength and wording: R1 F4 to F6, R2 2 to 6, W8, W9, W10. Blocks v0.1: no: words and test strength only. Not fixed inside: there is no push 2c.
Count of accepted limits of this task: 2 (L-A, L-B).

## The base test failures
30, all in tests/unit/test_evaluation_sources.py (failures and errors), a file the contract names: the base's fixtures trace docs/a.md, which their task commits do not hold, so the new check refuses; one case is the changed ordinary-path test.

## Size
By machine from main to the evaluated commit (numstat, added and removed): 16 7 evaluation_sources.py; 7 0 test_base_inputs.py; 72 6 test_evaluation_sources.py; 2 1 test_reconcile_values.py. Outside tests 1 file, 23 changed lines (limits 8 files, 500 lines; the contract's estimate about 15; the excess is docstring text, D-11712 (5)).

## Evidence
src/aieos_bootstrap/evaluation_sources.py: SHA-256 0bd0bae349bc58a5c9a2be54aafa49dd2af309a06deb6d47ae9af1cd35ddd421, 26801 bytes, 495 lines
tests/unit/test_base_inputs.py: SHA-256 2d5dadfcdb1fce552c50241f8bbf58f3962ef078c775ab76092dd97c2f0c24d2, 51691 bytes, 934 lines
tests/unit/test_evaluation_sources.py: SHA-256 80a586b689e629425639826e7cd5675d1602a206b86f0850650035704a57dbbd, 105951 bytes, 1715 lines
tests/unit/test_reconcile_values.py: SHA-256 2aefbf0e229daede728fe49a07c2a1d667d3ce4b474dd0b5141774d6dd54cddb, 24556 bytes, 459 lines
Added lines from main to the commit: 97. The commit scans found 0 added lines with a secret pattern, e-mail address or a byte outside printable ASCII (72 and 25 added lines scanned).
Rule and lint runs: deterministic_rule: files 375, changed paths 4, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 2, paths 4, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 224d5504671de3d6a057e25ddf7770f8fe237211
GROUP unit: modules 144, tests 4916, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52061807505 and aieos-native run 52061807581, completed; the read by script ended "mismatches: 0". G0 detect named TASK-359; scope commits 2, paths 4, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 4 of 4, lists equal with 44 entries; OPS-002 0 of 4; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 4, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; tests 4916, 333, 258; GOV-003 base tests 5499 run, 30 failed (below).

## The measurement (D-11616 number 2)
TASK-359: not measured.

## Open items
- DEF-0105: open (the general mend of point (c) built; the other links stay). Dated line below.
- The others of the contract's search: not open, or not related.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 2 (L-A, L-B). Open items as after TASK-354 (74; not recounted), with 'Blocks v0.1: yes' 7 (not recounted). Batch 34: TASK-359 is the second accepted task after TASK-358; batch running total of limits 6 (4 of TASK-358, 2 of this task). Both numbers of master plan revision 24: owed in all 148 against 74 open (the count of batch 33, docs/runs/TASK-357-acceptance.md; not recounted), so the roadmap orders the tasks.

## Entries to add (master plan revision 24)
DEF-0105 takes one dated line. It counts: the refs/replace condition of this check is a new finding.

## Dated line for DEF-0105 (one line)
- 2026-12-27 (session a8e50aac; TASK-359, docs/runs/TASK-359-acceptance.md; decided by: decision agent (A41, A51), D-11716): the general mend of point (c) is built: an evaluation refuses a traces_to entry that is no id and names no file that is read at the evaluated commit, so the writings named in the line of TASK-358 are no longer passed over without a word (unless a file of that very name is committed), and the compile test and the test stand-in named there are done. Two sentences of the TASK-359 contract are corrected: a writing of an id that the three refusals of form catch is refused and not read as a file of that name; a name with a double quote or backslash, a ".", ".." or empty segment, a control character or a submodule cannot be traced either. Still carried: launcher.py says more than its check does at :2335 to :2338 and :2350; docstrings of resume_log_inputs.py and reconcile_values.py. Added (nobody ran it): the reader of files honours refs/replace (base_files.py, its module docstring), so a tree replaced in the local repository could make this check accept a file that the commit does not hold, as (L1) of DEF-0248 says of the landing check. If not fixed: a task that names no file of its commit could be evaluated. Due with, and resolved by, the next task that changes base_files.py or gitread.py. Blocks v0.1: no for this point, since it needs somebody to change the local repository by hand; yes, as before, for the item. Status and Scheduled in unchanged.

## The landing
By D-11717: one push of the two commits to main, from ff2901910e8f71825964452b81aa8fc4afa6bd99 to 224d5504671de3d6a057e25ddf7770f8fe237211, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52063623657 and aieos-native run 52063623664, completed, success; the read by script ended "mismatches: 0" (tests 4916, 333 and 258; three verdict lines pass).
