# DEF-0056: the review findings and limits carried from TASK-029, the audit copies

- Status: open
- Opened: 2026-10-12 (decision D-657)
- Deferred by: decision agent (A41), D-657 (the dispositions P1 to P16 of the five way-2 reviews; P8 and P10 carried as limits) and D-658 (C3).
- Decision group: A (limits of the audit copies within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16)

## What
- **P8, the order of the two calls** (reviewer R5): evaluation.evaluate_task derives its event id from the task's kept records, and the audit copies are records of the task; so copies written after an evaluation give a rerun of that evaluation a new event id, not a duplicate. The caller calls verification_records.record_evaluation before evaluate_task (stated in the module's docstring). No caller of both exists yet; the core's caller that runs them (DEF-0030) must keep that order or derive the evaluation's event id without the audit copies.
- **P10, a raising append** (R1, R2): when the writer's append raises, the record's status is reported as "not appended" although it may have been appended; the finding says the state is not known, and a rerun is safe (the event id is derived from the record id, so a rerun gives "duplicate" or a conflict).
- Carried from the contract (AC12): records.py does not gain specification 2 revision 3's keys session, ci_run and acs (DEF-0051, line 24); the policy version is not on an audit copy (specification 2 revision 4); at most one record of each name per task and evaluated commit is the caller's duty, and a rerun with other content under the same ids is refused by the writer as a conflict.
- Erratum E1 to AC8 (decision D-655): the decision record is compared in every key except reverify, uncovered and record_id, which is derived from the record's content; the first task commit's message says the audit copies "change no decision value", which E1 states exactly (P9).

## Why deferred
D-657 accepted the dispositions: P8 and P10 are properties of the caller and of the writer's results, not defects of the module; no caller of the core's functions exists yet.

## Resume when
When the core's caller that runs record_evaluation and evaluate_task is written (DEF-0030), or when a task changes either function's event id.

## Depends on
TASK-029 (accepted, decision D-658); DEF-0030.

## Log
- 2026-10-12: opened (decisions D-657 and D-658; session 556c5dd4).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 2, decision D-5265): read in full; a Grep of src finds no call site of record_evaluation( or evaluate_task( outside their definitions and DEF-0030 is open, so the event is not met; all of P8, P10, the AC12 carries and E1 to AC8 remain (the Log has only the opening). State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a). Status and Resume when unchanged.
- 2026-12-03 (session bd47a24b; TASK-195, accepted at D-8415, landed at D-8417; decided by: decision agent (A41, A51), D-8415, D-8417 and the decision that approves the records commit): the carried line (:13) that records.py does not gain ci_run is no longer true for ci_run: TASK-195 makes ci_run a record key of the CI class (records.py check_ci_run); the item's other lines are unchanged. Status unchanged. ../runs/TASK-195-acceptance.md
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned clean-up item of master plan section 6 point (6) (c) revision 18, under its clause that a planned item stops being planned only by a decision that records why it cannot be closed as done; this closes, drops or moves nothing, and the rises of batches 13 and 14 stay due in full. Why: it is scheduled in v0.2 or later (Log 2026-11-27) and its points belong to the core's caller, which is not written (Resume when; DEF-0030). Status, Blocks, Scheduled in and Resume when unchanged.
