# DEF-0214: a commit message carrying an AIEOS-Fence line with the token of a live lease makes reconcile append a compensating task.submitted

- Status: open
- Opened: 2026-12-12 (rule 19 B5a; decisions D-10250 and D-10254)
- Deferred by: decision agent (A41, A51), D-10254 (class (c))
- Decision group: A (a change of src/aieos_bootstrap/recovery.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c): the fence and the reconciliation are checks of the product; the fence is read from a commit message, which any pusher writes)
- Scheduled in: after the next task contract's order is set in the planning request of rule 18 B3 (one of four (c) defects); rule 19 B5a (c)

## What
- Verified by run (t286b/repro_F3.py): REPRO F3: WRONG reconcile appends a compensating task.submitted for commit cccccccccccccccccccccccccccccccccccccccc under the live lease, from the commit message alone: [{'event_id': 'c66b239a8b93f9b26260b685344e288db35856cee4847c410da043e8b92c6bb1', 'type': 'task.submitted', 'task_id': 'TASK-001', 'result': 'appended'}].
- recovery.trailers reads AIEOS-Fence from a commit message (recovery.py :164-175) and reconcile appends a compensating task.submitted under a live lease with the same token (:271-283). The run supplies the counter 5 itself: that the counter of a live lease can be known to a pusher (the claim: counters are sequential, writer.py :554-556, and the epoch appears in every logged token) is NOT verified; the live counter is in .aieos/local/, not in the log.
- DEF-0051 requirement (B) (done) says a record's commits and leases must come from facts the core records, not from agent-written trailers.

## Why deferred
Found by a read-only review and verified by run after TASK-286; it is not TASK-286's.

## Resume when
At a task contract that makes recovery take the fence from the core's own record of the lease (rule 19 B5a (c)).

## Depends on
DEF-0051 (done; the design), DEF-0041 (c).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (AIEOS-Fence|fence|lease|compensat; case-insensitive; count mode): 173 occurrences in 55 files, headed by DEF-0030 (10), DEF-0041 (8), DEF-0084 (9), DEF-0103 (8), DEF-0110 (8), DEF-0059 (7), DEF-0151 (7). Read: DEF-0149 (the loop's submission needs the fence of a held lease; Blocks yes; not the forgery of a fence), DEF-0051 (done), DEF-0030, DEF-0157. None names a fence taken from a commit message and accepted under a live lease as a condition; the others were not read whole and are listed as candidates.

## Log
- 2026-12-12: opened (rule 19 B5a (c); D-10254).
