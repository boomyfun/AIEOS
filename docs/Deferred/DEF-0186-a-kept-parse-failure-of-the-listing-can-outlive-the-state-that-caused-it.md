# DEF-0186: a kept parse failure of the test-to-AC listing can outlive the process state that caused it

- Status: open
- Opened: 2026-12-06 (../History/2026-12/2026-12-06-0900-m8-stage-8-task-226-accepted-def-0161-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-9115 (found by the second review of the task change of TASK-226)
- Decision group: A (tests and a checker within the self-build).
- Blocks v0.1: no (no test sets such state, and the listing has no caller in the core)
- Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review

## What
_parse in src/aieos_bootstrap/ac_tests.py treats any exception as "does not parse" (:122-127), and whether ast.parse succeeds on one exact text can depend on the process's state: a warnings filter set to error, the recursion depth, or a passing MemoryError. Since TASK-226 the first outcome is kept for the exact text for the life of the process, up to the limit of 4096 texts (:338-349), so a later listing in the same process can differ from one with nothing kept.

If this is not done: a passing failure of the parser is kept, so later listings in the same process report a text that parses as malformed, or the reverse.

## Why deferred
TASK-226's AC0 fixes the committed bytes, and point (6) (a) does not allow it as an accepted limit, because it can make a check give a wrong result (D-9115).

## Resume when
The next change of src/aieos_bootstrap/ac_tests.py, or the task that gives the core a caller of the listing.

## Depends on
DEF-0161 (closed by TASK-226).

## Log
- 2026-12-06: opened, in the records commit of TASK-226 (decision D-9115).
