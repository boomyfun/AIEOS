# DEF-0255: the previous-version value of the Resume Check pin, set by TASK-326, is to be emptied after main's base run is read

- Status: done
- Opened: 2026-12-22 (docs/runs/TASK-326-acceptance.md; D-11302 (6) (b))
- Deferred by: decision agent (A41, A51), D-11302 and D-11304
- Decision group: A (a change of .github/workflows/aieos-checks.yml, its own decision under DM A66, with the test constants of tests/integration/test_ci_resume_pin_logic.py, class high)
- Blocks v0.1: no (at the landed tip the loosening acts on nothing: while no later task changes src/aieos_bootstrap/resume_check.py, every base that main gives holds the pinned file, so the base run never takes the older one; 0 lines of .aieos/events.jsonl carry the older version, so the second pin replays none)
- Scheduled in: taken by the first later task with a code commit after its Resume when, under DM A66, and before the M8 exit review (master plan section 6 point (6) (g): a set value widens two checks of the CI)

## What
TASK-326's workflow commits set AIEOS_PINNED_RESUME_CHECK in .github/workflows/aieos-checks.yml to the new Resume Check version (798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7, :324) and AIEOS_PINNED_RESUME_CHECK_PREVIOUS to the version it replaced (c16e3dd6fae83416875b510db6cfaf956312c6f0928be1d0d6daa571b1bfdeec, :332). While the previous-version value stays set:
- the conformance base run also accepts the older file as the base's Resume Check file and as the run record's resume_check, when the pushed head's file is the pinned one;
- the INV-010 replay step takes any non-empty value as a second accepted engine, with none of those conditions, and the CI prints "2 accepted engine pin(s)". src/aieos_bootstrap/decision_replay.py refuses a value that is not 64 hex digits, so the step then fails closed.
The second pin widens nothing at the landed tip, because decision_replay.py replays a record on the present path only when its code_sha256 equals the checked tree's engine. The residual risk is a record with code_sha256 equal to the older version appended to .aieos/events.jsonl, which would fail INV-010 whatever this value holds.
Also to be done in the same change:
- the comment of the previous value (:325-:331) says that the value is empty again;
- the test constant ENV_PREVIOUS_LINE of tests/integration/test_ci_resume_pin_logic.py, and the test of the previous value, change with it.
AIEOS_HISTORICAL_RESUME_CHECKS is not changed by this item.
Precedents: DEF-0129, DEF-0224 and DEF-0253 (all done), the same act after TASK-122, TASK-294 and TASK-320.
Line numbers are at the landed tip e127ff430b411288401d5df00b54768bb943f501.

## Why deferred
The value must stay set until main's base run has been read with the base's Resume Check file equal to the pinned version. Emptying it is a change under .github/, its own A66 decision, not part of the task that set it.

## Resume when
Main's conformance base run has been read green with the base's Resume Check file equal to the pinned version (798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7). This is first possible at a push to main whose base is e127ff430b411288401d5df00b54768bb943f501 or later, that is, the next push of main. The landing's main run (aieos-checks run 51061516075) read the base run green, but its base held the older file, accepted through this value. Then a task:
- changes the one value line back to empty (the value that means off), under DM A66;
- makes the comment true;
- changes ENV_PREVIOUS_LINE with it;
- has its CI run read: the base run with no older file accepted, and the INV-010 step with one accepted engine pin.

## Depends on
TASK-326 accepted (done, D-11302) and landed (D-11303). Related: DEF-0253, DEF-0224, DEF-0129 (done, the precedents).

## Search before opening (rule 19 B5c)
Grep on docs/Deferred, pattern `AIEOS_PINNED_RESUME_CHECK_PREVIOUS|second accepted engine|<the previous version>`, case-sensitive. Files hit: DEF-0035 (names the step's two pins as a fact), DEF-0124, DEF-0129, DEF-0210, DEF-0224, DEF-0229, DEF-0253 (all done but DEF-0035, which these records close). No open item names this item's condition.

## Log
- 2026-12-22: opened (docs/runs/TASK-326-acceptance.md, D-11302).
- 2026-12-22 (session a8e50aac; D-11308, D-11314): "the next push of main" under Resume when is loose. A push whose head commit names no task gets no conformance base run; the pushes of D-11308 and D-11311 were such pushes. The first chance is the next push of main whose head commit names a task. Stays open.
- 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md; decided by: decision agent (A41, A51), D-11376 (6), recorded under D-11386): the Resume when is met. Main's run after the landing of TASK-334 (aieos-checks run 51301783199) made the conformance base run with outcome pass, and the base's Resume Check file was the pinned version. TASK-334 did not take this item, although it had a code commit, because the change is under .github/ (class critical, its own decision under DM A66); that departs from the line Scheduled in. It is the next task contract, before the next launch. Stays open.
- 2026-12-23 (session a8e50aac; docs/runs/TASK-335-acceptance.md; decided by: decision agent (A41, A51), D-11394 and D-11396, recorded under D-11398): done. AIEOS_PINNED_RESUME_CHECK_PREVIOUS is emptied in .github/workflows/aieos-checks.yml by TASK-335 (on main at 405fd88843b7130b8cdc652326cc110ae6f3773f); the CI read of main at that commit ended mismatches 0 with the base's Resume Check file equal to the pinned version (run 51344729610). The CI of the task branch (contract AC5) had also ended mismatches 0, with one accepted engine pin and no older file accepted. The Resume when was met by main's run named in the entry above this one (the contract's EVIDENCE line).
