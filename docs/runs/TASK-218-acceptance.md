TASK-218 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-05). Decided by: decision agent (A41, A51, A66), the decision that approves this text. Bound to the commit e52bdbd4f11b2c259ca8b9f993d78eb9e015946e and to the contract docs/tasks/TASK-218.yaml (sha256 aef1ff307aec7312ee0f6d9fb9e6ef7d57c64df777426a94fbf2a6b843abc2ca, on main at 41dad01fdd737c7eb7ebe1636d42acd07df6d031, base a92b830ac6c9b589a9b8a4eea4c32b37fe7e567c). Risk critical, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 41dad01fdd737c7eb7ebe1636d42acd07df6d031, with one AIEOS-Task: TASK-218 trailer: e52bdbd4f11b2c259ca8b9f993d78eb9e015946e (tree 8e98142ae0fbd7166d2bfc9301bed5c0af8bdf8d), two paths: .github/workflows/aieos-checks.yml (+15 -2, CI revision 43) and tests/integration/test_ci_step_forms.py (+28 -1); diff sha256 6ea6df12e5cff7e494b539d8a543e11e5d7719d8cd072d350baf0a2609154712. With no task and no usable previous tip, the Collect step takes every pushed commit that main does not hold, or the tip when there is none; the base-tests step fails when a test group that the base holds has no summary line or ran no test. The .github change is approved under DM A66 by D-8973 (after-file sha256 5625a1bc50e1f7b32ff17114689ea0a98c5186a6e8599527400110a477fb1250). A clean-up task (master plan section 6 point (6) (c); D-8964, D-8966).

## The acceptance criteria
- AC0 scope and bytes: the two write-set paths; the committed blobs equal the contract's hashes (commit script and git cat-file before this acceptance). Met.
- AC1 the new-branch path: the unchanged step block run in a scratch clone gave the expected commit lists in four cases (a new branch with two commits; a branch at main's tip; an unknown previous tip; an existing previous tip that is not an ancestor); the text test passes. Met.
- AC2 the group check: the unchanged new lines run with crafted logs gave the expected results in five cases; the text test passes. Met.
- AC3 nothing loosened: no step, check, rule, pin, list or limit removed or loosened; the Revision 43 paragraph states what it states. Met.
- AC4 CI and whole-repo rules: deterministic_rule 310 files, changed paths 2, 0 findings; OPS-003 0; bandit "No issues identified." in every block; the lint step succeeded; unit 3840, integration 273, property 239 passed; conformance base run outcome pass (no governor file changed); replay 13 passed, 0 failed; GOV-003 base tests 4350 run, 0 failed, and the step succeeded with no group line. Met.
- AC5 pre-registered CI: branch aieos-checks 47507637071 (26 success) and aieos-native 47507637092 (19 success), the lines of expected_shape_task_218.txt (sha256 64ebb002624bf28b7020180317212831b20f0bc2b05e04d118c52a9ea56a6456), written before the push; the replay lines are printed earlier than the shape lists them, and the shape names no order. Met on the branch; the part on main is checked against the landing push's own shape, and a departure there is brought back.
- Evidence profile for critical (assurance-model.md section 5): other_model_review by claude-haiku-5-5 (review218t_out.md, sha256 3a58a9aba836c41215120f4c83541031da6fe2d616a1ef89ea33c4673ae655f9; the implementer claude-sonnet-5-5); the decision_agent_review of the cross-model pair, D-8976 (PASS); a separate decision_agent_review standing for human_review, D-8977 (PASS, the property entry met); the CI property_test of run 47507637071.
- The contract draft review (review218_out.md, sha256 6f57908b3d7dd0075937478d46f53663464f553217c02ba97298d4a3e3ac14cf) led to a fourth trial case and AC6 (5) (D-8970).

## Review findings and limits
- AC6 limits, each Blocks v0.1: no:
  - (1) The base-tests counts come from logs the code under test can write (DEF-0162 (c); DEF-0162 stays open for it). Blocks v0.1: no (the step's failing tests are advisory; each acceptance reads the counts).
  - (2) The text tests compare text only; behaviour is shown by the trials and CI. Blocks v0.1: no (a test form).
  - (3) The new fallback needs refs/remotes/origin/main; a missing ref fails the step. Blocks v0.1: no (fails closed; the first step fetches it).
  - (4) The trials ran on Windows (Git Bash); Linux rests on CI. Blocks v0.1: no (CI ran on Linux).
  - (5) A group whose modules fail to import still counts as run; the failures are printed as ERROR lines. Blocks v0.1: no (reported like other failing tests).
- L1 (D-8976): the task-branch CI took the task-range path, not the changed path; the records branch push after the landing runs the changed path with one commit, which shows only that it runs on Linux. Multi-commit listing rests on the Windows trials. Blocks v0.1: no.
- L2: when a group did not run, the step ends before it prints the failing test names. Blocks v0.1: no (the verdict is fail; only diagnostics are lost).
- L3: no cap on the number of commits a new branch brings; an unbounded run would hit the job's time limit. Blocks v0.1: no (fails closed).
- L4: the commit title says "new-branch pushes"; the change also covers an unusable previous tip. Blocks v0.1: no (the body and contract say so).
- L5: AC4's "no group failure" is read from the step's success; the summary line counts failing tests, not groups. Blocks v0.1: no (a missing group fails the step).
- L6 (D-8977 (i)): no property test exercises the CI shell steps. Blocks v0.1: no (trials, text tests and CI).
- L7 (D-8977 (ii), predates this task): with a usable previous tip only the commits since it are checked, so after a red run a later push checks only the increment. Blocks v0.1: no (unchanged by this task; each red run is read when it happens).
- The step comment at the base-tests step ("exits 0 when tests ran") and the test module's docstring ("three step forms") are stale; the records commit adds them to DEF-0128.
- Capabilities reading (D-8976): the contract's capabilities bound the implementing act (the task commit); the trials, pushes and CI reads were the worker's acts under their own decisions, as in TASK-216 and TASK-217.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-8973).
- E2: the contract was changed after the draft review (AC1 case list, AC6 (5)) and not reviewed again by the other model; the decision agent checked the change (D-8970).
- E3: the first test diff had a wrong hunk header and the first trial list left a step unstated; both were corrected before any run (D-8967, D-8968).

## The touch rule (point (6) (b))
DEF-0183: closed as done by this task. DEF-0162: points (a) and (b) done; stays open for point (c). DEF-0128: gains the two stale texts. The other open items that name the workflow are listed with why not in the contract's header; none is closed or changed. DEF-0161: its Resume when is met and this task changed that step without fixing it; it stays scheduled in the verification-path fix task.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 10 of 25 were done; this task closes 1 (DEF-0183): 11 of 25, 14 remaining. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. TASK-218 is the tenth task of batch 9 (TASK-209 first), start 81. Accepted limits in this task: 12 (AC6 (1) to (5), L1 to L7); the batch's running total: 45.

## Counts (point (6) (d))
After the records commit: 183 deferred files, 75 open (76 before), 15 of them "Blocks v0.1: yes"; opened 0, closed as done 1, dropped 0, accepted limits 12. The records commit checks these counts by command.
