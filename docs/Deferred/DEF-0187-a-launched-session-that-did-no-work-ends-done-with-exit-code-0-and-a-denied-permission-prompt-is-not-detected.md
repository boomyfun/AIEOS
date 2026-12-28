# DEF-0187: a launched session that did no work ends "done" with exit code 0, and a denied permission prompt is not detected

- Status: open
- Opened: 2026-12-06 (../History/2026-12/2026-12-06-1230-m8-stage-8-task-227-accepted-def-0147-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-9120 and the decision that approves the records commit of TASK-227 (the point is carried from DEF-0147's Log of 2026-11-27, itself from DEF-0140 at its closing)
- Decision group: A (the launcher and the runtime starter within the self-build).
- Blocks v0.1: no (no wrong acceptance follows: a session that did no work submits nothing, so nothing reaches review)
- Scheduled in: v0.2 or later (concept section 16): a session that did no work submits nothing, so nothing is accepted; a denied prompt needs a measurement of the runtime first (master plan section 6 point (6) (f))

## What
`aieos launch` ends "done" with exit code 0 when the session returned and made no change: the capture step answers "none" (src/aieos_bootstrap/capture_submit.py) and adds findings only, and the result stays "done". A session whose permission prompt was denied ends the same way: the starter (src/aieos_runtime/claude_starter.py) does not report a denied prompt.

If this is not done: a script or a reader of the exit code takes a session that did nothing as a success.

## Why deferred
Detecting a denied prompt belongs to the runtime starter, and turning a no-change session into a refusal would change the launch's result for tasks whose honest end is no change. TASK-227 changed only the launcher's root-after check (D-9120).

## Resume when
Where the end-of-run result of a launch is judged mechanically, or the next change of the runtime starter's result or of the launch result.

## Depends on
none.

## Log
- 2026-12-06: opened, in the records commit of TASK-227 (decision D-9120).
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned clean-up item of master plan section 6 point (6) (c) revision 18, under its clause that a planned item stops being planned only by a decision that records why it cannot be closed as done; this closes, drops or moves nothing, and the rises of batches 13 and 14 stay due in full. Why: the denied prompt is not observable as the starter is built (src/aieos_runtime/claude_starter.py :10-13, :108-112) and how the pinned build reports a denial is measured nowhere; the no-change point would change the launch result that specification 7 states and needs a choice for tasks whose honest end is no change (Why deferred); closing one point and moving the other would count as dropped, not done. Status, Blocks, Scheduled in and Resume when unchanged.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0.2 or later: a session that did no work submits nothing, so nothing is accepted; a denied prompt needs a measurement of the runtime first. No new finding; the item stays open.
