TASK-344 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-25). Decided by: decision agent (A41, A51), D-11524; landed by D-11525; these records D-11526. Not the owner's acceptance. Effect: advisory. Bound to the commit 07134a5a3bedcb3bf099bf7c7c9f6fc08402ba7c on the branch task/TASK-344 (two commits on main 95cdf1e0ae9243e23fae118bb9b6091d34de95d4) and to the contract docs/tasks/TASK-344.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0162 stays open.

## The change
ci_evidence (src/aieos_bootstrap/ci_evidence.py) refuses the CI data of a task commit when a line of the job checks is one of nine "no task" texts (reason detect), and when the step of a wanted test type that concluded success does not show one test run with more tests than it skipped (reason log_format). Two unit test files. Three paths, the write set; nothing under .github/.

## The acceptance criteria
- AC1: met: exact equality on the nine texts, any step column, every eligible run, with or without types; a longer message does not refuse (TASK344NoTask; both reviews of the tip).
- AC2: met: the check reads the lines after the first endgroup of each wanted test step with success. The repository's refusal tests want unit_test only (TASK344TestRuns); the evidence for all three types is a probe: p136a344/probe_out.txt, "refused 7 of 7 accepted 3 of 3" for unit_test, integration_test and property_test, PROBE-344 OK (D-11522).
- AC3: met: both checks stand after the rerun loop and before the maker; a failed, absent or unwanted step gets no test-run check (test_the_rerun_agreement_comes_first; test_a_failed_or_absent_step_and_an_unwanted_type_get_no_check).
- AC4: met: the two new refusals use detect and log_format, both in the closed set.
- AC5: met: the module docstring says what is checked (4a, 4b), what is not and what deliberate code can still do.
- AC6: the file part met: the diff names only the write set. decision_replay does not call ci_evidence. Met: the replay counts of main's CI at the landed commit equal those of main's last read before the landing (below). Met: the saved texts of the acceptance lines 113, 612, 628 and 631 are on this machine, and decision_replay_texts gives the same answer on each at the old and the new code, each side run on its own clone (p136a344/texts_check2.txt; a first run gave the new side the old clone and stopped before the check, texts_check.txt, D-11524 (1); run through a runner file, not with -B -P; same-lineage evidence).
- AC7: met. Numstat, sizes, hashes and BAD-BYTES 0 (TAC of D-11518; p134m344/pins_mend344.txt); the whole suite in a clone at the tip (p78t340/suite_p_out.txt: unit 4743, integration 320, property 253, no module cut); the old and the new ci_evidence on the saved log and metadata of TASK-343's branch run give equal answers (p134m344/cx_mend.txt, "EQUAL True", 8 records, 1 uncovered); expected shape written before the push (p135w344/expect_ci344.md); CI of the task branch: p135w344/ci344.txt ends "mismatches: 0" (aieos-checks and aieos-native, G0 scope commits 2 paths 3 failures 0, 3 of 3 evaluator paths, conformance base run pass); both reviews bound to the tip.
- AC8: the text below. Specification 2 revision 41 comes after the landing.

## AC8
(a) INV-005 to INV-008 and the property tests. No module under tests/property imports ci_evidence, eval_inputs, evaluation_intake or evaluate_command, and none of the other imports there runs its checks: evaluation does not import ci_evidence; cli imports evaluate_command at its top (cli.py:233), which loads ci_evidence, but test_claude_starter_properties, the one property module that imports cli, calls cli.main only with the command launch (:369). So no property test runs the changed checks, and none of INV-005 to INV-008 is covered on them. What tests/property covers of these articles is elsewhere: INV-005, INV-007 and INV-008 on the record form (test_records_properties.py; INV-006 has no form property there), INV-005 on execution records and the Resume Check, INV-005 to INV-008 on the conformance runner's entries and fixtures (test_runner_cb_properties.py, test_runner_rc_properties.py, test_conformance_cb_properties.py, test_conformance_risk_properties.py; test_runner_properties.py for INV-007).
(b) Test steps this rests on (branch CI, log p135w344/at_t344_branch/log_51733264595.txt): unit_test 4743 run, 1 skipped (lines 9958, 9960); integration_test 320 run, 0 skipped (lines 10557, 10559); property_test 253 run, 0 skipped (lines 10976, 10978); GOV-003 base tests 5306 run, 2 failed, reported only (line 11841; the two are test_a_wanted_type_gives_its_record and test_a_plan_check_named_unit_test_stays_uncovered_and_the_type_record_is_made, the behaviour the task changes; p135w344/ci344.txt). DEF-0162 is open: code of the head that prints its own lines can still make a test step's evidence.
(c) Open items that block v0.1: 10 (search: the files of docs/Deferred with "^- Status: (open|resumed|waiting-owner)" and "^- Blocks v0\.1: yes": DEF-0030, 0095, 0101, 0105, 0117, 0132, 0137, 0162, 0194, 0213). Unchanged by this task.
(d) What remains of DEF-0162: its point (c) (counts from logs the code under test can write, the GOV-003 base tests step) and deliberate code of the head (its own Ran and OK lines, or a replaced runner). Ruled (D-11524 (4)): DEF-0162 stays open and "Blocks v0.1: yes". Why: what remains can still give the governor a passing test record for tests that did not run, and the master plan's point (6) (a) does not let such a finding be only an accepted limit. A fix needs counts that the code under test cannot write; no design exists.

## Reviews: two rounds; only round 2 binds the tip
Round 1, the first commit (p132c344/pin_code344.txt line 1): R1 claude-haiku-5-5 (agent a0a7a11c056b68315), R2 claude-opus-5-6 (agent a96be4c7e6beedc1d). Rulings D-11518 (3) to (11).
- R1-1 (B) with R2-W3: the Ran form accepted "Ran 4 test in": mended in the second commit.
- R1-2 (U), R1-8 (W), R1-9 (W), R2-U1 (U): specification 2 revision 41.
- R1-3 (U): gate_records.py :83 to :85 and eval_inputs.py :42 to :43: an entry in the Log of DEF-0162 in these records.
- R1-4 (W), R2-W4, R2-W6: not taken. R2-W5: mended (docstring of _tests_ran). R2-W7, R2-W8, R2-W9: one test each, added.
- R1-5 (W): by design. R1-6 (W), R2-W1, R2-W2: limits, below. R1-7 (W), R2-U2, R2-U3: contract sentences, corrected below.
Round 2, the tip. No class B point; no finding says that a new sentence of the second commit is false. Rulings D-11520 (3) to (5).
- R1 claude-haiku-5-5 (agent a6a83f029771b4706): 1 (U, "tied to the log only by (4b)"): no hold, owed wording in the DEF-0162 entry. 2 (U, spec :294): revision 41. 3 (U, gate_records): as above. 4 (W, "Ran 1 tests in" accepted) and 5 (W, BASE TESTS not complete): stated below. 6 (test gap, integration_test and property_test): the probe; the gap goes into the DEF-0162 entry.
- R2 claude-opus-5-6 (decision_agent_review, agent a19827c532d316534; same model family as the worker, not independent in kind): U1: revision 41. U2, U3, U4: stated below. U5: stated below. W1: the probe and the DEF-0162 entry. W2 (no test with two endgroups): the DEF-0162 entry. W3, W4: stated below. W5: stated below.
No push 2b (D-11520 (6)): the remaining U points stand in the specification, the contract or another file, or are accepted here.

## Known limits
In the wording of the module docstring: code that prints a "Ran N tests in" line and an "OK" line of its own and ends the process with 0 before the runner's own lines, or that replaces the runner, still passes (4b). A test that prints a line of the Ran form inside a step that (4b) checks, or a line equal to one of the nine texts of (4a) anywhere in the job checks, makes the whole evaluation refuse. Apart from the detect step and (4b), a step with no log line at all does not refuse.
Further: a skip raised for a class or module, or a skipped subtest, can make the skipped count reach the run count on a small sound run, which is then refused (AC2 prescribes k below N). A line printed between the Ran line and OK refuses the run. A count longer than Python's integer digit limit answers "argument", not "log_format"; it is still a refusal. "Ran 1 tests in" is accepted. The texts of the conformance steps and of GOV-003 base tests are not among the nine; no record rests on those steps.
Contract corrections: KNOWN LIMITS (2) and (3) are wider than the code and are read as the docstring states them. BASE TESTS: test_evaluation_intake.py has ci_evidence calls that want no type and an eval_inputs call whose profile wants build and lint; the list also omits test_evaluation_policy.py and tests/integration/test_writer_files.py, both unaffected. The conclusion "not affected" holds.

## Departures
Two commits on the task branch, not one (a mend before the first push, D-11518), with a new suite run and two new reviews. Rule 22's push 2b is not used. The probe was not a test in the repository.

## Items (rule 23, rule 19 B5b; contract :25-:28)
- DEF-0162: taken in part (AC1 to AC5); stays open.
- DEF-0115: not taken (5); still open. DEF-0137: not taken (3); still open.

## Reviewers of the accepted commit
R1 (claude-haiku-5-5, agent a6a83f029771b4706): other_model_review. R2 (claude-opus-5-6, agent a19827c532d316534): decision_agent_review, same lineage as the author, not independent.

## Accepted limits (each Blocks v0.1: no)
No push 2b was used (D-11520 (6)), so a mend after the last reviews would make both lapse; these are stated instead. The reviews of both rounds found them.
- L1. A skip raised for a class or module, or a skipped subtest, can make the skipped count reach the run count on a small sound run, which is then refused (AC2 prescribes k below N).
- L2. A line printed between the Ran line and OK refuses the run.
- L3. A count longer than Python's integer digit limit answers "argument", not "log_format"; still a refusal.
- L4. "Ran 1 tests in" is accepted.
- L5. The texts of the conformance steps and of GOV-003 base tests are not among the nine; no record rests on those steps.

## The landing
By D-11525: one push of the two commits to main (95cdf1e0ae9243e23fae118bb9b6091d34de95d4 to 07134a5a3bedcb3bf099bf7c7c9f6fc08402ba7c) after a dry run and a secret and e-mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51739889913 and aieos-native run 51739889926: both succeed, mismatches 0. None of the eight task steps left with 'no task': 4743 unit, 320 integration and 253 property tests ran; deterministic_rule: files 360, changed paths 0, findings 0; OPS-003: files 360, findings 0; static_security_analysis: 5 lines 'No issues identified.'. G0 scope and the GOV-003 base tests printed 'no task', as expected. Replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path), the same counts as main's last read before the landing (p130r516/check_out.txt). The checks job took 191 seconds (2026-12-25T06:30:04Z to 2026-12-25T06:33:15Z).

## Slips
None changed anything of the repository or of GitHub beyond the released steps. The stops and slips are on the History page of these records.

## Numbers
- Items opened 0, closed as done 0, dropped 0; dated lines on other items 1 (DEF-0162). Open items 75 and with 'Blocks v0.1: yes' 10, both unchanged.
- Accepted limits 7: the contract's known limits (2) and (3), counted as 2 (its (1) is DEF-0162's open matter, which is not accepted as a limit), and 5 numbered above. The test gaps and the owed wording of D-11520 (5) are not counted: the open item DEF-0162 carries them. TASK-344 is the third accepted task of batch 31, so batch 31's running total of limits is 22 (15 before).
- TASK-344 closed no item as done, so it is a product task, not a clean-up task (contract, BATCH), and it closes no rise. Owed in all does not change. Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 2; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 13; together 120.
