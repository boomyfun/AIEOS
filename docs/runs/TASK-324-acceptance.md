TASK-324 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-22, recorded 2026-12-22). Decided by: decision agent (A41, A51), D-11269 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the choice of the item (D-11264), the mutant run (D-11264, D-11265), the run ruled to count and the contract approved (D-11266), push 1 and the task-branch commit (D-11267) and push 2 with its two reviews (D-11268); landed at D-11270; these records D-11271. Not the owner's acceptance and not a governor result. Bound to the commit e0fd907a5cc4a34b76e5395600e720ce0ce3961e on the branch task/TASK-324, the accepted tip, one commit on main at 8c3518d53abb257170b1e88bb89d05466ad4a2c5 (the contract commit; the contract's base_commit is ac2f013de464cf4ab904333ccb0433a2da90e30e); and to the contract docs/tasks/TASK-324.yaml (sha256 cc3c62c2b262df67d6f2e4e1fcb8fc55d38858d1ed13684f8110ec851d846803). Risk low; owner_kept_act false (OPS-002 reads 0 owner-kept paths of the 1 changed); the decision agent accepts under A41 and A51. No human reviewed this change. Accepted; DEF-0238 is closed as done and no item is opened.

## The change
One added file, docs/runs/TASK-303-mutants-per-test.md (sha256 18e80fed22a45d76179ea48b9d5f0e4f124a45bb9940a0843e018e32edde2b4a, 16507 bytes, 475 lines): the record of one run of the TASK-303 mutants, as rebuilt at TASK-313, each against one test named before the run. No file under src, tests or .github changes. It meets point (12) of DEF-0238, which asked which test kills each mutant.

## The acceptance criteria (D-11269 (6))
- AC1: met. The file states each of the 26 mutants with its file, old text, new text, named test and result; with no mutant 23 of 23 named tests passed and with its mutant 26 of 26 were killed by the named test. The decision agent compared the file with c324/mut324_out.txt, c324/named324.txt and c313/mut313.py by eye; the build script of the file reads the old and new texts back from their JSON strings and refuses on a difference.
- AC2: met, by machine at the commit: one path added; the SHA-256, size and line count above; no CR, no tab, no non-ASCII character, no e-mail address and no GitHub URL.
- AC3 (CI of the task branch): aieos-checks run 50980299189 and aieos-native run 50980299234, both success, 'mismatches: 0' (p2t324/ci_b324.txt): unit 4595, integration 312 and property 249 tests; build and lint pass; the rule steps report 0 findings; GOV-003 and OPS-002 report 0 of 1 changed paths; GOV-003 base tests 5156 run, 0 failed.
- AC4 (reviews): R1 (agent aa094c924a5966711, claude-haiku-5-5, a model other than the main session's and the decision agent's) and R2 (agent ae18ba02af357bac9, claude-opus-5-6, the decision-agent review, not independent in kind), both read-only and both beginning with the evaluated id; findings and classes below; no class B. R1 made one search over the whole scratch folder c313, outside its brief's list, and read no content of the other files.
- AC5 (closing): the Log line of DEF-0238 and its Status done, written after main's CI at the landed commit succeeded, with the limits and numbers below.

## Findings and their classes (D-11269 (4))
- No B finding and no U finding in the file; no finding needs a fix round.
- R1 item 2 (marked B by R1, "Slices of at most 110 seconds") and R2 W4: W. The 110 seconds is the time limit around the run command (D-11265); the script's own budget inside it is 95. The sentence is true.
- R1 item 1 (marked U by R1, the source of t303-m12's test name) and R2 W2: W for the file. DEF-0232 point (6) names an assertion, not a test; the test was reached from it in D-11264, which the same sentence of the file cites. The part of this finding about the contract is U, in the contract's text only: see KNOWN LIMITS (3).
- R2 W1 (t303-m12 dies before the assertion meant): W for the file; see limit (6).
- R2 W3 (t303-m05 and t303-m23 die over an AttributeError): W; see limit (6).
- R1 item 3 (the label of the release), item 4 (a cut local path), item 5 (the id m7) and item 6 (AC2's values are not in the file; a file cannot hold its own hash): W.

## The contract's KNOWN LIMITS (TASK-324.yaml), each with its Blocks line
- (1) same-lineage evidence. Blocks v0.1: no (the run is advisory and changes no code).
- (2) two kills are by an ERROR and not by an assertion (t303-m06 TypeError, t303-m08 ImportError). Blocks v0.1: no (the named test fails, which is what point (12) asks).
- (3), stated right: the contract says the tests were named from the class runs of TASK-313; that holds for 24 mutants (some of those runs were per module), while m7's test came from its own run at TASK-313 and t303-m12's from DEF-0232 point (6). The run shows that each named test kills, not that no other test does. Blocks v0.1: no (the contract's wording; the file states the sources right).
- (4) t303-m15 is replaced by TASK-313's m7. Blocks v0.1: no (its old text is gone since TASK-308).
- (5) the run holds for the commit it was made at. Blocks v0.1: no (a later change of these files has its own tests and reviews).

One more accepted limit (6), from the reviews: t303-m12 is killed by an assertion of its named test at tests/unit/test_recovery.py :373, so the assertion at :375 still has no mutant that fails it; t303-m05 and t303-m23 die over a finding that reports an AttributeError inside the code. Blocks v0.1: no (test strength only, no wrong result). Not fixed inside the task, because the contract rules out a second run.

## Numbers
Items opened 0; closed as done 1 (DEF-0238); accepted limits 6 (the KNOWN LIMITS and limit (6)). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 81 and 80. Of them with 'Blocks v0.1: yes': 13 and 13.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-323-acceptance.md): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 1; batch 24 5; batch 25 0; batch 26 19; these make 64. Batch 27 24. Owed in all 88, from 89. The one item closed is credited to batch 26, from 20 to 19: DEF-0238 is open at batch 26's end commit and absent at those of batches 22, 23 and 24, and batch 25's rise owes 0 (D-11269 (7), D-11270 (5)). TASK-324 is the third task of batch 28 and a clean-up task; one product task may be accepted before the next clean-up task. The batch count at main is read after the records commit by count_batches.py.

## Slips and blocks of the stretch (D-11270 (6))
- D-11264 (1): the compaction step skipped and one gate run twice (MAIN :405984, :406009). D-11264 (2): reads beyond the planning list.
- D-11266 (1): a scratch edit ran before the sentence that belongs after a wait step (MAIN :406703 to :406722).
- D-11267 (1): a late compaction step (MAIN :407306, :407713). D-11268 (1): the same (MAIN :408509, :408732, :408749).
- D-11269 (2): the wrong constitution path in the reviewers' brief, counted for the worker and the decision agent; both reviewers used the right file.
- One block, not a slip: D-11265 (1), the owner's command guard refused a step before it ran (MAIN :406462, :406463); the cause was the decision agent's wording.
- The grouped call under D-11262 is letter (bq) of DEF-0245, recorded in these records, and is not counted here. One more slip, of the D-11270 chain, named by the worker and ruled in D-11271 (2): the RULINGS of the D-11269 file were not read again before these records were drafted, as D-11270 had ordered; the drafts were compared with that file at D-11271.

## The landing
Push 2 (D-11268): the branch task/TASK-324, a new branch, no force. Push 3 (D-11270): a fast-forward of GitHub main from 8c3518d53abb257170b1e88bb89d05466ad4a2c5 to e0fd907a5cc4a34b76e5395600e720ce0ce3961e (one commit, no merge, no force; p3t324/push3_out324.txt, p3t324/lsr_after_p3.txt); the local main followed by a fast-forward (p3t324/ff3_out324.txt). CI of main at e0fd907a5cc4a34b76e5395600e720ce0ce3961e: aieos-checks run 50983957559 and aieos-native run 50983957470, both success, 'mismatches: 0', 56 lines (p3t324/check_out_m324.txt). The branch task/TASK-324 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t324/pin_tip324.txt sha256 f6433d9d3483663d28969db8e734f61610c4905349096ddd8b950e8e340feed7
- c313/mut313.py sha256 663ede85d525db2f543a798aec1287dcf9864e639213d7c0660876a8f8f09b56
- c324/named324.txt sha256 6578182da7f297b7f158c4775f535a90e11bd8ee0b08fc27317bf474e0b62c96
- c324/mut324.py sha256 b3b51766985244c5b60ca591de65b069a80faaf208229dc9f0035cc49e287575
- c324/mut324_out.txt sha256 5584a246b8356fd983305431a641ec1d8f1ecbd65d099717efbd9e5211b43530
- c324/ev324b.py sha256 9179f7e092f072bb189c512709f605b9d1b886bdeee22a8151c23ad315d53878
- c324/TASK-303-mutants-per-test_v2.md sha256 18e80fed22a45d76179ea48b9d5f0e4f124a45bb9940a0843e018e32edde2b4a
- p2t324/prepush324_out.txt sha256 829f68c7dc3d52fbb3f6c30e29cd3d9c726aa52ec539dce948c3e66c9a8cf84d
- p2t324/push_out324.txt sha256 1a65edc57d32d72bf645377658b93e6a42c54a05aeaf044208497f6dc24dfaac
- p2t324/lsr_after324.txt sha256 e707d463b6c11996d0f23e44cb732e808b6ba80d9a54c6864f1873462482f1a4
- p2t324/fetch_b324.txt sha256 1d15be3a0842b0b50074085615713b3a7ea2553d2d5d6880449fd19d115045a6
- p2t324/ci_b324.txt sha256 4203630c28746467f18c0c3936c733a8ac27cdd70b67f1ee6033b05d15b53055
- p3t324/prepush_p3_out.txt sha256 829f68c7dc3d52fbb3f6c30e29cd3d9c726aa52ec539dce948c3e66c9a8cf84d
- p3t324/push3_out324.txt sha256 a6b0c54c0a0e85d4574c29d4ee08ba0492cb190a28beaf8da5f8b7812b2a4006
- p3t324/lsr_after_p3.txt sha256 4d74b97bf71394ea6530875861caefb6b8e265622d401b37a5a4f60dfac3f148
- p3t324/ff3_out324.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3t324/fetch_out_m324.txt sha256 a5204a9bd4d69f04b871baff8d4018f46b24dde90e4a88ebdd1cf48024cbc045
- p3t324/check_out_m324.txt sha256 df9d56ce421216896f814cc1691f204312f44e6e05a49a849d69482c859728b4
