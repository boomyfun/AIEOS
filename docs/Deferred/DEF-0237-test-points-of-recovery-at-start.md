# DEF-0237: test points of recovery at start: no real store write, a weak non-list assertion, and seven callees checked

- Status: open
- Opened: 2026-12-18 (docs/runs/TASK-302-acceptance.md; TASK-302's reviews; D-10742 (4), D-10749)
- Deferred by: decision agent (A41, A51), D-10742 and D-10750
- Decision group: A (tests of launcher.py and tests/integration, class high)
- Blocks v0.1: no (test strength; recovery's store writes are tested by the watermark integration test of TASK-300)
- Scheduled in: v0.2 or later (concept section 16): test strength only

## What
- TASK302RealRecovery uses an in-memory log and a root with no store: the store's creation, the read-back after appends and recovery's expiry are not exercised through launcher.start; HEAD is fixed at f216376e.
- test_findings_that_are_not_a_list_give_no_line_and_no_refusal asserts only that the reason is not "recover" and that no "recover: " line stands, not that recovery is taken as recovered.
- "Nothing follows" a non-mapping answer or a raise is checked for seven callees (expire, read_declaration, read_log, start, start_session, grant, end), not append, held, release, check or end_session.

## Why deferred
A real store needs a temporary root, which the deterministic rule allows only in the writer test modules, outside TASK-302's write set; the other two points change no behaviour.

## Resume when
At the next task contract whose write set holds tests/unit/test_launcher.py, tests/integration/test_writer_files.py or a new integration module with a temporary root.

## Depends on
TASK-302 (done).

## Search before opening (rule 19 B5c)
Run as in DEF-0233, with the pattern `real store|TASK302RealRecovery|tempfile|nothing follows`:
```
docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md:47
docs/Deferred/DEF-0061-the-review-findings-and-limits-carried-from-task-034.md:36
docs/Deferred/DEF-0087-the-findings-and-limits-carried-from-the-reads-table.md:14
docs/Deferred/DEF-0092-the-findings-and-limits-carried-from-task-072.md:20
docs/Deferred/DEF-0092-the-findings-and-limits-carried-from-task-072.md:39
docs/Deferred/DEF-0095-the-handoff-file-of-the-claim-tools-for-the-launcher.md:31
docs/Deferred/DEF-0166-the-points-left-after-task-192-two-review-nits-and-no-ci-test-reads-real-git-tree-output.md:14
```

## Log
- 2026-12-18: opened (D-10742, D-10749, D-10750).
- 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: decision agent (A41, A51), D-10778): partly done: (2) by the expire-count assertion; (3) for append, held, release and end_session. Open: (1), the store is created by the test (writer.open_store), not through launcher.start; (3) for check, which cannot fail while launch stubs start. Status open, 'Blocks v0.1: no' and 'Resume when' unchanged.
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11090): not done. Its Resume-when is met, since TASK-316's write set holds tests/integration/test_writer_files.py; not taken, reason (3): its point (3) for check needs a design, since check cannot fail while launch stubs start, and its point (1) alone would not close the item (scope316d.md section 4, pinned in the acceptance; the logic of D-11066 (2) (a)). Open: (1), the store is created by the test, not through launcher.start; (3) for check. Status, Blocks and Resume-when are unchanged.
- 2026-12-24 (session a8e50aac; docs/runs/TASK-339-acceptance.md; decided by: decision agent (A41, A51), D-11459, recorded under D-11463): R2 U1 of TASK-339: the docstring of class TASK339StoreCheck in test_writer_files.py says only the Git reader and the base read are stood in; some of its tests stand in read_sessions, read_log or STORE_NAME. Blocks v0.1: no.
- 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision agent (A41, A51), D-12075 and D-12076): three points on tests from the reviews of TASK-386. (1) tests/integration/test_startup_repo.py looks for a commit with no parent in the answer of the one read, not in what the walk took, so a walk that stops before the root could pass there. (2) No test gives the one read a history with a merge; this repository holds none, other projects do. Tried once in scratch with the real Git on a made-up history (22 commits, 5 merges and up to 3 parents): equal to the walk that reads each commit alone. (3) No test gives it a commit that is proved and then refused as out of form. Due, beside "Resume when": when startup.py or tests/integration/test_startup_repo.py is next changed, at the latest with task 4 of piece B. Status and Blocks v0.1: no are unchanged.
- 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision agent (A41, A51), D-12190; landed at D-12191): the three points of the entry of 2026-12-31 on TASK-386 are done: the test on this repository looks at what the walk took, and a history with a merge and a commit that is proved and then out of form have a test each. Still open: point (1) of the first list, which alone would not close the item, and its point (3), which needs a design. Status and Blocks v0.1: no are unchanged.
