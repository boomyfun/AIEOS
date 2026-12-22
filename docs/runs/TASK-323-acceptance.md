TASK-323 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-22, recorded 2026-12-22). Decided by: decision agent (A41, A51), D-11259 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the contract (D-11253), push 1 (D-11254), the code commit and the local runs (D-11255), push 2 and its two reviews (D-11256 to D-11258); landed at D-11260; these records D-11262. Not the owner's acceptance and not a governor result. Bound to the code commit ddb5c12d2671d2ba2be6bd45b16856ca05cfdd47 on the branch task/TASK-323, the accepted tip, one commit on main at ecdef8123ffdec3ad39ec923b1ae337ad045c868 (the contract commit; the contract's base_commit is 4317343d1ca621ccfec93140c7903b80eb6d2707); and to the contract docs/tasks/TASK-323.yaml (sha256 e85a6407ebae8baa4096b9aee02a72b5190db03ac6b364dfa545b22570a2e488). Risk high; owner_kept_act false (OPS-002 reads 0 of 2 owner-kept paths); the decision agent accepts under A41 and A51. No human reviewed this change. The high profile (AC7): an other-model review (claude-haiku-5-5) and a separate decision-agent review (claude-opus-5-6, not independent in kind), read-only. Accepted; no item is closed and no item is opened.

## The change
src/aieos_bootstrap/decision_replay_texts.py and tests/unit/test_decision_replay_texts.py. The local replay of the saved CI texts now takes the recorder of the records it remakes from the manifest record of the log (first the matched manifest whose files equal the saved files, else the first matched one, else the acceptance payload's), not from the acceptance record. In the module only the docstring, check_texts and two helpers differ, and _manifest_of uses one of them. The fault it repairs was found by the first use of the module on a real record (DEF-0137, Log of 2026-12-22; D-11252, D-11253).

## The acceptance criteria (D-11259 (5))
- AC1 (the design): only the docstring, _holding, _recorder_of, _manifest_of and check_texts differ (diff323.txt and the final module, read whole).
- AC2 (the tests): the five new tests are the cases (a) to (e); no test is edited or removed; two helpers of the test file gained a parameter whose default keeps the old behaviour.
- AC3 (the tests fail where they should): V0 (the final test file on the base module) runs 44 tests, the four cases (a) to (d) fail and (a) fails with the conflict finding; M0 fails nothing; M1 to M4 are each killed by the expected tests (c323/mutants_out.txt; D-11256 (3)).
- AC4 (scope and suite): numstat 38 16 (the module) and 43 8 (the test file), no bad added line; the whole suite at the code commit, unit 4595, integration 312, property 249, no failing module (c323/suite_k323_out.txt; D-11256 (3)). CI ran the same counts.
- AC5 (the real record): one run of the entry in a fresh clone at the code commit on TASK-233's decision.acceptance line with its saved CI texts and reviews file gave one LIMIT line and one TEXTS OK line and no FAIL line (c323/texts_out.txt). It was run through a runner file and not with -B -P (D-11252 (6)). It is same-lineage evidence and never a decision; it is cited here after the CI run of main at the landed commit succeeded (D-9757 C5).
- AC6 (CI of the task branch): aieos-checks run 50964796960 and aieos-native run 50964796967, both success, 'mismatches: 0' (p2b323/ci_b323.txt): the rule steps report 0 findings; GOV-003 2 of 2 changed paths are evaluator paths; OPS-002 0 of 2 owner-kept; GOV-003 base tests 5151 run, 0 failed; the INV-010 step prints one accepted engine pin, 19 passed, failed: 0.
- AC7 (reviews): R1 (agent a404597d176ad0a8b, claude-haiku-5-5) and R2 (agent aa5988bcee177fac0, claude-opus-5-6) of the session's subagents folder, both beginning with the evaluated id; findings and classes below; no class B.
- AC8 (closing and limits): the Log line of DEF-0137, whose Status stays open (its point (1) (a), the first real use of the module, is closed by the run of AC5, ruled at D-11262), and the limits and numbers below.

## Findings and their classes (D-11259 (3))
- No B finding; no finding needs a fix round.
- R1 item 1 (marked "B, conditional") and R2 U1, one point: U, in the contract's text only. Two manifests can hold the same saved files and carry different recorders; the recorder comes from the first, while the manifest that is checked is chosen by its reviews_sha256 and can be the second. Nothing compares the two recorders. It is stated right in KNOWN LIMITS (1) below. It is not B: the code does what R2 of the contract's design says, main never compared them either, aieos evaluate could not have written such a log, and no sentence in the module makes the untrue claim.
- R1 items 2 and 3 and R2 W6 (no stand-in test for step (ii); no test of an empty or non-str recorder): W; the mutant M4 shows that the real-steps test covers step (ii).
- R1 item 4 and R2 W3 (the _manifest_of docstring): W, true but incomplete, and older than this task.
- R2 W1, W2, W4 and W5 (module docstring lines): W, true as written.
- R1 items 5 to 9: no fault reported.

## The contract's KNOWN LIMITS (TASK-323.yaml), each with its Blocks line
- (1), stated right: when two matching manifests hold the saved files and carry different recorders, the first in log order gives the recorder; the check then fails closed on the CI and review records of the other, but not on the other's manifest record. Blocks v0.1: no (such a log needs a dishonest log writer, whom (2) already trusts).
- (2) the recorder is the log writer's statement, as the manifest is. Blocks v0.1: no (DEF-0110 and the module's own limits hold it).
- (3) the tests do not show that no other field differs on a real record; the run of AC5 does, for one record. Blocks v0.1: no (the check fails closed on any other difference).
- (4) that run uses a runner file and not -B -P, and is same-lineage evidence, never a decision. Blocks v0.1: no (the CI replay of the record does not depend on it).

## Numbers
Items opened 0; closed as done 0; accepted limits 4 (the KNOWN LIMITS). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 81 and 81. Of them with 'Blocks v0.1: yes': 13 and 13.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-322-acceptance.md): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 1; batch 24 5; batch 25 0; batch 26 20; these make 65. Batch 27 24. Owed in all 89, unchanged: this product task closes no item. TASK-323 is the second task of batch 28 and the one product task allowed between two clean-up tasks; the next task is a clean-up task. The batch count at main is read after the records commit by count_batches.py.

## Slips and blocks of the stretch
One count with its MAIN lines is in the Log line of DEF-0245 in these records.

## The landing
Push 2 (D-11258): the branch task/TASK-323, a new branch, no force. Push 3 (D-11260): a fast-forward of GitHub main from ecdef8123ffdec3ad39ec923b1ae337ad045c868 to ddb5c12d2671d2ba2be6bd45b16856ca05cfdd47 (one commit, no merge, no force; p3t323/push3_out323.txt, p3t323/lsr_after_p3.txt); the local main followed by a fast-forward (p3t323/ff3_out323.txt). CI of main at ddb5c12d2671d2ba2be6bd45b16856ca05cfdd47: aieos-checks run 50968070037 and aieos-native run 50968070026, both success, 'mismatches: 0', 59 lines (p3t323/check_out_m323.txt). The branch task/TASK-323 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2b323/pin_tip323.txt sha256 a29a472bd2c1d1ea3b67e2bdf175710faf49f72dd74f61e42635b762649366f9
- p2b323/diff323.txt sha256 e79357de45b9c57faea33fcf1954a24c3b8a257ff7e258dbdaf646b0807ef4eb
- p2b323/prepush323_out.txt sha256 67b2e953f729eade9cbb8440b9392b50c1c7a563c85d1209d20c0251d9bfdfcb
- p2b323/push_out323.txt sha256 822d5a62f91876d9fc636589b46e68708ceaba66f0341d891b89d6d9eb510c9c
- p2b323/lsr_after323.txt sha256 b051e7cba6deb9ef6e8f7182ff00c81f8bb674d019055278f28813eedff45e33
- p2b323/fetch_b323.txt sha256 1c8641fe77eb18ae8283551e377e2e91023267305ed1d96c74d42d897626ed56
- p2b323/ci_b323.txt sha256 82a319ce09a80e1475fd7515299af2438cbc531411d1b71fd69cb50c74404485
- p3t323/prepush_p3_out.txt sha256 67b2e953f729eade9cbb8440b9392b50c1c7a563c85d1209d20c0251d9bfdfcb
- p3t323/push3_out323.txt sha256 c186a037dc76d1493c526e4dcc5a1c7a3d3c60c962b5dcd42d55e2f0aa8437fd
- p3t323/lsr_after_p3.txt sha256 bc2b2bf577ad7dc463dd8b1b79b01c2348fd224c9a23f6259f878047cb889fca
- p3t323/ff3_out323.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3t323/fetch_out_m323.txt sha256 26e55c358f7b938f2946104cecc7d451436aec85f533143f7007b7d856d4e101
- p3t323/check_out_m323.txt sha256 4b93e8b7f2cae2ca8a341ae48e35d7771b28fefe980184864ad8e17b89cd5cec
- c323/mutants_out.txt sha256 5f504b326825a9e5a6351b7e3c643e426189d05fef8c90d7d7f32a9238a63a61
- c323/texts_out.txt sha256 413952e66c2bd697035cd78db585cb947dde0786ffdf6b7ee92bc4b103ea76f4
- c323/suite_k323_out.txt sha256 31a20eb77912bda0ad603b35e5dd67fb041b95bc73ad6566beba111145fb6332
