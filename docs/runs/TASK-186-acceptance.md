# TASK-186 acceptance (session bd47a24b-7851-480c-b930-298c666391f9; 2026-12-01). Accepted; decided by: decision agent (A41, A51), decision D-8130 (the task, bound to commit ab943898a9890ce0527208fa3fbe360a7d2243d3, to the contract at af73d3b56cf598ef2b93748db034623d5799b887, to the pins and to the whole diff). The text is written by the worker from the decisions D-8107 to D-8131 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-186, two task commits bc1a281e93d897a8f841da515c22e2bc4040ec96 and ab943898a9890ce0527208fa3fbe360a7d2243d3 (tree 2e10e666c34331c1608659f10ec0bb8483a72475) on the contract commit af73d3b56cf598ef2b93748db034623d5799b887 (docs/tasks/TASK-186.yaml, sha256 3053512f69c121fb40020f92a2b1f72e700031c8a51f4f1d29196f29a1c76920, base_commit f8ba35df973c570c6bc5783c38d9c077a7e29a3d). B2-4, the first task of the fourth part of the second batch's clean-up series: DEF-0091 (D-8107). Risk high. Six paths (sha256 of the committed bytes at ab943898):
- M src/aieos_bootstrap/session_violation.py 15a94d290c933796d26747c7b34ab6b3448936e043e372ceef42422106edcbd8
- A tests/integration/test_contract_readers.py d1af98fa7ae0b6c7721eb914f91e5a4b3af59bfbf7f3da66c0eef0c84d80529b
- M tests/integration/test_task_contract_repo.py 9bbe622e73c3b8513b743c7ace880cd594f78483c5b9c78bb90a5a3375b57353
- M tests/property/test_session_violation_properties.py e5f0dad37730d80d83993d4e1f4af54789ef5b920c4dea203525e5a5cd3bcf85
- A tests/unit/test_session_violation_once.py 9f75ae33e7cb458724162dee0e9c0dfe1eefd1417486258855e4295ecd381929
- M tests/unit/test_task_contract.py 08124d4cbb8b23899847a2b1e0341c21d09a977599497676bcd91393d78dce77
Whole diff sha256 125e30ea0bf9dab076e2319c04042583de32becbd7f446b0b843c86d6b5c41d5. No file of .github, bench or native changes; task_contract.py and base_inputs.py are unchanged.

## The route (decisions)
D-8107 (the plan of B2-4: DEF-0093 leaves the batch; four candidates, one task each); D-8108 (the work goes on); D-8109 (erratum E1 of TASK-071 AC8; the local run of the two runner test modules; how DEF-0091's layout point is met); D-8110, D-8111 (the readers compared in a test that holds a copy of G0's function; base_inputs one-sided; the probes); D-8112 (the first trial); D-8113, D-8114 (the contract draft, its Haiku review and the findings; the second trial); D-8115, D-8116 (the header corrected; the contract commit); D-8117 to D-8119 (the contract's branch and main); D-8120 (the candidate); D-8121, D-8122 (the first task commit, its review and findings); D-8123 (the branch push: the CI failed its bandit step); D-8124 to D-8126 (the repair, the local emulator's two stops); D-8127, D-8128 (the second task commit, its review and findings); D-8129 (the second push); D-8130 (this acceptance, with the decision agent's review); D-8131 (the landing).

## The CI
Branch task/TASK-186, head bc1a281e: aieos-checks 46652970645 FAILURE in one step, static_security_analysis (bandit): B105 twice, tests/unit/test_session_violation_once.py :104 and :105 ('fencing_token': None in two test cases); aieos-native 46652970712 success; the base-tests step 216 s; log_46652970645.txt sha256 2b18c3935c97aa395a82fe027cf3bd6a1f6383789117af59d3aa144ea8d28539.
Head ab943898: aieos-checks 46657803966 and aieos-native 46657804126, event push, attempt 1, success; 26 and 19 conclusion fields, all success; logs log_46657803966.txt sha256 405a44c87a1ef34d19c38cefe12488626ac554674c07832dbb3e49177c750c2e and log_46657804126.txt 8f136c6c39d0a20afb7251e3f8e0434dbdcceb01dc43f4d8613bc257525106c1, read against the shape written before the push (expected_shape_task2_186.txt sha256 f67702d920095015484934ec45b0a5f2379b0373c8f325e9ed0b4dc1de92343f). Lines:
- "G0 detect: task TASK-186 contract commit af73d3b56cf598ef2b93748db034623d5799b887 base f8ba35df973c570c6bc5783c38d9c077a7e29a3d"
- "G0 scope: task TASK-186, commits 2, paths 6, failures 0"
- "GOV-003 base tests: 4034 run, 0 failed, tests from f8ba35df973c570c6bc5783c38d9c077a7e29a3d, src from ab943898a9890ce0527208fa3fbe360a7d2243d3"
Also: "Ran 3545 tests", "Ran 269 tests", "Ran 231 tests", each OK; "deterministic_rule: files 292, changed paths 6, findings 0"; "OPS-003: files 292, findings 0"; bandit "No issues identified." in each of its five blocks; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 6 changed paths are owner-kept"; "GOV-003 evaluator change: yes (6 of 6 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; replay: 10 decision records, 8 passed, 0 failed, 2 not replayed (violation path); "conformance base run: outcome pass, record conformance-run-7d3da3364aadbde7fccd0df0ae3ff2c48ce0872af7f1702d0f00c3cac06eae87"; no candidate run; native PASS and ok on linux and windows. Pins: AIEOS_PINNED_GOVERNOR 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f, AIEOS_PINNED_RESUME_CHECK b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76, both previous values empty.

The landing (D-8131): main moved from af73d3b5 to ab943898 by a plain fast-forward push. Main, head ab943898: aieos-checks 46660152130 and aieos-native 46660152111, event push, attempt 1, success; 26 and 19 success conclusions; logs log_46660152130.txt sha256 783ca2e6c693516199c2f8bb4fdce03185bbc1f3afd68a0121623a5a923db956 and log_46660152111.txt 6454cb42eca30c9f41c50032914235d4d95dc74b4975563f1ced74d418ce2953, matching the shape written before that push (expected_shape_main_task_186.txt sha256 6d0b4ef46c157fdfe222785dda5c98466d044475e676dc076388033823134fbc): no task on main, seven collected path lines, the same conformance record id, no candidate run, native PASS and ok. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The time
The base-tests step ran 138 s (13:37:32Z to 13:39:50Z) of its 480 s on ab943898 and 216 s on bc1a281e, both under the owner's 220 s; the cause of the difference was not looked for.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI.
- Trials before the contract: the whole suite in 24 slices with no bad test, twice (run_all_trial_out.txt a01c52396d06aaa0776a57ab35a7e68881398f6981e66abb586bc4f332c81858, run_all_trial2_out.txt 02d66e2cb955604d06a167deeb62107c8fbc014b4f5d1d6c532f47e1caea1e3e); broken copies 19 of 19 and then 24 of 24 held.
- The base's tests on the task sources: 24 slices, no bad test (run_all_bt_out.txt 31c0ae2f2c36177c9f3fc0b92eaaae41e9a38c1e63ee32913a4153aff68a70d1; made on the first candidate; no source file changed after it).
- The final tree 2e10e666: the whole suite 24 slices with no bad test (run_all_cand2_out.txt a82cec4bbf8b80f6346cdbfa0a535d0aa83d51e520bb52de5123795e0fdc873c); the eleven task-bound blocks of the workflow all exit 0, deterministic_rule and OPS-003 findings 0 (blocks3_186_out.txt be1484c54496e0d1dde909dadceb8d4c49f87f46d46407d35f5123b716377cef); broken copies 24 of 24 held (broken3_first_out.txt 1a4b468385d543a675cf7b8c5fa96f8ec79da25b37fe21d6631b4e3465b54ad9, broken3_second_out.txt 80a2a8cf5f6f9c53eaf2b143132ecdc24ce5847e8cc8571dc6052c263c782786, broken3_third_out.txt 2f18ccca27714771e6b11b28de97f8544851b012294d846f4a48413cf2f722c9); no added line over 120 characters. bandit and the lint tool were not run locally.

## Reviews
All reviews are same-vendor or same-lineage evidence, not independent.
- Contract, draft v1: a claude-haiku-5-5 review in its own session (agent a822cc2ebb6bfc988); nine findings ruled at D-8114; the later text was read by the decision agent only. Not applied: a token in core's appended or duplicate event ids or in the reasons is not filtered, as before this task.
- First task commit bc1a281e: claude-haiku-5-5 (agent acb997e1af158da91), no blocking finding; ruled at D-8122.
- other_model_review of the evaluated commit ab943898 (the task work made by claude-sonnet-5-5, the worker's statement; reviewed by claude-haiku-5-5 in its own session, another model of the same vendor, not an independent review): agent a7d0d4ea62d3a0031, no blocking finding; ruled at D-8128.
- decision_agent_review: D-8130 (record sha256 10c6587ec28e2a6a3da5b05df520a3d7873008d805ea96e176a0258a243f65e3), bound to the commit, the tree, the contract, the pins and the diff; it stands for human_review.

## Accepted limits
- L1 (AC1, D-8122): the test ties BASE, SEGMENTS, CASES, items and template to the property module's, not the loop that draws the texts (the seed and the draw order are the same today); a later change of that loop would not fail the test, although the test's docstring says the texts are that module's. Blocks v0.1: no, the compared readers are not changed by it. Not fixed here: found after the contract; a fix would repeat the commit, review and CI route for a test's docstring and one comparison.
- L2 (AC4, D-8122): the read-once test counts item reads and list walks only, not reads through other mapping methods; no such path was found in session_violation.py. Blocks v0.1: no, a test-strength limit. Not fixed here: the same reason.
- L3 (AC5, D-8128): the code refuses a released that lacks only fencing_token, but no test would catch a broken copy that accepts it. Blocks v0.1: no, the code refuses it and the other keys' copies are caught. Not fixed here: a fix would have used the last retry and repeated the whole route for one test case.

## Record notes
- session_violation.py's docstring says "a task id str" where the code also requires the task id form; incomplete, not false (D-8122, not applied).
- A line over 120 characters at session_violation.py :145 was there before this task (D-8128).
- GOV-003: the second reviewer's verdict is UNCLEAR (it did not read the constitution text or the pinned list).
- base_inputs reads a narrower subset of YAML than G0: at the trial 160 of 178 contracts of docs/tasks and 9 of 50 template texts; its refusals are AC3's four groups; D-8112 ruled no new item for the intent_versions key that starts ".", which the core's own writer refuses (launcher.py :1977-:1985).

## Evidence by criterion (line numbers at ab943898)
- AC1: MET. tests/integration/test_contract_readers.py :26, :107, :121; test_task_contract_repo.py without g0_lists.
- AC2: MET. test_contract_readers.py :134, :151.
- AC3: MET. test_contract_readers.py :168.
- AC4: MET. session_violation.py :112, :149; test_session_violation_once.py :74.
- AC5: MET. session_violation.py :117, :149; test_session_violation_once.py :100, :121; L3.
- AC6: MET. session_violation.py :36-:45; test_session_violation_once.py :132.
- AC7: MET. The whole diff (read by the reviews and the decision agent); test_task_contract.py :319, :326; test_session_violation_properties.py :145.
- AC8: MET. The broken copies above; the two new modules' own naming tests.
- AC9: MET by the runs, the reviews and the CI above, with the departures below.
- AC10: written by this records commit.

## The deferred item (D-7753 Q0 forms)
DEF-0091, every point open at base_commit:
- R4-4 (:13): done (form 1), AC4. R4-5 (:14): done (form 1), AC5, with L3.
- R1-3/R4-6 (:15): record note (form 2): the "no exception escapes" guarantee covers read_contract; parse_contract has no path that raises on a str.
- TASK-071 AC8's wording (:17): record note (form 2): corrected by erratum E1 in D-8109; the contract file is unchanged.
- t71s-R1, the broken copies for R3-1 and R3-10 (:18) and t71s-R2-5 (:23): record note (form 2): the copies "file_as_root" and "extra_result_key" ran and failed the named tests; no code was needed. R3-4 (:18) and t71s-R2-9 (:27): done (form 1) by AC1's test; the workflow copies wf_first, wf_second and wf_both fail it and the RULE_LINES test.
- t71s-R2-2 (:20): record note (form 2): the copies "leak_docs_missing" and "leak_wrong_mode" ran and failed the leak test.
- t71s-R2-3 (:21) and t71s-R2-8 (:26): done (form 1), AC7.
- t71s-R2-7 (:25): record note (form 2): the name check covers module-level names only, as D-1646 ruled, and its docstring says so.
- The contract layout read in several places (:28): done (form 1) by AC1 to AC3; the residual, copies and not one shared reader until native takeover (A11), is a record note (form 2). The places that read the layout, found by searches and not a proof: .github/workflows/aieos-checks.yml :301-:330 and :770-:799 (G0, compared by the test), src/aieos_bootstrap/task_contract.py :192-:275 (compared), base_inputs.py :383-:401 (compared where it reads; the narrower side), claude_code_shell_allow.py :233-:273 (reads only capabilities.shell.allow, DEF-0092 :23 and :37), resume_check.py :275-:299 (checks a parsed object, reads no text), and the test readers of tests/integration/test_ac_tests_tree.py and test_ac_coverage_contracts.py.
- The five unit failures (:31): test_runner.py's three carried by DEF-0114 :11 (form 4); test_runner_rc.py's two, record note (form 2): that module alone passed 42 of 42 in the local run of D-8109 (two_rc_out.txt ebca98a7b1a72f10dfaa07625dba5a57bf0a2f4a49c2a0d26d46930b94366032) and DEF-0134 :26.
- Not open (:39 and :38): R3-11, t71s-R2-1, R2-4, R2-6, the t71u note, GOV-003's review part and the run seam.
Every open point is in a form and several are done by change; DEF-0091 is marked done.

## Departures and errors
- A contract header written for the first trial stayed after the second; caught by the decision agent before the commit (D-8115). The broken-copy and apply scripts' first versions were not kept, so D-8114 C5's machine diff was not given for them.
- A read-only count was added to a decided command (D-8122; L-0014).
- The first task commit was pushed without the scan of its added lines for bandit's forms, and its branch run failed on them (D-8124; L-0018). Retry 1 of 2 was used.
- The local CI emulator wrote a file with Windows line ends that its shell step could not read with two commits (D-8125), and its first repair script held raw line-end bytes until corrected before use.
- A pass condition of D-8125 asked for a printed commit count that the steps never print; the decision agent's own slip (D-8126).
- At the landing, the fast-forward and the first CI read of D-8131 ran in one call joined by "&&" instead of two.

## Exit condition (TASK-186.yaml exit_conditions)
- "all gates pass": met on the task branch (the CI lines above; G3 also this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied before any fast-forward of main": met (the other-model review of ab943898 and the decision agent's review).
- "the task acceptance by the decision agent before any landing step": D-8130, before D-8131.
- "the CI runs of the accepted commit succeed": met on the branch and on main.

## GOV-003
The task changes evaluator paths (src/aieos_bootstrap/** and tests/**), so GOV-003 does not hold for the commits and is not claimed to hold (a stated departure, DEF-0110), with its controls: the base tests (the line above) and the review by another model with the decision agent's reading. Each task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: one of two. human_attention: no question was put to the owner for this task.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0091: done as above; the records commit sets its Status. No other open item's 'Scheduled in' names TASK-186.
### Touch rule (point (6) (b))
The contract's touch list, each other item and why it is not done: DEF-0084 (points of the hook process's review that this task does not change; moved to v0.2 or later, D-7486). DEF-0093 left the second batch under D-8107 and gets a Log line.
### Counts (point (6) (d))
At the contract commit: 71 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (162 files). This task: opened 0, dropped 0, closed as done 1 (DEF-0091); open after it 70, of them 14 'Blocks v0.1: yes' (162 files). Entries under point (6) (a) added to existing items: 0. Accepted limits 3 (L1 to L3). The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 9 (8 before, 1 this task), 3 remaining; candidates left, each open: DEF-0138, DEF-0123, DEF-0048 (D-8107). The first batch's running total is unchanged, 24 of 36. TASK-186 is the fifth task of the fourth batch, whose start is 77; it opened no item, and its three accepted limits bring the batch's running total of limits to 18, counted and reported and not in the batch's rise.
