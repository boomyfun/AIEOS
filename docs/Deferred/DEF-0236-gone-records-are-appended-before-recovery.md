# DEF-0236: the gone sessions' records are appended before recovery at start, against specification 1's "before any new event"

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-302-acceptance.md; TASK-302's first decision-agent review, L2)
- Deferred by: decision agent (A41, A51), D-10742 and D-10750
- Decision group: A (a specification change-set, or a change of src/aieos_bootstrap/launcher.py, class high)
- Blocks v0.1: no (the records are the core's own, the watermark does not move over a log that does not begin with its bytes, and a refused recovery still grants no lease)
- Scheduled in: before the M8 exit review (point (6) (g), when unsure: specification 1 is a pinned intent of the contract)

## What
Specification 1 (:104) says that at start, before any new event, the core reconciles. launcher.start runs the gone records step (which appends observe_gone records and removes stored reads) before recovery, as specification 7 orders it, so new events land even on a log that step 0 then refuses.

## Why deferred
The two specifications disagree; resolving it is a specification change-set, not TASK-302's.

## Resume when
At the next revision of specification 1 section 7 or of specification 7's step order, and at the latest before the M8 exit review.

## Depends on
TASK-302 (done).

## Search before opening (rule 19 B5c)
Run as in DEF-0233, with the pattern `before any new event|observe_gone|gone records|gone sessions`:
```
docs/Deferred/DEF-0101-the-launchers-open-requirements-before-a-runtime-is-launched.md:17
docs/Deferred/DEF-0101-the-launchers-open-requirements-before-a-runtime-is-launched.md:77
docs/Deferred/DEF-0103-specification-5-on-ending-a-session-with-a-live-lease-row.md:31
```

## Log
- 2026-12-18: opened (D-10742, D-10750).
- 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision agent (A41, A51), D-11550 and D-11552): done. Specification 1 revision 10 (section 7, matrix row F188) states that a start of the launcher appends the gone sessions' records before recovery, and the docstring of startup.py says the same (TASK-346, AC4 and AC5).
