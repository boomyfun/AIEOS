TASK-254 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9583, not the owner. Bound to the head 07ab66300f41ca0d6caa77d11eff84565a818915 of the branch task/TASK-254 (one task commit, tree 27519c4bb6bef5220c182d9c0956ac2f31d677a9, diff sha256 5aea8cf3114394d005fc3303b2c4612d8e9be84513e6fbe9c67aa52c24f992bc) and to the contract docs/tasks/TASK-254.yaml (sha256 07ba477ca6931fddf76343052ef00b4324efa746d40f9ae38ab5d46f1a593f16, on main at 6bc4ff05158abac8653dcdfffcb50574ffb1e7b2, base a1ec4d861e26e336a3aa507dbd08724f4d63019b). Risk critical (base_inputs.py is an evidence-defining path), autonomy L1. No human reviewed this change. All reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31). TASK-254 supersedes TASK-253 (D-9576): the branch task/TASK-253 (2211b51943b57d608475ff3ae70893d754a0ee77) stays on GitHub, was never accepted and never landed; its CI failed the deterministic_rule step with three findings, two new test modules importing other test modules.

## The change
One task commit with one AIEOS-Task: TASK-254 trailer: base_inputs.py reads, from the log, the intent claims (record.added, claim, evidence_type intent) of each id INT-<digits> that the contract's objective names, and context_compiler.py puts one item "intent:<id>" per id in layer 3, its content the canonical form of {intent, source_class, recorder, text}; the key intents of the compiler's inputs is optional. No claim, or claims that differ, make no Work Order; a contract whose objective names no id gets the Work Order it had. Two new test modules, self-contained. Specification 6 revision 10 and DM F142 (D-9570) state the rule; the source bytes are those of TASK-253's task commit.

## The acceptance criteria
- AC1 to AC4: met, within the limits below.
- AC5 scope and bytes: G0 scope "task TASK-254, commits 1, paths 4, failures 0"; the four files at the bytes the contract pins (checked by the commit script); no added line over 120; neither test file imports another test module. Met.
- AC6 CI of the task branch: aieos-checks run 48008509927 and aieos-native 48008509958, both success; Ran 4007, 287, 241 tests; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; "GOV-003 base tests: 4522 run, 0 failed"; deterministic_rule and OPS-003: files 327, findings 0; static_security_analysis and lint success; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2; "real git file modes: 5 cases as expected". Met.
- AC7 pre-registered CI: on the branch, expected_shape_task_254.txt (sha256 d8c18976295f075784752da8508a29ba4de11133a299aa7616fb870f3af47981), compared by check_task254.sh. On main after the landing (D-9584; aieos-checks run 48010498721, aieos-native 48010498731), expected_shape_main_254.txt (sha256 bb8cd4081edb654340d4da779ae50a6e0c0873cd5bdcc39b31561b31181472f5), compared by check_main254.sh. Both comparisons are below, unedited. Met.
- AC8 records: DEF-0145 gets a Log line and the status done. AC9 limits: below, with the additions of D-9583.
- Evidence profile for critical: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 0399bb8d5789d872aa311a68d21a9362e17fc7c3136aae263e93185e0a13c978; prompt file sha256 404d3b572f7f903a189b0efbdcacface440bae62e6eb284a54b9246182a16e31; it gives findings and no result word, and D-9583 reads it as passing, as D-9561 read TASK-252's) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 6f2b34dfbb8e5d90314a2248c558881aa4154e7632a3d420883b97f1d7569e9c, pass; prompt file sha256 c60a268d6adb23294cebca3ead3a20052bd42fb73a3cd29aff9d6ce08fc18632) as the cross-model pair; a second decision_agent_review by claude-opus-5-5 standing for human_review (review_h_out.md, sha256 4072f89d2280cf5ddfa9347289d2b166a94a15f4c562eef4fd99c3f9760c1228, pass; prompt file sha256 c7040926a45f50e677a32c39e13ea7544f11cb2e6d1868667077e0141eb859e7); each made without the others, all bound to the commit; and the CI's property_test (241 tests). The same three reviews were made of TASK-253's commit and passed; they did not find the CI failure, which a local run of the workflow's rule step would have shown (lesson L-0056). The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) No launched session was run with the new item; that a session then does the work is not shown. Reason: a launched session is the owner's act and a paid run.
- (2) An id is found by its written form, in the objective alone; INT-2 and INT-002 are different ids. Reason: a declared link from a contract to its intents is an open point of specification 6.
- (3) The claims are read from the local log, not from a file at the base. Reason: intents are recorded only in the log.
- (4) The budget may turn an intent into a reference. Reason: the layer's rule for every item; the hash is kept.
- (5) The item states what the claim states; nothing checks it, and any writer of the log can add a differing claim, which stops the Work Order. Reason: fail closed.
- (6) An objective that names an id as an example gets that intent, or no Work Order. Reason: no contract of docs/tasks does; the 16 launcher-made contracts in .aieos/tasks name ids INT-001 to INT-014, and the local log holds one claim of each.
- (7) The pattern is written in both modules; a test compares them. Reason: base_inputs may not import the compiler under its own import test.
- (8) The trial ran on Windows with Python 3.14.0; Linux rests on CI. Reason: the CI of the branch and of main passed.
- (9) An intent item can push another item of layer 3 into a reference. Reason: the layer's rule, the largest first.
- (10) A sole claim of any source class, a session's claim of evidence_type intent among them, is carried, shown with its class. Reason: specification 6 revision 10 does not exclude it; a launched session's protocol claims carry no evidence_type intent.
- (11) A line that corrects a claim is not read as replacing it; two differing claims stop the Work Order. Reason: fail closed.
- (12) A traces_to entry spelled "intent:<id>" collides with the item and no Work Order is made. Reason: fail closed.
- (13) Not tested alone: the skip of duplicate lines (no observable effect), the record.added condition, the early return, and a value other than the text that is not a string. Reason: the checks run together.
- (14) The compiler's docstring says an item "reads as a recorded claim" (it holds no record id, fact kind or subject) and "an id named only outside the objective is not carried" (the reader does that; the compiler refuses an entry the objective does not name). Reason: wording; the bytes are pinned.
- (15) The docstrings of base_inputs.py and context_compiler.py say "task TASK-253": the bytes are TASK-253's by the contract. Reason: a fix would change the pinned bytes.
- (16) The Work Order depends on log lines outside the task's own events: a differing intent claim appended between get_work_order and a later query would make the second build fail. Reason: fail closed.
- (17) The property test covers the compiler only; its refused branch asserts findings, not their kind, and a reference's key set is not asserted. Reason: the reader's rules have unit tests.
- (18) An intent claim with no text is refused although the record checker allows it. Reason: specification 6 revision 10 says a value that is not a string makes no Work Order.
- (19) "A contract whose objective names no id gets the same Work Order as before" is shown by reading the code and by the absent-versus-empty test, not by a test against the earlier Work Order; and the unit test's opening docstring says every log is built with eventlog.append, while its duplicate lines are built with json.dumps. Reason: wording and test strength; the bytes are pinned.

## The count (master plan section 6 point (6) (c), revision 18)
A clean-up task. DEF-0145 is closed as done with cited evidence (this CI, the reviews): batch 13's rise is 3 of 6; batch 14's stays 0 of 4. TASK-253, superseded, closes nothing and counts nothing. Next: one product task may stand before the next clean-up task (DEF-0056, DEF-0090, DEF-0162 point (c), DEF-0168 or DEF-0187 remain planned; DEF-0187 stays open and planned by D-9565).

## The comparison of the task branch CI, unedited
```
2a57da66e7c3fabc060f2e77ede2dc429f638bb3a6937efce30ee08931dc9ce9 *check_task254.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"07ab66300f41ca0d6caa77d11eff84565a818915"
count 1 (want 1): "headBranch":"task/TASK-254"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-254 contract commit 6bc4ff05158abac8653dcdfffcb50574ffb1e7b2 base a1ec4d861e26e336a3aa507dbd08724f4d63019b
count 1 (want 1): G0 contract sha256 07ba477ca6931fddf76343052ef00b4324efa746d40f9ae38ab5d46f1a593f16
count 1 (want 1): 07ab66300f41 M	src/aieos_bootstrap/base_inputs.py
count 1 (want 1): 07ab66300f41 M	src/aieos_bootstrap/context_compiler.py
count 1 (want 1): 07ab66300f41 A	tests/property/test_intent_layer_properties.py
count 1 (want 1): 07ab66300f41 A	tests/unit/test_intent_layer.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-254, commits 1, paths 4, failures 0
count 1 (want 1): deterministic_rule: files 327, changed paths 4, findings 0
count 1 (want 1): OPS-003: files 327, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4522 run, 0 failed, tests from a1ec4d861e26e336a3aa507dbd08724f4d63019b, src from 07ab66300f41ca0d6caa77d11eff84565a818915
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4007 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 241 tests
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
d5eb23e38fad7521edb75491892a10c6cc08c0c1b9be7fcc3d529dfdc0d99da6 *check_main254.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 07ab66300f41 M	src/aieos_bootstrap/base_inputs.py
count 1 (want 1): 07ab66300f41 M	src/aieos_bootstrap/context_compiler.py
count 1 (want 1): 07ab66300f41 A	tests/property/test_intent_layer_properties.py
count 1 (want 1): 07ab66300f41 A	tests/unit/test_intent_layer.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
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
