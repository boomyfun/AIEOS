# DEF-0266: one replay test is at or past the local 110 second cap of a Python run

- Status: done
- Opened: 2026-12-24 (session a8e50aac; docs/runs/TASK-337-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11431 and D-11438 (6), recorded under D-11439
- Decision group: A (a test-time matter; nothing is placed or measured here)
- Blocks v0.1: no (CI runs the test with a longer limit, and it ends ok there)
- Scheduled in: v0.2 or later (concept section 16): only the time of a local test run; CI gives this test's result, and no check, governor result, record or secret depends on the local run (master plan section 6 point (6) (g))

## What
Observed in session a8e50aac, 2026-12-24, on the code of TASK-337's work:
- tests/integration/test_decision_replay_real_record.py, the whole module at the base: 8 tests OK in 107.9 seconds.
- Later the same day the module ended with exit 124 in two whole suite runs, and test_the_entry_prints_replayed_for_the_record alone ended with exit 124 on a clean base clone.
- At one code commit of TASK-337 the whole suite ran the module to the end (integration 312, all exit 0).
- At the accepted commit the local whole suite ran the other modules, and this module ended with exit 124 and ran none; the branch CI of that commit ran the test to ok.

So the time varies around the cap, and a local whole run of the suite can fail to give a result for this test.

## Why deferred
It is not in TASK-337's write set.

## Resume when
A local run cannot give this test's result where no CI run stands in for it, or the next change of that test module or of the replay entry.

## Depends on
Related: DEF-0161 (the CI base-tests step's time), TASK-337.

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `test_decision_replay_real_record|test_the_entry_prints_replayed_for_the_record|110 second|110-second|110 s cap|time limit`: 16 lines in DEF-0052, 0112, 0137, 0139, 0151, 0161, 0191, 0210, 0221, 0222, 0245 and 0265. By their shown lines none records that the local run of this test nears or passes the cap (DEF-0161 is the CI base-tests step, DEF-0191 the log holding an acceptance line, DEF-0221, 0222 and 0265 the module's engine and texts).

## Log
- 2026-12-24: opened (D-11431, D-11438 (6), recorded under D-11439).
- 2026-12-24 (session a8e50aac; decided by: decision agent (A41, A51), D-11456, recorded under D-11463): the same condition in a second module. While TASK-339 was built, one local whole run of the suite ended tests/integration/test_decision_replay_historical_record.py with exit 124 and ran none; run alone on the same clone it passed, 2 tests in 59.769 s, while another suite was running beside it. No new item. Status, Blocks and Resume when are unchanged.
- 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision agent (A41, A51), D-11550 and D-11552): done. Each of the two replay test modules makes an equal Git read once; alone, on this machine, they ended in 22 s (8 tests) and 15 s (2 tests), and the whole suite gave a result for both (TASK-346, AC1 to AC3).
