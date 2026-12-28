# DEF-0194: The open list of auto-accept is fixed in the product code to four record folders, so no product project can auto-accept anything else

- Status: open
- Opened: 2026-12-08 (decision D-9603 C4 and D-9609)
- Deferred by: decision agent (A41, A51), D-9603 and D-9609
- Decision group: A for letting each project's approved policy supply the list; B for any widening of the list itself (the detailed auto-accept rule, which A54 point 2 keeps with the owner)
- Blocks v0.1: no (2026-12-28, D-11808: v0.1 is measured on the self-build, docs/plan/master-plan.md:17-18; no other project can be evaluated as built, DEF-0271; for gov-AIEOS the chain stays stopped, D-9715; an unlisted path is refused. Before: yes, D-9609)
- Scheduled in: M8, the two tests of the Log of 2026-12-28 (D-11804), in a task before the M8 exit review; then the M8 exit review, which gives the item its state and tells the owner the limit in plain words

## What
The governor's row 4 takes an inverted open list: a task is eligible for auto-accept only if every changed path is a file under docs/Deferred, docs/History, docs/Lessons or docs/Progress (governor.py :61-69 and :690-694, DEF-0132 log of 2026-12-02). The list is a constant in the product code, the four record folders of gov-AIEOS. So, as built, no product project can auto-accept a change of any other path, whatever its own policy says; and in gov-AIEOS only a record-only task can ever be auto-accepted. Under A99 C13 is no condition of L2; this list is what is left of the rule that a task that changes the evaluator is never auto-accepted, and it is wider than the sets the owner was shown (A99 point (3)).

If this is not done: L2 exists in the function and the governor, but reaches nothing beyond four record folders.

## Why deferred
A wider list is the detailed auto-accept rule (A54 point 2), which the owner keeps; the owner's exact list is DEF-0195. A product change that reads the list from a project's approved policy is a task of its own (DEF-0132 step 3, the policy chain).

## Resume when
The first task that specifies a product project's sources (DEF-0271); or a family of non-machinery product modules lands; or an approved architecture entity moves ordinary code below high (D-9715); or the two tests show that row 4 cannot be reached in the self-build.

## Depends on
DEF-0132 (steps 2 and 3); DEF-0195; A54 point 2; A99.

## Log
- 2026-12-08: opened, in the records commit that follows the L2 records chain (A97 to A99).
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9611 and D-9613): A100 (2): the owner gave the decision agent the list of product-code parts that may be auto-accepted, for gov-AIEOS (an allow-list: nothing of the checking machinery on it; an unlisted part never auto-accepted). This item now carries the product mechanism that reads such a list (DEF-0132 step 3, the policy chain), a task not yet contracted. Status, Blocks and Resume-when are unchanged.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9650): A102 ratified the Genesis amendment version 7, which records that the allow-list of product code is the decision agent's own decisions, each told to the owner afterwards (A100 (2)); the design of the list and the mechanism that reads it are still to be done. Status, Blocks and Resume-when are unchanged.
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9693 and D-9711): the content of the allow-list is fixed (D-9693): src/aieos_bootstrap/metrics_report.py and, only as a pair with it, tests/unit/test_metrics_report.py; the other 13 modules outside the import closure are machinery. TASK-258 (accepted at D-9711, on main at 3903114c6d9627afc2f9746cf16059b1f60cce8e) built the check of a change to a listed file, src/aieos_bootstrap/listed_change_check.py; nothing calls it and no list is written. The governor version that reads the list (T-A), the policy keys (T-C), the status suppliers (T-D) and the wiring (T-E) are not built; the test gaps of the check are DEF-0200. Status, Blocks and Resume-when are unchanged.
- 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9715): the count of plan A step 3 (h): 1332 first-parent commits of main, 380 task commits, of which only TASK-112 changes paths all on the allow-list of D-9693, against the ten landed HIGH tasks A98 (2) needs for a first raise; the chain T-A to T-E stops for gov-AIEOS. Reopens when a family of non-machinery product modules lands, or an approved architecture entity moves ordinary code below high. Status unchanged.
- 2026-12-18 (session a8e50aac; TASK-305 accepted, D-10819; decided by: decision agent (A41, A51), D-10819): not done. TASK-305 builds no part of the reading mechanism (T-A to T-E). Status, Blocks and Resume-when are unchanged.
- 2026-12-18 (session a8e50aac; decided by: decision agent (A41, A51), D-10873): scheduled in roadmap task T10 (M8d), which names this item among those it closes; this ends the standing departure from master plan section 6 point (6) (e). Status, Blocks and Resume-when are unchanged.
- 2026-12-28 (session a8e50aac; TASK-366, docs/runs/TASK-366-acceptance.md; decided by: decision agent (A41, A51), D-11804): due before any class is raised above L1: one test runs the command on a policy with an L2 class and a p_cred line through to row 4 with the real evidence profile, and one test holds two external CI records of the evaluated commit of which one is lowered (no test notices "all" turned into "any" in evaluation.py _ci_verified). Status, Blocks and Resume-when are unchanged.
- 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11808): does not block v0.1 any more. Grounds: the mark was the decision agent's own (D-9609); v0.1 is the gov-AIEOS self-build (master-plan.md:17-18); A100 (2) sets no time for the mechanism of a user project; DEF-0271 means no other project can be evaluated as built; D-9715 stopped the chain. Against, and it stays written: nobody has seen the path to row 4 run end to end (D-11804 (3)), so the two tests above are due before the M8 exit review, not only before a raise; if they show that row 4 cannot be reached with the real evidence profile, "yes" is ruled again. Until they pass the exit review says of L2 in the self-build: built for record-only changes, never used. Not an accepted limit; the item stays open.
