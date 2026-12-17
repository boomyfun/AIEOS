TASK-304 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), D-10795 (a fresh decider instance, definition revision 16), after the planning D-10783, the contract D-10784, push 1 D-10785 and D-10786, the preparation D-10788, the code commit D-10791, the push-2 kit D-10792, push 2 D-10793, the read-back D-10794; landed by D-10796; records D-10800; not the owner's acceptance and not a governor result. Bound to the code commit 07b01182427951f25f2f1c68a3f74927e331c198 of the branch task/TASK-304, on the contract commit 5f922008d09847b1f7046779f25c1ef251fb70bb, and to the contract docs/tasks/TASK-304.yaml (base 4ed2c9206e5b52949bf5ee015c1833dc03e5459f). Risk high; owner_kept_act false (the decision agent accepts). No human reviewed this change. The high profile (AC7): an other-model review and a separate decision-agent review of the pushed tip, read-only and bound to it before any fast-forward of main; the standing is advisory (A31). Accepted as built; DEF-0228 is closed as done; the gaps that remain are DEF-0239.

## The change
A clean-up task of the series (tests and true finding texts) on src/aieos_bootstrap/evaluation.py and tests/unit/test_evaluation.py, one commit with the trailer AIEOS-Task: TASK-304. A finding of _belongs raised in _task_commits now names the commit; a finding prefixed with a commit holds "git:" once; the module text names the refusal of a one-paragraph message that names the task; the tests assert whole findings and the texts of failing reads. No outcome, reason or refusal changes. Size: src +11 -6, tests +33 -0 (17 changed lines outside tests, at most 30).

## The acceptance criteria
- AC1: met. (i) exact assertIn of the whole finding in the two tests below the ended commit; (ii) no test added: mutant m05 makes the exact assertIn of test_a_failing_read_between_is_refused fail; (iii) test_each_failing_read_names_its_read; (iv) _task_commits wraps _belongs and names the commit; (v) the module text; (vi) the slice of "git: " at both sites.
- AC2: met. Only the finding texts of _belongs as raised by _task_commits and _check_walk_end change (both reviews).
- AC3: met. m01 to m11 each killed (t304/mut_1.txt).
- AC4: met. No added line holds a CR, a tab or a non-ASCII character.
- AC5: met by the worker's run in a clone of the base with the two files (t304/suite_a_out.txt: unit 4485, integration 302, property 249, no module failing).
- AC6: met. CI of task/TASK-304 at the tip: aieos-checks 50174857875 and aieos-native 50174857814, success; rule steps 0 findings; OPS-002 0 of 2 owner-kept; GOV-003 base tests 5035 run, 0 failed; "mismatches: 0" (p2t304/check_out_t304.txt; the base tests line: p2t304/fetch_out_t304_1.txt).
- AC7: met. R1, an aieos-reviewer on Haiku 5.5 (agent af6774bf7f4ca85e6), and R2, a fresh decision-agent instance on Opus 5.5 (agent a57c04b9c6c5860e5); each record begins "EVALUATED" with the tip.
- AC8: met by these records.

## Limits (the contract's KNOWN LIMITS)
(1) A finding of _belongs raised in _task_commits names the commit, not the contract base. (2) Findings that evaluation_sources passes on from _task_commits change in text too; with it, evaluation_sources cuts its detail at 200 characters, so less of a long trailer finding now survives (DEF-0239 (2)). (3) DEF-0228 (ii) adds no test; m05 shows the strength. (4) The texts are tested over a stand-in reader only.

## The reviews and their points (D-10794; no push 2b)
One added test line has 121 characters; AC4 states no length limit and the contract has no KNOWN LIMIT clause for it. The new test's docstring says failing reads "of the task's commits and of their paths", while the object reads of the mode check are not asserted: a gap in the docstring's reach (DEF-0239 (1)). Two test docstrings do not mention the new exact asserts (DEF-0239 (3)). A finding can still hold "git:" from the commit's data; no action. The kill attribution of the mutants rests on the reviewers' reading: no unmutated control run and no blob hashes, and the draft clone's HEAD later moved to its scratch commit (D-10788 (Z2)). The out-of-form case asserts a prefix only; it kills m11.

## Touch list and B5b
- DEF-0228 (the task's item): closed as done.
- DEF-0055 (touch and B5b): still open; TASK-304 met its "Resume when", and its points P4, P6, P8, P9 and the carried limits are unchanged.
- DEF-0071 (touch): still open; J4, J6, H5 and the limits are unchanged.
- DEF-0030, DEF-0115, DEF-0117, DEF-0137, DEF-0156, DEF-0190 (touch): still open, not done: none of their points is a text or test of TASK-304.
- DEF-0213 (touch): still open, 'Blocks v0.1: yes' unchanged; TASK-304 changed no behaviour of recovery.

## Numbers
- Items opened 1 (DEF-0239); closed as done 1 (DEF-0228); dropped 0.
- Open 83 before this commit and 83 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records chain, D-10800).
- Owed cleanup (D-10755 (d)): batch 22 5; batch 23 6 -> 5 (DEF-0228); batch 24 7; owed in all 53 -> 52. DEF-0239 was opened after 81d4b394088b and counts toward no rise owed now. TASK-304 is the second task after batch 24.

## Departures
Process slips of this session during TASK-304, each ruled where it arose: calls grouped in one message against "one call per message" (D-10783, D-10786, D-10787, D-10789, D-10790, D-10797, D-10798); a fill script described in prose (D-10784); a Read of D-10770 inside the push-2 chain before its step (1), and the reviewer calls run in the background with R2 launched while R1 ran (D-10794). Wording and count errors of decision-agent releases, each ruled: the (N0) count form (D-10782), the check_main lines and occurrences (D-10798), the (A9) pattern count (D-10799). Recorded slip not repaired: each extractor's :5 names itself as its own model.

## The landing
D-10796 released push 3, a fast-forward of GitHub main from 5f922008d09847b1f7046779f25c1ef251fb70bb to 07b01182427951f25f2f1c68a3f74927e331c198 with no force, after three process stops before the push (D-10797, D-10798, D-10799), and the local main followed by fast-forward. CI of main at 07b01182: aieos-checks 50178923531 and aieos-native 50178923487, success; "mismatches: 0" (p2t304/check_out_m304.txt). On main the task-gated steps report "no task", so the test counts are the branch run's.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t304/range304.diff sha256 d28598583a53c21bf9b0645970819d680d033d24a6b0d099982bcb93449281ca
- t304/mut.py sha256 59f51e3fcaa89a0c3d5953b838c7f71b4d259057f538f649b349cc9fce185f6f
- t304/mut_1.txt sha256 2071544fbb80a8bd28f7a6e49609bc8ca1673ef8395eb1b6f2f09416d5a8f6b7
- t304/suite_a_out.txt sha256 166ef0ada2080a5f780309656ab3edf4d4569ba8fafa3e568d1d8fd2419c09ef
- p2t304/push_out_t304.txt sha256 62d1df9f9d1e77bc7727995386f65ba916345246e33c5fecf6d17d8613651dc9
- p2t304/wait_out_t304.txt sha256 a2a2e4ec2af4d2ca37f444678256dce0a9582521bcd2797d2f734c2b2312e2fc
- p2t304/fetch_out_t304_1.txt sha256 5773c877873854111fa7b0c4e171a86c8abd3069172eb48d96ade6cd08a89d67
- p2t304/check_out_t304.txt sha256 5318e7213a472af4e4b7339f2b1a60231a64a5c139ed9d397ffd85d3d9a7ac13
- p2t304/review_out_raw_t304_t.txt sha256 2c53304b9919cab3b22a45f9acd3d67cfb760e970521d59e5570497c89dd1982
- p2t304/review_out_raw_t304_g.txt sha256 de913c7933c29e4e5ca038666a19e150f1010c50edbbd286de318c571010c7d2
- p2t304/diffs_d10796.txt sha256 1674087d778649ef93a25c034d5040826abeeb6acda3d1b6b019f79423b9d9bc
- p2t304/push3_out304.txt sha256 5c268087ee0020fd85fba0684d199925d1f9a54729ebf5265bf1ba992233b164
- p2t304/lsr_after304.txt sha256 8f57bccca6395a3e2ba9bfb339dd43fe38221c000d10a6df7422cf2fb68164b1
- p2t304/ff3_out304.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p2t304/wait_out_m304.txt sha256 328a7e85a6b8bde6f3f1c0a72f09327f21b704b69b3a775cf39caf530c692ae5
- p2t304/fetch_out_m304.txt sha256 0f3d3bee6f3ede62a43acd7a40ddf0a93fe8b15c9979881b26ea009bcaa16f3f
- p2t304/check_out_m304.txt sha256 a30a57e4218901e322d778cc8cb893bb8d068e1087e91980f5975be0758ad3c4
- p2t304/b5c_t304.txt sha256 faf5c8d3794493e104565ca7ad4080221b6e77a7fd92bf102412075a8c6f5d35
- s304/scope22.md sha256 d444ec6f0167f1102328e99c88821fa8b87fe48dd35b234d5ce0d08e94df0abd
