# DEF-0182: the drift guard of the copied test state helpers does not see some forms and places of a copy

- Status: open
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-1345-m8-stage-8-task-216-test-state-copies-guarded-def-0036-0046-0114-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8934 and the decision that accepts TASK-216
- Decision group: A (test code within the self-build)
- Blocks v0.1: no (a test-side guard; a miss needs a new copy written in an unusual form or place; no src or governor path)
- Scheduled in: v0.2 or later (concept section 16): no such copy exists today

## What
tests/unit/test_runner_state_copies.py can pass while a copy that drifted is not seen:
- definitions() counts only a module-level function (ast.FunctionDef, line 29) and a single-name assignment (ast.Assign with one Name target, line 31): an extra copy in an unlisted module written as an annotated, async, tuple or chained definition, or nested in a module-level statement, is not reported (in a listed module such a form shows as "defines it 0 times", which fails);
- tree_sources() reads only test_*.py files directly under unit, integration and property (lines 60-61): a copy in a subfolder, a conftest.py or a helper module is not seen.

If this is not done: the guard reports that the copies agree while an unseen copy differs.

## Why deferred
D-8934: a fix is a change of the bytes TASK-216 pinned, and the copies that exist today are all seen.

## Resume when
At the next change of tests/unit/test_runner_state_copies.py, or when a new copy of a listed state helper is added.

## Depends on
TASK-216; DEF-0036 (done); DEF-0046 (done).

## Log
- 2026-12-05: opened (session 3f15befe; D-8933, corrected by D-8934).
