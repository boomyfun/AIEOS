TASK-255 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-08). Decided by: decision agent (A41, A51), D-9593, not the owner. Bound to the head 1ba6dd9ac1de28bbe44d7d748552e820fb85f80c of the branch task/TASK-255 (one task commit, tree fa43f5ed000d00e2291c409607f571ded1b39ea5, diff sha256 9412f4a0616377d4e8ae57b5e8fad03a285ecb1269501305b3f67e452ce19804) and to the contract docs/tasks/TASK-255.yaml (sha256 6a7efab4522b815f4fa4f2d3feb1fc09d3c21d2def620fe2b01d44864b89d7a7, on main at 71471bb48d4957c5796f6e3336cc942071d5b192, base 804cf3e0eeb47f31fe8b808e5817b256317e3511). Risk high, autonomy L1. No human reviewed this change. Both reviews and this acceptance are same-lineage, not independent (all Claude, the same vendor); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-255 trailer adding src/aieos_bootstrap/defer_command.py and two test modules: one function, run(argv, environ, clock, record=None), takes a command line (open, limit, drop or close, with the flags that the contract spells) and gives an exit code and its text, over the recorder of deferred items; exit 0 recorded, 1 refused, 2 a wrong form; refused inside a runtime. No command calls it and cli.py is not changed (D-9586: a new name in COMMANDS would change tests that the base pins). Fifth code step of DEF-0158 (DM A83).

## The acceptance criteria
- AC1 to AC4: met, within the limits below.
- AC5 scope and bytes: G0 scope "task TASK-255, commits 1, paths 3, failures 0"; the three files at the bytes the contract pins (checked by the commit script and by the push script's diff hash); no added line over 120; the module has no __main__ and imports json, re and deferred_item_record; neither test file imports another test module. Met.
- AC6 CI of the task branch: aieos-checks run 48017392028 and aieos-native 48017391869, both success; Ran 4015, 287, 242 tests; "GOV-003 evaluator change: yes (3 of 3 changed paths)"; "GOV-003 base tests: 4535 run, 0 failed"; deterministic_rule and OPS-003: files 330, findings 0; static_security_analysis and lint success; conformance base run pass; replay 21, passed 19, failed 0, not replayed 2; "real git file modes: 5 cases as expected". Met.
- AC7 pre-registered CI: on the branch, expected_shape_task_255.txt (sha256 0bf838164acfffa5a22f9bb467bb531005c96cc2a2a972e5f129053d32c7a493), compared by check_task255.sh. On main after the landing (D-9594; aieos-checks run 48019387462, aieos-native 48019387720), expected_shape_main_255.txt (sha256 70320428cbbc8259350f3f8b1e0cd13b46a6ac27306336e0d9fc0826aa2f09df), compared by check_main255.sh. Both comparisons are below, unedited. Met.
- AC8 records: one Log line in DEF-0158. AC9 limits: below, with the additions of D-9592 and D-9593.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review_t_out.md, sha256 2f039abc4f9d517eb26aa9f31ec22bc991aa21e970b4d63a8214bc348ccf7b36; prompt file sha256 51286c9802ab2aed33cb7a05f8c2fcc13db113740bc908c71b375132b71fc85e; it gives findings and no result word, and D-9593 reads it as passing, as D-9583 and D-9561 did) and decision_agent_review by claude-opus-5-5 (review_g_out.md, sha256 3ab1d18e462e5a8c5411b3b851a1e0e6d36c3d447423598af63cce19666595bd, pass; prompt file sha256 98047c5b342cf1009bcfe36e83fdbda5c3433e87f6e918e9bedbda70fa8a036a), each made without the other, both bound to the commit. The CI's property_test ran 242 tests. The engine pin and the governor pin are unchanged.

## Limits, each "Blocks v0.1: no"
- (1) No command line calls the module: the entry of the CLI, `list`, the status numbers, the Work Order touch and the flow limit are later steps, and specification 7's next revision is to say how an item whose record_id was taken outside the recorder is ended. Reason: they are the later steps of DEF-0158.
- (2) The arguments are the caller's statement; the module checks their form and the recorder checks the record. Reason: specification 7 says so.
- (3) The answer's form is checked, not its truth. Reason: the recorder is the module's own package.
- (4) A read_log or an append that raises inside the recorder is caught here as one finding. Reason: the command reports it.
- (5) --path is a list of distinct values by the record checker's rule, which the recorder reports. Reason: one rule, one place.
- (6) The trial ran on Windows with Python 3.14.0; the CI runs on its own. Reason: the CI of the branch and of main passed.
- (7) The runtime variables are copied from cli.py, not shared. Reason: the module is not wired into cli.py yet.
- (8) --commit is not checked at the parse: a bad sha gives exit 1 "refused form" from the recorder, not exit 2; the module docstring's "Any other argv is a wrong form: exit 2" says more than the code does. Reason: the contract's AC2 does not name the commit; the recorder refuses it.
- (9) A whitespace-only value is accepted, as the record checker's rule allows. Reason: one rule, one place.
- (10) A "done" answer from a caller-supplied recorder with a reason, with findings or with a missing record_id or event_id gives exit 0 with "record None". Reason: the real recorder never does; the form check is the contract's AC2 wording.
- (11) A raise gives "a step raised X" and does not say that the line may already have been written. Reason: a second run shows it as "refused repeated".
- (12) With --json a raise prints a text line, not JSON. Reason: the contract does not ask for JSON there.
- (13) A BaseException (KeyboardInterrupt) is not caught. Reason: the contract says run never raises an Exception.
- (14) Not tested alone: an environment whose "in" raises, the per-finding and the reason and event_id form checks, fullmatch against a prefix, a value that is not a string, a one-sided wrong-form property check; the unit test's stand-in append ignores expected_log_sha256. Reason: the checks run together; the recorder's guard is the recorder's.
- (15) Wording: "one function" for a module of eight, "as the contract spells them", and "commit is given for close only" while the keyword is always passed (None otherwise). Reason: the bytes are pinned.

## The count (master plan section 6 point (6) (c), revision 18)
The one product task between the clean-up task TASK-254 and the next clean-up task. No item is closed. Batch 13's rise: 3 of 6; batch 14's: 0 of 4. DEF-0158 stays open. Planned items still open: DEF-0056, DEF-0090, DEF-0162 (point (c)), DEF-0168 and DEF-0187.

## The comparison of the task branch CI, unedited
```
78657530727d35ac26960885ec4f96a457f99698c5978e301d35feda9c6a8a91 *check_task255.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"1ba6dd9ac1de28bbe44d7d748552e820fb85f80c"
count 1 (want 1): "headBranch":"task/TASK-255"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-255 contract commit 71471bb48d4957c5796f6e3336cc942071d5b192 base 804cf3e0eeb47f31fe8b808e5817b256317e3511
count 1 (want 1): G0 contract sha256 6a7efab4522b815f4fa4f2d3feb1fc09d3c21d2def620fe2b01d44864b89d7a7
count 1 (want 1): 1ba6dd9ac1de A	src/aieos_bootstrap/defer_command.py
count 1 (want 1): 1ba6dd9ac1de A	tests/property/test_defer_command_properties.py
count 1 (want 1): 1ba6dd9ac1de A	tests/unit/test_defer_command.py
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
count 1 (want 1): G0 scope: task TASK-255, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 330, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 330, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4535 run, 0 failed, tests from 804cf3e0eeb47f31fe8b808e5817b256317e3511, src from 1ba6dd9ac1de28bbe44d7d748552e820fb85f80c
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4015 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 242 tests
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
d4a1a907e88c0d2afad715a0c5a9e57899e3764ada96bc97010f069bf41a3441 *check_main255.sh
count 1 (want 1): statuses: completed completed
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 1ba6dd9ac1de A	src/aieos_bootstrap/defer_command.py
count 1 (want 1): 1ba6dd9ac1de A	tests/property/test_defer_command_properties.py
count 1 (want 1): 1ba6dd9ac1de A	tests/unit/test_defer_command.py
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
