# DEF-0189: the first caller of the test-to-AC listing must take up the limits of TASK-231, and its docstring wording needs corrections

- Status: open
- Opened: 2026-12-07 (../History/2026-12/2026-12-07-1900-m8-stage-8-task-231-accepted-def-0186-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-9198 (R5) and D-9220 and the decision that approves the records commit of TASK-231
- Decision group: A (a checker within the self-build).
- Blocks v0.1: no (the listing has no caller in src, .github, scripts or tools; a raise fails closed)
- Scheduled in: v0.2 or later (concept section 16): no caller exists today

## What
TASK-231 (DEF-0186) made the listing in src/aieos_bootstrap/ac_tests.py keep an entry only when the text parses, in the state that made it. Its acceptance (docs/runs/TASK-231-acceptance.md) states limits (1) to (17). Master plan point (6)(a) is met for them (D-9198 R5) because no caller of the listing exists and a first caller takes the cases up: that event is the one this item tracks. The cases: a listing raises (it does not give a malformed finding) for any exception of the parse other than SyntaxError and ValueError, and a RecursionError or MemoryError may belong to the text (a parser stack overflow on Python before 3.14); the C stack depth and the memory are not keys; catch_warnings is not thread safe; a blocking record that listing_record would give is not produced where listing raises. The docstring and test wording to correct (line numbers of src/aieos_bootstrap/ac_tests.py at commit 32cc340e): the "failure of the process's state" classification (the module docstring :8 and :83-84, _parse's docstring :142-143, listing's docstring :430-431, the commit message), the "the probe showed" sentence of _state at :358 for the recursion limit (three probe cases only), the ValueError "cannot be encoded" claim of _parse at :141 (no evidence), the incomplete "kept in the process, by the exact text" at :78-79, and the unit test docstring that says the limit is set "to 0" (the code sets 0 if saved else 5000).

If this is not done: a caller treats a raise of the listing as a malformed finding or the reverse, or a docstring keeps saying more than the code shows.

## Why deferred
D-9220: the findings are wording; no result is wrong and a raise fails closed; the contract fixed the write set and a correction is a new commit with a new review pair.

## Resume when
The first caller of the listing or of listing_record appears in src, .github, scripts or tools, or the next task that changes src/aieos_bootstrap/ac_tests.py or tests/unit/test_ac_tests.py.

## Depends on
TASK-231; DEF-0186 (done).

## Log
- 2026-12-07: opened, in the records commit of TASK-231 (decision D-9220, D-9221).
