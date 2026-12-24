# Session a8e50aac, stretch D-11453 to D-11463 (UTC+7, 2026-12-24): M8, TASK-339, an unusable store and another source tree are refused

> - **Status:** working record, non-authoritative; drafted by the worker from the decision files, approved by the decision agent and carried by the records commit; a claim, not evidence. The time in the file name is approximate. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

- D-11453: the contract of TASK-339 approved, with the method of AC1 and AC2 changed.
- Then: the contract, two code commits on task/TASK-339, their CI and two review rounds, up to D-11458.
- D-11459: TASK-339 accepted (advisory; no human reviewed the change).
- D-11460: landed on main at a2567e4aa668c94fa5fcb19f7419dd66e7926d51; main's CI read, mismatches 0. No run or launch has used the new code.
- D-11461: a missed stop in the landing chain (two calls in one message) closed; nothing to undo.
- D-11462: a second stop of that kind, in the drafting of these records, closed; nothing to undo.
- D-11463: these records; DEF-0257 and DEF-0258 done, open items 76 (blocking 10).
- Full account: `docs/runs/TASK-339-acceptance.md` and `docs/tasks/TASK-339.yaml`.
- Next: DEF-0030's option (i), the task steps on a push to main, and what remains of DEF-0030.
