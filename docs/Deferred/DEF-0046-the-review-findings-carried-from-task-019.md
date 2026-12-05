# DEF-0046: the review findings carried from TASK-019

- Status: done
- Opened: 2026-10-11 (decisions D-491 and D-492)
- Deferred by: decision agent (A41), D-491 (C5: the dispositions F2, F4, F5 and R5's carried case); decision agent (A41), D-492 (the findings recorded in DA-3, none blocking).
- Decision group: A (tests within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16)

## What
- F2: the state helper risk_state and its constant RISK_01_SHA256 are copied in four test modules (test_governor_conformance.py, test_runner_rc_run.py, test_runner_risk_run.py, test_runner_run.py), as TASK-013's rc_state is; a copy may drift; a shared helper needs a path outside TASK-019's write set.
- F4: test_runner_risk_run.py's test_the_tree_as_it_is keeps its base docstring line "AC10: RISK-01's entry is null, so it is NOT_RUN" (AC4 keeps base lines byte-equal); the added comment below it states the present state.
- F5: that test's present-state branch asserts each scenario in a loop over the run's results and then the outcome, with no count assertion of the scenarios.
- R5's carried case: no test of a fixture file in the tree whose SHA-256 differs from the set entry's (the state helper reads the file from the tree; a test would need a write to the tree or another helper signature, outside the contract).

## Resume when
A later task that changes these modules (TASK-020 changes the set file's state and may update F4's docstring), or a task that factors the test helpers.

## Depends on
Nothing.

## Log
- 2026-10-11: opened (decisions D-491, D-492; session d662611e).
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled F4 (tests/integration/test_runner_risk_run.py:166) and F5 (test_runner_risk_run.py:182, :195, :207); open F2 (the shared helper stays copied: AC4 withdrawn, D-3599 M2) and the carried R5 case. Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 1, decision D-5264): read in full; git log f25b4576..HEAD (TASK-102's task commit) over the paths named in the Resume-when text printed no commit, so the event is not met (the four integration test modules unchanged); open per the Log of 2026-10-30: F2 (the shared helper stays copied: AC4 withdrawn, D-3599 M2) and the carried R5 case. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the conformance and runner test-fix task, before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a). Status and Resume when unchanged.
- 2026-12-05 (session 3f15befe; TASK-216, commit b3027f0c281ae70467582e2948ed3b58ba931293, docs/runs/TASK-216-acceptance.md; decided by: decision agent (A41, A51), D-8922 and the decision that accepts TASK-216): closed, done. F2: the copies remain (the CI import rule bars a shared test module, D-3599) and tests/unit/test_runner_state_copies.py fails when they drift. R5's carried case: tests/integration/test_runner_risk_run.py, test_a_changed_fixture_file_fails_the_state_helper.
