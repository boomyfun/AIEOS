# DEF-0224: the previous-version value of the Resume Check pin, set by TASK-294, is to be emptied after main's base run is read

- Status: open
- Opened: 2026-12-14 (docs/runs/TASK-294-acceptance.md; KNOWN LIMIT (3) of docs/tasks/TASK-294.yaml :16; review findings F4 (e) and F13; D-10541, D-10542)
- Deferred by: decision agent (A41, A51), D-10542 and the decision that approves the records commit (D-10549)
- Decision group: A (a change of .github/workflows/aieos-checks.yml, its own decision under DM A66, with the test constant of tests/integration/test_ci_resume_pin_logic.py, class high)
- Blocks v0.1: yes (a standing loosening of two CI checks of the product: the conformance base run accepts the older Resume Check file as the base's, and the INV-010 replay step takes the older engine as a second accepted engine; D-10542)
- Scheduled in: placed by the planning decision of the next task against batch 22's clean-up series (D-10499), with the reason stated there; at the latest before the v0.1 exit

## What
TASK-294's workflow commit set AIEOS_PINNED_RESUME_CHECK in .github/workflows/aieos-checks.yml to the new Resume Check version (a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5, :324) and AIEOS_PINNED_RESUME_CHECK_PREVIOUS to the version it replaced (b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76, :332). While the previous-version value stays set:
- the conformance base run also accepts the older file as the base's Resume Check file when the pushed head's file is the new one (the path that TASK-121 added; :325-331);
- F4 (e): the INV-010 replay step takes it as a second accepted engine (:904, :917), and the CI prints "2 accepted engine pin(s)"; KNOWN LIMIT (3) of the contract names only the base run.
Also to be done in the same change:
- F13: the comment of AIEOS_PINNED_RESUME_CHECK (:316-323) no longer names its provenance (837f4ec, D-5007, D-5008) and names no decision of TASK-294 (D-10531); the comment of the previous-version value (:325-331) does not say that its value is TASK-294's temporary value or that it widens the INV-010 gate. The A66 change that empties the value edits the same block.
- The test constant ENV_PREVIOUS_LINE of tests/integration/test_ci_resume_pin_logic.py (:37) holds the older version and changes with the value.
Precedent: DEF-0129 (done), the same act after TASK-122, done by TASK-123. AIEOS_HISTORICAL_RESUME_CHECKS (:346) keeps the older version for the replay of the older records through its copy; this item does not change it.
Line numbers are at the TASK-294 tip 86b97ef5c0105b348464f41058d76cbc505a93f9 (main after the landing).

## Why deferred
KNOWN LIMIT (3) of TASK-294 and DEF-0129's precedent: the value must stay set until main's base run has been read with the base's Resume Check file equal to the new version; emptying it is a change under .github/, its own A66 decision, not part of the task that set it.

## Resume when
Main's conformance base run has been read green with the base's Resume Check file equal to the pinned version (a6d58426); this is first possible at a push to main whose base is 86b97ef5c0105b348464f41058d76cbc505a93f9 or later. Then a task changes that one value line back to empty (the value that means off) under A66, makes the comments of F13 true, changes ENV_PREVIOUS_LINE with it, and its CI run is read: the base run with no older file accepted, and the INV-010 step with one accepted engine pin.

## Depends on
TASK-294 accepted (done, D-10542) and landed (D-10546). Related: DEF-0129 (done, the precedent); DEF-0221 (the replay of the older records through the copy).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_294.py before these records were written, line by line, ignoring case, with the pattern `AIEOS_PINNED_RESUME_CHECK_PREVIOUS|previous-version value|accepted engine pin`: DEF-0035 :40, DEF-0110 :58, DEF-0110 :59, DEF-0124 :30, DEF-0124 :31, DEF-0129 :1, DEF-0129 :9, DEF-0129 :12, DEF-0129 :22, DEF-0210 :11. DEF-0129 :1, :9, :12 and :22 name the same act for the value that TASK-122 set; DEF-0129 is done (TASK-123 emptied that value), so it is this item's precedent, not an open item to take an entry. DEF-0110 :58 and :59, DEF-0124 :30 and :31 and DEF-0210 :11 are in items with Status done. DEF-0035 :40 (open) names the two pins that the INV-010 step gives, as a fact of the step, not the emptying of the value. D-10542 also named the bare word PREVIOUS; it is left out because, ignoring case, it matches ordinary prose, and the value's full name is in the pattern. No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10549).

## Log
- 2026-12-14: opened (docs/runs/TASK-294-acceptance.md, D-10541, D-10542, D-10549).
