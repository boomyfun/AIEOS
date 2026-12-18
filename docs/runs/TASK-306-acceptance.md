TASK-306 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), D-10832 (a fresh decider instance, definition revision 16), after the planning D-10801 and D-10807, the first contract D-10822 and its stop D-10823, the contract D-10824, push 1 D-10825, the preparation D-10826 and D-10827, the code commit D-10828 and D-10829, the push-2 kit D-10830, push 2 D-10831; landed by D-10833, read back by D-10834; records D-10834 and D-10835; not the owner's acceptance and not a governor result. Bound to the code commit 861a30814cd59beb779e5f40f8b0f6be4f105d95 of the branch task/TASK-306, on the contract commit 7a58426aba56e4c817bd232bdb3137f404923d38, and to the contract docs/tasks/TASK-306.yaml (base 44556ec9a8815c3ea2ce8c04f7f3b1cea078c801). Risk high; owner_kept_act false (OPS-002 reads 0 of 2 owner-kept paths); the decision agent accepts under A41 and A51. No human reviewed this change. The high profile (AC6): an other-model review and a separate decision-agent review of the pushed tip, read-only and bound to it before any fast-forward of main; the standing is advisory (A31). Accepted as built; DEF-0223 is closed as done; the points that remain are in the new item DEF-0241.

## The change
The second clean-up task of revision 21's planned items and the first of batch 23 (D-10823 (d)), on src/aieos_bootstrap/decision_replay.py and tests/unit/test_decision_replay.py, one commit with the trailer AIEOS-Task: TASK-306. When the engine gate (the present engine's gate or the historical gate) fails and no decision record was counted, the entry now prints one line "FAIL: " and the finding and exits 1; before, it exited 0 and printed nothing (DEF-0223). The block sits after the loop over the event logs and before the "no tracked file" note, so a tree with no event log is covered too. One docstring sentence and one LIMITS entry state it; two new tests check it. Size: src +6 -0, tests +20 -0 (6 changed lines outside tests, at most 12).

## The acceptance criteria
- AC1: met. The block runs only when total is 0; total is raised before any per-record branch, so with one or more decision records the exit code, the failed count and the per-record lines are those of the base. Output wording (review R1-1): stdout gains one line on every run, the new LIMITS entry; the contract names that sentence itself, so it is not another behaviour change; exit code and verdicts are unchanged. The no-event-log case is wider than DEF-0223's text, but the contract's THE CHANGE names it ("a tree with no event log too") and D-10824 approved it; it is an intended, fail-closed widening of what CI does, not a departure.
- AC2: met. Both new tests fail on the base module for the stated reason (exit code 0 where 1 is wanted; t306/base_new_tests.txt) and pass on the new one (t306/new_tests.txt). The four mutants m01a, m01b, m02a and m02b are each killed (t306/mut_1.txt; the output shows the return code only, and each mutant names one test: t306/mut.py, t306/run_names.py). test_no_decision_record_passes is unchanged (it lies outside the diff's hunks).
- AC3: met. No added line is longer than 120 characters or holds a CR, a tab or a non-ASCII character; no string constant is exactly valid, accepted or approved; only the two write_set paths change; OPS-003 and deterministic_rule report 0 findings.
- AC4: met by the worker's run in a clone at the contract base 44556ec (t306/suite_a_out.txt: unit 4490, integration 302, property 249, no module failing). The review briefs call the contract commit 7a58426 "the base" (reviews R1-15, R2-8); the base is 44556ec, and 7a58426 adds docs/tasks/TASK-306.yaml to it; wording of the briefs only, no action.
- AC5: met. CI of task/TASK-306 at the tip: aieos-checks 50213368136 and aieos-native 50213368117, success; rule steps 0 findings; OPS-002 0 of 2; INV-010 prints 21 decision records, 19 replayed and passed, 0 failed, 2 not replayed; GOV-003 base tests 5039 run, 0 failed; "mismatches: 0" (p2t306/check_out_t306.txt; the base tests line: p2t306/fetch_out_t306_1.txt).
- AC6: met. R1, an aieos-reviewer on Haiku 5.5 (agent a48423de9414cc50b), and R2, a fresh decision-agent instance on Opus 5.5 (agent a7d58423b766b1cc0); each record begins "EVALUATED" with the tip. Neither found wrong code.
- AC7: met by these records (the touch list and point (6) (e) below).

## Limits (accepted; each 'Blocks v0.1: no')
(1) The INV-010 step of .github/workflows/aieos-checks.yml says twice that with no decision record it passes: the step comment at :905 ("With no decision record it passes.") and the line at :172 ("with no decision record it passes as before"). Since TASK-306 that is false when the engine gate or the historical gate fails with no record: the step now exits 1 (review R1-11, R1-12). Blocks v0.1: no, the change fails closed and a changed workflow is its own decision under DM A66; not fixed here. Logged in DEF-0137.
(2) The historical test uses a stand-in for _historical_gate, so it shows the wiring from the gate's return value to the new line and not that the real historical gate returns findings on a log without records (reviews R1-6, R2-4). Blocks v0.1: no, the test states that it uses a stand-in; not fixed here because D-10832 ruled no push 2b (option 2: a full cycle for test strength).
(3) The new line is printed once per run, not once per log (the LIMITS entry says so). Blocks v0.1: no; not fixed here because the new block is outside the loop by design.

## The reviews and their points (D-10832; no push 2b)
Both reviews found that with one or more records nothing changes, and that the tests fail on the base for the stated reason. Points left, none a way to pass what should fail, are in DEF-0241: (i) the no-event-log case is untested (a mutant adding "and files" to the condition survives); (ii) the contract's sentence that each record prints its own "FAIL <where>: <engine_gate>" line is wrong when every record is in a file that fails the form check or is a decision.acceptance without --governor-pin, where the gate's finding is printed nowhere although the exit code is 1; (iii) engine_gate is not passed through _safe in either FAIL line and the historical findings are joined without _cut, so the new line is not length-bounded (no route for a raw line break was found); (iv) the docstring says "the finding" where the historical gate joins several, and "one line" omits that it can follow other failures. Recorded only, no action: the extra LIMITS line on every run (AC1); the brief's base wording (AC4); the mutant output showing the return code only (evidence limit, weighed under AC2).

## Touch list and B5b
- DEF-0223 (the task's item): closed as done.
- DEF-0241 (new): opened at the next free number; the rule 19 B5c search before it is t306/rec/b5c_t306.txt, pinned below, ruled in DEF-0241.
- DEF-0137: still open; a Log line records the second comment (:172) and that the INV-010 claim is also false since TASK-306; Status, Blocks and Resume-when unchanged.
- DEF-0238: still open; its Resume-when ("the next task contract whose write set holds any of the files named") was met by this contract, and none of its points was taken, because rule 15 allows one function per task and the contract names DEF-0223 only; a Log line says so, Resume-when unchanged.
- DEF-0121: still open and unplanned; a Log line cites DM A82 and D-10823: the owed change needs the owner's reversal of A82 first.
- DEF-0024: a Log line records the false positive of the owner's command guard (D-10827).
- DEF-0221, DEF-0035 and DEF-0213: open; their Resume-when are not met.
- Point (6) (e): the open items marked 'Blocks v0.1: yes' whose 'Scheduled in' reads none or not scheduled are a standing departure from (e), carried to the next planning decision; DEF-0194 is the only one of the thirteen (the hand check's whole output: t306/rec/hand_e306.txt, pinned below).

## Numbers
- Items opened 1 (DEF-0241); closed as done 1 (DEF-0223); dropped 0; accepted limits 3.
- Open 83 before the records commit and 83 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records chain).
- Owed cleanup (revisions 19 and 21; the values before are those of docs/runs/TASK-305-acceptance.md :34, the change is D-10832 C3): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 5 -> 4 (DEF-0223); batch 24 7; owed in all 51 -> 50. TASK-306 is the fourth accepted task of batch 25.

## Departures
Process slips of this session during TASK-306, each ruled where it arose: a text line before a call refused by the owner's text guard, the call resent alone, in D-10831's chain (D-10832 slip a); a hash call that also held a read of the guard hook file, output discarded (slip b); the MAIN lines of D-10831 (10) waived and replaced by pins of the push-2 outputs in the checkpoint (slip c); the reviewers' prompts checked by the decider's own Grep of each transcript's line 1 (slip d); both reviewers launched in the background, not the foreground, as at D-10818 (slip e); the :5 comment of each extractor names the file as its own model (slip f, not repaired). Earlier slips of the task: the decision agent planned DEF-0121 without reading DM A82 (D-10801, D-10807, D-10822), so TASK-306 was first written for DEF-0121 and stopped before any commit (D-10823); scratch drafts written before their decision (D-10822 (b) 1, D-10824 (b) 2); prints pointed to in the transcript instead of carried (D-10822 (b) 2); grouped read-only calls (D-10824 (b) 1); a text line before a call, and a stop bundled with another item (D-10826); the owner's command guard misread a command the decision agent wrote, taking "python" after a ";" inside a quoted string for a run, a false positive (D-10827); a Grep and a Read before the Edits not named, and a pin file listing one file twice (D-10828 (2)); a gate of the decision agent that counted 11 lines where pins306.txt has 12 (D-10829). Later: the records request first sent without its drafts (D-10834); the B5c hit count reported as 59 where the saved output holds 61 lines (D-10835).

## The landing
D-10833 released push 3, a fast-forward of GitHub main from 7a58426aba56e4c817bd232bdb3137f404923d38 to 861a30814cd59beb779e5f40f8b0f6be4f105d95 with no force, and the local main followed by fast-forward. CI of main at 861a3081: aieos-checks 50216202137 and aieos-native 50216202182, success; "mismatches: 0" (p2t306/check_out_m306.txt). On main the task-gated steps report "no task", so the test counts are the branch run's. D-10834 read the landing back as clean (the push and ls-remote outputs, the local fast-forward, both runs completed with success, "mismatches: 0").

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t306/range306.diff sha256 cc9a37c9e12820ab3d6fd14b32df0d4e000d77ae68bcac35313fb160bce97e0e
- t306/mut.py sha256 4e56aff0de63a8dfeb9389ea5509a2088675ae13df23a23a36ce4af06469f370
- t306/mut_1.txt sha256 32b26b98bd6a68478a71250ee4d6d68b5a0bbe30e09611e2bfc87080f2c8fd36
- t306/run_names.py sha256 ae31c0ccffa92349276242739b516e1320039fd1c8d1056205c877af8dcbd4d0
- t306/suite_a_out.txt sha256 9a8591722582b6309d348b316ef78f8c0bba0d9b8a4c273f42d6852170d0fdce
- t306/base_new_tests.txt sha256 647171006265370bb739c991bdf8fbbb32e211f1591ada661c8a3149da6d6339
- t306/new_tests.txt sha256 6db5414056f12ab722eda33f0dbe6e60d33e9778d8f882a7dfcf8ecfb9e4c93b
- p2t306/push_out_t306.txt sha256 79f2150a6f62c28ca9a1d9391514f3599a46b71baa90856d4b7b576f64b150b8
- p2t306/wait_out_t306.txt sha256 1845901702014a161adca59edbd7effca7d038549e2f8f23a87c24664502d270
- p2t306/fetch_out_t306_1.txt sha256 67a5daa9ea1a4a19e336a7611e3f4640c13742d4d7b8f34980b199cfa2adaf25
- p2t306/check_out_t306.txt sha256 9982e6d103a17eb8b3c99353526cc5d8c5fa7b83ccd43a7d471be04c14e80240
- p2t306/review_out_raw_t306_t.txt sha256 fe49ac62ebca3744522be0af4f2bce4b9b7058a2d226924c7bcecaa38fb0d5c4
- p2t306/review_out_raw_t306_g.txt sha256 18ed28b3537de750fe3348fc8d8e7a59ec940306017b7dbe788d8729c6a39dc5
- p2t306/lsr_before306.txt sha256 eaf3c0b769357c5ae874733a3ed192c043f8e64c39ed9a527b338ca882b7027c
- p2t306/diffs_d10833.txt sha256 bf151ae99157028aa4f58ee35b80e8d7dc9b8685abe013dcc6e30af8d939cb15
- p2t306/push3_out306.txt sha256 2dab37e1844ee8449f279807a965fa2ed296bd252655f8014784f6dd1f34ad6e
- p2t306/lsr_after306.txt sha256 785df5d5d751cc0e20cc00fb0d0ffffa9de21b1d67ccdd5450b6ecc2b9da536c
- p2t306/ff3_out306.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p2t306/wait_out_m306.txt sha256 3c54631888c95a78d82e05f598bc5620a08a652d78d9963c0194ab7143e97158
- p2t306/fetch_out_m306.txt sha256 589e3e4fb84a8e4e6bb951571accca0e2a6bdebb847c8ed7b344c611076f84e9
- p2t306/check_out_m306.txt sha256 61a2046e30248aaccbf8338746ded9d5af6d7e4a2ee30e1bdd84e58a154f0c5b
- t306/rec/b5c_t306.txt sha256 a47cd8209bb95659eec39a14f65e2ab8a268c9620f4d92f7ff7690000fb6f02a
- t306/rec/hand_e306.txt sha256 427db3e4adc1237662f8412a8024c0241442446aca22a7ccabef79af5fe62ade
