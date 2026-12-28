# DEF-0059: the review findings and limits carried from TASK-032, the execution path

- Status: open
- Opened: 2026-10-15 (decision D-692)
- Deferred by: decision agent (A41), D-692 (the dispositions P1 to P14 of the five way-2 reviews; the items carried) and D-693 (C3).
- Decision group: A (limits of the execution path within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16): P6 and P14 are never given by the real check and writer, P7 is a test point, and P8 is a stated crash limit whose recovery needs its own design (DEF-0157)

## What
- **CONTINUE with a state effect** (R2, R3; P6): a record whose decision is CONTINUE or CONTINUE_WITH but whose state_effect is not empty is appended with its effect and then granted the lease; it is not refused. The real resume_check.check never gives such a record (its _effect returns no event for those decisions), so only a stand-in check can; tests show the grant comes after every event.
- **A valueless "done" release** (R2; P14): a StoreResult with result "done" and no value gives released None in the result. The real writer.release_lease_token always returns the removed lease.
- **Leases out of form in the property worlds** (R3; P7): the property worlds now refuse appends, but never hold an expired or malformed lease; unit tests R2 and R11 cover those cases.
- **The kept lease's unchecked holder** (R1; P13; decision D-687 M4): on CONTINUE or CONTINUE_WITH for a task IN_PROGRESS, the kept lease is the store's held lease; whether grant_request's holder and session hold it is not checked, since writer.held_lease gives no holder. Carried to the caller (specification 3 section 1, "a lease it still holds").
- **A partial state effect** (R4; P8): a crash, or a refused or raising append, can leave a record with only part of its state effect (for example decision.execution and its conflict.detected without its task.blocked). The next Resume Check decides again under a new log_seq and appends a new record and its whole effect; the earlier partial effect stays in the append-only log.

## Why deferred
D-692 accepted the dispositions: each case fails closed or is a stated limit in execution.py's docstring, and the real Resume Check and writer never produce the first two. (The worker's reason, not part of D-692: refusing more in these cases would change the text of an approved criterion, AC4 or AC7, beyond erratum E2.)

## Resume when
When a module first calls execute (the session start of specification 3 section 1, in a later milestone), when writer.held_lease is changed to give the holder, or at the review point at M4's exit.

## Depends on
TASK-032 (accepted, decision D-693); TASK-008 (resume_check.py); TASK-016 and TASK-028 (writer.py); DEF-0030 (point (i), the Resume Check's READY -> STALE alignment).

## Log
- 2026-10-15: opened (decisions D-692 and D-693; session 8dcd35e9).
- 2026-10-15 (session 218e5c55): M4 exited with named limits (decision D-756; docs/plan/m4-exit-review.md §3, after the owner chose Option C on 2026-10-15). Limit L-c: no module calls execute yet; the session-start caller of specification 3 section 1 comes with the runtime of M5 to M7.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 2, decision D-5265 with the corrections of D-5265 C2): read in full; the event 'a module first calls execute' occurred: src/aieos_bootstrap/adapter.py:156 calls execution.execute, introduced by TASK-051 (ca9fb45, 2026-10-16, `git log -S'execution.execute('`), the day after the Log's line that says no module calls it; the M4 review point passed (Log of 2026-10-15); `git log -L` shows writer.held_lease unchanged since TASK-102 and whether the 2026-10-19 changes gave the holder is not shown; all five What points remain. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): stays in M8 under point (6) (f): P13, on CONTINUE or CONTINUE_WITH the kept lease's holder and session are not checked (src/aieos_bootstrap/execution.py :111-:113, :415-:417), a path reached since src/aieos_bootstrap/adapter.py :156 calls execution.execute. Schedule unchanged.
- 2026-12-21 (session a8e50aac; TASK-320 accepted with named limits, D-11177; landed D-11178; docs/runs/TASK-320-acceptance.md; decided by: decision agent (A41, A51), D-11177 and D-11180): DEF-0030 point (i), named under Depends on, is done by TASK-320. No point of this item changes. Its first point stays true (the real check gives no event for CONTINUE or CONTINUE_WITH), and its other points lie in execute and the writer (TASK-320.yaml :9). Status, Blocks, Scheduled in and Resume when are unchanged.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is changed: P13 lets another session get the fencing token of the session that holds the lease, or end its lease. No new finding; the item stays open.
- 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision agent (A41, A51), D-11840): P13 is done: a task in progress goes on only for the session that holds its lease (on main at c72b7e961858756ae3302647e2eb67fcd1eb756c by D-11841). The rest stays: P6 and P14 are never given by the real check and writer; P7 is a test point; P8 is a stated crash limit whose recovery needs its own design (DEF-0157). Specification 3 section 1 is to say more clearly that "it" is the session and that a held task waits for any other session until the lease is released, or has expired and been removed; that goes with the specification revision for DEF-0235. No new finding. Status open and Blocks v0.1: no are unchanged; the owner re-approves the item in the groups of the M8 exit review.
