# DEF-0161: the CI base-tests step runs close to its time limit since the listing's wider rules

- Status: done
- Opened: 2026-12-01 (../History/2026-12/2026-12-01-1340-m8-stage-8-task-184-b2-2-accepted-and-landed-def-0160-closed-228f426b.md)
- Deferred by: decision agent (A41, A51), D-8057
- Decision group: A (tests, a checker and the CI within the self-build).
- Blocks v0.1: no (the step only reports, and a lost summary line shows as a departure from the pre-registered CI shape)
- Scheduled in: M8, the verification-path fix task (ac_coverage, ac_tests, stale, drift, reconcile, execution, evaluation, verification_records, scope_reconcile), before the M8 exit review

## What
On the CI run of TASK-184's task commit 444b24a4 (aieos-checks 46588819293) the step "GOV-003 base tests (report only)" ran 206 s against its limit of 4 minutes (timeout-minutes 4, continue-on-error; .github/workflows/aieos-checks.yml :2283-:2287); for TASK-183's task commit it ran 123 s. The checks job ran 7 min 35 s of 15 minutes (4 min 40 s before). tests/integration/test_ac_tests_tree.py calls the test-to-AC listing once per task contract over every test file, so the cost grows with contracts times test files; on the worker's machine the module run alone took 48 s on the task tree.

Candidate remedies, none chosen: reuse the parsed trees across the listing's calls in the tree test; a narrower set of base tests; a change of the limit under DM A66, as its own decision.

If this is not done: a later task's run can pass the limit, and the base tests' summary line, evidence of the GOV-003 departure, is then lost.

## Why deferred
The step only reports, the fix is outside TASK-184's write set, and its contract forbids .github (D-8057).

## Resume when
A CI run where this step takes over 220 s or ends at its time limit, which is brought to the decision agent before that task's acceptance (D-8057 C3); or the next change of src/aieos_bootstrap/ac_tests.py, tests/integration/test_ac_tests_tree.py or that CI step.

## Depends on
none.

## Log
- 2026-12-01: opened, in the records commit of TASK-184 (decision D-8057).
- 2026-12-01 (session bd47a24b; TASK-185, accepted at D-8099, commit b0f7dc422dde876f6ee260ff2021a2030c603241, docs/runs/TASK-185-acceptance.md; decided by: decision agent (A41, A51), D-8099): read again (TASK-185 changed the CI step, a Resume-when event). Record note: the step's limit is 8 minutes since revision 36 (the job limit 15 unchanged) and the step took 138 s on the task push; the listing's growing cost that What states is not fixed, so not every point is met; stays open, scheduled again in the verification-path fix task. Since this task a time limit of the step fails the job; Blocks v0.1 stays no, since the failure is visible.
- 2026-12-02 (session bd47a24b; TASK-191, accepted at D-8277, tip commit e2fcb5ebe87d40a67ecbf276a36befde362930c4, docs/runs/TASK-191-acceptance.md; decided by: decision agent (A41, A51), D-8279 R5): the step ran 190 s on the branch run of the first task commit (1ef5cdf0, aieos-checks 46860093878: 10:23:57Z to 10:27:07Z; D-8267 :35), 176 s on that of the first correction (2d139841, 46866338194: 11:00:43Z to 11:03:39Z) and 214 s on that of the tip (e2fcb5eb, 46873068600: 11:41:59Z to 11:45:33Z; D-8277 :42); the TASK-190 task run took 138 s (D-8245 :55, 4075 tests). Each is under the 220 s that Resume when names (D-8057 C3), so Resume when is not met and none was brought to the decision agent first; the step's own limit is 8 minutes since revision 36 (:28 above). The three TASK-191 runs ran the same 4092 base tests and differ by 38 s, so the time varies between runs; it is now close to 220 s. Against the TASK-190 run the cause of the rise is not measured. Not fixed; stays open.
- 2026-12-02 (session bd47a24b; TASK-192, accepted at D-8294, tip commit 9b6c9d23, docs/runs/TASK-192-acceptance.md; decided by: decision agent (A41, A51), D-8292 C6): the step ran 223 s on the branch run of the first task commit (8a6f4e27, aieos-checks 46900127338: 2026-12-02T14:17:58Z to 14:21:41Z), over the 220 s mark of this item, a report-only finding that added no step to the task (D-8292), and 216 s on the branch run of the tip (9b6c9d23, aieos-checks 46905512897: 14:45:39Z to 14:49:15Z). Same 4092 base tests as TASK-191 (161 failed: the old read stand-ins do not answer the new tree reads), so the two times differ by 7 s; the item stays open.
- 2026-12-04 (session 3f15befe; TASK-200; decided by: decision agent (A41, A51), D-8546): the step ran 220 s (18:09:57Z to 18:13:37Z) on the branch run of the task commit (740ce392, aieos-checks 47169830507; 4267 base tests), over the 220 s mark of Resume when, the second time after TASK-192; reported, not fixed. The worker's reading: every step of that run was about 1.4 to 2.1 times slower than those of the TASK-199 tip run; the cause was not measured. The item stays open on its schedule.
- 2026-12-04 (session 3f15befe; TASK-208; decided by: decision agent (A41, A51), D-8754): the step ran 223 s (run 47356425919, step 23: 14:44:51Z to 14:48:34Z; 4336 base tests, 10 failed) on the task branch, over the 220 s mark of Resume when; reported, not fixed. The item stays open on its schedule.
- 2026-12-06 (session 3f15befe; TASK-226, commit e3c5f3b1f4fa0bc0429ac48f61045c0f8a03f3d4, docs/runs/TASK-226-acceptance.md; decided by: decision agent (A41, A51), D-9105 and D-9115): closed, done, by the first candidate remedy: ac_tests keeps, by the exact text, each test file's parsed tree, nodes and tests. On the worker's machine the tree test's module went from 54.442 s to 1.862 s (medians of three runs). The CI base-tests step on the task branch ran 157 s (run 47596316909: 2026-12-06T02:08:15Z to 02:10:52Z), under the 220 s mark; it is not below the 151 s of the TASK-225 task run, which ran on a faster runner, and one run does not measure the CI effect. Limits of the closing are the acceptance's list (among them: reading each listed test's docstring stays per call; no byte bound on the kept texts). The second review's finding that a kept parse failure can outlive the state that caused it is DEF-0186.
