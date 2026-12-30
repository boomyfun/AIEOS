# TASK-384: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-30)

Decided by: decision agent (A41, A51), D-12042. Not the owner's acceptance. Effect: advisory. Bound to the commit 36cf4203a0665ac0b1241808c32aca78dd888dcf on the branch task/TASK-384 (three commits on main b48b5ebc7a073815dcb0f518e183ca1c9652cc09) and to the contract docs/tasks/TASK-384.yaml (base_commit 080994b781e1666e76816ced1db2155865fdcde8). Risk high; owner_kept_act false. No human reviewed this change. The writer, the decision agent and the reviewer R2 are the same model (claude-opus-5-6); only the reviewer R1 is another one (claude-haiku-5-5), of the same maker.

## What the task did
- Until now a project's own risk rules could call any file "low", the class that needs the least proof, and a rule with a misspelt folder fell away without a word.
- **The floor.** Every reader of the risk rules calls one parser, rules_from_policy in scope_reconcile.py (SR below). It now refuses a rule that gives low to a pattern that is not for texts (one that begins with docs/ or whose last name ends in .md), and it puts one rule of its own behind the rules stated: critical for a fixed list of files that steer the AI or the checks, hold secrets or shape stored data. The highest matching rule wins, so the added rule only raises.
- **A rule that meets nothing.** In project_rules.py (PR below) a rule of a project's own that names a folder alone ("app" for "app/**") is refused with the right spelling. A pattern that meets no file is told by `aieos run` and at the start of a session, and refuses nothing.
- When no rules stand anywhere, the message says what to write and in which file.
- For AIEOS's own development no class of a file that is there changes, and none of the recorded start decisions that were judged.
- **What another project still cannot do:** start a session. The start check stops next at the constitution (task 3b of piece B).
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Three criteria that are met with a word beside them
- **AC1: met; in a fixed file that is itself out of form the number can be too high.** floor_findings names the rule by its number and its pattern. An entry of the fixed file that is out of form counts as two, so a low rule behind it is named "rule 3" and not 2. The refusal is right, and the pattern is named. The entry out of form is not named beside it. A project's own file is not concerned: its form is checked first.
- **AC4: met except for one case.** When the rules hold a pattern on which the older matcher raises (one of some hundred names), `aieos run` gives no class and says only "class: a step raised RecursionError". The lines on patterns that meet no file are then lost, also those on other patterns. No class is given and nothing is let through. The start of a session does not lose them. Beside this, a delay: `aieos run` still finds the class with the older matcher, so a pattern of many stars against a long name in a write path can keep it busy for a very long time before it says anything (measured with one such pattern: 2.4 s for a name of 38 letters, and about three times as long for each four letters more). This was so before the task; the third commit mended it for the lines that only tell, not for the class.
- **AC5: met except for one sentence.** The docstring of _meets in PR says "so that many names or stars in a pattern neither raise nor stall a start". One pair of a pattern and a path is bounded; patterns times files is not. Measured on 5000 files, and here by proportion for 100000, the most that is listed: 0.6 s for one pattern that meets nothing, 3.5 s for ten, 7.0 s for twenty, 13.3 s for one of 200 names, 141 s for one of 2001 names (this last figure from a single file). No class, no refusal and no pass rests on that sentence. Beside it, an older docstring that this task does not touch, that of _run_kept_path, is no longer exact (L-D).
All three go on DEF-0271 with a date.

## Limits that the contract's KNOWN LIMITS do not state, or state wrongly
The contract is not edited; this section stands in its place.
1. **A file at the root named docs, with no ending, is low by a rule "docs/\*\*",** since "\*\*" also stands for no name; also a symbolic link or a submodule of that name. KNOWN LIMITS do not name it. Section 10b of specification 2 says "So no rule can make a file `low` that is neither below `docs/` nor named `.md`"; that is untrue for this one name. Today the start check gives it critical, because it reads a name without "/" as that name in any folder. The docstring of rules_from_policy says it and a test shows it (DEF-0254).
2. **KNOWN LIMITS (1) says that the start check's wide reading "lets nothing through", and 10b says so too. That is untrue for an entry with "\*" in an earlier name,** such as d\*/x.py: it is low there by "docs/\*\*" though it also stands for a program such as data/x.py that no rule names. The docstring of rules_from_policy says it and a test shows it (DEF-0254). `aieos run` takes no such entry.
3. **An escape in one letter case.** KNOWN LIMITS (4) and 10b name only the start check as comparing letters as they are written. The evaluation, scope drift, the reconciliation and the scope review do so too. So docs/Claude.md is low in all five, while `aieos run` gives it critical. Nothing is loosened: before the task such a file was low there as well. This repository holds no such file (DEF-0271).
4. WHAT IT TIGHTENS names only rules that gave software low. It leaves out: rules with a folder named alone are refused as a whole; and at the start check every entry with "\*" in its last name is critical now, also in a contract of this project, for example docs/Deferred/DEF-\*.md, which was low.
5. "No class falls" (WHAT IT TIGHTENS) means that none becomes milder; a file whose rules are refused as a whole gets no class any more.
6. 10b says of a refused low rule "the message says which rule and that `medium` is the least for it". That holds in `aieos run` and at the start check. The evaluation says "risk rule N is refused"; the reconciliation and the scope review say nothing and only get stricter.
7. 10b does not say that a folder named alone is looked for from the root only; KNOWN LIMITS (5) says it.
The revision of specification 2 that puts the sentences of 10b right comes before the contract of task 3b.

**Loose words in the commits' messages, which cannot be changed.** The first: "A rule that names a folder alone is refused" (exactly: a pattern without "\*" that is the path of a folder from the root, in a project's own rules), and "no path ... gets another class" (exactly: no file that is there). The third: "Both read a pattern in the same way" (untrue for a path that itself holds "\*").

## The criteria
Every run below was made at the evaluated commit.
- AC1: met with the word above. test_a_low_rule_that_is_not_for_texts_is_refused, test_the_floor, test_a_rule_below_the_floor_in_the_fixed_file_is_named.
- AC2: met. test_the_floor, test_what_the_floor_raises_and_what_it_does_not_see; the two limits of content are shown in the second.
- AC3: met. test_the_floor_and_a_folder_named_alone, in a project with a file name that holds a space; test_the_path_of_a_submodule_is_neither_refused_nor_told.
- AC4: met except for the case above. test_a_rule_that_meets_nothing_is_told, test_a_start_tells_a_rule_that_meets_nothing.
- AC5: met except for the sentence above. test_neither_place, test_without_own_rules_the_reader_is_the_one_of_before, test_neither_file_says_what_to_write, test_a_read_that_failed_is_not_an_absent_file. The class docstring of TASK339StoreCheck and the two docstrings of launcher.py are right.
- AC6: met, by a scratch script. At five commits of main: 50 contracts' inputs (49 given, one refused before and after), 9637 classes of paths by `aieos run` and as many by the shared parser, and 30 start decisions of the log (27 of them name a commit and a runtime): each "different 0" against the base's code, the inputs but for the one added rule. The same at main's tip alone (2024 paths), with the code of the base and of the commit: "different 0". Both replay modules of the real records passed in the suite.
- AC7: met, by a scratch run on a made-up project and no test of the repository; no model session. No rules, low for everything, low for the program, a folder named alone and a misspelt folder each gave the message; good rules gave "single low" for the text and "drafting medium" for the program. At the start check the inputs from the log's side passed the rules and stopped at docs/pre-genesis/constitution.md; those from Git stopped at 'my page.html', as with the base's code.
- AC8: met, read at the tip. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 532. Token or address: 0 hits in the push check. Faults planted by script: 50, not seen 0. Suite, rules, bandit, pyflakes and the local G0: green.
- AC9: met for the branch. OPS-002 paths: 0 of 15 changed paths are owner-kept; GOV-003 evaluator change: yes (15 of 15 changed paths). The base tests fail in 45 tests, all named in the contract; the forty-sixth named one, test_the_copied_fixture_is_the_text_of_the_acceptance_module, passes, since it compares two test files of the base with each other. Main's CI: under "The landing".
- AC10: met. The reviews and the limits stand below. Each brief gave the diff of every commit, had section 10b read whole against the code and asked the three questions by name.

## Reviews
Of the evaluated commit: (R1) other_model_review, agent-a7e2b0dfa9900c1e3, claude-haiku-5-5: by its own classes 1 B, 3 U, 6 W. (R2) decision_agent_review, agent-aff2b718aa3392aee, claude-opus-5-6: no B, 4 U, 8 W. Each names the commit on its first line. None ran code.
- Does a sentence make the floor look stronger than it is? Both: yes, in the contract and in 10b; see the limits above.
- Is a reader of the rules left out? Both: no.
- Does a class of AIEOS's own files change? Both: no, for files that are there.
- Both answer no to the four on ending the process, printing result lines, replacing the runner and writing files that a later step reads.
**Not checked by any reviewer:** a run of any kind, times, the comparison at five commits, the recorded decisions, the made-up project, hashes and sizes, CI. R1 also did not read whole test files.
The two earlier pairs do not count for this commit; they are the reason for the later ones:
- 5cdaa581, agent-a579f0a6d585952d1 and agent-ab2f27aa9567341fe: the file named docs was named nowhere, and a pattern of some hundred names stopped a start. Mended by the second commit.
- 9d7b877a, agent-ac698c5972eacb53a and agent-a8c169a35c440b6a1: a pattern of many stars could hold a start without end, and "lets nothing through" was untrue. Mended by the third, the second point as far as code can: by a docstring and a test.
**The cost:** three commits and three pairs of reviews. Two things would have caught the points earlier: to ask of each line that only tells whether it can raise and how long it can take; and to try the sentence "no rule can make a file low that is neither ..." against the matcher with the shortest names. This is a note and changes no rule.

## Every finding of the three pairs and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs.
First pair, R1:
- 1 (B, U) and R2-U1 (U): the file named docs. Limit 1 above.
- 2 (U, B), R2 on question 3: names that this repository does not hold, such as docs/AGENTS.md, rise from low to critical. Ruled no fault: 10b wants it. No file that is there changes.
- 3 (U): a docstring on the number of lines. 4 (B; ruled W) and R2 (e): the bound of the listed files and the empty tree of a repository with SHA-256 ids had no test. All mended by the second commit.
- 5 (B; ruled no fault): readers that take rules as values. Their callers parse; conformance.py reads rules written in its fixtures.
- 6 (W): some tests use the constant of the list itself. True; test_what_the_floor_raises_and_what_it_does_not_see tries each path. 7 (W): one test looks for parts of a message. 8 (W): a docstring of SR leaves out the floor (L-D). 9 (W): a stand-in for Git in test_launcher.py answers widely. True.
- 10 (U; ruled W): "from the root". Limit 7 above.
First pair, R2:
- U2, U7 (U): two messages. U3 (U; ruled B): a raise stopped a start. U4, U5 (U): a run without a write path; the callers of PR. (f): a weaker test. All mended by the second commit.
- U6 (U): WHAT IT TIGHTENS. Limit 4 above.
- (e), third point: no test of scope_review.py sees the floor (L-E).
- W: the message "the policy at the base was not read" where only the workflow is missing; "src/\*\*" for a rule by component tags; only the first low pattern of an own file is named; the policy version does not show the floor (all L-D). A failed look for a folder: named in the docstring by the third commit. No bound on the work: AC5 above. Letter case: limit 3 above.
Second pair, R1:
- 1, 2 (U): "path" for "pattern"; "every reader gets ...". Mended by the third commit. 3 (B) and R2-F1 (B): the time without end. Mended by the third commit for the lines that only tell; the class in `aieos run` and the evaluation still use the older matcher (AC4 above; DEF-0271).
- 4 (W) and 4 of the last pair (U): the sentence on launcher.start. Ruled no fault: it speaks of "absent" only.
- 5, 6 (W): two calls without a guard of their own, with no input known that raises there. 7, 8, 9 (W): remarks on tests, no fault. 10: limit 1 above.
Second pair, R2:
- F2 (U): the lost lines. AC4 above. F3 (U): limit 2 above. F4 (U): limit 4 above.
- F5 (U; ruled W): a low rule for .github/\*\* is refused with the advice medium, though the added rule makes it critical (L-D).
- F6, F7 (U): a message and a sentence. Mended by the third commit.
- W1, W2, W3 (W): tests (L-E). W4, W5 (W): docstrings (L-D). W6: limit 3 above. W7: a file with both faults names only the floor's; AC1 above.
Last pair, R1:
- 1 (U): limit 2 above. 2 (U) and R2-1 (U): AC5 above.
- 3 (B; ruled W): a "\*" in a file's or a folder's own name makes a pattern count as met more often, and a folder named "\*\*" stands for any number of names; so a line can be left out (L-C). R1 calls it class B, since the brief said that no answer changes; nothing is refused or classed by these lines, and the docstring names the case of a file.
- 5 (W): the folder message does not say that the pattern also stands for a file of that name (L-D). 6 (W) and R2-W7: words that no test reads (L-E). 7, 9 (W): style. 8 (W) and R2-W8: tests (L-E). 10 (W): limit 5 above.
Last pair, R2:
- 2 (U): limit 3 above. 3 (U): AC1 above. 4 (U): limit 6 above.
- W1: told lines can be lost at a start too, when the second read of the policy file fails (L-C). W2, W4, W5 (W): words (L-D). W3: as R1-3.
- W6: a hand-written entry docs/../app/x.py is low at the start check. Older than the task; it names no path that Git holds, and `aieos run` refuses the form. What the hook does with it was not checked (DEF-0254).

## Accepted limits (each "Blocks v0.1: no")
- L-A: the three words beside AC1, AC4 and AC5. No: nothing wrong passes by them. Not inside: a fourth commit with all runs and two reviews for one clause, one number and lines that only tell. They stand on DEF-0271 with their dates.
- L-B: letter case, limit 3 above. No: no such file is here, and no class is accepted automatically. Not inside: these readers and their matcher are not in the write set. DEF-0271, due with task 6 or sooner.
- L-C: told lines can be left out or come late: "\*" in a name of a file, a second read that fails, a large project with many patterns that meet nothing. No: they refuse nothing and give no class. Not inside: as L-A.
- L-D: words. The step list of launcher.py's docstring does not name the new lines; the text for a project without rules names folders and not a program file at the root; "src/\*\*" stands for a rule by component tags; "the policy at the base was not read" where only the workflow is missing; only the first low pattern of an own file is named; the advice medium for a path that the added rule makes critical; a low rule for a file of the fixed list, such as docs/AGENTS.md, is taken without a word, though the file is critical; the folder message; the docstring of _run_kept_path still says that for a CLAUDE.md below the root only the class of the project's own rules decides, though the added rule now makes it critical (DEF-0269 waits for a change of the same function); step 4 of SR's docstring, and its count of rules, which now holds the added one. No: these are words only, and where one is not exact the error is on the strict side. One more point, which is no wording: a decision record names the policy version, which did not change, so a record alone does not show whether the floor applied. No: none of the recorded start decisions that were judged differs, and no session could start in another project before the floor was there. Not inside: as L-A.
- L-E: tests. scope_review.py has no test that sees the floor; test_evaluation_sources.py compares with the parser itself; no test runs `aieos run` on a pattern that raises; the second half of test_a_start_tells_a_rule_that_meets_nothing would pass without its cause; some words of the messages and the numbers of floor_findings beside an entry out of form are read by no test; a return of the old matcher would hang one case and not fail it, though the 2000 names of the same test catch it. No: each was read or tried once. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 5. The contract's KNOWN LIMITS (1) to (8) stand beside them, (1) and (4) with the corrections above.

## Slips and stops of this task
- In the trial of the first commit the module test_startup_repo.py ran out of its 110 seconds once; the cause is not known. It then passed at the taken commits in 53.915, 38.763 and 35.897 seconds (DEF-0233). The cap was not raised.
- A script, a run, an edit or a commit in the scratch folder shared a message with another call seven times, in four requests in a row, though the decision agent had ruled on it. Twice a line of text stood beside a scratch call; a third such call was refused by the owner's guard before it ran. The output of a background run was read once before the app's notice. Twice the reading after a compaction came late and was caught before the request. It came late a third time after the acceptance had been asked for: the first call was the check for the reading and not the reading; the check printed nothing, and nothing had been written. After the landing had been read, a line of text stood beside a scratch call once more, the third in this task, and an edit of a scratch script shared its message with a reading call, the eighth of its kind. The first trial of the push check stopped at its own table. None changed anything outside the scratch folder.
- Two requests that were to ask for the push asked for a mend instead (D-12039, D-12040).

## The base test failures
GOV-003 base tests: 5658 run, 70 failed, tests from 080994b781e1666e76816ced1db2155865fdcde8, src from 36cf4203a0665ac0b1241808c32aca78dd888dcf. The workflow counts each case of a test with cases, so these lines come from 45 tests, all named in the contract: the base's files expect the rules without the added one, give low to software in made-up rules, or hold the old words. The tests, each with its number of lines:
- test_cli_run: test_a_run_classes_by_the_project_s_own_rules 1, test_rules_out_of_form_give_no_class 1, test_why_the_names_are_listed_under_this_repository_rules 1, test_without_own_rules_the_reader_is_the_one_of_before 1
- test_decision_replay_acceptance: test_a_changed_basis_text_and_two_basis_texts_fail 2, test_a_changed_event_id_fails_and_is_named 1, test_a_changed_payload_value_fails_and_is_named 1, test_a_ci_fetch_record_of_the_log_changes_only_its_note 2, test_a_contract_that_the_commands_argument_checks_refuse_fails 2, test_a_copy_of_the_manifest_on_a_line_with_another_event_id_fails 2, test_a_governor_at_policy_ref_that_is_not_the_pin_fails 1, test_a_log_with_no_manifest_record_fails_and_the_evaluation_is_not_called 1, test_a_manifest_on_a_line_with_another_event_id_fails 1, test_a_manifest_shaped_violation_payload_is_not_taken_as_the_manifest 1, test_a_manifest_that_names_something_else_fails 5, test_a_pin_mapping_of_another_form_or_another_logs_count_fails 5, test_a_removed_key_fails_and_is_named 1, test_a_repeated_record_id_is_left_out_as_the_evaluation_leaves_it 1, test_a_violation_payload_under_the_manifests_record_id_fails 1, test_another_payload_under_the_manifests_record_id_fails 2, test_each_wrong_key_of_ci_fails 13, test_the_literal_record_passes_through_the_entry 1, test_the_literal_record_replays 1, test_the_old_side_of_a_rename_is_in_the_changed_paths 1, test_two_runs_in_order_with_two_logs_pass_the_manifest_check 1, test_values_that_give_no_risk_fail_as_the_command_refuses_them 1
- test_decision_replay_governor: test_a_record_of_a_flagged_governor_replays_through_its_copy 1, test_a_record_of_the_pin_takes_the_present_calls 1, test_the_answer_of_the_copy_is_the_one_compared 1
- test_launcher: test_a_low_declaration_and_the_task_risk 1, test_the_real_read_inside_start 1
- test_project_rules: test_a_pattern_has_the_one_form 1, test_a_read_that_failed_is_not_an_absent_file 1, test_the_rules_go_through_the_parser_of_the_present_rules 1, test_the_three_outcomes 1, test_what_names_the_rules_and_is_out_of_form_is_refused 1
- test_resume_log_inputs: test_a_project_s_own_rules_are_the_ones_read 1, test_neither_file_is_refused_as_before 1, test_rules_and_version 1
- test_resume_log_inputs_repo: test_risk_rules_and_version 1
- test_scope_reconcile: test_claims_gets_the_contracts_and_the_rules 1, test_the_keys_and_the_facts 1, test_the_rules_are_translated_into_match_and_class_only 1
- test_scope_reconcile_log: test_the_base_read_over_this_repositorys_history 1
- test_scope_reconcile_properties: test_the_result_equals_claims_on_the_facts_read 1

## Size
Outside tests 4 files, 203 and 39 lines added and removed; tests 11 files, 329 and 90. The contract named 182 and 36, and 290 and 89, on a trial before the mends; the final counts were accepted by name in D-12040 (4). The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/launcher.py: SHA-256 384dc3255af95d417daa0cdba441f51706e5881852a0586f97d6943e27f347c0, 175066 bytes, 2721 lines, numstat 39 14
src/aieos_bootstrap/project_rules.py: SHA-256 caddc29cbe0a2cec89a4ec37920164ba53b34852e7bcfadaeea3e13bfc1d76c7, 16039 bytes, 249 lines, numstat 113 19
src/aieos_bootstrap/resume_log_inputs.py: SHA-256 b3a520a68170019c3cf763dd32c73b353eb83beebb335e4e3f2343a3f278cde2, 14730 bytes, 283 lines, numstat 11 5
src/aieos_bootstrap/scope_reconcile.py: SHA-256 4d7b8d63b2c3cc87117c2c62f4a501ba57255dd575c2c2717abdea99d74013ec, 30885 bytes, 553 lines, numstat 40 1
tests/integration/test_resume_log_inputs_repo.py: SHA-256 33ca76775a32eebaffb45f4bca0d19bf1e04d6614d6594d8eaba8b34fef294e9, 4994 bytes, 85 lines, numstat 18 4
tests/integration/test_scope_reconcile_log.py: SHA-256 db3b599286a4b43bd1361141ea1ee331c7bb3f3728d76e75b7bd96df349697d9, 11800 bytes, 198 lines, numstat 4 3
tests/integration/test_writer_files.py: SHA-256 126fcf2cf810ce497607411c8b487888494eb03ecbbe72e85781718f8e7d0c69, 130917 bytes, 2225 lines, numstat 2 1
tests/property/test_scope_reconcile_properties.py: SHA-256 5f832b14e1505bce86c10b5aee69c9d08b466dd2df4f793e3c34c3a6a46695d8, 12396 bytes, 218 lines, numstat 2 1
tests/unit/test_cli_run.py: SHA-256 ca979abad19d75077a7317123b50dec22b857901011ed00ffb81ba3aadf11222, 114285 bytes, 1863 lines, numstat 88 13
tests/unit/test_decision_replay_acceptance.py: SHA-256 709151824f4729dee5d424636bb534b946acc3a1e23324f5b70cd99ece383aca, 46392 bytes, 854 lines, numstat 14 14
tests/unit/test_decision_replay_governor.py: SHA-256 760dfe9a434ecec6eb24bbccc0916fbe7072aa9a232efd9a60bde81b143b92a6, 29915 bytes, 548 lines, numstat 14 14
tests/unit/test_launcher.py: SHA-256 cd32afdcdce0e83241ca827511b642a86d2ff185a26ee19eac92842751cbd663, 109688 bytes, 1838 lines, numstat 34 8
tests/unit/test_project_rules.py: SHA-256 537505098ccb1e24962ea922283f736f1c082d910409ec88da710dfb2365ea6f, 19839 bytes, 266 lines, numstat 61 14
tests/unit/test_resume_log_inputs.py: SHA-256 89e1c5dfa39a9aa0b1a6011edddfd47b7323a7722382c77d99263b41acbc1e52, 36950 bytes, 674 lines, numstat 28 8
tests/unit/test_scope_reconcile.py: SHA-256 e152a8287510e0797b7eb718d116a8a2b8d8f2e6958b48cd349710e4cd4bf195, 63031 bytes, 1059 lines, numstat 64 10
Commit scan (the push check), one figure for each commit: 486, 52, 39 added lines, 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 384, changed paths 15, findings 0; OPS-003: files 384, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-384, commits 3, paths 15, failures 0.
Suite, one module per run, in a clone of the commit:
clone p306/taken/r1/w HEAD 36cf4203a0665ac0b1241808c32aca78dd888dcf
GROUP unit: modules 150, tests 5063, modules not exit 0: 0
GROUP integration: modules 57, tests 347, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52774906747 and aieos-native run 52774906748, success; the read by script ended "mismatches: 0" (172 of 172), against a table written before the push. G0 detect: task TASK-384 contract commit b48b5ebc7a073815dcb0f518e183ca1c9652cc09 base 080994b781e1666e76816ced1db2155865fdcde8; G0 scope: task TASK-384, commits 3, paths 15, failures 0; GOV-003 evaluator change: yes (15 of 15 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 15 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 384, changed paths 15, findings 0; OPS-003: files 384, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5063 run, 1 skipped; integration_test 347 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0270: done; closed with the records of this task.
- DEF-0271: taken in part: the floor, the rule that meets nothing, the three points due when project_rules.py was next changed and the two word points of launcher.py. Still open.
- DEF-0254: not taken; two new findings and a half-sentence are written there. Still open.
- DEF-0168 and DEF-0237: their events came with this task's files; not taken, as the contract says. Still open.
- Every other item the contract lists (DEF-0030, DEF-0031, DEF-0042, DEF-0050, DEF-0055, DEF-0056, DEF-0059, DEF-0071, DEF-0092, DEF-0100, DEF-0101, DEF-0105, DEF-0131, DEF-0137, DEF-0139, DEF-0157, DEF-0188, DEF-0213, DEF-0233, DEF-0248, DEF-0256, DEF-0265, DEF-0269, DEF-0273): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 1 (DEF-0270, with the records), dropped 0. Open items before the records of this task: 74, 0 of them blocking v0.1. Accepted limits of this task 5. TASK-384 is the third accepted task of batch 38.

## The landing
By D-12043: one push of the three commits to main, from b48b5ebc7a073815dcb0f518e183ca1c9652cc09 to 36cf4203a0665ac0b1241808c32aca78dd888dcf, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52778511406 and aieos-native run 52778511382, completed, success; the read by script ended "mismatches: 0" (113 of 113 checks, against a table written before the push): "GOV-003 evaluator change: yes (15 of 15 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 15 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 384 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5063 run, 1 skipped; integration_test 347 run, 0 skipped; property_test 258 run, 0 skipped; ten of this task's tests were looked for by name and are among them. So main's part of AC9 is met.
**What holds from the landing on.** The floor holds for every reader of the risk rules, this project's own among them. No file here changes its class. No session can start in another project yet, and no launch follows from it.
With the records of this task: open items 73 (before 74); items that block v0.1: 0 (before 0); closings owed in all 185, as before (batch 38 is counted at its end).

## Correction (D-12045)
Added after this acceptance; no line above is changed. Decided by: decision agent (A41, A51), D-12045. "Slips and stops of this task" counts seven shared messages and then an eighth. That was a count by hand of those reported, and it is too low. A script that also counts an edit or a write beside a shell call that only reads finds 12 messages from the request of the contract to these records, and 11 more while the contract was drafted. Not each of them was ruled a slip: the plain words that an edit stands beside no shell call came with D-12040, and two of the 12 came after it. By their descriptions all were scratch work or reading.
