TASK-225 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-06). Decided by: decision agent (A41, A51), the decision that approves this text. Bound to the commit 86e2cf04c69c0376c24b2b9e8c061eebb2fcc8b5 and to the contract docs/tasks/TASK-225.yaml (sha256 d6569cef1f4eaf08c95bc75720459563db80d3b5029a9860417dd586e61ff57d, on main at 343a23ddccd0a702b7fb17800538e4dbe7187bc2, base fbbb12fb283ce6cd6fdda118195b6cf30f1eed60). Risk high, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 343a23ddccd0a702b7fb17800538e4dbe7187bc2, with one AIEOS-Task: TASK-225 trailer: 86e2cf04c69c0376c24b2b9e8c061eebb2fcc8b5 (tree 1b47fbbd4a60470c600af0733c9051e4a8675bbc), two paths, diff sha256 e68f258b2f2318818d0b5d18e9b1b55461b4e1a18c93f5ce99dc81ed2fed7553: src/aieos_bootstrap/launcher.py and tests/unit/test_cli_launch.py, with the sha256 values of the contract's AC0. A clean-up task for DEF-0151, option (a) (master plan section 6 point (6) (c); D-9090).

## The acceptance criteria
- AC0 scope and bytes: the two write-set paths; the committed blobs equal the contract's hashes (3ee3c480... and d9e1c86a...). Met.
- AC1 the lease: LAUNCH_LEASE is 2 h 15 min with the comment's bound of 720 s from the session's return to the submission's append and 780 s spare; nothing else of launcher.py changes. Met.
- AC2 tests: the pin is replaced; the new test reads the two runtime time limits from their sources, takes the other limits from the modules, asserts 720 s and at least 600 s spare; the counts 9, 3 and 2 are constants citing their functions; the docstring names the two runtime files. Met.
- AC3 no check, rule, step or limit removed or narrowed. Met.
- AC4 CI and whole-repo rules: deterministic_rule 312 files, changed paths 2, 0 findings; OPS-003 0; bandit "No issues identified." (five blocks); unit 3857, integration 279, property 239 passed; conformance base run outcome pass (no governor file changed); replay 15, passed 13, failed 0, not replayed 2; aieos-checks 27 "conclusion" success and 25 "##[group]Run"; GOV-003 base tests 4374 run, 1 failed, the former pin of two hours (reported only, named in the shape before the push). Met.
- AC5 pre-registered CI: branch aieos-checks 47585834799 and aieos-native 47585834770 (19 success), the lines of expected_shape_task_225.txt (sha256 90db3e3b6b30b03e9bd2bd217be340fb674d16b8ce15c03f7630eae0e76c4862), written before the push. Met on the branch; the part on main is shown after landing, against the landing push's own shape, and a departure there is brought back.
- AC6 limits: stated below.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review225t_out.md, sha256 279a25b41307c304beab2a1e76a6c041e68cd7dc3edd8beffc0ae65ccc70d4b8; the implementer claude-sonnet-5-5) and decision_agent_review D-9098 (claude-opus-5-5, pass), both bound to the commit, the contract and the pins. Beyond the profile, a second decision_agent_review by a separate claude-opus-5-5 instance (review225d2_out.md, sha256 35cb4a398bcbaa3337e72ac7984ef10b4a7f594f51835b94ca838377ed969184, pass with F1 to F5, none blocking). The engine pin and the governor pin are unchanged.
- The contract draft review by claude-haiku-5-5 (review225d_out.md, sha256 70c01c65c7d92efd1ff2e2e62a44df553968558b7f609e33a406571ce0378356) was disposed of before the contract commit (D-9092).

## Review findings and limits
- No item opened.
- Limits, each Blocks v0.1: no:
  - (1, AC6 (1); second review F1) The bound counts the calls to the submission's append; the writer compares the lease's expiry with the clock read made before the submission, so counting the submission's two reads and the lock wait is on the safe side. Blocks v0.1: no (it only widens the margin). No fix in the task: nothing to fix.
  - (2, AC6 (2); second review F3) The reads of begin and contract_at and the starter's file checks before the session are not bounded call by call and come out of the 780 s spare, so the 600 s the test holds is a statement about the time after the session, not about the whole lease. Blocks v0.1: no (a lapsed lease refuses the submission, it does not accept a wrong one). No fix in the task: bounding every pre-session call is outside DEF-0151.
  - (3, AC6 (3); second review F2) The call counts in the test are constants, and the test reads only subprocess.run time limits. Blocks v0.1: no (the CI rules accept one subprocess.run per runtime file). No fix in the task: counting calls in the source would be fragile.
  - (4, AC6 (4); second review F5) A crashed launch's task stays held 15 minutes longer. Blocks v0.1: no (it ends by expiry as before). No fix in the task: it is the cost of the option taken.
  - (5, AC6 (5)) No launch ran with the new lease; the times on the owner's disk are not measured. Blocks v0.1: no (the bound uses each call's own limit). No fix in the task: no run in a clean-up task.
  - (6, AC6 (6); second review F4) A call's limit is not a hard bound where a killed child leaves its pipes held (CPython on Windows, not tried here). Blocks v0.1: no (a rare case that fails closed). No fix in the task: the runtime files are outside the write set.
  - (7, AC6 (7)) Earlier records, contracts and the second real run's pre-run record (A12) state the two-hour margin as it was; they are history and are not edited. Blocks v0.1: no (records). No fix in the task: records are append-only.
  - (8, D-9098) The gone-records step of a later start skips a crashed launch's session up to 15 minutes longer, while its lease row is unexpired (launcher.py:567-568). Blocks v0.1: no (the record is made later, not lost). No fix in the task: an effect of limit (4).
  - (9, D-9098) The test takes submit._read_commit's two reads at gitread.run's default time limit; an explicit larger limit passed there later would not be seen. Blocks v0.1: no (no such limit exists). No fix in the task: submit.py is outside the write set.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-9095).
- E2: the second review is kept as the saved reviewer output (scratchpad and transcript), not as a decision file.
- E3: DEF-0151's own "Resume when" (a launch ending with "capture" for an expired lease) never happened; the item is closed as a clean-up item (D-9090).

## The touch rule (point (6) (b))
DEF-0151: closed as done by this task (the records commit), its log correcting the line citations and the "600 seconds" text to the 720 s bound and carrying the limits above. The other open items that name launcher.py or test_cli_launch.py are listed in the contract's header; none of their Resume when is met.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 18 of 25 were done; this task closes 1 (DEF-0151): 19 of 25, 6 remaining, then the rise of 1 of batch 9. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. TASK-225 is the first accepted task of batch 12. Batch 12 began at 70 (open, resumed or waiting-owner items at TASK-224's accepting commit). Accepted limits are left out of the end comparison (revision 14) and are stated: this task 9; batch 12's total 9.

## Counts (point (6) (d))
After the records commit: 185 deferred files, 69 open (70 before), 14 of them "Blocks v0.1: yes"; opened 0, closed as done 1 (DEF-0151), dropped 0, accepted limits 9. The records commit checks these counts by command.
