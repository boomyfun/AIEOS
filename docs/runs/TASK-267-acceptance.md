TASK-267 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9855, after the decisions D-9844 to D-9854; not the owner's acceptance and not a governor result. Bound to the head 27e8a091b5847204176cf12d2d142a3181f16ad3 of the branch task/TASK-267 (one task commit, tree ced541eba0a6ad3ea7e59634a93fbbfa8fe63bd6, diff sha256 763c37f854bd8cb63701ef9ae7b75f47ab03165a498e73ff8e57f9cc202755f6) and to the contract docs/tasks/TASK-267.yaml (sha256 385ee1ece02198d0a24b831b9bbf185b04aa6cb5688eafd6aee37920761d23d1, on main at 1beb0c853822722d14bfa8acd7d6a49a86bb3560, base 61d983a1728bf54ce8ea6cce6b1e04491fde7138). Risk critical (critical_cr), autonomy L1, owner_kept_act false. No human reviewed this change. The critical profile: an other-model review and a decision-agent review as the cross-model pair, a second decision-agent review that stands for human_review, and the CI property_test; all three reviews are read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-267 trailer changing ten files (eight modified, two new; 81 lines added and 8 removed outside tests in four files, 354 added and 11 removed in six test files): the new src/aieos_bootstrap/deferred_touch.py (the pure function touched(events, patterns): the open deferred items one of whose paths meets a pattern of the contract's write_set.paths by resume_check.matches); src/aieos_bootstrap/base_inputs.py (work_order_inputs gives the key deferred_items, the touched items of the whole log); src/aieos_bootstrap/context_compiler.py (the optional input key deferred_items: its form, its tie to write_set.paths, and the Work Order key deferred_items before the hash, only when the list is not empty, so that a Work Order that touches no item has the nine keys it had); src/aieos_bootstrap/evaluation_policy.py (EVIDENCE_DEFINING_PATHS gains deferred_items.py and deferred_touch.py after contract_path.py, 36 to 38 entries, because the closure test of DEF-0154 requires every module that a listed module imports); the new tests/unit/test_deferred_touch.py (TASK267Touched, TASK267Field and TASK267Inputs, 17 tests) and the five amended pins (test_base_inputs.py and test_resume_inputs.py: the one name aieos_bootstrap.deferred_touch in the exact import set of base_inputs.py; test_evaluation_derive.py, test_evaluation_policy.py and test_evaluation_sources.py: the list's length and tail). This is DEF-0158 task (ii), the touch (specification 7 revision 27 section 3, specification 6 revision 11 section 5, both still marked "not built" until a decided revision). gov-AIEOS stays at L1.

## The acceptance criteria (the lines are those of the diff t267p/t267.diff and of the tip files in the clone t267/c)
- AC1 (the touch): met. touched() lists, in the log's order of the openings, the open items at least one of whose paths meets a pattern, each as the five keys with only the met paths; a closed item, a dropped item, an accepted limit and an item with no paths are never listed (not even by the pattern **); it raises ValueError for patterns that are not a list of strs and for an open item's paths that are not a list of non-empty strs. Three reviews read every case from the code and found no departure from the two specifications. Tests: TASK267Touched, 9 tests.
- AC2 (the field): met. The form check and the tie to write_set.paths use the same rules as the record checker and the same resume_check.matches as touched(); a non-empty list is carried before work_order_hash; an empty or absent list leaves the Work Order as it was (the unit test compares the key absent with the key []; see limit (j)). Tests: TASK267Field, 4 tests.
- AC3 (the inputs): met, with limit (h) (the text of AC3 against the code for a write_set with no paths). Tests: TASK267Inputs, 4 tests.
- AC4 (the list): met. 36 entries kept in their places, the two new after contract_path.py, 38; the closure test passes; the embedded EVALUATOR lists of the workflow are unchanged and match both new paths through src/aieos_bootstrap/**.
- AC5 (nothing loosened): met. The five pins were each widened and none loosened (three reviews read the old and new lines).
- AC6 (scope and bytes): met. The task commit changes the ten files of the write set and no other, with the bytes tried in the scratch clone t267/c (the commit script read the contract's ten hashes by command and checked the clone's bytes, the working files, the two new files' absence at the base and the committed blobs); numstat as the contract states; the tree of the task commit equals the clone's tree plus the contract.
- AC7 (CI): the runs of the task branch (in the comparison below), both success; Ran 4150, 287 and 246 tests; "GOV-003 evaluator change: yes (10 of 10 changed paths)"; deterministic_rule and OPS-003: files 339, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4666 run, 5 failed, tests from 61d983a1, src from the tip" with exactly the five names of the contract's header; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC8 (reviews): below.
- AC9 (records and limits): below.

## The reviews
Three read-only reviews of the tip 27e8a091, each in its own instance and without sight of the others; each prompt is one sentence that points at a brief file, and each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5 (every model field of its assistant records is claude-haiku-5-5, D-9854); brief t267p/review_brief_t267.txt 82ead35bd5ec4388619793393c6ea545b53ae60ca1fb3243fe1d7e0e0d28bd05; record t267p/review_out_raw_t267_t.txt (8633 bytes, sha256 b1c8cd0a894764ab9b1803ffd844313722eb7ed591417fde012e463c821bc0d7). An Opus advisor tool was offered to this reviewer (each of its assistant records carries advisorModel claude-opus-5-5); it was not used: every tool_use of the transcript is Read, Glob, Grep or the SubagentHandback, there is no server_tool_use block and no advisor call (D-9854 condition 3).
- Review g, the decision-agent review of the cross-model pair: claude-opus-5-5; brief t267p/review_g_brief_t267.txt edd98814b45d36ae5850e60501a2f03de7cf39b5d943bb046a2d8138a428dce2; record t267p/review_out_raw_t267_g.txt (9957 bytes, sha256 fbc49ee8c7759a8861357ed27a00bccd962663a43f5d4e5b07a1a1ae5ded25bc).
- Review h, the second decision-agent review, standing for human_review: claude-opus-5-5; brief t267p/review_h_brief_t267.txt e52854a58782765941ee0d75bab5cf406dfeeabe109152a1143a88eaacc59d33 (with the question 9, the CI property_test against the invariants that this change touches, as the contract's exit condition asks); record t267p/review_out_raw_t267_h.txt (10730 bytes, sha256 1e95904f3c2c18aae899905727c83e572fc03db1c960638fa211aba3d1fddf65).
- All three found the scope exact, found touched() and the form check in agreement with the specifications, and found no change of behaviour; the findings are the limits (h) to (m) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts; reviews g and h are the decision agent's own lineage: they are not independent and not human reviews. Ruling of the acceptance decision D-9855 on question 9 of review h: the coverage check that the exit condition gives to the review standing for human_review was made, and its answer is partial coverage: the CI property_test (246 tests) covers the hash and the determinism of Work Orders without the field and none of the invariants this task adds. The critical profile is counted as met only in the sense of assurance-model.md section 5, where the property_test entry is met by a passing CI record of that type and the coverage is the finding of that review, as at TASK-247 (limit 11), TASK-211 (limit L2) and TASK-254 (limit 17); the gap is limit (k) and is not coverage; today the unit tests TASK267Field and TASK267Inputs are what check the new invariants, and the property tests are owed by DEF-0201 before any adapter or command reads the field and before DEF-0158 is closed.

## Limits, each "Blocks v0.1: no"
- (a) The field is given by the compiler, but no adapter or command asks for it to be read by an agent yet.
- (b) The touch over-approximates by the rule of resume_check.meet (an item path with a wildcard, or with no "/", meets a pattern that it may not meet in files), as specification 7 revision 27 section 3 states.
- (c) An item with an empty paths list is never touched.
- (d) evidence_comparison answers weakens true for this task and for every later task that changes either new module or base_inputs.py.
- (e) The flow count and the approval warning (DEF-0158 tasks (iii) and (iv)) are not part of this task.
- (f) A deferred item's record carries no task id (the record checker refuses one), so the log is read whole.
- (g) The base-tests run was made one module per process.
- (h) AC3 says an absent write_set is read as no pattern; the code gives, for a write_set that is not a map or has no paths key, the finding "deferred_items: the patterns are not a list of strs". write_set is required (base_inputs CONTRACT_NEEDS :84) and the compiler refuses such a contract anyway, so it fails closed either way; only the text and the place of the finding differ. No test covers it. (Found by all three reviews.)
- (i) The field deferred_items is outside the layers and outside BUDGETS (base_inputs.py :79; context_compiler._fit): a Work Order can exceed the sum of the layer budgets through this field alone (a broad write set with many open items or long titles); it is the same class as the contract field and is not measured. DEF-0142 records a 705088-byte Work Order before this change. The point is carried to DEF-0142's Log and to the new item DEF-0201.
- (j) Test gaps (reviews t, g and h): there is no purity test for deferred_touch although AC1 says it reads no file and appends nothing; TASK267Field.test_a_malformed_field_gives_a_finding_and_no_work_order asserts any finding and passes on the old code; TASK267Touched passes on any base (it distinguishes only by the import); there is no fixed old-hash pin for "byte for byte as before" (it rests on the equality of the key absent and the key [] and on the reading of the code); the used-attribute pins of test_base_inputs.py and test_resume_inputs.py do not name deferred_touch (AC5: unchanged); no test covers an explicit None for deferred_items, or a tie with a wildcard path or a path with no "/".
- (k) The CI property_test (Ran 246 tests) covers the hash invariant and the determinism of the Work Order for Work Orders WITHOUT the field only; no property covers touched(), the form check, the tie, the key of work_order_inputs or the content or order of EVIDENCE_DEFINING_PATHS; if the compiler wrongly added deferred_items: [] to every Work Order, both properties would still pass and only TASK267Field.test_no_item_leaves_the_work_order_as_it_was would fail. Review h's answer to question 9, verbatim: "The answer to the exit condition is therefore partial coverage. The property_test does not cover the new invariants." The contract forbids tests/property/** for this task. This is stated here as a limit and not as coverage.
- (l) Wording: the context_compiler.py docstring line 1 says "specification 6 revision 7" while the text names revisions 10 and 11, the inserted parenthetical at :20-22 makes "the SHA-256 of the canonical form ..." read as if it described deferred_items, and the Stated choices do not name the field's place outside the budgets; the module docstring of mcp_server.py :61-64 says the Work Order holds only while the last approval and resume record stay, and now also depends on the touched items (specification 6 revision 11 says so); mcp_server.py is forbidden to this task.
- (m) Not verified: whether records.check_log refuses a title that holds a lone surrogate written as a JSON \uD800 escape; if it does not, such a title would make the compiler's _json_value refuse the whole Work Order of every task that touches the item (it fails closed, but it is a new way for a log entry to block a compile).
- (n) Departures of the route, each ruled harmless in the decision named: a guard refusal of a read before it ran, re-sent alone, and a partial read of the DEF-0158 file covered by the decision agent's own whole read (D-9844); three rule 14 slips, a mkdir and a clone in one call, whose only effect was a scratch clone (D-9845, D-9847); display filters by grep on saved outputs (D-9848); the amendments of D-9847 and D-9848, recorded under D-9848 and D-9849 without a writer run of their own; the stop on a create-only name (docs267p existed: the drafts went to docs267c) and a diff brought as changed lines only (D-9849); a fetch saved on the repeat after a 240-second background wait (D-9851); pins written by one loop call and three drafts written whole (D-9852); a guard refusal of a read-only ls before it ran, re-sent alone (D-9853); an Opus advisor tool offered to the Haiku reviewer and not used (D-9854). The two stops of the trial that widened the task (the closure test of DEF-0154 and the import pin of test_resume_inputs) led to the widening of the list and the five amended pins (D-9846); they are stated in the contract and are not departures from it. - (o) The touch inherits the pattern rule of resume_check.meet in the other direction too (DEF-0035 R2 c): a name that ends with "/", in an item's paths or in a write set, ends in an empty name that meets no file name, so an item path such as docs/specs/ is never touched by a write set that names a file below it, and a write-set entry such as src/ touches no item path below it; the touch can miss an item. Found at the acceptance (D-9855) by reading resume_check.py :114-116, :146-149 and :171-172; not tested; carried by DEF-0201.

## The touched items (contract line 7: DEF-0158 is the item of the task; the eight open items below name a file of the write set)
Each item was found by the contract's word search over docs/Deferred at the base_commit (status open, the file's name without .py as a word in the item's text). The worker read the header of each file (lines 1-12); the decision agent read each file whole at the acceptance decision D-9855, and the lines below are as it ruled; none is done by this task and none changes status.
- DEF-0035 (docs/Deferred/DEF-0035-the-resume-checks-carried-review-findings.md, read whole at D-9855): not done. Its findings are about resume_check.py and its tests; this task changes neither (it only calls resume_check.matches, so the touch inherits R2 b, limit (b), and R2 c, limit (o)). Stays open, Blocks v0.1: no.
- DEF-0095 (docs/Deferred/DEF-0095-the-handoff-file-of-the-claim-tools-for-the-launcher.md, read whole at D-9855): not done. Its point is the handoff file and the state-commit rule; the new key of work_order_inputs does not touch them. Stays open, Blocks v0.1: yes (as before).
- DEF-0100 (docs/Deferred/DEF-0100-the-resume-check-inputs-with-no-full-source.md, read whole at D-9855): not done. It concerns the Resume Check inputs that have no full source (resume_log_inputs); work_order_inputs gains a key, the Resume Check inputs are unchanged. Stays open, Blocks v0.1: no.
- DEF-0105 (docs/Deferred/DEF-0105-the-zero-friction-paths-open-links.md, read whole at D-9855): not done. It concerns aieos init, import and run; unchanged. Stays open, Blocks v0.1: yes (as before).
- DEF-0117 (docs/Deferred/DEF-0117-the-conversion-gap-of-the-owner-kept-act-field-for-run-made-contracts.md, read whole at D-9855): not done. Its first gap, the conversion of owner_kept_act, was met by TASK-128; its open second gap is which statements a run may make for the caller, by act and not by path (approval_act and _run_statement_findings); none of these is changed. Stays open, Blocks v0.1: yes (as before).
- DEF-0142 (docs/Deferred/DEF-0142-the-owners-one-more-session-of-task-136-reached-the-work-order-tool-and-did-no-work.md, read whole at D-9855): touched, NOT done. Route (2) stays open; the new field deferred_items is unbudgeted and unmeasured (limit (i)): a Work Order that touches many open items grows beyond the layer budgets. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0152 (docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md, read whole at D-9855): not done. Its open duties are those of the caller of gate_records and of the evaluation (BT4 and the second real run) and the reading of base_inputs.contract_at's refusal of dotted intent_versions keys; gate_records.py, ci_evidence.py and contract_at are unchanged, and the two entries this task adds to EVIDENCE_DEFINING_PATHS widen the list and do not touch its standing condition on requirement entities. Stays open, Blocks v0.1: yes (as before).
- DEF-0156 (docs/Deferred/DEF-0156-the-intent-version-mapper-gives-no-producer-for-intent-versions.md, read whole at D-9855): not done. Its point is the producer of intent_versions (base_inputs.contract_at refuses dotted keys); contract_at is unchanged. Stays open, Blocks v0.1: yes (as before).
- The new item DEF-0201 (the test and wording gaps of the touch, limits (h), (i), (j), (k), (l), (m) and (o)) is opened by the records commit; the unbudgeted field is carried by DEF-0142's Log line and by DEF-0201.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open: the flow limit and the approval warning remain (tasks (iii) and (iv)).

## The comparison of the task branch CI, unedited
```
c35e75d2f659e4476685e44ab9e2a6706c40183c0508a7275f0aac521193ce4b *check_task267.sh
ids: tip 27e8a091b5847204176cf12d2d142a3181f16ad3 contract commit 1beb0c853822722d14bfa8acd7d6a49a86bb3560 contract base 61d983a1728bf54ce8ea6cce6b1e04491fde7138 contract sha256 385ee1ece02198d0a24b831b9bbf185b04aa6cb5688eafd6aee37920761d23d1 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t267p/at_t267_branch/log_48359433139.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"27e8a091b5847204176cf12d2d142a3181f16ad3"
count 1 (want 1): "headBranch":"task/TASK-267"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-267 contract commit 1beb0c853822722d14bfa8acd7d6a49a86bb3560 base 61d983a1728bf54ce8ea6cce6b1e04491fde7138
count 1 (want 1): G0 contract sha256 385ee1ece02198d0a24b831b9bbf185b04aa6cb5688eafd6aee37920761d23d1
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/base_inputs.py
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/context_compiler.py
count 1 (want 1): 27e8a091b584 A	src/aieos_bootstrap/deferred_touch.py
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/evaluation_policy.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_base_inputs.py
count 1 (want 1): 27e8a091b584 A	tests/unit/test_deferred_touch.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_derive.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_policy.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_sources.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_resume_inputs.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (10 of 10 changed paths)
count 10 (want 10): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 10 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-267, commits 1, paths 10, failures 0
count 1 (want 1): deterministic_rule: files 339, changed paths 10, findings 0
count 1 (want 1): OPS-003: files 339, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4666 run, 5 failed, tests from 61d983a1728bf54ce8ea6cce6b1e04491fde7138, src from 27e8a091b5847204176cf12d2d142a3181f16ad3
lines starting FAIL: or ERROR: 5 (want 5, the failing names of the local base-tests run)
count 1 (want 1): FAIL: test_imports_and_names (test_base_inputs.TASK082AC8Purity.test_imports_and_names)
count 1 (want 1): FAIL: test_the_module_is_an_entry_of_the_list (test_evaluation_derive.AC5TheEvidencePathEntry.test_the_module_is_an_entry_of_the_list)
count 1 (want 1): FAIL: test_the_list_is_a_tuple_of_the_paths_of_the_contract (test_evaluation_policy.AC6TheEvidenceDefiningPaths.test_the_list_is_a_tuple_of_the_paths_of_the_contract)
count 1 (want 1): FAIL: test_the_six_entries_follow_the_derive_entry_in_this_order (test_evaluation_sources.AC1TheEntries.test_the_six_entries_follow_the_derive_entry_in_this_order)
count 1 (want 1): FAIL: test_base_inputs_imports_and_attributes (test_resume_inputs.TASK085AC7Modules.test_base_inputs_imports_and_attributes)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4150 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 246 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The comparison of the CI of main after the landing, unedited
```
0d86f1d83cbe4171ef69531f3f282dbb41ba7baf5f7a650ed607086c2fb2e989 *check_main267.sh
tip 27e8a091b5847204176cf12d2d142a3181f16ad3 prefix 27e8a091b584
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"27e8a091b5847204176cf12d2d142a3181f16ad3"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/base_inputs.py
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/context_compiler.py
count 1 (want 1): 27e8a091b584 A	src/aieos_bootstrap/deferred_touch.py
count 1 (want 1): 27e8a091b584 M	src/aieos_bootstrap/evaluation_policy.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_base_inputs.py
count 1 (want 1): 27e8a091b584 A	tests/unit/test_deferred_touch.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_derive.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_policy.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_evaluation_sources.py
count 1 (want 1): 27e8a091b584 M	tests/unit/test_resume_inputs.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (10 of 10 changed paths)
count 10 (want 10): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 10 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 1 (want 1): G0 scope: no task
count 1 (want 1): GOV-003 base tests: no task
count 1 (want 1): G1 build: no task
count 1 (want 1): unit_test: no task
count 1 (want 1): integration_test: no task
count 1 (want 1): property_test: no task
count 1 (want 1): deterministic_rule: no task
count 1 (want 1): OPS-003: no task
count 1 (want 1): static_security_analysis: no task
count 1 (want 1): lint: no task
count 1 (want 1): conformance base run: outcome pass, record conformance-run-
count 1 (want 1): conformance candidate run: a push to main; no candidate run
count 0 (want 0): Ran 
count 0 (want 0): G0 FAIL
count 0 (want 0): FAIL
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```
