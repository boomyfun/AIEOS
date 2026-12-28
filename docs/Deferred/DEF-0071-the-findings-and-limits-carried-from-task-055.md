# DEF-0071: the findings and limits carried from TASK-055

- Status: open
- Opened: 2026-10-16 (decisions D-1053, D-1054, D-1055)
- Deferred by: decision agent (A41), D-1053 (dispositions J1 to J8), D-1054 (its own review's residuals) and D-1055 (TASK-055's acceptance).
- Decision group: A (limits of an accepted task).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16): statements of behaviour that stays; no wrong result is named (master plan section 6 point (6) (f))

## What
- **J4 (R2):** the rule keys on the outcome value 'fail'; records.py:350 admits only pass, fail and blocking today; a new outcome value would need this rule revisited.
- **J6 (R3):** TASK-055's property test drives out-of-form records only through extra_records, because the log rejects them at append; no out-of-form blocking record is generated. The path is TASK-054's and unchanged.
- **H5 (carried from DEF-0070):** records are selected by the event envelope's task_id, not by the record's subject; for the log, eventlog ties a record.added's task_id to its subject; extra_records are not selected by task_id and the governor skips another subject.
- **A note of decision D-1054:** a record whose id is in form but that governor.py:347-349 cannot write is "not used" by the governor; since it does not count as kept there either, a left-out twin cannot hide anything the governor would use. No action.
- **Limits (TASK-055's AC3 and AC8):** a task with such a record is refused at every evaluation, the rerun included and also after a later task.approved and a new submission, and stays in VERIFYING or IN_REVIEW until superseded by a new task; the rule over-refuses (a left-out 'fail' whose absence changes nothing, such as a stale one or one about another subject, refuses too); one given only through extra_records refuses only while given; event_id_of, the governor and records.py's uniqueness rule unchanged; the limits of TASK-053 (its AC7) and TASK-054 (its AC8) stand; no conformance set or fixture changed.
- J5, J7 and J8 needed no change (D-1053).

## Resume when
- With a hardening task after M5's violation path, or any task that touches evaluation.py or records.py's outcome set.

## Log
- 2026-10-16: opened (D-1053, D-1054, D-1055).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 3, decision D-5266): read in full; evaluation.py is unchanged since TASK-102 and `git log -S'OUTCOMES = frozenset' -- records.py` printed only 0ba0c8e (TASK-001), so the outcome set is unchanged and the event is not met; all of J4, J6, H5, the note of D-1054 and the limits remain (the Log has only the opening). State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review.
- 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision agent (A41, A51), D-11539 and D-11541): not taken by TASK-345, which changed evaluation.py (the Resume when): J4, H5 and the limits are statements of behaviour that stays, so the item stays open whatever that task did.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0.2 or later: statements of behaviour that stays; no wrong result is named. No new finding; the item stays open.
