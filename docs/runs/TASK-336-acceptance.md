TASK-336 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-24, recorded 2026-12-24). Decided by: decision agent (A41, A51), D-11422, on the owner's yes at MAIN 496901; landed by D-11423; these records D-11424. Not the owner's acceptance. Effect: advisory; the governor counts only the owner's own approval (as for TASK-094). Bound to the commit e58cf8234da54175619d9c3dcb149507195ebbfc on the branch task/TASK-336 (four commits on main 59adb7eb97474505b9846eb68d9872c1856f23ec) and to the contract docs/tasks/TASK-336.yaml (sha256 978b402715b6005ad273f3e81da879b32cfc0b265c60d18f000162a7d7b7f224). Risk high; owner_kept_act true. No human reviewed the change. The reviews and the acceptance are Claude's. No launched session has run with this hook. Accepted; DEF-0261 is closed as done; two items are opened (DEF-0263, DEF-0264).

## The change
The pre-tool hook writes the documented PreToolUse allow object for an Edit or Write of a file the contract names as itself, when every check of AC3 to AC6 passes; otherwise nothing changes. A refusal keeps exit code 2, also when standard error is closed. Three paths, all in the write set: src/aieos_bootstrap/claude_code_pretool_hook.py, tests/unit/test_claude_code_pretool_hook.py, tests/property/test_claude_code_pretool_hook_properties.py. The change loosens what a launched session may do, and is named so (contract :2; the owner's yes at MAIN 487746).

## The acceptance criteria
- AC1: met with one departure: a wildcard entry approves nothing (D-11408 ruling (6)), narrower than AC1's letter.
- AC2 to AC7: met: unit and property tests at the commit; mutants M0 to M21 as expected. AC6's real junction test runs on Windows only; CI shows AC6 by stand-ins.
- AC8: met with one departure: after a failing flush part of the allow may be out with exit code 2. The closed standard error: exit code 120 before and 2 after, shown on the Windows host of this session only.
- AC9, AC10: met: docstrings read by both reviews of the last commit; text points below.
- AC11: met: the digest and the task pattern renewed; the import and attribute pin widened by what the new code uses (D-11416 ruling (4)). Suite at the commit: 4683 unit, 312 integration, 252 property tests, no failures.
- AC12: met: the CI of the task branch, mismatches 0, aieos-checks and aieos-native succeed; of 5204 base tests only the two expected ones fail (test_imports_and_names, test_the_program_is_the_base_program). Main's CI at the landed commit: below.
- AC13: met: the two reviews below, both bound to the commit.
- AC14: met by these records: main's CI is green, no launched session has run, and what stays denied is named below.

## Reviews and evidence
- R1 (claude-haiku-5-5, agent a7a997151f7d0d63f): other_model_review. R2 (claude-opus-5-6, agent a7022269cad0ceb9f): decision_agent_review, same lineage as the author, not independent.
- No finding meets D-11413 ruling (7) (D-11419 rulings (2) and (5)). R1 classes its finding 2 as B; the decision agent rules it a stated limit (W). R1's class stands below as R1 gave it.

### R1's findings (their class; ruling)
- 1 (B): the import and attribute pin widened. Not a defect (D-11416 ruling (4)).
- 2 (B): CLAUDE.local.md is not refused by name. W, a stated limit (D-11419 rulings (1) to (4)); DEF-0263. No contract may name such a file until the hook refuses it.
- 3 (B): a BaseException of the allow write can end with a code other than 2. Settled (D-11416 ruling (4); hook :146 to :148).
- 4 (U): a drive alias realpath does not resolve: a limit already stated.
- 5 (U): the docstring of test_other_white_space_at_the_end_gets_no_allow. W (D-11420 ruling (2)): it claims what the test shows (test file :1541 to :1549); only its tag "AC4" is loose.
- 6 (U): claude_code_shell_allow.py :48-:49, outside the write set: DEF-0263.
- 7, 8 (W): wording.

### R2's findings
- B none, U none. W1 (two docstring sentences true only of an Exception that leaves the function), W2 (the docstring of class Out), W3 (two short unwrapped lines).
- Note 1: indirect paths that need a contract naming the file: a shadow of the MCP server's module, a git.exe at the root, another checkout's own src, test files. The first two are in DEF-0263.
- Note 2: the two departures above and the line count.

## The landing
By D-11423: one push of the four commits to main (59adb7eb97474505b9846eb68d9872c1856f23ec to e58cf8234da54175619d9c3dcb149507195ebbfc) after a secret and mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51436758362 and aieos-native run 51436758293: both succeed, mismatches 0. The task steps print "no task", since no commit is outside main; so the suite counts and the two expected base failures are not seen on main. The conformance base run has outcome pass; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); OPS-002 0 of 3; SEC-001 and SEC-002 0; SEC-003 no changed path under .github/.

## Limits
- The contract's KNOWN LIMITS (0) to (6). These limits and the W findings above are 'Blocks v0.1: no' for each: each only refuses more, is wording, or needs an earlier act outside the approved edit (a link, a drive alias, or a contract that names the file). None is fixed inside the task, because rule 22 allows one fix push and it was used.
- D-11408 ruling (9) (seven points); D-11413 ruling (3), R1 finding 8. The git program search is in DEF-0263.
- Not only a limit: the judge's own root comparison (claude_code.py :202) lower-cases U+212A to "k", so a path in another folder whose name differs from the root only there is judged as inside the root. Found by reading (D-11413 rulings (4) and (6)), not yet shown by a run; the hook no longer approves such a call. The next contract verifies it by a run and fixes it, or records that it did not reproduce (rule 19 B5a).
- A contract may name test files, and the checks then judge the change; another checkout's own src can be approved.
- The hook grew by 195 lines and lost 34, against "about 80" in the contract, docstrings included; within 500.
- The mutant, standard-error and digest runs were made before two line breaks that change no code line.
- A real launched session would have to show: (a) an Edit or Write of a file the contract names and no Edit rule names succeeds with prompts off; (b) one outside the write set is refused and recorded. The next real launched run is the occasion (D-11422 ruling (4)).
- What stays denied: AIEOS's own program under src, paths with a dot part, settings files. This is the line the owner drew at MAIN 487746: not a defect, no item, not a v0.1 blocker.
- DEF-0261 point 2 (the two Edit rules in the live settings file) is not done: DEF-0264.

## Departures and slips
- A missed stop before the third commit's push: two messages with several calls (D-11416 ruling (2)); no effect found.
- A compaction command run late (D-11417 ruling (1)); a stop before the fourth push on an already ruled point (D-11419).
- A checkpoint command refused by the owner's text guard before it ran, and one read-only call with a sentence beside it that the guard let through (D-11421 rulings (1), (2)).
- An unreleased read-only look-up that wrote two files outside the project (D-11422 ruling (1)).
- Messages that held more than one call where the release allowed one (D-11423), and a compaction step run only after the drafting of these records (D-11424); ruled harmless.

## Items
- Done: DEF-0261.
- Opened: DEF-0263 (instruction files and shadow paths), DEF-0264 (the two standing Edit rules).
- Dated entries: DEF-0092 (four points corrected by AC10) and DEF-0245 (a slip); both stay open.
- Stay open for the contract's reasons (rule 23 list, contract :9): DEF-0004, 0065, 0076, 0077, 0078, 0084, 0090, 0093, 0095, 0100, 0101, 0157 and 0187.

## Numbers
- Items opened 2, closed as done 1, dropped 0; dated entries on other open items 2 (DEF-0092, DEF-0245); accepted limits 21 (7 of the contract, 6 of the reviews of the last commit, 8 of the earlier reviews). Open items 78 before and 79 after; with 'Blocks v0.1: yes' 13 before and 13 after.
- TASK-336 closed an item as done, so it is a clean-up task and ends batch 29. DEF-0261 was opened inside batch 29, so its closing counts in no older batch's remaining figure; owed in all stays 93. Running totals, unchanged from docs/runs/TASK-335-acceptance.md: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 4; batch 25 0; batch 26 18; batch 27 24; batch 28 13. Batch 29's rise is read after the records commit by records-route/count_batches.py of the self-build working folder; the next decision classifies its entries and the next records quote the count (revision 19).
