# DEF-0214: a commit message carrying an AIEOS-Fence line with the token of a live lease makes reconcile append a compensating task.submitted

- Status: done
- Opened: 2026-12-12 (rule 19 B5a; decisions D-10250 and D-10254)
- Deferred by: decision agent (A41, A51), D-10254 (class (c))
- Decision group: A (a change of src/aieos_bootstrap/recovery.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c): the fence and the reconciliation are checks of the product; the fence is read from a commit message, which any pusher writes)
- Scheduled in: after the next task contract's order is set in the planning request of rule 18 B3 (one of four (c) defects); rule 19 B5a (c)

## What
- Verified by run (t286b/repro_F3.py): REPRO F3: WRONG reconcile appends a compensating task.submitted for commit cccccccccccccccccccccccccccccccccccccccc under the live lease, from the commit message alone: [{'event_id': 'c66b239a8b93f9b26260b685344e288db35856cee4847c410da043e8b92c6bb1', 'type': 'task.submitted', 'task_id': 'TASK-001', 'result': 'appended'}].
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
- 2026-12-12 (session a8e50aac; TASK-289 accepted as built, D-10391): stays open; TASK-289 does not change it. The answer of D-10369 to Q2: no core record ties a commit or a submission attempt to a lease (the store's leases row holds task_id, holder, session_id, epoch, counter, granted_at and expires_at, writer.py :557-559, and no commit id), so the fix needs a revision of specification 1 section 7 step 1 and section 8 and its own decision, and it bears on submit.py as well as recovery.py. TASK-289's agreement check does not reach this condition: a commit whose own trailer carries the fence of a live lease agrees with itself, so the check passes trivially (TASK-289 R1 F4 (b)). The forgery premise, that a pusher can know the counter of a live lease, is still not verified (:12).
- 2026-12-13 (session a8e50aac; TASK-290 accepted as built, D-10435; landed D-10437, main at the task commit c429016f040190a2b7698a312c2f076793022b7b): closed as done. Recovery now compensates a commit only under a submission row that the core recorded under the holder's lease: writer.record_submission records a row in the local store's fifth table, submissions, only while the store holds an unexpired lease of that task with exactly that token; submit.submit records it before its append; and the step 1 of recovery.reconcile appends a compensating task.submitted only when a counting lease and a row of that commit, task and token are given, while a counting lease with no row records nothing at that start (src/aieos_bootstrap/recovery.py :324-328 at the task commit). A fence line typed into a commit message therefore no longer gives a compensating submission, and the forgery premise (:12) no longer matters. Kills of AC3 (docs/tasks/TASK-290.yaml): M1 and M5 by test_a_counting_lease_and_no_row_record_nothing (the case of this item), M2 and M3 by test_a_row_of_another_commit_task_or_token_does_not_compensate, M4 by test_no_counting_lease_with_a_row_gives_the_observation, M6 by test_a_five_argument_call_raises_type_error. The real local store was migrated to the five-table form under D-10438. R1 F1 of the reviews (a row left after a refused or raising append, so that a later start may compensate a commit whose submit reported refused) is in DEF-0220 (docs/runs/TASK-290-acceptance.md).
