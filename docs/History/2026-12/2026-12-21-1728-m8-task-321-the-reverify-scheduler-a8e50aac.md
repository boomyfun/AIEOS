# Session a8e50aac, stretch D-11181 to D-11225 (UTC+7, 2026-12-21): M8, the specification fixes of U6, the T4b design, and TASK-321 (roadmap T4b: the re-verify scheduler), the fifth task of batch 27

> - **Status:** working record, non-authoritative; drafted by the worker, approved by the decision agent in D-11224 and written under D-11225 from the decision files and the session transcript, and carried by the records commit; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

- The specification fixes of U6 (specification 2 revision 37, specification 3 revision 9, DM rows F169 and F170; D-11181 to D-11187) and the T4b design (specification 4 revision 7, specification 7 revision 37, rows F171 and F172; D-11188 to D-11194).
- TASK-321 (D-11195 to D-11222):
  - the scope note and the contract, with the one deferral of batch 26's clean-up (D-11193 to D-11196);
  - push 1 (D-11196, D-11197);
  - the code stage in scratch: reverify.py, the trigger's key 'values' and the launcher's step (D-11198 to D-11208);
  - the code commit and push 2 with two reviews (D-11209 to D-11214);
  - the rule-22 fix commit and push 2b with two more reviews (D-11214, D-11215);
  - the read-back, with one U sent to DEF-0030's Log (D-11216);
  - the acceptance with named limits (D-11217);
  - push 3, run under D-11220 as re-released by D-11221, and the landing read-back (D-11222).
- The records (D-11224, D-11225): CI of main at the landed tip, both runs success, mismatches 0. DEF-0030 stays open (the call site of specification 4 :83 and the rule results at the core remain); DEF-0058 stays open with its carrier named; no item opened or closed; six accepted limits. Open items 82, 'Blocks v0.1: yes' 13; owed in all 65, unchanged. Full account: `docs/runs/TASK-321-acceptance.md`.
- The stops and slips of this stretch, each ruled where it arose, are in the Log line of DEF-0245 in these records, letters (r) to (bb); several were the decision agent's own errors.
- Next: the next task is proposed after the records commit, with the output of count_batches.py (D-11223 (3)). These records go to GitHub with the next push of main (rule 15).
