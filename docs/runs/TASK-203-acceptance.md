# TASK-203 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Text written by the worker; accepted at D-8613 (decided by: decision agent (A41, A51); the owner did not accept this task); landed under D-8614; the text below is the bytes shown to those decisions (sha256 a60bafd62a1f1f941d92460de2fdff0f226889901921fc2827f14bef922c7ff3) after this first line. Bound to the tip 37f7cb9e2c7a3fd848026973b34e5167c35a7f5a and to the contract docs/tasks/TASK-203.yaml (sha256 904fc7a4513ba96d61fd78d362d6553234972922cbae2615ec351be5ba57851e, on main at c2d9e49846460d698c6ebfade9b9f0e7208ee1d3; base_commit 9ee9bde9a90aff7c93cf7931f1734169003afe41). Risk high, autonomy L1.

## The change
Task branch task/TASK-203, one task commit on the contract commit, with exactly one AIEOS-Task: TASK-203 trailer: 37f7cb9e2c7a3fd848026973b34e5167c35a7f5a (tree 958c36c3817b3c06ca5c679ceb6b70783476bc72), six paths: src/aieos_bootstrap/derived_channel.py, derived_facts.py, evaluation.py; tests/unit/test_derived_channel.py, test_derived_facts.py, test_evaluation_channel.py; diff sha256 1a9621fb8fbd053381401f202afefa302d9a797a7497217be9c91c6a70dcf71c. What it is: the facts give held_decisions from the log, the check resolves a decision_ref by it only for a decision_agent or same_lineage_review record of the same task (never human_authority), and the evaluation does not lower a held_decision record and says that a standing restored by a held decision is advisory. No module writes a held_decision record yet.

## The acceptance criteria
- AC1 scope and bytes: the six paths; the bytes equal the contract's pins. Met.
- AC2 the facts, AC3 repeats, AC4 the check: met.
- AC5 the evaluation: met except one literal point, stated as a departure: "Without a held_decision record in the log the results are those of base_commit" holds for standings and decisions, but one reason text differs for a record with a decision_ref whose class is not decision_agent or same_lineage_review (human_authority among them): it now says a held decision resolves only those classes, where base said the decision is not among those the core holds.
- AC6 CI and whole-repo rules: met: deterministic_rule 303 files, changed paths 6, 0 findings; OPS-003 0; bandit "No issues identified." five times; unit 3808, integration 269, property 232 passed.
- AC7 pre-registered CI: met on the branch: aieos-checks 47231554947 (26 success) and aieos-native 47231555000 (19 success), every line of expected_shape_task_203.txt (sha256 263bd13e2fe865841929561907d875e5a6c54b3ff2318e39ef8868a4aebe9460); GOV-003 base tests 4303 run, 9 failed (the nine predicted: base tests of test_derived_channel.py that give held_decisions as texts), 145 s. Main: pre-registered in expected_shape_main_203.txt before the landing push.
- AC8 limits: stated in the contract and carried below.
- Exit condition: the aieos-checks run of the accepted commit succeeds: met on the branch; on main at the landing.

## Local runs
Suite on the task tree: 4309 run, 0 bad; base tests 4303 run, 9 bad (the nine above); workflow task blocks 11 of 11 and conformance 2 of 2, no nonzero exit; CI-pinned bandit and pyflakes 0 findings.

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; other_model_review runs by claude-haiku-5-5 in their own read-only sessions: one of the draft contract and files (one blocking finding on wording and two others applied, D-8605) and one of the task commit (review_t203c.md, sha256 110e5c219fa68777eb147726cf8b8f27df4ca7809c108a213017954f89feb196; no blocking finding); and the decision_agent_review of the tip by the decision agent (same_lineage_review, not independent) in the decision that accepts the task. The task-commit review's finding that other_model_review is not accepted is rejected: it is an evidence type of class same_lineage_review (records.py SOURCE_CLASSES; governor.py).

## Limits
The contract's AC8 (1) to (7). From the task-commit review, carried: no test of a malformed repeat (AC3 counts it in code); the advisory finding does not name the held record's not-lowering; the held_decision exemption also applies to records from extra_records, which feed no fact; the derived_facts docstring's wording on a builder raise; specification 2's sentence that the checker refuses the key (stale since TASK-202) and its sentence that a decision covering several tasks resolves for one of them go into its next revision.

## The touch rule
Open items naming a file of the write set: DEF-0030, 0055, 0071, 0117, 0137, 0154, 0156 and 0166 are neither closed nor edited; DEF-0171 (served) stays open and keeps "Blocks v0.1: yes".

## Errata and departures
- E1: D-8609 required 4303 base tests with 0 failed; 9 failed as the contract's change of the fact's form predicts; the chain stopped and D-8610 released it with the failures pinned by name.

## Next
The command task of DEF-0171 (aieos decision record); a new deferred item for the same_lineage_review record with a resolving approval_binding and no decision_ref (D-8606).

## The landing (added after the acceptance)
Main was fast-forwarded from c2d9e49846460d698c6ebfade9b9f0e7208ee1d3 to 37f7cb9e2c7a3fd848026973b34e5167c35a7f5a (D-8614; no force, no tag, no deletion). The main runs and their lines are those of expected_shape_main_203.txt (sha256 b7a4d8eb749950a2be5cc71868b319653be1bb0e80b295b1a7f54b8ced09f6a5), written by hand before the push, which on a push to main prints "GOV-003 base tests: no task"; the run ids are in the session History page. D-8613 asked that the main shape name the nine base-test failures; D-8614 corrected that, since they print only on the task branch.
