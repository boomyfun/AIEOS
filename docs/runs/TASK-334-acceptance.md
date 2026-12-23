TASK-334 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-23, recorded 2026-12-23). Decided by: decision agent (A41, A51), D-11383; landed by D-11384; these records D-11386. Not the owner's acceptance and not a governor result. Bound to the commit 89691cb2dc97b2524d956aaf3f9e646e703cdb8b on the branch task/TASK-334 and to the contract docs/tasks/TASK-334.yaml (sha256 badc5632c58a7847f6526eb3155817973976ea3d441cf4d7deecbf44f42d22ae). Risk high; 0 of the 5 changed paths are owner-kept. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0149, DEF-0192, DEF-0249 and DEF-0260 are closed as done; DEF-0261 is opened.

## The change
aieos done records a task as done only when (1) its accepted commit is a commit the task submitted after its last approval, and (2) that commit is on the first-parent line of the local refs/heads/main (at most 1000 commits compared). Files: src/aieos_bootstrap/done.py and cli.py; tests/unit/test_done.py, tests/unit/test_cli_done.py and tests/integration/test_writer_files.py. Two commits on main: the code commit 6d15eec4eeee125ce019be44214236d7b817a11d and one fix commit of review points (rules-book rule 22), the accepted tip.

## The acceptance criteria (D-11383 ruling (5))
- AC1, AC2, AC3: met (mutants M1 to M10). "No other ref is read" of AC3 holds while refs/heads/main exists; L3 below is the corner.
- AC4: met (D-11383 ruling (4)): each case is tested at the place that decides it; M11 to M13 cover the wiring, and AC9's second run refuses a real accepted commit that is not on main.
- AC5 to AC11: met.
- AC12: met by these records, after main's CI at the landed commit was read and rule 26 was appended (D-11385).

## Reviews and CI
- Both reviews are bound to the accepted commit: claude-haiku-5-5 (other_model_review) and claude-opus-5-6 (decision_agent_review, same lineage, not independent). Neither finds a B or a U.
- CI of the task branch: mismatches 0, both workflows succeed; 4641 unit, 312 integration and 251 property tests; exactly the fifteen expected base tests fail.
- CI of main at the landed commit (aieos-checks run 51301783199, aieos-native run 51301783258): both succeed, "mismatches: 0". The task steps print "no task", since no commit is outside main. The conformance base run was made for TASK-334, outcome pass, with the base's Resume Check file equal to the pinned version. Replay: 30 records, 27 passed, 0 failed, 3 not replayed (violation path).

## Limits
- The contract's KNOWN LIMITS (1) to (10), Blocks v0.1: no for each; the contract gives the why of each. (6) is also held by DEF-0247. (10) ends with revision 39 of specification 7, the next step, under its own decision.
- Nine accepted limits of the reviews, Blocks v0.1: no for each, because no wrong answer follows from any of them; none is fixed inside the task, because rule 22 gives no second fix commit: (a) the keyword test compares names only; (b) test_only_true_appends also holds refusing answers; (c) done.py's words "without a true answer" are looser than the code; (d) one finding text covers several causes; (e) done.py does not say outright that a commit only behind a merge, or a rebuilt one, is refused; (f) a short line in cli.py's paragraph; (g) "landed=check" names no parameter; (h) an honest task can be refused by a non-UTF-8 commit above it, a shallow clone, a UNC root, a local main behind the remote or a passing Git fault; (i) the usage line of done does not mention main.
- Not only limits, because each could make the check answer True wrongly: L1 (a refs/replace entry is honoured), L2 (main can move between the read and the append) and L3 (another ref of the same name shape when refs/heads/main does not exist). Nobody ran them. They are one dated entry on DEF-0248.
- A commit that reached main only behind a merge is refused. A task whose commit was rebuilt on a moved main stays ACCEPTED, its dependents wait, and the way is a new launch (rules-book rule 26). TASK-333 is such a task: it stays ACCEPTED and aieos done is not run for it (D-11374 (8)).

## Departures and slips
- Specification 7 was taken out of the write set, because a specification is class critical (D-11376 (2)).
- DEF-0255's own line gave it to the first later task with a code commit; this task did not take it (D-11376 (6)).
- One stop: D-11381, caused by a fault in a script of the decision agent; nothing had changed.
- Slips of the chains of D-11376 to D-11384, as D-11377 to D-11385 name them: late compaction steps, messages that held more than one call, unreleased read-only calls, one search that timed out. None changed a project file or a ref.

## Items
- Done: DEF-0249 and DEF-0260 (after main's CI and rule 26); DEF-0149 and DEF-0192 (D-11374 (10); their run duties were met by the seventh real run).
- Opened: DEF-0261 (the hook point and the two standing Edit rules carried by DEF-0149).
- Stay open with a Log line: DEF-0247, DEF-0248, DEF-0255. DEF-0255 is the next contract.
- Stay open for the contract's reasons: DEF-0011, 0030, 0093, 0095, 0100, 0101, 0105, 0131, 0137, 0139, 0152, 0185, 0187, 0213, 0236, 0237 and 0246.

## Numbers
Items opened 1 (DEF-0261); closed as done 4 (DEF-0149, DEF-0192, DEF-0249, DEF-0260). Dropped 0; dated entries on other open items 3 (DEF-0247, DEF-0248, DEF-0255); accepted limits 19 (10 of the contract, 9 of the reviews). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 81 and 78. Of them with 'Blocks v0.1: yes': 13 and 12.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-333-acceptance.md): first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 4; batch 25 0; batch 26 18; these make 56. Batch 27 24. Batch 28 14. Owed in all 94, from 97.
The decision agent's reading behind these totals (D-11386 (4)): TASK-334 closes items as done, so it is a clean-up task, the third accepted task of batch 29. In the order of revision 22, DEF-0149 (open since 2026-11-19) is credited to batch 22, from 1 to 0; DEF-0192 (open since 2026-12-07) to batch 24, from 5 to 4, since batches 22 and 23 then owe nothing; DEF-0249 (opened in batch 26 and open at its end) to batch 26, from 19 to 18. DEF-0260 was opened after batch 28's end and counts toward no rise. The batch count at main is read after the records commit by count_batches.py.
