TASK-211 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-05). Decided by: decision agent (A41, A51, A92), D-8813. Bound to the commit a72ed103649fe9486ce85dfeda175e459bfd3100 and to the contract docs/tasks/TASK-211.yaml (sha256 ba1b8bf9d99df517e0ca2f4e7b0c5c07b20e11051a363b4ab8be34518bdfe95d, on main at d66c5e5f1b76066042f63efe90c503df6582df1e, base 49d6ce45691d5a72cb5d937ca043acb376613a71). Risk critical, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main d66c5e5f, with one AIEOS-Task: TASK-211 trailer: a72ed103649fe9486ce85dfeda175e459bfd3100 (tree 4c36511db90662dd81f89a1e9f13545bfd5d4eea), three paths: src/aieos_runtime/claude_starter.py (5 added, 1 removed), tests/property/test_claude_starter_properties.py (9 added, 3 removed), tests/unit/test_claude_starter.py (16 added, 1 removed); diff sha256 3f7a742b07102118012427bcebcbd9701cfad197f97961a2d1e19f32d7de7697. The starter of `aieos launch` passes the two fixed switches CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 and CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1 to the runtime. No launch is made. A clean-up task (master plan section 6 point (6) (c)).

## The acceptance criteria
- AC0 scope and bytes: the three write-set paths; the committed blobs checked against the pins by the commit script (113, 427, 427 lines). Met.
- AC1 the switches, AC2 what stays, AC3 the tests: the code read by the worker, the two other-model reviews and the decision agent. Met.
- AC4 CI and whole-repo rules: deterministic_rule 309 files, changed paths 3, 0 findings; OPS-003 0; bandit "No issues identified." five times; the lint step (pyflakes 4.0.3) succeeded; unit 3834, integration 270, property 238 passed; conformance pass; replay 10 passed, 0 failed. Local suite on the changed tree (Windows) 4342 run, 0 failed, 1 skipped. Met.
- AC5 pre-registered CI: aieos-checks 47418091734 (26 success) and aieos-native 47418091679 (19 success), the lines of expected_shape_task_211.txt (sha256 1c051a9960456e4ee9931baac883037df815c7cb3fa88eee6caf669622b5d02f), with one departure, E4. GOV-003 base tests 4341 run, 3 failed, exactly the three named in AC5. Met on the branch. The part on main is checked against the landing push's own pre-registered shape.
- AC6 evidence profile for critical: other_model_review by claude-haiku-5-5 (the implementer claude-sonnet-5-5), review211t_1.md (sha256 62c1dd202c0f8cafcac156861cc4c373ae97e02a41c78c8e7c41e87cf69bd141), and the second, separate one for the human_review entries, review211t_2.md (sha256 9d5af20600ec1b19b3a258c8395d6d30e45baa6f52d19553aeb32742ecb12008); both found nothing blocking. The decision_agent_review for the ai_review entry and the second, separate decision_agent_review for the human_review entries are those of D-8813.
- AC7 closing evidence and limits, (1) to (6) as in the contract: (1) no item is closed or counted toward the 25 by this task; DEF-0179 and the memory-index part of DEF-0178 can close only with the transcript of a later launched trial, which is its own decision. (2) No run shows that build 2.1.334 honours the two names. (3) The git status and the e-mail address are not addressed; DEF-0178 stays open and blocking for them. (4) The worker's own repository instructions are not touched. (5) No review is independent (all Claude, the same vendor). (6) Local runs are on Windows only.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS (D-8809), not in a scratch clone then brought.
- E2: the forbidden list uses globs (D-8806 read the contract).
- E3: contract AC7 (3) was changed after the draft review; the decision agent checked it (D-8806), and the two task-commit reviews read the final contract.
- E4: the branch shape said "tests from d66c5e5f"; the CI printed "tests from 49d6ce45". The shape was wrong: the step takes the tests from the contract's base commit, which differs from d66c5e5f only by docs/tasks/TASK-211.yaml. The worker's error; the CI is accepted as evidence (D-8812). Later shapes take that value from the base in their own G0 detect line. An occurrence of L-0021 (check a CI claim against the workflow text) is recorded for this slip in the records commit.
- E5: GOV-003: the change touches two evaluator paths (the two test files); the shadow result is a stated departure, as in TASK-134, and nothing here is auto-accepted. The property test's subset check now admits the two switch names; it is paired with the new check that each holds "1", and no refused name is admitted, so no test is weaker (R1-1, R1-5).
- E6: the draft review read text of the pinned program with its search tool, which its prompt did not ask for; nothing was run (D-8806). The task-commit review prompts forbade it.

## INV-003
INV-003 reaches src/aieos_runtime (decision agent's reading, D-8813). The constitution scopes INV-001 and INV-004 to the core's source tree and INV-002 and INV-003 to the bootstrap source tree, and the CI's import rule counts aieos_bootstrap and aieos_runtime as the bootstrap's own packages; so src/aieos_runtime is in the bootstrap tree, outside the core. The change keeps the rule: two constants, one dict update and tests, with no import, no file read or write and no decision, grant or acceptance logic. Its human_review entry, like the architecture entry's, is met not by a human but by the second decision_agent_review of D-8813 together with review211t_2.md (DM row A92, AC6). OPS-002's human_review is not triggered: the task carries out or changes no act that A51 item (4) keeps.

## The touch rule (point (6) (b))
DEF-0178: the memory-index switch is passed; effect not shown; the git status and e-mail parts stay; open, blocking. DEF-0179: the advisor switch is passed; effect not shown; open, blocking. DEF-0177 (the starter pins one build): not addressed, the pin is unchanged; open. DEF-0101: not addressed; open. DEF-0175: not addressed; open.

## Accepted limits (3), each Blocks v0.1: no
- L1: the CI deterministic rule does not pin ENV_FIXED (R1-2, R2-1). The tests fail if the update is removed. Not fixable inside the task: .github/** is forbidden by the contract.
- L2: the property test does not put the switch names into the launcher's environment, and no test asserts that ENV_FROM_PROCESS holds neither name (R2-2, R2-3). The code order makes the pairs win. Not fixable inside this task without changing the reviewed bytes.
- L3: wording: the property docstring says the switch names hold other values although each does so at random, and the module's "each pinned name ... constant string" sentence does not describe the tuple constants (R1-3, R2-6). Same reason as L2.
Not new limits, carried by the open items: the guarantee is on the process environment only, so settings could still decide otherwise (R2-4), and the commit title must not be read as closing DEF-0178 or DEF-0179 (R2-5).
Other findings: R1-4 is the expected no-reply address in the commit's metadata; R1-6: the contract's label is the one DM row A92 names; R2-8 is a process note, met by the two decision_agent_reviews of D-8813; R2-7 is answered under INV-003.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. This task closes 0 items: 1 of 25 stays done, 24 remaining. First batch running total 25 of 36 (DEF-0051). TASK-211 is the third task of batch 9 (TASK-209 first, TASK-210 second), start 81. Accepted limits in this task: 3; the batch's running total: 9.

## Counts (point (6) (d))
Opened 0, closed as done 0, dropped 0, accepted limits 3; open 81, open with "Blocks v0.1: yes" 19; 179 deferred files. The records commit checks these counts by command.
