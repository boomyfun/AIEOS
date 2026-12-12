# DEF-0215: the evaluator's walk-end check does not read the trailers of the commits below the commit that ended the walk

- Status: done
- Opened: 2026-12-12 (docs/runs/TASK-287-acceptance.md; reviews R1 1-3 and R2 F1; D-10313, D-10315)
- Deferred by: decision agent (A41, A51), D-10315 and the decision that approves the records commit
- Decision group: A (a change of src/aieos_bootstrap/evaluation.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c) remainder of DEF-0212: a check of the product, the evaluation path, still gives a wrong result on the CLI path for this shape)
- Scheduled in: the next task contract after TASK-287, before DEF-0100 (rule 19 B5a (c))

## What
- A commit below the commit that ended the walk, trailer-less or carrying the task's trailer or a trailer finding, whose paths are outside write_set.paths, is accepted and its paths do not reach the governor on the CLI path; the CI's G0 refuses such a commit only while it is outside origin/main, and does not judge commits already on origin/main.
- Example (R1 1, R2 F1): base B; T1 (the task's trailer, changes docs/y.md); E (no trailer, changes docs/b.md); T3 (the trailer, changes a write-set path); evaluated commit T3: the walk gives commits [T3] ended at E; _check_walk_end (evaluation.py, TASK-287) reads parents and paths of E and T1 for merge, root and write-set hits only and never applies _belongs or the trailer-finding rule; docs/y.md is dropped.
- Option L2 (AC9): refuse the contract's forbidden paths too. Closing step: refuse any commit below the ended commit whose trailer names the task or gives a trailer finding.

## Why deferred
Found by the two reviews of TASK-287 after the bytes were pinned (AC3 to AC6); the task as built narrows the old hole (before it nothing below the ended commit was read) and is accepted with this remainder stated.

## Resume when
At the next task contract (before DEF-0100).

## Depends on
TASK-287 accepted (done, D-10315).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (_check_walk_end|walk-end|below the commit that ended|ended commit|_belongs; case-insensitive; count mode, files with a match), before this item and the two others of the records commit were written, printed in grep's path:count form, unedited:
```
docs/Deferred/DEF-0212-the-evaluators-walk-ends-at-the-first-commit-without-the-trailer-and-the-cli-path-has-no-g0.md:2
```

## Log
- 2026-12-12: opened (docs/runs/TASK-287-acceptance.md, D-10315).
- 2026-12-12 (session a8e50aac; TASK-288 accepted, D-10362; landed D-10365): closed as done. evaluation._check_walk_end takes the task id and reads each commit from the commit that ended the walk down to the base (the base not) by _belongs: a commit that carries the task's trailer, or whose trailers give a finding, refuses with reason git; evaluate_task passes the task id. Kills: M9 (the rule removed) by the two new unit tests; M16 (a plain substring) by one unit test (AC3: 1 failing); M10 (no task id) by ten unit tests and, in the trial over the integration module that held the dropped test, by test_the_evaluation_of_task_026 (M10 passes None). Option L2 is not taken (the acceptance page, limit (f)).
