# TASK-369: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11851. Not the owner's acceptance. Effect: advisory. Bound to the commit f790b152add0831592b509cd1d0f2b55636c17e6 on the branch task/TASK-369 (two commits on main 3891f3d2e2085be7db35f6d9bb4945ba7f13a910: c830d17346d6672a17ed8bf7df42924c0ee407d3 and its mend) and to the contract docs/tasks/TASK-369.yaml (base_commit 6fd238b71f742868b690b455d75395de8238782e). Risk high (src/**, tests/**); owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent's review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the other-model review.

## What the task did
- DEF-0235: a start is refused when the event log was cut or changed below the watermark, or when the watermark row is out of form. Until now no command could end that state. `aieos readopt --root <path>` shows the state, the length and the SHA-256 of the log, and writes no content; with `--adopt <that SHA-256>` it takes the log as the new watermark and records the act in the log.
- In plain words: it does not repair or explain anything. It cannot say what was cut or changed, what a cut removed stays lost, and the lines it takes are not verified. It is refused inside a runtime. It was not run on this project's own log.

## What the runner showed
Task branch: aieos-checks run 52299933329 and aieos-native run 52299933313, success; the read by script ended "mismatches: 0" (86 of 86). G0 scope: task TASK-369, commits 2, paths 9, failures 0. OPS-002 paths: 0 of 9 changed paths are owner-kept. No changed path under .github/.

## Slips and stops of this task
- D-11846 and D-11847 (2): a sentence beside a tool call, twice while the contract and its push were prepared; the second is transcript line 13821.
- D-11849 (8): two shell searches whose pattern held an interpreter's file ending (lines 14729 and 14871); they only read or wrote in scratch.
- After D-11850, while this page was prepared: a sentence beside a call that only read a file (line 15834), and a third search of the kind above (line 16041), which only read. The request for this acceptance (line 16255) was sent after a compaction (line 16172) without the reading that the rules ask for first; it had been written before the compaction. After D-11851 (2) had asked for the search tool with no exception, a fourth search of that kind held the file names pushcheck.py, localdocs.py and ciread.sh (line 16418); it only read.
- After the landing, while its records were prepared: a sentence beside a call that ran a trial in scratch (line 16712).
- One hold: the reviews of the first commit found that the docstring of the parser did not name the command although it says that anything else is refused (AC7), and that a sentence said more of the check after the append than the check does. The push was not asked for, and one mend was made. The whole suite had not been started on the first commit.
- D-11848 forecast that the base-tests step would run the new test file; it does not (corrected in D-11849 (9), before the push).

## The criteria
- AC1: met. startup.py :288 to :314 (_readopt_state, readopt_view), cli.py :1224 to :1256. test_startup.py test_readopt_view_gives_each_state_and_writes_nothing (seven states, with count, length and SHA-256); test_cli_readopt.py test_the_display_of_each_state and test_json. "Writes nothing" is about content: see L-D.
- AC2: met. startup.py :343 to :379, cli.py :1233, writer.py :434 to :435 (the guard, which stood before). test_cli_readopt.py test_the_arguments_of_the_adoption and test_nothing_to_adopt_exits_0; test_startup.py test_readopt_takes_only_the_log_whose_digest_was_given, test_readopt_says_when_the_writer_found_another_log and test_readopt_tells_a_missing_store_from_a_missing_row.
- AC3: met. Exit 1: test_inside_a_runtime, test_the_display_refuses_what_cannot_be_adopted, test_a_refusal_exits_1, test_an_answer_out_of_form and test_a_raise; in the core test_readopt_tells_a_missing_store_from_a_missing_row, test_readopt_does_nothing_or_refuses (no row, a damaged log) and the two tests of a changed log. Exit 2: test_usage_errors, 15 forms.
- AC4: met. startup.py :119 to :122; test_the_findings_of_a_refused_start_name_the_command. In recover only a comment changed.
- AC5: met. test_writer_files.py test_the_command_takes_a_cut_log_as_it_stands, over the writer's real log and store; since the mend it also compares the bytes of the store before and after the display.
- AC6: met. The base's failing tests are below, each named by AC6 or a user of the stand-in writer it names.
- AC7: met at the mend. Only the nine files of the write set changed; the suite, one module per run, passes in a clone; the scans, bandit and pyflakes are clean; the branch CI succeeded and names TASK-369. The first commit did not meet the first sentence of AC7. One printed finding, not a docstring, can say too much in a rare case: R2 W11 below.
- AC8: met. Both briefs ask the four questions of D-11784 (3). Both reviews answer no to each for the tests and for the end of the process; R1 notes that the command with --adopt writes the log and the watermark, which later starts read: that is its purpose. Tests run and skipped are in Evidence; the limits are below.

## Reviews of the evaluated commit
(R1) other_model_review, agent-af9b178f91d6546cd, claude-haiku-5-5: 12 findings. (R2) decision_agent_review, agent-a51fd561686c3d6da, claude-opus-5-6: no B, 1 U, 14 W. Each names the commit. Neither ran code.
The two reviews of the first commit c830d173 (agent-afac1e1d5ecfb8e72, claude-haiku-5-5; agent-a7bb510be9162f643, claude-opus-5-6) lapsed with the mend. The holding findings were U5 of the second (the parser's docstring) and U3 of the second with F1 and F4 of the first (the sentence on the check after the append). The mend names the command there, and says that only the event_id of the added line is compared. Not mended by D-11849 (3): the types of the core's answer, the stand-in that does not enforce the guard, a test that compares with the program's own constant, and texts of the contract.

## One state for each finding
R1 classes points 1 and 3 B, and 2, 4 and 5 U. The classes ruled in D-11851 (neither B stands): U: R1 2, R1 5, R2 U1, R2 W11; no defect: R1 4; W: all the others. None of the U points is in a sentence of the docstrings of this commit, and D-11849 (10) rules out a second mend for wording.
- R1 1, R2 W2: the check after the append compares the event_id of the added line, not the rest of it. True; the code is that of TASK-300 and stood at the base. A program outside AIEOS that rewrites that one line in the short time between the append and the second read gets its own line under the watermark. Ruled in D-11849 (4). L-A.
- R1 2 (U): limit (3) of the contract and the limit in specification 7 section 3 say that a change after the core has read the log leaves the watermark unchanged. For a change after the second read the watermark is set to the log that was read. True; startup.py limit (11) says it rightly. L-B; the specification is corrected in the revision that follows the records.
- R1 3, R2 W6: the display opens the store for writing and takes its lock; SQLite may then roll back a journal that a stopped process left. The lock: true. The journal: read in the writer's docstring, not measured. L-D.
- R1 4: a refusal of the writer does not say whether the record stands. No defect: in that branch (startup.py :366 to :367) nothing was appended, and the docstring speaks of refusals that follow the append.
- R1 5 (U): specifications 7 and 1 still say "not built". True until the specification revision that follows the records, which corrects them.
- R1 6, 7, 8 and 9, R2 W12 and W13: test strength, and a form check that only the command makes. For R1 7: the core refuses a damaged log with the re-adoption in test_readopt_does_nothing_or_refuses. L-G.
- R1 10: a wrong SHA-256 on a project with no store gives "changed". True; both are refusals with nothing written. No action.
- R1 11: --json prints the state's short name. True; it is the core's answer, as the test shows. No action.
- R1 12, R2 W14: the message of the mend does not name two moved citations and one removed blank line, and says "without the watermark" shortly. True; the message is not rewritten.
- R2 U1 (U), R2 W1: limit (3) of the contract names too few causes: an append of another aieos command between the append and the second read, and a stop of the process, also leave the record with the watermark unchanged. True; it fails closed, and startup.py limit (11) says it. The contract is not edited. L-C.
- R2 W3, W4 and W5: comment lines of the contract. LOOSENS names only a log that was "cut or changed", but the command also takes a log held back by a line without its submission row, and replaces a row out of form; "that was shown" means that the SHA-256 is the same, not that someone looked; and the sizes are those of the trial. True; stated here.
- R2 W7: a store of an earlier form, or an empty store file, gives only "a step raised ValueError" and exit 1. True. L-F.
- R2 W8, W9 and W10: three sentences that can be read in two ways (limits (11) and (9) of startup.py; cli.py :76 to :77). Wording. DEF-0265.
- R2 W11 (U): the finding "the watermark is unchanged" can be untrue in one case: a log held back by a line without its row, whose row is recorded between the read of the state and the append; the writer then moves the watermark with the append (writer.py :861 to :876), and a later failure still says "unchanged". True by reading, not reproduced; the wording stood at the base, and the answer is a refusal. DEF-0265.
From the reviews of the first commit, for the contract only: limit (5) does not name a missing store (F6), and the 280 test lines are the trial's (U4).

## Accepted limits (each "Blocks v0.1: no")
- L-A: only the event_id of the added line is compared. No: it needs a program that writes the project's local folder at that moment, and such a program can write the store too, which startup.py limit (2) names as not guarded. Not fixed here: it would change accepted code in a way the contract does not name (D-11849 (4)).
- L-B: a change of the log after the second read is not seen, and the answer is "done". No: the next start compares the log with the watermark; a cut or a change of the bytes it covers is refused, and lines added past it are treated like any later line. Not fixed here: only a tamper-evident log or a lock that every program respects would close it.
- L-C: a stop of the process before the watermark is set, a fault of the store after the append, or another append or a change of the log that the second read finds, leaves the act's record in the log with the watermark unchanged (one exception: R2 W11). No: nothing is adopted, and the command is called again with the new SHA-256. Not fixed here: it needs the append and the watermark in one transaction, a design of its own.
- L-D: the display takes the store's write lock and can fail when another process holds it past the default wait of the sqlite3 module; opening the store may roll back a journal left by a stopped process. No: it changes no content, as for the other commands that read the store. Not fixed here: writer.watermark_state is shared, and no code of writer.py is in the task.
- L-E: the lines taken are not verified, a task.submitted line among them needs no submission row afterwards, so the next start can release the lease it names; the command cannot say what was cut or changed; and the check of the runtime reads environment variables that a determined agent can choose. No: it is an explicit act that is recorded in the log, and the starts check as before. Not fixed here: only a tamper-evident log closes it (DEF-0213).
- L-F: a damaged log, a project without a store, a store without a row and a store of an earlier form are not mended, and the last gives only the name of the error. No: each is refused with nothing written. Not fixed here: AC3 asks for the refusals only.
- L-G: the test points of R1 6 to 9 and R2 W12 and W13, and the types of the core's answer. No: the test over the real log and store covers the path of a cut log from the refusal to the next start. Not fixed here: a test point alone makes no new commit (D-11849 (10)).
Count of accepted limits of this task: 7.

## The base test failures
GOV-003 base tests: 5563 run, 10 failed, in a step that reports and does not fail the run. Nine tests, all forecast by name before the push:
- Named by AC6: test_cli test_imports (the module), test_cli_init test_the_other_commands_still_parse and test_execution_status test_the_cli_docstring_and_usage (the command); test_startup test_readopt_says_whether_the_record_stands (two sub-tests, 'refused' and 'set raises') and test_readopt_refuses_arguments_out_of_form_and_an_append_not_made (their stand-in appends take the new keyword).
- By the stand-in writer of test_startup.py, which AC6 names and which takes the new keyword: test_readopt_after_a_refusal_appends_the_observation_and_sets_the_mark, test_readopt_while_held_back_counts_only_the_uncovered_lines, test_readopt_of_a_malformed_row_counts_every_line and test_readopt_refuses_a_line_written_between_its_append_and_its_read.

## Size
Outside tests 3 files, 151 added and 32 removed lines over both commits: cli.py 81 and 8, startup.py 67 and 21, writer.py 3 and 3. The contract's comment says 137 and 28, which the first commit held; the mend added the rest, allowed by name in D-11849 (6). Tests: test_writer_files.py 76 and 6, test_cli.py 2 and 1, test_cli_init.py 4 and 5, test_cli_readopt.py 141 and 0, test_execution_status.py 2 and 2, test_startup.py 79 and 3; in all 304 added and 17 removed.

## Evidence
src/aieos_bootstrap/cli.py: SHA-256 338a8e006822bab6df8580de707c748995d1a872825c0f79076c3cf34b20bb52, 87421 bytes, 1391 lines
src/aieos_bootstrap/startup.py: SHA-256 b9c9f207fbebc140e6717366e080be63b9188266454cf9c481d5a79e58a9a8b3, 32659 bytes, 545 lines
src/aieos_bootstrap/writer.py: SHA-256 74354913dd39e31237dfd11d4172900b7bb2061e9c3bc4bb6692e7a5054d6991, 105238 bytes, 1928 lines
tests/integration/test_writer_files.py: SHA-256 7b5b61c52c990af3a1b8b058c9ee630bd5c2c025c402586d08211b8f9560fa05, 130566 bytes, 2219 lines
tests/unit/test_cli.py: SHA-256 3ac91acf83688b1dc499d63d08485c91812df93800b3f584edc9d8fc1e57add4, 27390 bytes, 508 lines
tests/unit/test_cli_init.py: SHA-256 d13f3b9a7b580c2b2f05238310af7e2fbe87c5ec46220bec580875eb9820bffd, 18630 bytes, 368 lines
tests/unit/test_cli_readopt.py: SHA-256 8b347bec825b9d5b700f1c50e254d400e3f531f4240a262ca1626a8ff5067abd, 7942 bytes, 141 lines
tests/unit/test_execution_status.py: SHA-256 8b7d29a13e9379ff8cb0f1f3cd2a1f2d2676240bb525a94b670cb0c6fdb5bb8b, 28162 bytes, 548 lines
tests/unit/test_startup.py: SHA-256 41e72f19685786e19b5ab80cd3764de9ce323b7437884e9b324a50a45bad9c55, 69191 bytes, 1320 lines
Commit scans (the push check): 435 and 40 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 377, changed paths 9, findings 0; OPS-003: files 377, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0 (PyYAML is this machine's build, not the workflow's file); local G0: commits 2, paths 9, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD f790b152add0831592b509cd1d0f2b55636c17e6
GROUP unit: modules 146, tests 4985, modules not exit 0: 0
GROUP integration: modules 56, tests 337, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-369 contract commit 3891f3d2e2085be7db35f6d9bb4945ba7f13a910 base 6fd238b71f742868b690b455d75395de8238782e; G0 scope: task TASK-369, commits 2, paths 9, failures 0; GOV-003 evaluator change: yes (9 of 9 changed paths); OPS-002 paths: 0 of 9 changed paths are owner-kept; INV-001 verdict pass; INV-002 verdict pass; INV-004 verdict pass; deterministic_rule: files 377, changed paths 9, findings 0; OPS-003: files 377, findings 0; conformance base run: outcome pass; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5563 run, 10 failed, tests from 6fd238b71f742868b690b455d75395de8238782e, src from f790b152add0831592b509cd1d0f2b55636c17e6; tests run and skipped: unit_test 4985 run, 1 skipped; integration_test 337 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0235: done; closed with the records of this task; a specification revision with its own decision then brings the specifications to "built".
- DEF-0265: one dated Log entry: the text points this task took (the comment on step 0 in startup.py, the usage line of --by, the citations of launcher.py and startup.py in test_writer_files.py), the new point of R2 W11 (read, not reproduced) and the wording points R2 W8 to W10, for the next task that changes startup.py or cli.py. It stays open; status and Blocks unchanged.
- DEF-0213: one dated Log line: the point of L-A, read, not reproduced (D-11849 (4)). Status and Blocks unchanged.
- The other items of the contract's list: not taken, for the reasons given there; none changed, but for one line citation in DEF-0030, brought up to date with the records.

## Running totals
Items opened 0, closed as done 1 (DEF-0235), dropped 0. Accepted limits of this task 7 (L-A to L-G). TASK-369 is the first accepted task of batch 36.

## The landing
By D-11852: one push of the two commits to main, from 3891f3d2e2085be7db35f6d9bb4945ba7f13a910 to f790b152add0831592b509cd1d0f2b55636c17e6, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52303282979 and aieos-native run 52303282830, completed, success; the read by script ended "mismatches: 0" (86 of 86 checks). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 4985 run, 1 skipped; integration_test 337 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 72 (before 73); items that block v0.1: 0 (before 0).
