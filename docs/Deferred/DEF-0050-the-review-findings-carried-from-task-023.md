# DEF-0050: the review findings carried from TASK-023, the stale-evidence computation

- Status: open
- Opened: 2026-10-11 (decisions D-551 and D-552)
- Deferred by: decision agent (A41), D-551 (Q2 and C4: the dispositions of the five way-2 reviews of TASK-023) and D-552 (Q1 and C3: two narrowness points of the fix).
- Decision group: A (tests and readings within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16)

## What
- TASK-023 (src/aieos_bootstrap/stale.py, specification 4 section 3 rules 2 and 3 and section 7 item 3) was reviewed at its first task commit 8cc5af05 by five way-2 reviews (all pass, no blocking finding); six findings were fixed in the task's second commit 2b7bf152 (decision D-551) and read by the decision agent instead of a second round (decision D-552). These are carried:
- F3: an unknown key of the inputs is reported only after the nine named keys have passed; this follows AC1's order and needs no change; state it if AC1 is revised.
- F4: extra keys inside a record pass silently, as AC1 says ("other keys ignored").
- F6 and F7: the first task commit's message calls the four readings of decision D-544 "of what cannot be checked" and says all 25 of TASK-022's records are stale "after a later change"; one of the 25 is stale by the rule that treats a commit of unknown order as earlier. The second commit's message corrects both; both messages stay as pushed.
- F8: the unit test of the module's effects checks a fixed list of names; its docstring reads broader than that list (the import test covers the rest).
- F9: a changed path with about a thousand or more "/" separated names could make resume_check's recursive matching raise RecursionError, which stale calls; the same limit applies to resume_check itself (its own area, DEF-0035), and TASK-023 could not change resume_check.
- F10: trigger_commit is not required to be one of the base commits; the facts are the caller's.
- Two points of the fix (decision D-552 Q1): the empty patterns list is uncovered for every kind of entry, but the new test covers it for interface and schema entries only; the second commit's message names only interface and schema entries.
- The readings that TASK-023 states as proposed (decisions D-544 Q2 points 1 to 4, D-548 Q2 and Q3, D-551 Q2) wait for specification 4's next revision to be adopted or replaced.

## Why deferred
D-551 Q2: these findings are non-blocking, and fixing them was not worth a further round; the ones that touch resume_check or the specification belong to their own change.

## Resume when
- F9: at the next task that changes resume_check, or the task that gives the core a caller of stale (DEF-0030).
- F3, F4, F6 to F8, F10 and the two fix points: at a later task that changes stale.py or its tests.
- The readings: at the next revision of specification 4.

## Depends on
Nothing.

## Log
- 2026-10-11: opened (decisions D-551 and D-552; session 953a7328).
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled F3 and F4 (src/aieos_bootstrap/stale.py:10-11), F8 (tests/unit/test_stale.py:316), the empty patterns for a path entry (test_stale.py:159); open F6, F7 (commit messages, cannot change), F9, F10, fix point 2 (the second commit's message), and the readings that wait for specification 4's next revision. Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 2, decision D-5265): read in full; the event for F9 occurred: TASK-122 changed resume_check.py (837f4ec, 2026-11-05, import and pins) and did not take F9; the rest not met (stale.py and its tests unchanged); open per the Log of 2026-10-30: F6 and F7 (commit messages, cannot change), F9, F10, fix point 2, the readings that wait for specification 4's next revision. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a). Status and Resume when unchanged.
- 2026-12-20 (session a8e50aac; TASK-315 accepted as built, D-11054; landed D-11055 and D-11056; docs/runs/TASK-315-acceptance.md; decided by: decision agent (A41, A51), D-11058): TASK-315 changed src/aieos_bootstrap/stale.py (rule 2 and its docstring: an id with no current version is stale by intent_version) and tests/unit/test_stale.py (:100-:105). No point of this item is taken, each by its reason number of D-11005 (2) (scope314-3.md, pinned in the acceptance): F9 (4), it needs resume_check.py, which the task may not change; F10 (3), it needs a stale.py input rule beyond the task's rule 2 change; F6 and F7 (5), commit messages, which cannot change, and fix point 2, a commit message, likewise; the readings that wait for specification 4's next revision (4). F3, F4, F8 and the empty patterns were settled by TASK-102 (the Log line of 2026-10-30 above). State: open; Blocks v0.1: no; Scheduled in: v0.2 or later (concept section 16), unchanged.
- 2026-12-22 (session a8e50aac; TASK-326 accepted, D-11302; docs/runs/TASK-326-acceptance.md; decided by: decision agent (A41, A51), D-11302 and D-11304): F9 is taken by TASK-326 (resume_check's meet no longer recurses, so stale no longer raises RecursionError on a changed path with many names). The other open points are unchanged; status open.
