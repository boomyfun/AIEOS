# DEF-0260: a task whose commit is rebuilt on a moved main can be neither covered by reconcile nor read from CI

- Status: done
- Opened: 2026-12-23 (session a8e50aac; TASK-333, docs/runs/TASK-333-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11366 (7)
- Decision group: A (the loop's route for a task's commit); a change of a specification is its own decision
- Blocks v0.1: yes (reconcile never covers such a task, so the stale-evidence check never covers a task whose main moved after it was made)
- Scheduled in: M8, before its exit review: the next task contract (rule 19 B5a (c))

## What
1. `aieos done` names the submitted commit id. A route to main that rebuilds the commit (a cherry-pick) never brings that
   id to main. Shown by a run in a scratch clone (the rehearsal of D-11367, step done): the task is listed uncovered,
   'accepted commit not reached', and reconcile's walk goes on to its limit at every later run (reconcile.py :277-:306,
   :379).
2. The core reads CI runs of a commit only from the branch named task/<task id> (ci_evidence.py :231-:234), so a rebuilt
   commit pushed on another branch name is not eligible.

What goes wrong if it is not settled: a task made while main moves keeps no coverage, and every launch walks to the limit
once such a task is marked DONE. For TASK-333, `aieos done` was not run.

## Why deferred
TASK-333's commit is already on main under the rebuilt id; the fix needs a design of its own.

## Resume when
The next task contract is drafted. A candidate fix, not chosen: rebuild the commit on today's main before CI, the reviews
and the evaluation, so that the evaluated id is the one that lands. Whether it needs a change of specification 7 is not
verified.

## Depends on
Related: DEF-0030, DEF-0058.

## Search before opening (rule 19 B5c)
docs/Deferred searched for "accepted commit not reached", "cherry", "rebuilt commit", "first parent". DEF-0030 and DEF-0058
were read whole and name no such condition; DEF-0063, 0064, 0066, 0068, 0072 and 0074 record landings by rebuilt commits,
not a gap; the matching lines of DEF-0060, 0061, 0164 and 0170 use "first parent" for other things.

## Log
- 2026-12-23: opened (D-11366 (7), D-11367 (9)).
- 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md; decided by: decision agent (A41, A51), D-11383, recorded under D-11386): done. Point 1: TASK-334 (on main at 89691cb2dc97b2524d956aaf3f9e646e703cdb8b) makes aieos done record a task only when its accepted commit is on the first-parent line of the local refs/heads/main and was submitted by the task; rules-book rule 26 (D-11385) keeps main still from a launch to the landing, so the commit is not rebuilt. Point 2: the same rule pushes the launched commit only on the branch task/<task id>, the one branch whose CI runs the core reads. Limits: a commit that reached main only behind a merge is refused; if main moved anyway, a task whose commit was rebuilt stays ACCEPTED, its dependents wait, and the way is a new launch. TASK-333 stays ACCEPTED and aieos done is not run for it (D-11374 (8)).
