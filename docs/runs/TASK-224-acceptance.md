TASK-224 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-06). Decided by: decision agent (A41, A51), the decision that approves this text. Bound to the commit 18fd249ac15d9a04e0441a741de2f61091906eb5 and to the contract docs/tasks/TASK-224.yaml (sha256 1916b9b29243072f3d6fb332ee3e4c2e1d0ef67299b0e198d0b2ab15fa99d4a2, on main at 8a7fe4813557496eae480f775ca5d875e6337ca9, base f8603d62b72af7c5630e53cca212356ee91ba213). Risk critical, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 8a7fe4813557496eae480f775ca5d875e6337ca9, with one AIEOS-Task: TASK-224 trailer: 18fd249ac15d9a04e0441a741de2f61091906eb5 (tree 07ff4fba5bff26bf527316613e2bb6e35272437f), three paths, diff sha256 82b24ece6f17bfa89d0e38825e03fe5cb2dfc7ea618124619e92b8292d39c6aa: docs/specs/spec-06-mcp-protocol-and-work-orders.md (revision 9; its approval in the owner's place is a later DM section F row), src/aieos_bootstrap/context_compiler.py and tests/unit/test_context_compiler.py, with the sha256 values of the contract's AC0. A clean-up task for DEF-0096 (master plan section 6 point (6) (c); D-9069).

## The acceptance criteria
- AC0 scope and bytes: the three write-set paths; the committed blobs equal the contract's hashes. Met.
- AC1 the reading: context_compiler._folder gives the same list as resume_check._folder, used in layer 2, the named paths of layer 4 and schema resolution; resume_check.py unchanged. Met.
- AC2 tests: each listed case is present and the former pin is replaced. Met (see erratum (c) on which of them tell the old reading from the new one).
- AC3 specification 6 revision 9 text. Met.
- AC4 no check, rule, step or limit removed or narrowed; the two effects the criterion states. Met.
- AC5 CI and whole-repo rules: deterministic_rule 312 files, changed paths 3, 0 findings; OPS-003 0; bandit "No issues identified." (five blocks); static_security_analysis and lint succeeded; unit 3856, integration 279, property 239 passed; conformance base run outcome pass (no governor file changed); replay 15, passed 13, failed 0, not replayed 2; aieos-checks 27 "conclusion" success and 25 "##[group]Run"; GOV-003 base tests 4370 run, 1 failed, the former pin (reported only, named in the shape before the push). Met.
- AC6 pre-registered CI: branch aieos-checks 47571499203 and aieos-native 47571499254 (19 success), the lines of expected_shape_task_224.txt (sha256 d2073f0dd53a79102c55d7e56146f3b3f6500abfbc0ca0be0e4e2274a4b65159), written before the push. Met on the branch; the part on main is shown after landing, against the landing push's own shape, and a departure there is brought back.
- Evidence profile for critical (assurance-model.md section 5): other_model_review by claude-haiku-5-5 (review224t_out.md, sha256 05fe7913c25dec0fd4f05563b52388bc001ab9c6b15df742d014609fd51f956e; the implementer claude-sonnet-5-5) and decision_agent_review D-9078 (claude-opus-5-5, pass) as the cross-model pair; a second decision_agent_review by a separate claude-opus-5-5 instance standing for human_review (review224d2_out.md, sha256 e93e55fdb99aede88fd0a0cca2127abccc6572584948d2e2cc59acc71e1e3ca8, pass with F1 to F3), which checked the CI property_test against the invariants the change touches: the hash, budget, reference and determinism invariants are covered and run the new reading; the reading's equality, schema resolution and selection are covered by unit tests only; this does not block (limit (6)). The engine pin and the governor pin are unchanged.
- The two contract draft reviews by claude-haiku-5-5 were disposed of before the contract commit (D-9070 to D-9072).

## Errata
- (a) The contract's AC7 (2) is wrong and this line corrects it (second review F1): a "**" of resume_check.meet stands for zero names, so the former reading "<it>/**" already matched the file <it> for a path that holds "/". The change affects component paths without "/" only. In the self-build every component path is "src/aieos_bootstrap/<module>.py", so its Work Orders and their work_order_hash do not change.
- (b) N1 of DEF-0096: the review record TASK-080-way2-t80s-S2-GOV-003 cites context_compiler.py:21-22 for the comment that was at :59-60 of that version; the record is not edited.
- (c) DEF-0096 O1 says that a component path that names a file is never met by that file; that holds only for a path without "/" at a depth below the root, as (a) says (second review F2). Of the new tests, the file-component test and the first case of the meets test also pass on the former code; the slash-less case, the two-file refusal and the equality table tell the readings apart.

## Review findings and limits
- No item opened.
- Limits, each Blocks v0.1: no:
  - (1, AC7 (1)) A component path without "/" is met at any depth; this widens a Work Order, the byte budgets then turn more items into references, and a schema may name two files, and then no Work Order is made. Blocks v0.1: no (the Resume Check reads the same way; the self-build has no slash-less component path and refuses schemas). No fix in the task: it is the intended reading.
  - (2, AC7 (3)) The Context Compiler keeps its own copy of the reading; the equality test holds on a table of forms, not on all inputs. Blocks v0.1: no. No fix in the task: resume_check.py is outside the write set and pinned.
  - (3, AC7 (4)) N1 is carried as erratum (b). Blocks v0.1: no (a citation in a record). No fix in the task: records are append-only.
  - (4, AC7 (5)) Specification 6 revision 9 is approved only by its later DM section F row. Blocks v0.1: no (the row is the next step). No fix in the task: the approval is its own decision.
  - (5, D-9078) No property test exercises a component path that names a file, schema resolution or the two-file refusal; the property tests run over slash-less folder paths only. Blocks v0.1: no (unit tests cover them). No fix in the task: tests/property/** is forbidden by the contract.
  - (6, D-9078) The equality test cannot see a change made to both functions at once; the behaviour tests cover the forms. Blocks v0.1: no. No fix in the task: it would need an expected table, which the behaviour tests give for the cases that matter.
  - (7, second review F3) "A path without / is met at any depth" holds for the path itself; its "<it>/**" form is read from the root, as the Resume Check reads it. Blocks v0.1: no (both read alike). No fix in the task: a wording point for a later revision of specification 6.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-9075).
- E2: two limits of D-9078 C5 are restated: AC7 (2) is replaced by erratum (a) on the second review's finding.
- E3: the second review is kept as the saved reviewer output (scratchpad and transcript), not as a decision file.

## The touch rule (point (6) (b))
DEF-0096: closed as done by this task (the records commit). The other open items that name context_compiler are listed in the contract's header with why they are not addressed.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 17 of 25 were done; this task closes 1 (DEF-0096): 18 of 25, 7 remaining, then the rise of 1 of batch 9. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. By the strict count of five (D-8787), TASK-224 is the fifth accepted task of batch 11, which ends with it. Batch 11 began at 75; its end count (revision 14: open, resumed or waiting-owner items 70, plus entries added under (6) (a) to existing items 1 (D-8989, on DEF-0128), plus items dropped 0) is 71 after the records commit, or 72 counted at the task commit itself (71 open there); both are lower than 75, so batch 11 has no rise. Accepted limits are left out of that comparison (revision 14) and are stated: this task 7; batch 11's total 37.

## Counts (point (6) (d))
After the records commit: 185 deferred files, 70 open (71 before), 14 of them "Blocks v0.1: yes"; opened 0, closed as done 1 (DEF-0096), dropped 0, accepted limits 7. The records commit checks these counts by command.
