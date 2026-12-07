# DEF-0191: the real-record replay test fails once the log holds a decision.acceptance line

- Status: done
- Opened: 2026-12-07 (../History/2026-12/2026-12-07-2300-m8-third-real-run-stopped-3f15befe.md)
- Deferred by: decision agent D-9300.
- Decision group: A (a test of the self-build).
- Blocks v0.1: yes (every task branch's CI fails until it is fixed, so no self-build task can pass its checks and no further real run can be made)
- Scheduled in: M8, the next self-build task

## What
tests/integration/test_decision_replay_real_record.py, test_the_entry_prints_replayed_for_the_record, runs decision_replay.main over the whole tracked event log with the engine pin and no governor pin, and expects exit 0. The log on main holds a decision.acceptance line (TASK-233's, line 113, on main since 667ce263), which the entry does not replay without --governor-pin, so it exits 1. The workflow's "INV-010 replay" step gives the pin and passes. The test's docstring names this case as failing "by design until its replay or its pin exists".

Found by the CI of task/TASK-234 (D-9299, D-9300): one failure in integration_test and one in "GOV-003 base tests", the same test.

## Why deferred
It was found inside the third real run, which stopped on it. The fix changes tests/ and is a task of its own with its own contract.

## Resume when
Now, as the next self-build task. D-9300 C4 sets what its contract must hold: it names its method; it states, with evidence, whether the integration_test step's checkout holds the commit that line 113 evaluates (refs/heads/task/TASK-233); it does not weaken the test silently (asserting on decision.execution records alone is a loosening, to be named as one, with the "INV-010 replay" step as the remaining check of the whole log); and it states before its push that its own branch CI runs the fixed test. The "GOV-003 base tests" step runs the base's tests against the change, so it still reports the old test as failed for that task.

## Depends on
Nothing.

## Log
- 2026-12-07: opened.
- 2026-12-07 (session 3f15befe; TASK-236, accepted at D-9317, commit 6a4bbd8e3fb5fbde92757114f2dd2570c96a3e12, docs/runs/TASK-236-acceptance.md; task branch CI runs 47759520488 and 47759520458 success): done. The test gives the replay entry the governor pin and asserts the acceptance record is replayed; exit 0 over the whole log is still required, so nothing is loosened.
