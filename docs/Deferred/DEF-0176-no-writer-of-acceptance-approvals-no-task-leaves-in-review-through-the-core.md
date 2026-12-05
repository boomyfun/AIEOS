# DEF-0176: no writer of acceptance approvals: no task leaves IN_REVIEW through the core

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-1130-m8-stage-8-the-def-0171-review-def-0175-and-def-0176-opened-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8639 and the decision that approves the records commit
- Decision group: A (a design; a writer of acceptance-kind approvals also falls under the D-8380 owner trigger)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, before the exit review

## What
The governor lets a task leave IN_REVIEW only by an approval whose approval_binding is of kind acceptance and names the task's content hash. Rule (A) of the derived-channel check looks for that hash among the recorded acceptances, which nothing supplies, so such a record is lowered whoever wrote it, and no module of src writes one (found by search on 2026-12-04).

If this is not done: a task that needs the approval is accepted only outside the core.

## Why deferred
D-8583 left acceptance bindings out of the v0.1 answer of DEF-0171; whether v0.1 needs this path is this item's analysis.

## Resume when
After the records commit that opens it.

## Depends on
Specification 2 section 10 point 11 (A); governor specification section 5; D-8380, D-8583; DEF-0171.

## Log
- 2026-12-04: opened, in the records commit of the DEF-0171 review.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8983, D-8985 and the decision that approves this records commit): DEF-0171 is closed; acceptance-kind approvals, which its text also named, are held here (derived_facts.py supplies no acceptances).
