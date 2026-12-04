TASK-208 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Decided by: decision agent (A41, A51), D-8758. Bound to the commit ef54579ae30c85f471f36f0308876180bd5ea48d and to the contract docs/tasks/TASK-208.yaml (sha256 c69b7ac5dd682bed0455c8171f6146b6ba6b5db7c8fe1e7e7740008086afc915, on main at 0963ae737fc79a37bd551a2cf11e8ebd61834529, base 3a6ba3e053408b93c12b057e83fd7d2d75492faf). Risk high, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The order (a departure, stated first)
The contract's exit condition asks for the acceptance before any landing step. The push of main (D-8757, a landing step) was made BEFORE this acceptance. The worker proposed that order and the decision agent approved it (D-8756 NEXT, D-8757); neither checked the exit condition. The commit on main is the reviewed one (D-8756 C4), and this acceptance is given after it. Nothing is reverted by this text. Ruled by D-8758: the acceptance is given after the landing; the order departure stands as recorded and is not cured; the decision agent's D-8756 and D-8757 put the push first without checking the exit condition.

## The change
One task commit on main 0963ae73 with one AIEOS-Task: TASK-208 trailer: ef54579ae30c85f471f36f0308876180bd5ea48d (tree 03df62f3c591e3d08b6c24ca8f8cf007cff24077), three paths: src/aieos_bootstrap/launcher.py (7 added, 4 removed), tests/unit/test_cli_run.py (34, 3), tests/property/test_run_read_set_properties.py (67, new); diff sha256 faaaeae20a5983ed61328fad132e5724c4620916e9700537e3f6e8b0d7341383. What it is: `aieos run` writes, for both kinds, a read set of the traced files in order ([] without a trace) instead of "**" (DEF-0142). No launch was made.

## The acceptance criteria
- AC1 scope and bytes: the three paths; the files hash to the contract's pins with its line counts (wc -l). Met.
- AC2 the read set, AC3 the readers: unit tests (both kinds, order, no trace, base_inputs.contract_at and task_contract.read_contract, a root-level trace) and the property test. Met.
- AC4 what stays: the import template keeps "**"; no existing contract file or event changed. Met.
- AC5 CI and whole-repo rules: deterministic_rule 309 files, changed paths 3, 0 findings; OPS-003 0; bandit "No issues identified." five times; unit 3832, integration 270, property 238 passed; conformance pass; replay 9 passed, 0 failed. Met.
- AC6 pre-registered CI: branch aieos-checks 47356425919 (26 success) and aieos-native 47356426013 (19 success), the lines of expected_shape_task_208.txt (sha256 4cf8c78fb6f7535f783e12f71f90e652247cc67330c96f99d1d23ffc245ef23e); GOV-003 base tests 4336 run, 10 failed (the ten named tests that pin "**"). Main after the landing push: 47371435503 (26) and 47371435390 (19), the lines of expected_shape_main_208.txt (sha256 0261ab0ededfb0b61128ec275387f7451db0ae591b5f969d58eaba2d1fe0a251). Met, with one departure: the base-tests step took 223 s against the 220 s mark of DEF-0161 (report-only; D-8754).
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review_t208.md, sha256 10773f22254586996828d08d9d4da63cb79666502e7bc55555747efc84b2b5d6; the implementer claude-sonnet-5-5) and the decision_agent_review of D-8756.
- AC7 limits: (1) to (6) as in the contract, and the two below.

## Limits added at acceptance (found by the other-model review, decided by: decision agent (A41, A51), D-8756)
- The Resume Check's constitution check (check 6) and the Work Order's article list now take the task-time set from the write set and the declared, derived and observed read set (specification 3, concept line 393), no longer from "**". Articles that the contract lists stay applicable. For gov-AIEOS nothing changes today, because every article's scope is prose and so counts as applicable, and no article has a check result at HEAD. For a project with structured scopes, an article whose scope lies outside those paths no longer stops the run at resume; the check at verification time on the files actually changed is unchanged.
- A traced file at the root makes the compiler list the whole repository, which can pass the listing bounds; the Work Order is then refused (fail closed).

## Checked notes of the reviews
- The "export failed: missing fixture folder fixtures" lines in the suite output are not caused by this change: they appear in the base-tree runs and in the TASK-206 CI log.
- The line counts of AC1 are those of wc -l (a final line feed).
- A change two imports away from a write-set file is not seen by check 3 (one level of derived imports): accepted under AC7 (3).

## Local runs (Windows)
Suite on the task tree: 4340 run, 0 bad, 1 skipped (a Linux-only test); base tests 4336 run, 10 bad (the predicted ones); workflow task blocks 11 of 11 and conformance 2 of 2; CI-pinned bandit and pyflakes 0 findings.

## The touch rule
Open items naming a file of the write set (by file name over docs/Deferred): DEF-0101, 0106, 0131, 0142, 0145, 0147, 0151, 0152, 0156 and 0175 (launcher.py only). None is closed by this task. DEF-0142, which it serves, stays open (the import template and the compiler).

## Errata and departures
- E1: acceptance after the landing push (above).
- E2: D-8741's reasons said launcher.py was not on the GOV-003 evaluator list and the class medium; both were wrong (corrected by D-8744).
- E3: the app's auto mode classifier denied a command of the worker that hid an unreleased script run; nothing ran (D-8750; lesson L-0058).
- E4: the owner's command guard refused three commands of the worker (D-8736 chain, D-8744 and D-8745); each was rewritten as the guard says.
- E5: a worker error in the analyser run's path form (D-8743) and a docstring convention missed in a test (D-8744).
- E6: the GOV-003 base-tests step took 223 s (D-8754).

## Next
The records; then a new trial task for DEF-0175 with the fixed template, the gate that compiles the Work Order (D-8741 C5), and DEF-0178 analysed before the trial is read as evidence.
