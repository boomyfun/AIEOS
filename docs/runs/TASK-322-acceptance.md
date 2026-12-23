TASK-322 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-22, recorded 2026-12-22). Decided by: decision agent (A41, A51), D-11247 (a fresh decider instance on claude-opus-5-6, definition revision 16), after the contract (D-11228 to D-11234), the code stage (D-11237 to D-11243), the read-back and push 1b (D-11244, D-11245), push 2 and its two reviews (D-11246); landed at D-11248; these records D-11249. Not the owner's acceptance and not a governor result. Bound to the two commits of the branch task/TASK-322 on main at 20958147a1f8fd5fba252ea708d990eb8a4c69b5 (the records commit of master plan revision 23; the contract commit is 719f61ebde5af2ed571a0eb4ae11fa57b03a0cbf, the contract's base_commit 370eba1ee9cd99df8e5096828f5477c84dd86b82): the workflow commit f357941e7ae87d19ff71ac503e205336c8aa4bb0 and the test commit ed13216b9f556005939991d303ab774ef6e72f41, the accepted tip; and to the contract docs/tasks/TASK-322.yaml (sha256 4a6f553f84f0aa6f0cbbf5a6f2021faa9ee196e39dfafa061fb93468c644dcf6). Risk high; owner_kept_act false (OPS-002 reads 0 of 2 owner-kept paths); the decision agent accepts under A41 and A51. No human reviewed this change. The high profile (AC6): an other-model review (claude-haiku-5-5) and a separate decision-agent review (claude-opus-5-6, not independent in kind), read-only, both beginning with EVALUATED and the evaluated id. Accepted; DEF-0253 is closed as done; no item is opened.

## The change
.github/workflows/aieos-checks.yml: AIEOS_PINNED_RESUME_CHECK_PREVIOUS is emptied and two comment lines of its block say so (three lines replaced, a DM A66 change, D-11241 and D-11242). tests/integration/test_ci_resume_pin_logic.py: ENV_PREVIOUS_LINE and two docstrings follow. The conformance base run now accepts no older Resume Check file and the INV-010 replay step takes one accepted engine pin. The change tightens a check and loosens none.

## The acceptance criteria (D-11247 (5))
- AC1 (the design): three workflow lines (:330 to :332) replaced as W1 and W2 say; in the test file only ENV_PREVIOUS_LINE and the two named docstrings change (diff322.txt, read whole).
- AC2 (the tests fail where they should): V0 (the final test file on the base workflow) gives 19 run and the two failures of the BASE TESTS line; mutant M1 (old value restored) is killed by test_the_previous_value_line_and_the_two_pins and also by test_the_env_line_and_its_comment; M0 fails no test (p8t322/v0_d11243.txt, m1_d11243.txt, m0_d11243.txt).
- AC3 (scope and bytes): numstat 3 3 and 6 6; no byte outside printable ASCII in the added lines; no test removed or added.
- AC4 (the whole suite): unit 4590, integration 312, property 249, no failing module (p8t322/suite_k322_out.txt; the clone stood at the workflow commit with the final test file); CI ran the same counts at the tip.
- AC5 (CI of the task branch): aieos-checks run 50949422072 and aieos-native run 50949422175, both success, 'mismatches: 0' (p2t322/ci_b322.txt): rule steps 0 findings; OPS-002 0 of 2 owner-kept; the GOV-003 base tests step fails exactly the two named tests; the conformance base run passes with the base's Resume Check file equal to the pinned version; the INV-010 step prints "1 accepted engine pin(s)", 19 passed, 0 failed.
- AC6 (reviews): R1 (agent a2b080c39c0a384fd, claude-haiku-5-5) and R2 (agent a3a2e4cc5023b8edf, claude-opus-5-6) of the session's subagents folder; findings and classes below; no class B.
- AC7 (closing and limits): the Log line of DEF-0253, the states and limits below.

## Findings and their classes (D-11247 (3))
- No B finding and no U finding that needs a fix round.
- R1 item 1 (the words "as at TASK-296" in TASK-322.yaml :17): W; TASK-296.yaml :23 names the same two tests for the same reason, so the words point to that precedent.
- R2 W1 (TASK-322.yaml :18, KNOWN LIMIT (3), "its two assertions"): a U in the contract's text only; the right count is three uses of OLD_PIN in the test file (:117, :118, :260). The approved contract is not edited.
- R2 W2 (the clause at :252 is not checked by its own test): W; test_the_previous_value_line_and_the_two_pins checks it.
- R1 item 3 and R2 W3 (the history reads newest first): W.
- R2 W4 ("takes any non-empty value", workflow :329-:330): W; the entry behind the step refuses a value that is not 64 hex digits, so it fails closed (DEF-0253 :13).
- R2 W5 (the assertion at :117 checks only a constant): W; it is KNOWN LIMIT (3).
- R1 items 2, 4 and 5: outside the diff and older than it: W.

## The contract's KNOWN LIMITS (TASK-322.yaml :18), each with its Blocks line
- (1) the tests compare the workflow's text and a model of the rule; they do not run the workflow. Blocks v0.1: no (the branch and main CI ran the workflow and were read).
- (2) that nothing else in the workflow changed is checked by reading the exact diff, not by the tests. Blocks v0.1: no (the diff was read whole and its file hash bound).
- (3) OLD_PIN and its assertions stay, three uses, although no workflow line holds that value as the previous version. Blocks v0.1: no (test constants only).
- (4) with the previous value empty, a later task that upgrades resume_check.py must set it again in its own A66 step. Blocks v0.1: no (the recorded pattern of TASK-294 and TASK-320).

## States of the rule 23 list and of the B5B list (TASK-322.yaml :11, :12)
- DEF-0253: done (AC1 to AC7).
- Still open, not taken, each for the reason the contract gives; no Log line: DEF-0024 (3), DEF-0030 (4) and (3), DEF-0031 (2) and (4), DEF-0035 (3), DEF-0101 (4), DEF-0115 (3), DEF-0121 (2), DEF-0137 (4), DEF-0139 (5), DEF-0148 (3), DEF-0152 (4), DEF-0155 (3), DEF-0162 (3), DEF-0168 (3), DEF-0211 (5), DEF-0213 (3).
- B5B: DEF-0253 done; DEF-0035 still open (its line states the step's two pins as a fact of the step, not this item's condition); DEF-0213 still open (a citation of TASK-296's files as history).

## Numbers
Items opened 0; closed as done 1 (DEF-0253); accepted limits 4 (the KNOWN LIMITS). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 82 and 81. Of them with 'Blocks v0.1: yes': 13 and 13.
Running totals (master plan section 6 point (6) (c), revisions 19, 21, 22 and 23; the values before are those of docs/runs/TASK-320-acceptance.md :95, unchanged by TASK-321, and batch 27's rise as count_batches.py printed it, D-11226): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 1; batch 24 5; batch 25 0; batch 26 20 (4 of 24 closed); these make 65 and are unchanged. Batch 27 25 -> 24 (DEF-0253, 1 of 25 closed). Owed in all 90 -> 89. TASK-322 is the first clean-up task of revision 23 and the first task of batch 28; one product task may now be accepted before the next clean-up task, while a planned item remains. The batch count at main is read after the records commit by count_batches.py.

## The landing
Push 2 (D-11246): the branch task/TASK-322, a new branch, no force. Push 3 (D-11248): a fast-forward of GitHub main from 20958147a1f8fd5fba252ea708d990eb8a4c69b5 to ed13216b9f556005939991d303ab774ef6e72f41 (two commits, no merge, no force; p3t322/push3_out322.txt, p3t322/lsr_after_p3.txt); the local main followed by a fast-forward (p3t322/ff3_out322.txt). CI of main at ed13216b9f556005939991d303ab774ef6e72f41: aieos-checks run 50952585541 and aieos-native run 50952585608, both success, 'mismatches: 0', 59 lines (p3t322/check_out_m322.txt). The branch task/TASK-322 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p1b322/pin_main1b.txt sha256 9f04b2ccde07dc5b195df273eb13224d3bceb446d3370da13e415106911da098
- p2t322/pin_tip322.txt sha256 a73f030afce301f48bb7f88facfda2adae9e7c536de43349a46d04920628ebfe
- p2t322/diff322.txt sha256 05d52e2b09b6a1d491df244b9d2d716d3659ff4ef32960d4392e3102ae60e5cf
- p2t322/prepush322_out.txt sha256 0cc2c58ad4c4afa26887fd691350fb7093dbf7d63684a117aab036fa16bfb2c0
- p2t322/push_out322.txt sha256 458d080eb25ea1b7546d773c6dc66442bad330845d5f95752f2b1b638828531f
- p2t322/lsr_after322.txt sha256 1c3ab3e3892d14140fb94cb75130dbfcc0593f702fb0d1803b6d9d66f8c2c61a
- p2t322/fetch_b322.txt sha256 29b3436ffa298582efa75e200f41eaa053145e649cfad6a043ce1ac3248410c4
- p2t322/ci_b322.txt sha256 5c88b2bf696075e24bd63ad07c2162ab97a9d05e428fcdf6e2d4c6f47a249da1
- p3t322/prepush_p3_out.txt sha256 0cc2c58ad4c4afa26887fd691350fb7093dbf7d63684a117aab036fa16bfb2c0
- p3t322/push3_out322.txt sha256 5d6f28cc3fb770cfab7632d83d006684e3bfe10b90fd4ea052c6cf667c6b5476
- p3t322/lsr_after_p3.txt sha256 ce872d2497f416f6d96d2ae172ef991f0b7e2858ade3a76965305e06d046b8de
- p3t322/ff3_out322.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3t322/fetch_out_m322.txt sha256 aafdae93ede4fb03d4d25c51158d22ca06f981a3aec091d469741b519ae1a32d
- p3t322/check_out_m322.txt sha256 2033b1e1589d3cee43642a58098c12bf4c23796f518f5ee1493237e39e110cde
- p8t322/m0_d11243.txt sha256 8ee4f5c65b5906271d83b7dd00f05a3f62a192a1861797d9969c0c98ed28e6af
- p8t322/m1_d11243.txt sha256 ea8a8207765fb17ff484c71185aa474fc20e807b2622610fb5131e70f7d8a80f
- p8t322/v0_d11243.txt sha256 f9b4d4da24be34dbcad90c274cb7eafa26de08f0a377701120cee75e3c183be1
- p8t322/suite_k322_out.txt sha256 dee4f45840466ad1af440c95c9106c015d08123d894db65e799f15a10ab8f7dc

## Late review (DEF-0262), 2026-12-24, made after acceptance, standing for human_review
TASK-322: PASS at the accepted head ed13216b9f556005939991d303ab774ef6e72f41. Reviewer: a decision-agent instance, claude-opus-5-6 (subagent agent-a3c6761104f6538c1 of session a8e50aac), same lineage as the worker, not independent in kind. It took no part in the task's reviews or acceptance. No class B finding and no U finding. Ruled by D-11424 ruling (5), recorded under D-11425. Not checked by the review: hashes against bytes, any test or CI run.
Property coverage: the accepted-version rule and the INV-010 replay entry are covered by no property test; the entry is met by type only.
- Mismatch named, not a breach: the reviewed range holds three commits on five paths, the task two commits on two paths; the third is a records commit made on main before the task commits.
- W1: the contract's known limit (3) says "its two assertions"; this page counts three uses of OLD_PIN. Accepted limit, Blocks v0.1: no.
- W (all five tasks of that review): the contract's constitution list omits INV-005 and INV-006. Accepted limit, Blocks v0.1: no.
- Why they stay: each accepted limit above is wording or test strength, so no check, governor result, record or secret depends on it. None can be fixed inside the task, which was accepted and landed before this review.
