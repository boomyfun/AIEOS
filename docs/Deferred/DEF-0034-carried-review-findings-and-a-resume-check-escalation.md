# DEF-0034: TASK-011's carried review findings and TASK-008's escalation

- Status: open
- Opened: 2026-10-10 (decision files D-349, D-351 and D-352)
- Deferred by: decision agent (A41), D-349 (the dispositions of TASK-011's way-2 findings) and D-352 (TASK-008 carried whole with a ruling).
- Decision group: A (task contracts and readings within the self-build; a specification revision under A51, B9, for F-a).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: M8, the Resume Check and records fix task (with the component-path reading of context_compiler and specification 6 section 11), before the M8 exit review

## What
- **F-a (TASK-011's way-2 R1, R2, R5):** records.check_decision lets a fired check of an execution decision record carry the outcome CONTINUE, while outcomes_fired refuses CONTINUE, and nothing ties the fired checks to outcomes_fired. This follows TASK-011's AC2 text ("an execution decision value when status is fired"). TASK-008's contract says which outcome a fired check carries; specification 3's next revision may state the tie.
- **F-d (TASK-011's way-2 R2):** the property module of TASK-011 corrupts each checked key coarsely and takes its expected sets from the module's own constants; the unit tests pin the finer cases. For a later task that touches records.py's tests.
- **TASK-008's escalation (D-352):** with resume_check.py in the tree, the existing test `test_runner_rc_run.R7RepositoryTree.test_with_no_resume_check_the_eleven_are_not_run` cannot pass, while AC9 lets only one assertion of that module change. Ruling: an erratum reading of AC9 (D-337's shape): test R7 may change only by adding context that makes the import of aieos_bootstrap.resume_check fail with ModuleNotFoundError for that one test, every existing line byte-equal, shown by a script diff; the dependence of the module's :126 assertion on test order shown safe or fixed within the same limits; the erratum cited in the acceptance and checked by the reviewers. The draft's placeholder subject "TASK-0" for an error record with a malformed task id is not approved: it comes with AC6 and AC7's text in the branch push request, and unless the contract allows it, it is a spec_conflict under AC7.

## Why deferred
D-349: F-a and F-d meet TASK-011's contract text; changing them is the business of TASK-008 or the specification revision. D-352: at 63.9% of the session's context, TASK-008's ruling, checks, push, CI and reviews could not reach acceptance in the session's bands.

## Resume when
TASK-008's code in the next session, from the draft archived with session 2c78123d's scratchpad (t008c/), under D-352 C3 and C4; F-a also at the next revision of specification 3.

## Depends on
TASK-011 accepted (done, D-351).

## Log
- 2026-10-10: opened (decision files D-349, D-351 and D-352).
- 2026-10-10: TASK-008's part done: TASK-008 accepted and on main with its AC9 assertion, decision D-352's and D-359's errata and the subject "TASK-0" stated by decision D-359 (decision D-363); F-a and F-d stay open.
- 2026-10-11 (session 22aadea0): the "Resume when" above names TASK-008's code, which is accepted (decision file D-363); TASK-008's escalation was settled there. F-a and F-d stay open, for the next revision of specification 3 or the next task that changes records.py or its tests (D-415 C3). ../History/2026-10/2026-10-11-0220-decision-files-d399-d408-the-writer-and-m3-exit.md
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled F-d (tests/property/test_records_execution_properties.py:136, :149); open F-a (records.py is outside the write set). Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 1, decision D-5264): read in full; the TASK-008 part is done (Log of 2026-10-10 and 2026-10-11); specification 3 has had revision 6 (citation only, D-3604) since and F-a was not addressed, and records.py is unchanged since TASK-102 (the git log loop); open: F-a (records.check_decision lets a fired execution check carry CONTINUE while outcomes_fired refuses it). State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the Resume Check and records fix task (with the component-path reading of context_compiler and specification 6 section 11), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): stays in M8 under point (6) (f): F-a, records.check_decision accepts a fired check of an execution decision record carrying CONTINUE while outcomes_fired refuses it, so the record check passes a record the decision rule refuses (src/aieos_bootstrap/records.py :587-:589, :626-:629). Schedule unchanged.
- 2026-11-28 (session 228f426b; TASK-176, accepted at D-7906, commit afb2b7d7f65804133752117a788f4a9eb48ac51f, docs/runs/TASK-176-acceptance.md; main CI runs 46148527568 and 46148527589 success): not done, Status open. F-a's CONTINUE half is done by this task (src/aieos_bootstrap/records.py:590), and the TASK-011 AC2 text has erratum (a) of that acceptance (D-7904). F-d and the TASK-008 part are settled. Not done: the tie of the fired checks to outcomes_fired. Resume when: the next revision of specification 3, which states the tie (its own decision); resolved by the task after that revision, with records.py, tests/unit/test_records_execution.py and tests/property/test_records_execution_properties.py in its write set; if it is not done, a decision.execution record with a fired ESCALATE check, outcomes_fired [] and decision CONTINUE passes records.py:624-:631 (lines at be656697).
- 2026-12-05 (session 3f15befe; commit 80cd1e32dd36d9108fc52ee9bddba8a28d6d07e8; decided by: decision agent (A41, A51), D-8940 to D-8942 and the decision that approves the records commit): specification 3 revision 7 section 9 states the tie of the fired checks to outcomes_fired (DM F119). The Resume-when event is met; what remains is the task that makes records.py enforce it (records.py, tests/unit/test_records_execution.py, tests/property/test_records_execution_properties.py). Status stays open.
