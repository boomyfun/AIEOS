# DEF-0196: The concept limits L2 to medium risk at most, and autonomy.auto_accept_allowed refuses high and critical, so the owner's "all classes" (A98) needs a concept correction and a product task

- Status: open
- Opened: 2026-12-08 (decision D-9603 C4 and D-9609)
- Deferred by: decision agent (A41, A51), D-9603 and D-9609
- Decision group: B for the concept correction (the concept stays byte-identical, A22; a correction is a new entry in a separate errata document written in Vietnamese, and concept errata are the owner's); A for the product task
- Blocks v0.1: no (proposed by the decision that approves this item: L2 for low and medium risk works without it; the owner's wish for high and critical is a later step)
- Scheduled in: none; the question goes to the owner in the single message of D-9607 C5 (4)

## What
AIEOS-concept.md :622 reads "| L2 | Auto-accept task ≤ medium risk khi đủ assurance |". autonomy.py :27 and :118-119 refuse the high and critical classes at L2. The owner chose to open L2 to all four classes (A98). So a high or critical class can take no effect until (1) a concept correction (the owner's, A22) and (2) a product task that removes the refusal. This was found at D-9603 and was not named in the owner's earlier answers (A89 point (4) kept high and critical out, as the decision agent's reading).

If this is not done: a high or critical class passing the thresholds cannot be auto-accepted.

## Why deferred
The concept correction is the owner's; the product task follows his answer.

## Resume when
When the owner answers the single message of D-9607 C5 (4).

## Depends on
A22; A98; DEF-0132; DEF-0195.

## Log
- 2026-12-08: opened, in the records commit that follows the L2 records chain (A97 to A99).
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9611 and D-9613): A100 (1): the owner said yes to a concept correction (an errata entry; the concept stays byte-identical) so that L2 may cover high and critical; it goes to him as an exact text in a later message (a Genesis-bound change takes effect with his yes on its exact text). Status, Blocks and Resume-when are unchanged.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9650): the concept erratum asked in this item is made and ratified: CR-003 entry Đ1 reads concept line 622 as L2 for a class of any risk level, and the owner answered "có" to it (A102, question 2) and to the product default reading (a) (question 3). What remains is the product task that removes the refusal (the reason "risk above medium") in autonomy.auto_accept_allowed (rule 15; the contract, the trial, the CI shape and the review first); until it lands the function still refuses high and critical. Status and Blocks v0.1 are unchanged.
