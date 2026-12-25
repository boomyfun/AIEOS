# Session a8e50aac, stretch to D-11526 (UTC+7, 2026-12-25): M8, TASK-344, ci_evidence refuses a step that said no task and a test step that ran no test

> - **Status:** working record, non-authoritative; drafted by the worker from the decision files, approved by the decision agent and carried by the records commit; a claim, not evidence. The time in the file name is approximate. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

## What happened
- D-11513: the records commit of TASK-343.
- D-11514: specification 2 revision 40 with its matrix row.
- D-11515 and D-11516: the contract of TASK-344 and its documents push.
- D-11517 to D-11519: the code of TASK-344, its two reviews, a mend before the first push with two new reviews, and a stop at its staging step.
- D-11520 to D-11522: the task branch pushed and its CI read, mismatches 0, with two stops on the way; a probe of the refusals for the three test types.
- D-11523 and D-11524: the acceptance (advisory; no human reviewed the change). D-11523 did not take effect.
- D-11525: landed on main at 07134a5a3bedcb3bf099bf7c7c9f6fc08402ba7c; main's CI read, mismatches 0.
- D-11526: these records; open items 75 (blocking 10), unchanged.

## Stops
- D-11519: a released "git add" was typed with a third path. The third path staged nothing; the chain stopped, rightly. The two stop reads shared one message.
- D-11521: a released command of D-11520 stated 34 lines for a file of 35. The stop was right; the wrong figure was the decision agent's.
- D-11522: a released command of D-11520 put a flag directly after Python's name, which the owner's command guard refuses before it runs. The wrong text was the decision agent's.
- D-11524: the replay command of D-11523 (TX1) gave the new side the old clone, so the new code stopped before it judged the data; the four comparisons said nothing. The command was the worker's draft, released without the fault being seen: a miss on both sides. Nothing was rerun under D-11523; the new side ran again on its own clone under D-11524 and agreed.

## Slips owed since D-11513
- D-11514: the compaction step ran after two Writes and three reading calls (a second late step in a row).
- D-11515: a call only listed scratch folders and was not released.
- D-11516: the compaction step ran after a writer and scratch steps; the writes in the repository came after it.
- D-11517: two calls shared messages (W1c with RD, CG4 with CBc).
- D-11518: late Reads after a compaction boundary.
- D-11523 chain (D-11524 (9)): G1 shared its message with a Read, TX2 with a Grep and a Read; the two stop reads were not run.
- D-11525 chain (D-11526 (2)): G1 shared its message with a Read, and CG5 with two Writes of scratch drafts.

## Next
Specification 2 revision 41 with its matrix row, then specification 4 revision 8, each by its own decision. What D-11404 lists under NEXT 4 stays owed.
Full account: `docs/runs/TASK-344-acceptance.md` and `docs/tasks/TASK-344.yaml`.
