# TASK-366: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-28)

Decided by: decision agent (A41, A51), D-11804. Not the owner's acceptance. Effect: advisory. Bound to the commit daa37ddc266cdbbd978de75d4f3cf7807806ff06 on the branch task/TASK-366 (two commits on main 03080d56d9cf57cea85de17d4a3b5020538e00d1: 579b94522bd23486fae0413835c2c2c7651712f0 and its mend) and to the contract docs/tasks/TASK-366.yaml (base_commit 13f80a0e434ec60bbb28c2d66a57b79fd51bec65). Risk high (src/**, tests/**); owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; R2 is by the decision agent's own model and is not independent.

## What the task did
Where the evaluation policy holds levels, the command reads every named CI run again, the evaluation gives CI_CLASS_VERIFIED only from the answers of that run and names them in the decision (ci_read_in_run, covered by the decision's record id), and P-CRED comes only from the policy line p_cred. The repository's policy holds no levels and no p_cred line, so nothing changes for gov-AIEOS; no class is raised.

## What the runner showed
Task branch: aieos-checks run 52205031982 and aieos-native run 52205032018, success; the read by script ended "mismatches: 0" (84 of 84). G0 named TASK-366, commits 2, paths 11, failures 0; no changed path under .github/.

## Slips and stops of this task
- D-11799 (1): deletions of own scratch files without a release; a sed edit of a script; shell greps with "|"; a kit trial that shared a call; a reading after a compaction done late; a call that changed a script and ran it; three guard time-outs.
- D-11800 (2): two calls sent in one message where each had to go alone; a generator and its generated script run in one call; two guard time-outs not noted.
- D-11801 (7), (8): the command guard refused one useless here-document before it ran (nothing changed); a guard time-out; shell greps with "|"; script copies by cp and by redirect.
- D-11802 (5): an untrue sentence about guard time-outs; one git argument of the form commit:path; shell greps with "|".
- D-11803 (2): one untrue sentence about guard time-outs (the search looked for the wrong words); two time-outs.
- D-11804: between two released steps of the push chain of D-11803 (after its check, before its dry run) Claude ran three reading calls of the reviews' transcripts that the chain did not name; turn-final replies since D-11793 went to the owner without the owner paragraphs then due (sent in full after the D-11804 request); three more guard time-outs (transcript lines 648594, 648622, 648649); shell searches with "|" again in free calls (transcript lines 648635, 648716, 648752, 648765, 648772, 648932, 648933, 648955, 648962, 648981), after D-11801 (8) and D-11802 (5) had named the same; text beside a tool call at line 648688.
- D-11805: one line of the CI table written before the landing was wrong (an added file written as changed; the table function drops the letter); it was corrected by a checked command before the push; guard time-outs at transcript lines 649106, 649233, 649300 and 649329.
- The chain of D-11800 was held before its push: the first two reviews found three gaps; D-11801 ordered one mend. No other stop.

## The criteria
- AC1: met. evaluation.py _ci_verified. Tests of test_ci_verified.py hold the ways of getting no PASS: an answer not named or refused or of another run, a blocking record, a record the check lowers, a given status, an id that is not the digest, an id of another kind, a record only through extra_records, no external record. One mixed case has no test (L-A).
- AC2: met. evaluate_command.py :397-398 and :326; records.py; decision_replay.py. Tests: the command test (a covered run is read again and its id reaches evaluate_task), the re-fetch test, the replay tests.
- AC3: met. Tests in test_evaluation_policy.py, test_eval_inputs.py and test_evaluation_sources.py.
- AC4: met. The base's tests over the commit: 5527 run, 2 failed, both the argument messages that now name p_cred.
- AC5: met. The docstrings and tests that DEF-0132's Log of TASK-365 named are in.
- AC6: met. The suite, one module per run, passes in a clone; the commit kit and the push check found 0 secret or address patterns; bandit and pyflakes exit 0; the branch CI succeeded and names TASK-366.
- AC7: met: the limits are stated below.
- AC8: met. Two reviews below; each brief asks the question of D-11784 (3); tests run and skipped are in Evidence.

## Reviews of the evaluated commit
(R1) other_model_review, agent-aafc6efd7f0dc7ae3, claude-haiku-5-5 (all its 73 answers). (R2) decision_agent_review, agent-ace1f8c3146d5fb39, claude-opus-5-6. Each names the commit. Neither ran code. R2 is of the acceptor's lineage. The two reviews of 579b9452 (agent-ac23335e61c76385a, agent-a8678dbe4f42fb8f2) lapsed with the mend; their holding findings are closed by it (D-11801).

## One state for each finding
- No test notices "all" turned into "any" in _ci_verified (two external records, one lowered) (R2 1, its class B). The code is right. L-A; DEF-0194 Log: before any class is raised above L1.
- The status is judged on the facts of the named answers while the governor reads all answers, so the status can stand beside a record the governor reads as lowered (R1 1; the same as R1 10 of the first review). AC1 says so; a lowered record meets no gate (D-11801 (6)). No action.
- A decision made with levels but without the key replays as differing (R1 2). Intended, D-11797 (5); no policy ever held levels. No action.
- A changed list whose record id is recomputed passes the replay when the outcome does not change (R1 2 note, R2 answer (d)). L-B.
- The LOOSENS line says one status; P-CRED is a second (R2 6, R1 3). Stated here; WHAT CHANGES and AC3 name P-CRED.
- A rerun in the same state whose read answers differ is refused with reason "store" (R2 7). Stated with the limits of AC7 below.
- governor.py :13-14 and :699 still say that nothing supplies the statuses (R2 4, D-11799 (4)): outside the write set; DEF-0165 Log, for the next task that changes governor.py.
- decision_replay.py :99-102 does not name _record_id (R2 3); records.py :598-599 says "these four" (R2 5); evaluation.py :63-65 and :195-198 simplify (R1 4, 5); evaluate_command.py :41 and :70-73 (R2 10, R1 9); evaluation_policy.py "exactly the six keys" (R1 10): wording. DEF-0165 Log.
- Tests: the name test_row_4_needs_both_statuses shows less than it says (R2 2; test_governor.py holds each status alone); no test goes from the command to the status with a newly read answer (R2 8); only the status of the bound values is compared (R2 9); a test name, an unused name P_CRED, a space (R2 11, 12); test comment and pinned base behaviour (R1 6, 7); levels={} tests check the derivation's arguments, not the decision (R1 11): DEF-0165 Log, for the clean-up task.
- The renamed base test (R1 8): its body is unchanged; recorded.
- The contract's SIZE line gives the trial's counts (R2 13): the true counts are under Size.

- evaluation_policy.py writes the record of p_cred as <scalar>, while its line also refuses a quoted comma or brace (D-11799 (4)): it refuses, nothing is misread. DEF-0165 Log.

Left from the two reviews of 579b9452 (D-11801 (6)): a decision under levels without the key fails the replay (R1 2; intended, D-11797 (5)); the governor's stale sentence (R2 U5; DEF-0165 Log as above); the contract's limits do not name the refused rerun, which specification 7 section 3 states and which fails closed (R2 U6); the status on the named answers beside a lowered record (R1 10; above); the ids are kept sorted and without repeats, and a decision with the key and no levels passes the record check and then fails the replay (R1 8, 11; true, AC2 as written); a CI record given only through extra_records is judged with no event, so it is lowered, and a test holds it (R1 12 (d)).

Classes: R2 1 test strength (ruled, D-11803 (3)); R2 2 to 6 and R1 3 to 5 U; all others W; no B that holds. R1 classed its own findings 1 and 2 as B; they do not hold (D-11804 (2)): 1 is AC1 as written, and a lowered record meets no gate in the governor, so the status alone accepts nothing; 2 is the intended effect of D-11797 (5), and no policy ever held levels.

## Known limits, in full
- AC7: a program that calls evaluate_task directly passes its own values and ids; the replay does not show that the answers were read in that run; a CI run started again keeps its run id and an older job's result still counts; the reader reads one fixed repository (DEF-0271).
- A rerun over the same state and records whose read answers differ is refused by the writer (specification 7 section 3).
- The two command tests had no log with the key; no runtime reader of the product's logs stands in bench/; the condition "of this task" has no test (D-11799 (3)).
- No PASS is given when the check lowers an external CI record that no requirement uses (DEF-0190; AC1 as written; fails closed).
- L-A, L-B below.

## Accepted limits (each "Blocks v0.1: no")
- L-A: no test holds the mixed case of two external CI records. Blocks v0.1: no: the code requires all of them, and no class is above L1; the test is due before any is.
- L-B: a changed list with a recomputed record id passes the replay when the outcome is the same. Blocks v0.1: no: the replay checks that the record follows from the log, not who wrote the log.
Count of accepted limits of this task: 2.

## The base test failures
2: test_eval_inputs.AC1TheModule.test_every_argument_check_names_its_exact_detail and test_eval_inputs.AC2TheGaps.test_a_missing_key_and_an_extra_key_are_arguments. Both expect the old detail text, which this task changes to name p_cred. The 110 loader errors at the end of the scratch file base.txt are the integration and property modules, which that runner cannot load; their runs are in rest.txt.

## Size
Numstat by git's patience count, main to the commit, added and removed: 4 1 decision_replay.py; 10 5 eval_inputs.py; 17 9 evaluate_command.py; 61 12 evaluation.py; 17 6 evaluation_policy.py; 7 3 evaluation_sources.py; 7 1 records.py; 489 0 test_ci_verified.py; 15 2 test_eval_inputs.py; 48 0 test_evaluation_policy.py; 18 4 test_evaluation_sources.py. Outside tests 7 files, 123 added and 37 removed.

## Evidence
src/aieos_bootstrap/decision_replay.py: SHA-256 6301a720d726dc2fb3d01334f423e0adeedcfb5c7e935fc90ad257a875c9ca9e, 84188 bytes, 1236 lines
src/aieos_bootstrap/eval_inputs.py: SHA-256 ba286473fd972b966e98f22b2fc7e37c21c49fa3d1431b2a4fc6f1d50d873666, 23271 bytes, 368 lines
src/aieos_bootstrap/evaluate_command.py: SHA-256 f3b20b4cfc97c2ea1c5e204c7435874ca9c97ab7aa7ac36addd1cac4d06a5057, 24388 bytes, 412 lines
src/aieos_bootstrap/evaluation.py: SHA-256 25589e1db6333298ffee7a3d5ccfe92a96398470e2d5eeec83c395fc124242ed, 66424 bytes, 1045 lines
src/aieos_bootstrap/evaluation_policy.py: SHA-256 9f3cc10df788189af5067255b0fdd496f7f054840b5ade6952ab6516f07dc72a, 31322 bytes, 523 lines
src/aieos_bootstrap/evaluation_sources.py: SHA-256 ab900f0084fc4d62c476904eb3a49d7be59f766389196ac3417c4f2e81d78f4d, 27358 bytes, 505 lines
src/aieos_bootstrap/records.py: SHA-256 b0daae02198f7ba20fc27664370e5957e1903d21d8312cc2a2198a45786127b8, 70421 bytes, 1192 lines
tests/unit/test_ci_verified.py: SHA-256 580f26b006eb718235aa0aa55d29e6baaa438d592baf1e42e9e062c3d477c348, 22060 bytes, 489 lines
tests/unit/test_eval_inputs.py: SHA-256 7fa3dcfd2f05e5ccb7c89b76f85291eacb8a09222f240a9ea7232031e894cbf5, 51641 bytes, 842 lines
tests/unit/test_evaluation_policy.py: SHA-256 3c1662eab5ffdd140b334cf0028cb4631b0ccaf4d516734f5c51148ce33c0224, 42451 bytes, 719 lines
tests/unit/test_evaluation_sources.py: SHA-256 2ae7bdf1d07b5d014127173b62c237e475444b1dccea88e5a0d78eb7e86892ac, 110394 bytes, 1784 lines
Commit scans (the push check): 576 and 148 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 376, changed paths 11, findings 0; OPS-003: files 376, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 2, paths 11, failures 0.
Suite, one module per run, in a clone of the commit:
clone HEAD daa37ddc266cdbbd978de75d4f3cf7807806ff06
GROUP unit: modules 145, tests 4962, modules not exit 0: 0
GROUP integration: modules 56, tests 334, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect named TASK-366; scope commits 2, paths 11, failures 0; GOV-003 11 of 11; OPS-002 0 of 11; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 376, changed paths 11, findings 0; OPS-003 files 376, findings 0; conformance base run: outcome pass; replay: 33 decision records, 30 replayed and passed, failed 0, 3 not replayed; tests run and skipped: unit_test 4962 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped; GOV-003 base tests 5527 run, 2 failed (above).

## Open items
- DEF-0132: done; closed with the records commit, after the landing. The wiring it asked for stands (D-11804 (3)): the autonomy input governor.py :657-660 and :697-702 and row 4 :492-494 (TASK-190); levels and p_cred evaluation_policy.py :359-373, evaluation_sources.py :337-374, eval_inputs.py :278-308 (TASK-365 and this task); CI_CLASS_VERIFIED evaluate_command.py :397-398 and evaluation.py :1006-1010 (this task). It is shown by reading and by tests of each half, never end to end: test_evaluation_sources.py :1754-1761 goes from a policy text to row 4 but replaces the evidence profile and gives the statuses itself; test_ci_verified.py goes from the command to evaluate_task. Not part of it and open: a raise of any class (the owner's), the value of P-CRED, the allow-list of product code (DEF-0194), other repositories (DEF-0271), the native governor's row 4 (DEF-0163). The end-to-end test's home is the Log of DEF-0194: before any class is raised above L1, one test runs the command on a policy with an L2 class and a p_cred line through to row 4 with the real evidence profile, and one test holds the mixed case of L-A.
- DEF-0030, DEF-0100, DEF-0137, DEF-0168, DEF-0173, DEF-0190 and the other open items the contract names: still open, not related.
- The contract's search used file names only and missed four (D-11797 (4)): DEF-0198 (the rule on CI records for a class is the owner's; no class uses the status), DEF-0004 and DEF-0005 (the measurements themselves), DEF-0165 (wording outside the write set): all still open, not taken (2).

## Running totals
Items opened 0, closed as done 1 (DEF-0132), dropped 0. Accepted limits of this task 2 (L-A, L-B). TASK-366 is the third accepted task of batch 35, whose running total of limits is 7.

## The landing
By D-11805: one push of the two commits to main, from 03080d56d9cf57cea85de17d4a3b5020538e00d1 to daa37ddc266cdbbd978de75d4f3cf7807806ff06, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52209666150 and aieos-native run 52209666187, completed, success; the read by script ended "mismatches: 0" (92 of 92 checks), five replay test lines end "ok", and the pinned Resume Check line holds RC-11 PASS. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. Tests run and skipped: unit_test 4962 run, 1 skipped; integration_test 334 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 73; items that block v0.1: 1 (DEF-0194).
