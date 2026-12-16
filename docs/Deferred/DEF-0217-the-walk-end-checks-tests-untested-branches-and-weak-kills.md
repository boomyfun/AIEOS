# DEF-0217: the walk-end check's tests: untested branches and weak kills

- Status: done
- Opened: 2026-12-12 (docs/runs/TASK-287-acceptance.md; reviews R1 8, 9, 10 and 12 and R2 F2, F3 and F5; D-10313, D-10315)
- Deferred by: decision agent (A41, A51), D-10315 and the decision that approves the records commit
- Decision group: A (tests)
- Blocks v0.1: no (test strength of fail-closed branches; no wrong result is shown)
- Scheduled in: v0.2 or later (concept section 16)

## What
- the untested branches and weak kills: the value-disagreement branch "seen and given['base_commit'] != base" (diff :98) has no test and no mutant (R1 8, R2 F2); tests that assert only reason 'git' cannot tell the named refusal from a crash (R2 F3, R1 9); the write_set check is tested only for missing and empty, not for str or non-str entries (R1 10); the failing-read refusals are killed only by M3 (R1 10); three new tests have no run that fails (R1 12, R2 F5).
- Detail: M4 is killed through an AttributeError that the generic handler turns into reason git; M1 is killed by the reason 'values' and M8 by a finding text only (R1 9); besides M3, only the base src of V0 fails the failing-read test (R1 10); the three tests are test_a_walk_that_ends_at_the_base_reads_nothing_more, test_the_shape_of_a_real_state_form_task and test_a_contract_with_no_base_line_is_not_checked (R2 F5).
- Closed by the next task, with tests and mutants for the value branch, for str and non-str write_set entries and for the hidden trailer-bearing commit.

## Why deferred
Found by the reviews of TASK-287 after the bytes were pinned.

## Resume when
At the next task contract.

## Depends on
TASK-287 accepted (done, D-10315).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (mutant|weak kill|untested branch|reason 'git'; case-insensitive; count mode), before the items of the records commit were written, printed in grep's path:count form, unedited:
```
docs/Deferred/DEF-0049-carried-findings-of-the-test-listing-and-the-untested-criteria.md:1
docs/Deferred/DEF-0082-the-next-text-change-of-claude-code-reads.md:2
```

## Log
- 2026-12-12: opened (docs/runs/TASK-287-acceptance.md, D-10315).
- 2026-12-12 (session a8e50aac; TASK-288 accepted, D-10362): partly done, stays open (rule 18 B1: an open item is never turned into an accepted limit). Done: the hidden trailer-bearing commit (test_a_task_commit_below_the_ended_commit_is_refused, test_a_trailer_finding_below_the_ended_commit_is_refused; M9, M16); str and non-str write_set entries (test_a_write_set_with_a_non_string_entry_is_refused; M12 kills the nested-list and map cases; the plain scalar is refused by the list check); finding-text assertions in test_a_root_reached_before_the_base_is_refused, test_a_write_set_that_cannot_be_read_is_refused and test_a_failing_read_between_is_refused; the three tests without a failing run now have one (M14; M10, M14 and M15; M13; TASK-288 R2 F9). Still open: the value branch of the reader cross-check in _walk_anchor (given['base_commit'] != base) is reachable by a base_commit plain scalar continued on a more-indented line (the line form shows A, the contract reader A x; TASK-288 R2 F1; D-10358 REASONS 1); the code refuses it, but no test covers it and M11 (the value comparison removed) survives; TASK-288's AC3 reason for M11 and its AC9 (g) were false. Also open: no test of a one-paragraph message with the task's exact trailer below the ended commit, and AC1's wording was broader than the code (R2 F6); test_the_line_form_and_the_contract_reader_must_agree asserts the reason only (R2 F9). Not changed by TASK-288 and still open: the failing-read refusals have no mutant of their own besides M3, and M4 is killed only through the AttributeError path (DEF-0217 :11-12).
- 2026-12-12 (session a8e50aac; decided by: decision agent (A41, A51), D-10367): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a) (its Blocks line: "test strength of fail-closed branches; no wrong result is shown"); this is the recorded why-not of point (2) and replaces the schedule set by D-10362 point (ix); when taken up it stays grouped with DEF-0218 under rule 18 B1. Status, Blocks v0.1 and Resume when unchanged (docs/runs/TASK-288-acceptance.md, section "Point (6) (f) and the running totals").
- 2026-12-16 (session a8e50aac; TASK-295 accepted as built on 2026-12-14, D-10571; landed D-10574, main at the code commit 689a2dd483161a0422628be3cc5a2986c4359c64; decided by: decision agent (A41, A51), D-10571, D-10576): closed as done. Against the still-open list of the entry of 2026-12-12 (:33): the value branch of the reader cross-check has test_a_base_commit_continued_on_a_more_indented_line_is_refused (tests/unit/test_evaluation.py :664), and M11 is killed by it alone; the one-paragraph message with the task's exact trailer below the ended commit has test_a_one_paragraph_message_with_the_trailer_below_the_ended_commit_is_refused (:674), which kills M19 and fails on the base src (V0); test_the_line_form_and_the_contract_reader_must_agree (:578) asserts its finding text in each subtest, and M4 is killed at that text assertion; the failing-read refusals have mutants of their own, M17 (cat-file) killed by test_a_failing_read_between_is_refused (:601) on its finding text and M18 (diff-tree) killed by the same test at its outcome assertion, before its text line, so AC3's words "on its finding text" are met for M17 only and no mutant shows the diff-tree text assertion failing (in DEF-0228); R2 F6 of TASK-288 (AC1's wording broader than the code) is closed by the statement of docs/runs/TASK-295-acceptance.md, section "Statements owed". The points done by TASK-288 stay done; the finding-text assertions now tell the named refusals from a crash. The remaining test points of TASK-295's reviews are in DEF-0228.
