# DEF-0055: the review findings and limits carried from TASK-027, the evaluation path

- Status: open
- Opened: 2026-10-12 (decision D-639)
- Deferred by: decision agent (A41), D-639 (the dispositions P1 to P15 of the five way-2 reviews; P4, P6, P8 and P9 carried) and D-640 (C5).
- Decision group: A (limits of the evaluation path within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16): P6 needs a general state projection, P8 another event id, P9 fails closed, and the carried limits need the caller's data bound to the contract

## What
- **P4, the retries used** (reviewers R1 and R5): by erratum E1 to AC2 (decision D-636), a decision.acceptance that keeps the state sets nothing, so two REWORK decisions with no other state between them count once, where AC2 and specification 1 line 73 count every REWORK decision after the last approval. Reachable only through a log written outside this path (the module refuses evaluation in REWORK). To decide: whether E1 should say so, or the count follow the decisions.
- **P6, state transitions not checked** (R2, R5): the state is the last state-setting event's, so a log out of the state machine's order (for example a decision with next_task_state IN_REVIEW after one with REWORK and no new submission) is evaluated on the last submission's commit. Transition checks belong to a general state projection, a later task.
- **P8, the event id and the caller's data** (R2, R5): the event id covers the task, the state-setting event and the kept record ids, not declared or values; a rerun with other values gives "duplicate" with a decision computed, not stored.
- **P9, the first commit below the task** (R5): it is read by the same trailer rule, so a trailer finding there refuses every evaluation of the task (fail closed, as decision D-634 ruled).
- **Carried limits** (decisions D-633 C1, D-634 E1): declared (intent_versions and retries) and values are caller data, not bound to the hashed contract bytes; one evaluation of a task runs at a time; this repository's contracts write input_state.intent_versions as path to SHA-256, not specification 2's version form, so a caller maps them.

## Why deferred
Each is stated in evaluation.py's docstring; none is reachable through the core's own writer in v0.1's one-task-at-a-time use, and a fix needs a state projection, a caller that reads the contract, or a change of erratum E1, which are later work (D-639).

## Resume when
At the task that adds a state projection or the caller that reads contracts and the policy, or at the next task that changes src/aieos_bootstrap/evaluation.py.

## Depends on
DEF-0030 (the core's caller); TASK-027.

## Log
- 2026-10-12 (session 3e0b27e1): opened. TASK-027 accepted at ade6fda1 and on `main` (decision D-640; records 3a1acd31, D-641). ../History/2026-10/2026-10-12-0944-the-evaluation-path-accepted-and-on-main.md
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 2, decision D-5265): read in full; evaluation.py is unchanged since TASK-102 and a Grep of src finds no call site of evaluate_task( outside its definition (evaluation.py:341), so the event is not met; all of P4, P6, P8, P9 and the carried limits remain (the Log has only the opening). State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review.
- 2026-11-12 (session 7d0b3852-d124-4653-b026-25d167d6f9c4; TASK-128 records, acceptance decisions D-5647 and D-5673): carried limit: the other values fields of evaluate_task stay caller data (D-633 C1); only owner_kept_act is bound to the contract bytes since TASK-128 (TASK-128.yaml:3, :5, :76).
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): a correction: the Log line that says no call site of evaluate_task exists is out of date; src/aieos_bootstrap/evaluate_command.py :211 calls evaluation.evaluate_task. Status and schedule unchanged by this line.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): stays in M8 under point (6) (f): P4, two REWORK decisions with no other state between them count once as retries used, where TASK-027's AC2 and specification 1 line 73 count each (src/aieos_bootstrap/evaluation.py :240-:245). Schedule unchanged.
- 2026-12-16 (session a8e50aac; TASK-295 accepted as built on 2026-12-14, D-10571; landed D-10574, main at the code commit 689a2dd483161a0422628be3cc5a2986c4359c64; decided by: decision agent (A41, A51), D-10571, D-10576): the event of 'Resume when' (the next task that changes src/aieos_bootstrap/evaluation.py) is met by TASK-295, which changed only the module text, one docstring sentence of _check_walk_end and the re-raise E4 in _check_walk_end. P4, P6 and P8 and the carried limits are unchanged. P9's behaviour is unchanged: a trailer finding in the commit that ended the walk, or, when the approved contract bytes name an input_state.base_commit, in any first-parent commit below it down to the base, refuses every evaluation of the task (fail closed); its text is now restated by the module text at evaluation.py :139-143 (E1). A finding of _belongs raised inside _task_commits (:428), for the commit that ended the walk too, still names no commit (KNOWN LIMIT (1) of TASK-295; DEF-0228). Status, 'Resume when' and the schedule unchanged.
- 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision agent (A41, A51), D-11539 and D-11541): not taken by TASK-345, which changed evaluation.py (the Resume when): P4, P6 and P8 need a change of erratum E1, a state projection or another event id, each a design of its own.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is changed: P4 gives a wrong count: evaluation.py counts only a change of state, where specification 1 section 5.1 counts every decision that sent the task to REWORK. No new finding; the item stays open.
- 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision agent (A41, A51), D-11840): P4 is done: the evaluation counts every decision that sent the task to REWORK since its last approval, as execution.rework_count does (on main at c72b7e961858756ae3302647e2eb67fcd1eb756c by D-11841). The rest stays: P6 needs a general state projection; P8 needs another event id; P9 is the trailer rule of D-634 and fails closed; the carried limits need the caller's data bound to the contract. No new finding. Status open and Blocks v0.1: no are unchanged; the owner re-approves the item in the groups of the M8 exit review.
