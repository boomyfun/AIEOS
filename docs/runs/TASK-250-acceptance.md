TASK-250 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9540, not the owner. Bound to the head 5c433ac7779b34a961c816693689850d60b6ccf3 of the branch task/TASK-250 (one task commit, tree 2602c3b6118695639d1ad8d26609d48299131263, diff sha256 307fa1f8f98870540427bc3608dd7c9912a1db4f8386335d66e712eb55f95639) and to the contract docs/tasks/TASK-250.yaml (sha256 2acd3f2902f5cebcfd4d82cc5eb80bc9e709d0302638320ecc194c48831cddec, on main at c9a89f9f7cdf64db767e14619a8be3478b939c96, base 66981a32bd23d35c5dfdbc7eea9a118c9f8d45be). Risk critical, autonomy L1. No human reviewed this change. All reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

TASK-250 supersedes TASK-249, which was not accepted and not landed (D-9531): "cat-file tree" follows a commit or tag id to its tree.

## The change
One task commit with one AIEOS-Task: TASK-250 trailer changing src/aieos_bootstrap/evaluation.py, src/aieos_bootstrap/conformance.py and nine test modules: the file-mode check of the changed paths reads a tree as its raw bytes, and only after "cat-file -t" of the id answered "tree"; the conformance runner's read stand-in answers the same two forms (conformance-files.md revision 17, DM F141). First of the two tasks of DEF-0166.

## The acceptance criteria
- AC1 to AC5: met, within the limits below.
- AC6 scope and bytes: G0 scope "task TASK-250, commits 1, paths 11, failures 0"; the eleven files at the bytes the contract pins (checked by the commit script). Met.
- AC7 CI of the task branch: aieos-checks run 47974438977 and aieos-native 47974438898, both success; Ran 3987, 283, 239 tests; "GOV-003 evaluator change: yes (11 of 11 changed paths)"; "GOV-003 base tests: 4502 run, 182 failed", reported only, all in nine test modules of the write set; deterministic_rule and OPS-003: files 321, findings 0; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2. Met.
- AC8 pre-registered CI: on the branch, expected_shape_task_250.txt (sha256 927ec4db4f17d102929c0cb0b89746dc042b00154b606679d912d3de2fe28495), compared by check_task250.sh. On main after the landing (D-9541; aieos-checks run 47976150325, aieos-native 47976150312), expected_shape_main_250.txt (sha256 f5c89445af8ba85487f70050a0a29d0f9a6bb2995a15b1883afc05a2ee324f91), compared by check_main250.sh. Both comparisons are below, unedited. Met.
- AC9 records: one Log line in DEF-0166, stated to the decision agent before the commit. AC10 limits: below, as D-9540 corrected them.
- Evidence profile for critical: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 2bfc454adf698c1c0cb89b143b1add20515176cd49aa8ec73e0c1c5ec90b03fc; prompt file sha256 aed4e9811daed0130eebf185f716230f022559feed1e680e0cca72af7f6df2ef) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 baab866341773eba3c7a4ed5f76a95eda2038e41ac0d2e3c431ad3298da040f3, pass; prompt file sha256 d32b1d4e62a8f635d1531d3191b9c10fc50329321faad46e98b01f6b338f3c8a) as the cross-model pair; a second decision_agent_review by claude-opus-5-5 standing for human_review (review_h_out.md, sha256 d8528d9716ae2b32e1b6556f3f4e7b9f53324644ab4a4bc8b730ac26069d593a, pass; prompt file sha256 adfc37d143d8396b80d3a68e564223b96e0503415b6fc6722694d54f1410af89); each made without the others, all bound to the commit; and the CI's property_test (239 tests). The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) One CI test (tests/integration/test_evaluation_repo.py) reads real git output through "cat-file -t" and "cat-file tree", for the regular files and folders of TASK-026's commits only. No CI test reads real git output holding a symlink, a gitlink, a name git would quote, or a folder entry naming a commit or tag; that git follows a commit or tag id is shown with stand-ins only. Reason: the second task of DEF-0166.
- (2) A changed path that is not UTF-8 is still refused. Reason: gitread.parse_paths, unchanged.
- (3) The test stand-ins build raw trees from their own listings, not from git. Reason: a test module may start no process.
- (4) The trial ran on Windows with Python 3.14.0; Linux rests on CI. Reason: the CI of the branch and of main passed.
- (5) The base's tests for the old reads fail against the change and are reported only. Reason: they answer the old reads.
- (6) A changed path with a control character in its name is now listed. Reason: the name is read as it is.
- (7) The raw tree parser exists twice (evaluation and scope_reconcile). Reason: scope_reconcile was forbidden to this task.
- (8) The property tests use ASCII names and regular modes only; the property test's random read failure hits only commit and diff reads; no property test makes an id read as a tree be a commit or tag. Reason: unit tests cover these cases.
- (9) The parser accepts a zero-padded or 5-digit mode and the names "." and "..". Reason: a changed path with such a mode is still refused as not regular.
- (10) Other readers still read trees as text. Reason: DEF-0193.
- (11) An entry's id length is taken from the length of the tree's own id; a mixed case refuses. Reason: it fails closed.

## Nits, not fixed
The docstring "needs four reads" in test_evaluation_modes.py (four objects, six reads); the sentence "a name of any bytes other than NUL and "/" is an entry" (an empty name is refused); the docstring at tests/unit/test_runner_cb.py:339 is stale and no unit test covers the runner's two tree answers (the conformance base run exercises them); a result that is not bytes would raise instead of refusing; the cap test does not pin that a refused object gets no "-t" read; review t's points 5b (the folder case of a quoted name is tried with one name) and 5d (the docstring says "not octal digits" where the rule is five or six octal digits).

## The count (master plan section 6 point (6) (c), revision 18)
A clean-up task; it closes no item by itself. DEF-0166 stays open and is counted only with its second task.

## The comparison of the task branch CI, unedited
```
ff2220a04ced199eb83abb5980a45d70cddff5c510101f06a73644d74f415ae5 *check_task250.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"5c433ac7779b34a961c816693689850d60b6ccf3"
count 1 (want 1): "headBranch":"task/TASK-250"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-250 contract commit c9a89f9f7cdf64db767e14619a8be3478b939c96 base 66981a32bd23d35c5dfdbc7eea9a118c9f8d45be
count 1 (want 1): G0 contract sha256 2acd3f2902f5cebcfd4d82cc5eb80bc9e709d0302638320ecc194c48831cddec
count 1 (want 1): 5c433ac7779b M	src/aieos_bootstrap/conformance.py
count 1 (want 1): 5c433ac7779b M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): 5c433ac7779b M	tests/integration/test_writer_files.py
count 1 (want 1): 5c433ac7779b M	tests/property/test_evaluation_properties.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_failed.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_modes.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_repeated.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_sources.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_violation.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (11 of 11 changed paths)
count 11 (want 11): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 11 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): G0 scope: task TASK-250, commits 1, paths 11, failures 0
count 1 (want 1): deterministic_rule: files 321, changed paths 11, findings 0
count 1 (want 1): OPS-003: files 321, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4502 run, 182 failed, tests from 66981a32bd23d35c5dfdbc7eea9a118c9f8d45be, src from 5c433ac7779b34a961c816693689850d60b6ccf3
lines starting FAIL: or ERROR: 182 (want 182)
of them outside the nine modules: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 3987 tests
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
00457ae8e22dc8b4ff3e59bdddcc5585eff96e2d28521b8c0592eb512323b719 *check_main250.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 5c433ac7779b M	src/aieos_bootstrap/conformance.py
count 1 (want 1): 5c433ac7779b M	src/aieos_bootstrap/evaluation.py
count 1 (want 1): 5c433ac7779b M	tests/integration/test_writer_files.py
count 1 (want 1): 5c433ac7779b M	tests/property/test_evaluation_properties.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_failed.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_modes.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_repeated.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_sources.py
count 1 (want 1): 5c433ac7779b M	tests/unit/test_evaluation_violation.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (11 of 11 changed paths)
count 11 (want 11): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 11 changed paths are owner-kept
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
