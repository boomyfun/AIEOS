# DEF-0200: The test gaps and two incomplete test names of listed_change_check (TASK-258)

- Status: open
- Opened: 2026-12-09 (decision D-9711, the acceptance of TASK-258; the review of TASK-258's code, D-9710)
- Deferred by: decision agent (A41, A51), D-9711
- Decision group: A
- Blocks v0.1: no (the module is not called by anything yet; the gaps do not break the four promises of D-9693 C3)
- Scheduled in: a test-only task before the governor version T-A of plan A step 3 relies on the check (or in T-A's own tests)

## What
The Haiku 5.5 review of the code of TASK-258 and the decision agent's reading of AC5 found behaviours of src/aieos_bootstrap/listed_change_check.py that no test covers, and two tests whose names say "is refused" while their first assertion is a positive control:
- not covered: nested displays of constants; unittest.TestCase as a base positively; an AugAssign alias; try-handler names; with-as targets; del; keyword-only and lambda keyword defaults; dict ** unpacking; PEP 695 type parameters; isinstance with three arguments or with keywords; class-body names equal to import names; removal of a top-level constant or of a whole class; dunder or forbidden names of defs inside a class body; the shared-state limit of AC4 (iii); an unvetted base (by design: limit 1 of the acceptance);
- a test gap, not an AC5 item (D-9711): os, gc, inspect, ctypes and subprocess used in a changed body of a base that does not import them (the module refuses them through the method and attribute whitelists; no test says so);
- the two incomplete names: test_a_pair_that_is_not_seeded_is_refused (tests/unit/test_listed_change_check.py :226-229) and test_removing_a_class_member_that_is_read_is_refused (:277-284).
If this is not done: a later change of the module could lose one of these behaviours without a test failing.

## Why deferred
Closing it means a new commit of the test files and a repeat of the trial, the reviews and the pushes of rule 15 for names and coverage only; no finding breaks a promise (D-9710).

## Resume when
Before T-A (the governor version) relies on the check for a listed path, or in the same change as any change of the module.

## Depends on
TASK-258 (accepted); DEF-0194; DEF-0195; D-9710.

## Log
- 2026-12-09: opened, in the records commit of TASK-258.
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9715): stays open, Blocks v0.1: no; due before any decision that lets anything rely on listed_change_check.py (nothing calls it while auto-accept stays off, D-9693 C3).
- 2026-12-10 (session a8e50aac; TASK-278, task commit c6e9a76877543206bd7a318af94f7e90276e1526, accepted at D-10013 after the reviews of D-10012 and landed on main at D-10014, docs/runs/TASK-278-acceptance.md; decided by: decision agent (A41, A51), D-10013): not done. TASK-278 tests every point of :12-14 except one: the test of AC3 cannot fail if the AugAssign no-alias rule (listed_change_check.py :299) is removed, because both of its negatives are refused by other rules; the only input that rule alone decides, an AugAssign of the value pair metrics_report.METRIC_NAMES with metrics_report imported, is untested, so the point "an AugAssign alias" stays open. Added from the reviews of TASK-278 (departures of its test text, not of the module): the AC16 test name and docstring must name calls and attribute reads only, because a bare use of the unbound name (def f(): return os) is accepted; the AC13 docstring must say that it pins limit (6) of docs/runs/TASK-258-acceptance.md and does not approve it; the AC15 docstring must say "not judged again" instead of "an unchanged or lightly changed text is safe", and that it pins limit (1) and does not approve it; the AC8 docstring must not use the limit wording for intended behaviour. Status unchanged: open; the next clean-up task, test-only, in tests/unit/test_listed_change_check.py only.
