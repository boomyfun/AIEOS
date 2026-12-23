TASK-326 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-22, recorded 2026-12-22). Decided by: decision agent (A41, A51), D-11302 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the contract (D-11293), push 1 (D-11294), the code commit (D-11296), the workflow commit (D-11297), push 2 with its two reviews (D-11298), the reading of them with the fix round ruled (D-11299), the second workflow commit (D-11300) and push 2b (D-11301); landed at D-11303; these records D-11304. Not the owner's acceptance and not a governor result. Bound to the commit e127ff430b411288401d5df00b54768bb943f501 on the branch task/TASK-326, the accepted tip, four commits on main at 3b9ad0c5d96d9e905f157f6a7b5e40fd7aac13e4 (the contract commit; the contract's base_commit is 36ef81110e40144118fa45a0772d8609bf6f84ef): f56a9d12116e5849fc3a84d3a975384275a84b35 (code), cb36b8c503ce906bd4c857a9e02934a1ca1cc2e0 (workflow), a30e70df5f0fe45a8f9d96e9fb11aac576615d43 (the review fix), e127ff430b411288401d5df00b54768bb943f501 (workflow); and to the contract docs/tasks/TASK-326.yaml (sha256 c98d32e363ff4493463c9f22c7cfa1a9742e2995dbe60e442dd95f1d9509e3ab). Risk high; owner_kept_act false (OPS-002 reads 0 owner-kept paths of the 10 changed); the decision agent accepts under A41 and A51. No human reviewed this change. Accepted; DEF-0035 and DEF-0225 are closed as done; DEF-0254, DEF-0255 and DEF-0256 are opened.

## The change
Ten modified files (numstat against main at 3b9ad0c5d96d9e905f157f6a7b5e40fd7aac13e4):
- .github/workflows/aieos-checks.yml: sha256 ef99ce407e07e32027e7ca07b728ff19806c16710658c432fcec53ea54241c0a, 202362 bytes, 2650 lines; 6 added, 6 removed.
- native/go/resume/resume.go: sha256 42a4ded3b50ef079096e60969c75f2a01468779339800197580e8ee2fd58eb15, 39461 bytes, 1335 lines; 38 added, 9 removed.
- native/go/resume/resume_test.go: sha256 67a799cd6ff8ed0a071d9c22ab4974a715d7cf98644e9020c47e0a92bdc3fe97, 472706 bytes, 18689 lines; 1728 added, 3 removed.
- src/aieos_bootstrap/resume_check.py: sha256 798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7, 43369 bytes, 879 lines; 51 added, 34 removed.
- src/aieos_bootstrap/stale.py: sha256 2e7cda35e356be09b896c5e0473529ac0e07eea2d01283eacb4476c82e7b88bc, 11487 bytes, 213 lines; 6 added, 6 removed.
- tests/integration/test_ci_resume_pin_logic.py: sha256 26d4aa5b720b6311c1f99e90f09fed6fa7b4521fd61d8e663d372fbac3de73ae, 14986 bytes, 271 lines; 16 added, 9 removed.
- tests/integration/test_decision_replay_real_record.py: sha256 aad0338ccab1b437afe4ab553cfa1ae39815b65e471d0f5f9ba2661f1279e6c1, 6984 bytes, 103 lines; 2 added, 2 removed.
- tests/property/test_resume_check_properties.py: sha256 dae67b9da60f7770584aa2c30d525fd179d4649b852cb36e149287e706ec6cfd, 9700 bytes, 181 lines; 43 added, 0 removed.
- tests/unit/test_resume_check.py: sha256 3ebeeed86bdb804bf73dc17b0d5e6822d6a3bb57d419aa2345fa93044c0307d6, 52723 bytes, 846 lines; 99 added, 0 removed.
- tests/unit/test_stale.py: sha256 6fb0379b89c1f260bd4a67ba8b39caf08ba58f77e6fc4187f1431175a4a76d04, 19233 bytes, 345 lines; 7 added, 0 removed.
The Resume Check reads a path entry ending "/" also as <it>/** (checks 2, 3, 6 and 7, the paths a conflict.detected lists, and stale); when "STOP: runtime insufficient" fires and a write-set pattern meets no risk rule, the detail names those patterns; meet no longer recurses, with the same answers; the docstring names the leading zeros that are read; the Go shadow does the first two. The carried findings kept as built are pinned by tests.

## The two changes under .github/ (DM A66)
.github/workflows/aieos-checks.yml changed twice, each its own decision (D-11297, D-11300): AIEOS_PINNED_RESUME_CHECK is now 798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7, AIEOS_PINNED_RESUME_CHECK_PREVIOUS is c16e3dd6fae83416875b510db6cfaf956312c6f0928be1d0d6daa571b1bfdeec (the version it replaced), and the comments say so. No trigger, permission, secret, token or step changed. The set PREVIOUS value is a temporary loosening (KNOWN LIMIT (4)); DEF-0255 holds its emptying.

## The acceptance criteria (D-11302 (5))
- AC1 to AC4 and AC6: met; the diff was read whole and every mutant M1 to M10 is killed (p2f326/mut326f_out.txt).
- AC5: met: aieos-native succeeded on the Go shadow, whose rows gained five entries and changed none. The whole suite passed in a clone at e127ff430b411288401d5df00b54768bb943f501 (p2f326/suite_k326v_out.txt). CI of the task branch at e127ff430b411288401d5df00b54768bb943f501: aieos-checks run 51055749205 and aieos-native run 51055749221, both success: unit 4616, integration 312, property 251; the replay line reads 2 accepted engine pins and failed: 0.
- AC7: met: the workflow pins the new Resume Check file and names the version it replaced; the figures of each changed file are above, and the three test_export modules did not change.
- AC8: met. The GOV-003 base tests (5163 run) fail only in the five expected pin tests; the Go job passes. The check script p2c326/check_t326b.sh printed one mismatch: its grep also took its own label line; the five names are equal (D-11302 (2)). The script was not repaired and nothing was rerun.
- AC9: met: R1 (agent a131d235923a90d7a, claude-haiku-5-5, a model other than the main session's and the decision agent's) is the other_model_review and R2 (agent a9f4340d80b2bd493, claude-opus-5-6) the decision_agent_review, same-lineage and not independent in kind; both read-only and bound to e127ff430b411288401d5df00b54768bb943f501. The reviews of push 2 (agents a4f059afa3d99b018, a8bff8d892a4824db) are what the fix answers; their points and classes are D-11299 (4).
- AC10: met by these records, after main's CI at the landed commit succeeded.
- Departures: four commits and not two (rule 22 and a second workflow commit, D-11299, D-11300); "no added line holds a tab" is read as excluding gofmt indentation in native/go (D-11296 (4)).

## Findings and their classes (D-11302 (4)): no B; no push 2c
- R1 item 1 of push 2b: not B. resume_inputs.py compares a write entry without "*" by equality, so a "<folder>/" entry selects no file; specification 3 and D1 do not name that reader and the file is forbidden to the task. Held by DEF-0256. Shown by a run on the landed tip: entry "tests/unit/" gives 0 derived paths, "tests/unit/**" gives 70 (p4t326/derived326_run.txt).
- R1 item 2: KNOWN LIMIT (8). R1 item 3 (line ends replaced before the hash while the text says byte-identical): W; the hash taken is that of the bytes Git stores.
- R1 items 3 to 9 and R2's W1 and W2 of push 2b: W, accepted limits; none changes a result, so Blocks v0.1: no for each; not fixed inside the task, which may have no push 2c (rule 22): (a) the pin test's copy check replaces line ends before the hash, while its text says byte-identical; (b) resume.go :169, the words "as it meets every such pattern" are unclear; (c) the parenthesis in resume_check.py :19 is clumsy; (d) stale.py :17-:18 reads as if it contradicted itself; (e) the test of a pattern without a slash also checks the path side, which its name does not say; (f) no test checks directly that meet holds no recursive call; (g) a parenthesis in the docstring of test_ci_resume_pin_logic.py is hard to follow; (h) two test docstrings say "the files of the folder", though a path with no "/" is met too (DEF-0254).
- R1 items 4 to 7 of push 2: W (D-11299 (4)), accepted limits, Blocks v0.1: no and not fixed, for the same reasons: (i) the module docstring lists checks 2, 3, 6 and 7 for both entry kinds, though check 7 reads write_set entries only; (j) the docstrings of _amount and _parsed do not repeat the leading zeros; item 6 is (f), with the reference meet copying one branch of the module; (k) a fixture of test_stale.py passes a patterns field that a path entry ignores. With the line below, (l), these are twelve.
- claude_code_channel.py :23 cites resume_check.py by line numbers that have moved; that module is outside the write set (D-11296 (8)). Blocks v0.1: no (a comment).

## The contract's KNOWN LIMITS (TASK-326.yaml), each with its Blocks line
- (1) a read_set entry ending "/" is still not read as a folder by the Work Order's file choice and base_inputs (DEF-0256). Blocks v0.1: no (the reason of DEF-0256).
- (2) an article's scope and a risk rule's pattern ending "/" match no file below them, as before. Blocks v0.1: no (unchanged behaviour of trusted input from the base).
- (3) the new meet computes every pair of parts, so its time is the product of the two part counts. Blocks v0.1: no (paths are short).
- (4) AIEOS_PINNED_RESUME_CHECK_PREVIOUS set to the base's pin is a standing loosening of the base run until a later A66 decision empties it (DEF-0255). Blocks v0.1: no (the reason of DEF-0255).
- (5) the three bench ports keep the old text. Blocks v0.1: no (advisory ports).
- (6) the Go shadow is advisory. Blocks v0.1: no.
- (7) DEF-0050's other points stay open. Blocks v0.1: no (each is DEF-0050's).
- (8) a write_set entry such as "src/" that met no risk rule before and now meets one such as src/*.py takes that rule's class and no longer escalates, exactly as an entry src/** does. Blocks v0.1: no (the entry is read as its folder).

## Items (rule 19 B5b; D-11302 (6))
- Done: DEF-0035 (R2 c, R2 d with R5 F5 and R3 built; R2 b, R5 F2, R5 F3 and R4 kept as built and pinned) and DEF-0225 (point (i)).
- Still open, for the reasons the contract gives: DEF-0024, DEF-0030, DEF-0031, DEF-0050 (F9 taken; a Log line), DEF-0058, DEF-0059, DEF-0063, DEF-0100, DEF-0101, DEF-0115, DEF-0121, DEF-0131, DEF-0137, DEF-0139, DEF-0148, DEF-0152, DEF-0155, DEF-0162, DEF-0163, DEF-0168, DEF-0188, DEF-0211, DEF-0213, DEF-0242.
- Not related: DEF-0008, DEF-0093, DEF-0095, DEF-0245.

## Numbers
Items opened 3 (DEF-0254, DEF-0255, DEF-0256); closed as done 2 (DEF-0035, DEF-0225). Dropped 0; dated entries on open items 1 (DEF-0050); accepted limits 20 (8 of the contract, of which (1), (4) and (7) are also held by items, and 12 of the findings section). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 79 and 80. Of them with 'Blocks v0.1: yes': 13 and 13.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-325-acceptance.md): first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 3; batch 23 0; batch 24 5; batch 25 0; batch 26 19; these make 61. Batch 27 24. Owed in all 85, from 87. DEF-0035 (open since 2026-10-10) is credited to batch 22, from 4 to 3; DEF-0225 (opened in batch 23) to batch 23, from 1 to 0 (D-11292 (3)). TASK-326 is a clean-up task and the fifth task of batch 28, so batch 28 ends with these records; its count cannot be read before the records commit exists, so it is read after it by records-route/count_batches.py of the self-build working folder; the next decision classifies the entries and states the rise, and the next records quote the count (revisions 19 and 23).

## Slips and blocks of the task (D-11292 to D-11303)
- D-11292 (2): a compaction step run late (MAIN :422744, :422922).
- D-11293 (1): a check and an Edit outside the order (MAIN :424299, :424305).
- D-11294 (2): a compaction step run late (MAIN :424750, :425103); resume.go edited in two messages with no check between (MAIN :425401, :425427).
- D-11295 (1): a stop: a call to mcp__visualize__read_me, not released (MAIN :426577). No harm.
- D-11296 (1): a stop: two calls in one message (MAIN :426964, :426965); two checks that did not go alone (MAIN :426850, :426878).
- D-11297 (2): a compaction at MAIN :427482 whose step did not run and was not reported.
- D-11299 (7): a compaction step run late (MAIN :428993, :429318).
- D-11300 (4), (5): a compaction step run late (MAIN :430081, :430200); two waiting calls while the suite ran (MAIN :429879, :429967).
- D-11303 (1): a compaction step run late (MAIN :431492, :431698); an app reminder followed by another call than the waiting one (MAIN :431842, :431845).
- D-11304 (1), the D-11303 chain: the compaction count before the before-push check was never run; a compaction in the drafting step (MAIN :432862) whose step came only after a count and a waiting call (MAIN :432930, :432947, :432959); one count sent in a message with a Read. No harm.
- Script faults: check_t326b.sh's grep of its own label line (D-11302 (2)); p3u326/commands.md carries decision numbers one too high (D-11302 (7)).

## The landing
Push 2 (D-11298) and push 2b (D-11301): the branch task/TASK-326, a new branch and then a fast-forward, no force. Push 3 (D-11303): a fast-forward of GitHub main from 3b9ad0c5d96d9e905f157f6a7b5e40fd7aac13e4 to e127ff430b411288401d5df00b54768bb943f501 (four commits, no merge, no force; p3u326/push3_out326.txt, p3u326/lsr_after_p3.txt); the local main followed by a fast-forward (p3u326/ff3_out326.txt). CI of main at e127ff430b411288401d5df00b54768bb943f501: aieos-checks run 51061516075 and aieos-native run 51061515715, both success, 'mismatches: 0', 83 lines (p3u326/check_out_m326.txt); the conformance base run passed with the base's Resume Check file equal to the version TASK-320 left, accepted through AIEOS_PINNED_RESUME_CHECK_PREVIOUS. The branch task/TASK-326 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p1t326/push1_out326.txt sha256 b734e4c4d9c099ebb458c2758d574df32534378e8586ad60debc03dcc5ab4ea2
- p1t326/lsr_after326.txt sha256 1d74ef354a00a6930e6da5bba852cd411774f699368fc96d607b26369d59a1d0
- p2t326/mut326_out.txt sha256 ba9ee4e11ab179693c6e9be31e8bbbd1645af608109572d3f8ecad0a6ca56911
- p2f326/mut326f_out.txt sha256 63563f870b4b7ec5c2cb99c1bc77b9745c5069438a32235c86f51bdc9cf07c4b
- p2f326/suite_k326v_out.txt sha256 1b6b3cf85f9090f87d8c93422f6b6bf9dfd8db4a068df4117d270418934a1963
- p2b326/push_out326.txt sha256 0a104528b78ae215c5020a91c44d629e73ebae35a995363cea76f6f45a518f68
- p2b326/lsr_after326.txt sha256 8c89e924d7389199924c100a71d757d90eb830071dd38b462d588cf3d0777a01
- p2b326/ci_b326.txt sha256 21725d31704b6cb6edde60c3e36ff2a6f2e5ef673736a8a1f4639785bd20ec6c
- p2c326/push_out326b.txt sha256 2664fe9b4d9a362f5ced7da36d54d513500007d913d61551e12a3af95de3c978
- p2c326/lsr_after326b.txt sha256 38e1072674a58392feaea8f8cf69a69ad9c2f28098354bbdf21ce11daeef4b08
- p2c326/fetch_b326b.txt sha256 ae1b71060000a73d5f2ff83892a09dcb88d847c871fd863c56146dc1f4bada6c
- p2c326/ci_b326b.txt sha256 869982ae544ba2d55a7f468488de722be94fcadd5c7fe9f2dfcd0c93f6e6b808
- p3u326/prepush_m326_out.txt sha256 c73614dbfc9b4ba458faf497d3e1dbb9ab2135266d6b47aabbe3dbed28d68114
- p3u326/prepush_p3_out.txt sha256 c73614dbfc9b4ba458faf497d3e1dbb9ab2135266d6b47aabbe3dbed28d68114
- p3u326/push3_out326.txt sha256 705be5713bda5bbc5fcc3c1fd6b9a353d484ab36f3cfb5644e2cb0d06ee286e1
- p3u326/lsr_after_p3.txt sha256 902f48fed7865c12f878ae33bfa826efe7347ab93d6d7257fb638b61bc6c2cc9
- p3u326/ff3_out326.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3u326/fetch_out_m326.txt sha256 5f4204c116f815b91cd35e681c1011228b9f8f43e87a43e1b94df2cbad2170ee
- p3u326/check_out_m326.txt sha256 00ecff6665de55703a3acb9b4c1eb798121ab980c502ea066e19f0d41b322488
- p4t326/derived326_run.txt sha256 bf391b8edfae50768e2713c1530d949042ced1e28f7ccb4640fdeca7a864438b

## Late review (DEF-0262), 2026-12-24, made after acceptance, standing for human_review
TASK-326: PASS at the accepted head e127ff430b411288401d5df00b54768bb943f501. Reviewer: a decision-agent instance, claude-opus-5-6 (subagent agent-a876718bf77e2041c of session a8e50aac), same lineage as the worker, not independent in kind. It took no part in the task's reviews or acceptance. No class B and no U finding. Ruled by D-11424 ruling (5), recorded under D-11425. Not checked by the review: hashes against bytes, any test or CI run.
Property coverage: INV-005 and the equivalence of meet are covered; folder entries, the unmet-pattern suffix, what meet means against a path listing and random agreement of the Go shadow are not. The entry is met in part.
- W1: specification 3 cites resume_check.py lines that this change moved. Accepted limit, Blocks v0.1: no.
- W2: the contract's constitution list omits INV-005; a property test covers it. Accepted limit, Blocks v0.1: no.
- W3: the property test's "holds no recursive call" is shown only through the 5,000-part case; this page already records it. Accepted limit, Blocks v0.1: no.
- Why they stay: each accepted limit above is wording or test strength, so no check, governor result, record or secret depends on it. None can be fixed inside the task, which was accepted and landed before this review.
