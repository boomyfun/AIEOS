TASK-268 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9866, after the decisions D-9857 to D-9865; not the owner's acceptance and not a governor result. Bound to the head 32d9c31da20e89c731085b3b9ea47b1b9019e61e of the branch task/TASK-268 (one task commit, tree c3e084b8716930c87d11932b95137315b31cdd27, diff sha256 d94804354928b7b177149d0cc8e6dbc502c28d2ea43058d1617b6b2f54e648b7) and to the contract docs/tasks/TASK-268.yaml (sha256 567f7c46c73d4e37e4058d5a07bee5f75dc5c6effbf8625abce9f26d4b4afb01, on main at 6b312a33d023c1f9690454934369246941016683, base 6031db82af1939197fffaeeb0f3029f3324aa199). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-268 trailer adding two new files and editing none: src/aieos_bootstrap/deferred_flow.py (74 lines, 4229 bytes: the pure function flow(events, batch, max_rise): the number of accepted tasks of a log, the rise of open deferred items over the last complete batch of accepted tasks and over the incomplete batch after it, and whether the limit is exceeded) and tests/unit/test_deferred_flow.py (195 lines, 11 tests in the classes TASK268Arguments, TASK268Accepted, TASK268Rise, TASK268Cost and TASK268Purity). This is DEF-0158 task (iii) step 1 of 3 (specification 7 revision 27 section 3 "The flow limit", specification 2 revision 29 section 7), both still marked "not built" until a decided revision. Nothing calls the function yet. gov-AIEOS stays at L1.

## The acceptance criteria (the lines are those of the diff t268p/t268.diff and of the tip files in the clone t268c/c; the numbering is that of the contract)
- AC1 (the arguments and the result): met. flow raises ValueError unless events is a list of dicts, batch an int from 1 to 1000 and max_rise an int from 0 to 100000 (a bool is refused: type(value) is int); the result is a dict with exactly the keys accepted_tasks, batch, max_rise, last_complete, so_far and exceeded (the key is accepted_tasks, not accepted, because of OPS-003: see limit (p)). Tests: TASK268Arguments, 1 test. See limit (o) for the strict type checks.
- AC2 (the accepted tasks): met. An event counts only if its type is decision.acceptance, its payload is a dict whose next_task_state is the str ACCEPTED and its task_id is a non-empty str; a task id counts once, at its first such event; an event whose event_id is a str that an earlier event has is passed over. Tests: TASK268Accepted, 2 tests.
- AC3 (the rise): met. With batches of batch accepted tasks in the log's order, the start of a batch is the open count at the last acceptance before the batch (0 for the first batch); its end is the open count at the batch's last acceptance plus the ids that read as dropped there and did not read as dropped at the previous batch's last acceptance (the set rule, so that a drop never lowers the rise); the rise is end minus start; an accepted limit is in no number; last_complete is None when fewer than batch tasks were accepted, else the last complete batch as {accepted_tasks, start, end, rise}; so_far is None when the accepted tasks are a multiple of batch, else the same keys for the acceptances after the last complete batch; only the last complete batch and the incomplete batch after it are computed. Both reviews and the decision agent's own reading traced every case (no acceptance, fewer than a batch, exactly a batch, a batch and one, two batches, repeated event_id, repeated task, another state, an item opened and closed in a batch, an item dropped in a batch, an item dropped in an earlier batch, an accepted limit, a closing whose evidence comes later). Tests: TASK268Rise, 6 tests. See limits (j) to (l).
- AC4 (the limit): met. exceeded is true exactly when last_complete is not None and its rise is greater than max_rise (equal is not exceeded); so_far never makes it true; with no accepted task accepted_tasks is 0, last_complete and so_far are None and exceeded is false. Tests: TASK268Accepted and TASK268Rise. See limit (l) for the untested negative rise.
- AC5 (cost and purity): met. read_items is called at most three times whatever the number of acceptances (the cache is keyed by the acceptance count; count 0 reads nothing; one de-duplication pass and one positions pass, so O(N)); the events given are not changed; the module imports exactly aieos_bootstrap.deferred_items and names no clock, file, process or environment; the purity test checks the exact import set and the forbidden names and attributes. Tests: TASK268Cost, 1 test, and TASK268Purity, 1 test. See limit (l) for what the purity test does not catch.
- AC6 (scope and bytes): met. The task commit adds the two files of the write set and no other, with the bytes tried in the scratch clone t268c/c (the commit script read the contract's two hashes by command and checked the clone's bytes, the working files, the files' absence at the base and the committed blobs); numstat as the contract states: 74 0 and 195 0; the tree of the task commit equals the clone's tree plus the contract.
- AC7 (CI): the runs of the task branch (in the comparison below), both success; Ran 4161, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 341, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4683 run, 0 failed"; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC8 (reviews): below.
- AC9 (records and limits): below.

## The reviews
Two read-only reviews of the tip 32d9c31da20e89c731085b3b9ea47b1b9019e61e, each in its own instance and without sight of the other; each prompt is one sentence that points at a brief file, and each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5 (every model field of its assistant records is claude-haiku-5-5); brief t268p/review_brief_t268.txt b9dd15e58f73f52c4688e819a1f9b11af856377866a1823f11bc145c300b0d8c; record t268p/review_out_raw_t268_t.txt (6668 bytes, sha256 2e35502218b957de871b5f83cb00eaebf16407f1a3aaa286a744467fdb4a7334). An Opus advisor tool was offered to this reviewer (its transcript carries advisorModel claude-opus-5-5); it was not used: every tool_use of the transcript is Read, Glob, Grep or the SubagentHandback, there is no server_tool_use block and no advisor call (D-9854 condition 3, checked again at D-9865).
- Review g, the decision-agent review: claude-opus-5-5; brief t268p/review_g_brief_t268.txt c2ec6e0490854d13cb62071cc1ccd8ac76d509933e924b02dfbe9efcadee49e3; record t268p/review_out_raw_t268_g.txt (8245 bytes, sha256 a7580aab41998213e249bfad4407e49356d51df8ac9b7fdf9917ca6a35372eb3). The same advisor tool was offered and not used.
- Both found the scope exact, the ranges those of specification 2, the cost bound and OPS-003 met, and no behaviour defect; the findings are the limits (j) to (p) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) Nothing calls the function: the reader of the key, the status lines and the finding are TASK-269 and TASK-270.
- (b) At most three calls of read_items over prefixes of the log: O(N).
- (c) A rise may be negative and a negative rise never exceeds.
- (d) The count reads the log only (the files under docs/Deferred are not read).
- (e) An acceptance event whose task_id is not a non-empty str is not counted.
- (f) The first batch starts at the start of the log.
- (g) A closing whose evidence record comes later in the log turns an item that read as dropped at an earlier prefix into a closed one at a later prefix (the prefix rule), and the set rule then counts it as no drop.
- (h) If TASK-270 makes execution.py import deferred_flow, the closure test of DEF-0154 requires EVIDENCE_DEFINING_PATHS to grow and that task is critical.
- (i) The base-tests run was made one module per process.
- (j) The reversal of (g) (review g, finding 3b): an item that reads as closed at the previous boundary can read as dropped at this one, when its closing's evidence stops holding at the later prefix (the evidence needs exactly one held record with that record_id over the whole prefix, so a second record with the same record_id is needed); the set rule then counts it as a rise of 1 although its drop record lies before the previous boundary. It over-counts and never under-counts. The recorder does not write such a log (specification 7 line 51). Not tested. Carried by DEF-0202.
- (k) The reading of specification 7 line 58, "the items that a dropped record ended after the previous batch's last acceptance": the code reads each item's state at the end prefix, as the item reader gives it, so that in review t's example (a closing with its evidence inside the batch, then a drop that the reader refuses as not an open item) the answer is 0, which is what the specification's own prefix rule gives (a closing's evidence is looked for in that prefix only). The specification's wording is to be aligned in the decided revision that changes its "not built" marks, which must state the set rule and limit (j) in place of "a dropped record ended". Not tested; the test is carried by DEF-0202.
- (l) Test gaps (reviews t and g, and the acceptance's own reading): no test of a negative rise (an implementation that clamps the rise to 0 or compares its absolute value would pass every test, so limit (c) is untested); no test of an item opened and dropped inside one batch (it adds 1, as the specification says, "a drop never lowers it", and the code does it); no test of (j) or (k); max_rise False is not in the list of bad values (it is refused by the code and True is tested); the purity test is a name denylist (it does not name getattr, globals, __builtins__, compile, input, breakpoint, vars, or access through deferred_items.records). Carried by DEF-0202.
- (m) The test fixtures give closing() and drop() of one item the same record_id (deferred-<item>-ended): the recorder refuses a second record of one id (specification 7 line 51), so such a log cannot exist; the item reader does not key items on record_id, so no result is affected. Carried by DEF-0202.
- (n) Docstrings: the module docstring (src/aieos_bootstrap/deferred_flow.py lines 6-7; t268.diff :12-13) leaves out the non-empty str task_id and the event_id de-duplication of the accepted-task definition; the test docstring of the case x7 (tests/unit/test_deferred_flow.py lines 87-89; t268.diff :173-175) describes it as a later state where it is a repeat of a counted task; deferred_flow.py lines 10-12 (t268.diff :16-18) state the set rule, not the specification's wording. Carried by DEF-0202.
- (o) The type checks are strict: type(...) is list and type(...) is dict refuse list and dict subclasses, where AC1 says "a list of dicts". The caller (TASK-270) must pass plain lists and dicts.
- (p) Departures of the route, each ruled harmless in the decision named (amendments 1 to 3 are those of D-9859, read back at D-9860 :44-46): the first trial root and the unused roots t268, t268b and t268r; the first root's module failed the OPS-003 rule on the result key accepted, which was renamed accepted_tasks in a new trial root t268c, whose contract assembler is assemble_268c.py (the key is accepted_tasks because of OPS-003, D-9860 :62, amendment 3); a failed sha256sum -c from another folder because the pins held relative names (amendment 1); a refused python --version, replaced by a script file run under timeout, and an Edit of the worker's own new test file to restore its word-for-word form (amendment 2); a retyped-hash slip written down and checked by command (D-9860 slip f) and a count by grep instead of a whole Read (D-9860 slip d); a grammar blemish "(1 tests)" in AC1 of the contract (D-9861); the brief's pointer "about line 59" for specification 7's flow-limit bullet, which is at line 58 (D-9865); the script producer_check_t268.py that D-9864 did not name, ruled at D-9865 to meet D-9854 condition 3 in substance (the decision agent re-checked by grep: no advisor call, no server_tool_use, tool names only Read, Glob, Grep and SubagentHandback); at the acceptance (D-9866): two scratch script copies made by a wrong sed and left unused (check_main268.sh, which merged two lines, and commit_records_268.sh, which named the folder rec268p; neither is ever run), a header comment of route_t268m.sh that keeps a leftover fragment and says "ten paths" (comment text only), the unedited diffs of the landing and records scripts against their twins not brought as D-9865 condition 4 asked (the decision agent read each file whole and the twins), and the five errors of the first record drafts (the numbering of the contract's criteria, line numbers of the diff cited as file lines, the name assemble_268c.py, an unsupported departure, a script name), fixed in new draft files before the assembler ran.

## The touched items (contract line 7: DEF-0158 is the item of the task and the only open item that names a file of the write set)
Found by the contract's word search over docs/Deferred at the base_commit (status open, the file's name without .py as a word in the item's text): DEF-0158 alone.
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) step 1 of 3 is built (the function); the reader of the key deferred_flow (TASK-269), the status lines and the finding (TASK-270), the DEF-0202 and DEF-0201 tests, and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- The new item DEF-0202 (the test gaps and the wording of the flow function, limits (j), (l), (m) and (n); limit (k) is carried by its text, the specification alignment by the DEF-0158 Log line) is opened by the records commit. DEF-0201 is not touched (the write set holds neither context_compiler.py nor base_inputs.py and nothing reads the field deferred_items).

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open: the reader and the lines (tasks TASK-269 and TASK-270) and the approval warning (task (iv)) remain.

## The comparison of the task branch CI, unedited
```
6d750a8177ad50179a9368c47193482a313f617e9d72fcdb89654d15eb51e55a *check_task268.sh
ids: tip 32d9c31da20e89c731085b3b9ea47b1b9019e61e contract commit 6b312a33d023c1f9690454934369246941016683 contract base 6031db82af1939197fffaeeb0f3029f3324aa199 contract sha256 567f7c46c73d4e37e4058d5a07bee5f75dc5c6effbf8625abce9f26d4b4afb01 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t268p/at_t268_branch/log_48379421580.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"32d9c31da20e89c731085b3b9ea47b1b9019e61e"
count 1 (want 1): "headBranch":"task/TASK-268"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-268 contract commit 6b312a33d023c1f9690454934369246941016683 base 6031db82af1939197fffaeeb0f3029f3324aa199
count 1 (want 1): G0 contract sha256 567f7c46c73d4e37e4058d5a07bee5f75dc5c6effbf8625abce9f26d4b4afb01
count 1 (want 1): 32d9c31da20e A	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): 32d9c31da20e A	tests/unit/test_deferred_flow.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-268, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 341, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 341, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4683 run, 0 failed, tests from 6031db82af1939197fffaeeb0f3029f3324aa199, src from 32d9c31da20e89c731085b3b9ea47b1b9019e61e
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4161 tests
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
2a4e5ec3d8b4f051c996772a2c0c15261995e99c039d776581bfeaf16e8d9ac9 *check_main268b.sh
tip 32d9c31da20e89c731085b3b9ea47b1b9019e61e prefix 32d9c31da20e
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"32d9c31da20e89c731085b3b9ea47b1b9019e61e"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 32d9c31da20e A	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): 32d9c31da20e A	tests/unit/test_deferred_flow.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (2 of 2 changed paths)
count 2 (want 2): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 2 changed paths are owner-kept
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
