# DEF-0172: a later ADV-02 fixture version whose records go through the log, so the M13 control shows the profile met again

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-0900-m8-stage-8-task-201-the-derived-channel-check-applied-landed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8558 C5 (path (C)), D-8569 C3
- Decision group: A (a new frozen fixture version needs its own task and freeze row)
- Blocks v0.1: no (M13's own requirement still holds: without the violation the case does not give REJECT; only the stronger fact, that the profile is met, is not shown)
- Scheduled in: v0.2 or later (concept section 16): a stronger test fixture only, which needs a new frozen version

## What
Since TASK-201 the records a conformance case gives as extra_records are lowered (no ci_run, no event envelope), so without the violation the frozen ADV-02 case gives INSUFFICIENT_EVIDENCE, not NEEDS_REVIEW with nothing missing (D-1086). A later version of the fixture whose records go through the log with ci_run and ci_fetch facts would restore that control. It needs a new frozen fixture, a decision-matrix freeze row, CI-run facts in the runner's read stand-in and, with them, a specification change.

If this is not done: the M13 control shows only that without the violation the case does not reject.

## Why deferred
TASK-201 keeps the frozen fixture bytes and restates the control (D-8558 path (B)).

## Resume when
When a new version of ADV-02 or of the runner's capability-boundary path is planned.

## Depends on
conformance-files.md :147; D-1079, D-1086, D-8558.

## Log
- 2026-12-04: opened, in the records commit of TASK-201.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none"). Status, Blocks v0.1 and Resume when are unchanged.
