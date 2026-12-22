# DEF-0253: the previous-version value of the Resume Check pin, set by TASK-320, is to be emptied after main's base run is read

- Status: done
- Opened: 2026-12-21 (docs/runs/TASK-320-acceptance.md; KNOWN LIMIT (3) of docs/tasks/TASK-320.yaml :16; review findings U5 of round 1 and W4 and W5 of round 2; D-11164, D-11176, D-11177)
- Deferred by: decision agent (A41, A51), D-11177 and the decision that approves the records commit (D-11180)
- Decision group: A (a change of .github/workflows/aieos-checks.yml, its own decision under DM A66, with the test constants of tests/integration/test_ci_resume_pin_logic.py, class high)
- Blocks v0.1: no (D-11177 (3): at the landed tip the loosening acts on nothing; while no later task changes src/aieos_bootstrap/resume_check.py, every base that main gives holds the pinned file, so the base run never takes the older one, and no record of .aieos/events.jsonl carries the older engine, so the second pin replays none)
- Scheduled in: a task of its own, under DM A66, after its Resume when and before the M8 exit review (master plan section 6 point (6) (g): a set value widens two checks of the CI)

## What
TASK-320's workflow commits set AIEOS_PINNED_RESUME_CHECK in .github/workflows/aieos-checks.yml to the new Resume Check version (c16e3dd6fae83416875b510db6cfaf956312c6f0928be1d0d6daa571b1bfdeec, :324) and AIEOS_PINNED_RESUME_CHECK_PREVIOUS to the version it replaced (a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5, :332). While the previous-version value stays set:
- the conformance base run also accepts the older file as the base's Resume Check file and as the run record's resume_check, when the pushed head's file is the pinned one (the path that TASK-121 added; :325-:329);
- the INV-010 replay step takes any non-empty value as a second accepted engine, with none of those conditions (:329-:330), and the CI prints "2 accepted engine pin(s)". src/aieos_bootstrap/decision_replay.py refuses a value that is not 64 hex digits, so the step then fails closed (W4 of round 2).
U5 of round 1 (D-11164 (3)): the second pin widens nothing at the landed tip, because decision_replay.py replays a record on the present path only when its code_sha256 equals the checked tree's engine. The real residual risk is a record with code_sha256 a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5 appended to .aieos/events.jsonl, which would fail INV-010 whatever this value holds.
The Q2 counts at push 3 (D-11178, steps Q1 and Q2): 0 lines of .aieos/events.jsonl carry a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5, and 0 carry c16e3dd6fae83416875b510db6cfaf956312c6f0928be1d0d6daa571b1bfdeec. The decision agent's Grep of that file at D-11180 also finds 0 of either.
Also to be done in the same change:
- the comment of the previous value (:325-:331) says that the value is empty again;
- the test constant ENV_PREVIOUS_LINE of tests/integration/test_ci_resume_pin_logic.py (:37), and the test of the previous value, change with it.
AIEOS_HISTORICAL_RESUME_CHECKS is not changed by this item.
Precedents: DEF-0129 (done by TASK-123) and DEF-0224 (done by TASK-296), the same act after TASK-122 and TASK-294.
Line numbers are at the landed tip 3ab75a1d2b8b958c684ea89fa539f27fd26b065c.

## Why deferred
KNOWN LIMIT (3) of TASK-320 and the precedents: the value must stay set until main's base run has been read with the base's Resume Check file equal to the pinned version. Emptying it is a change under .github/, its own A66 decision, not part of the task that set it (TASK-320.yaml :7).

## Resume when
Main's conformance base run has been read green with the base's Resume Check file equal to the pinned version (c16e3dd6fae83416875b510db6cfaf956312c6f0928be1d0d6daa571b1bfdeec). This is first possible at a push to main whose base is 3ab75a1d2b8b958c684ea89fa539f27fd26b065c or later, that is, the next push of main. The landing's main run (aieos-checks run 50722638599 at 3ab75a1d2b8b958c684ea89fa539f27fd26b065c, D-11178) read the base run green, but its base a30e4901bd27925853434331828ae9f420a30e0d held the older file, accepted through this value. Then a task:
- changes the one value line back to empty (the value that means off), under DM A66;
- makes the comment true;
- changes ENV_PREVIOUS_LINE with it;
- has its CI run read: the base run with no older file accepted, and the INV-010 step with one accepted engine pin.

## Depends on
TASK-320 accepted (done, D-11177) and landed (D-11178). Related: DEF-0224 and DEF-0129 (done, the precedents); DEF-0229 (done by TASK-320, the comments of these values).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records chain of D-11180 before these records were written, line by line and case-sensitive, with the pattern of D-11177 (3), `AIEOS_PINNED_RESUME_CHECK_PREVIOUS|second accepted engine|a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5`. Its output is pinned in docs/runs/TASK-320-acceptance.md as r320/b5c320.txt.
The hits: DEF-0035 :40, DEF-0124 :30, DEF-0129 :9, DEF-0129 :22, DEF-0210 :11, DEF-0224 :7, DEF-0224 :11, DEF-0224 :13, DEF-0224 :30, DEF-0224 :34, DEF-0224 :35, DEF-0229 :8, DEF-0229 :12, DEF-0229 :25, DEF-0229 :31.
- DEF-0124, DEF-0129, DEF-0210 and DEF-0224 have Status done. DEF-0129 and DEF-0224 name the same act for the values that TASK-122 and TASK-294 set, and are this item's precedents.
- DEF-0229 is closed as done by these records. Its lines name the comments of the value and the step, not the emptying.
- DEF-0035 :40 (open) names the two pins that the INV-010 step gives, as a fact of the step, not the emptying of the value.
No open item names this item's condition, so none goes under rule 19 B5a (a) (D-11180).

## Log
- 2026-12-21: opened (docs/runs/TASK-320-acceptance.md, D-11177, D-11180).
- 2026-12-22: done (docs/runs/TASK-322-acceptance.md; decided by: decision agent (A41, A51), D-11247). AIEOS_PINNED_RESUME_CHECK_PREVIOUS is empty since the workflow commit of TASK-322 (DM A66, D-11241 and D-11242), its comment says so, and ENV_PREVIOUS_LINE and two docstrings follow (the test commit, D-11243); landed on main (D-11248). Resume when, met before the task: the landing run of TASK-321, aieos-checks run 50774499682 on main, read the base run with outcome pass and the base's Resume Check file equal to the pinned version. CI read of TASK-322 (AC5): the base run passes with no older file accepted, and the INV-010 step prints one accepted engine pin with 0 failed, on the branch and on main.
