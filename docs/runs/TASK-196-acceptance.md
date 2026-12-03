# TASK-196 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-03). Text written by the worker; accepted at D-8453; landed at D-8454; bound to the tip 394c7de274f007321b72e71669f28ae62ae394fc and to the contract docs/tasks/TASK-196.yaml (sha256 f49a330a649754c8ed1712029250252d857b97d880fcdf4d999a8e8345f9423a, on main at f002ca3f81c1a95ecb800d4234dd474a74a3b747; base_commit 287c09563863cba926ae5bf8494d9a295859ece9). Risk high, autonomy L1.

## The change
Task branch task/TASK-196, one task commit on the contract commit, with exactly one AIEOS-Task: TASK-196 trailer: 394c7de274f007321b72e71669f28ae62ae394fc (tree 511acd06a7b730b096a59ac5dbe88a7e6ad6a5bf), two paths, both M: src/aieos_bootstrap/derived_channel.py (sha256 0cdc887de0fad7ea880c95f0a6717d957d692a24dcdd48085962d5767af481fa) and tests/unit/test_derived_channel.py (sha256 5202d3518feafea13135a7bd839413f25cf77f637e80b6772b60a3b3776749df); diff sha256 b96dd6a0333adf776ec15a4d5ff775eb186188bb3ade5ad2f69043001c6e30cf. The rule it implements: specification 2 section 10 point 11 rule (E), revision 16 (DM F100, on main at 287c0956).

## The acceptance criteria
- AC1 scope and bytes: the two paths only; the hashes equal the contract's; no EVIDENCE_DEFINING_PATHS change. Met.
- AC2 binding and AC3 step and facts: met (both reviews; the module's _ci_binding and _ci_reasons).
- AC4 outcomes change only by rule (E); standing never above the stated class: met (the diff touches only the docstring, two constants and the CI functions; the seeded property test passes in the suite).
- AC5 not wired: met (no other src module names derived_channel).
- AC6 docstring: met.
- AC7 tests: met, with the limits L3 and L5 below.
- AC8 CI and whole-repo rules: met: deterministic_rule 296 files 0 findings; OPS-003 0; bandit "No issues identified." five times; the lint step success; unit 3722, integration 269, property 232 passed.
- AC9 pre-registered CI: met on the branch: aieos-checks 47072018060 (26 success) and aieos-native 47072018426 (19 success), every line of expected_shape_task_196.txt (sha256 ba3b49b2ae6916fc455302522945a0a1cdbbbf2a83a3fb279e7f23b777dcb5be); GOV-003 base tests 4214 run, 0 failed, 137 s; the main push is pre-registered separately.
- AC10 limits: stated in the contract and carried below.
- Exit condition: the aieos-checks run of the accepted commit succeeds (met on the branch; the main read comes with the landing).

## Local runs
Suite on the task tree: unit 3722, integration 269, property 232, bad 0 (suite_t196r_out.txt); base tests (tests of 287c0956 on the task source) 4214 run, 0 bad (bt_t196r_out.txt); the workflow's task blocks 11 of 11 and the conformance runs 2 of 2, no nonzero exit.

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; an other_model_review by claude-haiku-5-5 in its own read-only session (rv196/haiku_out.txt; no blocking and no defect finding; 2 limits and 5 notes) and the decision_agent_review of the tip by the decision agent (same_lineage_review) in the accepting decision. Both bind the evaluated commit 394c7de2.

## Limits (the contract's AC10 (1) to (9), and from the review)
- L1 (review finding 1): some lines are over 120 characters; the lint step (pyflakes) passed and the base file already has such lines; no fix.
- L2 (finding 2, pre-existing): the property test's else branch compares reasons with themselves for a record with no stated class.
- L3 (finding 3, pre-existing): the conclusion guard (success or failure) cannot change a result because no outcome maps to another conclusion; the skipped and cancelled tests do not pin it.
- L4 (finding 6): the module docstring does not say that a record with a gate key ignores its evidence_type; the contract's AC10 (8) does.
- L5 (finding 7): disagreement within one binding is tested on gate records only; the code path is the same for typed records.
- Findings 4 (the property test's draws: run in the suite, it passes) and 5 (a type entry can lower a gate record: intended, AC10 (9)) need no fix.
- Owner of the fixes: the wiring task of DEF-0051.

## Errata and departures
- E1: the contract's draft parse check was prescribed in a form the owner's guard refuses; run as a script (D-8440).
- E2: a contract commit script's CR check was defective; refused in the dry run, nothing written (D-8442).
- E3: the contract branch route compared ls-remote lines in the wrong order after a push that was made as approved (D-8444).
- E4: the task route lost a space to the Edit tool; caught before any use (D-8449).
- E5: the first CI wait on the task branch ended not ready; one repeat read it complete (D-8451).
- E6: two worker commands were refused by the owner's guard before running (a text quoting a refused form; a regex read as a Python run).

## The touch rule
Open items naming a file of the write set: DEF-0051 (advanced: the binding of build and lint records, a precondition of the wiring; stays open and keeps "Blocks v0.1: yes").

## The landing
Decided by: decision agent (A41, A51), D-8453 (acceptance) and D-8454 (landing). The task commit went to main as a plain fast-forward of f002ca3f to 394c7de274f007321b72e71669f28ae62ae394fc (no force, no tag, no deletion); the main CI read is stated in the history page.

## Next
The wiring task of DEF-0051 (the ci_runs supply first).
