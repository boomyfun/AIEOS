TASK-343 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-25). Decided by: decision agent (A41, A51), D-11511; landed by D-11512; these records D-11513. Not the owner's acceptance. Effect: advisory. Bound to the commit 65af8ff65b2917c9d23a5ae265484d77aa3e4d0d on the branch task/TASK-343 (two commits on main bce19008a8f76a4d02906e9c2e51865f8ab9f557) and to the contract docs/tasks/TASK-343.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0268 is closed.

## The change
Rule (E) of the derived-channel check (src/aieos_bootstrap/derived_channel.py) now lowers a record of the external CI class that has both the key gate and the key evidence_type, with a reason of its own. derived_facts.py changes a docstring. Two unit test files. Four paths, the write set; nothing under .github/; governor.py and its pin, records.py and drift.py unchanged.

## The acceptance criteria
- AC1: met: the test of both keys stands after the ci_run test and before the binding, by key presence; the paths of a record with one key are unchanged (p121m343/diff343m.txt; both reviews of the tip).
- AC2: met: gates G1, "build" and null crossed with the seven types, "tests" and null (tests/unit/test_derived_channel.py).
- AC3: met: the gate-form loop uses records with no type. No test would catch a return of its old record form (R1 3).
- AC4: met: tests/unit/test_evaluation_channel.py goes through evaluation._channel and governor.evaluate. The two tests that fail when the change is reverted are the both-keys test of test_derived_channel.py and the pass-record test of test_evaluation_channel.py (R2 W1, W2: the fail-record test and the control test pass on the old code too).
- AC5: met: the sentence of the docstring now speaks of records of the external CI class only; local records of a test type are no longer spoken of there (R1 2). Not false.
- AC6: met: the diff names only the write set; the replay counts of main's CI at the landed commit equal those of main's last run before the landing (below).
- AC7: numstat, sizes, hashes and BAD-BYTES 0 (TAC of D-11509; p121m343/pins_mend343.txt); the suite in a clone at the tip (p78t340/suite_m_out.txt); expected shape written before the push (p122w343/expect_ci343.md); both reviews bound to the tip. The CI part is met: p122w343/ci343.txt "mismatches: 0", CHECK-OK: aieos-checks and aieos-native succeed on task/TASK-343; G0 scope commits 2, paths 4, failures 0; 4 of 4 evaluator paths; set hash equal; conformance base run pass; replay 30 records, 27 passed, 0 failed, 3 not replayed.
- AC8: the text below. Revision 40 of specification 2 comes after the landing. DEF-0268 is done in these records, written after main's CI at the landed commit passed.

## The suite on this machine
p78t340/suite_m_out.txt: unit 4733, integration 312, property 253, FAILING lines 0. One module, integration test_decision_replay_real_record.py, was cut at the time cap (DEF-0266): its 8 tests did not run here. The branch CI ran integration_test 320 of 320 and its test ends "ok" (p122w343/ci343.txt).

## AC8
(a) INV-005 to INV-008 and the property tests. No module of tests/property names derived_channel or derived_facts, but two reach evaluation._channel through evaluation.evaluate_task (from reading, D-11511 (3)): test_evaluation_properties.py passes no evidence record, so the check is not called there; test_runner_cb_properties.py runs the check on one CI record with a gate and one with a type. No record there has both keys, so no property test under tests/property runs the changed branch, and none of INV-005 to INV-008 is covered on it. What tests/property covers of them is elsewhere: INV-005, INV-007 and INV-008 on the record form (test_records_properties.py), INV-005 on execution records and the Resume Check, and INV-005 to INV-008 on the conformance runner (test_runner_cb_properties.py, test_runner_rc_properties.py); INV-006 has no form property in test_records_properties.py. The seeded property test of tests/unit/test_derived_channel.py runs the changed check and asserts more than kept-or-lowered (see the limits).
(b) Test steps this rests on (branch CI, log p122w343/at_t343_branch/log_51706028698.txt): unit_test 4733 run, 1 skipped (line 9953); integration_test 320 run, 0 skipped (line 10552); property_test 253 run, 0 skipped (line 10971); GOV-003 base tests 5303 run, 1 failed, reported only (the one is test_a_record_with_a_gate_and_a_type_binds_by_the_gate, the behaviour the task changes; p122w343/ci343.txt). DEF-0162 is open: code of the head can make a test step end in success.
(c) Open items that block v0.1: 11 before these records (search: the files of docs/Deferred with "^- Status: (open|resumed|waiting-owner)" and "^- Blocks v0\.1: yes": DEF-0030, 0095, 0101, 0105, 0117, 0132, 0137, 0162, 0194, 0213, 0268). With DEF-0268 closed by these records: 10.

## Reviews: two rounds; only round 2 binds the tip
Round 1, the first commit (p119c343/pin_code343.txt line 1): no B. U-1, U-2, U-3 and R2 W2: mended in the second commit. U-4 and R2 W3: specification 2 revision 40. U-5 (BASE TESTS) and U-6 (limit (1)): stated below. R1-4, R2 W1 and R2 W4: mended. R1-5 and R1-6: no change, true as written. Rulings: D-11509 (3) to (9).
Round 2, the tip. No class B point; no finding says that a new sentence of the second commit is false.
- R1 (claude-haiku-5-5): U1 (specification 2 :294 and :341 untrue at landing): revision 40. W2 (the sentence narrower than AC5's wording): stated under AC5. W3 (AC3 loop not pinned): stated under AC3. W4 (BASE TESTS "asserts only"): stated below.
- R2 (decision_agent_review, claude-opus-5-6; same model family as the worker, not independent in kind): U1 (the same as R1 1): revision 40. U2 (:294, the DEF-0115 sentence, untrue of a record with both keys): revision 40. U3 (KNOWN LIMITS (1)): stated below. U4 (BASE TESTS): stated below. W1, W2: stated under AC4. W3 (derived_channel.py line 2 omits revisions 17 and 19) and W4 (the reason of "no fact shows" covers a success conclusion only): no change; owed wording for the next task that changes that docstring. W5 (deferred_items.py reads the stated class): no change; its docstring says so.
No push 2b (D-11510 (5)): the U points stand in the specification and in the contract, not in the code of this task.

## Known limits of the contract, with corrections
(1) holds only for a record that records.check_record accepts: with evidence_type null or empty, or a reserved name, a record with the key is not usable to drift.py while the same record without it is (R2 U3); a limit, Blocks v0.1: no (D-11509 (8)). (2) true. (3) true: DEF-0162 and DEF-0115 stay open.
BASE TESTS: the seeded property test asserts more than "a class is kept or lowered": no argument changed, no findings, order independence, all six rule tags seen, and the kept classes equal to KEEPING.

## Departures
Two commits on the task branch, not one (a mend before the first push, D-11509), with a new suite run and two new reviews. Rule 22's push 2b is not used.

## Items (rule 23, rule 19 B5b; contract :9-:14)
- DEF-0268: taken (AC1 to AC5); done: main's CI passed at the landed commit (below).
- DEF-0115: not taken (3). DEF-0162: not taken (3). DEF-0173: not taken (4). DEF-0181: not taken (4). DEF-0190: not taken (3). Each still open; DEF-0162 gets a dated line in these records.

## Reviewers of the accepted commit
R1 (claude-haiku-5-5, agent a45050c234153b1b6): other_model_review. R2 (claude-opus-5-6, agent a397058c68d14d28d): decision_agent_review, same lineage as the author, not independent.

## Accepted limits (reviewers' W findings; each Blocks v0.1: no)
No push 2b was used (D-11510 (5)), and no second mend of the code followed the last reviews (D-11509 (10)); a mend now would make both reviews lapse.
- L1. derived_channel.py line 2 omits revisions 17 and 19 of rule (E) (R2 W3). Owed wording for the next task that changes that docstring.
- L2. The reason of the sentence "No fact shows that the step ... ran its check" covers a success conclusion only (R2 W4). Owed wording for the same task.
- L3. No test would catch a return of the old record form of the AC3 loop (R1 W3).
- L4. Two of the tests of AC4, the fail-record test and the control test, pass on the old code too (R2 W1, W2).
- L5. The sentence of the docstring is narrower than AC5's wording: local records of a test type are no longer spoken of there (R1 W2).

## The landing
By D-11512: one push of the two commits to main (bce19008a8f76a4d02906e9c2e51865f8ab9f557 to 65af8ff65b2917c9d23a5ae265484d77aa3e4d0d) after a dry run and a secret and e-mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51710277180 and aieos-native run 51710277255: both succeed, mismatches 0. None of the eight task steps left with 'no task': 4733 unit, 320 integration and 253 property tests ran; deterministic_rule: files 360, changed paths 0, findings 0; OPS-003: files 360, findings 0; static_security_analysis: 5 lines 'No issues identified.'. G0 scope and the GOV-003 base tests printed 'no task', as expected. Replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path). The checks job took 294 seconds (2026-12-25T02:34:18Z to 2026-12-25T02:39:12Z).

## Slips
None changed anything of the repository or of GitHub. The stops and slips of D-11502 to D-11507, before the code, are on the History page of these records. In the chains from D-11508 to D-11512: read-only LOOK calls shared messages, and the request for D-11509 said there were none (D-11510 (2)); in the D-11510 chain the compaction step came after the first Writes and Edits of the drafting (D-11511 (2)); in the D-11512 chain two read-only LOOK calls ran before the compaction step that was due first after a summary.

## Numbers
- Items opened 0, closed as done 1 (DEF-0268), dropped 0; dated lines on other items 1 (DEF-0162). Open items 76 before and 75 after; with 'Blocks v0.1: yes' 11 before and 10 after.
- Accepted limits 7: the contract's known limits (1) and (2), counted as 2 (its (3) says that DEF-0162 and DEF-0115 are not accepted as limits), and 5 numbered above. TASK-343 is the second accepted task of batch 31, so batch 31's running total of limits is 15 (8 before).
- TASK-343 closed an item as done, so it is a clean-up task. DEF-0268 did not exist at the end of batch 30 (it was opened in the records of TASK-342, batch 31's first task), so its closing counts toward no rise of a batch that has ended. It counts toward no older rise either, as DEF-0259 at TASK-333 and DEF-0260 at TASK-334, and it lowers the count at batch 31's own end (ruled by D-11513). Owed in all does not change. Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 2; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 13; together 120.
