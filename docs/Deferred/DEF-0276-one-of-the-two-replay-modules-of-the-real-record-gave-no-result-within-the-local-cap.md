# DEF-0276: one of the two replay modules of the real record gave no result within the local cap, and nothing says when a further part is due

- Status: done
- Opened: 2026-12-31 (D-12063 (3); D-12067 (5))
- Deferred by: decision agent (A41, A51), D-12067 and D-12071
- Decision group: A (a test-time matter; nothing is placed or measured here)
- Blocks v0.1: no (CI runs the modules with a longer limit, and they ended ok there; no wrong change passes by it)
- Scheduled in: TASK-386, before or in the next code commit (step 2 of the order in `docs/plan/v0.2-plan.md` section 3)

## What
The condition of DEF-0275 (done) has come back. TASK-381 split the replay of all decision records over two modules, and
on 2026-12-31 the first of them, `tests/integration/test_decision_replay_real_record.py`, gave no result within the
110 seconds of one local program run, in a scratch suite. It had printed nothing, so not even its first test had
ended; whether it was slow or stuck is not known. Alone in the same copy it then took 45.935 seconds.

Times of that day on this machine, in seconds, the first module and the second: 51.476 and 48.116, and 52.295 and 39.272, in two whole
suites; no result and 23.282 in the suite above. At TASK-381 they had taken 19.362 and 13.668 (DEF-0275).

The work grows with each decision record, and nothing says at which time a further part is made.

If nothing is done, a local suite gives no result for this module on a slow day, and the task that waits for the suite
waits too. No wrong change passes by it.

## Why deferred
It needs a change of the test modules, and the next task that changes code is TASK-386, which takes it.

## Resume when
Now: TASK-386 is prepared. It is closed only when a third part stands on main and the text of these modules names the
figure at which a fourth is made. The figure ruled on is 60 seconds or more for one part in a suite.

## Depends on
Nothing. Related: DEF-0275 (done), DEF-0266 (done), DEF-0137 (its point on the names of these modules, a criterion of
its own in the contract that adds one), DEF-0233 (the walk of a start, another program).

## Search before opening (rule 19 B5c)
git grep over docs/Deferred, ignoring case, pattern `replay_real_record|110 second|110-second|110 s cap|time
limit|slow|takes longer|cap of a`: hits in 15 items: DEF-0052, 0112, 0137, 0139, 0151, 0161, 0191, 0210, 0221, 0222,
0233, 0245, 0265, 0266 and 0275. DEF-0275 is the same finding and is done, as is DEF-0266 before it; DEF-0161 is the
time of a CI step and is done; DEF-0233 is another program. No open item is about the time of these modules.

## Log
- 2026-12-31: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-12067 (5) and D-12071). A scratch trial with three parts took 36.531, 34.903 and 13.950 seconds in one suite.
- 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision agent (A41, A51), D-12071, D-12073 and D-12076; landed at D-12077): done. A third part of the replay stands on main, tests/integration/test_decision_replay_real_record_3.py, and the docstring of the second module names the figure at which a fourth is made: one part takes 60 seconds or more in a suite on the machine that has the cap. The three parts took 30.328, 18.735 and 14.146 seconds in the suite at the accepted commit. No test measures a time, so a person reads the figure in the times of a suite. A correction of the contract of TASK-386, which is not edited: its line BASE TESTS expected test_the_parts_together_are_every_record of two modules to fail. They do not, since the workflow's step takes away tests/ wholly before it lays the base's tests in its place; the other six tests named there failed, and no other.
