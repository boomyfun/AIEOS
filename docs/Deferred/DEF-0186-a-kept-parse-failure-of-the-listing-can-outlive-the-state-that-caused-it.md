# DEF-0186: a kept parse failure of the test-to-AC listing can outlive the process state that caused it

- Status: done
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
- 2026-12-07 (session 3f15befe; TASK-231, commit 32cc340eddb29df75d7155312beba487c43c3f3d, docs/runs/TASK-231-acceptance.md; branch CI runs 47686755065 and 47686755022 and main CI runs 47689545989 and 47689545999 success; decided by: decision agent (A41, A51), D-9192 to D-9221; master plan revision 17): closed, done, point by point. Point B: src/aieos_bootstrap/ac_tests.py keeps the entry of a source text only when the text parses, so a failure is never kept. Point A: the parse runs under warnings.catch_warnings with every warning ignored, so no warnings filter of the caller changes the answer and none is left behind; only a SyntaxError or a ValueError of the parse makes a text malformed, and any other exception reaches the caller and is never kept. A kept success is keyed by the text, the int-digit limit (None where the interpreter has none) and the recursion limit in force, and is kept only if both limits are unchanged after the parse. Ten tests were added and one replaced in tests/unit/test_ac_tests.py (53 tests), and the tree test accepts TASK-231. NOT settled, carried by limits (1) to (17) in the acceptance and by the item DEF-0189 (opened with this commit): the classification of a RecursionError or MemoryError of the parse as a failure of the process's state is the worker's reading (a parser stack overflow may depend on the text); the C stack depth and the memory are not keys; catch_warnings is not thread safe; the docstring wording of the review findings F1, H1, H3, H4, H5 and F2 is to be corrected at the next change of the module or when the first caller of the listing appears. Status: done; Blocks v0.1: no.
