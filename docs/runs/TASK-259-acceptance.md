TASK-259 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-09). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9730, after the review D-9729 and the decisions D-9716 to D-9728; not the owner's acceptance and not a governor result. Bound to the head 3a40c42930f831809bb35e7c2f53f45c03a1f071 of the branch task/TASK-259 (one task commit, tree 22c06d1fa656d74323d846dc178b49d30c671dab, diff sha256 1a87cf323b05b53dc115e5f3ca578cf20eac7be65768e96addea792e24b5a924) and to the contract docs/tasks/TASK-259.yaml (sha256 3187f3be1947756b62cce1382400e6876e9fbcf1241888e989e7fdf5b2130b07, on main at f6d70e6f6f7e48cf58a6588f93db44f9d4930f80, base 3cc63ba67432cff74818002eef49680906e83a4f). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The other-model review is by claude-haiku-5-5 (report t259p/review_out_t259.txt, sha256 2a42f410b828ef03dcc1b633ccc177c3ed5fc6618e7f3aebe6dc9e3d2a5e672f) and the decision agent's own by claude-opus-5-5 (D-9729; under A97 (5), A98 (1) a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-259 trailer changing two files: src/aieos_bootstrap/decision_replay.py (19 lines added, 10 removed; _manifest_finding takes the last parameter record_events and, besides the record.added payloads, reads the task's payloads of the other types of evaluation.RECORD_EVENTS for the record_id guard only, never as the manifest, with no event id compared; the one call site passes evaluation.RECORD_EVENTS; four docstring points corrected) and tests/unit/test_decision_replay_acceptance.py (27 added, 2 removed: three new tests, the helper violation_of, the keyword detected of World and the name evaluation_intake in GATED). The replay of a decision.acceptance line now refuses a log that holds, before the line, a violation.detected payload of the task under the manifest's record_id with other content, as aieos evaluate does (DEF-0137, D-7613 C2). The refusals that need the saved CI data or the reviews text are not repeated (DEF-0137 Log of 2026-12-09, D-9720). gov-AIEOS stays at L1; governor.py, the workflow, the pins and every other test are unchanged.

## The acceptance criteria
- AC1: met. _manifest_finding (decision_replay.py :549-602) with the new last parameter and the guard at :600-601; the call site passes evaluation.RECORD_EVENTS.
- AC2: met. The candidates for the manifest stay the record.added payloads; the record.added rule is unchanged; no event id is compared for a violation.detected payload.
- AC3: met. Three new tests, the helper, the keyword and GATED; the equal-content case cannot arise (a valid violation.detected payload has outcome blocking and blocking_kind violation, the manifest payload neither) and is not tested (D-9721). The three new tests show "ok" in the CI log.
- AC4: met, read as: "nothing else of the docstring changes" means the module docstring; the docstring of the function _manifest_finding also changes, to state AC1 and AC2 (D-9729).
- AC5: met. The task commit changes the two files of the write set and no other, with the bytes tried in the scratch clone (decision_replay.py 8737faa03c731f9b9d5313f7bba0bf507cb5a53713e0437e31ab96380feab153, test_decision_replay_acceptance.py ccbfe1b842da06efd4ee0a6001721b2e2bd772b47d0c7ab9490ecc2b7bd4bbca; numstat 19/10 and 27/2 as the contract's SIZE line).
- AC6 and AC7 (CI): aieos-checks run 48227612829 and aieos-native run 48227612837 on the task branch, both success; Ran 4063, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; "GOV-003 base tests: 4593 run, 0 failed" (the number with one precedent, pre-registered and as expected); deterministic_rule and OPS-003: files 333, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below. Met.
- AC8 (reviews): the Haiku 5.5 review (found no false and no missed refusal, AC1 to AC4 met; findings ruled in D-9729) and the decision agent's own review (D-9729, result pass), both bound to the evaluated commit before any fast-forward of main.
- AC9 (records): the DEF-0137 Log line (the point of D-7613 C2 done; the refusals that need the saved CI data or the reviews text stay open with the design question of the Log of 2026-12-09; status open) and this record, in the records commit that follows the landing.
- AC10 (limits): below.

## The header of the contract
Header line 1 of docs/tasks/TASK-259.yaml lists "decisions D-9716 to D-9722 and the decision that approves this text" and omits D-9723, which set the amendments A1 to A3 and the base_commit (D-9724 C5, D-9729 C2). The text of the contract is unchanged and was approved as drafted at D-9724.

## Limits, each "Blocks v0.1: no" except the first
- (1) (DEF-0137's own open point, "Blocks v0.1: yes" there): the refusals of aieos evaluate that need the saved CI data or the reviews text (read_ci_data, ci_evidence, read_reviews and its guard) are still not repeated; until a design lands, no decision.acceptance record of a real run is relied upon (BT4).
- (2) The replay reads the violation.detected payloads of the task in the log before the line, as the command does; a payload of another task is not read.
- (3) The replay runs from the tree under check (GOV-003 is not met by it; DEF-0110).
- (4) The trial ran on Windows with Python 3.14.0; Linux rests on CI (the branch CI passed).
- (5) The wording points of the workflow comment and of test_decision_replay_real_record.py (DEF-0137 Log of 2026-12-07) are in files this task does not change and stay open.
- (6) The equal-content case of a violation.detected payload is not tested, because it cannot arise.
- (7) Test (ii) (a violation payload under another record_id) asserts only that no finding begins "manifest:"; the replay of that world likely fails for another reason (a violation REJECTs), so the test does not show that the replay passes.
- (8) Test (iii) (a manifest-shaped violation payload alone is not taken as the manifest) also passes on the base code; it guards against a later regression.
- (9) No test covers another task's violation under the manifest record_id, a violation before the manifest line, or a violation after the acceptance line. Trigger: the next change of decision_replay.py or its acceptance tests.
- (10) Wording points still open in decision_replay.py: the LIMITS tuple at :203 still prints "the course for such a record is the decision of the later workflow step" (the phrase AC4 retired in the docstring); :205 does not say that the violation.detected point is done; the pin sentence at docstring :100-102 sits in the same sentence as the commit-fetch limit. Same trigger as (9). Carried in the DEF-0137 Log line.
- (11) The Haiku review report is saved as written without the two-space indent that the harness shows (departure, accepted at D-9729); the hash binds the saved file, the original is in the reviewer's transcript.

## The count (master plan section 6 point (6) (c))
A product task. No planned clean-up item remains after D-9717; TASK-257 and TASK-258 were accepted without a clean-up task between them (a departure from revision 18 found at D-9716; this task does not repair it). Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0137 stays open.

## The comparison of the task branch CI, unedited
```
4bbdf9c6f40e98a6a0a0f053e57124bc15f05d03453db545b7cd47e1c9e28d58 *check_task259.sh
ids: tip 3a40c42930f831809bb35e7c2f53f45c03a1f071 contract commit f6d70e6f6f7e48cf58a6588f93db44f9d4930f80 contract base 3cc63ba67432cff74818002eef49680906e83a4f contract sha256 3187f3be1947756b62cce1382400e6876e9fbcf1241888e989e7fdf5b2130b07 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t259p/at_t259_branch/log_48227612829.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"3a40c42930f831809bb35e7c2f53f45c03a1f071"
count 1 (want 1): "headBranch":"task/TASK-259"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-259 contract commit f6d70e6f6f7e48cf58a6588f93db44f9d4930f80 base 3cc63ba67432cff74818002eef49680906e83a4f
count 1 (want 1): G0 contract sha256 3187f3be1947756b62cce1382400e6876e9fbcf1241888e989e7fdf5b2130b07
count 1 (want 1): 3a40c42930f8 M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): 3a40c42930f8 M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-259, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 333, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 333, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4593 run, 0 failed, tests from 3cc63ba67432cff74818002eef49680906e83a4f, src from 3a40c42930f831809bb35e7c2f53f45c03a1f071
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4063 tests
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
73f0f969326033522b074ae038d0a7101d92d5542885e24a2b5cb3ba10a283c3 *check_main259.sh
tip 3a40c42930f831809bb35e7c2f53f45c03a1f071 prefix 3a40c42930f8
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"3a40c42930f831809bb35e7c2f53f45c03a1f071"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 3a40c42930f8 M	src/aieos_bootstrap/decision_replay.py
count 1 (want 1): 3a40c42930f8 M	tests/unit/test_decision_replay_acceptance.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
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
