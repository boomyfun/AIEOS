# TASK-354: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11668. Not the owner's acceptance. Effect: advisory. Bound to the commit 06637fc23a175cae8cba5024bf62e1e14b473042 on the branch task/TASK-354 (four commits on main 7624744a7d581b0f4e6ad5f8b8cc1727cce600bd) and to the contract docs/tasks/TASK-354.yaml (SHA-256 66d9fb05f2ca908ef26a4ae5331e8e1cc21dbd73031f74fc9a78ff4f38fac3a9). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## What the task did
The claims of scope drift that no review has closed are computed and shown at each start, and `aieos scope-review` lists them and closes them under a decision of the decision agent. No first review has been made, so nothing is judged yet and the start's line says so.

## Slips and stops of this task
- The first code commit's push was held for findings and mended before any push (D-11658, D-11659).
- The push of the second commit was held for a doubt about a one-paragraph trailer and mended (D-11660, D-11661, D-11662).
- After a compaction one released step stopped on the re-read gate; the reading was done and the step repeated as released (D-11659).
- A request's Write and its Agent call stood in one message twice (D-11663 (2), D-11666 (2)); no effect.
- One scratch call edited a script with sed, removed an empty scratch folder and ran the script again (D-11665 (1)).
- A compaction was called "a fresh tool list" in a request (D-11664 (1)).
- The second review of the fourth commit left out four of the brief's nine questions, and the request and the page reported it as if it had answered them (D-11667 (1), (2)); a further review was run.

## The criteria
- AC1 to AC7: met. Tests in tests/unit/test_scope_review.py; questions (a) to (c) (no claim left out or closed, no record that should not count, nothing written without a decision id, beyond the stated limits) answered by review A and review C of the fourth commit; review B did not re-assess them.
- AC8: met. Every new test passes and each needs the new module; 38 mutants, 37 killed by a named test; "several-tasks" survives and changes no outcome (with two tasks scope_drift returns before any contract; D-11657 (6)). Two forms are untested. Review A W1: no test pins where a merge's policy and workflow are read; the code reads them at parents[0] (scope_review.py :180, :182), and the tests of commits that are no merge hold that. Review A W3: no test gives an approval of another task, so dropping the task-id test at :153 would survive; the dropped test could only add claims, because another task's approval names another contract hash, which gives "no contract". See limits.
- AC9: met. The diff, read whole by the decision agent at each commit, changes the nine paths only.
- AC10: met, by Evidence below.
- AC11: met, by Evidence below (branch CI).
- AC12: met by Reviews below, with the dated entry on DEF-0030 and the limits. Review A (not independent) and review C (the other model) each answered the questions (a) to (i). Under (a) review C did not check AC8 to AC12, which are test, CI and count items shown by Evidence, and it ran neither tests nor lint, which ran by machine.

## One state for each finding of the reviews of the fourth commit
Reviewers: (A) agent-a2368ab1de70bc71d, claude-opus-5-6, decision_agent_review; (B) agent-a3aa89fc432e35fe7, claude-haiku-5-5, other_model_review; (C) agent-a40c49766f4503818, claude-haiku-5-5, other_model_review. All three first lines name the commit. A is of the decision agent's lineage and is not independent. Review C: C1 (U: scope_review.py :29 to :30, "the first goes only to that log", while the writer also moves the local store's watermark row, writer.py :445): the sentence states the condition of the append (the log must still be the one read, AC4), which is true, and the move of the row is append_event's own, made only when its conditions hold (writer.py :861 to :876); ruled W and not untrue (D-11668 (2)); accepted limit L-G. C2 (B: a missing limit, one review of a range is a weaker act than a decision for each commit): specification 4 section 7 item 2 states it among its limits (:83) and the module cites that item; the contract's limits and the docstring do not repeat it; ruled no defect (D-11668 (3)); accepted limit L-G. C3 (B: a record that does not count but holds the record id scope-review-<commit> makes a review of that commit refused as "reviewed"): so at scope_review.py :310 to :313; it refuses and passes nothing, such a record sets no start, so a review of a later commit still takes in the claim, and specification 2 section 6.2 says that the command refuses a record id the log holds, so that a commit is reviewed once; ruled no defect (D-11668 (4)); the command cannot write such a record; accepted limit L-G. C4 (W: refers_to is checked only with claims), C5 (W: the paragraph count differs from git's on a whitespace-only paragraph, which only adds a claim), C6 (W: limit (4)'s "one Git process for each" speaks of the line read-back only): accepted limits L-G. The reviews of the third commit are ruled in D-11664 (2) to (10) and carried out by the fourth.
- A U1 (contract comment "at most 460 changed lines"): true, the count is 466; D-11661 (10) allowed up to 480 and the limit is 500. A comment of the contract; not edited. Accepted limit.
- A W1 (the merge test does not pin where a merge's policy and workflow are read): test strength; accepted limit.
- A W2, B (e) third test (the workflow test asserts paths, not why): test strength; another test kills the forms named; accepted limit.
- A W3 (no approval of another task in a test): test strength; accepted limit.
- A W4, B (d) second point (the merge sentence reads oddly and does not say that a merge naming no task is judged as "no task"): wording; accepted limit.
- B (g): the lint step was not run by the reviewer; it was run by machine (Evidence).

## Known limits of the contract
(1) to (16): stand. Tests: (8) test_why_a_contract_gives_nothing; (11) records check refusal: no test of its own seen; (12) test_a_run_that_stopped_between_the_lines_can_be_repeated; (14) test_a_line_that_cannot_be_read_is_refused; (15) by hand records in Base.by_hand (hash and refers_to only). (2) test_the_command; (4) test_no_more_than_the_judged_bound and test_a_start_beyond_the_read_bound, for the two bounds; (5) test_the_first_review_only_sets_the_start; (6) test_nothing_is_judged_without_a_review and test_the_start_lines. The others: no test of their own.

## Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the reviews and the branch CI)
- L-A: only the first-parent line is judged; a merge is judged by its changes against its first parent, so how a side commit names its task, and a change a side made and undid, are not seen (specification 4 section 7 item 2; D-11664 (2)).
- L-B: the reason "outside the write set" speaks of all changed paths while the listed paths leave out the non-task ones (D-11664 (5)).
- L-C: a claim path with a non-ASCII character can, on a legacy code page, leave `scope-review --by` with both lines appended, nothing printed and exit 1; cli.py states the limit for the command line in general (D-11664 (10)).
- L-D: a review line with "corrects" counts (D-11659 (4)); the count of commits that only an unapproved contract holds is shown, not recorded (D-11659 (6)); a raise after the writer's line gives no appended id, and a commit that can never be parsed keeps a review refused within the read bound, both failing towards refusing (D-11659 (7)).
- L-E: "no contract" is the reason also for a contract file that cannot be read (D-11661 (7)); the claims are computed between the start's two log reads, so a change of the log meanwhile gives the start's "inputs" refusal, which is so by launcher.py :209 to :211 ("a change between the reads gives execute's 'inputs' refusal, which fails closed"), and the line judged is refs/heads/main whatever base a start takes (D-11661 (8)).
- L-F: scope_review.py has lines over 120 characters; a whitespace-only first paragraph gives an extra claim; a claim line can name a task for an out-of-form trailer; cli.py prints the bare reason word; the log stand-in makes the hash comparison itself (D-11664 (10)); A U1 and A W1 to W4 above.
- L-G: the points C1 to C6 of review C of the fourth commit (above).

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: the second task of the caller is done). Dated entry below.
- DEF-0265: open (not taken as a criterion); it takes new points, dated entry below.
- DEF-0042 (4), DEF-0050 (5), DEF-0055 (5), DEF-0056 (5), DEF-0059 (5), DEF-0071 (5), DEF-0101 (3), DEF-0105 (3), DEF-0131 (3), DEF-0168 (5), DEF-0185 (3), DEF-0233 (5), DEF-0237 (3), DEF-0248 (5), DEF-0256 (3), DEF-0269 (5): open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed):
67 11 src/aieos_bootstrap/cli.py
25 0 src/aieos_bootstrap/launcher.py
363 0 src/aieos_bootstrap/scope_review.py
3 1 tests/unit/test_cli.py
2 1 tests/unit/test_cli_init.py
2 1 tests/unit/test_execution_status.py
4 2 tests/unit/test_launcher.py
7 4 tests/unit/test_launcher_gone.py
534 0 tests/unit/test_scope_review.py
Outside tests 3 files, 466 changed lines (limits 8 files, 500 lines; the contract's estimate 460, raised to 480 for the mends).

## Reviews
Three of the evaluated commit. (A) decision_agent_review (agent-a2368ab1de70bc71d, claude-opus-5-6): the brief's questions (a) to (i). (B) other_model_review (agent-a3aa89fc432e35fe7, claude-haiku-5-5): it left out (a), (b), (c) and (h), and it read the third commit's scope_review.py, which its brief did not list; it is not counted alone for AC12. (C) other_model_review (agent-a40c49766f4503818, claude-haiku-5-5), released by D-11667: the brief's questions (a) to (i), each under its letter; under (a) it did not check AC8 to AC12, it ran nothing, and it did not verify the docstring's sentence on refs/replace. One push 2b was used (the fourth commit, D-11664); there is no push 2c.
property_test: no property test exercises this change, so it gives no evidence about it.

## Evidence
By machine at the evaluated commit:
src/aieos_bootstrap/cli.py: SHA-256 aa7bac8696292c92f568b7d7dbc81c842964f157e50ba546cce1d17551529914, 82648 bytes, 1318 lines
src/aieos_bootstrap/launcher.py: SHA-256 453145536b7c49405cc9d2e9ed49f1005dee9302d61ac25a6a89a8dd5b05f586, 170263 bytes, 2650 lines
src/aieos_bootstrap/scope_review.py: SHA-256 d707a30b8bf63d57502e2a66aca0ff3c6fa16aefa83cb9bcf201e054f3784443, 19070 bytes, 363 lines
tests/unit/test_cli.py: SHA-256 e2deaeb7324df97d2ced969c6c8f36bc18fffaa7e2a4f9cb1f1ce8ca7f2d168b, 27296 bytes, 507 lines
tests/unit/test_cli_init.py: SHA-256 976f0711b8a2c99e326d74060b04f470b964839c888659fdefb69830c5a75a76, 18602 bytes, 369 lines
tests/unit/test_execution_status.py: SHA-256 a6dfa2cb7813aaf0755df9ba2e0cdad47f37d6e6fcaf0c3e308169f656c49555, 28151 bytes, 548 lines
tests/unit/test_launcher.py: SHA-256 86ec60e775411de54e6ac3354c9be90659ec38246ef69255e94fe7cdf626c433, 101802 bytes, 1719 lines
tests/unit/test_launcher_gone.py: SHA-256 2634f72a292c6cca7f448b8778899b7d620c51283571ab4ff02692085a740620, 33242 bytes, 570 lines
tests/unit/test_scope_review.py: SHA-256 281a4ec1be8a847443718d6077fa81198f6087979906f291942062b756a0f1cc, 28044 bytes, 534 lines
Added lines of each commit: 880, 89, 41 and 46; secret, address and e-mail scan: 0 hits each.
Rule and lint runs: deterministic_rule: files 372, changed paths 9, findings 0; OPS-003: files 372, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 4, paths 9, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 06637fc23a175cae8cba5024bf62e1e14b473042
GROUP unit: modules 143, tests 4850, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 53, tests 253, modules not exit 0: 0
FAILING lines: 0
Branch CI: aieos-checks run 51993676780 and aieos-native run 51993676795, completed, success; mismatches 0. G0 detect named TASK-354; scope commits 4, paths 9, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 9 of 9; OPS-002 0 of 9; "INV-001", "INV-002" and "INV-004" verdict pass; deterministic_rule files 372, changed paths 9, findings 0; OPS-003 files 372, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; 31 and 19 conclusions success; tests 4850, 333, 253.
GOV-003 base tests: 5401 run, 7 failed, each in one of the five ADJUST ONLY files and each because the base's test states what the new command, import or line changed: test_cli.TASK091AC5Module.test_imports (cli.py's imports); test_cli_init.TASK095AC4Command.test_the_other_commands_still_parse and test_execution_status.TASK093AC6Docs.test_the_cli_docstring_and_usage (the new command and its usage); test_launcher.TASK086AC10Modules.test_the_import_sets (launcher.py's imports); test_launcher_gone.TASK090AC6Findings.test_the_lines_come_first and TASK090AC8FindingsValues test_the_adapter_start_findings and test_the_adapter_end_findings (the start's new line in the findings).

## The measurement (D-11616 number 2)
TASK-353 and TASK-354: not measured.

## Entries to add (master plan revision 24)
DEF-0030 and DEF-0265 take dated lines; both entries count, because each records new findings. Batch 33: third accepted task.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items as after TASK-353 (74; not recounted), with 'Blocks v0.1: yes' 7. Accepted limits of this task 7 (L-A to L-G); batch 33's running total of limits is 14. Batch 33: third accepted task. Both numbers of master plan revision 24: owed in all 138 (docs/runs/TASK-351-acceptance.md; no item closed since) against 74 open, so the roadmap orders the tasks. Three tasks accepted since the sheet of D-11553: its section 8 comparison of rounds and hours is due.

## Dated entry for DEF-0030 (one line)
- 2026-12-27 (session a8e50aac; docs/runs/TASK-354-acceptance.md; decided by: decision agent (A41, A51), D-11668): taken in part: the caller of scope drift is built (the computation of the open claims, the command aieos scope-review, the start's line). Remaining of the caller: the first review (an act of its own after the landing); specifications 2, 4 and 7 still say "not built" and limit (14)'s sentence and the "always a claim" sentence (D-702) are to be revised; only the first-parent line is judged (a merge by its changes against its first parent); reconcile_scope (scope_reconcile.py :449) has no caller and takes an AIEOS-Task trailer from a one-paragraph message, which git does not (reproduced over a stand-in in scratch), so it needs the body check before it gets one, or goes; the CI's G0 pattern (aieos-checks.yml :475, and the same pattern at :1201, :1446 and :1797) takes such a message as naming the task too; derived_channel.py's list of binding kinds lacks scope_review. Blocks v0.1: yes, as for the item. Status and Scheduled in unchanged.

## Dated entry for DEF-0265 (one line)
- 2026-12-27 (session a8e50aac; TASK-354, docs/runs/TASK-354-acceptance.md; decided by: decision agent (A41, A51), D-11668): four more, text only: the launcher.py module docstring does not name the start's "scope:" lines (D-11659 (7) W1); the usage line of cli.py does not say what --by is for scope-review (R1 10); TASK-354 moved lines of cli.py and launcher.py, so these citations of them are moved: specification 4 (launcher.py:2219-2224), specification 7 (launcher.py:2417-2434, :1676-1680, :694; cli.py:742-751, :579-590, :770) and tests/integration/test_writer_files.py :1909 (launcher.py :730), whether each was right before not checked. Blocks v0.1: no.

## The landing
By D-11669: one push of the four commits to main, from 7624744a7d581b0f4e6ad5f8b8cc1727cce600bd to 06637fc23a175cae8cba5024bf62e1e14b473042, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 51997323766 and aieos-native run 51997323690, completed, success; the read by script ended "mismatches: 0" (tests 4850, 333 and 253; three verdict lines pass).
