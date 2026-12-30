# DEF-0233: recovery at start walks the whole history at every start, its first run appends observations, and it takes from the launch lease's spare time

- Status: open
- Opened: 2026-12-18 (docs/runs/TASK-302-acceptance.md; the contract's AC11; TASK-302's first decision-agent review, L3)
- Deferred by: decision agent (A41, A51), D-10742 and D-10750
- Decision group: A (src/aieos_bootstrap/startup.py and launcher.py, class high)
- Blocks v0.1: no (starts are slower, and refusals fail closed; the repository has 1483 commits)
- Scheduled in: v0.2 or later (concept section 16): the bound is far from the history's size and no launch is near the lease bound

## What
- (1) startup.recover walks every commit reachable from HEAD up to 10000 (DEFAULT_MAX_COMMITS): 24 to 31 s on 1483 commits, about 18 s on a second run; the first run on a clone with the project's log appended 375 observations, permanent once committed, and a second run none (worker-measured, D-10728). Past the bound every start is refused.
- (2) The note at LAUNCH_LEASE (TASK-225, DEF-0151 done) counts 780 s spare for the reads before the session; recovery's walk, each git read with its own timeout, now comes out of it, and the note is not revised. expires_at and the now that expire(root, now) uses are read before the walk.

## Why deferred
The contract states (1) as KNOWN LIMITS (5) and (6): a walk bounded below by a recorded commit, with its adoption, is a separate task; (2) was found by review after the design.

## Resume when
When a recovery run takes a minute or more, the history passes 7000 commits, a launch is refused for an expired lease, or a task changes startup.recover's walk.

## Depends on
TASK-302 (done). Related: DEF-0213, DEF-0151 (done).

## Search before opening (rule 19 B5c)
Run read-only by the records script over docs/Deferred at the landed main, ignoring case, with the pattern `DEFAULT_MAX_COMMITS|max_commits|every commit reachable|bounded walk|LAUNCH_LEASE|780 s|expire\(root, now\)`; its hits, ruled by the records decision:
```
docs/Deferred/DEF-0151-the-capture-and-submit-step-of-aieos-launch-has-no-spare-time-in-the-lease-when-a-session-uses-its-whole-timeout.md:11
docs/Deferred/DEF-0151-the-capture-and-submit-step-of-aieos-launch-has-no-spare-time-in-the-lease-when-a-session-uses-its-whole-timeout.md:17
docs/Deferred/DEF-0151-the-capture-and-submit-step-of-aieos-launch-has-no-spare-time-in-the-lease-when-a-session-uses-its-whole-timeout.md:32
docs/Deferred/DEF-0151-the-capture-and-submit-step-of-aieos-launch-has-no-spare-time-in-the-lease-when-a-session-uses-its-whole-timeout.md:33
```

## Log
- 2026-12-18: opened (D-10750).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11929): revision 2 of `docs/plan/v0.2-plan.md` puts this item into its piece D: a large project of a user has a long history, and a start whose cost grows with it, or that is refused past the bound, stands against the owner's aim (decision matrix row A111). "Resume when" gains no event: piece D changes the walk, which is one already named. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 4; decided by: decision agent (A41, A51), D-11983 and D-11984): measured in a scratch copy of the project with 1872 commits at main: the recovery of a start took 54 and 55 seconds and 1875 starts of Git; the scope lines took 10 and 12 seconds more. So a rehearsal of a whole start no longer fits one local program run of 110 seconds, and its steps are tried one by one. A real launch has no such limit; the last one took 178 seconds in all. The first event of "Resume when", a minute or more, is near and has not come. It stays in piece D. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by: decision agent (A41, A51), D-11984 (3), D-11988 (6) and D-11993): a correction of the entry before this one. Its sentence "So a rehearsal of a whole start no longer fits one local program run of 110 seconds" is wrong. One rehearsal had not come as far as the work order after 110 seconds, and why is not known: the two parts timed there took 64 to 67 seconds together and do not explain it. Later the whole start with a stand-in for the session ran once in such a copy in 91 seconds, and a start of the refused task alone took 79 seconds. That the load of the machine made the difference is a guess. What stays true: the time is near the limit and grows with the history. The real launch took 233 seconds in all. The first event of "Resume when", a recovery of a minute or more, was not seen; the recovery alone was not timed again. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision agent (A41, A51), D-12038 and D-12042): the test that walks this repository's own history at a start, tests/integration/test_startup_repo.py, ran out of its 110 seconds once, in a scratch suite of TASK-384; alone in the same clone it then took 60.279 seconds, and in the three suites at the taken commits 53.915, 38.763 and 35.897 seconds. In earlier suites it took 37 to 76 seconds. The cause of the one time-out is not known; the task changes none of the modules that the test imports. The margin is thin and shrinks with the history. The first event of "Resume when", a recovery of a minute or more, was not timed apart and so was not seen. If nothing is done, a suite of a later task gives no result for this module on a slow day, and that task waits; no wrong change passes by it. It stays in piece D. Status and Blocks v0.1 are unchanged.
- 2026-12-31 (session 4f6b121c; TASK-385, docs/runs/TASK-385-acceptance.md; decided by: decision agent (A41, A51), D-12058 (3) and D-12059): the test that walks this repository's own history at a start, tests/integration/test_startup_repo.py, took 38.684, 47.388 and 101.729 seconds of its 110 in the three suites at the taken commits of TASK-385, each with two review sessions beside it, 79.586 seconds in the scratch suite of the last commit before its reviews began, and later 85.141 and 62.938 seconds in the last of these clones with no other test and no session beside it. So it can be slow without them. The test is in essence one first run of startup.recover over the whole history, with an empty log and stand-ins for the writer. So the first event of "Resume when", a recovery run of a minute or more, has come; the entry before this one did not count it. A start with this project's own log was not timed apart. When the walk is changed is ruled on in the next decision on the order of the work; until then the item stays in piece D. The cause of the spread is not known; the task changes none of the three modules that the test imports. The cap is not raised. Status and Blocks v0.1 are unchanged.
- 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12067 (3) and (5) and D-12071): the walk of a start was timed apart, by a script that calls it on this repository: 64.39 seconds for 1908 commits, a start of Git for each. So the first event of "Resume when", a recovery of a minute or more, is seen without doubt. One read (`git rev-list --header`) gives the bytes of all these commits, each proved by its own id, and the result is equal; with it the walk of a scratch draft took less than a second. TASK-386 takes this part, as step 2 of the order in `docs/plan/v0.2-plan.md`. The item is expected to stay open after it: past 10000 commits every start is still refused, and the note at LAUNCH_LEASE does not count the walk; these two stay in piece D. No new finding. Status and Blocks v0.1 are unchanged.
