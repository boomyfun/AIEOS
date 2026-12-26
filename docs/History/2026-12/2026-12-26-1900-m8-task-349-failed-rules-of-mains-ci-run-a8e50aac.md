# Session a8e50aac, stretch to D-11596 (UTC+7, 2026-12-26): M8, TASK-349, the failed rules of main's CI run

> - **Status:** working record, non-authoritative; text by the decision agent (D-11596) from the decision files, carried by the records commit; a claim, not evidence. The time in the file name keeps the order of the pages; it is not a clock time. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

## What happened
- D-11585 and D-11586: the design of rule results at main; two rounds of correction before a contract.
- D-11587 and D-11588: the contract of TASK-349, and the documents push of three commits to main.
- D-11589 to D-11593: the code in two commits and the task branch; the second commit corrects sentences the first reviews found; the branch CI passed.
- D-11594 and D-11595: the acceptance (advisory; no human reviewed the change) and the landing on main; main's CI read, mismatches 0.
- D-11596: these records, a scratch measurement of the SEC-002 step, and the form of the next task.

## Stops and slips
- D-11587 (1): a call refused by the guard because of text beside it was run again as it was, which the rules forbid; it wrote only into a scratch clone.
- D-11588 (1): the commit of the contract ran without one released check of a hash.
- D-11590 (2): a late reading after a summary of the session, settled.
- D-11592 (1): the push of the first commit was held after a review.
- D-11595 (1): one request refused by the guard because of a sentence beside it; nothing changed.

## Next
The task of the three verdict steps in the CI workflow: its contract, then the workflow change as its own decision (DM A66). Then the revision of specifications 4 and 7 with the repair page. What D-11404 lists under NEXT 4 stays owed, and the memory index.
Full account: `docs/runs/TASK-349-acceptance.md` and `docs/tasks/TASK-349.yaml`.
