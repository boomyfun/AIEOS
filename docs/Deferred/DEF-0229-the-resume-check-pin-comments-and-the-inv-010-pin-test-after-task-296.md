# DEF-0229: the comments of the Resume Check pins and a test of the INV-010 pin list after TASK-296

- Status: done
- Opened: 2026-12-17 (docs/runs/TASK-296-acceptance.md; reviews R1 F1, F2, F4 and F6 and R2 (a), (d) and (e); KNOWN LIMIT (3) of docs/tasks/TASK-296.yaml :24; D-10596, D-10597)
- Deferred by: decision agent (A41, A51), D-10597 and the decision that approves the records commit (D-10600)
- Decision group: A (a change of .github/workflows/aieos-checks.yml, its own decision under DM A66, with tests/integration/test_ci_resume_pin_logic.py, class high)
- Blocks v0.1: no (comments and test strength; the previous value is empty, no check is loosened and no wrong result is shown)
- Scheduled in: the next task that changes the comment block :316-:346 of .github/workflows/aieos-checks.yml or sets AIEOS_PINNED_RESUME_CHECK_PREVIOUS again, or the next task that changes tests/integration/test_ci_resume_pin_logic.py, whichever comes first

## What
Texts of .github/workflows/aieos-checks.yml:
- (i) R2 (e), D-10597's ruling on AC6: the first line of W3 (:329-:330), "the INV-010 replay step then takes it as a second accepted engine", follows the clause "but only when ..." and reads as if the step takes the value only under the base-run conditions; the step (:917) takes any value that is not empty, with no form check and no base or head condition, as the step comment at :904 says. Not false while the value is empty.
- (ii) R1 F2: :38-:39 make D-396 revision 6 and D-363 the acceptance of the version, while :321 says "Revision 6 first set it (D-363)".
- (iii) R1 F1: W2 (:321-:323) does not name D-5007 (TASK-122's review-results decision; F13 is met in substance without it, D-10597).
- (iv) R2: the last line of W3 (:331) no longer says that each change is its own decision, which W2 (:323) and DM A66 still give.
Tests of tests/integration/test_ci_resume_pin_logic.py:
- (v) R1 F4 and R2 (a): no test reads the INV-010 PINS line (:917) or the count of accepted engine pins it prints (:929).
- (vi) R1 F6, R2 (d) and KNOWN LIMIT (3): OLD_PIN and its two assertions stay, though no workflow line holds that value as the previous version; nothing ties OLD_PIN to AIEOS_HISTORICAL_RESUME_CHECKS (:346). A test that ties them is optional.
Line numbers are at the TASK-296 test commit 92a9965c7055d9dd0188d743f079222d18bc1709 (main after the landing).

## Why deferred
Found by the two reviews of TASK-296 after the bytes were pinned, and ruled by D-10596 and D-10597: none is a wrong value, a path that fails open or a changed check; a rework now would need another A66 decision, a commit, push 2, a CI run and two reviews, for comments on an empty value (D-10597). Rule 18 B1 puts a new finding into an item, never into an accepted limit.

## Resume when
At the next task contract that changes the comment block :316-:346 of .github/workflows/aieos-checks.yml or sets AIEOS_PINNED_RESUME_CHECK_PREVIOUS again, or that changes tests/integration/test_ci_resume_pin_logic.py, whichever comes first.

## Depends on
TASK-296 accepted (done, D-10597). Related: DEF-0224 (done by TASK-296); DEF-0129 (done, the same act after TASK-122); DEF-0221 (the replay of the older records through the copy).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_296.py before these records were written, line by line, case-sensitive so that PINS matches the name of the step's list and not the word in prose, with the pattern `then takes it|second accepted engine|\bD-363\b|\bD-5007\b|accepted engine pin|\bPINS\b` (D-10597, D-10600): DEF-0034 :26, DEF-0034 :27, DEF-0035 :4, DEF-0035 :5, DEF-0035 :32, DEF-0035 :35, DEF-0128 :15, DEF-0128 :32, DEF-0224 :7, DEF-0224 :13, DEF-0224 :15, DEF-0224 :24, DEF-0224 :30. Every hit was read for whether an open item names this item's condition. DEF-0034 :26 and :27 and DEF-0128 :15 and :32 are in items with Status done. DEF-0035 :4, :5, :32 and :35 (open) name D-363 as the decision on TASK-008, not the comment of the pin. DEF-0224 :7, :13, :15, :24 and :30 are in this task's item, which these records close as done; its points that remain (F13's D-5007 and the W3 wording) are carried here. No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10600).

## Log
- 2026-12-17: opened (docs/runs/TASK-296-acceptance.md, D-10596, D-10597, D-10600).
- 2026-12-21 (session a8e50aac; TASK-320 accepted with named limits, D-11177; landed D-11178; docs/runs/TASK-320-acceptance.md; decided by: decision agent (A41, A51), D-11177 and D-11180): closed as done, point by point, at the landed tip (lines of .github/workflows/aieos-checks.yml and tests/integration/test_ci_resume_pin_logic.py there). (i) The comment of the previous value says that the conformance base run accepts it only under its conditions, and that the INV-010 replay step takes any non-empty value as a second accepted engine, with none of these conditions (:329-:330). (ii) The pin's comment says that revision 6 (D-396) first set it, to the version that D-363 accepted (:321). (iii) It names D-5007 (:322). (iv) Both comments say that each change is its own decision (DM A66; D-317) (:323, :331). (v) A test reads the INV-010 step's PINS line and the line that prints the count of accepted engine pins (test_ci_resume_pin_logic.py :233-:247). (vi) A test ties OLD_PIN and NEW_PIN to AIEOS_HISTORICAL_RESUME_CHECKS: the list holds only 64-hex values and neither of them (:249-:260). Wording limits of round 2, accepted (D-11176 (4)): W4, 'any non-empty value' where decision_replay.py refuses a value that is not 64 hex digits, so the step fails closed; W5, the item for emptying the value is opened by these records (DEF-0253); W7, long comment lines. Status: open -> done.
