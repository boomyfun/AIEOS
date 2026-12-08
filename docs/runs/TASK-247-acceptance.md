TASK-247 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9507, not the owner. Bound to the head 78d3031d3376cace9db953ff6ffacdf8f16fb6cb of the branch task/TASK-247 (one task commit, tree be15cc9680bc7551195edede101dbf401c003326, diff sha256 adb6cf9076d8732be6ae9cb8587e7aa05c9595175e527df9b5e4b949ad801742) and to the contract docs/tasks/TASK-247.yaml (sha256 674785196b0dbe99d66cee79f6fab03cbdc2bfc4f92dcf7fd3a8ff1b59c531ab, on main at c364795950279101381faa6308b5374ee5e151eb, base 8ba085343520ed9cb065067b8e198de044f3c8b0). Risk critical, autonomy L1. No human reviewed this change. All three reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-247 trailer changing .github/workflows/aieos-checks.yml (revision 47; its own decision under DM A66, D-9504) and tests/integration/test_ci_set_hash_step.py. The step "conformance set hash (every push)" now also refuses what the runner's parser of a set file refuses; its test compares every code line of the step with a copy of the reviewed code. It tightens one check and loosens none. Closes DEF-0184.

## The acceptance criteria
- AC0 scope and bytes: G0 scope "task TASK-247, commits 1, paths 2, failures 0"; the two files at the bytes the contract pins (checked by the commit script, and the workflow again by the push scripts). Met.
- AC1 refusals and code pin: met as text, within the limits below.
- AC2 independence: met.
- AC3 behaviour: 26 cases of the unchanged block in scratch repositories, 26 as expected (D-9501, D-9502). Met.
- AC4 nothing loosened: met.
- AC5 CI of the task branch: aieos-checks run 47946376721 and aieos-native 47946376937, both success; Ran 3974, 283, 239 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; SEC-003: 1; deterministic_rule and OPS-003: files 321, findings 0; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2. Met EXCEPT ONE CLAUSE, below.
- AC6 pre-registered CI: on the branch, expected_shape_task_247.txt (sha256 e30e3c1d93e74311c420d967a2838d1f46975d59723eab2698702d7c39a488be), compared by check_task247.sh. On main after the landing (D-9508; aieos-checks run 47948418516, aieos-native 47948418753), expected_shape_main_247.txt (sha256 a89921297e106d5a6f8e2d232c7809e5bef526b4f638387adaa7e0e197e4a9fc), compared by check_main247.sh. Both comparisons are below, unedited. Met.
- AC7 limits: below.
- Evidence profile for critical: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 310793b5cac3dde8057824bc292cabc4c3382f7a084460ce8d8ae541d1e560d5; prompt file sha256 fd8eaa9e5f09271790be54e885f7962a806c72b560c7b6366bdedebe22235773), a decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 72316f8243736fb52200f485463c83133a7fadc3216e96abfe491cc405bc6fa4, result pass; prompt file sha256 f1f9864e802308362fc7bc848dc62ec7ac7ea060b81c45e6389162d640098eec), the second decision_agent_review that stands for human_review (review_h_out.md, sha256 bf23cc8dce93cdff2fa8d7185745baf9d3c8ab876026229d44edf85f9c56ca63, result pass; prompt file sha256 0e7261fa4ca0f5759eb980837ea82990a20ac30ef6f47ed421661e311630bf86), and the CI's property_test (239 tests), each review made without the others, all bound to the commit.

## The departure (AC5)
The clause "GOV-003 base tests: 4495 run, 0 failed" is NOT MET. The CI printed "4495 run, 1 failed". Cause: the base test test_every_refusal_calls_fail_and_fail_ends_with_1 (lines 85 and 86 at the base) counts every line of the step's code that starts `if ` or `except `, the canon lines included, and saw 18 where it pins 6; 10 is the count of guards outside canon. The step reports a failing base test and passes. The contract's prediction was the worker's error, found by the worker before the branch push; neither the trial nor D-9500 or D-9502 caught it. The contract is not edited (D-4078 C3). D-9505 C1 was worded too loosely ("FAIL" for "FAIL: "), the decision agent's slip, found by the worker (D-9506).

## Limits
- (1) Only scenario_set_file_hash is compared: no row hash and no fixture hash, and no structure of the set beyond what the parser's rules and that one key need.
- (2) The step has a copy of the parser's rules: a later change of the runner's parser or of the step can make them differ, and no test compares them.
- (3) The step has no `if`, so the failure of an earlier step skips it; the job has then failed already.
- (4) The test compares text only; the behaviour is shown by the trial and by CI.
- (5) The trial ran on Windows with Python 3.14.0; Linux rests on CI.
- (6) A coordinated change of the scenario file and of its bound hash passes this step; the frozen set's identity rests on its freeze approval (conformance-files.md section 7).
- (7) Data nested deeply enough to reach Python's recursion limit fails the step with a traceback and no ::error line.
- (8) The code pin is a copy in the same test file: a change made to the step and to that copy together passes.
- (9) Comment and blank lines of the block are not pinned.
- (10) "a byte-order mark" in the workflow header means a leading one, as in the runner; a CR byte anywhere is refused.
- (11) The CI property_test covers the runner's parser, not this step.
- (12) Two differences from the runner: an integer longer than Python's digit limit is refused by the step with an ::error line, while the runner's unwrap raises an uncaught ValueError and crashes instead of refusing; and the step's canon has no final "no canonical form" raise, which cannot be reached because floats and constants are refused first. A later task that touches unwrap should take the first up.
- (13) For NaN, Infinity and -Infinity the step's message says "a number that is not an integer", while the runner says "a constant that JSON does not have"; both refuse.

## The count (master plan section 6 point (6) (c), revision 18)
Batch 13's rise: 1 of 6 closed (DEF-0184). Batch 14's rise: 0 of 4.

## The comparison of the task branch CI, unedited
```
4d3b8c17c29e2a9c3737bbc9a868ac0f93c87cb1050098980e090451019c2478 *check_task247.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"78d3031d3376cace9db953ff6ffacdf8f16fb6cb"
count 1 (want 1): "headBranch":"task/TASK-247"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-247 contract commit c364795950279101381faa6308b5374ee5e151eb base 8ba085343520ed9cb065067b8e198de044f3c8b0
count 1 (want 1): G0 contract sha256 674785196b0dbe99d66cee79f6fab03cbdc2bfc4f92dcf7fd3a8ff1b59c531ab
count 1 (want 1): 78d3031d3376 M	.github/workflows/aieos-checks.yml
count 1 (want 1): 78d3031d3376 M	tests/integration/test_ci_set_hash_step.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 1
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): G0 scope: task TASK-247, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 321, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 321, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4495 run, 1 failed, tests from 8ba085343520ed9cb065067b8e198de044f3c8b0, src from 78d3031d3376cace9db953ff6ffacdf8f16fb6cb
lines starting FAIL: 1 (want 1)
count 1 (want 1): FAIL: test_every_refusal_calls_fail_and_fail_ends_with_1 (test_ci_set_hash_step.SetHashStep.
lines starting ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 3974 tests
count 1 (want 1): Ran 283 tests
count 1 (want 1): Ran 239 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      27 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|27 25| (want 19 16|27 25|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The comparison of the CI of main after the landing, unedited
```
1e3fbdc0161646db8533fbee29f018b7dcd8cfd8d9fc9b259f2f5a9172724286 *check_main247.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 78d3031d3376 M	.github/workflows/aieos-checks.yml
count 1 (want 1): 78d3031d3376 M	tests/integration/test_ci_set_hash_step.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 1
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1): G0 scope: no task
count 1 (want 1): GOV-003 base tests: no task
count 1 (want 1): G1 build: no task
count 1 (want 1): unit_test: no task
count 1 (want 1): integration_test: no task
count 1 (want 1): property_test: no task
count 1 (want 1): deterministic_rule: no task
count 1 (want 1): OPS-003: no task
count 1 (want 1): static_security_analysis: no task
count 1 (want 1): lint: no task
count 1 (want 1): conformance base run: outcome pass, record conformance-run-
count 1 (want 1): conformance candidate run: a push to main; no candidate run
count 0 (want 0): Ran 
count 0 (want 0): G0 FAIL
count 0 (want 0): FAIL
count 1 (want 1):      27 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|27 25| (want 19 16|27 25|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```
