# DEF-0188: the drift guard of the copied test state helpers does not read a copy bound through a dynamic form

- Status: open
- Opened: 2026-12-07 (../History/2026-12/2026-12-07-1400-m8-stage-8-task-230-accepted-def-0182-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-9192 (ruling 2, W3) and the decision that approves the records commit of TASK-230
- Decision group: A (test code within the self-build)
- Blocks v0.1: no (a test-side guard; a miss needs a copy of a listed helper written through a dynamic form; none exists; no src or governor path)
- Scheduled in: v0.2 or later (concept section 16): no such copy exists today

## What
tests/unit/test_runner_state_copies.py (after TASK-230) reads every .py file under tests/ and counts the names bound in any form a reading of the code can see. A copy of one of the eleven COPIED names that is bound through exec, eval, setattr, a write through globals(), vars(), locals() or a module's __dict__, or through a star import, is not seen: no static reading can resolve these.

If this is not done: the guard reports that the copies agree while a copy bound that way differs.

## Why deferred
D-9192: no static reading can resolve these forms. The copies that exist today are all seen (Grep of tests/ for the eleven names finds them only in the seven listed modules). The Grep of tests/ for the dynamic forms (D-9192 W3; read at D-9193 ruling 4 and D-9194 ruling 4) found 47 lines that use them, none of which writes a module-level name of a test file: each setattr targets an object passed in or saved, and tests/unit/test_decision_replay_watch.py writes the namespace of the src package aieos_bootstrap and restores it.

## Resume when
A copy of a listed state helper is added through a dynamic form, or the guard is next changed.

## Depends on
TASK-230; DEF-0182 (done).

## Log
- 2026-12-07: opened, in the records commit of TASK-230 (decision D-9192).
