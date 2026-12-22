TASK-325 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-22, recorded 2026-12-22). Decided by: decision agent (A41, A51), D-11287 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the contract (D-11279), push 1 (D-11281), push 2 with its two reviews (D-11282), the CI read with the fix round ruled (D-11284), push 2b (D-11285, D-11286); landed at D-11288; these records D-11291. Not the owner's acceptance and not a governor result. Bound to the commit 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9 on the branch task/TASK-325, the accepted tip, two commits on main at e59442e7cc13f272f426396f1786f1895a21caaa (the contract commit; the contract's base_commit is ac8989ad6d99fcf9d7e4d333a956e3bf457e3c29); the first of the two is 3ad72bbb728b3b033dbafb564a649586e912a61c; and to the contract docs/tasks/TASK-325.yaml (sha256 07775734a45dbd38634a48abac8146088c90103508dedb69085ea7b29ebbc96d). Risk high; owner_kept_act false (OPS-002 reads 0 owner-kept paths of the 2 changed); the decision agent accepts under A41 and A51. No human reviewed this change. Accepted; DEF-0057 is closed as done and no item is opened.

## The change
Two modified files.
- src/aieos_bootstrap/drift.py: sha256 549a9be5162e1b690407eee30ed52110bbbe7142ba98d062336638acdb7d8300, 9923 bytes, 178 lines; numstat against main at e59442e7cc13f272f426396f1786f1895a21caaa: 30 added, 22 removed.
- tests/unit/test_drift.py: sha256 b11edad8ed9c750dd0dcfcbca513330b30b1aa982289d6b7a9763dcd336eb966, 24231 bytes, 446 lines; numstat: 70 added, 0 removed.
The constitution-drift computation now counts a rule result or a task record only of the two source classes that reconciliation counts, and an article whose scope the matcher cannot evaluate applies and is named, instead of an exception. This changes the approved reading of TASK-030's AC2, AC3 and AC5.
One departure from the contract: it says one commit on the task branch; there are two, because the review points of the first commit were fixed at once (rule 22, D-11284).

## The acceptance criteria (D-11287 (5))
- AC1: met. The diff changes only the two files and, in the module, only the parts AC1 names; D1 to D6 are as built; EVENT_TYPE is on line 51.
- AC2: met. T1 to T7 check what their names say; no line of an existing test is changed.
- AC3: met (p2f325/mut325b_out.txt): M0 fails no test; V0 fails exactly T1, T2, T4, T6 and T7; M1 to M8 are each killed by the named tests; M9 and M10 are extra and die too; cases not as expected 0.
- AC4: met. The figures of the two files are above; no added line holds a CR, a tab or a non-ASCII character. The whole suite passed in a clone at 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9: unit 4602, integration 312 and property 249 tests, 0 modules not exit 0 (p2f325/suite_k325b_out.txt).
- AC5: met. CI of the task branch at 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9: aieos-checks run 51015434894 and aieos-native run 51015434923, both success, 'mismatches: 0' (p2c325/ci_b325b.txt): unit 4602, integration 312, property 249; GOV-003 reports 2 evaluator paths, OPS-002 0 owner-kept; GOV-003 base tests 5156 run, 0 failed; the replay line reads failed: 0.
- AC6: met. R1 (agent a44c7f5cc64c0306a, claude-haiku-5-5, a model other than the main session's and the decision agent's) is the other_model_review and R2 (agent a9899ce5fcc617fff, claude-opus-5-6) the decision_agent_review, same-lineage and not independent in kind; both read-only, both beginning with the evaluated id, both bound to 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9 before the fast-forward of main. R1's search over the whole folder p2c325 returned lines of a checkpoint copy; R1 says it used none of them.
- AC7: DEF-0057 has its dated Log line on its four points and its Status done, written after main's CI at the landed commit succeeded; the limits and numbers are below.

## Findings and their classes (D-11287 (4)): no B and no U; every one is W
- R2 W1: a scope is named only if the matcher is reached before a match. The sentence speaks of a scope for which the matcher raises; if an earlier pattern matches, nothing raises and the article applies anyway; with no changed path nothing applies, as TASK-030 AC2 says.
- R2 W2: source_class in COUNTED stands beside "specification 2's form". The list says what this module requires. Specification 2 gives source_class as "one of B3" and sets no such limit: the limit is this module's, not the specification's.
- R1 1 and R2 W3: "about a thousand parts" is loose; by reading, about 500 "**" parts may already raise. "may" keeps the sentence true, and the guard covers both cases.
- R1 2 and R2 W4: T3 and T5 have no non-empty check (test strength only). If the two classes were gone, other tests would fail.
- R1 3: T6 depends on the recursion limit; it is KNOWN LIMIT (5).
- R2's note: drift.violations can still raise on a record with keys of mixed types or an id with a lone surrogate; unchanged from the base and outside the contract.
The review points of the first commit (D-11284 (4)) were fixed in the second.

## The contract's KNOWN LIMITS (TASK-325.yaml), each with its Blocks line
- (1) the source class is the writer's statement and is not checked against the channel the record came through (DEF-0051). Blocks v0.1: no (the caller's channel filter is in reconcile.py; the gap is DEF-0051's).
- (2) a matcher call that does not end or exhausts memory is not covered. Blocks v0.1: no (the scopes come from the constitution at the base, trusted input).
- (3) COUNTED is a second copy of reconcile.COUNTED, held equal by a test only. Blocks v0.1: no (the test fails on a difference).
- (4) the CI step texts are not mapped by drift itself (the mapping is the caller's), and two findings can appear after a landing that is not a fast-forward. Blocks v0.1: no (the first only names an article "no rule result"; the second only repeats a finding).
- (5) the test of the real matcher depends on the interpreter's recursion limit; the stand-in test does not. Blocks v0.1: no (test strength only).

## Further accepted limits, from the reviews
The W points above (the loose figure, the two missing non-empty checks, the two sentences of R2 W1 and W2, the note on odd inputs). Blocks v0.1: no (every sentence is true as written; none gives a wrong result on valid input). Not fixed inside the task: rule 22 allows no push 2c.

## Numbers
Items opened 0; closed as done 1 (DEF-0057). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 80 and 79. Of them with 'Blocks v0.1: yes': 13 and 13.
Running totals (master plan section 6 point (6) (c), revisions 13, 17, 19, 21, 22 and 23; the values before are those of docs/runs/TASK-324-acceptance.md): first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 1; batch 24 5; batch 25 0; batch 26 19; these make 63. Batch 27 24. Owed in all 87, from 88. TASK-325 is a product task, the one allowed between two clean-up tasks. Its closing of DEF-0057 is not a clean-up closure, so it counts toward no later rise; it counts toward the first batch's 36, from 11 to 10 (revision 17, "counts as revision 13 states": closed by any later task, and the item was open at 269d2d0acbdfaaaabaeb27ac466d482f4761bd1c, the accepting commit of that batch's last task). The next task is a clean-up task. The batch count at main is read after the records commit by count_batches.py.

## Slips and blocks of the task (D-11279 to D-11291)
- D-11279 (2), (3): two released reads in one message (MAIN :415901, :415902); a compaction step run late (MAIN :415936, :416188); one unreleased read.
- D-11280 (1): a stop: two calls that are not reads in one message (MAIN :416648, :416649). No harm.
- D-11281 (2): a compaction step run late (MAIN :417049, :417152); the check before a write sent beside other calls twice (MAIN :416964, :417114); one write with no check before its message (MAIN :417210).
- D-11286 (1), (3): a stop: five grouped reads before a push (MAIN :420218 to :420226), mostly the decision agent's wording; a late compaction step.
- D-11287 (1): one step of the order never ran.
- D-11289 (1), (3): one block, not a slip: the text guard refused one Grep beside a sentence (MAIN :422196); slips: an unreleased read (MAIN :422177), no waiting sentence after two wait calls (MAIN :422104, :422170), and the sentence itself (MAIN :422194).
- D-11290 (1): a compaction between the D-11288 call and its answer (MAIN :421379) was followed by no compaction step; the check of that chain counted only from its first step, and D-11289 did not name it. No harm seen.
- D-11291 (1): a stop: the check in the copy step of D-11290 named one wrong line number (102 for 101), an error of the decision agent; the step had already written its two copies, both as meant. The repository did not change.
- The slips of D-11283 and D-11285 are letters (br) and (bs) of DEF-0245, recorded in these records, and are not counted here.

## The landing
Push 2 (D-11282) and push 2b (D-11285, D-11286): the branch task/TASK-325, a new branch and then a fast-forward, no force. Push 3 (D-11288): a fast-forward of GitHub main from e59442e7cc13f272f426396f1786f1895a21caaa to 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9 (two commits, no merge, no force; p3u325/push3_out325.txt, p3u325/lsr_after_p3.txt); the local main followed by a fast-forward (p3u325/ff3_out325.txt). CI of main at 3ae14fc5041ed0cf827e4c61acdfc04e10c6dee9: aieos-checks run 51020007924 and aieos-native run 51020007970, both success, 'mismatches: 0', 61 lines (p3u325/check_out_m325.txt). The branch task/TASK-325 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p1t325/push1_out325.txt sha256 e47b55c196cdbd2a285d8fefebcd95d5df7c238f45d65bdfe7500bca684a1797
- p1t325/lsr_after325.txt sha256 a4fa9e8f75742bf3fba2625bdb365cc7f08a66138e797fae804631afe6c056c4
- p2t325/mut325_out.txt sha256 13315e2f708d2085ab1d268d0840949301cfe701516875657916255cca837d0a
- p2t325/suite_k325_out.txt sha256 379d503bca1fb039a4305a3c466e695e9e44fb24d0cd55b640f6a4fed87f0e25
- p2f325/mut325b_out.txt sha256 cc17f6d0b486227904e357362da43f3d889de149ef51d5a8ad9bf9aca41dcafa
- p2f325/suite_k325b_out.txt sha256 df3a1a41a890abbd72bd63e1ac62de7bb9c8dc6693c0f53b642fe55c84e4b557
- p2f325/pins_fix325.txt sha256 092c9beeb366627323cfce0015e8202cfd73a6e30f70aefcb4b179b5c868ba5d
- p2c325/prepush325b_out.txt sha256 b9ecbe294b67a8525b82f2c903dd40211c55de649d3f7191663c9163e73fae10
- p2c325/push_out325b.txt sha256 9a1cde04955a413778eb37256eb8b0b4408e2e370c8c2a2697c7a84af2b7b826
- p2c325/lsr_after325b.txt sha256 721fcfeb5275fca455ec3cee1881268fe91c089fbd2629d67615096a325a6207
- p2c325/fetch_b325b.txt sha256 2461b29a76be31af63d99cffb6120bc6cda73260afeefd3b2a456ece30dc97b9
- p2c325/ci_b325b.txt sha256 c2220bc3b88f44012f027bbe646a0579e0d433599ee92ed236c6fde8e8af21e6
- p3u325/prepush_m325_out.txt sha256 b654088bc06ef5f0b4a65169f96dc39e8ac1f39dc2c9324589808809f9bb2652
- p3u325/prepush_p3_out.txt sha256 b654088bc06ef5f0b4a65169f96dc39e8ac1f39dc2c9324589808809f9bb2652
- p3u325/push3_out325.txt sha256 ff539996cc86af594cd64002448bfeaaa6c82d6f12dcfb59e353dba7dce79109
- p3u325/lsr_after_p3.txt sha256 4440a21ea44fbd9400c8125d76c1dcb0526d583e88a185c1155ba3c55731ed64
- p3u325/ff3_out325.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3u325/fetch_out_m325.txt sha256 a11aa08134acec649b96320af74f34aef82f08f5de2aba5cbfa02e5a3247f537
- p3u325/check_out_m325.txt sha256 1d7077277a5cd131e5501c80c9203aa94c250c80eda8fa0490f0de0d808a5f0f
