# TASK-365: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11791. Not the owner's acceptance. Effect: advisory. Bound to the commit ae6ce1a46b8924d490e3468e798457f2b28fd695 on the branch task/TASK-365 (one commit on main 1a8f0468f07cba93bc5563cfea4242b5fdf0dfb5) and to the contract docs/tasks/TASK-365.yaml (base_commit 19534dd682430eb6a8fc4d401d40be7b0f4ac177). Risk high (src/**, tests/**); owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; R2 is by the decision agent's own model and is not independent.

## What the task did
The evaluation policy may now hold one further optional key, levels: each of the four risk classes once, in order, "L1", or L2 with a change request and metrics. evaluation_derive.level_version names every class's level when one is at L2; evaluation_sources.py and eval_inputs.py pass the key on only when the policy holds it. The policy file is unchanged and holds no such key, so gov-AIEOS stays at L1. Nothing supplies the statuses P-CRED or CI_CLASS_VERIFIED, so auto-accept is reachable in no run of the product.

## What the runner showed
Task branch: aieos-checks run 52172733872 and aieos-native run 52172733870, success; the read by script ended "mismatches: 0" (71 of 71). G0 named TASK-365; no changed path under .github/.

## Slips and stops of this task
- D-11787: five kinds of slip (shell greps in free calls, one with "2>/dev/null"; an added echo on the compaction check; a script made and tried in one call; a compaction reading described with the wrong number).
- D-11788 (5): shell greps and a joined call; a shell grep with "|" and "(" that free_calls.py did not mark.
- D-11790: the push chain paused after its records write, for R1's findings; the doubt was settled and no stop followed. The text guard timed out on six calls from the W1b of D-11787 to the dry run of D-11789, two of them records writes; each call went on without that check and ran as written (D-11788 (6), D-11790 (9), D-11791 (6)).
- The reply before D-11790 ended a turn without the owner paragraphs then due.
- No other stop in the chains of this task.

## The criteria
- AC1: met. For TASK-361, TASK-333 and TASK-332 on the repository's own policy file at 1a8f0468, the loader's answer, the values and the governor's inputs are byte-equal at base and at the commit; the level text stays "L1:v5"; the replay on a scratch commit with the same src tree, and the runner's replay on the evaluated commit, each give 33 decision records, 30 passed, 0 failed, 3 not replayed.
- AC2: met. governor.py, autonomy.py and the pin are not in the diff.
- AC3: met. Tests in test_evaluation_policy.py; blank and comment lines inside the block are accepted, as for every key, and no refused text is read as a level (D-11790 (4)).
- AC4: met. Tests in test_evaluation_derive.py; the test of a change request that reads like a level fails on a trial copy without the mend and passes on the commit.
- AC5: met. test_evaluation_sources.py goes from a policy text to governor.evaluate: NEEDS_REVIEW without a status, row 4 with the status that the test gives; no failing run of this test was made.
- AC6: met. auto_accept is read where it was read.
- AC7: met. The suite, one module per run, passes in a clone; the commit kit refused CR, tab and non-ASCII bytes in added lines, and the push check found 0 secret or address patterns; bandit and pyflakes exit 0; the branch CI succeeded and names TASK-365.
- AC8: met. Two reviews below; each brief asks the question of D-11784 (3); tests run and skipped are in Evidence.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a0c0bb4acf4c0175c, claude-haiku-5-5. (R2) decision_agent_review, agent-af0e13ed766ecc1bd, claude-opus-5-6. Each names the commit. Neither ran code. R2 is of the acceptor's lineage.

## One state for each finding
(lines are of the file at the evaluated commit)
- evaluation_policy.py:46: the docstring says a repeated risk gives reason "duplicate"; under levels it gives "value" (R2 U1). Refused either way. DEF-0132 Log; mended in T10b.
- evaluation_policy.py:14-15: the docstring writes a scalar for change_request and metrics; a quoted text holding a comma or a brace is refused (R2 U2). DEF-0132 Log; T10b.
- evaluation_policy.py:11 and :34, eval_inputs.py:22-23: "six keys" and "twelve keys", qualified by the text that follows (R1 F5, R2 W6). DEF-0132 Log; T10b.
- test_evaluation_sources.py:1715-1717: the docstring does not say that applicable_articles is emptied too (R1 F6, R2 W11). DEF-0132 Log; T10b.
- eval_inputs.py:278-279: only "levels is a dict" is checked; a short dict is judged per class and fails closed (R1 F1, R2 W7). Limit L-A below.
- evaluation_derive.py:91-98: two settings of different policy versions can give one level text; the record holds policy_version apart (R1 F2, R2 W4). Limit L-B.
- evaluation_derive.py:88-93: metrics is not in the level text (R1 F3, R2 W5). Limit L-C.
- evaluation_policy.py:277: blank and comment lines inside the block are accepted (R1 F4). Ruled: not a breach of AC3 (D-11790 (4)). No action.
- eval_inputs.py:172-173: the detail text of one refusal changed (R1 F7). Known effect: the two base tests below.
- eval_inputs.py:64-71, evaluation_derive.py:14-16, evaluation_policy.py:326 and :369 (R2 W1, W3, W7): wording. Clean-up task.
- A quoted blank change request reads as L2 (R2 W2): the contract's limit (1), form only.
- governor.py:13-15 (R2 W8): still true of what runs; the contract's limit (3).
- The contract's LOOSENS line names the reader only; eval_inputs also accepts a thirteenth source (R2 W9): recorded here.
- Test gaps (R1 F9, R2 W10): a change request that is not a text scalar; a blank and a comment line inside levels; a commented-out class line; ":" in a change request; a quoted change request; four L1 with both statuses given. Tests of T10b (D-11789 (3), D-11790 (8)).
- R1 F8 (the contract's limits state none of F1, F2, F4): none is a loosening, an escape or a wrong pass (D-11790 (7)).

Classes (D-11791): U for the first four lines above; W for all others, R1's own class B for F1, F2 and F4 included; no B.

## Known limits, in full
- The contract's (1) to (3).
- Nothing supplies the status, so no task can be auto-accepted.
- L-A, L-B, L-C below.
- aieos evaluate would refuse this task's own contract: its intent file is DEF-0132, whose path gives "intent: no_row" in the loader (D-11788 (4)).

## Accepted limits (each "Blocks v0.1: no")
- L-A: eval_inputs does not repeat the reader's four-class form. Blocks v0.1: no: both paths that call it (evaluate_command.py:361-368, decision_replay.py:901-911) pass on what the loader read, and any other dict is judged per class and fails closed.
- L-B: the level text alone can be equal for two pairs of change request and policy version. Blocks v0.1: no: the decision record holds policy_version apart.
- L-C: metrics is not named in the level text. Blocks v0.1: no: AC4 asks for the level and the change request; a replay reads the policy text at the record's policy_ref (decision_replay.py:901).
Count of accepted limits of this task: 3.

## The base test failures
2: test_eval_inputs.AC1TheModule.test_every_argument_check_names_its_exact_detail and test_eval_inputs.AC2TheGaps.test_a_missing_key_and_an_extra_key_are_arguments. Both expect the old detail text of one refusal, which this commit changes to name the optional key.

## Size
Numstat by git's patience count, added and removed: 9 3 eval_inputs.py; 25 4 evaluation_derive.py; 42 5 evaluation_policy.py; 9 3 evaluation_sources.py; 21 2 test_eval_inputs.py; 26 0 test_evaluation_derive.py; 34 0 test_evaluation_policy.py; 55 0 test_evaluation_sources.py. Outside tests 4 files, 100 changed lines (limit 130 by D-11786).

## Evidence
src/aieos_bootstrap/eval_inputs.py: SHA-256 1170b98dd87981b4654495ed20f4b2945ce00efe165cd924ca9c4d74c34a0df8, 22804 bytes, 363 lines
src/aieos_bootstrap/evaluation_derive.py: SHA-256 8face7d71dc4b001e987985566e8206cec3f9da2c0bb5c0e4ab739d20b847680, 8568 bytes, 158 lines
src/aieos_bootstrap/evaluation_policy.py: SHA-256 b1e04738055e48e6ed8dcfac93b74c9ca2551993445f388608fe4734523b5289, 30307 bytes, 512 lines
src/aieos_bootstrap/evaluation_sources.py: SHA-256 c91fbaafbca4f851554c571b2ca04003406c8cea0e6b8e5a92eb83a0d872451d, 27147 bytes, 501 lines
tests/unit/test_eval_inputs.py: SHA-256 84a748bf5a7983554df181503ae0ff51cc7a179312cf4cf2994a3e8da0e10004, 50751 bytes, 829 lines
tests/unit/test_evaluation_derive.py: SHA-256 db58a49f2c8fcd349c8443e5575074d7d16cb2374c9eced70da52cb15c3265f4, 16229 bytes, 331 lines
tests/unit/test_evaluation_policy.py: SHA-256 5f85a0e2f0162470beaaf54c03f9aaa6cddcc97eaaebbd8dd434c3b06f715791, 39759 bytes, 671 lines
tests/unit/test_evaluation_sources.py: SHA-256 ceeef1e5df3b615e81cac6784a16a260eddc724bbd567240d3e7cb9ed6d6e46d, 109414 bytes, 1770 lines
Commit scan (the push check): 221 added lines, the message and the names: 0 hits.
Rule and lint runs: deterministic_rule: files 375, changed paths 8, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 1, paths 8, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD ae6ce1a46b8924d490e3468e798457f2b28fd695
GROUP unit: modules 144, tests 4935, modules not exit 0: 0
GROUP integration: modules 56, tests 334, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect named TASK-365; scope commits 1, paths 8, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 8 of 8, lists equal with 44 entries; OPS-002 0 of 8; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 8, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 33 decision records, 30 replayed and passed, failed 0, 3 not replayed; tests run and skipped: unit_test 4935 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped; GOV-003 base tests 5514 run, 2 failed (above).

## The measurement (section 8 of the sheet)
TASK-365 is the third task accepted under version 3 of the rules; the comparison comes with the records request.

## Open items
- DEF-0132: open, taken in part (the reader of levels and their way to the governor); not done: the status supplier and the raise of any class. It blocks v0.1; ruled after the supplier plan (D-11785 (6)).
- DEF-0100, DEF-0162, DEF-0168, DEF-0242: still open, not related: none of their open points is the levels of the evaluation policy.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 3 (L-A, L-B, L-C). TASK-365 is the second accepted task of batch 35, whose running total of limits is 5.

## The landing
By D-11792: one push of the commit to main, from 1a8f0468f07cba93bc5563cfea4242b5fdf0dfb5 to ae6ce1a46b8924d490e3468e798457f2b28fd695, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52176447711 and aieos-native run 52176447714, completed, success; the read by script ended "mismatches: 0" (79 of 79 checks), five replay test lines end "ok", and the pinned Resume Check line holds RC-11 PASS. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. Tests run and skipped: unit_test 4935 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped. G0 names no task there, the base tests step says "no task", SEC-001 and SEC-002 count 0 and the rule steps report 0 findings.
With the records of this task: open items 73; items that block v0.1: 2 (DEF-0132, DEF-0194).
