TASK-305 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), D-10819 (a fresh decider instance, definition revision 16), after the planning D-10801, the contract D-10802, push 1 D-10805, the preparation D-10808, the code commit D-10812, the push-2 kit D-10813, push 2 D-10815, the read-back D-10818; landed by D-10820; records D-10821; not the owner's acceptance and not a governor result. Bound to the code commit a59df9d06957d1ffbd0de976f5aa81975340f739 of the branch task/TASK-305, on the contract commit 3c993b1ecba998f4b3d4b99b743484f7edcccf5b, and to the contract docs/tasks/TASK-305.yaml (base 389a3cc39bc37c6bf833e90694420fe6ec8960b7). Risk high; owner_kept_act true (fail closed; the decision agent accepts, as for TASK-280). No human reviewed this change. The high profile (AC7): an other-model review and a separate decision-agent review of the pushed tip, read-only and bound to it before any fast-forward of main; the standing is advisory (A31). Accepted as built; DEF-0209 is closed as done; the points that remain are DEF-0240.

## The change
The first clean-up task of revision 21's planned items, on src/aieos_bootstrap/listed_change_check.py and tests/unit/test_listed_change_check.py, one commit with the trailer AIEOS-Task: TASK-305. ('unittest', 'main') leaves _PAIRS; a changed top-level statement that binds a value pair's name is refused unless it is an Assign of a tuple display of constants; the module's reading R2 states both; a new class TASK305Gaps holds three tests. Size: src +10 -1, tests +30 -1 (11 changed lines outside tests, at most 20).

## The acceptance criteria
- AC1: met, with one departure. Point 5: the third test refuses the three unittest.main forms and accepts a TestCase class. Points 1 to 4: the first test checks every value pair and the second refuses a list display, a tuple holding a list, a def and a class. Departure: AC1 says "another tuple of str constants"; the accept case is the nested ("c", ("d",)), and no flat str-only accept case exists (DEF-0240).
- AC2: met. Outside the docstring the diff holds three changes: the pair removed, _frozen_tuple added, the rule added in _safe's loop.
- AC3: met, at the decider's medium confidence. m01 to m03 each killed (t305/mut_1.txt); the output shows the return code only, and each mutant names one test (t305/mut.py, t305/run_names.py).
- AC4: met. No added line holds a CR, a tab or a non-ASCII character (checked by the decider over the whole diff).
- AC5: met by the worker's run in a clone of the base with the two files (t305/suite_b_out.txt: unit 4488, integration 302, property 249, no module failing). A first run (suite_a) had one failure, a wrong positive case in the new test, fixed before the commit (D-10810).
- AC6: met. CI of task/TASK-305 at the tip: aieos-checks 50195592246 and aieos-native 50195592177, success; rule steps 0 findings; OPS-002 0 of 2 owner-kept; GOV-003 base tests 5036 run, 0 failed; "mismatches: 0" (p2t305/check_out_t305.txt; the base tests line: p2t305/fetch_out_t305_1.txt).
- AC7: met. R1, an aieos-reviewer on Haiku 5.5 (agent a90005fea29b28238), and R2, a fresh decision-agent instance on Opus 5.5 (agent aa3df9820e1500bbd); each record begins "EVALUATED" with the tip.
- AC8: met by these records.

## Limits (accepted; each 'Blocks v0.1: no')
(1) The reaches of DEF-0209 points 1 to 4 stay accepted by the check. Blocks v0.1: no, the closing rests on the invariant, which the rule keeps for changed top-level statements and a test keeps for the tree; not fixed here because the check reads no file and does not verify the base value.
(2) The immutability test reads the values of the tree under check. Blocks v0.1: no, the check is advisory and nothing calls it; not fixed here because a test cannot read a base it is not given.
(3) The closing of point 5 does not depend on the Python version: unittest.main is no longer a pair, so every use of it in a changed statement is refused (this corrects the contract's KNOWN LIMIT (3)). Only the module's sentence that its result holds a module in .module rests on a CPython 3.14 reading, and no test checks it. Blocks v0.1: no, text; not fixed here because it was found after the push.
(4) The rebinding rule goes by name in every listed file: a changed top-level METRIC_NAMES = "a" is refused although harmless. Blocks v0.1: no, it fails closed; not fixed here because a rule by file would widen the change.
(5) Rebinding at run time by code outside the listed files is outside the check's scope; such code is machinery and is never auto-accepted (D-9693). Blocks v0.1: no; not fixed here because it is outside the module's reading.

## The reviews and their points (D-10818, D-10819; no push 2b)
Both reviews found no way to bind a value pair's name to a mutable value, the reaches harmless while the value is a tuple of str, and no other pair reaching a module. Code, test and text points left are DEF-0240. Added lines longer than 120 characters: recorded only; AC4 states no length limit. The mutant evidence shows the return code only: a limit of the evidence, weighed under AC3.

## Touch list and B5b
- DEF-0209 (the task's item): closed as done.
- DEF-0194 (touch): still open, not done, 'Blocks v0.1: yes' and 'Resume when' unchanged; TASK-305 builds no part of the reading mechanism.
- Point (6) (e): the open items marked 'Blocks v0.1: yes' whose 'Scheduled in' reads none or not scheduled are a standing departure from (e), carried to the next planning decision; DEF-0194 is the only one of the thirteen (the hand check's whole output: t305/rec/hand_e305.txt, pinned below).

## Numbers
- Items opened 1 (DEF-0240); closed as done 1 (DEF-0209); dropped 0; accepted limits 5.
- Open 83 before the records commit and 83 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records chain).
- Owed cleanup (revisions 19 and 21): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 5 -> 4 (DEF-0209); batch 23 5; batch 24 7; owed in all 52 -> 51. TASK-305 is the third accepted task of batch 25.

## Departures
D-10815's chain: (2.0) named D-10734 (G1) without stating it, and the worker ran the command as D-10812 states it; R1 and R2 ran in the background, not in the foreground; D-10815 (10)'s transcript lines and output hashes were computed after the chain's last step. Process slips of this session during TASK-305, each ruled where it arose: calls grouped in one message and forms not released (D-10803, D-10804, D-10806, D-10807 (a), D-10809, D-10811); a failing suite run from a wrong test case (D-10810); gate and script errors of releases (D-10813, D-10814, D-10816, D-10817). A departure of earlier records, not repaired: the TASK-303 and TASK-304 acceptances stated no accepted-limits count and no per-batch totals of revision 19. Recorded slip not repaired: each extractor's :5 names itself as its own model.

## The landing
D-10820 released push 3, a fast-forward of GitHub main from 3c993b1ecba998f4b3d4b99b743484f7edcccf5b to a59df9d06957d1ffbd0de976f5aa81975340f739 with no force, and the local main followed by fast-forward. CI of main at a59df9d0: aieos-checks 50199717649 and aieos-native 50199717700, success; "mismatches: 0" (p2t305/check_out_m305.txt). On main the task-gated steps report "no task", so the test counts are the branch run's.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t305/range305.diff sha256 122fc53a9ec8e688ecdcd999692459dd9874e9dc29a928ce72c87a94256e8c47
- t305/mut.py sha256 376304966d0f96984122b2e19876f9f67db3ae06e73c3e8e004702a7ab7c420a
- t305/mut_1.txt sha256 5b8d252a74788ce94ebe4b3e8ef31aa9e94a0b82d6d37da67175e4f95596fcfe
- t305/run_names.py sha256 ae31c0ccffa92349276242739b516e1320039fd1c8d1056205c877af8dcbd4d0
- t305/suite_a_out.txt sha256 61847c37ae7976a3e788e41d5448a249d313798736a87137ec05c937026e3cee
- t305/suite_b_out.txt sha256 4255dc645bf9645acff534b4cf88fb63206bf459928d12bf7bd0ad88f5166cc5
- p2t305/push_out_t305.txt sha256 7297c5492a9da3f36bdb31d0448b3bdb515f4307af9e84c2f946e7823b0fb124
- p2t305/wait_out_t305.txt sha256 8cb23fdae747097841c28a8b8214e2f789de343e798f67ab5a2a1ee0c58b82d7
- p2t305/fetch_out_t305_1.txt sha256 9af2c8aacc040abbb4b00bada7dd4db7922cc0c29d0ac2894ca400a183263aa3
- p2t305/check_out_t305.txt sha256 04f0c668294516b90e74d1de28a5ff8cf36cabd3f2ff41fdda09bfc39604afbb
- p2t305/review_out_raw_t305_t.txt sha256 3e3f7afba08d91b21810f075356f9f200bc7d53e66db2c21e7a6716e4c7ef30e
- p2t305/review_out_raw_t305_g.txt sha256 8c30b3f38920100e43ccdd5668883617b47d00213fca8ba908789c0623931ce9
- p2t305/lsr_before305.txt sha256 07480a019fb1121399bfd20e80ec3c1a331d8b9934deed77963d8105929473ab
- p2t305/diffs_d10820.txt sha256 29faf88868ca435d2a0363f5dda0eefcbd7282df84cbd1b306fe838035450b1b
- p2t305/push3_out305.txt sha256 c08f69ccfcdcbe7dd3d68399bb179a82a129383c213ed05b71683aabfffe7844
- p2t305/lsr_after305.txt sha256 3af3f4f7bf27d893bc9fe70245e886bed89565029e280f9910c4448079ae1713
- p2t305/ff3_out305.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p2t305/wait_out_m305.txt sha256 3c54631888c95a78d82e05f598bc5620a08a652d78d9963c0194ab7143e97158
- p2t305/fetch_out_m305.txt sha256 e05b457699d885ff6028e6faddc48533d1a5db482c5807784c7f6e95ee7964b7
- p2t305/check_out_m305.txt sha256 72ad0c7dac43564a0dfaaa3891a75d7492be8a187abfac13c433da14419ba650
- t305/rec/b5c_t305.txt sha256 fbc574521fdfcc5adf1a0439ac38b09472b9a95d0f018c66b7af2acc0b63ba0d
- t305/rec/hand_e305.txt sha256 427db3e4adc1237662f8412a8024c0241442446aca22a7ccabef79af5fe62ade
