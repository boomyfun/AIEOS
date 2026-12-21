# Session a8e50aac, stretch D-11130 to D-11180 (UTC+7, 2026-12-21): M8, the text guard's revision 2, the T4a design, TASK-319 superseded, and TASK-320 (roadmap T4a: the READY -> STALE alignment of the Resume Check), the fourth task of batch 27

> - **Status:** working record, non-authoritative; written by the decision agent in D-11180 from the decision files and the session transcript, and carried by the records commit; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

- The text guard (DEF-0245, DM A73): a machine diagnosis of its misses and a candidate revision 2, in scratch (D-11130); revision 2 installed with backups, a pinned copy, three live tests and a rollback on a mechanical trigger (D-11131); no revision 3 (D-11132).
- The pause question (D-11132), decided by the decision agent and not the owner: T4's first design decision, open point 10, was taken up as a specification step, which the clean-up rule does not forbid. T4 was split into T4a (open point 10 and the READY -> STALE alignment) and T4b (the re-verify scheduler).
- The T4a design (D-11133 to D-11135): for a check-4 REPLAN with no intent.changed in the inputs, refers_to names the Resume Check's own execution decision, and the change is not DRIFT through that event. Specification 2 revision 36 and specification 3 revision 8 were written, with DM rows F165 and F166, in one local commit.
- TASK-319 (D-11136 to D-11151): the scope note and the contract (rows F167 and F168, the contract commit); push 1 with the records of TASK-318 (D-11143 to D-11145); the code stage in scratch. tests/unit/test_export_governor.py pins the full reference hash outside TASK-319's write set, and an erratum cannot widen it (L-0019), so TASK-320 superseded TASK-319 before any task commit (D-11151). TASK-319 stays on main, never run.
- TASK-320 (D-11152 to D-11179):
  - its contract and push 1b (D-11152, D-11153);
  - the code commit, nine mutants killed and the AC7 replay (D-11154 to D-11159);
  - the first workflow commit under DM A66 (D-11160);
  - push 2 with two reviews (D-11161 to D-11163);
  - the rule-22 fix round: the fix commit and the workflow fix commit under DM A66, with the stops of the fix chain ruled where they arose (D-11164 to D-11173);
  - push 2b with two more reviews (D-11174, D-11175);
  - the read-back, with one U sent to DEF-0225's Log (D-11176);
  - the acceptance with named limits (D-11177);
  - push 3, after a machine check that the task stands in batch 26's series (D-11178, D-11179).
- The landing read-back and these records (D-11180): CI of main at the landed tip, both runs success, mismatches 0. DEF-0227 and DEF-0229 closed as done; DEF-0225 open on one clause; DEF-0253 opened. Open items 83 to 82, 'Blocks v0.1: yes' 13 to 13. Owed in all 67 to 65 (batch 23 at 1, batch 24 at 5, batch 26 at 20). Full account: `docs/runs/TASK-320-acceptance.md`.
- The stops and slips of this stretch, each ruled where it arose, are in the Log line of DEF-0245 in these records; several of them were the decision agent's own errors.
- Next: the specification fixes of U6 (specification 2 revision 37, specification 3 revision 9), each its own decision with its matrix row; then the design decision of T4b, the re-verify scheduler. These records go to GitHub with the next push of main (rule 15).
