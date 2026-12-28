# DEF-0195: What counts as an evaluator change for auto-accept is not yet the owner's list: the rule as built is wider than the sets he was shown

- Status: open
- Opened: 2026-12-08 (decision D-9603 C4 and D-9609)
- Deferred by: decision agent (A41, A51), D-9603 and D-9609
- Decision group: B (the detailed auto-accept rule and any bound beyond it are the owner's, A54 point 2; his answer is one plain question)
- Blocks v0.1: no (proposed by the decision that approves this item: the rule as built is the fail-closed reading A99 point (3) keeps, and L2 works under it for record-only tasks; the product side of the fixed list is DEF-0194)
- Scheduled in: v0.2 or later (concept section 16), with DEF-0194: the owner gave the list to the decision agent (A100 (2)), and the mechanism that reads it is not built; the rest of the detailed rule stays the owner's

## What
The owner agreed to keep the rule that a task that changes the evaluator is never auto-accepted (A99). The texts he was shown, Claude's wording in session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0, named narrower sets: "EVIDENCE_DEFINING_PATHS, `.github/` hay bộ điều tốc" (:151691) and "CI, luật phân loại, chính sách, hiến chương và bảng quyết định" (:152837). As built, the rule is wider: every path outside docs/Deferred, docs/History, docs/Lessons and docs/Progress counts as touching, tests and src included (governor.py :61-69, :690-694), so only record-only tasks can be auto-accepted. The owner's own list is not yet recorded. Whether the code of the product (src and tests that are not the evaluator) may be auto-accepted, and which paths are the evaluator, is his decision.

If this is not done: the machine can auto-accept only record-only tasks, whatever classes are opened (A98).

## Why deferred
It is the owner's question, to be asked once, in plain words, with the other questions of D-9607 C5 (4).

## Resume when
When the owner answers the single message of D-9607 C5 (4).

## Depends on
A54 point 2; A98; A99; DEF-0194.

## Log
- 2026-12-08: opened, in the records commit that follows the L2 records chain (A97 to A99).
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9611 and D-9613): A100 (2): the owner gave the list to the decision agent (an allow-list, fail closed); the decision group of this item is now A for the list and B for any other part of the detailed rule. Until the mechanism exists (DEF-0194) the rule as built stays. Its Resume-when is met by this answer; the item stays open until the allow-list design task (D-9611 C5 (5)); Status and Blocks are unchanged.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9650): A102 ratified the Genesis amendment version 7; what counts as an evaluator change for auto-accept stays as built until the allow-list is designed (DEF-0194); the decision agent keeps the list, the owner is told afterwards (A100 (2)). Status, Blocks and Resume-when are unchanged.
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9695 and D-9711): the design of the mechanism chose route R1 for the CI's evaluator list: a workflow change under A66 that adds an exempt list of the listed paths, with a CI check that it equals the policy's list; D-9711 accepted TASK-258, which does not change the workflow. As built, the two listed paths are still evaluator paths of the CI: the CI of TASK-258's own branch printed "GOV-003 evaluator change: yes (3 of 3 changed paths)" for its three new files. The workflow change is task T-D of plan A step 3. Status, Blocks and Resume-when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none; the question goes to the owner in the single message of D-9607 C5 (4)"). This corrects the out-of-date words that the question goes to the owner: the owner answered it (A100 (2)). Status, Blocks v0.1 and Resume when are unchanged.
