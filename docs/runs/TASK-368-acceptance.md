# TASK-368: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11840. Not the owner's acceptance. Effect: advisory. Bound to the commit c72b7e961858756ae3302647e2eb67fcd1eb756c on the branch task/TASK-368 (two commits on main f408ecab8d62fad67917ca26acb1ce47abcec2ff: 6ce4d8fd75d4c46479efe40e2d103798cc2c2167 and its mend) and to the contract docs/tasks/TASK-368.yaml (base_commit bacb5b4c11ca26c5d7e34cf3f0ab45b635f04d80). Risk high (src/**, tests/**); owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent's review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the other-model review.

## What the task did
- P4 of DEF-0055: the evaluation counts every decision that sends a task to REWORK after its last approval as a retry used, as execution.rework_count does. Two in a row counted once before.
- P13 of DEF-0059: a task in progress goes on only for the session that holds its lease. Before, another session could get that lease's token, or end the lease.
- In plain words, what follows from P13: a new session cannot take over a held task until the lease is released, or has expired and been removed by writer.expire_leases (execute refuses an expired held lease too, execution.py :279 to :281). Through adapter.start, which always opens a new session, a held task therefore always waits until then; no REPLAN or BLOCKED is recorded for it in that time. aieos launch already stopped at a held task before this one (launcher.py :905 to :907).

## What the runner showed
Task branch: aieos-checks run 52279120261 and aieos-native run 52279120209, success; the read by script ended "mismatches: 0" (87 of 87). G0 scope: task TASK-368, commits 2, paths 8, failures 0. OPS-002 paths: 0 of 8 changed paths are owner-kept. No changed path under .github/.

## Slips and stops of this task
- D-11835 (1): a sentence beside a tool call (transcript line 8234); the git form rev:path typed in a scratch clone, its output sent to a file and not shown.
- D-11836 (6): one `sed -i` on a scratch script; a shell search whose pattern held an interpreter's name (line 9087); the rev:path form in a script draft that never ran.
- D-11838 (2): a second such search (line 9512); two plan displays in messages that held released calls (lines 9342 and 9386).
- D-11839 (1), (2): a sentence beside the first calls of the push chain (line 9684). The text guard refused two calls (lines 9695, 9696), the chain stopped before anything was written, and the push was released again. Counted by script over the session: the text guard refused calls in five messages (lines 683, 3260, 3794, 7065, and 9695 with 9696), and the command guard refused two calls (3515, 6348). What changes: after a notice the first thing sent is the call itself; a remark on what came in waits for the reply that ends the turn.
- One hold: the decision agent's review of the first commit found that a malformed answer of the store was accepted (B1, against AC2). The push was not asked for, and one mend was made. A first draft of that mend still let a row with an odd task id through; the decision agent found it (D-11836) before any commit.

## The criteria
- AC1: met. evaluation.py :377 to :382. test_evaluation.py test_two_rework_decisions_in_a_row_count_twice: 2 retries used, equal to execution.rework_count over the same log.
- AC2: met at the mend. execution.py :290 to :308 and :390 to :393. test_execution.py test_another_sessions_lease_stops_every_decision and test_a_lease_of_the_session_must_be_the_held_one. The first commit did not meet it for malformed answers.
- AC3: met. test_writer_files.py test_a_second_session_gets_no_token_and_the_first_keeps_its_lease, over the real log and store.
- AC4: met, with one sentence of it not exact. The script over the event log on main (sha256 2257644d87f339b6427f74520ffdf6786b1d4a37eea4a961da1b0fcb99fd83fa): 311 tasks, 10 evaluated, 13 stopped, 288 without an approval; retries used, state and setter equal before and after. This log holds no case the mend changes, so it shows no harm and does not show the mend. The decision_replay, replay and conformance tests pass unchanged in the suite. Not exact: "whose writer.start_session refuses an id that exists, so they never go on with a held task". conformance.py passes its own start_session and replay.py its caller's; a new id is not refused there but holds no lease, so the new check stops it; and a replay starts on an empty log and a new store. The conclusion holds.
- AC5: met. The base's 13 failing tests are below, each named or covered by AC5.
- AC6: met. Only the eight files of the write set changed; the suite, one module per run, passes in a clone; the scans, bandit and pyflakes are clean; the branch CI succeeded and names TASK-368. Two sentences of execution.py's limits say less or more than the code does; they are under the findings (R2 U2, W1) and go to DEF-0265.
- AC7: met: the limits are stated below.
- AC8: met. Both briefs ask the four questions of D-11784 (3); both reviews answer no to each. Tests run and skipped are in Evidence.

## Reviews of the evaluated commit
(R1) other_model_review, agent-af279e526bfa2138c, claude-haiku-5-5: 10 findings. (R2) decision_agent_review, agent-a52c26c872bf59576, claude-opus-5-6: no B, 3 U, 8 W. Each names the commit. Neither ran code.
The two reviews of the first commit 6ce4d8fd (agent-ab3df5a4a9e80142e, claude-haiku-5-5; agent-a05184b08c4670e12, claude-opus-5-6) lapsed with the mend. The holding finding was B1 of the second; the Haiku review saw the missing form check and classed it W. The mend refuses any answer that is not exactly {ended, leases} with every row in form, and an ended session.

## One state for each finding
R1 classes points 1, 2, 4 and 5 B, and 3 and 6 U. The classes ruled in D-11840 (3): U: R1 3, R1 6, R2 U1, R2 U2 and R2 U3; no defect: R1 5; W: all the others. The U points get no commit: R1 3 and R1 6 are contract text, R2 U3 is a commit message, the sentence of R2 U1 is outside the write set, and mending the one sentence of R2 U2 would void the suite and both reviews; the next task that changes execution.py takes it (DEF-0265).
- R1 1, R2 W2: an answer with two rows of one task, one of them the held lease, goes on; so does a matching row with another expires_at, or an expired second row. True as a description; AC2 says "one of them", and task_id is the table's primary key (writer.py :185). L-C.
- R1 2, R2 (d) and W1: the session that holds the lease can also be refused for a malformed stored time on another of its tasks, a lock held past 5 seconds, or a root path that cannot be encoded. True, fails closed; the docstring's list is not complete. L-B; the text to DEF-0265.
- R1 3 (U): the contract says "a new read of the store" is not in the task. One more read is made, through an existing function; writer.py is unchanged. The contract is not edited.
- R1 4, R2 W4: adapter.start neither names nor passes on session_held, so stand-ins of its caller are paired with the real reader. True, known; adapter.py is outside the write set. DEF-0265.
- R1 5: AC7's fourth limit is not in a docstring. No defect: AC7 asks for it here. L-D.
- R1 6 (U): AC4's reason; see AC4.
- R1 7: step 2 of execution.py's docstring says "in eventlog.LEASE_KEYS' form"; the full form stands in the readings (:82 to :84). Wording. No action.
- R1 8, R2 W7: the property tests' stand-in gives the lease to any session. L-G.
- R1 9: the mend edits three test docstrings where the brief said two. True; wording only.
- R1 10: Store.grant of test_execution_store.py now also records the owner. The new stand-in needs it; its return value is the same. No action.
- R2 U1: adapter.py :10 to :11 says a lease can be "granted or kept"; through adapter.start none can be kept now. The behaviour follows from AC2; the sentence goes to DEF-0265. L-E states the consequence.
- R2 U2: execution.py :119 to :121 says a store "reached through a link" is refused; a root that is itself a link is accepted (writer.py :992 to :997). It overstates a limit, not a protection. DEF-0265.
- R2 U3: the message of the mend says the first commit took "any answer" that held a matching row; it did not when a bad row stood before the matching one. The message is not rewritten; it is said here.
- R2 W3: launcher.py :211 to :213 is ambiguous on which refusal comes. DEF-0265.
- R2 W5, W6, W8: the new test asserts the reason "lease" and not the finding; it has no row with a bad expires_at, epoch or counter; no test shows a wrong holder with the right session. L-G.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the session is compared, not its holder, and the session id is the caller's word: a wrong holder with the right session goes on. No: the grant ties a session to one holder, and the core's callers open their own session. Not fixed here: writer.session_leases gives no holder, and writer.py is outside the write set.
- L-B: the session that holds the lease can be refused: when the lease changes between the two reads; for a relative or UNC root, a store behind a link below the root, a store that a read-only connection cannot read, a lock held past 5 seconds, a session id that is no plain str, a root that cannot be encoded, or a malformed stored time on another task of the same session. No: each case refuses, nothing is written, and the only caller in src, adapter.start, always opens a new session, so none calls execute for a session that already holds the lease. Not fixed here: the refusals are writer.session_leases' own, and writer.py is outside the write set.
- L-C: the answers of R1 1. No: in each of these answers the held lease itself is among the session's own, so no token reaches another session; and the real store cannot give two rows of one task. Not fixed here: AC2 asks only that one of the leases is the held one.
- L-D: a log written outside the core with two REWORK decisions in a row now replays an old acceptance record with another count; and a higher count can reach the retry limit, and so ESCALATED, sooner. No: that is the count specification 1 asks for, and the log on main holds no such case. Not fixed here: it is what AC1 asks for.
- L-E: the consequence of P13 for a new session, as said in plain words above. No: it is what AC2 asks for, and the launcher stopped there already. Not fixed here: a way to take over a held task needs its own design.
- L-F: the lease can end after the second read and before the return, so a returned token may no longer be held. No: older than this task; one run at a time. Not fixed here: it needs one transaction over the reads and the appends, which is a design of its own.
- L-G: the test points of R1 8 and R2 W5 to W8. No: the unit, store and real-writer tests cover the session comparison. Not fixed here: a test point alone makes no new commit (D-11837 (10)).
Count of accepted limits of this task: 7.

## The base test failures
GOV-003 base tests: 5558 run, 13 failed, in a step that reports and does not fail the run. All 13 were forecast by name before the push:
- test_execution: test_every_stand_in_call_binds_to_the_real_signature (named: the tests of the signatures); test_a_kept_lease_on_in_progress (named itself); test_the_held_lease_gives_in_progress, test_each_malformed_record_is_refused_before_any_release_or_append, test_the_release_comes_before_the_appends, test_a_record_the_writer_would_refuse_is_refused_before_the_release (the order of the calls); test_a_refused_release_stops_with_nothing_appended, test_a_second_append_is_a_duplicate_and_a_rerun_is_refused (the stand-in session_held).
- test_launcher: test_it_equals_what_execute_compares (the stand-in).
- test_execution_store: test_continue_grants_then_a_new_session_keeps_the_lease (named: renamed); test_blocked_from_in_progress_releases_first (the stand-in).
- test_execution_properties: test_a_second_run_appends_nothing_new, test_no_lease_survives_another_outcome_on_in_progress (the stand-in).

## Size
Outside tests 2 files, 59 added and 23 removed lines over both commits: evaluation.py 8 and 7, execution.py 51 and 16. The contract's comment says 37 and 14, the counts of its trial; the mend added the rest, allowed by name in D-11837 (5). Tests: test_execution_store.py 28 and 3, test_writer_files.py 38 and 2, test_execution_properties.py 5 and 1, test_evaluation.py 17 and 0, test_execution.py 67 and 15, test_launcher.py 3 and 1; in all 158 added and 22 removed.

## Evidence
src/aieos_bootstrap/evaluation.py: SHA-256 810a9a7950c49e1c374d1bf46771bc9ef8a9076560640cfd0d246d4e20e3a8bc, 66599 bytes, 1046 lines
src/aieos_bootstrap/execution.py: SHA-256 c3ff1a31e491a52911688159ccc15f2a491728a47cae86dc07bc5ecbb7ea0b2a, 41868 bytes, 695 lines
tests/integration/test_execution_store.py: SHA-256 46b66910700da8fb414eac6f7e195c29708436ba23cadc91c9db17ec9dd29587, 13290 bytes, 239 lines
tests/integration/test_writer_files.py: SHA-256 99c2b8d156a4c51c1a2043dd4baaf7ac4f35c960473239137d38fe369b93643e, 126489 bytes, 2149 lines
tests/property/test_execution_properties.py: SHA-256 17006b4fa4445e48ade3383068f161d0db5d8f7d6e77d80af23133b758d356c0, 10017 bytes, 209 lines
tests/unit/test_evaluation.py: SHA-256 14d9d4e5816a168ad7f65a352892896b4446bdc90fd8bd9e4ba004530ac6fb45, 80791 bytes, 1354 lines
tests/unit/test_execution.py: SHA-256 f1ca833eee52b8df9750c664fdcbd6421cfdef377c8dae6493c7b97f8fed4aa2, 47524 bytes, 825 lines
tests/unit/test_launcher.py: SHA-256 5e6e99ce0e44f876c4d5ee9f66f78e09d074ffede3517f1dcbfa477171095de4, 101975 bytes, 1721 lines
Commit scans (the push check): 181 and 46 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 376, changed paths 8, findings 0; OPS-003: files 376, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0 (PyYAML is this machine's build, not the workflow's file); local G0: commits 2, paths 8, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD c72b7e961858756ae3302647e2eb67fcd1eb756c
GROUP unit: modules 145, tests 4969, modules not exit 0: 0
GROUP integration: modules 56, tests 336, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-368 contract commit f408ecab8d62fad67917ca26acb1ce47abcec2ff base bacb5b4c11ca26c5d7e34cf3f0ab45b635f04d80; G0 scope: task TASK-368, commits 2, paths 8, failures 0; GOV-003 evaluator change: yes (8 of 8 changed paths); OPS-002 paths: 0 of 8 changed paths are owner-kept; INV-001 verdict pass; INV-002 verdict pass; INV-004 verdict pass; deterministic_rule: files 376, changed paths 8, findings 0; OPS-003: files 376, findings 0; conformance base run: outcome pass; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5558 run, 13 failed, tests from bacb5b4c11ca26c5d7e34cf3f0ab45b635f04d80, src from c72b7e961858756ae3302647e2eb67fcd1eb756c; tests run and skipped: unit_test 4969 run, 1 skipped; integration_test 336 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0055: P4 is done. The rest stays: P6 needs a general state projection; P8 needs another event id; P9 is the trailer rule of D-634 and fails closed; the carried limits need the caller's data bound to the contract. State (D-11840 (7)): open, Blocks v0.1: no, scheduled v0.2 or later (concept section 16); the owner re-approves it in the groups of the M8 exit review.
- DEF-0059: P13 is done. The rest stays: P6 and P14 are never given by the real check and writer; P7 is a test point; P8 is a stated crash limit whose recovery needs its own design (DEF-0157). State: the same. The clearer text of specification 3 section 1 ("it" is the session, and a held task waits as said above) goes into the documents commit of the specification revision for DEF-0235 (D-11840 (6)).
- DEF-0265: one dated Log entry: adapter.py :10 to :11 and :25 to :29, launcher.py :211 to :213, t0.py :213, replay.py :78 to :79, execution.py :118 to :121. Text only; status and Blocks unchanged.
- The other items of the contract's list: not taken or not related, for the reasons given there; none changed.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 7 (L-A to L-G). TASK-368 is the fifth and last accepted task of batch 35, whose running total of limits is 16 (2, 3, 2, 2 and 7). The batch count is at the end of this page.

## The landing
By D-11841: one push of the two commits to main, from f408ecab8d62fad67917ca26acb1ce47abcec2ff to c72b7e961858756ae3302647e2eb67fcd1eb756c, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52281971412 and aieos-native run 52281971413, completed, success; the read by script ended "mismatches: 0" (84 of 84 checks). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 4969 run, 1 skipped; integration_test 336 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 73; items that block v0.1: 0.

## The count of batch 35 (master plan section 6 point (6) (c) with revision 24)
Batch 35 is TASK-364, TASK-365, TASK-366, TASK-367 and TASK-368. Its end is the commit that holds this page, so the count was made in a scratch clone on a commit with the same item files; only the end id in the print is that clone's. Command: `timeout 110 python count_batches.py`, the script C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py (SHA-256 d9ec2792a2a4ecbeb090a3e4179035b0659d280cb580813d61e58823a8693404) with its repository line set to the clone. The lines of batch 35:

```
batch 35 (ended): tasks TASK-364 TASK-365 TASK-366 TASK-367 TASK-368
  start 23863915c6f2 end 14358ced7889
  count at start 73; count at end 118 (open 73 + entries 45 + dropped 0); rise 45; rise without entries 0
    new: DEF-0271-aie (open)
    entry: DEF-0024-ci-: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0030-eve: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11777 and D-11778): read ag
    entry: DEF-0030-eve: - 2026-12-28 (session a8e50aac; TASK-364, docs/runs/TASK-364-acceptance.md; decided by: decision age
    entry: DEF-0030-eve: - 2026-12-28 (session a8e50aac; specification 7 revision 44; decided by: decision agent (A41, A51), 
    entry: DEF-0030-eve: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11796, D-11806 and D-11810)
    entry: DEF-0030-eve: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0030-eve: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831 and D-11834): the rea
    entry: DEF-0031-tex: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0055-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0055-the: - 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision age
    entry: DEF-0059-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0059-the: - 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision age
    entry: DEF-0063-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0071-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0076-che: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0077-int: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0078-rel: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0090-a-c: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0092-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0100-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0105-the: - 2026-12-28 (session a8e50aac; specification 7 revision 44; decided by: decision agent (A41, A51), 
    entry: DEF-0105-the: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11796, D-11806 and D-11810)
    entry: DEF-0131-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0132-aut: - 2026-12-28 (session a8e50aac; TASK-365, docs/runs/TASK-365-acceptance.md; decided by: decision age
    entry: DEF-0132-aut: - 2026-12-28 (session a8e50aac; TASK-366, docs/runs/TASK-366-acceptance.md; decided by: decision age
    entry: DEF-0132-aut: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11808): a correction. The e
    entry: DEF-0137-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0139-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0148-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0162-the: - 2026-12-28 (session a8e50aac; TASK-364, docs/runs/TASK-364-acceptance.md; decided by: decision age
    entry: DEF-0165-the: - 2026-12-28 (session a8e50aac; conformance-files revision 18; decided by: decision agent (A41, A51)
    entry: DEF-0165-the: - 2026-12-28 (session a8e50aac; TASK-366, docs/runs/TASK-366-acceptance.md; decided by: decision age
    entry: DEF-0165-the: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11810): two points of gover
    entry: DEF-0165-the: - 2026-12-28 (session 4f6b121c; TASK-367, docs/runs/TASK-367-acceptance.md; decided by: decision age
    entry: DEF-0185-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0187-a-l: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0
    entry: DEF-0194-the: - 2026-12-28 (session a8e50aac; TASK-366, docs/runs/TASK-366-acceptance.md; decided by: decision age
    entry: DEF-0194-the: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11808): does not block v0.1
    entry: DEF-0194-the: - 2026-12-28 (session 4f6b121c; TASK-367, docs/runs/TASK-367-acceptance.md; decided by: decision age
    entry: DEF-0194-the: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0213-a-h: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11785): the design decision
    entry: DEF-0235-a-r: - 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is cha
    entry: DEF-0245-the: - 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11810): slow runs of the gu
    entry: DEF-0245-the: - 2026-12-28 (session 4f6b121c; TASK-367, docs/runs/TASK-367-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-28 (session 4f6b121c; TASK-368, docs/runs/TASK-368-acceptance.md; decided by: decision age
```

By revision 24 an entry counts only if it records a new finding, and in doubt it counts. Of the 45 entries 12 count: DEF-0030 one (the corrected citation, in doubt); DEF-0132 two (the page of TASK-365; the correction of D-11808); DEF-0162 one (TASK-364, its point (v)); DEF-0165 three (TASK-366, D-11810, TASK-367); DEF-0194 two (TASK-366; TASK-367, in doubt); DEF-0245 two; DEF-0265 one. 33 do not count: the 21 entries of D-11831 (each says "No new finding"); DEF-0030 four; DEF-0105 two; DEF-0132 one (its closing); DEF-0165 one (conformance-files revision 18); DEF-0194 one and DEF-0213 one (rulings of D-11808 and D-11785); DEF-0055 one and DEF-0059 one (P4 and P13 done).
So the rise is 12 (73 at the start; 73 open plus 12 entries at the end; dropped 0). The 16 accepted limits of the batch are left out (revision 14). DEF-0271 was opened and DEF-0132 closed as done in the batch. DEF-0132 was open since 2026-11-06, so by revision 22 its closing counts toward batch 26, whose remaining figure falls from 17 to 16. Owed in all: 152 less 1, plus 12, is 163, against 73 open. The rise is due; because more is owed than items are open, the roadmap orders the tasks (revision 24), and the shortfall is shown to the owner at the M8 exit review.
