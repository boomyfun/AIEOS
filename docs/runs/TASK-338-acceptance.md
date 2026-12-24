TASK-338 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-24, recorded 2026-12-24). Decided by: decision agent (A41, A51), D-11450; landed by D-11451; these records D-11452. Not the owner's acceptance. Effect: advisory. Bound to the commit a7320cfd9405ed3829e85b95c9911fb5f0a98e17 on the branch task/TASK-338 (three commits on main 88ed75351d261b0cad1e129ff010cec2f194a140) and to the contract docs/tasks/TASK-338.yaml (sha256 7fe37db2a6ee90ce6cf1794584059de6554fa0dadb7ffe5c6f1598b27edd465a). Risk high; owner_kept_act false (contract :11, :219). No human reviewed the change. The reviews and the acceptance are Claude's. No start has run with the new code. Accepted; DEF-0058 is closed as done.

## The change
One DONE task's stale error or one record added after a run no longer refuses the whole reconciliation and every later start: what is not checked or not listed is named as uncovered. An ambiguous decision record and an absent mapped step are named. AC1 and AC2 loosen a refusal of the reconciliation caller (contract :11). Three paths, all in the write set.

## The acceptance criteria
- AC1: met: tests, mutants as expected, both reviews.
- AC2: met: an event is left out only with the right type, a payload of the writer's form, the same id, task and reason and another payload; 600 random cases with nothing left unlisted and unnamed.
- AC3 to AC5: met: tests and mutants as expected.
- AC6: met: the docstrings were read by the reviews, with the accepted limits below.
- AC7: met: the six base tests are rewritten, none dropped. Precision: the moved-head part of the launcher test calls run_trigger, not launcher.start; AC7's sentence can be read to ask for both (D-11448 (7)). The rewritten test no longer asserts "closed" or "no session started".
- AC8: met: hashes, sizes, lines and numstat by machine; no CR, tab or non-ASCII byte; the local suite at the commit has no failing line.
- AC9: met: the CI of the task branch ended mismatches 0, its expected shape written before the push.
- AC10: met: the two reviews below, both bound to the commit.
- AC11: met by these records, with main's CI below.

## Reviews
- R1 (claude-haiku-5-5, agent a4d31f6967ccd5521): other_model_review. R2 (claude-opus-5-6, agent ae36f5350f5c8d472): decision_agent_review, same lineage as the author, not independent. No class B.
- Ruling (D-11449 (4)): R1 finding 1 (the test name says "go on"): W, said of the trigger; the docstrings are exact. R1 finding 4: nothing to do. R1 disclosed one Grep over the whole folder; the hits were in a clone of the same commit and it used none.
- Earlier reviews: review 1 of the first commit found a class B (a malformed planned event over a stored line was left out), fixed in the second commit (D-11447). Review 2 found that a value-malformed event was left out (not reachable by the real stale.stale), fixed in the third commit with records.check_payload, with two sentences corrected (D-11448).

## Accepted limits from the last reviews
Each: Blocks v0.1: no; not fixed inside this task, because another push costs two reviews and one CI run for words that are not untrue.
- R1 2: an entry can name no id; the real stale.stale plans only ids that no stored line of that task and reason lists (D-11447 (5), D-11448 (6)).
- R1 3: the rewritten launcher test lost two assertions; test strength only, the tested refusal already precedes them.
- R2 W1: one late id holding ", " reads as two ids; the id is still named.
- R2 W2: "the run goes on with the other tasks and drift" does not say drift is skipped at a merge trigger; step 3 of the same docstring says it.
- R2 W3: "the stale events in append order" does not say some may not be appended; AC2's text stands beside it.
- R2 W4: a test docstring says nothing of its last parts; the assertions are there.
- R2 W5: a record that becomes stale at the same trigger by other facts is also left out and named.

## The contract's limits
The KNOWN LIMITS (1) to (9) (contract :13), each 'Blocks v0.1: no': each is a stated cost of naming instead of refusing, a text behind the code, or a case that still refuses. None is fixed here: each is part of the scope the approved contract sets, so a change needs another contract.

## Precisions
- A start only counts the task and does not name it.
- Ids of one or two digits are refused by stale.stale as well; through the real trigger an id without exactly three digits gets two entries: "task id: not TASK- and three digits, ..." from values_at (reconcile_values.py :217 to :219) and "no facts given" from reconcile.

## The count line
Read, not run: launcher.py :472 shows the first 20 kinds in sorted order and a decision-record entry carries its id in the kind (:452 to :455), so 20 distinct ambiguous ids could push "stale event not appended" out of the line. The run that would have shown it was refused by the owner's command guard before it ran, because the release itself broke the guard's rule R2; nothing ran. Recorded as not verified by a run (rule 19 B5a); reconcile's own result names every entry. A dated entry stands on DEF-0030 (D-11450 ruling (4)).

## The landing
By D-11451: one push of the three commits to main (88ed75351d261b0cad1e129ff010cec2f194a140 to a7320cfd9405ed3829e85b95c9911fb5f0a98e17) after a secret and mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51527107214 and aieos-native run 51527107208: both succeed, mismatches 0. The task steps print "no task", since no commit is outside main; so the suite counts (4710 unit, 312 integration, 253 property tests on the branch) and the seven expected base failures are not seen on main. The conformance base run has outcome pass; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); OPS-002 0 of 3; SEC-001 and SEC-002 0; SEC-003 no changed path under .github/.

## Departures and slips
- D-11445 stopped on two unreleased read commands; D-11446 resumed.
- Slips of the D-11447 to D-11449 chains: as the D-11448, D-11449 and D-11450 requests give them.
- Five Writes went in one message with three reading commands (D-11450 ruling (2)). One probe step was refused by the command guard.
- After the landing checkpoint the message to the owner that D-11451 placed before the drafts was not sent in its place; its text goes with the next reply. The compaction step of that chain ran after the drafts and three reading calls instead of first; its read-back showed nothing changed.

## Items
- Done: DEF-0058.
- Not taken, stay open (contract :9): DEF-0030 (reasons 5 and 3: the launcher.py text closes nothing alone; the other points need a design), with a dated entry; DEF-0115 (reason 3: what remains needs a fact the CI fetch does not carry); DEF-0247 (reason 3), with a dated line.
- DEF-0168 was read and is not related (it names scope_reconcile.py).
- Dated line on a done item: DEF-0263 (a probe; state unchanged).

## Numbers
- Items opened 0, closed as done 1, dropped 0; dated lines on other items 3 (DEF-0030, DEF-0247, DEF-0263); accepted limits 16 (9 of the contract, 7 of the last reviews), so batch 30's running total of limits is 29 (13 of TASK-337 before). Open items 79 before and 78 after; with 'Blocks v0.1: yes' 11 before and 10 after.
- TASK-338 closed an item as done, so it is a clean-up task, the second accepted task of batch 30. DEF-0058 has been open since 2026-10-14, so it was open at each commit that revision 22 of master plan section 6 point (6) (c) names; batches 22 and 23 owe nothing, so its closing counts toward batch 24, whose remaining figure falls from 4 to 3, and owed in all from 111 to 110 (D-11452 ruling (2)). Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 3; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 18; together 110. The batch count at main is read after the records commit by records-route/count_batches.py of the self-build working folder.
