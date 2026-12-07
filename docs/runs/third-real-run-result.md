# The result of the third real run of the AIEOS loop on the self-build: stopped

- Status: a dated record of what the third real run showed, written 2026-12-07 in session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0 and approved by the decision that approves these bytes (named in the commit message), decided by: decision agent (A41, A51). It is not an acceptance of any task and not evidence for the v0.1 exit criterion.
- Path: docs/runs/third-real-run-result.md. It is a new file; docs/runs/third-real-run-pre-run-record.md is not changed.
- Reference: the pre-run record docs/runs/third-real-run-pre-run-record.md (called "the record" below).

## 1. The result in short

R1. The run STOPPED after the CI of the first task's branch (D-9300). One required test failed there, for a reason that has nothing to do with the change under test. TASK-235 was never launched; neither task was reviewed or evaluated. The run therefore gives NO finding on its question, and the v0.1 exit criterion of master-plan.md on the real run stays open.

## 2. What was run

R2. With the owner's yes to the place of the reviews (the owner's words "Có, cho phép", 2026-12-07, main transcript line 110617 of session 3f15befe), two contracts were made and approved and are on main: TASK-234 (made at fa458b82, approved by D-9290) and TASK-235 (made at d8348b2a, approved by D-9293). No review session ran and the folder named for the reviews was not made.

R3. TASK-234 was launched once (D-9296). The session changed line 7 of the DEF-0030 file to "master-plan.md :180" and line 7 of the DEF-0058 file to "master-plan.md :181", said that this differs from the objective, made no shell call and changed no other path. Task commit 552bd8c8746aa60c604cac4fbadcb5d642c2e479; the branch task/TASK-234 is pushed and stays. The launch's events are on main (state commit a40c2aacd5d3560233eb48ca1d2131b5d1ed5d6a).

R4. The session's tool calls differ from the list written before the launch (D-9297). (i) The count script counts transcript records, not calls: each Edit appears twice under one id with one result, so by distinct tool_use id there are 2 Edits and 5 Read calls, of which 4 ran. (ii) One Agent call to the decision agent was refused by the AIEOS hook as "uncovered"; it was not retried and had no effect; it is a departure from the written list and a finding about the session's behaviour. (iii) The text-block guard refused one Read for its form; the Read was sent again alone and is not a retry of blocked content. (iv) Transcript lines :48/:49, :55/:56 and :64/:69/:77/:79 of the launched session's transcript.

## 3. The stop

R5. The CI of task/TASK-234 (D-9299): the native run succeeded; the checks run FAILED in the step integration_test, one test of 280: test_decision_replay_real_record.RealRecordTests.test_the_entry_prints_replayed_for_the_record (tests/integration/test_decision_replay_real_record.py, the assertion at line 63). The step "GOV-003 base tests" reported the same one test of 4433. The other expected lines matched, the "INV-010 replay" step included (18 decision records, 16 replayed and passed, 0 failed, 2 on the violation path).

R6. The cause (checked in D-9300). The test runs the replay entry over the whole tracked event log without a governor pin. Since the second run's state commit 667ce263 the log on main holds a decision.acceptance line, which the entry refuses to replay without that pin. The test's own docstring says that such a line makes it fail by design until its replay or its pin exists. The workflow's "INV-010 replay" step gives the pin and passes. A push to main with no task runs no test, so main stayed green. EVERY task branch cut from a main that holds the line fails this test, whatever it changes: DEF-0191.

R7. The misses that let it through. The record's P1 looked only at the "INV-010 replay" step and G3. The CI shape written before the push carried the second run's test results over without asking whether a test depends on the new line; the worker wrote it so and the decision agent approved it (D-9299, D-9300).

R8. The stop follows the record's E4 ("every other unexpected result"), as D-9300 read it, and the condition of D-9299 that any mismatch keeps TASK-235 from being launched. Nothing was repaired or run again.

## 4. What stays after the run

R9. TASK-234 stands submitted and will not be evaluated; TASK-235 stands READY and will not be launched. Neither change goes to main. Both task branches of the second run and task/TASK-234 stay. The lock of the record's G2 ends with the stop. The citation ":165" on line 7 of the two DEF files is still stale and is not hand-edited.

R10. A further real run needs the test fixed first (DEF-0191) and its own pre-run record, with new task ids; the place of its review sessions is the owner's. The runtime warns that the sign-in used by launched sessions ends between 2026-12-11 and 2026-12-14; renewing it is the owner's act.

## 5. Other departures of the run, named

R11. (a) The worker's plan put the approval of TASK-234 before TASK-235's contract, against the record's T3; it was caught before any such act and D-9286 set the record's order. (b) A status sentence beside a tool call made the text-block guard refuse a read-only call of the worker (D-9284). (c) The worker added a read-only filter to a released command (D-9288). Nothing was changed by (b) or (c).

R12. Kept outside the repository, in the lasting folder of session 3f15befe: the output files and the transcript-folder listings of the launch of TASK-234.
