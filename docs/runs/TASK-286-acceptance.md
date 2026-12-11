TASK-286 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-12). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10251, after the decisions D-10228 to D-10250; not the owner's acceptance and not a governor result. Bound to the head e507345d53bf9fe7f4e820c6697cacac1002c3ca of the branch task/TASK-286 (one task commit, tree b050908b7a987a6554761e501c7821ffc5b0af86, diff sha256 650bc89ccfabdf59a007d71bc69ba45b643dcaf367df9c19bb10e26556431ff1) and to the contract docs/tasks/TASK-286.yaml (sha256 7a81eed0c39826714886013f2036081596b18dffdade8e4f43da7ab6bba09459, on main at a21e21fd5cbd340171597e09dc1835dfd7e1d616, base e5f90ec513a98befb0a5ea2fb718caf88b1e1b07). Risk high; owner_kept_act false (docs/tasks/TASK-286.yaml :139; the decision agent accepts, :10). No human reviewed this change. The high profile (AC8): an other-model review and a separate decision-agent review, both read-only, written alone, and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-286 trailer and three files, all MODIFIED and all in the write set (docs/tasks/TASK-286.yaml :28-32): src/aieos_runtime/claude_starter.py (numstat +6 -1: the constant DISALLOWED_TOOLS, a tuple of the five names Agent, CronCreate, RemoteTrigger, SendMessage, PushNotification, and the two last elements of the one subprocess.run list, '--disallowed-tools' and the starred DISALLOWED_TOOLS, 18 elements in all), tests/property/test_claude_starter_properties.py (+2 -2) and tests/unit/test_claude_starter.py (+14 -2). It is revision 19's clean-up task after TASK-285: the second layer of DEF-0180, behind the CI rule of revision 49 (its own A66 commit, D-10199 to D-10205), and the third accepted task of batch 22.

## The acceptance criteria (numbering of the contract; lines of t286k/t286.diff, t286k/check_out_t286.txt and the trial outputs in t286f and t286g; D-10251 REASONS 1 to 10)
- AC1: met. t286.diff :26-29 (the list), :19 (the constant); CI deterministic_rule files 351, changed paths 3, findings 0.
- AC2: met, with limit (i). t286.diff :62-66 (ARGS, 18), :75-76, :84-91 (the new test), :42 and :51 (the property test).
- AC3: met. V0 28 tests, 2 failures; V0p 11 tests, 1 failure; M1 to M5 each 28 tests, failures 2, the two named tests (t286f/v0.txt, v0p.txt, m1.txt to m5.txt).
- AC4: met. check_out_t286.txt shows three M paths, exactly the write set; SEC-003 0; +6 -1, +2 -2, +14 -2; the longest added line is exactly 120 characters (t286.diff :42); no CR and no non-ASCII found by the reviews; the blob values and the tree are worker-supplied, checked again by the route at push time.
- AC5: met. 4320 in 134 modules, 287 in 50, 248 in 53, no module failing (t286g/trial_full_286g.txt :2-4); the CI ran 4320, 287 and 248 on the tip.
- AC6: met, with the departure of section "Departures": 'GOV-003 evaluator change: yes (2 of 3 changed paths)' with two path lines, 43 entries, OPS-002 '0 of 3'; G0 scope 1, 3, 0; deterministic_rule 351, 3, 0; OPS-003 351, 0; the conformance base run passes, no candidate run; 'GOV-003 base tests: 4854 run, 2 failed' with exactly the two failing names of the BASE TESTS line; five 'No issues identified.'; replay 21, 19, 0, 2; the comparison with the shape file made before the push printed 'mismatches: 0' over 50 lines, with no lag case.
- AC7: met as expected_ac7.txt defines it (D-10249): one new transcript in the clone's projects folder, none in E--AIEOS, version 2.1.334 only, the four deferred names absent in the transcript's only delta (present in the control, the TASK-215 transcript), AC7a-calls 0, an rc line (rc 1, see "The AC7 launch").
- AC8: met. R1 (other-model) and R2 (decision-agent) both name the tip and were made while main was the contract commit (section "The reviews").
- AC9: met by this record: DEF-0180 is closed as done with a dated Log line; each touch-list item has a state (section "Touch list and B5b"); every number of point (6) (d) is stated; limits (a) to (g) are copied from the contract and (h) to (n) are added.

## Departures
AC6 (docs/tasks/TASK-286.yaml :90-91) says 'GOV-003 evaluator change: yes (3 of 3 changed paths)' and one path line for each of the three files; and the header line 9 says 'both src and tests paths are GOV-003 evaluator paths'. Both are wrong as worded: src/aieos_runtime/** is not on the workflow's EVALUATOR list (.github/workflows/aieos-checks.yml :644-648; copy :736-740), tests/unit/** and tests/property/** are. The CI printed 'yes (2 of 3 changed paths)' with two 'GOV-003 evaluator path:' lines, which is right; this is not a CI failure. The contract is not changed (it is public on main).

## The AC7 launch
The trial launch of AC7 (D-10243 to D-10249), one real launch of the pinned build 2.1.334 with the starter of the task tip in a scratch clone, transcript ac011358-c8c4-4aff-9a30-8d51dcd809a2. Facts of the kit (limit (l)): the clone's decision matrix held one scratch row, not in the repository; its contract was approved by `aieos approve --class decision_agent --by D-10247` inside the scratch clone only; the clone was the task tip plus three local commits and had no git identity, so the launcher's capture step refused ('identity: user.name or user.email is absent, empty or unsafe') after the starter returned, and the launch printed rc 1; no real task was approved. Findings (F1 to F7 of D-10249): F1 the rc 1 above, a defect of the scratch kit and outside AC7; F2 the program's warning that the stored sign-in can end at any time until 2026-12-14 (renewing it is the owner's act, who was told); F3 ~/.claude/.credentials.json, sessions and backups newer than the before-listing, the file never opened; F4 three plugin-store files changed, as at earlier launches (DEF-0180 Log); F5 'agent listing: not seen' (the control saw one), Agent shown only as not called successfully; F6 the session was offered ScheduleWakeup, WebFetch, WebSearch, Monitor, CronList and CronDelete, none called; F7 the four deferred names are exact tool names of 2.1.334 (present in the control without the switch, absent with it).

## The reviews
Two read-only reviews of the tip e507345d53bf9fe7f4e820c6697cacac1002c3ca, each in its own instance; each prompt is a brief file bound to the tip, the contract and the pins; each record is the transcript's SubagentHandback input.message, extracted unchanged by a create-only script; the model was read from the assistant messages only.
- R1, the other_model_review: claude-haiku-5-5, agent a6e26f3e87fd834e1; brief t286k/review_brief_t286.txt b37ab0ce577fdf7965ca749ba1b2dc457de7e8cf520cbc7d6a7495a29ef95f34; record t286k/review_out_raw_t286_t.txt 7a030cfdc61950590f57e711a5f78bf15ffbe479d28d82617de5ad76bbf4ded7.
- R2, the decision_agent_review: claude-opus-5-5, agent a542fc2b614a60c9c; brief t286k/review_g_brief_t286.txt 43d614831d5976317f5b46c658b7fb313d5f7c9bebd2aaf7432da22650e6d12f; record t286k/review_out_raw_t286_g.txt 2d17849928a5aedcf85e48f00547514cf2a5ca70c9a642e833b77a35b153aee3.
Both found the false docstring sentence and the contract's wording errors; R2 alone found the overclaiming docstring text and G4 (the rule window of revision 49). No finding breaks a criterion; none can make a check or the governor give a wrong result as the starter behaves today. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 is the decision agent's own lineage. Both are advisory (A31).

## The finding rulings (D-10251)
- R1 1 = R2 Finding 1 (module docstring 'Each pinned name below is bound once, to a constant string' false for the tuple), R2 Finding 2 ('the tools that start another agent or reach outward' overclaims; say 'five of the tools') and R1 14 (CronCreate): true; limit (k).
- R1 2 and R2 G6 (header line 9, AC6 :90-91): true; section "Departures"; limit (n).
- R1 3 and contract limit (b) (the rule's messages, 'exactly 14 elements (revision 20)'): true; DEF-0211.
- R1 4, R1 5 and R2 Q1 (no assertIsNone; the property test pins the length only; nothing but the CI rule checks that the starred name is used): true; limit (i).
- R1 7 (a second same-value binding is caught only by the rule; a setattr rebinding by nothing) and contract limit (c): true; DEF-0211.
- R1 10 (iii) and R2 G2, R1 10 (ii) and R2 G3 (settings, hooks, plugins re-allowing; denial by name only): true; limit (j). R1 10 (iv) (the variadic switch is safe only while last; the rule's order check holds it): limit (k). R1 10 (i) and R2 G1: answered for four names by F7; for Agent limit (h).
- R1 11 (the trial named clones, not the tip): limit (n); the CI on the tip reproduced the counts and the two base FAIL names. R1 15 (the next free number): taken by command at the records. R2 G4: closed by the landing. R2 G5: answered by AC7.
- F1 to F7: limits (l), (m), (h), (j) as above; none is a product item.

## Limits, each 'Blocks v0.1: no'
Common reason: none can make a check or the governor give a wrong result, lose a record or expose a secret; the starter's list is pinned by tests and by the CI rule. Not fixable in the task: the bytes are pinned by AC4 in a contract that is public on main.
- The contract's limits (AC9, docs/tasks/TASK-286.yaml :111-119), copied by script: (a) the CI rule pins the five names the starter asks the runtime to deny, not what the runtime then denies; the effect of the switch on the pinned program is shown only by the launch of AC7; (b) review finding 1 of revision 49: the element-mismatch message of the starter rule still ends "(revision 20)" for the starred element; (c) review finding 2 of revision 49, inherited: the starter rule is static; a star import other than from os, or a runtime rebinding through globals, setattr or vars, is not refused by it; (d) one new Deferred item for (b) and (c), whose number is the next free number found by command at the records commit (DEF-0211 is expected), opened by the records commit after the acceptance; (e) the variant runs and the analysers ran at f343fa0f on blobs equal to those of the re-run; (f) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04; (g) the GOV-003 base tests fail two tests by design, as predicted.
- (h) Agent: only 'not called successfully' is shown and any agent listing was 'not seen'; the four other names are shown exact by the control.
- (i) Test strength: the new test has no assertIsNone(error) and its index assertion is redundant; the property test pins length 18 and no name, with no mutant run on it; only the CI rule checks that the starred name is used.
- (j) Tools still offered to a launched session (F6): ScheduleWakeup, WebFetch, WebSearch, Monitor, CronList, CronDelete; re-allowing through settings, hooks or plugins is not shown; the denial is by name only (Bash and MCP reach outward).
- (k) Wording: the module docstring sentence 'Each pinned name below is bound once, to a constant string' is false for the tuple; the new docstring text 'the tools that start another agent or reach outward' overclaims; the switch is safe only while it is last.
- (l) The AC7 kit facts above (the scratch row, the scratch approval, three local commits, no git identity, rc 1, no real task approved).
- (m) F2, F3 and F4 above (sign-in warning; credentials file, sessions, backups newer; three plugin files).
- (n) Evidence: the contract's AC6 and header line 9 wording (section 'Departures'); the trial ran in clones whose blobs equal the tip's by command (worker-supplied); the base-tests src was scratch commit 6d87e4d2; the models, agent ids and hashes are worker-supplied; R1 (other-model) and R2 (same lineage) are evidence, not proof.

## Notes
Stops and slips of the route and of the kit, each ruled in the decision named, none changing a committed byte: D-10229, D-10230, D-10231, D-10234, D-10235, D-10238 to D-10242, D-10245, D-10246, D-10248 and D-10253; the D-10249 slip ('D-10248 59 lines' was a transcript line, the file has 152); D-10250 on t286b (an earlier clone existed). B5a (rule 19: the seven verified claims of the read-only check) is recorded on the items that D-10254 names, by its own records commit, not here.

## Touch list and B5b
- DEF-0180: done; one dated Log line; Status done.
- DEF-0139: scheduled again with the reason (TASK-286 is the next change of claude_starter.py that its 'Resume when' names; none of items 1 to 11 is done: items 1, 3 and 7 are text in other tasks' landed contracts, items 2, 4, 5, 6, 9, 10 and 11 are stated limits, item 8 is concept-governed); Status and schedule unchanged.
- DEF-0149: not related (its condition is the submission path after a session with no shell). DEF-0178: not done (the switch limits tools, not the memory, git status or e-mail). DEF-0187: not done (the starter's arguments, not its result).
- B5b search of docs/Deferred: the pattern of `grep -i -c -E 'DISALLOWED_TOOLS|disallowed|CronCreate|RemoteTrigger|SendMessage|PushNotification|ScheduleWakeup|WebFetch' docs/Deferred/DEF-*.md | grep -v ':0$'`, run as the same per-file count of matching lines by the records script make_records_286.py before its writes and printed in grep's path:count form, output unedited:
```
docs/Deferred/DEF-0180-a-launched-session-sees-the-users-agent-definitions-and-hooks-and-its-transcript-shares-the-owner-words-folder.md:1
```

## Numbers (point (6) (d))
- Items opened 1 (DEF-0211); closed as done 1 (DEF-0180); dropped 0.
- Open 70 before this commit and 70 after it (counted by the records script with the pattern of `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`; that command was run again after this commit as a check of the records decision).
- Open with 'Blocks v0.1: yes' 12 (counted the same way, with the pattern of the same list piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes'`), unchanged by this commit.
- Entries added under point (6) (a): 0 (the DEF-0139 line is a scheduling line).
- Accepted limits of this acceptance 14 ((a) to (n)); batch 22's running total of limits 50 (36 at TASK-285 and 14 here).

## Closing
DEF-0180 is closed as done: the second layer is in (the tip) and the AC7 launch met predicate (a); it counts as a planned clean-up item of revision 19 closed as done. The running totals owed: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 2, batches 15 to 19 20 (4, 5, 5, 5, 1): 35 in all (docs/runs/TASK-285-acceptance.md :85, with DEF-0180 counted toward batch 14). Batch 22: in progress, 3 of 5 accepted tasks (TASK-284, TASK-285, TASK-286). R2 G4 is closed by the landing of main. The next accepted task is a product task or the next clean-up task by its own decision; rule 18 B3 puts the planning of the fifth real run first, and rule 19 B5a (c) puts the fix of the verified defects A3, A4, F1 and F3 of D-10254 ahead of other contracts.

## The CI of the task branch (t286k/at_t286_branch/runs.json and check_out_t286.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48854961632,"event":"push","headBranch":"task/TASK-286","headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48854961393,"event":"push","headBranch":"task/TASK-286","headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca","status":"completed","workflowName":"aieos-native"}]
ids: tip e507345d53bf9fe7f4e820c6697cacac1002c3ca contract commit a21e21fd5cbd340171597e09dc1835dfd7e1d616 contract base e5f90ec513a98befb0a5ea2fb718caf88b1e1b07 contract sha256 7a81eed0c39826714886013f2036081596b18dffdade8e4f43da7ab6bba09459 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t286k/at_t286_branch/log_48854961632.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca"
count 1 (want 1): "headBranch":"task/TASK-286"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-286 contract commit a21e21fd5cbd340171597e09dc1835dfd7e1d616 base e5f90ec513a98befb0a5ea2fb718caf88b1e1b07
count 1 (want 1): G0 contract sha256 7a81eed0c39826714886013f2036081596b18dffdade8e4f43da7ab6bba09459
count 1 (want 1): e507345d53bf M	src/aieos_runtime/claude_starter.py
count 1 (want 1): e507345d53bf M	tests/property/test_claude_starter_properties.py
count 1 (want 1): e507345d53bf M	tests/unit/test_claude_starter.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 3 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-286, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 351, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 351, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4854 run, 2 failed, tests from e5f90ec513a98befb0a5ea2fb718caf88b1e1b07, src from e507345d53bf9fe7f4e820c6697cacac1002c3ca
lines starting FAIL: or ERROR: 2 (want 2)
count 1 (want 1): FAIL: test_the_argument_list_is_exact (
count 1 (want 1): FAIL: test_the_argument_list_does_not_depend_on_the_env (
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4320 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 248 tests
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

## The CI of main after the landing (rec286l/at_main286/runs.json and check_out_main286.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48874570994,"event":"push","headBranch":"main","headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48874570935,"event":"push","headBranch":"main","headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca","status":"completed","workflowName":"aieos-native"}]
tip e507345d53bf9fe7f4e820c6697cacac1002c3ca prefix e507345d53bf
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"e507345d53bf9fe7f4e820c6697cacac1002c3ca"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): e507345d53bf M	src/aieos_runtime/claude_starter.py
count 1 (want 1): e507345d53bf M	tests/property/test_claude_starter_properties.py
count 1 (want 1): e507345d53bf M	tests/unit/test_claude_starter.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 3 changed paths)
count 2 (want 2): GOV-003 evaluator path:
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
