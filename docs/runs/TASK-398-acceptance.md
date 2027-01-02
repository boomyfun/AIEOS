# TASK-398: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2027-01-02)

Decided by: decision agent (A41, A51), D-12190. Not the owner's acceptance. Effect: advisory. Bound to the commit 68e21dbe29f94c2ce4576827fb7545f61d67de60 on the branch task/TASK-398 (two commits on main 6dc411f3b1f8607219ca8a4dcc2db7412b376274: 0f5392719eeaefc5ee7709f1be127c36972bee89 and this one) and to the contract docs/tasks/TASK-398.yaml (base_commit 8af017dc8519437421826658498456c0e92653a0, SHA-256 0015f0f899a9c49b3d7c55d08335d410d288e8fd53f0c3bd20c08396df2a2341). Class and risk high; owner_kept_act false. No person reviewed this change. The writer, the decision agent and the reviewer R2 are one model (claude-opus-5-6). Of the answers on this commit that count only that of R3 is of another model (claude-haiku-5-5), and all are of one maker. R3 ends with "CANNOT TELL", and that stays its verdict.

"PP" is project_parts.py, "PR" is project_rules.py, both in src/aieos_bootstrap. "7.3" and "10b" are sections of specification 2. "Limit (n)" is a number of the list KNOWN LIMITS in the contract.

## What the task did
- **The price first.** Each project that states risk rules of its own has to add one line to its policy file: `parts:` with its parts below it, or `parts: []`, which says that it names none. Without that line it gets no class and no start, and the message says what to write. A line at the left edge that holds no key AIEOS knows is refused too, also in a file without rules. The made-up projects of seven test modules needed the new line, and 41 tests of the base fail for this or for changed words; the contract names each.
- **What a project says.** For each part the folder, the files, the languages, the tools and the commands, and whether it handles sign-in, payments or encryption. Every file of a marked part is then at least class high for `aieos run` and for a start.
- **What is told.** A start, and `aieos run` with a write path, say which part has which mark, that no part has one or that the project names none, which pattern meets no file and which folder was not found.
- **A start where src or src/aieos_bootstrap is a symbolic link or a submodule** is now given, judged by the installed check.
- **A Work Order is counted in bytes,** names of folders in one error are given as codes, and sentences of startup.py that said more than the code did are put right.
- For AIEOS's own project nothing that is read from its policy file changes.
- Three tasks before this one built the declaration and none is accepted (TASK-389, TASK-396, TASK-397). The contract itself tells why they failed, so the reviewers were not blind to that.

## What is possible after it, and what is not
- Possible: a project can say what it consists of, and a mark raises the class of its files.
- Not: nobody is asked for a review because of a mark. The class is high, and no code knows yet why.
- Not: nothing runs a declared command, looks for a tool or compares what is declared with what is there.
- Not: **no software task is granted in another project before task 6 of piece B.** No launch follows from this acceptance.
- **Three readers still use the fixed file of gov-AIEOS alone:** the evaluation, the scope drift and its review (PR :75 to :76). In a project that holds gov-AIEOS's fixed files beside its own rules an evaluation would not see a mark. That stays so until task 6 (DEF-0271).
- **A path in other letters can miss the mark at a start:** apps/Pay/x.py beside the pattern apps/pay/**. `aieos run` compares in both ways and gives the mark. 10b says this of every rule and gives the letters to task 6, before the first launch in another project.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Where the contract is wrong
The contract is not edited; this section and the next stand in its place.
1. **Limit (14)** says that a Work Order takes longer with each folder too. It does not: it looks up the patterns without "*" alone (base_inputs.py :721, PR :199). The docstring of PP says it rightly since the second commit; 7.3 :322 does not yet.
2. **SIZE** gives the first commit alone: 422 lines. Both commits change 424 lines outside tests, in the same 7 files.
3. **PLANTED FAULTS** names 74. A 75th was planted after the second commit: the line that it put right.
4. **AC1 was not met at the first commit** for a tool with two spaces before its version: 7.3 describes that text as in the form, and the code refused it. The second commit mends it (finding 1 of the first reviews). The contract's line HOW THE RULE WAS TRIED stays true of the texts that were compared; this one was not among them.

## Where the contract says too little
1. **The list KNOWN LIMITS leaves out the three readers of the fixed file** (named above; B2 of R3). The contract tells the gap in its point a ("the evaluation has to read the declaration itself ... NOT SOLVED HERE"), in the line on where the parts are read, and in AC2.
2. **A declaration in comment lines beside `parts: []`** is passed over without a word. 7.3 and PP say that comment lines are skipped; limit (6) does not name this case. The same holds for a comment line without a value above a declaration: below a key with nothing but a comment behind it a declaration is that key's value and is not looked at.
3. **Limit (8) speaks of other letters only for the look for a folder or a pattern,** not for the mark at a start (above).
4. **Limit (13) speaks of a part whose own lines spell a key of the rules.** The last word of a part and the key behind the block do it too: `test: ["check-risk-rule"]` and then `shell_allow:`. The file is refused with "risk_rules or policy_version is named in a second place", and the message names neither part nor line. 7.3 :315 names this refusal, so AC1 holds; main's code refuses the same text with the same message. `autonomy: risk rules` is refused the same way, as on main.
5. **A pattern of many stars** can hold up `aieos run`; 10b says so of rules, and now it can come in by a marked part too (DEF-0271).
6. **7.3 does not say** why blank lines, comment lines and plain spaces are passed over; that a comment behind a key's colon is allowed; that an empty line or a comment at the left edge does not end the block; that the reader of the rules has more refusals without a line; that there is one plain space behind the colon of a part's key; and that no hyphen stands at the start or end of an id. The code is right in each. These go to the next revision of specification 2.

## The criteria
Every run below was made at the evaluated commit, if nothing else is said.
- AC1: met. test_two_projects_of_unlike_kinds, test_a_line_at_the_left_edge_holds_a_known_key, test_the_line_that_names_no_parts, test_a_slip_in_writing_is_refused_and_never_absent, test_a_fault_in_a_part_names_the_part, test_a_fault_before_the_first_part_or_of_a_sign_gives_its_line. The refusals that name neither part nor line are those of limit (13) and point 4 above.
- AC2: met for `aieos run` and the start check. The Work Order uses the same reader and no class, and parts out of form are stopped by the start before it. The tool get_work_order called without a launch does not stop for them (limit (15)). test_a_mark_raises_a_class_and_lowers_none, test_a_file_with_rules_says_which_parts_it_has, test_parts_out_of_form_or_without_rules_are_refused, test_a_marked_part_raises_the_class_of_a_run, test_neither_place.
- AC3: met. test_which_parts_have_a_mark, test_a_folder_that_is_not_there, test_a_pattern_names_its_part, test_a_start_tells_the_folder_and_the_pattern_of_a_part. A folder that is a link or a submodule is told as not found as a folder, without the word link.
- AC4: met. test_a_start_with_a_link_or_a_submodule_at_src_is_judged_by_the_installed_check (both places since the second commit), test_a_path_that_was_not_read_is_not_a_missing_one. No test puts another check behind the link; a link or a submodule holds no file of the project in that tree.
- AC5: met. test_a_long_text_is_refused, test_the_docstrings. 49000 bytes pass and 49001 do not.
- AC6: met. test_readopt_says_whether_the_record_stands, test_the_one_read_gives_a_merge_and_a_commit_out_of_form, test_no_store_gives_one_finding. One sentence near it stays untrue, which AC6 does not name: where the append of a re-adoption itself raises, startup.py :387 still says that "the re-adoption did not set the watermark", and a late raise may have moved it (class U by the decision agent, W by R2). It makes no check look stronger. DEF-0265.
- AC7: met. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 1004; the longest has 120 characters. Token or address: 0 hits in the push check. Each of the 75 planted faults fails a test. Suite, rules, bandit, pyflakes and the local G0: green.
- AC8: met; the figures stand under "What was compared". The made-up project with src as a link and as a submodule: the task in the marked part "drafting high", the other "single low"; a start without a store refused, with a store granted; its Work Order 3043 bytes. For gov-AIEOS the inputs of 40 contracts are equal with the code of the base and the new code. The replay modules pass. The walk ran in Python and in JavaScript as before this task; it needs its fourteen named stand-ins.
- AC9: met for the branch. OPS-002 paths: 0 of 24 changed paths are owner-kept; GOV-003 evaluator change: yes (24 of 24 changed paths). The base tests fail in 41 tests, all named in the contract. The table of the CI read was written before the push. Main's part is met: "The landing".
- AC10: met. One answer by Haiku 5.5 that counts and a decision_agent_review, on the evaluated commit, each with both sections read whole. Each known limit is named below.

## Reviews
None of the five could run anything. The models are read from their own transcripts. Ids:
- **Of the evaluated commit, counting:** (R3) other_model_review, agent-ab5c54232c601192c, claude-haiku-5-5. (R2) decision_agent_review, agent-a917caa0e223c98b2, claude-opus-5-6; it ends "NO FINDING HOLDS THE PUSH".
- **Of the evaluated commit, not counting:** (R1b) agent-ab6a8c50c5fecf14e, claude-haiku-5-5. It ends "CANNOT TELL". It had not read the differences, the messages, the tests and section 10b, and says so. A second reader of that model was asked because this one had not read, not because of what it found.
- **Of the first commit, 0f5392719eeaefc5ee7709f1be127c36972bee89, both counted then and lapsed with the next commit:** (R1a) agent-aba6c8824c6863ecb, claude-haiku-5-5, "A FINDING HOLDS THE PUSH"; (R2a) agent-a0de44c8994f71be6, claude-opus-5-6, "NO FINDING HOLDS THE PUSH". They had the same finding 1 in two classes, and the decision agent ruled for the other model: it held the push. Some line numbers of R1a are not those of the files, and it did not read base_inputs.py beyond the places it names, nor launcher.start and launch_outside as whole functions.

**R3 answered in parts.** Its first answer did not count: it had opened neither PP nor PR nor their test nor the two sections, left most questions open and said so. The same reader was then told to go on, in two messages that name no finding, no other reader and no wished result. It had left the questions open, and not answered them without reading; that is why it could go on where R1b could not. Its two parts count as one answer (D-12189 (2)).
- **Its verdict is "CANNOT TELL",** and this page does not turn it into a pass. Before it stands: "No finding shows an acceptance criterion as not met on what I read. But several parts could not be read".
- **What R3 did not read:** resume_check.py; scope_reconcile.py; base_files.py beyond :176 to :240; get_work_order and the rest of mcp_server.py; launcher.run_task and launch_outside; _launch_work_order, _run_base and readopt but for their changed lines; the evaluation and scope-drift readers; the unchanged bodies of the tests; CI; the other documents but specification 2. Of these R2 opened, by its own transcript, scope_reconcile.py whole, launcher.run_task, _launch_work_order, _run_base and readopt; it did not open resume_check.py, launch_outside, most of mcp_server.py or the evaluation and scope-drift readers, and base_files.py only by search. R2a read resume_check.py, scope_reconcile.py and base_files.py whole at the first commit, by its own word; this task changes none of the three. The decision agent read _launch_work_order, _run_base, _own_lines, _rule_lines and readopt whole and found no fault.
- **R3 gives class B twice, and the decision agent rules otherwise** (D-12189 (3), (4)). It is the only reader of another model that counts, and this is a judgment of the model that wrote the change.
  - **B2:** the list of limits leaves out the readers of the fixed file. The fact is true. Ruled W: this change brings no wrong pass, since main's code says and does the same; the contract tells the gap outside the list; 7.3 says that nothing evaluates a change in another project before task 6; and no sentence says that an evaluation knows a mark. By the letter of the rule on what holds a push (D-11620 (6)) it comes near.
  - **B1:** the second reader knows one block of rules and one version and no floor; with `risk: critical` in that block it refuses a text that the code takes. True as a fact. Ruled W: AC8 speaks of "the texts that were compared before this contract".
- **R3's U1** (U; ruled W): PR :8 calls "absent" a file that names neither key of the rules, and such a file with an unknown key is refused. PR :15 to :19 say it, and the code is the stricter of the two.

**What they were asked by name.** Does an answer for gov-AIEOS change? No, from all that looked. Is a declaration at the left edge lost without a word? None of the readers found a text. Can a mark lower a class? No, from all five for what they read; R3 and R1b had not read the start check (resume_check.py) and could not tell it there. R2a read it, and the decision agent read its lines on the highest rule (:496 to :511; D-12189 (5)). Does the installed check judge where src is a link? Yes. Do 7.3, the contract and the code say the same? Yes but for the points above. Does a sentence say more than the code gives? Small ones, listed below. Ending the process early, printing result lines, replacing the runner, writing files that a later step reads: no to each of the four, from all five, R1b for the code that it read.

## Every finding and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs (D-12185, D-12187, D-12189). "Wrong" and "little" are the numbers of the two sections above.
**The evaluated commit, R3:**
- B1 (B; ruled W): "Reviews" and "What was compared". B2 (B; ruled W): "Reviews", little 1, DEF-0271. U1 (U; ruled W): "Reviews", DEF-0265.
- U2, which it lists as W: letters a to z in a message, limit (16). W2 (W): PR :32 to :36 can be read as if a start never told its lines; L-B. W3 (W): a folder that is a link is told as not found as a folder; AC3, L-B. W4 (W): the rules are read once for each write path at the root; limit (14).
- W5 (W): the message on an unknown key does not say that the line can be taken out; DEF-0271. W6 (W): one assertion of test_project_parts.py compares two names for identity, and the next one tries the match; L-A. W7 (W): no test counts the second read that test_base_inputs.py names; the sentence is true; L-A.
- W8 (W; not true): "in every case" is right. Where the project holds the file itself the start goes on only if it is the same file.
- Withdrawn by R3: refusals of the reader of the rules without a line. Its remarks on 7.3 in part one: little 6. The four remarks of its first answer: the first is answered by PR :208, which calls the reader of files through its module, so the test's stand-in is reached; the second is no finding; the third is "What was compared"; the fourth was answered by its second part.
**The evaluated commit, R2** (no B, no U):
- W1 (W): little 3. W2 (W): little 2. W3 (W): little 4; the message goes to DEF-0271. W4 (W): PR :8, DEF-0265. W5 (W; ruled U): startup.py :387, AC6, DEF-0265. W6 (W): resume_log_inputs.py :49, DEF-0265. W7 (W; no fault): PP :8 to :9 is true where it stands. W8 (W): "What was compared". W9 (W): no test reaches PP :198 to :199, the catch of a fault that no text is known to bring about; L-A.
**The evaluated commit, R1b:**
- 1 (U; ruled W): "line %d of risk_rules" counts the lines of the rules and not of the file, as on main; next revision at most. 2 (W): limit (13). 3 (U; ruled W): `autonomy: risk rules`, little 4. 4 (U; no fault): that none of the functions raises holds (PR :180 to :185, base_files.py :272 to :279). 5 (W): "What was compared". 6 (W; no fault): wrong 2. 7 (W; no fault): the contract's base is the parent of the commit that adds the contract. 8 (W): as W3 of R3. 9 (W): observed figures in a comment of launcher.py that nobody can check from the tree; L-B. 10 (W; no fault): `parts:` with spaces behind it is refused, as 7.3 says.
**The first commit, R1a:**
- 1 (B; held the push): a tool with two spaces before its version was refused; mended. 2 (W): as W7 of R3. 3 (W; not true): mcp_server.py names the error and its codes. 4 (W; no fault): half a pair counts three bytes, and a test shows it. 5 (W): limit (16). 6 (W): as W3 of R3. 7 (W): the start was tested with a link at src and not at src/aieos_bootstrap; mended. 8 (W): as 9 of R1b. 9 (W; no fault): limit (16) is true.
**The first commit, R2a:**
- 1 (U; ruled B): as 1 of R1a; mended. 2 (U): wrong 1; mended in PP. 3 (U): resume_log_inputs.py :47 to :50 and :279 to :281 say less than what is refused now, for example a file with only "note: a"; DEF-0265. 4 (W): a comment behind a key; mended in PP, little 6. 5 (W), 6 (W): little 6. 7 (W): "What was compared". 8 (W): two places of messages held by no test; mended. 9 (W): little 5. 10 (W): the three readers of the fixed file, above.
**The one mend** that the contract allows is used. It changed one answer: a tool with two or more spaces before its version is taken.

## What was compared, and what that shows
- **The second reader** was written in scratch before the module, from 7.3 and, for the reader of the rules, from its docstring. Every single character of Unicode but the surrogates at 51 places, in thirteen runs, and three older files of texts: 0 different answers in each of the 16. With one fault planted in the code the same comparison finds 25.
- **That did not hold the tool with two spaces, and the reviews found it:** it takes two signs at once. So "0 differences" is true of what was compared and of nothing more. Before the second commit two signs at once were tried: 22 signs at the 51 places and at each two places of every line of a full block; 0 differences. The first commit's code differs there in 219, 1581 and 257 texts, so that look finds the fault. Three strange signs at once were not tried.
- **One model wrote the code, the second reader and the program that compares them.** This is no independent check.
- **Where the second reader judges otherwise:** it joins the letters over the lines of the rules and so refuses some texts that the code takes, for example the word risk-rule in a value before the rules and shell_allow: behind them; it knows one form of the version, one block of rules and no floor. Its line 6 says that the docstring of PR does not change; four points of it do not, others do.
- **576916 made texts beside two readers of YAML;** 35066 are not refused. A mark at the top level that the answer does not hold: 0 in all four ways of reading (js-yaml, yaml, yaml in its older form, yaml told to pass over faults). The other differences: parts at the top level of a text that is called absent: 2, 0, 0 and 12; other parts than those of the answer: 0, 0, 0 and 1; parts or tags below another key: 380, 392, 391 and 1575, the class of limit (6). In none of the 15 texts of the first two kinds does the word parts have a part behind or below it, by reading at the first commit, whose counts are the same. What the last way of reading does: it gives a value also for a text that it reports as faulty, so it finds keys in texts that a reader of YAML refuses.
- The second commit takes 83 texts more than the first; each holds a tool with two or more spaces before its version. None is lost, and none has another answer.
- **The time of the forty contracts,** each read alone, new code beside the base's. At the evaluated commit: slower for 25, faster for 15, equal for 0, in sum 2380 s beside 2490 s. At the first commit: slower for 27, faster for 12, equal for 1, in sum 2482 s beside 2443 s. The longest contract, git1_1: 222 s new and 149 s old at the first commit, 90 and 81 when repeated, 88 and 186 at the evaluated commit. The figures swing with the load of the machine; that is a guess.

## The known limits
The contract's list, each by its number, shortened; each stands.
- (1) Nothing that is declared is run, looked up or compared; a missing mark is not seen. (2) A folder or file with a space or a letter outside ASCII cannot be named by that name; a pattern above it takes it in. (3) A file that no part names gets its class from the risk rules alone, and nobody is told. (4) Two parts may hold one file; it has the marks of both. (5) A mark gives class high and no review. (6) What stands in the value of another key is not looked at: a second declaration there, beside a good line, is not seen and its marks count for nothing; a line at the left edge is taken as it stands; a project's own new key stops it.
- (7) No code says that taking a mark away is a loosening; the change is critical and refused to `aieos run`. (8) Folders and patterns are looked up by their letters as written. (9) The lines for the person come at each start and run. (10) What lies behind src as a link is not looked at. (11) The bound of a Work Order is an observation of one runtime build. (12) The walk, the second project and the comparison are scratch runs and no tests of the repository.
- (13) Some refusals name no part and no line. (14) The number of parts has no bound, and each look costs time; corrected by wrong 1. (15) get_work_order without a launch does not stop for parts out of form. (16) Some messages say less than the rule. (17) A word of a command with a double quote or a backslash goes into a script of the project.
Not in that list: little 1 to 5.

## Accepted limits (each "Blocks v0.1: no")
The list above stands. The readers of the fixed file, the letters, the stars and the two messages stand on DEF-0271 and with task 6, and the sentences of startup.py, PR :8 and resume_log_inputs.py on DEF-0265; they are no accepted limits. Beside them:
- L-A: what no test holds: the catch at PP :198 to :199; the second read of a list in brackets; an identity where a match is meant. No: each is true of the code by reading. Not inside: a finding on the strength of a test causes no new commit.
- L-B: words: a folder that is a link is told as not found as a folder; one sentence of PR on what a start tells; observed figures in a comment of launcher.py. No: the first two are true; the figures cannot be checked from the tree, and they explain a bound that limit (11) calls an observation. Not inside: a finding on words alone causes no new commit.
Count of accepted limits of this task: 2.

## Slips and stops of this task
- 11 messages in which a script, a write or a plan display shared its place with another call, and 2 with a sentence beside a call, by the counting scripts, from the request for its contract to the one for this acceptance. Those scripts do not count messages that hold only reading calls; several such came while a run or a reviewer worked (D-12185, D-12187, D-12188).
- Several free runs in scratch ended at a test of their own script, and the script was put right (named in the requests D-12186, D-12187, D-12189 and the one for this acceptance). One of them told something of the code: the second commit takes 83 texts more, where the script wanted the same answers, and each was looked at (D-12186).
- The context of the main session was compacted several times in this task; each time the rules were read again before the next released step.
- Two reviews by Haiku 5.5 stopped before the reading was done. One push was held by a finding, before it was asked for.
- None of this changed anything outside the scratch folder.

## The times of the long modules
Seconds in the suite at the evaluated commit, each of at most 110: tests/unit/test_writer.py 10.962; tests/integration/test_decision_replay_historical_record.py 36.675; the replay 41.647, 27.413 and 28.839.

## The base test failures
GOV-003 base tests: 5737 run, 44 failed, tests from 8af017dc8519437421826658498456c0e92653a0, src from 68e21dbe29f94c2ce4576827fb7545f61d67de60. The step counts lines: 44 lines are 41 tests, since three have two lines each. The tests, each with its number of lines:
- test_base_inputs: test_a_write_path_at_the_root 1
- test_cli_launch: test_a_long_text_is_refused 1, test_a_pass_runs_the_starter 1
- test_cli_run: test_a_rule_that_meets_nothing_is_told 1, test_a_run_classes_by_the_project_s_own_rules 1, test_rules_out_of_form_give_no_class 1, test_the_floor_and_a_folder_named_alone 1
- test_evaluation_derive: test_the_module_is_an_entry_of_the_list 1
- test_evaluation_policy: test_the_list_is_a_tuple_of_the_paths_of_the_contract 1
- test_evaluation_sources: test_the_six_entries_follow_the_derive_entry_in_this_order 1
- test_launcher: test_a_start_tells_a_rule_that_meets_nothing 1, test_without_the_grant_nothing_changes 1
- test_launcher_engine: test_a_path_that_was_not_read_is_not_a_missing_one 1
- test_mcp_server: test_the_docstrings 1
- test_project_rules: test_a_file_that_names_no_rules_is_absent 1, test_a_low_rule_that_is_not_for_texts_is_refused 1, test_a_pattern_has_the_one_form 1, test_a_text_of_two_bytes_a_letter_shows_a_key 1, test_a_write_path_at_the_root_after_the_start 1, test_names_near_the_fixed_list_at_the_root 1, test_neither_place 1, test_the_path_of_a_submodule_is_neither_refused_nor_told 1, test_the_rules_go_through_the_parser_of_the_present_rules 1, test_the_three_outcomes 1, test_what_names_the_rules_and_is_out_of_form_is_refused 1
- test_resume_log_inputs: test_a_policy_file_without_rules_changes_nothing 1, test_a_project_s_own_articles_are_the_ones_read 1, test_a_project_s_own_rules_are_the_ones_read 1, test_a_write_set_out_of_form 1, test_an_entry_that_is_not_one_file 1, test_failing_closed 1, test_neither_file_says_what_to_write 1
- test_resume_log_inputs_repo: test_one_call_of_git_lists_what_the_walk_lists 1
- test_startup: test_readopt_refuses_a_line_written_between_its_append_and_its_read 1, test_readopt_says_whether_the_record_stands 2
- test_writer_files: test_a_changed_file_below_an_odd_folder 1, test_a_file_at_the_root 1, test_a_start_is_granted_with_its_lease 2, test_the_store_command_and_a_start 1, test_what_still_stops_a_start 1, test_what_stops_a_start 2

## Size
Outside tests 7 files, 350 and 74 lines added and removed; tests 17 files, 640 and 79. The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/evaluation_policy.py: SHA-256 d338cbc9e76922f8b3a8de50bc96098c35c1a31afefbf824524d1fcfaf8ed139, 31461 bytes, 526 lines, numstat 1 0
src/aieos_bootstrap/launcher.py: SHA-256 ea6e87d90c75ff04dd6c78e6d76275f20d622bd842aff0aeccd5bf1e532fb7be, 178852 bytes, 2778 lines, numstat 37 22
src/aieos_bootstrap/mcp_server.py: SHA-256 889bd2c92daf99a8b023028da0ea5aa2633e267bac67284b7b0f8acf479ab83e, 30388 bytes, 579 lines, numstat 7 6
src/aieos_bootstrap/project_parts.py: SHA-256 60f9119b6d63da0bb9cb32664783bc45f3b47198b545075dccb79a39b48bf9af, 13267 bytes, 219 lines, numstat 219 0
src/aieos_bootstrap/project_rules.py: SHA-256 9bd1cc1c11c6dca3ff19ad44f402eefd3e4d51da68073d244e1a6aeece74026e, 27518 bytes, 410 lines, numstat 64 30
src/aieos_bootstrap/stale_trigger.py: SHA-256 b456d1aef363d6ca405b629b8b232a2952554a4abedf6d7e823361514090f4ab, 12636 bytes, 198 lines, numstat 3 3
src/aieos_bootstrap/startup.py: SHA-256 d7ad4a4123839b3eaea7e31a59bd1951d64a23b89ee32a197f4756c80703ec66, 34615 bytes, 573 lines, numstat 19 13
tests/integration/test_resume_log_inputs_repo.py: SHA-256 aa961b33cd52b15d2b3a90039cb5499c82bb8bdd8bf256442567422fc94cc654, 5005 bytes, 85 lines, numstat 1 1
tests/integration/test_startup_repo.py: SHA-256 32633bad5fe22f4de339a0e75af88df0947778c658cdbd8a88d5ca2be6b6b8f6, 5046 bytes, 105 lines, numstat 22 10
tests/integration/test_writer_files.py: SHA-256 15c5d9865f3092729c88368171ba3a2e89cdba190f2813cdcb77238031d92b4c, 145259 bytes, 2447 lines, numstat 1 0
tests/unit/test_base_inputs.py: SHA-256 e5f53e4e240c2e1cb95014e0a9dd57aa133a95316f419beca661ee46181c0e8a, 66400 bytes, 1138 lines, numstat 3 3
tests/unit/test_cli_launch.py: SHA-256 88908254d4677ed494d3ef2586efc5ebbd7633841d92fe77cbec68b5660b62e9, 100229 bytes, 1656 lines, numstat 9 6
tests/unit/test_cli_run.py: SHA-256 7a2fb67aebc1dc8f048a218beaac7b41577417ab4d996f5c60f09c8ee2c68920, 115891 bytes, 1883 lines, numstat 27 7
tests/unit/test_evaluation_derive.py: SHA-256 8fc4b913d1a392c7290e9c00cd6ed3cacb0cf49b3bb33d9ec2d5b588c5fac8b3, 16229 bytes, 331 lines, numstat 2 2
tests/unit/test_evaluation_policy.py: SHA-256 ce9f3ca329c443715fdbe9377f2f0afd432dde9967e40b610be318034695a368, 42626 bytes, 722 lines, numstat 1 0
tests/unit/test_evaluation_sources.py: SHA-256 c02d417ff8e41f6d22ff22bf1405f4f7522c08f1b20b4c494f26779ac2e73cc8, 119519 bytes, 1911 lines, numstat 4 4
tests/unit/test_launcher.py: SHA-256 0e56736a45edf6157ef8d9e8b162f7a4946561e5347e0ddbfe0c3bd71d7d0ce4, 115765 bytes, 1922 lines, numstat 51 5
tests/unit/test_launcher_engine.py: SHA-256 5a8d9497aaebeb2ab96a38c60e5372804bb6ea4d8d1e0adf6d2cbeeb484543d2, 3619 bytes, 62 lines, numstat 8 4
tests/unit/test_mcp_server.py: SHA-256 be835228a621fc8bad23ae8cd78b81c83cc5de62cf84f652a5bc805ecb292afe, 44591 bytes, 769 lines, numstat 1 1
tests/unit/test_mcp_server_work_order.py: SHA-256 83928fa22316d6dc2fb9edcb9e1ef5e11f6aadcd773914331550903f04378784, 30929 bytes, 566 lines, numstat 6 2
tests/unit/test_project_parts.py: SHA-256 d9e1942e692eaf42b2434027e726aed0a6d609c3e5da547fcfe051fad6315a0f, 26566 bytes, 389 lines, numstat 389 0
tests/unit/test_project_rules.py: SHA-256 0620fb8d8034a7868ad2ddb820d380629de59503be4b5f7ca0d8649c7417b428, 30083 bytes, 404 lines, numstat 57 22
tests/unit/test_resume_log_inputs.py: SHA-256 a659b43a316a7d1939b5ce2017c814f04965fb165b88af86a3f4fc73867c97d7, 43932 bytes, 773 lines, numstat 7 5
tests/unit/test_startup.py: SHA-256 c38da0034162e6c6496f4bfd3c7997c687720165f2594c359a34e3e62fe00eae, 74533 bytes, 1411 lines, numstat 51 7
Commit scan (the push check): 974 and 30 added lines, 0 hits.
Rule and lint runs on the commits: deterministic_rule: files 392, changed paths 24, findings 0; OPS-003: files 392, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-398, commits 2, paths 24, failures 0.
Suite, one module per run, in a clone of the commit:
clone p405/commit398m/taken/r1/w HEAD 68e21dbe29f94c2ce4576827fb7545f61d67de60
GROUP unit: modules 154, tests 5145, modules not exit 0: 0
GROUP integration: modules 58, tests 358, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 53239306025 and aieos-native run 53239306011, success; the read by script ended "mismatches: 0" (172 of 172), against a table written before the push. G0 detect: task TASK-398 contract commit 6dc411f3b1f8607219ca8a4dcc2db7412b376274 base 8af017dc8519437421826658498456c0e92653a0; G0 scope: task TASK-398, commits 2, paths 24, failures 0; GOV-003 evaluator change: yes (24 of 24 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 24 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 392, changed paths 24, findings 0; OPS-003: files 392, findings 0; replay: event logs 1, decision records: 46, replayed and passed: 43, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5145 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0100: taken in part: the rules by component, as a mark on a part. A rule by component tags in another project's rules stays refused.
- DEF-0237: taken in part: its three points on the walk. Its first list stays open.
- DEF-0265: taken in part: startup.py, test_startup_repo.py and the sentence on a list in brackets. New: startup.py :387, PR :8, resume_log_inputs.py :47 to :50 and :279 to :281.
- DEF-0271: taken in part: the declaration, src as a link or a submodule, two docstrings, the message on a missing store. Still open for tasks 6, 7 and 8, with two messages that help nobody find the fault.
- DEF-0273: taken in part: the bytes of a Work Order, the folder names and the two docstrings. The launched session is pieces A and C.
- Every other open item the contract lists (DEF-0030, DEF-0031, DEF-0065, DEF-0077, DEF-0078, DEF-0084, DEF-0090, DEF-0092, DEF-0093, DEF-0101, DEF-0105, DEF-0131, DEF-0139, DEF-0165, DEF-0168, DEF-0185, DEF-0194, DEF-0195, DEF-0213, DEF-0233, DEF-0248, DEF-0254, DEF-0256, DEF-0269, DEF-0274): not taken, for the reason given there; nothing changed but the one entry of the list of evaluator files that DEF-0185 speaks of. None is done whole, none is unrelated. DEF-0256 has a word in the commit of this page: context_compiler.py says "characters" of a bound that is now in bytes.

## Running totals
Open items at this acceptance 74 (blocking 0); this task opens and closes none. Accepted limits of this task 2. TASK-398 is the fifth accepted task of batch 39; the count of the batch stands at the end of this page.

## The landing
By D-12191: one push of the two commits to main, from 6dc411f3b1f8607219ca8a4dcc2db7412b376274 to 68e21dbe29f94c2ce4576827fb7545f61d67de60, a fast-forward, no force; the local main followed by fast-forward. Main's CI at it: aieos-checks run 53242229522 and aieos-native run 53242229511, completed, success; the read by script ended "mismatches: 0" (139 of 139 checks, against a table written before the push): "GOV-003 evaluator change: yes (24 of 24 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 24 changed paths are owner-kept", "replay: event logs 1, decision records: 46, replayed and passed: 43, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 392 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5145 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped; the seven tests that replay records were looked for by name and are among them. So main's part of AC9 is met.
**What holds from the landing on.** A project that states risk rules of its own gets no class from `aieos run` and no start until its policy file says which parts it has, or `parts: []`. An unknown key at the left edge of a policy file is refused, in this project too, whose file holds none. Nothing that is read from this project's policy file changes. No launch follows, and no software task is granted in another project before task 6 of piece B.
Slips after the acceptance: two messages held one sentence beside two reading calls each; the guard refused the second call of each, and neither was sent again. None in the chain of the landing. They changed nothing.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0).

## The count of batch 39 (master plan section 6 point (6) (c) with revision 24)
Batch 39 is TASK-387, TASK-388, TASK-392, TASK-393 and TASK-398. The script is count_batches_3.py in the folder records-route of the self-build's working folder (AIEOS-REG0-lite): the kept count_batches_2.py with two faults mended that no earlier batch met. That one reads log lines of the year 2026 alone, and it does not know the commit that recorded the acceptance of TASK-393, whose subject begins with "State". For batches 15 to 38 both print the same; the two older scripts stay as they are. The end is the commit that holds this page, so the count was made in a scratch clone on a commit with the same item files; only the end id in the print is that clone's:

```
batch 39 (ended): tasks TASK-387 TASK-388 TASK-392 TASK-393 TASK-398
  start ed279b852442 end 6043839c6300
  count at start 74; count at end 119 (open 74 + entries 45 + dropped 0); rise 45; rise without entries 0
    entry: DEF-0042-spe: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0065-the: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0090-a-c: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0100-the: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0100-the: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12161): the rules by compon
    entry: DEF-0100-the: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0120-cha: - 2027-01-01 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 8; decided by: decision agent (A41,
    entry: DEF-0131-the: - 2026-12-31 (session 4f6b121c; twelfth real run, docs/runs/twelfth-real-run-result.md; decided by: 
    entry: DEF-0131-the: - 2026-12-31 (session 4f6b121c; thirteenth real run, docs/runs/thirteenth-real-run-result.md; decide
    entry: DEF-0131-the: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12123 and D-12124): for the
    entry: DEF-0137-the: - 2026-12-31 (session 4f6b121c; twelfth real run, docs/runs/twelfth-real-run-result.md; decided by: 
    entry: DEF-0137-the: - 2026-12-31 (session 4f6b121c; thirteenth real run, docs/runs/thirteenth-real-run-result.md; decide
    entry: DEF-0194-the: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12087 and D-12088): the wor
    entry: DEF-0237-tes: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0245-the: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12161 (7), D-12162 (5) and 
    entry: DEF-0254-a-f: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12087 and D-12088): task 4 
    entry: DEF-0254-a-f: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0254-a-f: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12098, D-12100, D-12102, D-
    entry: DEF-0254-a-f: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12161): the file at the roo
    entry: DEF-0256-fou: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12087 and D-12088): done wi
    entry: DEF-0265-fiv: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12087 and D-12088): task 4 
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12098, D-12100, D-12102, D-
    entry: DEF-0271-aie: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12161): point (4) of the en
    entry: DEF-0271-aie: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12168, D-12170 and D-12171)
    entry: DEF-0271-aie: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12174, D-12176 and D-12177)
    entry: DEF-0271-aie: - 2027-01-02 (session 4f6b121c; decided by: decision agent (A41, A51), D-12179, D-12180 and D-12181)
    entry: DEF-0271-aie: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; TASK-387, docs/runs/TASK-387-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12066, D-12089 and D-12101)
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12107): the papers of the f
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; twelfth real run, docs/runs/twelfth-real-run-result.md; decided by: 
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12115 and D-12116): the pap
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; thirteenth real run, docs/runs/thirteenth-real-run-result.md; decide
    entry: DEF-0273-a-l: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12123 and D-12124): the own
    entry: DEF-0273-a-l: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12126 and D-12127): the thr
    entry: DEF-0273-a-l: - 2027-01-01 (session 4f6b121c; TASK-392, docs/runs/TASK-392-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12136): the papers of the f
    entry: DEF-0273-a-l: - 2027-01-01 (session 4f6b121c; the fourteenth, fifteenth and sixteenth real runs, docs/runs/fourtee
    entry: DEF-0273-a-l: - 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision age
    entry: DEF-0277-two: - 2026-12-31 (session 4f6b121c; TASK-387, docs/runs/TASK-387-acceptance.md; decided by: decision age
    entry: DEF-0277-two: - 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12144 and D-12145): a third
DONE count
```

By revision 24 an entry counts only if it records a new finding, and in doubt it counts. Of the 45 entries 13 count, as ruled (D-12192): DEF-0254 one (TASK-388); DEF-0256 one (this task); DEF-0265 two (TASK-388, this task); DEF-0271 four (TASK-388, D-12104, D-12181, this task); DEF-0273 four (TASK-387, the twelfth real run, TASK-392, D-12136); DEF-0277 one (D-12145). The other 32 move a date, give a status, report progress, or tell of a known gap met again or of code that never came to main.
So the rise is 13 (74 open at the start; 74 open plus 13 entries at the end; dropped 0). The rise that the script prints counts all entries. The accepted limits of the five tasks are left out (revision 14). No item was opened or closed in the batch, so nothing owed is paid. Owed in all: 200 plus 13 is 213, against 74 open. Because more is owed than items are open, no clean-up task has to come first (revision 24); the order of the work is that of docs/plan/v0.2-plan.md.
