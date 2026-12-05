TASK-220 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-05). Decided by: decision agent (A41, A51), the decision that approves this text. Bound to the commit 1a69632cfb16b4f81eb098739ad9d0470e275a94 and to the contract docs/tasks/TASK-220.yaml (sha256 f4b804e91a8e62e527d8d4e3313d35a4049079d1f534cde5a87bcc94815af828, on main at cfcb1a0333f7d204fbb2bdf6556db41bcbce31b6, base 34cfb1e89526c556ee8c28cbe873151c83302d07). Risk high, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main cfcb1a0333f7d204fbb2bdf6556db41bcbce31b6, with one AIEOS-Task: TASK-220 trailer: 1a69632cfb16b4f81eb098739ad9d0470e275a94 (tree ec1d6c3ccea23b8abbee16680106bbbe85cde253), two paths: tests/unit/test_assertion_positions.py (new, 231 lines, sha256 23e0ea9fd4c070c1f642a662828ece20276f436a77f1d6e278a50dd3749fab08) and tests/integration/test_conformance_rc_set.py (+9, sha256 e1212471c83c0a5a7b642455052c52f40a0ab48cbe4c94e9d7480aac9456ba63); diff sha256 eab7c01893d377b217d5f568b64c7aed20d0ad0570c7933a7e852617d8e5b1f0. A clean-up task (master plan section 6 point (6) (c); D-8994, D-9005). It supersedes TASK-219 (docs/tasks/TASK-219.yaml; its task commit df83a4a5c4f7e3bdaa50b4b9a6fc4d0142cfa30b passed CI and is not accepted: the other-model review found that its check did not count a raise of AssertionError; D-9005). The branch task/TASK-219 stays.

## The acceptance criteria
- AC0 scope and bytes: the two write-set paths; the committed blobs equal the contract's hashes. Met.
- AC1 the check: it compares per function, method and class body, per entry position, and its tests hold every trial AC1 lists (D-9013). Met.
- AC2 the freeze line: the new test pins the one line's sha256; with the line changed in a scratch clone exactly that test of the module fails. Met.
- AC3 nothing removed: the diff adds only. Met.
- AC4 CI and whole-repo rules: deterministic_rule 311 files, changed paths 2, 0 findings; OPS-003 0; bandit "No issues identified." in every block; the static_security_analysis and lint steps succeeded; unit 3850, integration 274, property 239 passed; conformance base run outcome pass (no governor file changed); replay 13 passed, 0 failed; GOV-003 base tests 4352 run, 0 failed. Met.
- AC5 pre-registered CI: branch aieos-checks 47526167474 (26 success) and aieos-native 47526167468 (19 success), the lines of expected_shape_task_220.txt (sha256 83335553bd2038eee464213137f6c26e5c9000264cdecc9976ddb194aeacda88), written before the push. Met on the branch; the part on main is checked against the landing push's own shape, and a departure there is brought back.
- Evidence profile for high (assurance-model.md section 5): other_model_review by claude-haiku-5-5 (review220t_out.md, sha256 f2cb2087c1c6caec58425e246f9f17fed20e7532450e47f2c07fd3cb04228f84; the implementer claude-sonnet-5-5); the separate decision_agent_review, D-9013 (PASS, claude-opus-5-5, same lineage); the CI property_test of run 47526167474.
- The contract draft review (review220_out.md, sha256 107e68b9aeb1186baf8f970abf1d970d5d9ce12f65f63ec50ffadcc667b4fbab) led to one more test and wording changes of AC1, AC2 and AC6 before the contract commit (D-9007).

## Review findings and limits
- AC6 limits, each Blocks v0.1: no:
  - (1) An entry left unchanged but made unreachable is not seen; arguments are compared as syntax, not by value. Blocks v0.1: no (a reader's aid; the reviews read the diff). No fix in the task: seeing an entry made unreachable needs control-flow analysis and values need execution, beyond the contract's comparison of syntax.
  - (2) A helper is followed one level only, and a helper from another file or called through another object is not counted; helper names come from the names of the functions of either text. Not counted: a raise of another exception, which the repository's tests use as a check on malformed input, an assertion function imported from another file, and pytest.raises. Blocks v0.1: no (stated; the reviews read the diff). No fix in the task: following a helper across files or objects needs name resolution the contract does not ask for, and counting every raise would count error handling as assertions.
  - (3) No CI step runs the check on a change: it is an aid for a worker or a reviewer. Blocks v0.1: no (nothing relies on it). No fix in the task: a CI step is a change under .github/, outside the write set.
  - (4) F6 and F8 of DEF-0047 were settled earlier (TASK-102). Blocks v0.1: no. No fix in the task: settled earlier.
  - (5) Local runs are on Windows only; Linux rests on CI. Blocks v0.1: no (CI ran on Linux). No fix in the task: the worker's machine is Windows.
- L1 (D-9012): a raise of self.failureException (unittest's alias of AssertionError) is not counted; the repository holds none. Blocks v0.1: no (a reader's aid). A fix was possible and not made (D-9012): the repository has no use of it, and a new task commit, CI read and review would be needed for no concrete wrong result.
- L2 (D-9012): a helper called through a local alias (chk = check; chk(v)) is not counted. Blocks v0.1: no (a reader's aid). A fix was possible and not made (D-9012): no use was found in the repository, and a new task commit, CI read and review would be needed for no concrete wrong result.
- L3 (D-9012): the module docstring says that with no argument it runs its own tests; any argument count other than two does. Blocks v0.1: no (wording). A fix was possible and not made (D-9012): wording only, for which a new task commit, CI read and review would be needed for no concrete wrong result.
- The check is not fixed for L1 or L2.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-9010).
- E2: the contract was changed after the draft review (D-9007) and not reviewed again by the other model before its commit; the decision agent checked the change.
- E3: in TASK-219's trial, an edit and the run it prepared were sent in one message; the run was void and was redone alone (D-8996).

## The touch rule (point (6) (b))
DEF-0047: closed as done by this task (the records commit). No other open item names a write path.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 13 of 25 were done; this task closes 1 (DEF-0047): 14 of 25, 11 remaining. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. By the strict count of five (D-8787), batch 9 is TASK-209 to TASK-213, batch 10 TASK-214 to TASK-218, and TASK-220 is the first accepted task of batch 11 (TASK-219 not accepted), start 75. The acceptances of TASK-216 to TASK-218 called those tasks the eighth to tenth of batch 9: that is wrong, the same error D-8787 found for batch 4. The open count was 81 at TASK-208's and TASK-213's records and 75 at TASK-218's; whether batch 9 or 10 owes a rise through entries added to existing items (revision 14) is not yet counted and is counted in the next records work. Accepted limits in this task: 8 (AC6 (1) to (5), L1 to L3); batch 11's running total: 8.

## Counts (point (6) (d))
After the records commit: 183 deferred files, 72 open (73 before), 14 of them "Blocks v0.1: yes"; opened 0, closed as done 1, dropped 0, accepted limits 8. The records commit checks these counts by command.
