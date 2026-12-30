# DEF-0275: the replay test of the real record nears the local 110 second cap again, and its work grows with every decision record

- Status: done
- Opened: 2026-12-30 (D-11981 (3); D-11983 (7))
- Deferred by: decision agent (A41, A51), D-11983
- Decision group: A (a test-time matter; nothing is placed or measured here)
- Blocks v0.1: no (CI runs the test with a longer limit, and it ended ok there on main at 561dded2)
- Scheduled in: v0.2 or later (concept section 16): before the next task that changes src or tests, at the latest before the first code commit of piece B of `docs/plan/v0.2-plan.md`

## What
The condition of DEF-0266 (done) has come back. `tests/integration/test_decision_replay_real_record.py` replays every
decision record of the project's log. Its 8 tests, run alone or in a suite on this machine, took between 26 and 79
seconds with 35 records (12 runs) and between 57 and 76 seconds with 37 records (4 runs). In one timed replay of the 37
records 60 of 65 seconds went to 1656 starts of Git. So most of the spread is the machine, and a smaller part is growth:
the two newest records took about 1.8 and 0.5 seconds of that run.

TASK-346 made each module read an equal Git object once. What is left grows with the records, and nothing bounds it.

If nothing is done, a local run of this module passes the cap on a slow day, the suite then gives no result for it, and a
code commit waits. No wrong change passes by it.

## Why deferred
It needs a change of a test module or of the replay entry, and no such change is near: the third launch of piece A
changes no code.

## Resume when
The next task that changes src or tests is prepared, or a local run of this module ends at the cap.
A time-out at a closing is a stop and is not run a second time. Two ways are named and none is chosen: the whole-log
replay is split over two modules, or the replay starts Git fewer times. Every record stays replayed in either.

## Depends on
Nothing. Related: DEF-0266 (done), DEF-0161 (done), DEF-0233 (the recovery of a start grows with the history).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, ignoring case, pattern `replay_real_record|110 second|110-second|110 s cap|time limit|slow|takes longer|cap of a`:
hits in DEF-0052, 0112, 0137, 0139, 0151, 0161, 0191, 0210, 0221, 0222, 0233, 0245, 0265 and 0266. DEF-0266 is the same
finding and is done; DEF-0161 is the time of a CI step and is done; DEF-0233 is another program; DEF-0245 lists two
modules that ended at the cap once, among the stops of one session. No open item is about the time of this module.

## Log
- 2026-12-30: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-11983 (7) and D-11984).
- 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by: decision agent (A41, A51), D-11987 and D-11993): newer times of the module on this machine, its 8 tests ended OK each time: 50.926, 46.082 and 45.466 seconds with 37 records, in the suites of 2026-12-30, and 31.933 seconds with 39 records in the trial of this closing. All four lie below the 57 to 76 seconds named above for 37 records, so they speak for the load of the machine more than for growth. "Why deferred" names the third launch of piece A as the next work; it has run, so a change of code may come sooner now. On a slow day the time can near the cap all the same, and the due date stands: before the next task that changes src or tests, at the latest before the first code commit of piece B. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-30 (session 4f6b121c; TASK-381, docs/runs/TASK-381-acceptance.md; decided by: decision agent (A41, A51), D-11996, D-12001 and D-12002; landed at D-12003): done, by the first of the two ways: the replay of the whole log is split over two modules, tests/integration/test_decision_replay_real_record.py and tests/integration/test_decision_replay_real_record_2.py. At f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08 they took 19.362 and 13.668 seconds with 18 records each. The times vary from run to run with no known cause: with one planted fault the first took 61.446 seconds in one run and 24.358 in another. The time still grows with the records, and nothing warns before the cap is near; the docstring of the second module says how a third is made. Every record stays replayed, and a whole replay at a closing needs the OK of both modules at the same commit. Before a module is added, renamed or edited, the point of this task on DEF-0137 is read: a file whose name is no module name is counted and not run.
