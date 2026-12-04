TASK-206 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Decided by: decision agent (A41, A51, A91). Bound to the tip b06e89a15b282f5eb4714dee51ec8ca16c8ed17a and to the contract docs/tasks/TASK-206.yaml version 3 (sha256 6f71db3016c3c256ac53a86819329d8d87e1fcd160f9eed4d065339ff2a28fad, on main at 45f9276d907210ad95cf3aee1b4a33f9bf09baf5) with its intent versions. Risk critical, autonomy L1. No human reviewed this change: the review step and the acceptance are as decision-matrix row A91 records the owner's answer. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The contract version the CI reads
The CI's G0 reads the contract at the commit that ADDED docs/tasks/TASK-206.yaml, which is version 1: commit 393260d1c5ef10daa0fa45fa67e5888264567b52, base_commit bdc4d152319f8280025ebead70324ae0bb6bd3e3, sha256 f1db971017d091d9b0cf526dcc950fac817bea8daeaa14eae708670bfc53e90a. Versions 1 to 3 have the same write_set and forbidden sections. Acceptance is judged against version 3's criteria.

## The change
Task branch task/TASK-206-v3, one task commit on main 45f9276d with exactly one AIEOS-Task: TASK-206 trailer: b06e89a15b282f5eb4714dee51ec8ca16c8ed17a (tree f4840fb633e98bc22d7b52147682331094ac43ac), eight paths: src/aieos_bootstrap/cli.py, launcher.py; src/aieos_runtime/claude_starter.py; tests/property/test_claude_starter_properties.py; tests/unit/test_claude_starter.py, test_cli.py, test_cli_launch.py, test_commit_models.py; 266 lines added, 42 removed; diff sha256 5906f0b20712de87c7c8a47923a088f79297240e90602166753dbf67c6574d78. What it is: the second part of the supplier of specification 2 section 10 point 11 (D) and the new runtime pin (DEF-0177): the starter runs the pinned build 2.1.334 and asks for claude-sonnet-5-5 with --model; launch_outside takes requested_model and its capture step passes it to capture_and_submit; the command's entry line gives it the starter's MODEL. No launch was made.

## The acceptance criteria
- AC1 scope and bytes: the eight paths; the blobs of the tip hash to version 3's eight pins with its line counts. Met.
- AC2 the starter: the twelve-element argument list of revision 40's rule; the pin of build 2.1.334 (help read D-8645/D-8646, claude_help.txt lists --model; build chosen in D-8681; the records are outside this repository). Met.
- AC3 the launcher and AC4 the command: unit tests and the property tests (refusal before the clock; P1, P2, P3) with the exact entry-line test. Met.
- AC5 grouping: example test. Met.
- AC6 CI and whole-repo rules: deterministic_rule 308 files, changed paths 8, 0 findings; OPS-003 0; bandit "No issues identified." five times; unit 3830, integration 270, property 236 passed; conformance pass; replay 8 passed, 0 failed. Met.
- AC7 pre-registered CI: met on the branch: aieos-checks 47332941998 (26 success) and aieos-native 47332941963 (19 success), the lines of expected_shape_task_206c.txt (sha256 55570174af524894bcc21232d2d20ec40a875a9dc5828344ccf261c19d663b55); GOV-003 base tests 4328 run, 17 failed (the predicted old pins), 185 s (DEF-0161 limit 220 s). Main: pre-registered before the landing push.
- AC8 evidence profile for critical: build, lint, unit, integration, property, deterministic_rule, static_security_analysis (the CI run above); the ai_review (cross-model) pair: other_model_review by claude-haiku-5-5 (review_task_t206c.md, sha256 7604558fdcf5b38f060cf4aee59a2b9c818162543dce0da82c0a0d560f7202c2; the implementer claude-sonnet-5-5) and the decision_agent_review of D-8718, the decision that accepts the task; for the human_review entries: a separate other_model_review (review_t206c_hr.md, sha256 494446af5503b3baaf32e59106a90ace706d40c8c6b1703919bcaa7de28dc6fa) and the decision_agent_review of D-8717 (PASS: architecture, INV-003, property coverage); per-article review: in both way-2 reviews and D-8718; the GOV-003 shadow result (17 base tests fail on the old pins) is a stated departure, as in TASK-134.
- AC9 limits: stated in the contract, (1) to (10), and carried.
- Exit condition: the aieos-checks and aieos-native runs of the accepted commit succeed (met on the branch; on main at the landing); A91 on main with that push's CI passed (D-8705 C4).

## Local runs (Windows)
Suite on the task tree: 4336 run, 0 bad; base tests 4328 run, 17 bad (the predicted ones); workflow task blocks 11 of 11 and conformance 2 of 2; CI-pinned bandit and pyflakes 0 findings.

## Limits
The contract's AC9 (1) to (10). Reading of AC9 (10) (D-8717): a second submission of one commit with another requested_model has the same event id and is refused as "conflict" (eventlog.py:174-188); the first value stays. From the reviews: (a) when no path changed the capture step submits nothing, so nothing is recorded, although the docstrings of claude_starter.py, cli.py and launcher.py say the value is recorded when capture and restore are given; (b) the CI does not pin EXE_SHA256 (recorded under DEF-0177); (c) two property-test stand-ins are not in the full shape of the real answers, and the file's own docstring check covers only the TASK-134 classes; (d) the property test builds a placeholder address in the reserved domain example.invalid with chr(64), so that the e-mail pattern rule of SEC-002 does not match its line; the address belongs to no one and no person's address is hidden this way (D-8716, D-8717); the same construction is already on main in three test files; (e) the Windows profile name in the pinned paths predates this task; it is not an e-mail address, a GitHub account or repository name, or the name of an unrelated project, so SEC-002 does not reach it and its A24 exemption is not needed (D-8718).

## The touch rule
Open items naming a file of the write set (grep by file name over docs/Deferred): DEF-0101, 0105, 0106, 0131, 0139, 0142, 0145, 0147, 0149, 0151, 0152, 0154, 0156, 0171 and 0177. None is closed or edited by this task. DEF-0175 and DEF-0177, which it serves, stay open.

## Errata and departures
- E1: the first local commit of version 1 (28aee40d) was never pushed: a Haiku review found two untested invariants and two false docstring sentences; version 2 fixed them.
- E2: the commit of version 2 (8018ab0e, on task/TASK-206, passing CI) was not accepted: the decision agent's review (D-8709) found no property test that the recorded value equals the value given. It stays on that branch and never reaches main.
- E3: the contract's RISK comment of version 1 was false on GOV-003 paths; corrected in version 2.
- E4: the branch CI shape of contract version 2 was wrong for a new branch (only the head's paths are checked); a corrected shape was written before the main push (D-8704).
- E5: the pre-push check of version 2 stated a wrong expectation of the deterministic_rule step (D-8702).
- E6: the worker ran the new push script's checks mode once without a decision (D-8713); it pushed nothing.
- E7: the owner's command guard refused one command that held a stray "python -V" (D-8708); it was not sent again.

## Next
The landing of b06e89a1 on main; then the records; then the launched trial of DEF-0175 (each launch its own decision under A73; owner consent as A93).
