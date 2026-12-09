# DEF-0199: Specification 4 lines 94 and 114 still say that L2 is "Auto-accept task ≤ medium risk" and that auto_accept cannot be expressed while C13 is not PASS

- Status: closed (2026-12-09, by the specification 4 change-set on main: revision 6 and the decision matrix row F144, commit 0a34589c; decided at D-9679 and D-9680, pushed at D-9681)
- Opened: 2026-12-09 (decision D-9675; the limit AC10 (1) of TASK-257, accepted at D-9673)
- Deferred by: decision agent (A41, A51), D-9675
- Decision group: A (specification 4 is a delegated text, changed by its own decision; whether a Genesis text binds it is checked in that change-set's request)
- Blocks v0.1: no (proposed by the decision that approves this item: the sentences do not change what the function does, and the acceptance of TASK-257 states them as a limit)
- Scheduled in: a separate change-set after TASK-257 and before any threshold or raise (D-9664, D-9668 AC10 (1))

## What
docs/specs/spec-04-verification-and-evidence.md section 9, line 94, says that L2 is "Auto-accept task ≤ medium risk khi đủ assurance" (concept line 622) and that `auto_accept` cannot be expressed while C13 is not PASS; its open point (o6) at line 114 says that L2 for gov-AIEOS stays the owner's while P-CRED or C13 is not PASS. Since A99 (C13 is no condition) and A102 (CR-003 entry Đ1: the high and critical classes are within the L2 bound by default; the product function no longer refuses them: TASK-257), both are out of date.

If this is not done: a reader of the specification sees an old limit that the product no longer has.

## Why deferred
The change of a delegated specification is its own decision with its own text; TASK-257's contract kept docs/** out of its write set.

## Resume when
Next: after the landing of TASK-257, before the first threshold or the first raise of a high or critical class.

## Depends on
A99; A102; CR-003 entry Đ1; DEF-0196 (closed); TASK-257.

## Log
- 2026-12-09: opened, in the records commit of TASK-257 (D-9675).
- 2026-12-09: closed: the status line, the Drafted under line, line 94 and the open point o6 of specification 4 now follow CR-003 and A99, A102 (revision 6), and the decision matrix row F144 records the change; commit 0a34589c, pushed at D-9681 (D-9682 C7).
