# TASK-205 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Text written by the worker; accepted at D-8675 (decided by: decision agent (A41, A51); the owner did not accept this task); landed under D-8677; the text below is the bytes shown to those decisions (sha256 fbd032d874c2df2749b84ad192538abcffde6d9fca1a4f8bc8131a02b1fa937d) after this first line, whose own first line was: "TASK-205 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Bound to the tip 98a2991afee95ee700ce1ebe2660723f9009e9d0 and to the contract docs/tasks/TASK-205.yaml version 2 (sha256 8fde9f96fd2d97135d712f8d754fd4e66a6a2f5e5488b68cb8c938e09d3f0d5c, on main at e3fadab2ffd764a7f9025df349b1f7855d396391). Risk high, autonomy L1. Pins in the CI run: governor e6341b7bff680cb08bbbc45b0b56be823e08b1fd0bdd7d9f99b4b840fb59de6e, resume check b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76."

## The contract version the CI reads
The CI's G0 reads the contract at the commit that ADDED docs/tasks/TASK-205.yaml, which is version 1: commit a2a14ec90ca6bdde22e96589e2b40f02d49576e5, base_commit 75d789edd809b6761bf8faac6711c4a2010160f3, sha256 38f6e37cab506e2540a9cb88abd25400514b54fea01980c110dc329b838f024a. The CI's G0 lines name these. Versions 1 and 2 have the same write_set and forbidden sections; the tests of 75d789ed and a2a14ec9 are the same bytes. Acceptance is judged against version 2's criteria.

## The change
Task branch task/TASK-205-v2, one task commit on the contract version 2 commit, with exactly one AIEOS-Task: TASK-205 trailer: 98a2991afee95ee700ce1ebe2660723f9009e9d0 (tree 5eacecc9b20e34fc88fd1561679e83fb4cbb775c), six paths: src/aieos_bootstrap/capture_submit.py, derived_facts.py, records.py, submit.py; tests/unit/test_capture_submit.py, test_commit_models.py (new); 213 lines added, 16 removed; diff sha256 c971a7ca0f7cf8281bba82962c21cce67aa76b1f1d77278ac788700561f29910. What it is: the first part of the supplier of specification 2 section 10 point 11 (D): the record checker accepts requested_model on a task.submitted that is not compensating, submit.submit takes it, capture_and_submit passes it on, and the facts builder gives commit_models from the task's fenced submissions that name one model for a commit. Nothing passes it yet.

## The acceptance criteria
- AC1 scope and bytes: the six paths; the blobs of the tip hash to version 2's six pins. Met.
- AC2 the record checker, AC3 the facts: unit tests (test_commit_models.py) and the code read by the reviewers. Met. The grouping per commit is not tested for two commits of one task (Limits b).
- AC4 the writers of the key: unit tests (test_commit_models.py, test_capture_submit.py). Met for None, non-empty strings, '' and other types. Known gap for a pathological str subclass (AC8 (9); Limits a).
- AC5 the path: the channel test in test_commit_models.py. Met.
- AC6 CI and whole-repo rules: deterministic_rule 308 files, changed paths 6, 0 findings; OPS-003 0; bandit "No issues identified." five times; unit 3826, integration 270, property 232 passed; conformance pass; replay 8 passed, 0 failed. Met.
- AC7 pre-registered CI: met on the branch: aieos-checks 47295243226 (26 success) and aieos-native 47295243292 (19 success), the lines of expected_shape_task_205v2.txt (sha256 6f201c4f2991013c1d45e167677714451eca2c81886ca5a4f6d029a6793bf1bb); GOV-003 base tests 4320 run, 1 failed (the predicted old signature pin of capture_and_submit), about 209 s by the step's times (DEF-0161 limit 220 s). Main: pre-registered before the landing push.
- AC8 limits: stated in the contract, (1) to (10), and carried.
- Exit condition: the aieos-checks run of the accepted commit succeeds: met on the branch; on main at the landing.

## Local runs (Windows)
Suite on the task tree: 4328 run, 0 bad; base tests 4320 run, 1 bad (the one above); workflow task blocks 11 of 11 and conformance 2 of 2, no nonzero exit; CI-pinned bandit and pyflakes 0 findings (analyser script sha256 90fee461e0ad13d57d3a277a7e67c588837c654d1b9f03c93263a2873ecfdb50, pinned from this chain).

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; other_model_review runs by claude-haiku-5-5 in their own read-only sessions: of the draft contract and files (review_t205.md), of the first task commit (review_task_t205.md), of contract version 2 (review_c205v2.md) and of this task commit (review_task_t205v2.md, sha256 bd528a76eda88d3505b53a157ebee34ae6f6bbbf546c3906b5938f7448df5051; no blocking finding); and the decision_agent_review of the tip by the decision agent (same_lineage_review, not independent) in the decision that accepts the task.

## Limits
The contract's AC8 (1) to (10). From the task-commit review: (a) AC4 is not met for a str subclass whose != or truth test raises (AC8 (9) states the two behaviours); fixed at the next change of submit.py; (b) no test covers two commits of one task, one with a model and one without; added with task 2 of DEF-0175; (c) the docstring of submit.submit says requested_model is given only by the launcher's capture step, while any caller can pass it (AC8 (6)); (d) the step 1 sentence of capture_submit.py does not name the requested_model check; (e) a whitespace-only model is accepted; carried to the next specification revision; (f) already false before this task: submit.py's docstring says no test makes a commit with an AIEOS-Fence trailer. (b) to (f) go to a Log line of DEF-0175.

## The touch rule
Open items naming a file of the write set (grep by file name over docs/Deferred): DEF-0024, 0030, 0033, 0034, 0056, 0063, 0071, 0100, 0133, 0142, 0171, 0173, 0174 and 0175. None is closed or edited by this task. DEF-0175 (served) stays open and keeps "Blocks v0.1: yes".

## Errata and departures
- E1: the first task commit (ac8f41b4, contract version 1) failed the CI unit_test step on Linux: the new test gave submit.submit the path C:/root-205, absolute only on Windows; a sibling test passed there for the wrong reason. It stays on the branch task/TASK-205 and never reaches main. Local Windows runs cannot show Linux behaviour.
- E2: a slice tag already used by an earlier trial (t205bt) stopped one base-test run before any test (D-8664).
- E3: the worker told D-8665 that capture_and_submit catches the pathological case before the capture; false for the != case, corrected by version 2's AC8 (9) (D-8669).
- E4: the owner's hook aieos_textblock_guard.py refused one read call that had text before it (D-8671); the call was then sent alone.
- E5: the analyser script was unpinned until D-8672.

## Next
The landing of 98a2991a on main; then the records; then task 2 of DEF-0175 (the starter passes the pinned model to the launcher).

## The landing (added after the acceptance)
Main was fast-forwarded from e3fadab2ffd764a7f9025df349b1f7855d396391 to 98a2991afee95ee700ce1ebe2660723f9009e9d0 (D-8677; no force, no tag, no deletion). The main runs (47297337346 and 47297337314) and their lines are those of expected_shape_main_205.txt (sha256 ac56669afb73cd44a17bede39ea64b65bf079c8567dabb0b51200b6e32a4d26a), written before the push with the Write tool after the owner's guard refused a Bash write of it (D-8676). Finding 6 of the task-commit review (the words "the next free id" in line 1 of the contract are stale) is wording only and no criterion (D-8675).
