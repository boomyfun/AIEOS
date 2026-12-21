# DEF-0035: The Resume Check's carried review findings

- Status: open
- Opened: 2026-10-10 (decision files D-361 and D-363)
- Deferred by: decision agent (A41), D-361 (the dispositions of TASK-008's way-2 findings) and D-363 (TASK-008 accepted with them carried).
- Decision group: A (task contracts within the self-build; a specification revision under A51, B9, where a finding needs one).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: M8, the Resume Check and records fix task (with the component-path reading of context_compiler and specification 6 section 11), before the M8 exit review

## What
Non-blocking findings of TASK-008's five way-2 reviews (R1 to R5), carried to TASK-008's next revision or to the task that reads the Resume Check's inputs from Git, the log and the files (DEF-0030):
- **R2 a:** the two ordering properties take the order from the module itself, and the "milder decision" property mutates only checks 4, 7 and 8.
- **R2 b:** a path with no "/" is read as "**/path", so a top-level file such as README.md meets docs/README.md (over-matching, the safe side).
- **R2 c:** a pattern with a trailing "/" (a read_set entry form the contracts use) never matches the files below it (the milder side).
- **R2 d, R5 F5:** when max_risk is too low and a write-set pattern also meets no rule, check 7 records only the STOP, so its ESCALATE never reaches outcomes_fired (the decision is unaffected).
- **R2 e, R5 F6:** test gaps: equal limits beyond retries; the payloads of the state_effect events; the check-3-over-check-4 choice; the conflict.detected uncovered line; the event_id formula; verdict reasons; schema null or ambiguous; a malformed approved_contract_hash.
- **R5 F2:** `used` null with `reported` false gives an error, while conformance-files.md §9 gives `{used, reported}` with no null form (a new reading, not a defect against the text).
- **R5 F3:** a risk_rules entry `{}` gives critical and STOP, not an error.
- **R5 F4:** read_set.unanalysed is always [], and uncovered does not say that the derived read-set and every input are the caller's.
- **R1 2:** `records` is imported and unused (AC9 requires the import).
- **R1 3:** the integration test reads the fixtures with pathlib, not through the runner's own readers as AC10 words it (as the base runner test does).
- **R4:** check's broad except turns programming errors into error records.
- **R3:** very long paths reach RecursionError in meet, caught and turned into an error record.

## Why deferred
D-361: none is blocking; each meets TASK-008's contract text or needs a reading or a specification revision.

## Resume when
TASK-008's next revision, or the task that reads the Resume Check's inputs (DEF-0030); R5 F2 and R2 c at the next revision of specification 3 or conformance-files.md.

## Depends on
TASK-008 accepted (done, D-363).

## Log
- 2026-10-10: opened (decision files D-361 and D-363).
- 2026-10-24: R5 F4 closed as documentation only by TASK-085's records (decision D-2573); the item stays open for its other points (decision D-2682).
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled the test gaps R2 e and R5 F6 (tests/unit/test_resume_check.py:460-537, class R10CarriedGaps) and R1 3 (tests/integration/test_resume_check_fixtures.py:4-6); open R2 a to d (R2 d with R5 F5), R5 F2, F3, R1 2, R4, R3 (resume_check.py is forbidden). Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 1, decision D-5264): read in full; the event 'TASK-008's next revision' occurred: TASK-122 (837f4ec, 2026-11-05) changed resume_check.py; git show 837f4ec shows it removed the unused import of aieos_bootstrap.records, so R1 2 (records imported and unused) is done (DEF-0124 done); the other points were not taken; open per the Log of 2026-10-30: R2 a to d (with R5 F5), R5 F2, F3, R4, R3. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the Resume Check and records fix task (with the component-path reading of context_compiler and specification 6 section 11), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): stays in M8 under point (6) (f): R2 c, a read_set pattern with a trailing "/" never matches the files below it, so the Resume Check can miss a change inside a read folder (src/aieos_bootstrap/resume_check.py :146-:149, :171-:174, :180-:182). Schedule unchanged.
- 2026-12-11 (session a8e50aac; decided by: decision agent (A41, A51), D-10185 and D-10186): no longer a planned clean-up item of master plan section 6 point (6) (c) revision 19, under its clause that a planned item stops being planned only by a decision that records why it cannot be closed as done; this closes, drops or moves nothing, and the rises of revision 19 stay due in full. Why: the open points R2 b, R2 c, R2 d (with R5 F5), R5 F3, R4 and R3 each need a change of src/aieos_bootstrap/resume_check.py, and none can land now: src/aieos_bootstrap/decision_replay.py replays a decision.execution record only when the engine at its head_commit, its code_sha256, the engine at the checked commit and an accepted pin are equal (:19-25, :442-463), an engine at head_commit that differs from the checked tree's fails with "no historical-engine loader (erratum E1)" (:460-461; the limit is stated at :117-118 and :203), the INV-010 replay step of .github/workflows/aieos-checks.yml (:882-920) gives only the pins AIEOS_PINNED_RESUME_CHECK and AIEOS_PINNED_RESUME_CHECK_PREVIOUS (:900, :916), and the 18 decision.execution lines of .aieos/events.jsonl with a code_sha256 (:13 to :136) all carry the one current pin b03c0b8a; so any change of resume_check.py would fail every one of those records at its landing and at every later push. These points wait for DEF-0210 (a historical-engine loader); R2 a and R5 F2 alone would not close the item. Status, Blocks, Scheduled in and Resume when unchanged.
- 2026-12-13 (session a8e50aac; TASK-291 accepted as built, D-10494; landed D-10496; decided by: decision agent (A41, A51), D-10494, D-10497): the historical-engine loader of DEF-0210 exists (TASK-291; DEF-0210 closed as done), so its engine points may now be taken by a task that changes resume_check.py together with the A4 pinned-engine upgrade; none is taken here. R2 b and R2 c change meet/matches, which the readers call: their task needs DEF-0221 first. Status, Blocks, Scheduled in and Resume when unchanged.
- 2026-12-14 (session a8e50aac; TASK-294 accepted as built, D-10542; landed D-10546; decided by: decision agent (A41, A51), D-10542, D-10549): entry added, status and schedule unchanged. TASK-294 changed src/aieos_bootstrap/resume_check.py and tests/unit/test_resume_check.py with the pinned-engine upgrade (check 8's budget parse, design D1 to D6 of D-10499); design D6 left every other check and every helper unchanged, so none of this item's open points (R2 a to d with R5 F5, R5 F2, R5 F3, R4, R3) is taken. R2 e, settled by TASK-102 (the Log of 2026-10-30): the new test R11BudgetForms.test_the_other_readings_are_unchanged (tests/unit/test_resume_check.py :660) adds equal-limit cases for tokens (2m and 2000k) and wall_time (1d and 24h) and none for human_attention (a correction of D-10542, which read R2 e's equal limits as open).
- 2026-12-18 (session a8e50aac; TASK-309 accepted as built, D-10890; decided by: decision agent (A41, A51), D-10890): its precondition, that DEF-0221 be done first (R2 b and R2 c need it), is met: DEF-0221 is closed as done by TASK-309. None of its points is taken (TASK-309's contract names DEF-0221 only and forbids src/aieos_bootstrap/resume_check.py). Status open; Blocks, Scheduled in and Resume when unchanged.
- 2026-12-21 (session a8e50aac; TASK-320 accepted with named limits, D-11177; landed D-11178; docs/runs/TASK-320-acceptance.md; decided by: decision agent (A41, A51), D-11177 and D-11180): R2 a is done. The two ordering properties of tests/property/test_resume_check_properties.py compare with the order of specification 3 section 7, written out in the test, not with rc.ORDER, and the milder-decision property mutates a condition of each of checks 2 to 8. Check 1 is excepted: a base that is not an ancestor fires ESCALATE and also leaves checks 2 and 3 not run, so its mutation is not monotone (D-11164 (3) U4; AC2 of TASK-320). R2 b, R2 c, R2 d with R5 F5, R5 F2, R5 F3, R4 and R3 stay open, reason (3) of TASK-320's table (TASK-320.yaml :9). Status, Blocks, Scheduled in and Resume when are unchanged.
