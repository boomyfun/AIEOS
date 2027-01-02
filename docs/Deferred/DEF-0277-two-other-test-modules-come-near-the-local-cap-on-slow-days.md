# DEF-0277: two other test modules come near the local 110 second cap on slow days

- Status: open
- Opened: 2026-12-31 (docs/runs/TASK-386-acceptance.md; D-12075 (6))
- Deferred by: decision agent (A41, A51), D-12075 and D-12076
- Decision group: A (a test-time matter; nothing is placed or measured here)
- Blocks v0.1: no (CI runs the modules with a longer limit, and they ended ok there; no wrong change passes by it)
- Scheduled in: the next task that changes tests or code (step 3 of the order in `docs/plan/v0.2-plan.md` section 3)

## What
One local program run has 110 seconds on this machine. Two test modules that TASK-386 does not touch came near it in
the suites of 2026-12-31, in seconds:

- `tests/unit/test_writer.py` (251 tests): 94.754 in the suite at the accepted commit of TASK-386. In the 34 scratch
  suites since the evening of 2026-12-30 that were read it took 43.332 to 101.948; in each of the 10 from 02:38 of
  2026-12-31 on it took 91.076 or more, and most of those before it took less than half of that.
- `tests/integration/test_decision_replay_historical_record.py` (2 tests): 51.452, 37.847 and 90.328 in the three suites of the
  code commit of TASK-386, and 16.412 to 61.428 in the earlier ones that were read. On 2026-12-24 it once gave no
  result within the cap, and then took 59.769 seconds alone (DEF-0266).

In the same suites the first replay module, still with two parts, once took 90.704 seconds (DEF-0276, done). Most
modules got slower together: the sum over all modules went from 338.2 to 537.9 seconds between two suites of one day.

**Where the time of the first module goes** is known. Alone, with nothing beside it, it took 95.861 seconds, and 68.801
of them in the five tests of one class, R21TheReviewPoints. Four places in the file lay down some 10,000 rows each
time through a test connection that ends a transaction with every row, about 50,000 in all, and each waits for the
disk. In a scratch copy with one transaction around each of the four inserts, 8 added lines, the same 251 tests ended
ok in 9.506 seconds. Why the disk or the machine is slower on some days is not known.

**Where the time of the second module goes** was measured once, at the accepted commit of TASK-386, each test alone in its own process with no other heavy run beside it: 25.728 seconds for the first test and 0.584 for the second. The first replays 18 records of the older engine, the longest in 2.31 seconds, with 1136 starts of Git that take 23.658 of its seconds; 1126 answers are kept, so hardly a read is made twice. Two runs, one for each test, would mend nothing.

If nothing is done, a local suite gives no result for one of the two on a slow day, and the task that waits for the
suite waits too. No wrong change passes by it.

## Why deferred
Neither module is in the write set of TASK-386, and its reviews are bound to its commit.

## Resume when
Now: at the contract of the next task that changes tests or code. It takes the one transaction in the four places of
`tests/unit/test_writer.py`, which is a criterion of TASK-387. For the second module no small way was found (D-12077 (7)): what would help is a
second module that replays half of its records, as the parts of the replay do. That is weighed when the module is next
changed or gives no result in a suite again. The item is closed when the first change is on main and each run of the second module stays under 60 seconds in a whole suite.

Ways that were weighed and not needed for the first module: a run in two halves by whole classes, which leaves the
class above in one half; some classes moved into another file; a new file. The last one needs a change of the list
WRITER_TESTS in the workflow, since only the files of that list may make temporary folders and open files; and
tests/unit/test_handoff_file.py reads one class of the module by the file's name.

## Depends on
Nothing. Related: DEF-0266, DEF-0275 and DEF-0276 (all done; the replay modules), DEF-0233 (the walk of a start,
which TASK-386 made short), DEF-0161 (done; the time of a CI step).

## Search before opening (rule 19 B5c)
git grep over docs/Deferred, ignoring case, pattern `test_writer([.]py|\b)|replay_historical_record|110 second|110-second|110 s cap|time limit|slow|takes longer|cap of a`:
hits in 19 items: DEF-0041, 0052, 0087, 0092, 0098, 0110, 0112, 0123, 0139, 0151, 0161, 0210, 0222, 0232, 0233, 0245, 0266, 0275 and 0276. DEF-0266, 0275 and 0276 are the same kind of finding on the replay modules, and are done or
done with TASK-386; DEF-0266 names the historical module once. DEF-0041, 0087, 0092, 0098, 0110, 0123 and 0232 name test_writer.py for what it
tests, not for its time. DEF-0233 is another program. No open item is about the time of these two modules.

## Log
- 2026-12-31: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-12075 (6), D-12076 and D-12078).
- 2026-12-31 (session 4f6b121c; TASK-387, docs/runs/TASK-387-acceptance.md; decided by: decision agent (A41, A51), D-12078 and D-12085; landed at D-12086): the first module is done: tests/unit/test_writer.py has one transaction around each of the four inserts and took 10.205 seconds in the suite at the accepted commit, with the same 251 tests. The second module took 41.654 seconds there, so it stayed under 60. The item stays open for it, as "Resume when" says. The three parts of the replay (DEF-0276, done) took 44.087, 36.370 and 29.962 seconds; a fourth part is due when one of them takes 60 or more. Status and Blocks v0.1 are unchanged.
- 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12144 and D-12145): a third module met the cap: tests/property/test_runner_properties.py (8 tests) gave no result within the 110 seconds in the whole run at 03f0cccac4ea0a4c134f753468d789c7c4fc0b61 in the second folder. Its print holds six dots and no failure. Repeated once, alone, in a new clean clone of the same commit with the same limit, it passed: 8 tests in 21.563 seconds. So one module ran out of time in the whole run and passed in one repeat, alone. Of 187 kept prints of this module it is the only one without a result, and none of the other 186 took 27 seconds or more. While it ran, Windows was installing an app update; that this was the cause is a guess. A second time-out of this module is a stop, and its cause is then looked into. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; decided by: decision agent (A41, A51), D-12203 (5), D-12205 (5) and D-12215 (5)): the split of slow test modules goes into the contract after TASK-401, and this date does not move again. Three places are meant: a fourth part of the replay of the real records (tests/integration/test_decision_replay_real_record.py and its further parts); a second module for half of the records of tests/integration/test_decision_replay_historical_record.py; and tests/integration/test_base_inputs_repo.py, where the contract measures where the time goes and says whether it is split or stays, with the reason. Each of them gave no result within the limit in a whole run of TASK-399 on a slow day and passed alone; the cause is not known. Test modules alone change; the same tests and the same records are shown by machine; no replay is left out or made smaller, and no time limit is raised. If a slow module gives no result in a run of TASK-401, that goes to the decision agent at once. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; TASK-401, docs/runs/TASK-401-acceptance.md; decided by: decision agent (A41, A51), D-12220; landed at D-12221): no slow module ran out of time in a run of TASK-401. In its suite, one module after the other, the three parts of the replay of the real records took 17.198, 11.850 and 10.043 seconds and the historical module 17.855. With six modules at once, in the trial before the commit was taken, they took 77.129, 55.382, 51.331 and 78.717, each under 110; the first and the last are over the 60 seconds that "Resume when" and the entry on TASK-387 name. The split stays due in the contract after TASK-401, as the entry before this one says. Status and Blocks v0.1 are unchanged.
