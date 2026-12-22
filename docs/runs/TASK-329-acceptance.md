TASK-329 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-23, recorded 2026-12-23). Decided by: decision agent (A41, A51), D-11327 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the plan (D-11317), the contract (D-11318), push 1 (D-11319, D-11320), the code and its mutants (D-11321, D-11322), the code commit (D-11323), push 2 with its two reviews (D-11324), the reading of them with the fix round (D-11325) and push 2b (D-11326); landed at D-11328; these records D-11329. Not the owner's acceptance and not a governor result. Bound to the commit e491239a093337898aec2d1fd1e241c930debe6f on the branch task/TASK-329, the accepted tip, two commits on main at 7154de429f3f0e15f3c5c2532c458c05505c3eb0 (the contract commit; the contract's base_commit is 9db8bb587862d88dc6f57e4bb48ac6a08512ee57): a74b8a8a6f24de714b4e8200dfe55ea0606fbdd4 (code), e491239a093337898aec2d1fd1e241c930debe6f (the review fix); and to the contract docs/tasks/TASK-329.yaml (sha256 bc88fadcc9b2ce44e006ae5e6347443ed10a993519df92e6217d9ef767d56e80). Risk high; OPS-002 reads 0 owner-kept paths of the 9 changed; the decision agent accepts under A41 and A51. No human reviewed this change. Accepted; DEF-0142 is closed as done; DEF-0258 is opened.

## The change
Nine modified files (numstat against main at 7154de429f3f0e15f3c5c2532c458c05505c3eb0):
- src/aieos_bootstrap/base_inputs.py: sha256 a6c3e65ea2821a654f660168cc17a9fc15df008e3c4d0acd89358179770463e7, 40609 bytes, 874 lines; 1 added, 1 removed.
- src/aieos_bootstrap/cli.py: sha256 feefb9ac2d35a4188f0cdccd816d279799c56e8abca819862585d03f238caf46, 74480 bytes, 1184 lines; 22 added, 11 removed.
- src/aieos_bootstrap/launcher.py: sha256 f15ab39516165a3352cee113efe9e376eef62c816618379d76886846e86fb449, 162857 bytes, 2536 lines; 67 added, 18 removed.
- src/aieos_bootstrap/mcp_server.py: sha256 bab1eff5fb4a5c9257c8b8299123cc44e208c9548000dd10ed39e258da96eb09, 28440 bytes, 555 lines; 28 added, 10 removed.
- src/aieos_bootstrap/reverify.py: sha256 115b9b3362df329a86e305ef4de4d364f90ba69da4f0a55826c7770cf583d623, 9078 bytes, 164 lines; 4 added, 3 removed.
- tests/unit/test_base_inputs.py: sha256 e5c81c294db0721389b41942862db532cdb9d0b8f2fb7a09682653df42e757cd, 46879 bytes, 867 lines; 19 added, 0 removed.
- tests/unit/test_cli.py: sha256 906214bfaa0dd6e346e048fc9086e5ebb95c99e27fb1288ccdf493c49738eb66, 26994 bytes, 503 lines; 7 added, 4 removed.
- tests/unit/test_cli_launch.py: sha256 77e8d811ce0416a5c23c19467bc5d5e7c94a06e05b712c9ec3bc7568d4054e21, 97583 bytes, 1619 lines; 115 added, 10 removed.
- tests/unit/test_mcp_server_work_order.py: sha256 29b7de7ea0d89ab6ad645068609edd653f6548bfc1a9537d5913235fbbea19cb, 27730 bytes, 515 lines; 36 added, 0 removed.
A Work Order is now one a launched session can read: the files layer's budget is 16384 bytes, so larger files are references; `aieos launch` compiles the Work Order before the session starts and refuses, with its own reason, a launch whose Work Order does not compile or whose result is over 49000 characters.

## The acceptance criteria (D-11327 (6))
- AC1 to AC6: met; the mutants M1 to M7 are killed.
- AC7: met as worded; DEF-0030's Log entry (u4) names what its wording missed.
- AC8: met; nine paths, context_compiler.py not among them.
- AC9: met. The mutants, the refit and the base suite ran at the code commit; they were not run again after the fix, whose code is the same (D-11325 (5)). The suite at the tip: 4628, 312 and 251 tests, 0 failing.
- AC10: met: CI of the task branch at e491239a093337898aec2d1fd1e241c930debe6f: aieos-checks run 51123109150 and aieos-native run 51123109095, both success, mismatches 0; 0 of 9 owner-kept paths; of 5179 base tests only the four ruled ones fail.
- AC11: met: R1 (agent a88fa49847c39d272, claude-haiku-5-5) is the other_model_review and R2 (agent a8ea4ca6894d932ed, claude-opus-5-6) the decision_agent_review, same-lineage and not independent in kind; both read-only and bound to e491239a093337898aec2d1fd1e241c930debe6f.
- AC12: met by these records, after main's CI at the landed commit succeeded.
- Departure: a fourth base test fails, test_the_keywords_go_through_only_when_both_are_given (D-11319 (5)).

## Findings and their classes (D-11327 (4)): no B; no push 2c
- R1 U "did not get to read" (launcher.py): not a defect; docs/runs/fifth-real-run-result.md R1 and R4 show the shell call and then the Read refused.
- R1 U "a launched session's runtime runs it" (mcp_server.py): not a defect; the runtime's MCP file starts that module, and it lies outside the repository.
- R2 U1 (launcher.py, paragraph 4a): confirmed. start's default recover also checks the log and refuses, so the code is stricter than the text. DEF-0030's Log, (u4). Blocks v0.1: no.
- R2 U2 (launch_outside's docstring and the check): confirmed by reading, not by a run. The launch measures with its own source tree; the session's server loads E:/AIEOS/src. DEF-0258. Until it is fixed, the pre-run record and the launch request of every real run show by a command that the launch runs from E:/AIEOS/src with that tree clean at main.
- W, accepted limits, Blocks v0.1: no for each, not fixed because rule 22 gives no push 2c: (a) cli.py names a four-argument call whose keywords follow lines later; (b) the docstring of one test of test_cli_launch.py does not name work_order; (c) a scratch print calls a byte budget "characters" (no repository file); (d) launcher.py's "two exceptions" sentence does not name work_order; (e) launcher.py's sentence on the bound holds only when work_order is given, which the docstring of launch_outside says.

## The query answer (D-11327 (5), D-11328 (4))
One read-only size run was made on a scratch clone at e491239a093337898aec2d1fd1e241c930debe6f with a stood-in lease, not an observed tool call. It showed no answer: for TASK-136 and TASK-327 the Work Order was refused with "resume record: the decision is not CONTINUE or CONTINUE_WITH" and two contract differences, since neither task has a record that matches its contract at that commit. So an over-long query answer is not shown, and no item is opened for it. It stays not verified.

## The contract's KNOWN LIMITS (TASK-329.yaml line 14)
- (1) to (8) as the contract states them. Blocks v0.1: no for each: none lets a check pass wrongly, and the contract gives the why of each.
- No unit test runs the real work_order_text through a real launch. Blocks v0.1: no (the next real run exercises it).

## Items (rule 19 B5b; D-11327 (7))
- Done: DEF-0142.
- Still open: DEF-0030 ((u3) done, (u4) added), DEF-0058, DEF-0065, DEF-0077, DEF-0078, DEF-0084, DEF-0090, DEF-0092, DEF-0093, DEF-0095, DEF-0100, DEF-0101, DEF-0105, DEF-0117, DEF-0131, DEF-0152, DEF-0156, DEF-0185, DEF-0233, DEF-0236, DEF-0237, DEF-0248, DEF-0255, DEF-0256, DEF-0257, for the reasons the contract gives. DEF-0255 is taken by the first task with a code commit after this landing.
- Not related: DEF-0056, DEF-0178, DEF-0242.
- DEF-0142's other points (D-11328 (5), D-11329): each stays open in an item and none is turned into an accepted limit (rule 18 B1): DEF-0105 (the `aieos import` read set, the test gaps and the docstring of run_task, a stale sentence of specification 7 :30 and :134), DEF-0131 (a replan command), DEF-0095 (the read-set record after a submission) and DEF-0256 (a traced file at the root; the field deferred_items). Next step, under its own decision (AC12): the revision of specification 7 that names the new check and reason and corrects :30 and :134.

## Numbers
Items opened 1 (DEF-0258); closed as done 1 (DEF-0142). Dropped 0; dated entries on open items 5 (DEF-0030, DEF-0095, DEF-0105, DEF-0131, DEF-0256); accepted limits 14 (8 of the contract, of which (7) is also held by DEF-0256; 5 of the findings section; the missing test named above). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 81 and 81. Of them with 'Blocks v0.1: yes': 14 and 13.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-326-acceptance.md and D-11306): first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 2; batch 23 0; batch 24 5; batch 25 0; batch 26 19; these make 60. Batch 27 24. Batch 28 14. Owed in all 98, from 99. DEF-0142 (open since 2026-11-19, and open at batch 22's end) is credited to batch 22, from 3 to 2. Batch 28 (TASK-322 to TASK-326): 82 at its start, 96 at its end, all 16 entries counted (D-11306). TASK-329 is a clean-up task and the first task of batch 29.

## Slips and blocks of the task (D-11317 to D-11328)
- Compaction steps run late or not at all: D-11317 (2); D-11324 (1); D-11326 (1) (boundary MAIN 446286, step 446342); D-11328 (1) (boundary 447419, step 447543); D-11329 (1) (boundary 448813, step 448912, after three end reads; the first record drafts had been written before the files the order names were read, and part of those reads used a shell command the order did not release). D-11329 (6) corrected the first drafts of these records: a commit subject that the batch count would have missed, missing totals, the schedule of DEF-0258, and two open points written as limits.
- Guard block at the mutant run: the decision released a command form the owner's guard forbids (D-11321, the decision agent's own fault).
- A push command listed a folder that did not exist yet, a stop before the push ran (D-11320; the decision agent's own fault).
- Drafts deferred although the order did not leave it to the worker (D-11322 (4)).
- Unreleased or repeated read-only calls, a hand-made list, partial re-reads and extra status calls in the D-11317, D-11318, D-11319, D-11324, D-11325, D-11326, D-11327 and D-11328 chains.
- One Edit call and another call in one message (D-11323 (1)).
- A size script drafted with the session and the root swapped, found before it ran (D-11328 (4)).

## The landing
Push 2 (D-11324) and push 2b (D-11326): the branch task/TASK-329, a new branch and then a fast-forward, no force. Push 3 (D-11328): a fast-forward of GitHub main from 7154de429f3f0e15f3c5c2532c458c05505c3eb0 to e491239a093337898aec2d1fd1e241c930debe6f (two commits, no merge, no force; p3u329/push3_out329.txt, p3u329/lsr_after_p3.txt); the local main followed by a fast-forward (p3u329/ff3_out329.txt). CI of main at e491239a093337898aec2d1fd1e241c930debe6f: aieos-checks run 51129667941 and aieos-native run 51129667681, both success, 'mismatches: 0', 76 lines (p3u329/check_out_m329.txt). The branch task/TASK-329 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p1t329/push_out.txt sha256 76145890c22a9e69087afc9132f50f1e22bc2ea179c23f527f622a55c7d28701
- p2c329/push_out329c.txt sha256 7a8552e67de10a5c56d394c74ef62ee0ac293cf8e4434893f70955f62bbb22d9
- p2c329/lsr_after329c.txt sha256 bb780fb0cb8759c1c2c59de02eee73563566c550753c90cc223ad3dd889b216d
- p2c329/fetch_b329b.txt sha256 24f46efe82b19e0d19307d08b126f50a6cdc2d19c6894ef1831405b8a70d7955
- p2c329/ci_b329b.txt sha256 52c3e4ee76714828fd805cc21388c3a82ddfd4643d7b9a7ebb747f6cb933f55f
- p2f329/suite_k329f_out.txt sha256 8a557d12aca5da92d8070a0bd3b3243c3b70b0d627422f17d3ac17fbf4f580fd
- p3u329/prepush_m329_out.txt sha256 89f083b69f742ffd7e61be4130cbc460c8077b7607b44b6638e8743b564caf01
- p3u329/prepush_p3_out.txt sha256 89f083b69f742ffd7e61be4130cbc460c8077b7607b44b6638e8743b564caf01
- p3u329/push3_out329.txt sha256 3a57c19fe9206b5d3da0522135780b92e467b248fdba1501b78246bb8535a13e
- p3u329/lsr_after_p3.txt sha256 2b27ac05b69b4686227297d1d6dc5248f4459e1a7a3e791267b53483cca7deb5
- p3u329/ff3_out329.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3u329/fetch_out_m329.txt sha256 98d59e0b0129aff51c40eeb227ce6042e9c450528d34b1cc08f423ec3d5bf1ad
- p3u329/check_out_m329.txt sha256 36bbcb37513dda4f1bc4a5268a1b5513106c46684f0d851e59d0c52458342f71
- p5t329/size_out.txt sha256 2e845f55fc6db060a5ffd4d1eb3cd3c4cb70bbaa8d56c86c5d1034ca6fde10eb
- p2t329/mut329b_out.txt sha256 ac7c8375570f5b6e274c7c1926a9a55e5b8ed077bb267fcf7572f8228afb68d8
