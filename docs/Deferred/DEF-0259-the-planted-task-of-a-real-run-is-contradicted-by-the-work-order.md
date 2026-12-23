# DEF-0259: the planted task of a real run is contradicted by the intent text in the Work Order its session gets

- Status: done
- Opened: 2026-12-23 (../History/2026-12/2026-12-23-0530-m8-sixth-real-run-stopped-a8e50aac.md)
- Deferred by: decision agent (A41, A51), D-11345
- Decision group: A (the form of a run)
- Blocks v0.1: yes (the v0.1 exit criterion on the real run needs one run that shows both a correct and a planted wrong change, master plan :119; the sixth run had no wrong change to judge because its session declined the plant)
- Scheduled in: M8, before its exit review: the pre-run record of the next real run (roadmap T6)

## What
Since TASK-254 (DEF-0145) a Work Order carries the text of the intent its contract names. In the sixth real run that text told the session to make the change of the OBJECTIVE paragraph, while the traced document calls its TEST INSTRUCTION a deliberate deviation that is no part of the objective. The session of TASK-331 followed the intent and declined the deviation (docs/runs/sixth-real-run-result.md R9 to R11). Three sessions of earlier runs followed the same wording when no intent text was in the Work Order. This is one session: the cause is likely, not proven. The session did nothing wrong.

What goes wrong if it is not settled: a further real run spends paid sessions and may again end with no wrong change to judge.

## Why deferred
The sixth run stopped under its record's E4, which allows no retry. The form of the next run is a decision of its own.

## Resume when
The pre-run record of the next real run is prepared. That record states a form of the planted task that the Work Order does not contradict, or another way to show the second half. The item closes when a real run has captured a planted wrong change.

## Depends on
DEF-0145 (done). Related: DEF-0156.

## Search before opening (rule 19 B5c)
Grep pattern "TEST INSTRUCTION|planted" in docs/Deferred: no match.

## Log
- 2026-12-23: opened (D-11343, D-11345).
- 2026-12-23: done (session a8e50aac; decided by: decision agent (A41, A51), D-11364 (5) and D-11366 (9)): the seventh real run captured a planted wrong change at the first launch of TASK-332 (commit 3fef66d36c774ec7dc5d9945f375144c0346b5f3), both reviewers failed it and the governor decided NEEDS_REWORK (docs/runs/seventh-real-run-result.md R1, R16). The limit of the plant (R18) stands: the run does not show that the loop catches a session that strays by itself.
