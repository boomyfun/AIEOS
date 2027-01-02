# DEF-0278: two sessions at once are not prepared in the core

- Status: open
- Opened: 2027-01-02 (D-12194; the points were named at D-12166 (4))
- Deferred by: decision agent (A41, A51), D-12166 and D-12194
- Decision group: A (design points of a piece that is planned); a rule that concept section 7.6 does not allow would be the owner's
- Blocks v0.1: no (v0.1 runs one task at a time, concept line 951)
- Scheduled in: v0.2 or later (concept section 16): piece D2 of `docs/plan/v0.2-plan.md`, its specification before its code

## What
The owner wants several agents to build at once (`docs/plan/v0.2-plan.md` section 1). The core was built for one task at a
time. Read in the code and the specifications, not tried:
1. **How the second task lands.** Evidence is bound to its commit. When the first task has landed, main has moved, and
   the second one's evidence is for another base. If it has to be built anew, nothing is gained. Evidence bound to the
   commit is not loosened for this.
2. **The write sets of two leases are not compared.** `grant_lease` in `writer.py` refuses a second lease on the same
   task and looks at no other lease. Concept section 7.6 wants the lease to be exclusive on the task and its write set.
3. **One writer of the log and of the local store** while two sessions work: no run has shown it.
4. **Files that a task has read without declaring them,** and that the other one writes meanwhile.
5. **One amount shared by two:** who counts it, and what stops when it is used up.
Whether one session may hold several leases stands in DEF-0084. The release of a lease by its token, once a condition
for more than one task at a time, is done (DEF-0053, F3, TASK-028).

If nothing is done, two sessions could be started on tasks that write the same file, and the second could be built for
nothing.

## Why deferred
One agent has not yet built a program of another project. A fault of two at once could not be told from a fault of one.

## Resume when
The specification of piece D2 is drafted, after piece D; or earlier, if the review of the plan after piece C says so.

## Depends on
Pieces C and D of the plan. Related: DEF-0084, DEF-0053 (done).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, ignoring case, pattern `several (agents|tasks|sessions)|two (agents|sessions|tasks) at|more than one (task|session|agent)|at the same time|parallel`: hits in DEF-0053 (done; the release of a
lease), DEF-0137 and DEF-0171 (other subjects). DEF-0084, found by the word lease, holds one neighbouring point. No open item names this subject.

## Log
- 2027-01-02: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-12166 and D-12194).
