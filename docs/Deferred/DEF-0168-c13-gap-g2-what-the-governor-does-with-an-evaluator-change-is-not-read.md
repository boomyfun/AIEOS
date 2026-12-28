# DEF-0168: C13 gap G2: what the governor does with an evaluator change is not read, and the step that reports it never fails

- Status: open
- Opened: 2026-12-03 (../History/2026-12/2026-12-03-0100-m8-stage-8-the-c13-control-design-draft-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8315, D-8316
- Decision group: A
- Blocks v0.1: no (the report exists; nothing depends on a block)
- Scheduled in: v0.2 or later (concept section 16), with the next change of the evaluator-path steps or of `scope_reconcile.evaluator_from_workflow`: whether the report should block is a C13 question with no design

## What
The CI step "GOV-003 evaluator paths" reports "evaluator change: yes (N of M changed paths)" and passes; it never fails (aieos-checks.yml :546-617, comment :552-556; gate_records.py :38-41 leaves it out of the gate for that reason). The governor reads the evaluator list from the base's workflow through `scope_reconcile.evaluator_from_workflow` (scope_reconcile.py :304; workflow :623-624) and takes no list if the two copies differ. What the governor then does with an evaluator change (a refusal, a route to review, or only a flag) was not read in the C13 design draft. A decision to make the report block would be a change under `.github/` (A66, its own decision). See `docs/plan/c13-control-design.md` section 2 and section 3 rows 1, 2, 4.

If this is not done: an evaluator change is reported and judged by the base version, as today; whether that blocks acceptance stays unread.

## Why deferred
A read first: the design file records the gap and does not change any step.

## Resume when
When a task changes the evaluator-path steps or `scope_reconcile.py`, or when the C13 controls are planned as tasks.

## Depends on
DEF-0110; DEF-0111; DEF-0154; DM B17; DM A66.

## Log
- 2026-12-03: opened, in the records commit of the C13 design file.
- 2026-12-05 (session 3f15befe; a read at 75d08a750e5b828a0bf4c9bd3dece6f588e34d30; decided by: decision agent (A41, A51), D-8989 and the decision that approves this records commit): read; what the governor does with an evaluator change: governor.py takes no input that says "evaluator change" and reads no evaluator list and no CI report. It sees the change only through the changed paths: such a change is never auto-accepted (governor.py :690-694; every class has auto_accept false, evaluation-policy-gov-aieos.md :88-92); the GOV-003 article of that policy (:41-43) adds an ai_review entry to the profile; for a path of EVIDENCE_DEFINING_PATHS or a dot-first path, weakens_evidence is set (evaluation_derive.py :91-103) and a decision agent approval does not count (governor.py :406-412); for the other evaluator paths a delegated approval can count. So the change is not refused as such; it goes to review. Correction to the text above: the reader of the evaluator list through scope_reconcile.evaluator_from_workflow is the scope-drift caller (scope_reconcile.py :403-406), not the governor. Not resolved: the report still never fails; whether it should block is a question of C13 control work and a change under .github/ (A66), and no other open deferred item carries it, so this item stays open. The text under "What" is not changed.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no condition of L2 since A99 (the owner's word); the work of this item is no longer on the path to L2 and is kept as optional protection. Status, Blocks and Resume-when are unchanged.
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned clean-up item of master plan section 6 point (6) (c) revision 18, under its clause that a planned item stops being planned only by a decision that records why it cannot be closed as done; this closes, drops or moves nothing, and the rises of batches 13 and 14 stay due in full. Why: its open point, whether the report should block (Log 2026-12-05), is a C13 control question with no design, no longer on the path to L2 (Log 2026-12-08). Status, Blocks, Scheduled in and Resume when unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none; with the next change of the evaluator-path steps or of `scope_reconcile.evaluator_from_workflow`"). Status, Blocks v0.1 and Resume when are unchanged.
