# TASK-353: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11651. Not the owner's acceptance. Effect: advisory. Bound to the commit 0d1ce9a495f6fb7e5874482d656a0c0a6ebc61a3 on the branch task/TASK-353 (one commit on main dbd147e210ef9b1a91090340f031cce62677b578) and to the contract docs/tasks/TASK-353.yaml (SHA-256 ebd37d14f60a7d2fed10af97bd61e84d89032040c01b93d6c908030020657c1b). Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## What the task did
The record checker accepts the record of a scope review (held_scope_review with the binding kind scope_review) in one stated form and refuses every other use of the key and the kind. No code writes this record or acts on it yet; the two hashes are checked for form only.

## Slips and stops of this task
- A reading before the code-commit request was named after the next decision (D-11649 ruling (3)); the second compaction check of the commit chain closed the gap.
- After the compaction at line 593360 of the session transcript, two released CI reads wrote into the scratchpad before the reading the working rules ask for. Nothing outside the scratchpad was written and no request was sent in between.
- The first mutant run left two mutants alive (the keys of the binding): one assertion accepted either of two findings. Tightened before the commit.
- Review A's findings were known before the branch push and were not sent to the decision agent; it found afterwards that none holds the push (D-11651 ruling (2)).
- No stop.

## The criteria
- AC1 to AC8: met. Each has its test in tests/unit/test_records_scope_review.py; all 13 tests fail on the base module and pass on the new one.
- AC9: met. A record.added line without task_id gives no finding and with one gives 6.1:task_id; the limit on the two hashes has its test.
- AC10: met. The diff changes the two files only, and in records.py only R1 to R4; the import list is unchanged (read whole, D-11649). 21 mutants, each killed by a named test.
- AC11: met, by Evidence below. The comparison over made-up records compared the finding rules, not their texts: R3 changes the text of 6.2:approval_binding for every malformed binding.
- AC12: met. The branch CI as under Evidence, in the shape written before the push; mismatches 0.
- AC13: met by Reviews below, with the dated entries on DEF-0030 and DEF-0265.

## One state for each finding of the two reviews
Reviewers: (A) agent-a827968d5a8251fbc, claude-opus-5-6, decision_agent_review; (B) agent-a7722d40bfc9ba720, claude-haiku-5-5, other_model_review.
- A U1 (the contract says records without the key and the kind keep their findings; the text of 6.2:approval_binding changes): true; the rules and their number are the same; R3 of the contract names the change. Accepted limit L-A; the contract is not edited.
- A U2 (the module docstring now cites section 6.2 for "no value of it gives or takes a class or any standing"; section 6.2 says "recorded and not checked", and the words on standing are in section 10 point 9): true; the sentence itself is also out of date, at the base already: rule (E) of derived_channel.py (:208 to :232) lowers a record of the external CI class whose ci_run matches no re-fetched step. To DEF-0265.
- A U3, B 3 (the docstring of check_held_scope_review reads as if it checked the form of the binding's hash; the rule 6.2:approval_binding does): true; check_record refuses such a record. To DEF-0265.
- A U4, B 2 (specification 2 :155, :161 and :166 still say "not built" of what the checker now accepts): true. To DEF-0030.
- B 1 (the governor would now read the record and note it; limit (7) untrue): not true. Scratch trial: the governor's record reading gives the same result at the base and at the commit, "about another subject, not read" (governor.py :352). Limit (7) stands: no code writes the record or acts on it.
- A W1 (records.py :71 still cites section 6.2 :151): the number is right today. Accepted limit L-B.
- A W2, W3, B 5, A W5, and D-11649 ruling (7) (test strength: the form of "to" alone, the violation.detected case with four causes, one binding tried twice): accepted limit L-C. For AC10: a mutant that weakens the form of to to any text would live in test_value; such a record is still refused by 6.2:commit when subject and commit follow it (by reading, not run).
- A W4 (from equal to to, a claim equal to from or to, mixed id lengths are accepted and no limit says so): true; specification 2 forbids none by form. Accepted limit L-D.
- B 4 (derived_channel.py's list of binding kinds lacks scope_review, so such a record would be lowered): true and conservative; a valid record has no task_id and does not enter a task's records. To DEF-0030, for the second task.

## Known limits of the contract: state of each
(1) hashes by form only: stands; test_hashes_are_checked_for_form_only. (2) no commit id looked up, claims not compared: stands; no test of its own. (3) drift.detected not looked for: stands; no test of its own. (4) decision_ref not looked up, a hand-written record is accepted: stands; no test. (5) a fencing_token on the line not refused: stands; no unit test; shown in scratch for a well-formed token. (6) a second record of one record_id not refused: stands; no unit test; shown in scratch. (7) nothing writes or reads it: stands; no test.
One effect of the accepted form: conformance.freeze_approval (conformance.py :458) makes the whole freeze check false for a records line with a finding; a well-formed scope review line in docs/records/*.jsonl no longer does. The record is never counted as the approval itself (:461 to :463). It follows from the loosened form the contract names. Blocks v0.1: no.
(8) stale line citations: stands; to DEF-0265 below. (9) TypeError for unknown keys that cannot be ordered: stands; no test (DEF-0024).

## Accepted limits (each "Blocks v0.1: no": wording or test strength only; a change of the code lapses the reviews and the branch CI)
- L-A to L-D, as named above.

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: the first of the two tasks of the caller). Dated entry below.
- DEF-0265: open (taken in part: its sixth point is done). Dated entry below.
- DEF-0024 (5), DEF-0056 (5), DEF-0063 (4), DEF-0071 (5), DEF-0100 (5), DEF-0115 (3), DEF-0133 (5), DEF-0162 (5), DEF-0168 (5), DEF-0173 (5), DEF-0213 (3): open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed):
72	5	src/aieos_bootstrap/records.py
148	0	tests/unit/test_records_scope_review.py
Outside tests 1 file (limits 8 files, 500 lines).

## Reviews
Both of the evaluated commit, each first line naming it. Review A is of the same lineage as the decision agent and is not independent. No push 2b (D-11651 ruling (4)): the points are two docstring texts, no wrong record is accepted, and a mend would cost a suite, two reviews and a CI run; DEF-0265 is the item for such texts.

property_test: no property test exercises this change, so it gives no evidence about it.

## Evidence
By machine at the evaluated commit:
src/aieos_bootstrap/records.py: SHA-256 0a05c3b53df006ea3a7c7dae452737a070dde2357816c421fc8d43188859a96d, 70099 bytes, 1186 lines
tests/unit/test_records_scope_review.py: SHA-256 7042ddd32718c4d65d1da8d90ef6a79ca32c30706ebe1cace5de07f178523237, 7484 bytes, 148 lines
Added lines: 220; the commit kit refuses a CR, a tab or a byte outside ASCII in them, and found none. Secret and address scan: 0 hits.
Rule and lint runs: deterministic_rule: files 370, changed paths 2, findings 0; OPS-003: files 370, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0.
Before and after (scratch, on bytes equal to the commit's): 13824 made-up records, the 2880 without the key and the kind with the same finding rules, two newly accepted; the event log, 631 lines, the same findings (none).
Suite, one module per run, in a clone of the commit:
clone HEAD 0d1ce9a495f6fb7e5874482d656a0c0a6ebc61a3
GROUP unit: modules 142, tests 4815, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 53, tests 253, modules not exit 0: 0
FAILING lines: 0
Branch CI: aieos-checks run 51975035901 and aieos-native run 51975035895, completed, success; mismatches 0. G0 detect named TASK-353; scope commits 1, paths 2, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 0; GOV-003 2 of 2; OPS-002 0 of 2; "INV-001", "INV-002" and "INV-004" verdict pass; deterministic_rule files 370, changed paths 2, findings 0; OPS-003 files 370, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; 31 and 19 conclusions success; tests 4815, 333, 253; GOV-003 base tests 5388 run, 0 failed.

## The measurement (D-11616 number 2)
TASK-352: not measured. TASK-353: not measured (no records commit yet).

## Entries to add (master plan revision 24)
DEF-0030 records new findings; DEF-0265 takes new points. Batch 33: second accepted task.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items as after TASK-352 (74; not recounted), with 'Blocks v0.1: yes' 7. Accepted limits of this task 4 (L-A to L-D); batch 33's running total of limits is 7. Batch 33: second accepted task. Both numbers of master plan revision 24: owed in all 138 (docs/runs/TASK-351-acceptance.md; no item closed since) against 74 open, so the roadmap orders the tasks.

## Dated entry for DEF-0030 (one line)
- 2026-12-26 (session a8e50aac; docs/runs/TASK-353-acceptance.md; decided by: decision agent (A41, A51), D-11651): taken in part: the record checker accepts the record of a scope review (specification 2 section 6.2, revision 42) in its one form; nothing writes or reads it. Remaining: the second task of the caller (the computation of claims, the command aieos scope-review, the start's line), which computes both hashes on every read and never counts a record whose hashes differ (D-11647 ruling (1)); specification 2 :155, :161 and :166 say "not built" of what the checker accepts now; derived_channel.py's list of binding kinds lacks scope_review. Blocks v0.1: yes, as for the item. Status and Scheduled in unchanged.

## Dated entry for DEF-0265 (one line)
- 2026-12-26 (session a8e50aac; TASK-353, docs/runs/TASK-353-acceptance.md; decided by: decision agent (A41, A51), D-11651): the sixth point is done (records.py cites section 6.2 where it cited ':283'). Four more: that sentence cites section 6.2 also for "no value of it gives or takes a class or any standing", which is said in section 10 point 9; the sentence itself is also out of date, at the base already: rule (E) of derived_channel.py (:208 to :232) lowers a record of the external CI class whose ci_run matches no re-fetched step; the docstring of check_held_scope_review reads as if it checked the form of the binding's hash, which the rule 6.2:approval_binding does; three line citations of records.py went stale by 9 lines (src/aieos_bootstrap/reverify.py :30, specification 2 :154, specification 7 :63). Text only; Blocks v0.1: no.

## The landing
By its own decision: one push of the commit to main (dbd147e210ef9b1a91090340f031cce62677b578 to 0d1ce9a495f6fb7e5874482d656a0c0a6ebc61a3), no force; the local main followed by fast-forward (D-11652). The CI of main was read after it: aieos-checks run 51976693397 and aieos-native run 51976693475, completed, success, mismatches 0; G0 detect named no task; deterministic_rule files 370, changed paths 0, findings 0; OPS-003 files 370, findings 0; "INV-001", "INV-002" and "INV-004" verdict pass; the conformance base run passed; tests 4815, 333 and 253.
