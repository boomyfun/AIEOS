# DEF-0262: six accepted tasks with a path under .github/ declare risk high and lack the review that stands for human_review

- Status: done
- Opened: 2026-12-23 (session a8e50aac; docs/runs/TASK-335-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11388 (7) and D-11394 (6), recorded under D-11398
- Decision group: A (the late reviews are records; no contract and no code)
- Blocks v0.1: yes (six critical tasks were accepted on less evidence than the assurance model asks; v0.1 is not reported done over that)
- Scheduled in: before the M8 exit review, in two requests of at most five tasks each

## What
Rule R9 (docs/specs/risk-rules-gov-aieos.md :54-:56) makes a path under .github/ critical. Nine contracts declare risk high for such a path: TASK-291 :209, TASK-292 :243, TASK-293 :250, TASK-294 :253, TASK-296 :119, TASK-319 :264, TASK-320 :266, TASK-322 :115 and TASK-326 :223 (the line "risk: high" of each file under docs/tasks). The critical profile adds a human_review entry and a property or fuzz entry (docs/pre-genesis/assurance-model.md :83); a review of the decision agent that stands for human_review is never also the cross-model half (:85). The decision agent approved these contracts, so the error is also its own.

Accepted or not:
- TASK-292 and TASK-293: superseded, never executed, not accepted (docs/runs/TASK-294-acceptance.md :57, :91).
- TASK-319: never run, superseded by TASK-320 (docs/runs/TASK-320-acceptance.md :59).
- TASK-291 (:22-:23), TASK-294 (:22-:23), TASK-296 (:23-:24), TASK-320 (:63, :69), TASK-322 (:12) and TASK-326 (:25): accepted; each review section names the other_model_review and the decision_agent_review, and none names a third review standing for human_review. A search of the decisions folder for each of the six ids on one line with human_review finds only the contract decision of TASK-335 (D-11388).

The repair, in the form of DEF-0074 :18-:23: for each of the six, one new review of the decision agent standing for human_review at the task's accepted head, marked "made after acceptance" and dated, which also says whether the property tests cover the related invariants. Each late review is made by a decision-agent instance that took no part in that task's reviews or acceptance. A late review that does not pass brings that acceptance back as its own decision. Records are appended, never edited; the contracts are not edited. No text says the gap is acceptable without the review. From TASK-335 a contract with a path under .github/ declares risk critical.

The scope of the check: TASK-103, 114, 119, 121 to 124, 156, 177, 178, 185, 190, 218, 221 to 223, 247 and 251 also write a workflow file and declare risk critical. Their records were searched for the word human_review only, not read whole. The acceptance pages of TASK-156, 177, 178, 185, 218, 221, 222, 223, 247 and 251 name a review or review record for it, and that of TASK-190 names the owner's own yes. TASK-103, 114 and 121 to 124 have no page under docs/runs; their record files under docs/records hold human_review entries. TASK-119 was never accepted: its first CI run stopped it under AC4 on its branch, nothing of it is on main, and TASK-124 took the work (docs/History/2026-11, the page 2026-11-05-0931, :6 and :13; docs/tasks/TASK-124.yaml :1).

What goes wrong if it is not done: v0.1 would be reported done while six critical changes lack one required piece of evidence.

## Why deferred
The late reviews are work of their own: they wait while the items that block the zero-friction path are worked on, and none of them changes code.

## Resume when
A task or a decision of the decision agent takes the late reviews, at the latest before the M8 exit review.

## Depends on
Related: DEF-0074 (done; the form of the repair), DEF-0024 (the next workflow revision).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `human_review|second decision_agent_review|risk high, against|R9|declare.{0,10}risk high`. Files hit: DEF-0015, DEF-0031, DEF-0068, DEF-0069, DEF-0074, DEF-0159 and DEF-0259. The nearest is DEF-0074 (decision-agent review records missing on TASK-039 to TASK-056), whose Status is done; no open item takes a dated entry.

## Log
- 2026-12-23: opened (D-11388 (7), D-11394 (6), recorded under D-11398).
- 2026-12-24 (session a8e50aac; decided by: decision agent (A41, A51), D-11424 (5), recorded under D-11425): done. The six late reviews standing for human_review (TASK-291, 294, 296, 320, 322 and 326) all PASS with no class B finding; each acceptance page holds its section, with the property coverage and every finding. The reviewers are of the worker's model lineage, so the reviews are not independent in kind. The U sentences that still stand are DEF-0265; accepted limits 14, each named on its page.
