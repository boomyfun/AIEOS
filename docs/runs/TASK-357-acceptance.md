# TASK-357: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11691. Not the owner's acceptance. Effect: advisory. Bound to the commit 448904b10761a516cae3aa68ba019c152871c49d on the branch task/TASK-357 (two commits on main 0904f6bfdd7ba3d0b54ce4d9b410c72aafd128a4: 235232b6108a873b46c0497d167a51403845caf9, 448904b) and to the contract docs/tasks/TASK-357.yaml (SHA-256 a3d0aed740f17468ce24bed7128f2193e10a707c713091083134692951a94cfd, base_commit 7cc2533cf945c39861e976031c2f63beb16af5af). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; the decision agent review is of the worker's model family and is not independent.

## What the task did
An intent_versions key that is an id (REQ, SPEC, ADR) is now read as the version in the file it names, by the Resume Check, the reconciliation and the evaluation; a specification also needs each requirement it names. A contract whose traces_to holds an id is refused by the evaluation, and aieos run's trace refuses the three id forms. Specification 2 section 10a, second of three tasks: a requirement's profile is not built.

## Slips and stops of this task
- D-11687 approved the first commit and missed that a specification key was accepted when a requirement it names was missing or refused; a review found it, D-11688 held the push, the second commit mends it.
- The compaction reading was skipped more than once in earlier steps; it was done each time it was found.
- The last compaction check before D-11690 was written ran before TAKE, not directly before the request (D-11690 (2)).
- A compaction came during the CI wait; the first check after it printed nothing and the reading followed; no write outside scratch ran between.
- Scratch slips without effect on the repository (wrong line citations, fixed before the commit; a first mutant runner).
- The request of D-11690 said that before the push there was no notice of SU, R1 or R2; the hand-back of R2 had come before the push. No effect: it reports no B and no U (D-11691 (2)).
- Status texts after D-11687, D-11688 and D-11689 ended turns without their paragraphs for the owner; those three were sent with the paragraph of D-11690 in one reply during the CI wait (D-11692 (3)).

## The criteria
- AC1 (Resume Check): met. test_resume_log_inputs: test_an_id_key_gives_the_version_of_its_file_or_null, test_a_refused_id_file_fails_closed, test_a_specification_key_needs_the_requirements_it_names.
- AC2 (reconciliation): met. test_reconcile_values: test_an_id_key_gets_the_version_of_its_file_and_the_others_are_uncovered, test_a_specification_key_needs_the_requirements_it_names (the latter through stale_trigger._intent_failures).
- AC3 (evaluation): met. test_evaluation_sources, class TASK357TheIdKeys, six tests.
- AC4 (trace): met. test_cli_run test_the_trace_argument_refusals.
- AC5 (version_of, state directory, docstrings): met with one point. test_intent_files VersionOf and VersionOfASpecification, the property test. version_of raises for a text argument that is no str (every caller passes str); its docstring speaks of an ident that is no id.
- AC6 (tests fail without the change; mutants): met. With the tip's tests on the base's src all 16 new tests fail and the changed trace test fails; on 235232b6's src the tests of the second commit fail. 13 mutants of the first commit run again on the tip: each killed. 9 mutants of the second commit: each killed.
- AC7 (diff; write set; ADJUST ONLY): met as read with the contract's "NEW TESTS stand in the test files of the write set": the three ADJUST ONLY modules took the new tests of the change besides the import pins and the trace refusals. 11 paths, all of the write set. The decision agent read each commit's diff (D-11687, D-11689, D-11691).
- AC8 (scope and suite by machine): met, Evidence below.
- AC9 (CI): met, Evidence below.
- AC10 (reviews and limits): met by the two sections below, with the dated lines on DEF-0105 and DEF-0100.

## Reviews of the evaluated commit
(R1) other_model_review, agent-ac041cd0b408abc4e, claude-haiku-5-5. (R2) decision_agent_review, agent-ad433d6f6a5ce4d36, claude-opus-5-6. Each first line names both commit ids. R1 8 findings (B 1, 2, 3; U 4; W 5 to 8); R2 no B, no U, W1 to W7.

## One state for each finding
- R1 1 (B: a named requirement that is missing refuses the inputs or the start instead of counting as absent): no defect. Ordered by D-11688 (M2): the specification is there and breaks a rule; specification 2 :309 lists "the file is missing" among the refusals, and its REPLAN case is for the id whose version is asked (D-11691 (5)).
- R1 2 (B) with R2 W1 and W2 (limit (4) of the contract is not complete): true; fails closed. Named as limits below (L-A).
- R1 3 (B if ADJUST ONLY governs): see AC7; no defect (D-11691 (7)).
- R1 4 (U) with R2 W5 (version_of raises for a non-str text): true; no caller passes one. A dated line on DEF-0105.
- R1 5, 6, R2 W4 (docstring wording: the over-size case of an id's file, the requirements named only in a later bullet, "a version other than the contract's" after the requirements): accepted limits.
- R1 7 (a test docstring cites D-11688, which is not in the contract's authority line): wording; accepted.
- R1 8 (base_inputs.py :589 reads "SPEC-1#x" as a path): before this task, outside the write set, the trace refuses "#"; in the known limits of TASK-356.
- R2 W3 (a folder at an id's place gives null at the Resume Check and a refusal at the reconciliation): true; neither passes. Accepted limit.
- R2 W6 (the reconciliation tests' reader ignores the commit): test strength. Accepted limit.
- R2 W7 (version_of takes read_text; contract comment line 5 writes two arguments): accepted by name (D-11688 (M1)).

## Known limits of the contract
(1) a traced id is refused at evaluation: test_a_traced_id_is_refused_with_or_without_intent_versions. (2) no approval is looked for: no test. (3) a REQ or SPEC key that nothing traces gets its version: for the evaluation test_an_id_key_alone_reads_no_matrix (its contract traces docs/a.md only and its key REQ-1 gets its version); the id-key tests of the Resume Check and of the reconciliation give the version for a key of intent_versions, and these two readers do not look at traces_to for a key. (4) a refused id file refuses the start: test_reconcile_values (both tests above). (5) a root file named as an id is read as an id: no test. (6) a path-named intent file is unchecked: no test. (7) no id key while the matrix cannot be read: test_an_unreadable_matrix_leaves_intent_current_empty runs path keys only: no test with an id key. (8) specification 7 names only the ADR form: documentation, no test.

## Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the reviews and the branch CI)
- L-A: limit (4) of the contract is not complete: a specification whose named requirement is missing or refused also refuses the start, the file to mend may be one that no contract names, and the same refusal refuses the recording of a main run (main_run.py :109 runs the same trigger; R1 2, R2 W1 and W2, O6). Test: the reconciliation test above for the start; no test for main_run. Blocks v0.1: no: every case refuses. Not fixed inside: the contract is on main, and the refusal is the one D-11688 ordered.
- L-B: a folder at the place of an id's file gives null at the Resume Check (REPLAN) and refuses the start at the reconciliation (R2 W3, O8). No test. Blocks v0.1: no: neither passes. Not fixed inside: path keys have always behaved so, and the third task changes the same readers.
- L-C: the number of requirements one specification names is bounded only by the file size. No test. Blocks v0.1: no: a large list can make a check slow or refuse, never pass. Not fixed inside: a bound needs its own words in the specification.
- L-D: an id key compares the version text only, not the bytes: a file whose body changes under an unchanged version is current for all three readers (H3, O7; D-11688 (5)). No test. Blocks v0.1: no: specification 2 section 10a says so. Not fixed inside: it is the specified behaviour.
- L-E: wording and test strength: the docstring points of R1 5 and 6 and R2 W4, the test docstring of R1 7, the reconciliation tests' reader that ignores the commit (R2 W6), H4 and H5. Blocks v0.1: no: words and test strength only. Not fixed inside: no push 2b (D-11691 (9)); the third task changes the same files and takes these points by default.

Count of accepted limits of this task: 5 (L-A to L-E).

## Other points ruled
- H2: a requirement that only a traced specification names, with no intent_versions key, has its file checked but its version compared by no reader. Specification 2 :306 asks no key. Not only a limit: a dated line on DEF-0105 for the third task's contract to rule on. No test.
- version_of takes a third argument, read_text (accepted by name, D-11688 (M1)).
- O3: specification 2 :303 still says the read for the Resume Check and the evaluation is not built; it goes with the records after the landing.

## Open items
- DEF-0105: open (point (c): second of three tasks). Dated line below.
- DEF-0100: open (taken in part: its sentence on intent_current). Dated line below.
- The others of the contract's search: open, not taken, with the reasons of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed): 58 21 evaluation_sources.py; 31 3 intent_files.py; 14 12 launcher.py; 31 7 reconcile_values.py; 24 9 resume_log_inputs.py; tests 6 files. Outside tests 5 files, 210 changed lines (limits 8 files, 500 lines; the contract's estimate about 130, accepted by name in D-11689 (5)).

## Evidence
By machine at the evaluated commit:
src/aieos_bootstrap/evaluation_sources.py: SHA-256 ba0fd87429aa4b2f15485efc49fb3ac4555e212defca61f1bc76db5de38a07bf, 23174 bytes, 444 lines
src/aieos_bootstrap/intent_files.py: SHA-256 4f7ee16251aee1de92d3a50c7d50d69e4d449b79050b65513f993ecea04b96af, 9069 bytes, 203 lines
src/aieos_bootstrap/launcher.py: SHA-256 13162fea6bb8595357bfc2e00321bca76ffa6dc4db62992a1051c53647489d75, 170480 bytes, 2652 lines
src/aieos_bootstrap/reconcile_values.py: SHA-256 0527b336981d9f7a97b75358126ce35e1dfdff1ba3bf75b0cb3c0f9eeca81106, 12219 bytes, 260 lines
src/aieos_bootstrap/resume_log_inputs.py: SHA-256 76363d35ca27be4d48ec9305eb1f6da03962242860b016fdebd404fafd37dbed, 13533 bytes, 263 lines
tests/property/test_intent_files_properties.py: SHA-256 f3e0897a93c0080791f4a8e391bc7d49f9e13200081894a73eefbb6059037f44, 4397 bytes, 98 lines
tests/unit/test_cli_run.py: SHA-256 f4cc8c75a21f1df157299591fa2c5c79ba6481b82bf718e2b5582e1e70f034de, 103142 bytes, 1722 lines
tests/unit/test_evaluation_sources.py: SHA-256 96391dc9a1a905ff5535781b33e7b54f52bec2b754fd72542fce0e25c058b576, 94917 bytes, 1527 lines
tests/unit/test_intent_files.py: SHA-256 3afabd9c54a5bfa683066eeb54c97786eb4e650cddc6606ccc126021f6661691, 11405 bytes, 215 lines
tests/unit/test_reconcile_values.py: SHA-256 cd0cf1a095074a0dfd40e529e48246c9d6d5686ffa177628178b45f59cd918e1, 24028 bytes, 452 lines
tests/unit/test_resume_log_inputs.py: SHA-256 b322d655ceaf36252b16659cb4d285ea81031f6591b5a6bfd5bee401666e4e4b, 32175 bytes, 600 lines
Added lines from main to the commit: 369; with a CR or a tab 0; non-ASCII 0. Secret, address and e-mail scan of both commits: 0 hits.
Rule and lint runs: deterministic_rule: files 375, changed paths 11, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 2, paths 11, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 448904b10761a516cae3aa68ba019c152871c49d
GROUP unit: modules 144, tests 4885, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 54, tests 257, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52032576009 and aieos-native run 52032576043, completed; the read by script ended "mismatches: 0". G0 detect named TASK-357; scope commits 2, paths 11, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 11 of 11, lists equal with 44 entries; OPS-002 0 of 11; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 11, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; tests 4885, 333, 257.
GOV-003 base tests: 5459 run, 3 failed, each an import pin of an ADJUST ONLY file that the change needs (test_evaluation_sources AC7TheModule.test_the_imports_are_a_subset, test_reconcile_values V8Purity.test_the_imports_and_names, test_resume_log_inputs TASK088AC8Modules.test_the_import_sets): evaluation_sources, reconcile_values and resume_log_inputs now import intent_files.
property_test: tests/property/test_intent_files_properties.py exercises the change and passes.

## The measurement (D-11616 number 2)
TASK-357: not measured.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 5 (L-A to L-E). Open items as after TASK-354 (74; not recounted), with 'Blocks v0.1: yes' 7 (not recounted). Batch 33: TASK-357 is the fifth accepted task; the batch's running total of limits is 23. Both numbers of master plan revision 24: owed in all 138 against 74 open (not recounted), so the roadmap orders the tasks.

## Entries to add (master plan revision 24)
DEF-0105 and DEF-0100 take dated lines. The line of DEF-0105 counts, because H2 is a new finding; the line of DEF-0100 does not, because it only states what this task changed.

## Dated line for DEF-0105 (one line)
- 2026-12-27 (session a8e50aac; TASK-357, docs/runs/TASK-357-acceptance.md; decided by: decision agent (A41, A51), D-11691): point (c), second of three tasks, built: the Resume Check, the reconciliation and the evaluation read the id keys of intent_versions, and the trace refuses the three id forms (the launcher.py sentences named in the line of TASK-356 are mended). Remaining for the third task: the requirement's profile; to rule on: a requirement that only a traced specification names and that has no intent_versions key is compared by no reader; version_of raises for a text that is no str (no caller passes one); specification 7 section 3 names only the ADR form among the refused trace entries; the dimension form and the path-named intent files as in the line of TASK-356; the text of stale_trigger.py does not name a refused id file as a cause of a refused start; the wording and test points of the reviews that the page of TASK-357 leaves to the third task. No contract of the self-build names a REQ or SPEC id in traces_to until then. Blocks v0.1: yes, as for the item. Status and Scheduled in unchanged.

## Dated line for DEF-0100 (one line)
- 2026-12-27 (session a8e50aac; TASK-357; decided by: decision agent (A41, A51), D-11691): the sentence of this item on intent_current (a file path and the SHA-256 of the file) holds for path keys only; for an id key it is the version in the file the id names (resume_log_inputs.py). The points stay for specification 3's next revision. Status unchanged.

## The landing
By D-11692: one push of the two commits to main, from 0904f6bfdd7ba3d0b54ce4d9b410c72aafd128a4 to 448904b10761a516cae3aa68ba019c152871c49d, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52034595336 and aieos-native run 52034595320, completed, success; the read by script ended "mismatches: 0" (tests 4885, 333 and 257; three verdict lines pass).

## The count of batch 33 (master plan section 6 point (6) (c) with revision 24; decided by: decision agent (A41, A51), D-11709)
Appended late. TASK-357 is the fifth accepted task of batch 33, so the batch ended at its acceptance; the count was not made then, and TASK-358 was accepted before it was found. The section "Running totals" above leaves it out.
Command: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py` (SHA-256 15df8555e436abf4fe6015649278465ab959f3107c202d5a37177459dbef9080), read-only, at main dea53c3bf269058a508dd41bbf5258af4620a37a. The lines of batch 33:

```
batch 33 (ended): tasks TASK-352 TASK-353 TASK-354 TASK-356 TASK-357
  start cb68b691f4a6 end 1b99c9e9eb33
  count at start 74; count at end 89 (open 74 + entries 15 + dropped 0); rise 15; rise without entries 0
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; docs/runs/TASK-352-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; specification 4 revision 9, specification 7 revision 40 and docs/ope
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; specification 2 revision 42, specification 4 revision 10 and specifi
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; docs/runs/TASK-353-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-27 (session a8e50aac; docs/runs/TASK-354-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-27 (session a8e50aac; decided by: decision agent (A41, A51), D-11671): the specification s
    entry: DEF-0095-the: - 2026-12-27 (session a8e50aac; decided by: decision agent (A41, A51), D-11672): the automated state
    entry: DEF-0100-the: - 2026-12-27 (session a8e50aac; TASK-357; decided by: decision agent (A41, A51), D-11691): the sente
    entry: DEF-0105-the: - 2026-12-27 (session a8e50aac; decided by: decision agent (A41, A51), D-11671, D-11672 and D-11673)
    entry: DEF-0105-the: - 2026-12-27 (session a8e50aac; TASK-356, docs/runs/TASK-356-acceptance.md; decided by: decision age
    entry: DEF-0105-the: - 2026-12-27 (session a8e50aac; TASK-357, docs/runs/TASK-357-acceptance.md; decided by: decision age
    entry: DEF-0256-fou: - 2026-12-27 (session a8e50aac; TASK-356, docs/runs/TASK-356-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-26 (session a8e50aac; TASK-353, docs/runs/TASK-353-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-27 (session a8e50aac; TASK-354, docs/runs/TASK-354-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-27 (session a8e50aac; decided by: decision agent (A41, A51), D-11671): corrected in specif
```

By revision 24 an entry counts only if it records a new finding, and in doubt it counts. Of the 15 entries 10 count: DEF-0030 five (the pages of TASK-352, TASK-353 and TASK-354, and the two of D-11643 and D-11645), DEF-0105 two (the pages of TASK-356 and TASK-357), DEF-0265 three (TASK-353, TASK-354, and D-11671, in doubt). 5 do not count: DEF-0030 of D-11671 (texts revised), DEF-0095 of D-11672 (a ruling), DEF-0100 of TASK-357 and DEF-0256 of TASK-356 (progress), DEF-0105 of D-11671 to D-11673 (the design).
So the rise is 10 (open 74 at both ends, dropped 0). It is due; its deferral is not used. No item was closed as done in the batch, so the totals of docs/runs/TASK-351-acceptance.md stand and this rise is added: owed in all 148 against 74 open. The roadmap orders the tasks (revision 24).
