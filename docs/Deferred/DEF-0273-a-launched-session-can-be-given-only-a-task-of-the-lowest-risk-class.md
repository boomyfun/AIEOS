# DEF-0273: a launched session can be given only a task of the lowest risk class

- Status: open
- Opened: 2026-12-29 (D-11903 (3); found while the reading for v0.2 was made)
- Deferred by: decision agent (A41, A51), D-11903 (3)
- Decision group: A (self-build)
- Blocks v0.1: no (the refusal is the concept's own rule, lines 290 and 501, applied to the bound that the owner set at DM A74; no task of v0.1 can remove it without a new owner answer; it fails closed and the exit review tells the owner)
- Scheduled in: v0.2 or later (concept section 16), a candidate for the first work of v0.2; raising the bound stays the owner's

## What
The Resume Check answers "STOP: runtime insufficient" (check 7) for every task above the class low, so a session can be launched only for a low task:
- **A drafting task.** Every `aieos import`, and every `aieos run` whose paths are not all low, writes a task of risk critical (`launcher.py` :2048 and :2283), although the files that a drafting task writes (`docs/proposals/**`) are low by rule R1.
- **A change of code.** In the self-build a change under `src/` or `tests/` is high, because rule R3 covers both folders until an architecture names the components (`resume_log_inputs.py` :41 and :42).
- The run templates allow no shell command (`launcher.py` :2222), so such a session could run no test.

Raising `max_risk` in `.aieos/project.yaml` changes nothing by itself. Four things hold the bound: `adapter_declaration.py` :225 and :226 answer "low" for every declared adapter; `writer.write_policy` is create-only (DEF-0120); the evaluator list needs the owner's reversal of A82 (DEF-0121); the form of a measurement is open and the owner's (specification 2 :252 and :253).

Found by reading and from the tests of TASK-117, not by a launch. All 23 contracts in `.aieos/tasks` are low.

If this is not done: no launched session can draft the proposals of an idea or write software.

## Why deferred
The bound is the owner's (DM A74): every higher class stays blocked until a measurement.

## Resume when
The owner answers a question on the bound, or the plan of v0.2 is drawn up.

## Depends on
Nothing. Related: DEF-0101, DEF-0105, DEF-0120, DEF-0121.

## Log
- 2026-12-29: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-11903 (3) and D-11909).
