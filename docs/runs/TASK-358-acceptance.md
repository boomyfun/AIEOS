# TASK-358: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11707. Not the owner's acceptance. Effect: advisory. Bound to the commit dea53c3bf269058a508dd41bbf5258af4620a37a on the branch task/TASK-358 (three commits on main 569da5944571abfda1b7793176f31d6935ac59d4: 810bef4435142b99b96fb8f67f74e207b57cb641, bbb1f1beb47c4fb22cf401dc78440df2e5beb86b, dea53c3) and to the contract docs/tasks/TASK-358.yaml (SHA-256 888c42fa89bcad31300d4facfd1611696bf3d45a332e5684edcf02a44e73930f, base_commit f36a4df32f395c331607495e211844cf1cd19a90). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; the decision agent review is of the worker's model family and is not independent.

## What the task did
The evaluation now reads the file of each REQ or SPEC id that a contract's traces_to holds, and of each requirement a traced specification names, at policy_ref, and adds their evidence profiles to the risk default. An absent or refused file, a traced ADR id, a path into the intent folder and an id written another way are refused. The last of the three tasks of DEF-0105 point (c).

## Slips and stops of this task
- D-11700 released the first push; the reviews then found that an id written another way was passed over without a word; D-11701 withdrew the release before any step ran, and the second commit mends it.
- D-11702: the command guard refused a scratch trial call with a wrong time limit; nothing ran.
- D-11698 and D-11697 ruled two guard refusals of scratch and reading calls before the first commit.
- Calls of the mend stretch and one of the check calls (MAIN :611970) carried only a Vietnamese sentence as their description, not "Free scratch" or "Reading" (D-11702 (4)).
- A wrong hash in the request of D-11699 (no command used it); the checkpoint text of D-11703 calls D-11702 "work, Full" where it was process and Standard.
- A compaction was noticed late once before D-11699; the reading was then done.
- The count of batch 33 was not made at its end, the acceptance of TASK-357; the draft of this page and D-11707 (h) took TASK-358 for its sixth task. Found while these records were drafted (D-11709).

## The criteria
- AC1: met. test_evaluation_sources TASK358TracedProfiles (a_traced_requirement_adds_its_profile_under_its_id, the_files_are_read_at_the_policy_ref_and_not_at_the_evaluated_commit, a_requirement_without_a_profile_adds_nothing, the_profile_counts_in_derive_inputs); test_intent_files ProfilesOf.
- AC2: met as to each named form. an_absent_or_refused_file_is_refused, a_path_into_the_intent_folder_is_refused, an_id_written_another_way_is_refused, an_absolute_path_into_the_intent_folder_is_refused. The compile of a session's inputs refuses the same through intent_files.read, which is tested; test_base_inputs has no test with an intent path of its own (test strength).
- AC3: met. a_policy_profile_of_a_requirement_named_by_a_specification_counts, an_open_gap_stays_an_open_gap, the_profile_counts_in_derive_inputs.
- AC4: version_of and profiles_of: met (version_of_gives_a_finding_for_a_text_that_is_no_str, the property test). "A contract that traces no id and no intent path is evaluated as before": NOT MET TO THE LETTER, accepted as a named exception (D-11707 (3)): an entry that is no id and is one written another way (other letter case, ".md" at its end, "./" before it, spaces around it, a "#" part), so also a root file named like REQ-1.md, is now refused; an absolute path that holds the state directory followed by "intent" is refused, whichever repository it points to. Neither stands in the contract, which was written before the reviews of the first commit found that such writings passed without a word (D-11701). Both refuse more and never ask for less; no contract under docs/tasks holds such an entry (0 hits in 333, D-11703 (4)). Docstrings: true in src after the third commit but for the wording points of L-E; one sentence of a test stand-in is untrue (R2 2, on DEF-0105).
- AC5: met with two exceptions: test_an_ordinary_path_is_evaluated_as_before is a guard and passes without the change; no test pins that the refused forms come before the files of the ids. Mutants on the third commit's bytes: 31 of 31 killed (scratch p361/mut.txt, SHA-256 f4544ca5556e63d83aeb1f358f4fbdbfe7359f51b9736af03cc34a25fbdc1deb), the 18 of the first commit among them.
- AC6: met. The decision agent read each commit's diff (D-11699, D-11703, D-11705, and all three again at D-11707). 8 paths, all of the write set.
- AC7: met, Evidence below.
- AC8: met, Evidence below.
- AC9: met by the reviews, the findings and the limits below, with the dated line on DEF-0105.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a026978da77f58c96, claude-haiku-5-5. (R2) decision_agent_review, agent-abf1d296fbe9687aa, claude-opus-5-6. Each first line names the three commit ids. The reviews of the earlier commits (D-11699, D-11703) lapsed; their findings are ruled at D-11701, D-11704 and D-11705.

## One state for each finding
- R1 1 and R2 1 (B, the clash with AC4): the named exception above.
- R1 2 (B: no test of an intent path through the compile): true; the refusal is shared code. Test strength, accepted limit.
- R2 2 (U: the stand-in of test_reconcile_values ignores the commit in its folder test): true, test only. Dated line on DEF-0105.
- R1 3 (U: "any other ... a finding" reads wider than the two finding forms): wording; accepted limit.
- R1 4: no defect (the sentence is true). R1 5, 6 and R2 3, 4: wording (broken lines, one ungrammatical clause, the ADR finding not named in the first paragraph). R2 5: the order of refusals is unpinned (AC5). R2 6: the guard (AC5).

## Known limits of the contract
(1) a traced id whose key is absent is compared with no other value: no test of its own. (2) no approval is looked for: no test. (3) a specification-named requirement is no Work Order item: no test. (4) a read_set or write_set reaches an intent file unchecked: no test. (5) evidence types are not checked against the checkers: no test. (6) a path of the form of an id is read as an id; for traces_to another writing is now refused, for a key of intent_versions another writing ("adr-1", "req-1") is taken as a path key and not as an id (intent_files.py :245): an_id_written_another_way_is_refused for the first, no test for the second. (7) only the compile refuses a REQ or SPEC key nothing traces: test_base_inputs for the compile.

## Accepted limits (each "Blocks v0.1: no" unless said; a change of the code lapses the reviews and the branch CI)
- L-A (no accepted limit and not counted: it can give a wrong evaluation, so DEF-0105 carries it, Blocks v0.1: yes; its mend is the next task, D-11707 (5)): the evaluation passes over further writings of an id and some paths into the intent folder: "REQ-1/", "REQ_1", "REQ 1", "REQ-1.", "docs/REQ-1", "/REQ-1", ".//REQ-1", "docs/../REQ-1", "REQ-1, REQ-2", "intent/requirements/REQ-1.md", "../AIEOS/.aieos/intent/x", "~/AIEOS/.aieos/intent/x", "file:///E:/AIEOS/.aieos/intent/x", trailing dots, ".aieos.", "::$DATA", zero-width characters. The compile refuses a missing or ill-formed name, and a file of that very name is an ordinary file. No test.
- L-B: a root file named as an id is refused; an absolute path holding the state folder and "intent" is refused for any repository. Test: an_absolute_path_into_the_intent_folder_is_refused; the root file through REQ-1.md in an_id_written_another_way_is_refused. Blocks v0.1: no: it refuses more. Not fixed inside: it is the behaviour D-11703 (1) accepted; specification 2 states it with the records.
- L-C: the number of files the evaluation reads has no bound of its own. No test. A large list can make a run slow or refuse, never pass. Blocks v0.1: no, for that reason. Not fixed inside: a bound needs its own words in the specification.
- L-D: two docstring points of TASK-357's reviews outside the write set, not done (resume_log_inputs.py, reconcile_values.py). No test. Blocks v0.1: no: words only. Not fixed inside: the contract forbids both files (D-11699 (2)). The sentences of launcher.py :2335 to :2338 and :2350, which say more than their check does (the entry is refused one step later), are no accepted limit: DEF-0105 carries them.
- L-E: wording and test strength: the W points of D-11699 (9) and D-11703 (8), and of the reviews above, with the missing test of an intent path through the compile (R1 2) and without R2 2, which DEF-0105 carries. Blocks v0.1: no: words and test strength only. Not fixed inside: there is no push 2c.

Count of accepted limits of this task: 4 (L-B to L-E).

## The base test failure
One: test_evaluation_sources TASK357TheIdKeys.test_a_traced_id_is_refused_with_or_without_intent_versions; the contract changes that behaviour.

## Size
By machine from main to the evaluated commit (numstat, added and removed): 2 1 base_inputs.py; 2 1 evaluation_policy.py; 70 28 evaluation_sources.py; 90 6 intent_files.py; tests 4 files. Outside tests 4 files, 200 changed lines (limits 8 files, 500 lines; the contract's estimate about 100).

## Evidence
src/aieos_bootstrap/base_inputs.py: SHA-256 12420ecfda0ba175773938cc00e2a2bae4ae9d05cddd4025e38ce096b1710391, 42927 bytes, 907 lines
src/aieos_bootstrap/evaluation_policy.py: SHA-256 e4ec7a4ae16e90c5435f46a153c51c83ae28f0ebc38ff283f5cd3e3a7de80021, 28134 bytes, 475 lines
src/aieos_bootstrap/evaluation_sources.py: SHA-256 7c8727a13a8d6a057d7dfbb9c618c4370964fa62e855beb701c2a9f4319a837e, 26054 bytes, 486 lines
src/aieos_bootstrap/intent_files.py: SHA-256 a3529eba03e873c5a1c738801c7c7ed5452603a43826d95a2b5b1371d1ab81d2, 13455 bytes, 287 lines
tests/property/test_intent_files_properties.py: SHA-256 d30d33644fb07f00b0620ae262484d7e86b5035025810ee70b0a4516b6148d07, 5137 bytes, 111 lines
tests/unit/test_evaluation_sources.py: SHA-256 832892d62c9aec08a6bc2306fc01fe5ef6023c53c355d54b10cc88b121cb5c15, 101939 bytes, 1649 lines
tests/unit/test_intent_files.py: SHA-256 07eacb2c49f0f32c60388cfb60f197898d791002cc3b8f2c536c2262c19c5a9a, 17909 bytes, 326 lines
tests/unit/test_reconcile_values.py: SHA-256 fe721027084b6c1efd1d42d99aff7026815a4956209b08eabcf1aabb5470cebd, 24507 bytes, 458 lines
Added lines from main to the commit: 426.
Rule and lint runs: deterministic_rule: files 375, changed paths 8, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 3, paths 8, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD dea53c3bf269058a508dd41bbf5258af4620a37a
GROUP unit: modules 144, tests 4908, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Mutant run on the third commit's bytes, its last line: "31 no strip after .md | killed by 2: test_each_other_writing_of_an_id, test_read_refuses_another_writing_and_opens_nothing".
Branch CI at the evaluated commit: aieos-checks run 52050289356 and aieos-native run 52050289406, completed; the read by script ended "mismatches: 0". G0 detect named TASK-358; scope commits 3, paths 8, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 8 of 8, lists equal with 44 entries; OPS-002 0 of 8; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 8, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; tests 4908, 333, 258; GOV-003 base tests 5475 run, 1 failed (the one above).

## The measurement (D-11616 number 2)
TASK-358: not measured.

## Open items
- DEF-0105: open (point (c): the third of three tasks built; the other links stay). Dated line below.
- The others of the contract's search: open, not taken, with the reasons of the contract's comment (DEF-0095, DEF-0100, DEF-0256).

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 4 (L-B to L-E). Open items as after TASK-354 (74; not recounted), with 'Blocks v0.1: yes' 7 (not recounted). Batch 34: TASK-358 is the first accepted task (batch 33 ended with TASK-357, its fifth; D-11709); batch 34's running total of limits is 4. Both numbers of master plan revision 24: owed in all 148 against 74 open (the count of batch 33, docs/runs/TASK-357-acceptance.md), so the roadmap orders the tasks.

## Entries to add (master plan revision 24)
DEF-0105 takes one dated line. It counts: the further writings and the ignored commit of the test stand-in are new findings.

## Dated line for DEF-0105 (one line)
- 2026-12-27 (session a8e50aac; TASK-358, docs/runs/TASK-358-acceptance.md; decided by: decision agent (A41, A51), D-11707): point (c), third of three tasks, built: the evaluation adds the evidence profiles of traced requirements and refuses a traced ADR id, a path into the intent folder and an id written another way. Still passed over without a word: further writings of an id and some paths into the intent folder ("REQ-1/", "REQ_1", "intent/requirements/REQ-1.md", a "file:///" path and others of the page); their mend is the next task (D-11707): the evaluation refuses a traces_to entry that is no id and names no file at the evaluated commit. Also: the stand-in of test_reconcile_values ignores the commit in its folder test; launcher.py says more than its check does at :2335 to :2338 and :2350; docstrings of resume_log_inputs.py and reconcile_values.py; no test takes an intent path through the compile. Once TASK-358 has landed, a contract of the self-build may name a REQ or SPEC id in traces_to, in exactly the id form; a path into the intent folder stays barred. Blocks v0.1: yes, as for the item. Status and Scheduled in unchanged.

## The landing
By D-11708: one push of the three commits to main, from 569da5944571abfda1b7793176f31d6935ac59d4 to dea53c3bf269058a508dd41bbf5258af4620a37a, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52052284617 and aieos-native run 52052284642, completed, success; the read by script ended "mismatches: 0" (tests 4908, 333 and 258; three verdict lines pass).
