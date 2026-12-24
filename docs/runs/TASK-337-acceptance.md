TASK-337 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-24, recorded 2026-12-24). Decided by: decision agent (A41, A51), D-11437; landed by D-11438; these records D-11439. Not the owner's acceptance. Effect: advisory. Bound to the commit e13dbee97bf312c96f1862e495922642f750a656 on the branch task/TASK-337 (three commits on main c7b4e3d87e5004952fda83f5f4465ccf9fcdcdbd) and to the contract docs/tasks/TASK-337.yaml (sha256 fd9fb900ce9c4ef106e8ea816e496a310f3e254c10c12f04581a479afdb46c91). Risk high; owner_kept_act false (contract :11, :207). No human reviewed the change. The reviews and the acceptance are Claude's. No launched session has run with this hook. Accepted; DEF-0263 is closed as done; one item is opened (DEF-0266).

## The change
The pre-tool hook no longer approves an edit of a file a tool reads as standing instructions, of a root-level shadow of the MCP server's imports or of the starter, or of a program file; the judge compares the root with only ASCII letters allowed to differ in case. The change only narrows what a launched session may do. Six paths, all in the write set.

## The acceptance criteria
- AC1: met: one test per name; mutants as expected.
- AC2: met with one departure: the name aieos_runtime is refused too (D-11432 ruling (4)); wider than AC2 as written, and it only narrows.
- AC3 to AC5: met: tests and mutants as expected. The reason for the program endings is that gitread starts "git" by name with the root as working folder.
- AC6 to AC8: met; docstrings read by the reviews, with the accepted limits below.
- AC9: met: digest and task pattern renewed; the comparison finds no new approval for the approval and for the judge; no added line holds CR, tab or a non-ASCII character. Local suite at the commit: no failing line; one module, test_decision_replay_real_record.py, ended with the local time limit (exit 124, ran none); the same test ran to ok in CI (DEF-0266). The three expected base tests fail.
- AC10: met: the CI of the task branch, mismatches 0, aieos-checks and aieos-native succeed. Main's CI at the landed commit: below.
- AC11: met: the two reviews below, both bound to the commit.
- AC12: met by these records.

## Reviews
- R1 (claude-haiku-5-5, agent a8f90e4634ae01c07): other_model_review. R2 (claude-opus-5-6, agent ac05dc87330706ef5): decision_agent_review, same lineage as the author, not independent.
- Neither says behaviour changed. R2: no B, no U. R1 disclosed two Greps over the whole folder; the hits were in clones of the same commit and it used none.
- R1's points and the ruling (D-11436 ruling (4)): 1 (aieos_runtime wider than AC2): not a finding. 2 (sitecustomize, usercustomize): does not reproduce; no item. 3 (the import test widened): not class B; the contract foresees it. 4: W. 5, 6: W, limits below. 7: nothing to do.
- Earlier reviews: review 1's root-level aieos_runtime folder was fixed in the second commit, and review 2's untrue or unclear sentences in the third. Review 1's .js and .vbs point is not verified and no item is opened; see the note below.

## Accepted limits from the last reviews
Each: Blocks v0.1: no; not fixed inside this task because there is no push 2c.
- R1 4: "a plain name" is one name, and one is tested. Why no: wording of a test's claim; the rule is applied.
- R1 5: the docstring of _shadows does not name the module endings. Why no: the code requires them and the refused set is as the rules say.
- R1 6: the docstring tests check fixed words only. Why no: the sentences were read by both reviews.
- R2 W1: the docstring does not name a git.exe at the root. Why no: the file is refused.
- R2 W2: the cost to honest edits is not stated for the program endings and the two package names. Why no: the rule itself is stated.
- R2 W3: the .js and .vbs limit does not say what such a file could do. Why no: see the note below.
- R2 W4: _same_root repeats what normalise_path ensures. Why no: no wrong result follows.

## The contract's limits
The KNOWN LIMITS (1) to (6) (contract :13), each 'Blocks v0.1: no': each is a closed list, a stated cost to an honest edit, or a case the runtime's own permission rules still decide. None is fixed here: each is part of the scope the approved contract sets, so a change needs another contract.

## Note
A root-level python.js or python.vbs is approved, as on main before this task. Whether the runtime would run one in place of "python" is not measured; a run is proposed under its own decision. Until it is ruled on, no contract names a root-level file called python, git or node with any ending.

## The landing
By D-11438: one push of the three commits to main (c7b4e3d87e5004952fda83f5f4465ccf9fcdcdbd to e13dbee97bf312c96f1862e495922642f750a656) after a secret and mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51490869913 and aieos-native run 51490869945: both succeed, mismatches 0. The task steps print "no task", since no commit is outside main; so the suite counts (4703 unit, 312 integration, 253 property tests on the branch) and the three expected base failures are not seen on main. The conformance base run has outcome pass; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); OPS-002 0 of 6; SEC-001 and SEC-002 0; SEC-003 no changed path under .github/.

## Departures and slips
- aieos_runtime refused beyond AC2 (D-11432).
- Before the contract commit, two stops with no harm: two edits sent in one message (D-11428), and a space lost in two edits, caught by the edit check (D-11429).
- D-11432 stopped at a runner crash on a non-ASCII test name; D-11433 released a corrected runner.
- Messages that held more than one call where the release allowed one (D-11434, D-11437, D-11438), a late message to the owner (D-11435) and a compaction step run late (D-11436); each ruled or disclosed as a slip.

## Items
- Done: DEF-0263.
- Opened: DEF-0266 (the replay test at the local time cap).
- Dated entry: DEF-0093 (the citation); stays open for G-8.
- Not taken, stay open (contract :9): DEF-0065, 0084 and 0092 (reason 5: taking them would close no item); DEF-0077 (reason 3: a design of its own), DEF-0078 (reason 3: a measured run of both shells), DEF-0090 (reason 3: it waits on a specification 2 revision) and DEF-0157 (reason 3).

## Numbers
- Items opened 1, closed as done 1, dropped 0; dated entries on other open items 1 (DEF-0093); accepted limits 13 (6 of the contract, 7 of the last reviews), which is batch 30's running total of limits so far. Open items 79 before and 79 after; with 'Blocks v0.1: yes' 12 before and 11 after.
- TASK-337 closed an item as done, so it is a clean-up task, the first accepted task of batch 30. DEF-0263 was opened inside batch 29 and was open at its end, so its closing counts toward batch 29: that batch's remaining figure falls from 19 to 18, and owed in all from 112 to 111.
- Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 4; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 18; together 111. The batch count at main is read after the records commit by records-route/count_batches.py of the self-build working folder.
