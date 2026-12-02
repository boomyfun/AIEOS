# DEF-0168: C13 gap G2: what the governor does with an evaluator change is not read, and the step that reports it never fails

- Status: open
- Opened: 2026-12-03 (../History/2026-12/2026-12-03-0100-m8-stage-8-the-c13-control-design-draft-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8315, D-8316
- Decision group: A
- Blocks v0.1: no (the report exists; nothing depends on a block)
- Scheduled in: none; with the next change of the evaluator-path steps or of `scope_reconcile.evaluator_from_workflow`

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
