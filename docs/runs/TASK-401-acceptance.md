# TASK-401: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2027-01-02)

Decided by: decision agent (A41, A51), D-12220. Not the owner's acceptance. Effect: advisory. Bound to the commit a4b5d3bacf842e225381085ad80ce12298eec9a2 on the branch task/TASK-401 (one commit on main 57099b260257f8d1abc3209e0a5d214c0e3d004d) and to the contract docs/tasks/TASK-401.yaml (base_commit 8b944db467965bc5cbda5f9213f8d30c56bcd0b5, SHA-256 21d307ba8419dc55624e2e66bba93b91ec0b7d190d35a19608987cd1e99c973d). Class and risk high; owner_kept_act false. **No person reviewed this change.** The writer, the decision agent and the reviewer R2 are one model (claude-opus-5-6). Only R1 is of another model (claude-haiku-5-5), and both are of one maker.

"Limit (n)" is a number of the list KNOWN LIMITS in the contract. "A bare name" is an entry of write_set.paths with neither "/" nor "*", such as README.md.

## What the task did
- **Before it** a task that may write README.md could have a change of contracts/README.md taken with it, since three steps after the start took a bare name as that name in any folder (DEF-0254, B1).
- **Now** a bare name is the one file of that name at the root, its letters compared as written, for the judge of a session's Edit and Write, the capture of what a session left, and the scope drift with the scope review and the reconciliation. One function says it: scope_drift.holds.
- **It holds for every project,** AIEOS's own among them.
- **What gets stricter:** a file of that name in a folder is refused by the judge, and by the hook such a refusal is recorded and ends the session; the capture refuses it; the scope drift reports it. A contract that means such files writes their paths.
- Nothing gets milder. One count that the scope review shows, and never records, can get smaller; the contract names it.
- **Two tasks before it ended without a pass.** TASK-399 and TASK-400 changed five steps. TASK-399 promised more than its code did. In TASK-400 no reader found a fault that holds, but the readers of another model could not say that there is none. Nothing of their code is on main or on GitHub, and nothing of their runs or reviews counts here. This task leaves the two strict steps as they are, so that it can be read whole.

## What is possible after it, and what is not
- Possible: a contract can name one file at the root and have only that file's change taken by these three steps.
- Not: **no launch in another project follows from it.** For a contract with a write path at the root none comes before this task has landed and the scope step of the CI workflow is done (DEF-0254). For all others the grant of software work in another project waits for task 6 of piece B, as before.
- Not: the CI alone does not catch such a change yet. Its scope step takes the name in any folder.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Where the contract and the commit message say too little or too much
Neither is edited; this section stands beside them.
1. **The commit message says "Docstrings that this change would make untrue are put right."** That is more than was done. Three places of src/aieos_bootstrap/launcher.py still say that an entry without a folder covers that name in every folder, which is no longer so for the three steps: the docstring of _run_kept_path (:2457 to :2458), the message that refuses such a write path that ends .md (:2482 to :2483) and the docstring of _run_statement_findings (:2494 to :2495). The contract and DEF-0254 name them; the message does not. The refusal itself stays, and it is strict. tests/unit/test_cli_run.py :1438 to :1439 repeats those words.
2. **The contract's list of who reads a bare name how leaves out two places** of context_compiler.py: the components of a Work Order are chosen by the wide reading in every project (:368 to :373), and the open items that it is given are checked by it (:321 to :325). Both give more to read or refuse. Neither gives a right to write.
3. **The contract says 347 contracts and 2082 tracked paths,** the run at the commit 348 and 2083. The one more is this contract itself, added since.

## The criteria
Every run below was made at the evaluated commit.
- AC1: met. scope_drift.py :190 to :198, claude_code.py :334, capture_submit.py :211 to :214. test_which_entries_are_one_file; test_a_name_without_a_folder_is_the_file_at_the_root in two modules; test_a_bare_name_approves_the_file_at_the_root_only.
- AC2: met. scope_drift.py :232. test_a_file_of_that_name_in_a_folder_is_drift; test_a_write_path_without_a_folder_is_the_file_at_the_root in two modules.
- AC3: met. By script: in project_rules.py and resume_log_inputs.py nothing but docstrings changes; evaluation.py and deferred_touch.py have the bytes of the base. Both readers found the changed docstrings true; one sentence is vague (R1's finding 3).
- AC4: met. 348 contracts read and 19 not, 429 different entries against 2083 tracked paths, 1787214 pairs over both matchers: 0 that one reading holds and the other does not. Of 34 made entries against 1411 made paths 0 that only the new reading holds; the old one alone holds 1476, so the script sees a difference. The replay modules pass.
- AC5: met. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 162; the longest has 120 characters. Token or address: 0 hits. Each of the 15 planted faults fails every test module that the script names for it. Suite, rules, bandit, pyflakes and the local G0: green.
- AC6: met for the branch. OPS-002 paths: 0 of 13 changed paths are owner-kept; GOV-003 evaluator change: yes (13 of 13 changed paths). The base tests fail in 5 tests, all named in the contract. The table of the CI read was written before the push. Main's part is met: "The landing".
- AC7: met. Both readers read the whole change at the exact commit, each of the 23 pieces of the brief whole by a script over their transcripts, and answered each question of the criterion by name. Each known limit is named below.

## Reviews
Neither could run anything. The models are read from their own transcripts.
- **(R1) other_model_review,** agent-ad592b8f864848bf3, claude-haiku-5-5: "VERDICT: NO FINDING HOLDS THE PUSH".
- **(R2) decision_agent_review,** agent-a69ed725410eeab73, claude-opus-5-6: "VERDICT: NO FINDING HOLDS THE PUSH".
- **Early readings** of the two drafts came before the contract. They are no evidence here.

| Question of AC7 | R1 | R2 |
|---|---|---|
| Does another step after the start, not named, read a bare name in any folder? | yes: context_compiler.py | yes, one place: the components; no right to write |
| Does anything get milder? | no | no |
| Can what stays wide let a change through or hide one? | no | no |
| Is a past record judged otherwise? | cannot tell for history | no, as far as reading shows |
| Does the hook side get by its import anything that writes, opens or starts? | no | no |
| Is a check lost in a changed test? | no | no |
| Does a sentence say more than the code gives? | its findings 1 to 3 | its findings 1 and 2 |

**What R1 could not tell** is part of that one answer and not its verdict. It asked for a look at the history by Git. The look was made: over the 2108 commits of all refs here the only changed path that ends in .gitignore, the one bare name of any past contract, is the file at the root. So no past commit is judged otherwise.
**Ending the process early, printing result lines, replacing the runner, writing files that a later step reads:** no to each of the four from both.
**Not checked by either:** hashes, sizes, counts, the planted faults, the suite and CI. Those are the machine's.

## Every finding and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs (D-12219). None is one of the five kinds that hold a push.
- **R1, 1** (B; ruled U) **and R2, 1** (U), one point: number 2 of the section above. DEF-0254, dated.
- **R1, 2** (U; no fault): number 3 of the section above.
- **R1, 3** (U/W; ruled W): the docstring of scope_drift.py :61 to :65 counts the scope step of the CI among those that read a bare name "in ways of their own"; it reads it as that name in any folder, as capture_submit.py says plainly. Vague, not false. DEF-0254, with the change of that step.
- **R2, 2** (U): number 1 of the section above. The words of launcher.py and of test_cli_run.py: DEF-0254, dated.
- **R1, points 4 and 5** ask for runs and are no findings. 4 is answered under "Reviews". 5: the syntax trees, the sizes and the planted faults are under AC3 and AC5. The test of the hook that it calls weak asks for the refusal, its record and the hook's own look at the name; its older form, an approval that is only held back, can no longer come for a bare name.
- **Named by a reader outside its findings:** the line numbers of claude_code.py in claude_code_channel.py :27 and :115 were behind before this task and are a few lines more behind now (DEF-0265, dated). metrics_report.py :222 names the line at which scope_drift.py gives its event, which has moved (DEF-0254, as before). Specification 2 :389 is behind the code; its revision is owed after the landing.

## The known limits
The contract's list, each by its number, shortened; each stands.
- (1) The scope step of the CI workflow stays wide; the judge, the capture and the scope drift catch such a change, the last but for a commit whose every path needs no task. (2) Letters are compared as written: with the write path README.md a write to readme.md is refused, though Windows takes both for one file. (3) An entry with "*" and no "/", such as *.md, still stands for that name in any folder; aieos launch and the start check of a project with rules of its own refuse such a write path, that of gov-AIEOS does not. (4) A write made by a shell command is judged by the capture alone.
- (5) The judge takes the entry docs/** for a file at the root named docs too, and the capture does not; the judge compares names and does not look at the disk. (6) A file that is outside the write set and on the forbidden list gets the reason of the write set from the capture. (7) The judge and the scope drift use one matcher and the capture another; they differ on some entries with "*". (8) The evaluation compares the task's own commits with no write set.
Not in that list: number 2 of the section on the contract. And what stays wide on the strict side, which the contract tells outside the list: the evaluation's walk refuses a commit too many, and the look at the open items shows an item too many.

## Accepted limits (each "Blocks v0.1: no")
None new. Each true finding stands on an open item with its date or is corrected on this page.
Count of accepted limits of this task: 0.

## Slips and stops of this task
- From the request for its contract to the one for this acceptance: 3 messages in which a script, a write or a plan display shared its place with another call, and 5 with a sentence beside a call, by the counting scripts. They do not count messages that hold only writes of drafts or only readings; two such went out while a run or the rereading of the rules asked for one call at a time. Each one known is told in the requests D-12217 to D-12220.
- The context of the main session was compacted several times in this task; each time the rules were read again before the next released step.
- No command of a released chain stopped, and none was run again but where its release says so. One rereading of a lesson after the last compaction was refused by the text guard for a sentence beside it; it did not run, and was sent again alone. None of this changed anything outside the scratch folder.

## The times of the long modules
Seconds in the suite at the evaluated commit, one module after the other, each of at most 110: tests/unit/test_writer.py 6.234; tests/integration/test_decision_replay_historical_record.py 17.855; the replay 17.198, 11.850 and 10.043. With six modules at once in the trial before the commit was taken the replay took up to 77.129 and the historical module 78.717.

## The base test failures
GOV-003 base tests: 5761 run, 5 failed, tests from 8b944db467965bc5cbda5f9213f8d30c56bcd0b5, src from a4b5d3bacf842e225381085ad80ce12298eec9a2. The tests:
- test_capture_submit: test_the_import_set_and_the_public_name
- test_claude_code: test_imports_calls_and_docstring
- test_claude_code_pretool_hook: test_a_bare_name_approves_the_file_at_the_root_only
- test_claude_code_read_hook: test_the_separation_holds_on_the_six_modules
- test_project_rules: test_a_write_path_at_the_root_after_the_start

## Size
Outside tests 5 files, 43 and 19 lines added and removed, 62 in all; tests 8 files, 119 and 25. The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/capture_submit.py: SHA-256 ddeeb90dda38c067dbf373bae173e56e86ed6c8824d86c3f759933bfe2feb9f5, 18867 bytes, 327 lines, numstat 7 4
src/aieos_bootstrap/claude_code.py: SHA-256 441bb8fd1eb87bf83aec553faa441cc23d779d796e194a546d955a3aa6b3d702, 22677 bytes, 375 lines, numstat 10 7
src/aieos_bootstrap/project_rules.py: SHA-256 e672e1203d77db0e5e6320195881f431325b6459ff14d7bc6c51ce1bdae4eb8e, 27561 bytes, 410 lines, numstat 4 4
src/aieos_bootstrap/resume_log_inputs.py: SHA-256 87bb96b5a01fc3ae8bbad024da060c684796e102b8eaad160345c4e5b0d362d0, 17629 bytes, 327 lines, numstat 3 2
src/aieos_bootstrap/scope_drift.py: SHA-256 cdc6413fd876b3cbf0ac588e46e7e24f8f5bcdb2ed3a8de8f6923f42f47d3d16, 16326 bytes, 300 lines, numstat 19 2
tests/unit/test_capture_submit.py: SHA-256 0eca2337f37f61ce2825dec56a812de96370484986011e5472a780b253e9dbf6, 34914 bytes, 572 lines, numstat 22 3
tests/unit/test_claude_code.py: SHA-256 7642cd0fef362714dd0f698a2715bd7fe05b3ac418f4d9d24e3205505bc4f11d, 38031 bytes, 568 lines, numstat 21 3
tests/unit/test_claude_code_pretool_hook.py: SHA-256 d0f31c862ebda5a55b41823646c660c3454f598224fdbb9e27919c999c54e612, 108083 bytes, 1891 lines, numstat 8 2
tests/unit/test_claude_code_read_hook.py: SHA-256 ee164d809234923cd11bbf09306a814c9d321ae3232b21555b01b4d7d01499d0, 41706 bytes, 721 lines, numstat 6 2
tests/unit/test_project_rules.py: SHA-256 b283a0a9c2123066c43ca1c21391dfef70c03629c6a3f8cdb8c3b65111df4171, 30601 bytes, 409 lines, numstat 11 6
tests/unit/test_scope_drift.py: SHA-256 9b9b1a10d9499893069e61070c2530852b90bccd5a5ec7ae8381fa5466d8b0a9, 30925 bytes, 500 lines, numstat 25 3
tests/unit/test_scope_reconcile.py: SHA-256 c87120853cef18912bcea832d87977e7527f1f61aeb80711945a8f3ae459b4fb, 63869 bytes, 1070 lines, numstat 17 6
tests/unit/test_scope_review.py: SHA-256 1348fb814a17d4fee20c18b42fa9c49c01d97989c7e112c48e81a4ee2a7a2250, 28816 bytes, 543 lines, numstat 9 0
Commit scan (the push check): 162 added lines, 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 392, changed paths 13, findings 0; OPS-003: files 392, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-401, commits 1, paths 13, failures 0.
Suite, one module per run, in a clone of the commit:
clone p405/commit401/taken/r1/w HEAD a4b5d3bacf842e225381085ad80ce12298eec9a2
GROUP unit: modules 154, tests 5151, modules not exit 0: 0
GROUP integration: modules 58, tests 358, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 53305563192 and aieos-native run 53305563162, success; the read by script ended "mismatches: 0" (90 of 90), against a table written before the push. G0 detect: task TASK-401 contract commit 57099b260257f8d1abc3209e0a5d214c0e3d004d base 8b944db467965bc5cbda5f9213f8d30c56bcd0b5; G0 scope: task TASK-401, commits 1, paths 13, failures 0; GOV-003 evaluator change: yes (13 of 13 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 13 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 392, changed paths 13, findings 0; OPS-003: files 392, findings 0; replay: event logs 1, decision records: 46, replayed and passed: 43, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5151 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0254: taken in part: B1 for the three steps that could take a wrong change. Still open there: the two strict steps, the scope step of the CI, F5, the letters, the file named like a guarded folder, the words named on this page, a sentence of scope_reconcile.py (:539 to :540) on a file at the root named docs, and the reading of a changed path without a "/" against a folder pattern, for which that item was opened.
- Every other open item the contract lists (DEF-0030, DEF-0077, DEF-0090, DEF-0100, DEF-0105, DEF-0187, DEF-0213, DEF-0256, DEF-0265, DEF-0271, DEF-0273, DEF-0277): not taken, for the reason given there. None is done whole, none is unrelated. DEF-0265, DEF-0269, DEF-0271 and DEF-0277 get a dated line in the commit of this page.

## Running totals
Open items at this acceptance 75 (blocking 0); this task opens and closes none. Accepted limits of this task 0. TASK-401 is the first accepted task of batch 40. Owed in all 213, as before. It is the third task that ended since the last cleaning (TASK-399, TASK-400, this one), so a cleaning comes next, once its records are on main.

## The landing
By D-12221: one push of the one commit to main, from 57099b260257f8d1abc3209e0a5d214c0e3d004d to a4b5d3bacf842e225381085ad80ce12298eec9a2, a fast-forward, no force; the local main followed by fast-forward. Main's CI at it: aieos-checks run 53307903511 and aieos-native run 53307903499, completed, success; the read by script ended "mismatches: 0" (96 of 96 checks, against a table written before the push): "GOV-003 evaluator change: yes (13 of 13 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 13 changed paths are owner-kept", "replay: event logs 1, decision records: 46, replayed and passed: 43, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 392 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5151 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped; the seven tests that replay records were looked for by name and are among them. So main's part of AC6 is met.
**What holds from the landing on.** In every project, AIEOS's own among them, a write path without a folder is the one file of that name at the root for the judge of a session's writes, the capture and the scope drift. No launch follows, and the bar stays: none in another project for a contract with a write path at the root before the scope step of the CI workflow is done (DEF-0254).
Slips after the acceptance: one sentence stood beside a reading call, one plan display shared its message with a reading, and, while main's CI was read in the background, two messages held more than one call (three readings; four scratch drafts). They changed nothing.
With the records of this task: open items 75 (before 75); items that block v0.1: 0 (before 0).
