# DEF-0162: the CI base-tests step can end with 0 on a partly broken run

- Status: open
- Opened: 2026-12-01 (../History/2026-12/2026-12-01-1830-m8-stage-8-task-185-b2-3-accepted-and-landed-three-items-closed-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8092 (F4), D-8096 and D-8099 (C2)
- Decision group: A (a change of the step under .github/ is its own decision under DM A66)
- Blocks v0.1: no (the step's failing tests are reported only and its result is advisory; each acceptance reads its summary line against the expected counts)
- Scheduled in: M8, the CI workflow revision task (each change its own A66 decision), before the M8 exit review

## What
The step "GOV-003 base tests (failing tests are reported only)" of .github/workflows/aieos-checks.yml (:2285-:2318 at b0f7dc422dde876f6ee260ff2021a2030c603241) fails the job on a broken run, but three kinds of partly broken run still end with 0: (a) a test group that ends without its "Ran N tests" line is not noticed while another group runs, because the loop ignores each group's exit (:2310-:2312) and only the summed count is checked (:2313, :2316); (b) a group that is present and runs "Ran 0 tests" is not noticed while another group runs, for the same reason; (c) the counts come from logs (../gov003_*.log) that the code under test can write, so a change could print a "Ran N tests" line of its own. The workflow's revision 36 paragraph (:193) names (a) only.

If this is not done: a later task's base tests can partly fail to run while the step and the job succeed, and the count is noticed only by a reader who compares it with the expected one.

## Why deferred
TASK-185's AC4 and AC6 state the step's form and name limit (a); changing them would have needed a new contract decision inside a critical-risk task (D-8092, D-8096).

## Resume when
The CI workflow revision task, or the next change of the base-tests step.

## Depends on
none. Related: DEF-0161 (the same step's time), DEF-0107 point 5.

## Log
- 2026-12-01: opened, in the records commit of TASK-185 (decision D-8099 C2).
- 2026-12-05 (session 3f15befe; TASK-218, commit e52bdbd4f11b2c259ca8b9f993d78eb9e015946e, docs/runs/TASK-218-acceptance.md; decided by: decision agent (A41, A51, A66), D-8966, D-8978 and the decision that approves this records commit): points (a) and (b) are done (CI revision 43: a group that the base holds and that has no summary line or ran zero tests fails the step). Point (c), counts from logs the code under test can write, is not fixed. A group whose modules fail to import still counts as run (printed as ERROR lines). Status stays open for (c).
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned clean-up item of master plan section 6 point (6) (c) revision 18, under its clause that a planned item stops being planned only by a decision that records why it cannot be closed as done; this closes, drops or moves nothing, and the rises of batches 13 and 14 stay due in full. Why: only point (c) is open (Log 2026-12-05) and no design exists for test counts that the code under test cannot write; a design and a change under .github/ (DM A66, its own decision) come first. Status, Blocks, Scheduled in and Resume when unchanged.
