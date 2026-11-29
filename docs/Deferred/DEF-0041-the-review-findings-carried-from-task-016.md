# DEF-0041: TASK-016's non-blocking review findings in the writer and its tests

- Status: done
- Opened: 2026-10-11 (decision file D-414)
- Deferred by: decision agent (A41, A51), D-414 (TASK-016 accepted with these recorded, no fix in that task; finding (c) also carried as a requirement).
- Decision group: A (code, test and wording within the self-build).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: M8, the state-module fix task (eventlog, recovery, writer, gitread, startup), before the M8 exit review

## What
- (a) tests/unit/test_writer.py: the failed read-back (AC2, AC10) is tested only through the private `_append_line`, and the file's bytes after the raise are not asserted, so "repairs nothing" holds by reading of the code, not by a test.
- (b) src/aieos_bootstrap/writer.py: append_event creates `<root>/.aieos/` before eventlog.append decides, so a refused first append leaves an empty folder (allowed by AC1's "when absent"); move the creation after the decision, or say so in the docstring.
- (c) writer.py: a caller-given epoch reused for a recreated store would repeat the fence's tokens; the docstring does not say so. Also a requirement on the contract of the first task that calls the store (DEF-0030; D-414): never give an earlier store's epoch to a recreated store.
- (d) writer.py: a symlinked `.aieos/` or `.aieos/local/` resolves outside the root; not a stated limit.
- (e) tests/unit/test_writer.py: R8's scan covers open, `.open`, `.connect` and the directory string only, and the imports only of writer.py; its allow-list names json, which writer.py does not import.
- (f) tests/unit/test_writer.py: the tables test compares with the module's own constant TABLES, not a literal.
- (g) tests/property/test_writer_properties.py: bare `assert` (no-ops under -O); no expiry or session end in the random sequences.
- (h) tests/unit/test_writer.py: untested: an expired, unremoved lease giving "held"; start_session and end_session raising when no store exists.
- (i) writer.py docstrings: WriteResult.refusal ("the findings say why" holds only for a fence refusal); held_lease "reads only" while it takes BEGIN IMMEDIATE; held_lease and grant_lease do not say an expired, unremoved row counts as held; append_event does not say a store with other tables raises.
- (j) writer.py: a crash between the store file's creation and its first COMMIT leaves a file that every later call refuses (fail closed); not in the docstring.

## Why deferred
D-414: none lets anything be written on a refusal or a token repeat inside one store; all five reviews pass with no weakening; a fix would have meant a second task commit, a push and new reviews or the decision agent's reading for test depth and wording.

## Resume when
The next task that changes src/aieos_bootstrap/writer.py or its test modules; (c)'s requirement at the contract of the first task that calls the store.

## Depends on
TASK-016 accepted (done, D-414).

## Log
- 2026-10-11: opened (decision file D-414).
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled (c)'s docstring half, epoch reuse (src/aieos_bootstrap/writer.py:355-357), (f) (tests/unit/test_writer.py:215), (h) (test_writer.py:353, :377), (j) (writer.py:357-359), (b) by the docstring alternative that DEF-0041 :10 names (writer.py:267-270; the code move is not made), (e) in part (test_writer.py:445), (i) in part (writer.py:269-270, :539-541); open (a), (d), (e) the R8 scan (test_writer.py:441), (g) (tests/property/test_writer_properties.py:60-61), (i) WriteResult.refusal (writer.py:132) and grant_lease (writer.py:432); (c)'s requirement on the contract of the first task that calls the store (DEF-0041 :11) stays as written. Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 1, decision D-5264): read in full; the event occurred: writer.py was changed by TASK-115 (ba83811) and TASK-117 (7253aa9) and test_writer.py by TASK-117, after the Log's last line of 2026-10-30, and those tasks did not take the items; open per the Log of 2026-10-30: (a), (d), (e) the R8 scan, (g), (i) WriteResult.refusal and grant_lease; (c)'s requirement stays a requirement on the contract of the first task that calls the store (DEF-0030). State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the state-module fix task (eventlog, recovery, writer, gitread, startup), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): stays in M8 under point (6) (f): point (c) names a caller-given epoch that would repeat the fence's tokens, a wrong result of a check (the item cites writer.py :355-357). Schedule unchanged.
- 2026-11-27 (session 228f426b; TASK-170, accepted at D-7691, commit 774dfe2131cf4d8e782a2f96e47ff32de5376c86, docs/runs/TASK-170-acceptance.md; main CI runs 46035776931 and 46035777090 success): a dated entry under master plan section 6 point (6) (a): what: recovery.trailers reads "AIEOS-Task:<id>" with no space after the colon, and a value with a trailing carriage return, which the CI's rule (aieos-checks.yml:271) does not read; what goes wrong if it is not done: a commit can pass CI as "no task" while the log records a task.submitted or an unfenced write for it; the task that resolves it: the state-module fix task already scheduled there, aligning recovery's reading with the CI's rule or giving a finding; Resume when: that task, or the next change of recovery.trailers or of the CI's trailer rule; the schedule and Blocks v0.1: no are unchanged, because no accepted task has such a trailer and CI's evidence is read at each acceptance. Status unchanged.
- 2026-11-29 (session 228f426b; TASK-183, accepted at D-8025, commit 264e2de9e9ac130d7709cbaf9b37e28e678daa70, docs/runs/TASK-183-acceptance.md; main CI runs 46215789111 and 46215789166 success): closed, done, point by point (D-7753 Q0). (a), (d), (e) the R8 scan, (g), (i) WriteResult.refusal and grant_lease, and the entry of 2026-11-27 done: tests/unit/test_writer.py :153, :441, :514, :1037, :1043, tests/property/test_writer_properties.py :115, src/aieos_bootstrap/recovery.py :109, tests/unit/test_recovery.py :159. (c)'s requirement is carried by DEF-0030 (:28, :46). (b), (f), (h), (j) and the parts TASK-102 settled were not open. Limits L1 to L3 and the readings are in that acceptance. L1: gitread.trailers and scope_reconcile read the last paragraph only, so they can take a commit for one task that the CI refuses; Blocks v0.1: no, because the CI refuses such a push and recovery gives no task for it; not fixed here, because scope_reconcile.py is forbidden by the contract; also noted on DEF-0061.
