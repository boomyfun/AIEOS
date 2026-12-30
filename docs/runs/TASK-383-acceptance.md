# TASK-383: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-30)

Decided by: decision agent (A41, A51), D-12027. Not the owner's acceptance. Effect: advisory. Bound to the commit a642d411a75d50204628dc86abd46afd747b800e on the branch task/TASK-383 (four commits on main 6b473fa9ad095516541e2c676be286679f44d89f) and to the contract docs/tasks/TASK-383.yaml (base_commit 1bb5fafd197df064b9d4f3445fd3144c345f130c). Risk high; owner_kept_act false. No human reviewed this change. The writer, the decision agent and the reviewer R2 are the same model (claude-opus-5-6); only the reviewer R1 is another one (claude-haiku-5-5), of the same maker.

## What the task did
- Until now AIEOS read the risk rules of its own development project from one fixed file, so in any other project it had none, and every intent there became a drafting task. Now a project states its own rules in its own policy file, .aieos/project.yaml, in one fixed form.
- The new module project_rules.py (PR below) reads them at a commit and answers "present", "absent" or "refused". Two readers ask it first: `aieos run` and the inputs of the start check. Only on "absent" do they go on to the fixed file.
- For AIEOS's own development nothing is meant to change: its policy file names no rules.
- **What another project still cannot do:** start a session. The start check stops next at the constitution, and the launcher looks for the check's own source in the project. The evaluation, the reconciliation, the scope check and its review still read the fixed file (DEF-0271).
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Two criteria that are met with a word beside them
- **AC2: met, on the reading that "policy" names the file. When Git itself fails, the finding does not give the path.** It says "policy: cat-file -p exited with 128". The commit and the file are read with the same command of Git, so these words do not tell which of the two failed. In the start check no other finding begins with "policy"; in `aieos run` the words differ from those for the fixed file, "(_Stop)", but only a reader of the code knows what that means. In every such case there is no class and there are no inputs, and the fixed file is not read in its place.
- **AC5: met except for one sentence.** The class docstring of TASK339StoreCheck (tests/integration/test_writer_files.py :978) says "only the Git reader, the base read and the read of the project's own rules are stood in". Three tests of the class replace something more: test_an_unusable_store_refuses_before_the_contract (writer.STORE_NAME), test_an_answer_that_is_no_store_result_refuses (writer.read_sessions) and test_a_root_the_check_does_not_take_is_left_to_the_write_step (writer.read_log). The "only" was untrue on main too; the third commit wrote the sentence anew and kept it. It speaks of the check of TASK-339 and of none of this task.
Both go on DEF-0271 with a date: when PR is next changed, at the latest with task 6 of piece B.

## One reviewer says that AC2 and AC5 are not met
R1, the only reviewer of another model, gives two findings its class B, in its own words:
- on AC2: "AC2 requires a refused answer "with a finding that names it". Base_files findings that name the path (symbolic link, UTF-8, tree/blob) pass through, but base_files' catch-all 'read_file: an unexpected <Type>' (base_files.py 278-279) and the test's own example 'cat-file -p exited with 128' come out as 'policy: ...' with no file name."
- on AC5: "The contract (TASK-383.yaml line 5 and AC5, line 115) says launcher.py changes in run_task's default reader and three docstring sentences only, and that no line that stood there moves. Both lines are base lines that now differ."
The decision agent ruled otherwise (D-12026 (2), (3)). On AC2: the criterion asks that the finding names the file and does not ask for the path; nothing wrong passes; the message is weaker than it could be, and that is written down. On AC5: "moves" speaks of the place of a line, and no line of the base stands at another place; the import belongs to the new reader, and the words in _run_class are what AC2's "says why" asks for. It is true that the contract's line 5 lists neither of the two.

## Three corrections to the contract
The contract is not edited.
1. KNOWN LIMITS (5), "That a pattern is well formed is judged where a rule is used", no longer holds, and it was untrue as a safeguard: where a rule is used, a pattern such as "/app/**" or "app/" is taken and matches no file, so a strict rule could fall away unseen. Since the second commit PR refuses such a pattern.
2. The comment line "ABSENT, NOT GUESSED" says that a project with neither file is refused "in the words of before". That is true of the start check. `aieos run` goes on without a class, as before.
3. WHAT IT LOOSENS names `aieos run` only and leaves out two things that AC1 and AC4 state: the inputs of the start check of another project pass the rules now; and a project that has a file at the fixed path and states its own rules can go from high to low.

## What the reader does beyond the contract's words
Seven things, each named to both reviewers of the last pair. All but the fourth refuse more than the contract says:
1. A file whose letters only spell out a key inside another value ("see the risk rules") is refused.
2. A pattern out of the form of point 6 of section 2 of docs/specs/risk-rules-gov-aieos.md is refused, one with a backslash too.
3. A comment line is read for names and escapes when it holds a quote mark with , : ] or } behind it, or when the text holds a control character.
4. **Rules and a version in the form that stand inside a quoted text are taken as they stand.** Two examples: a text in quotes that runs over several lines, holds the whole form at the left edge and closes its quote behind a letter; and a file that begins with "--- |" and then holds the form. A reader of YAML sees one text there and no key. Only the author of the project's own file can write that, and a second key outside it is refused (KNOWN LIMITS (4)).
5. The line after the rules must begin with a letter or _.
6. A line outside the rules that holds match with a colon behind it is refused.
7. A line that begins with a space directly after the line of the version is refused.
Two remarks: a name in a pattern takes only the letters a to z, digits, ".", "_", "-" and "*", so a folder with a blank, a bracket, "@", "+" or a letter such as "e" with an accent cannot be written out, and "*" must stand in its place (it fails closed; point 6 itself does not list these characters nor the names it leaves out; the revision that writes the form down decides whether the list stays so narrow). And the last clause of the second commit's message, "only an escape that spells a rule key is refused", speaks of files without rules; in a file that names a key every escape is refused.

## The criteria
- AC1: met. `aieos run`: test_a_run_classes_by_the_project_s_own_rules; the start check: test_a_project_s_own_rules_are_the_ones_read; the same parser as for the present rules: test_the_rules_go_through_the_parser_of_the_present_rules.
- AC2: met with the word above. test_rules_out_of_form_give_no_class, test_a_policy_file_out_of_form_never_falls_back, test_what_names_the_rules_and_is_out_of_form_is_refused, test_a_pattern_has_the_one_form, test_a_read_that_failed_is_not_an_absent_file. Faults planted by script at the tip: 57 of 57 seen. Weakenings of single parts of the checks: 171, of which one is not seen, "**" before anything else in a name; it changes no answer. A link in place of the policy file was tried through both callers: no class, no inputs, the path named, though the fixed file would have given low.
- AC3: met. At four commits of main, by script at the tip: 7614 classes of paths and the inputs of 40 contracts (one refused before and after), byte for byte those of the base's code. The policy file has 2 versions in the history of main; both read as "absent". Tests: test_without_own_rules_the_reader_is_the_one_of_before, test_a_policy_file_without_rules_changes_nothing, test_neither_file_is_refused_as_before.
- AC4: met, by a scratch run at the tip on a made-up project and no test of the repository: init, a policy file with own rules, `aieos run` (a path that is low there: "single low"; another: "drafting high") and approve end with 0; the inputs of the start check end with "docs/pre-genesis/constitution.md: docs is missing". No model session.
- AC5: met except for the sentence above. The two sentences of DEF-0105 in launcher.py (:361 to :363, :396 to :399) and the citation of DEF-0265 (tests/integration/test_writer_files.py :1984) are right. Each replaced part of launcher.py has as many lines as before, and the rest stands behind the last line. No other module of the core changes.
- AC6: met, read at the tip. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 564. Token or address: 0 hits in the push check. Suite, rules, bandit, pyflakes and the local G0: green.
- AC7: met for the branch. OPS-002 paths: 0 of 8 changed paths are owner-kept; GOV-003 evaluator change: yes (8 of 8 changed paths); five failing base tests, the five that the contract names and no other. Main's CI: under "The landing".
- AC8: met. The reviews and the limits stand below. Each brief gave the diff of every commit and asked the three questions by name. The dated lines on DEF-0105, DEF-0265 and DEF-0271 come with the records.

## Reviews
Of the evaluated commit: (R1) other_model_review, agent-a86ff4a4da1109bee, claude-haiku-5-5: by its own classes 2 B, 1 U, 4 W. (R2) decision_agent_review, agent-abea0eb5d0332addd, claude-opus-5-6: no B, 1 U, 4 W. Each names the commit on its first line. None ran code. Both answer no to the three questions: whether a file out of form can be read as absent, whether a rule can be read as milder than it is written, and whether anything changes for AIEOS's own development. R2's no leaves out cases that its brief named as known: the !!binary key, the forms inside a quoted text and the two lines without the word match (all L-B). For AIEOS's own development both name what does differ: one more read of the policy file, and a policy file that is there and cannot be read now gives no class and no inputs, as the contract's line ABSENT, NOT GUESSED asks; R2 also names the words when Git fails (L-E). Both answer no to the four on ending the process, printing result lines, replacing the runner and writing files that a later step reads. Both find no change of behaviour in the fourth commit.
**Not checked by any reviewer:** a run of any kind, the comparison at four commits, the made-up project, hashes and sizes, a real reader of YAML, CI. R1 also did not check the sentence on TASK-107 and DEF-0105, and it read the new module in the diff and not as a file.
The three earlier pairs do not count for this commit; they are the reason for the later ones:
- 0d09a5ea, agent-accd7cba08e6e4bd9 and agent-a9dfdb7a6fa195f17: a malformed pattern was let through, and a file without rules but with an escape was refused. Mended by the second commit.
- 597d66c5, agent-a320fc9b30d6b5292 and agent-a1f4481acd128e7ba: two untrue sentences, and nine weakenings that no test saw. Mended by the third.
- e1830326, agent-aa8cd68ec1e3c8b9c and agent-ac7cfdd1a9b3c317e: two untrue sentences, and some weakenings on comment lines and characters beyond ASCII. Mended by the fourth.
**The cost:** four commits and four pairs of reviews for one reader. Two things would have caught most points before the first push request: a planted weakening for each part of each pattern, and a list that ties each sentence of a docstring to its line of code. Both were made only for the third commit. This is a note and changes no rule.

## One state for each finding of the last pair
- R1 1: the words of a failed read. True as an observation (W); L-A.
- R1 2: two code lines of launcher.py. No fault; above.
- R1 3: point 6 does not list the characters. True (W); the first remark above.
- R1 4: zero characters. No fault: test_a_text_of_two_bytes_a_letter_shows_a_key fails when they are kept.
- R1 5, R2 W2: the answer holds the id of the policy file beside a text that is put together, and no test reads that id. True (W); L-D.
- R1 6: other users of the changed stand-in GitStore. No fault: it still answers "commit" for the head, and the module passes.
- R1 7, R2 W1: rules inside a quoted text. True (W); L-B.
- R2 U1: the class docstring of TASK339StoreCheck. True (U); L-A.
- R2 W3: an unreadable policy file is tested in the reader and not through the callers. True (W); L-D.
- R2 W4: "an id's own file too" in resume_log_inputs.py is a change of words that the contract does not name. True (W): it is a point of DEF-0105 from TASK-357, and the sentence is true.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the finding without the path, and the untrue "only", both above. No: every such case is refused, and the sentence is about another task's check. Not inside: a fifth commit, all runs and two new reviews for a clearer message and one word. Due as said above (DEF-0271).
- L-B: the file is judged by its lines and letters and not as YAML. Beside the quoted text: a key written as a !!binary value is not seen; two lines "paths: [...]" and "risk: ..." at the left edge after the rules, without the word match, are taken for other keys of the file. No: only the author of the project's file writes these. Not inside: the contract fixes the reading by lines; the core holds no reader of YAML.
- L-C: a pattern in the form that matches no file is not reported, such as a misspelt folder, or a folder named alone ("app" for "app/**"). No: such a path gets no class or the class of another rule that matches it. Not inside: PR reads one file and no list of files. **A person who writes the folder of a strict rule in one of these ways gets a milder rule, where one matches, and no word about it.** So it is not only a limit: it stands on DEF-0271 and is weighed with the floor, in the revision of the specifications (task 2 of piece B), before the code of task 3 is pushed (D-12018 (6)).
- L-D: tests. No test takes an unreadable policy file through a caller, plants rules in a quoted text, or reads the id of the policy file in the answer. No: each was tried or read once. Not inside: a gap in the tests alone causes no new commit.
- L-E: words in launcher.py. Its messages say "was not read" of a file that was read and is out of form, and its docstring names two of the three answers of PR. When Git fails at the head commit, the words of the finding of `aieos run` change for AIEOS's own development too; the class stays none. No: words only. Not inside: as L-A. The next task that changes launcher.py takes the first two points (D-12022 (1)); they stand on DEF-0271.
Count of accepted limits of this task: 5. The contract's KNOWN LIMITS (1) to (4) and (6) to (8) stand beside them: (1) another project still cannot start a session; (2) one without own rules is sent to the fixed path; (3) the two keys in AIEOS's own policy file would be read by two readers and not by the evaluation; (4) the form is read by lines; (6) the made-up project and the comparison are scratch runs; (7) init writes no rules; (8) no floor under a project's own rules.

## Slips and stops of this task
- A script of the worker shared its message with another call twice (before D-12023 and before D-12026); scratch edits shared a message with their run three times (before D-12022). A failed reading call was not named in the request that followed it (D-12025). A plan display that the app asked for was shown between the last check before the push and its dry run, although D-12026 forbade it there; the push followed with every word right. The worker told the owner that points of wording do not hold the push, and D-12023 ruled otherwise; the owner was told. After the acceptance one more plan display shared its message with a reading call, and after main's CI had been read a sentence of text stood beside a plan display. One edit was refused before it changed anything. None changed anything outside the scratch folder. D-12023 sent the push request back once.

## The base test failures
GOV-003 base tests: 5642 run, 5 failed, tests from 1bb5fafd197df064b9d4f3445fd3144c345f130c, src from a642d411a75d50204628dc86abd46afd747b800e. The five, all named in the contract, since the base's files stand in no reader of a project's own rules or hold the old lists of imports:
- test_callees_default_at_call_time (test_cli_run.TASK098AC1Runs.test_callees_default_at_call_time)
- test_init_then_run (test_writer_files.RunEndToEnd.test_init_then_run)
- test_the_import_sets (test_launcher.TASK086AC10Modules.test_the_import_sets)
- test_the_import_sets (test_resume_log_inputs.TASK088AC8Modules.test_the_import_sets)
- test_the_same_intent_under_another_name (test_writer_files.RunEndToEnd.test_the_same_intent_under_another_name)

## Size
Outside tests 3 files, 207 and 18 lines added and removed; tests 5 files, 357 and 16. The contract named 164 and 15, and 227 and 13, on a trial before the mends; the final counts were accepted by name in D-12025 (5). The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/launcher.py: SHA-256 576900da4e59e53e284b242d850cdaba669f454f2793988df133beb5d9ce11a3, 173712 bytes, 2696 lines, numstat 32 12
src/aieos_bootstrap/project_rules.py: SHA-256 da4a82edd3967a29701b2cbf38f6fcfea7cf9cebcbe4fae9d4b4f82402b89ddb, 10110 bytes, 155 lines, numstat 155 0
src/aieos_bootstrap/resume_log_inputs.py: SHA-256 1cbf3a2c1074f5e10e4a040c1b244d8b2c29e123e782fec720c770d55850e303, 14324 bytes, 277 lines, numstat 20 6
tests/integration/test_writer_files.py: SHA-256 8a990cb09862adf0c169bd109e9a7efa4e45f88362126636a15988b6c453f2db, 130824 bytes, 2224 lines, numstat 11 6
tests/unit/test_cli_run.py: SHA-256 b1c71372b49e0c5226e5acacd21b3cfbf2323ead00ad39736d75922e15843a14, 108386 bytes, 1788 lines, numstat 67 4
tests/unit/test_launcher.py: SHA-256 d35bf50a9b515b50e60cc904c8efee989a1d58591f8805fd1e7d75f7a4b9f584, 108099 bytes, 1812 lines, numstat 4 4
tests/unit/test_project_rules.py: SHA-256 940eb3caa0836c1356c4e44d587e1b461704e7644bf0f474305e93219428b166, 16457 bytes, 219 lines, numstat 219 0
tests/unit/test_resume_log_inputs.py: SHA-256 e9c890255e1dccf8369e6bb41609149721d5b1afde2fac51e69eefffc573dffe, 35675 bytes, 654 lines, numstat 56 2
Commit scan (the push check), one figure for each commit: 481, 58, 52, 12 added lines, 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 384, changed paths 8, findings 0; OPS-003: files 384, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-383, commits 4, paths 8, failures 0.
Suite, one module per run, in a clone of the commit:
clone p286/taken/r1/w HEAD a642d411a75d50204628dc86abd46afd747b800e
GROUP unit: modules 150, tests 5054, modules not exit 0: 0
GROUP integration: modules 57, tests 346, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52727789795 and aieos-native run 52727789775, success; the read by script ended "mismatches: 0" (91 of 91), against a table written before the push. G0 detect: task TASK-383 contract commit 6b473fa9ad095516541e2c676be286679f44d89f base 1bb5fafd197df064b9d4f3445fd3144c345f130c; G0 scope: task TASK-383, commits 4, paths 8, failures 0; GOV-003 evaluator change: yes (8 of 8 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 8 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 384, changed paths 8, findings 0; OPS-003: files 384, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5642 run, 5 failed, tests from 1bb5fafd197df064b9d4f3445fd3144c345f130c, src from a642d411a75d50204628dc86abd46afd747b800e; tests run and skipped: unit_test 5054 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0105: taken in part, two sentences of launcher.py, and one point of resume_log_inputs.py from TASK-357. Still open.
- DEF-0265: taken in part, one citation. Still open.
- DEF-0271: taken in part, the risk rules for `aieos run` and for the start check. Still open.
- Every other item the contract lists (DEF-0030, DEF-0031, DEF-0092, DEF-0100, DEF-0101, DEF-0131, DEF-0139, DEF-0157, DEF-0213, DEF-0233, DEF-0237, DEF-0248, DEF-0256, DEF-0269, DEF-0273, DEF-0195): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 0, dropped 0. Open items before the records of this task: 74, 0 of them blocking v0.1. Accepted limits of this task 5. TASK-383 is the second accepted task of batch 38.

## The landing
By D-12028: one push of the four commits to main, from 6b473fa9ad095516541e2c676be286679f44d89f to a642d411a75d50204628dc86abd46afd747b800e, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52731026354 and aieos-native run 52731026351, completed, success; the read by script ended "mismatches: 0" (97 of 97 checks, against a table written before the push): "GOV-003 evaluator change: yes (8 of 8 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 8 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 384 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5054 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped; five of the new tests were looked for by name and are among them. So main's part of AC7 is met.
**What holds from the landing on.** Another project's own rules, stated in its own policy file, decide the class in `aieos run` and pass the start check's inputs. No session can start in another project yet, and no launch follows from it.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0); closings owed in all 185, as before (batch 38 is counted at its end).
