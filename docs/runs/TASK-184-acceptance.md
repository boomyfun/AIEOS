# TASK-184 acceptance (session 228f426b-33cd-4e2a-bb1d-86cdfeccd36d; 2026-12-01). Accepted; decided by: decision agent (A41, A51), decision D-8057 (the task, bound to commit 444b24a4ffa8a75d88e596b5225271461322ca56, to the contract at 532c1e04369639134a2e9de983d4c8bb2031230b and to the pins). The text is written by the worker from the decisions D-8032 to D-8059 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-184, one task commit 444b24a4ffa8a75d88e596b5225271461322ca56 (tree 27f8fe500dc5c2e5d3ac226e26e22d5b418c6c91; D-8057 prints this tree with one "0" dropped, corrected here and at D-8058) on the contract commit 532c1e04369639134a2e9de983d4c8bb2031230b (docs/tasks/TASK-184.yaml, sha256 f9d6fd07a15ab88ce9515b8c482ecbc29cb000a7aa1522a902733c7058f96510, base_commit 78e32338769fa73f0104f0a052ca4d52be7fd506). B2-2, the second part: DEF-0160 (D-8010 C7). Risk high. Four paths (sha256 of the committed bytes):
- M src/aieos_bootstrap/ac_tests.py 48fc298c3bf3a4c2d632d0b5a2f15c063d39b53aa1484b14f7aefe0ad1e78177
- M tests/integration/test_ac_tests_tree.py 9b9bfacd7f26f9efc837f5d79a4bce9a66d08b08bc2483d8dd58e88678ba1ecf
- M tests/property/test_ac_tests_properties.py 48e66d4b129318c4812118d7aae1b00c5767d26a91954d32906dab44a1d63e3e
- M tests/unit/test_ac_tests.py a4517d4107df63dee878e0d611efd3d2848897a4f710dc7ea4704aa54b6ebd75
Diff sha256 913e26ce5c76ffd513db81f278064868c93eea1a253d377b652a4632473a14bc. No file of bench, native or .github changes.

## The route (decisions)
D-8032 (the plan, with the rule widened); D-8033 to D-8035 (the first two trials, draft v1); D-8036 (the first contract review); D-8037 to D-8041 (the third and fourth trials: the rules, the speed); D-8042 to D-8044 (drafts v2 and v3); D-8045, D-8046 (the second contract review); D-8047 (draft v4 and the contract commit); D-8048, D-8049 (the contract on its branch and on main); D-8050 to D-8052 (the task work, checks, base tests and effect); D-8053, D-8054 (broken copies, the task review and its fixes); D-8055 (the local workflow blocks and the commit); D-8056 (the branch push); D-8057 (this acceptance, with the decision agent's review); D-8058 (the landing); D-8059 (main's CI).

## The CI
Branch task/TASK-184, head 444b24a4: aieos-checks 46588819293 and aieos-native 46588819334, event push, attempt 1, success; 26 and 19 conclusion fields, all success; read in the fetched logs (log_46588819293.txt sha256 9747c5e878e5afd4053f6f23a2d06d73e92b80d720417992c30967169bd423af; log_46588819334.txt 45b33b46077724655293e62dd8718a33fdcae2af76451eca76657747eab979a7) against the shape written before the push (expected_shape_task_184.txt sha256 3495075a643fd395fe87a77ae41459c67e830fad3f714358761b2707b90cc44e), judged at D-8057 as matching. Lines:
- "G0 detect: task TASK-184 contract commit 532c1e04369639134a2e9de983d4c8bb2031230b base 78e32338769fa73f0104f0a052ca4d52be7fd506"
- "G0 contract sha256 f9d6fd07a15ab88ce9515b8c482ecbc29cb000a7aa1522a902733c7058f96510"
- "GOV-003 base tests: 4015 run, 4 failed, tests from 78e32338769fa73f0104f0a052ca4d52be7fd506, src from 444b24a4ffa8a75d88e596b5225271461322ca56"
- "FAIL: test_the_ambiguous_keys (test_ac_tests_tree.TheTree.test_the_ambiguous_keys)"
- "FAIL: test_this_task_has_no_finding (test_ac_tests_tree.TheTree.test_this_task_has_no_finding)"
- "FAIL: test_the_listing_equals_an_oracle_over_the_data (test_ac_tests_properties.LastBindingProperties.test_the_listing_equals_an_oracle_over_the_data)"
- "FAIL: test_the_listing_equals_the_oracle_with_type_aliases (test_ac_tests_properties.LastBindingProperties.test_the_listing_equals_the_oracle_with_type_aliases)"
The four failures are the ones AC10 expects: the base tree test pins two ambiguous keys and stores an attribute "tests", which AC2 discards its classes through, and the base oracle lacks AC1; that step reports only.
Also: "G0 scope: task TASK-184, commits 1, paths 4, failures 0"; "Ran 3540 tests", "Ran 256 tests" and "Ran 231 tests", each OK; "deterministic_rule: files 289, changed paths 4, findings 0"; "OPS-003: files 289, findings 0"; bandit "No issues identified."; the lint step printed no finding and passed with the run; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 4 changed paths are owner-kept"; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; "replay: event logs 1, decision records: 10, replayed and passed: 8, failed: 0, not replayed (violation path): 2"; "conformance base run: outcome pass, record conformance-run-862141038363a15e52a1dcc5312708a87f9a9bd5081636842f899764a54195fe"; no candidate run; native PASS and ok on linux and windows. Pins: AIEOS_PINNED_GOVERNOR 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f, AIEOS_PINNED_RESUME_CHECK b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76, both previous values empty.

The landing (D-8058): main moved from 532c1e04 to 444b24a4 by a plain fast-forward push. Main, head 444b24a4: aieos-checks 46590808034 and aieos-native 46590808151, event push, attempt 1, success; 26 and 19 success conclusions, read against the shape written before the push of main (expected_shape_main_task_184.txt, sha256 0e396397b10479447d89655781c54330fc70c7b6cc3040af0597ff8c30ae2e45) in the fetched logs (log_46590808034.txt sha256 76b9bf4f3b72fc02cd7f80c3a552e061a62c8c2f234c18d58c4a2f7244eb7114; log_46590808151.txt 82d942a616f02371df6e2b7ee284cfa280df2e91ee2374e45b5cf9dbe15492ac), judged at D-8059 as matching: no task on main, the four paths, SEC-003 0, "conformance base run: outcome pass" with the same record id as on the branch, "conformance candidate run: a push to main; no candidate run", and native PASS and ok. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The time (AC10; D-8057 C2)
- CI, the task push: the "GOV-003 base tests (report only)" step ran 206 s (06:17:56Z to 06:21:22Z) against its limit of 4 minutes (240 s), a margin of 34 s; the checks job 7 min 35 s against its 15 minutes. For TASK-183's task commit the step ran 123 s and the job 4 min 40 s: the step is 83 s longer. The step only reports (continue-on-error), so a timeout would lose its summary line and not fail the run. Carried as DEF-0161.
- The worker's machine: test_ac_tests_tree.py run alone on the task tree took 48 s, twice; on the third trial 94 s and on the fourth 29 s. The cause of the difference from the fourth trial was not found. These do not show the CI's time.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI.
- The suite by 24 slices, each under timeout 110, on the final task tree: every slice 0 bad, 1 test skipped (suite_task2_output.txt sha256 003f4c5d37a486e397fcff0e15f61a367183aebbbbcabc156beffa9a5b3b60e6).
- The base tests over the task's src: exactly the four bad tests above (suite_taskbase2_output.txt sha256 4b9b2db1d13e437079805c1a5c98055631f0629b72fde4813994c49d733a4f49).
- Broken copies: 17 copies (one per rule of AC1 to AC5, one closing too much, one closing every class, the base module, the base tree test, the base oracle), every named test failing (D-8053); 2 more for the cases added after the review, both failing (broken2_out.txt sha256 a754f36e53fa3b52419b548d74337670120f05b61e8ace981f5c5b5d8e4f83e7).
- The scans of the added lines: secret 0, e-mail or GitHub URL 0, effect labels 0, no added line over 120 characters, no bare assert; exactly the four paths (task2_checks_out.txt). Dry and real commit scans 0; OPS-003 0.
- The workflow's eleven task-bound blocks on a scratch commit of the final tree (blocks_out.txt sha256 70d12d2e355b9a871b756cf5f039f621e0bfb3d5f465b165e620ab402dc024cd): all exit 0, deterministic_rule and OPS-003 findings 0. The G1 build, the test steps, the replay, the conformance runs, bandit, pyflakes and the base tests were not run as blocks.

## The effect of the change (AC9)
Measured by the worker's script over the contracts at 532c1e04 (174 read; TASK-069 to TASK-071 unread by that reader), on the task tree before D-8054's fix, which re-worded the module's docstring with its code unchanged (task_fix_184.py checked this) and added four case strings inside existing tests of tests/unit/test_ac_tests.py; the effect was not measured again (D-8054 C4) (outputs: effect_task3_out_1.txt c780b38997a25c6e5809170353f6c1756bad668cf0b06507748cc800c98928f6, _2 716855bc7d2b3fc4bba5306f3508ee9afe6603a9c9456b59cb0a42d760f2903d, _3 c623d5c3e944b747988fd1c3547e37168b1efcb40a4bec35e7f80c392c7ea814):
- Before (the base module over the base tests): 4015 tests counted, 545 untested findings, 110 tasks with a finding, 2 ambiguous keys.
- After (the task module over the task tests): 3013 tests counted, 733 untested findings, 131 tasks with a finding, 1 ambiguous key.
- TASK-001 to TASK-021 untested stay 180 as pinned; TASK-022 has no finding.
- Cost of each rule, as the tests counted again without it: the attribute named modules (the whole clause) 17 in 3 modules; a use of the class's name 121 in 9 modules; every other rule 0.
- The listing has no caller in the core.

## Reviews
- Contract, draft v1: one claude-haiku-5-5 review in its own session (review_contract_report_184.txt 0e15cc5a621a1b1766cc5ee3e6f1dc8d92f6f720a8207b99a76f08d19a81ac48, not flagged); its static routes applied at D-8036, the imported base included.
- Contract, draft v3: a second claude-haiku-5-5 review (review2_contract_report_184.txt d47afdd48f1ca1235d3501321c368ef4a5528e167c031d8cc8e14965df171cc8, not flagged); ruled at D-8046: one wider patch rule, two more named routes.
- other_model_review of the task work (made by claude-sonnet-5-5, the worker's statement; reviewed by claude-haiku-5-5 in its own session, another model of the same vendor, not an independent review): review_task_report_184.txt 11eb3f05f48d12b79890757d7594e124b710491b52658d353c72a7bfff58e81d, not flagged. It found no place where the code contradicts AC1 to AC5 or the docstring. F1 and F2 (no case for getattr through a subscript or call; none for unittest imported in a top-level if or with) and F7 (the docstring's getattr sentence narrower than the code) applied (D-8054). Not applied: F3 (a base of another module is generated, as "(h.Base)"; the report misread), F4 (AC7 asks only that each of TASK-022's three modules lists a test; the check uses the listing's own function), F5 (no criterion asks for the test's name; TASK-099 is the fixture id the modules use), F6 (the counts were measured: the suite's pinned-count test and the effect measure). No second review was run on the fixes.
- decision_agent_review: D-8057 (record sha256 92875147f9f390df7bc80c6b07585b3d6897911e15bf1d9d2f9293cb457c920a), bound to the commit, the contract and the pins; same-lineage evidence, not an independent review.

## Accepted limit
- L1 (AC6; D-8036, D-8046): the listing follows only the forms AC1 to AC5 name; it does not follow a global statement inside a function, a code object changed other than by an attribute store, gc, importlib.reload, a decorator's returned object on a module-level test function, a module name or an attribute name computed at run time (an attribute name held in a variable included), ctypes, or a star import that rebinds the name unittest. Blocks v0.1: no, the listing has no caller in the core and these routes are outside the point as D-8010 C7 and D-8046 rule it. Not fixed here: they act at run time and the listing runs none of the code it reads.
A skipped test still counts: the listing records a claim, not a run (not a limit of the point).

## Evidence by criterion (line numbers at 444b24a4)
- AC1: MET. ac_tests.py :254; test_ac_tests.py :263, :278.
- AC2: MET. ac_tests.py :217; test_ac_tests.py :288.
- AC3: MET. ac_tests.py :200, :217; test_ac_tests.py :298, :325.
- AC4: MET. ac_tests.py :261, :271; test_ac_tests.py :338, :348, :370.
- AC5: MET. ac_tests.py :179, :355; test_ac_tests.py :385, :399.
- AC6: MET. ac_tests.py :23-:50; test_ac_tests.py :410.
- AC7: MET. tests/integration/test_ac_tests_tree.py :21, :73-:74, :117-:130.
- AC8: MET. tests/property/test_ac_tests_properties.py :188, :194, :228.
- AC9: written by this records commit.
- AC10: MET by the runs, the reviews and the CI above, with the time stated above.

## DEF-0160 (D-7753 Q0 forms)
Its point (:11, :13), an attribute assignment, augmented assignment or del on a test class from outside its body, is done (form 1) by AC1 and AC2, with the further forms of AC3 to AC5 that D-8010 C7, D-8036 and D-8046 put under it; L1 states what is not followed. The item is done.

## The contract's unpinned workflow (D-8044 C4)
.github/workflows/aieos-checks.yml is in the contract's read_set and not in intent_versions, because the core's contract reader refuses a key that starts "." (src/aieos_bootstrap/base_inputs.py :85; src/aieos_bootstrap/eval_inputs.py :51-:52); that refusal is already carried by DEF-0152 and DEF-0156. No new item.

## Exit condition (TASK-184.yaml exit_conditions)
- "all gates pass": met on the task branch (G0 scope above; G1 and G2: the CI; G3: the CI lines and this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied ... before any fast-forward of main": met (the other_model_review and the decision_agent_review above).
- "the task acceptance by the decision agent before any landing step": D-8057, before D-8058.
- "the CI runs of the accepted commit succeed": met on the branch and on main (D-8057, D-8059).

## GOV-003
The task changes evaluator paths (src/aieos_bootstrap/** and tests/**), so GOV-003 does not hold for the commit and is not claimed to hold (a stated departure, DEF-0110), with two controls: the base tests (the lines above) and the review by another model with the decision agent's reading. The task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: none. human_attention: no question was put to the owner for this task; the owner's two messages of direction are in the history page.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0160: done as above; the records commit sets its Status. No open item's 'Scheduled in' names TASK-184.
### Touch rule (point (6) (b))
The contract's touch list: DEF-0115, DEF-0160. DEF-0115 (Blocks v0.1: yes), read again: its point is a hollow CI record when a task commit reaches main without its branch run, and its "Resume when" names TASK-115's contract and the next change to the records maker, the governor or the workflow's detect; this task changes none of these. It stays open with its schedule.
### Counts (point (6) (d))
At the contract commit: 73 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (160 files). This task: opened 1 (DEF-0161), dropped 0, closed as done 1 (DEF-0160); open after it 73, of them 14 'Blocks v0.1: yes' (161 files). Entries under point (6) (a) added to existing items: 0. Accepted limits 1 (L1). The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 5 (4 before, 1 this task), 7 remaining; candidates left, each open: DEF-0127, DEF-0155, DEF-0111, DEF-0112 (B2-3); and, for B2-4, DEF-0048, DEF-0093, DEF-0123, DEF-0138, DEF-0091. The first batch's running total is unchanged, 24 of 36. TASK-184 is the third task of the fourth batch, whose start is 77, the open count after TASK-178's records; it opened one item (DEF-0161, a move under D-7753, counted in the open items) and its accepted limit (1) brings the batch's running total of limits to 14, counted and reported and not in the batch's rise.
