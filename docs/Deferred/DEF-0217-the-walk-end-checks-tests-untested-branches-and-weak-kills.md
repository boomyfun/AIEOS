# DEF-0217: the walk-end check's tests: untested branches and weak kills

- Status: open
- Opened: 2026-12-12 (docs/runs/TASK-287-acceptance.md; reviews R1 8, 9, 10 and 12 and R2 F2, F3 and F5; D-10313, D-10315)
- Deferred by: decision agent (A41, A51), D-10315 and the decision that approves the records commit
- Decision group: A (tests)
- Blocks v0.1: no (test strength of fail-closed branches; no wrong result is shown)
- Scheduled in: the next task contract after TASK-287, with DEF-0215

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
