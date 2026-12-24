# DEF-0267: no code makes the evidence records of the CI types other than build and lint, so a task whose profile asks for one cannot pass

- Status: done
- Opened: 2026-12-25 (session a8e50aac; at the acceptance of TASK-341, D-11484)
- Deferred by: decision agent (A41, A51), D-11484, on AC10 of docs/tasks/TASK-341.yaml
- Decision group: A (code in src; any change of .github is its own A66 decision)
- Blocks v0.1: yes (concept line 947 and docs/plan/master-plan.md :62 put the default evidence profile of medium risk in v0.1; no code makes its unit_test records)
- Scheduled in: M8, before the first run whose derived profile asks for such a type

## What
gate_records.type_records makes records of the types build and lint only. The medium, high and critical profiles of docs/specs/evaluation-policy-gov-aieos.md ask for further CI types (unit_test among them). A task with such a profile gets INSUFFICIENT_EVIDENCE.

Making the records is not enough: rule (E) of the derived-channel check binds a record without a gate only by build or lint (src/aieos_bootstrap/derived_channel.py :189-:206), so a passing record of another type would still be lowered. The item covers both.

Until it is done, no run whose profile asks for such a type is prepared.

What goes wrong if it is not done: a task of medium risk or above cannot reach NEEDS_REVIEW (it fails closed).

## Why deferred
It needs a design of its own: a record producer and a change of a check.

## Resume when
The first task or run whose derived profile asks for such a type, and in any case before the v0.1 exit criterion is judged.

## Depends on
Related: DEF-0152 (closed by TASK-341, the source), DEF-0159 (done; D-7493 C6 left these records out), DEF-0115 (open, another condition).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `unit_test|integration_test|property_test|type_records`: 11 files. Open: DEF-0030 (the workflow's steps and rule results at the core), DEF-0115 (steps that leave with no task), DEF-0137 (INV-010 replay), DEF-0152 (closing; its point (1) of 2026-11-27 is this condition and moves here). Done: DEF-0051, 0110, 0134, 0159, 0191, 0201, 0230. No other open item names this condition.

## Log
- 2026-12-25: opened (D-11484).
- 2026-12-25 (session a8e50aac; TASK-342, docs/runs/TASK-342-acceptance.md; decided by: decision agent (A41, A51), D-11500): closed as done. The gate maker makes records of the five types, rule (E) binds each to its step, eval_inputs wants them. Specification 2 revision 39 is to say this is built. No run of a medium or high task has been observed to reach NEEDS_REVIEW (known limit (6) of the contract).
