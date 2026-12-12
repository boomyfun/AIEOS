# DEF-0212: the evaluator's walk of a task's commits ends at the first commit without the task's trailer, and the CLI path runs the evaluator without the CI gate G0

- Status: done
- Opened: 2026-12-12 (rule 19 B5a; decisions D-10250 and D-10254)
- Deferred by: decision agent (A41, A51), D-10254 (class (c))
- Decision group: A (a change of src/aieos_bootstrap/evaluation.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c): a check of the product, the evaluation path, gives a wrong result: paths of commits below a commit without the trailer never reach the governor, so a wrong change can pass; the control G0 of the CI is not on the CLI path)
- Scheduled in: the next task contract after TASK-286, ahead of other clean-up and product contracts, unless the decision agent records why not (rule 19 B5a (c)); its order among the four (c) defects is set in the planning request of rule 18 B3

## What
- Verified by run (t286b/repro_A3.py, in a scratch clone of main): REPRO A3: WRONG the walk for TASK-001 from 3333333333333333333333333333333333333333 returns ['3333333333333333333333333333333333333333']; C1 (its message names TASK-001) is not reached, the walk ends at C2 (no trailer).
- evaluation._task_commits (evaluation.py :398-421) ends the walk at the first commit whose message does not carry the task's trailer (:411-414, _belongs :375-386); the module says so (:125-126) and names the CI's G0 as the control ('the CI's G0 refuses such a commit'). The CLI path runs the evaluator without G0: evaluate_command.py :23 and evaluation_sources.py :181 call _task_commits, and evaluate_task (evaluation.py :785-806) does not compare the commit where the walk ended with the contract's base commit, so the paths of the commits below a commit without the trailer never reach the governor.

## Why deferred
Found by a read-only review and verified by run after TASK-286; it is not TASK-286's.

## Resume when
At the next task contract (rule 19 B5a (c)).

## Depends on
Nothing.

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (_task_commits|walk|trailer|_belongs; case-insensitive; count mode): 49 occurrences in 27 files (DEF-0024, 0030, 0038, 0041, 0042, 0051, 0052, 0055, 0058, 0060, 0061, 0063, 0072, 0092, 0096, 0097, 0105, 0115, 0139, 0141, 0144, 0146, 0148, 0149, 0152, 0169, 0175). Read: DEF-0115 (G0 detect on main), DEF-0110 (done; the evaluator-path policy), DEF-0030, DEF-0051, DEF-0149. None names the walk's trailer stop as a condition; the others were not read whole and are listed as candidates.

## Log
- 2026-12-12: opened (rule 19 B5a (c); D-10254).
- 2026-12-12 (session a8e50aac; TASK-287 accepted, D-10315; landed D-10320): closed as done. The fix is in main (evaluation._check_walk_end, called by evaluate_task). The trial's true refusals were of the synthetic A3 repro shape only (the unit test of a task commit hidden below a trailer-less commit); no real layout was a true refusal: TASK-233 (the real log's seq 113) and TASK-026 were false refusals of legitimate layouts under the first design (D-10262, D-10266, D-10269); the true refusals were not recorded separately as a list. The 24 stopped contracts of AC7 are fail-closed refusals by design, not walk findings. Remainder: DEF-0215.
