# DEF-0160: the test-to-AC listing does not follow an attribute store or del on a test class from outside its body

- Status: done
- Opened: 2026-11-29 (../History/2026-11/2026-11-29-0130-m8-stage-8-task-178-n3-accepted-and-landed-three-items-closed-228f426b.md)
- Deferred by: decision agent (A41, A51), D-7960 (found by the review of the task change of TASK-178, ruled at D-7952)
- Decision group: A (tests and a checker within the self-build).
- Blocks v0.1: no (the listing has no caller in the core, and the gap needs an attribute store on a test class from outside its body)
- Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review

## What
src/aieos_bootstrap/ac_tests.py counts only the last binding of a test name in its scope (TASK-178 AC1), but an attribute assignment, augmented assignment or del on a class from outside its body (for example Case.test_m = None) replaces or removes a method that the listing still counts. The module docstring says so. A run-time binding of this kind is outside AC1 of TASK-178, so a fix needs its own contract.

If this is not done: a replaced or removed method can claim a criterion, so a criterion can be reported as named when its only test never runs.

## Why deferred
TASK-178's AC1 does not include such a store (D-7952), and point (6) (a) does not allow it as an accepted limit, because it can make a check give a wrong result (D-7960).

## Resume when
The next change of src/aieos_bootstrap/ac_tests.py or its tests, or the task that gives the core a caller of the listing.

## Depends on
DEF-0049 (closed by TASK-178).

## Log
- 2026-11-29: opened, in the records commit of TASK-178 (decision D-7960).
- 2026-12-01 (session 228f426b; TASK-184, accepted at D-8057, commit 444b24a4ffa8a75d88e596b5225271461322ca56, docs/runs/TASK-184-acceptance.md; main CI runs 46590808034 and 46590808151 success): closed, done (D-7753 Q0). The point (:11, :13) is held by AC1 and AC2, with the further forms of AC3 to AC5 that D-8010 C7, D-8036 and D-8046 put under it (src/aieos_bootstrap/ac_tests.py :179-:305; tests/unit/test_ac_tests.py :263-:427). Limit L1 of that acceptance states the routes not followed; the module docstring no longer says an outside attribute store leaves the method counted.
