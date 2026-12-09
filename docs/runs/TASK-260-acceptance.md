TASK-260 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-09). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9744, after the review D-9743 and the decisions D-9733 to D-9742; not the owner's acceptance and not a governor result. Bound to the head b4880fca9f98019ad70c9f5863b8442489b76089 of the branch task/TASK-260 (one task commit, tree fd6ba95580b0622657e0c05a56e5f51511f9b9dd, diff sha256 8d4f78c2fe69a26a3c64f89d481cf7d0dcc8efcbc6a5ad23b3238ad87da9e18e) and to the contract docs/tasks/TASK-260.yaml (sha256 98688e330f99ef4049ee4f41c4b99d5b769a2386a55fa7aa5cf33df0c308ce7f, on main at 6d89b99a28e6b56b690f5cae84499433d1227329, base 6350cf5e6e7de5a103ce804d4e6080751a5cf370). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The other-model review is by claude-haiku-5-5 (report t260p/review_out_t260.txt, sha256 3abd02ec2973e237d88f38f75f3a77f78561949c31cde950f87215f0c18799f3) and the decision agent's own by claude-opus-5-5 (D-9743; under A97 (5), A98 (1) a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-260 trailer changing one file and adding two: src/aieos_bootstrap/decision_replay.py (33 lines added, 8 removed: the first half of _replay_acceptance moves unchanged into the helper _prepare_acceptance, which _replay_acceptance now calls; the module docstring and the printed LIMITS entry now state the accepted limit of D-9734 and name decision_replay_texts), src/aieos_bootstrap/decision_replay_texts.py (230 lines, new: check_texts and an entry main that repeat outside the CI the refusals that need the saved CI texts and the reviews text) and tests/unit/test_decision_replay_texts.py (358 lines, new: 28 tests, 24 with the steps replaced and 4 with the real steps). DEF-0137 point (1) is built as a local replay mode (D-9733, D-9734). gov-AIEOS stays at L1; governor.py, the workflow, the pins and every other test are unchanged.

## The acceptance criteria
- AC1: met. The extraction changes no finding, no order of checks and no exception text (the diff and both reviews agree; D-9743).
- AC2: met as enumerated (the steps of check_texts in the order the contract lists them); what evaluate also refuses and the check does not is in limits (3) and (12).
- AC3: met, except the usage line without a FAIL prefix for no arguments (limit (16)).
- AC4: met: 28 tests, 24 and 4 as stated; the weak tests are limits (13) and (12).
- AC5: met. The three files of the task commit have the bytes tried in the scratch clone (decision_replay.py 3f5866149abedd29da9f7d8a9503ce5eb9501b8c95bde63f33ada432b93ce98c, decision_replay_texts.py c96acc35060027e2d1f92b5609726a4fb1b0ed7446435b00977388c561194697, test_decision_replay_texts.py 5f6cf08ec0315163912a64af6c117ae0e0cbcb55391b98fe29d973a2b7a1f7bf, shown by `git show <tip>:<path> | sha256sum` and by sha256sum of the clone, D-9743 C1); numstat 33/8, 230/0 and 358/0 as the contract's SIZE line.
- AC6 and AC7 (CI): aieos-checks run 48239164359 and aieos-native run 48239164336 on the task branch, both success; Ran 4091, 287 and 246 tests; "GOV-003 evaluator change: yes (3 of 3 changed paths)"; "GOV-003 base tests: 4596 run, 0 failed"; deterministic_rule and OPS-003: files 335, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC8 (reviews): the Haiku 5.5 review (answer to its Q1: no change of findings, order or exception text; nine findings, ruled in D-9743) and the decision agent's own review (D-9743, result pass as far as the commit goes), both bound to the evaluated commit before any fast-forward of main.
- AC9 (records): the DEF-0137 Log line (point (1) built as the local replay mode; what stays open) and this record, in the records commit that follows the landing; the status of DEF-0137 stays open.
- AC10 (limits): below.

## Limits, each "Blocks v0.1: no" except where stated
- (1) No decision.acceptance record of the self-build exists, so the module's first real use is the first real run's record; the tests use stand-in values, not a real record or a real run.
- (2) No test runs a real reviews text through _reviews: the sources fixture asks for no review type.
- (3) The manifest is located by the evaluated commit in check_texts and from the acceptance record in _manifest_finding; if they disagree the result is a finding (fail closed). It includes: two readable manifest records for the evaluated commit give a finding where the CI replay accepts (a rerun of evaluate for the same commit, for example with a reviews text, can log a second manifest). Follow-up needed before the run window.
- (4) check_texts calls the private step functions of evaluate_command (_ci, _reviews, _fresh) on purpose, so that the repetition has one definition; a rename there breaks it loudly in the tests.
- (5) The entry copies the engine gate of the CI entry in a few lines and does not use the watched load.
- (6) The module and decision_replay.py run from the tree under check (GOV-003 is not met; DEF-0110).
- (7) The re-fetch of CI runs and the repetition of the ci_fetch answers are not repeated (a network use, DM A73).
- (8) The printed LIMITS entry :205 of decision_replay.py still says that the course for a commit the checkout lacks is the decision of the later workflow step (a wording point carried since TASK-259).
- (9) The trial ran on Windows with Python 3.14.0; Linux rests on CI (the branch CI passed).
- (10) Point (1) of DEF-0137 closes in full only when the saved texts of a real run have been repeated by this module, which no run has yet done.
- (11) The docstring of tests/unit/test_decision_replay_texts.py still says that the steps are stand-ins, which the class TheRealSteps no longer makes true in full (a wording point).
- (12) (Haiku findings 1, 4, 7; D-9743.) check_texts does not compare the pin lines printed in the saved CI logs with the governor pin and does not refuse a log without a pin line, as aieos evaluate does (evaluation_sources.py :248-253 and :324-325). The pin is bound only through the manifest's provenance (decision_replay.py :586-589) and the file hashes, so the gap matters only against a manifest that evaluate did not write. The real-steps fixture has no pin line, and its round trip shares the steps under test. The module docstring :7-8 and the accepted-limit text of decision_replay.py (:97-100, :207) overstate. Follow-up needed before the run window.
- (13) (Finding 3.) The test of the refusal of read_ci_data cannot tell it apart from a hash finding: a weak test, not a false pass of the code. Follow-up optional.
- (14) (Finding 5.) The entry has no -P guard (decision_replay.py has it at :166-168) and its documented use omits -B and -P. Interim condition (D-9743 C3): any run of the entry uses -B and -P. Follow-up needed before the run window.
- (15) (Finding 6.) TEXTS OK does not check the canonical form of every line of every event file as the CI entry does (decision_replay.py :848). Follow-up if the size allows, else it stays a limit.
- (16) (Finding 9.) The usage line for no arguments has no FAIL prefix (it still exits 1). Follow-up optional.
- (17) Interim condition (D-9743 C3): until the follow-up task lands on main, no TEXTS OK output of decision_replay_texts is cited as evidence for any acceptance or for the closing of DEF-0137.
- (18) The Haiku review report is saved as written without the two-space indent that the harness shows (as accepted at D-9729); the hash binds the saved file.

## The count (master plan section 6 point (6) (c))
A product task. No planned clean-up item remains after D-9717; TASK-257 and TASK-258 were accepted without a clean-up task between them (a departure from revision 18 found at D-9716; this task does not repair it). Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0137 stays open.

## The comparison of the task branch CI, unedited
```
8374d335304d88701840c09a8719d9dd35dbcf496d15bd96f9e9709c098a61f9 *check_task260.sh
ids: tip b4880fca9f98019ad70c9f5863b8442489b76089 contract commit 6d89b99a28e6b56b690f5cae84499433d1227329 contract base 6350cf5e6e7de5a103ce804d4e6080751a5cf370 contract sha256 98688e330f99ef4049ee4f41c4b99d5b769a2386a55fa7aa5cf33df0c308ce7f log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t260p/at_t260_branch/log_48239164359.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b4880fca9f98019ad70c9f5863b8442489b76089"
count 1 (want 1): "headBranch":"task/TASK-260"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-260 contract commit 6d89b99a28e6b56b690f5cae84499433d1227329 base 6350cf5e6e7de5a103ce804d4e6080751a5cf370
count 1 (want 1): G0 contract sha256 98688e330f99ef4049ee4f41c4b99d5b769a2386a55fa7aa5cf33df0c308ce7f
count 1 (want 1): b4880fca9f98 M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): b4880fca9f98 A	src/aieos_bootstrap/decision_replay_texts.py
count 1 (want 1): b4880fca9f98 A	tests/unit/test_decision_replay_texts.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-260, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 335, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 335, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4596 run, 0 failed, tests from 6350cf5e6e7de5a103ce804d4e6080751a5cf370, src from b4880fca9f98019ad70c9f5863b8442489b76089
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4091 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 246 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The comparison of the CI of main after the landing, unedited
```
2a8b073c53712057ca1a13b0739790d84532b9052bb62e2cc94f0a9ea5e00d58 *check_main260.sh
tip b4880fca9f98019ad70c9f5863b8442489b76089 prefix b4880fca9f98
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b4880fca9f98019ad70c9f5863b8442489b76089"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): b4880fca9f98 M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): b4880fca9f98 A	src/aieos_bootstrap/decision_replay_texts.py
count 1 (want 1): b4880fca9f98 A	tests/unit/test_decision_replay_texts.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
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
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```
