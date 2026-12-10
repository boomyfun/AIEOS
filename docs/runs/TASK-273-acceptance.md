TASK-273 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9932, after the decisions D-9915 to D-9931; not the owner's acceptance and not a governor result. Bound to the head dd31b018320da03f41bdc84ff13679eb041b67e1 of the branch task/TASK-273 (one task commit, tree 1169d53c6630892eade05a106d65f674f3cd1e4a, diff sha256 7996fd88576655675fb24096dffe1578b238f217482e1ef7ca24692a4d857144) and to the contract docs/tasks/TASK-273.yaml (sha256 9a04628f90ecc6db3c1bc2b59fa47e9fa36abbbf2640955bcc9c69b419fae332, on main at db241924d1f93af595414cf76be15ea7a3ceae3d, base 1e21ba0b5ad9cf42c997b578a99f52f0e7602353). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-273 trailer MODIFYING two files and adding none: src/aieos_bootstrap/deferred_flow.py (the module docstring only: the third case, the finding of the writer search; numstat +15 -6) and tests/unit/test_deferred_flow.py (the class TASK273Rise with two tests, a purity denylist of 52 names with a docstring that says it is a denylist, the wording of four docstrings; numstat +59 -13; 17 tests in the module). It closes DEF-0205 (the closed-to-open reversal, the held list built without the checker, the denylist and the wording of the flow function) as far as the points below say, as DEF-0158 task (iii). No function body changes. Nothing calls the function yet. gov-AIEOS stays at L1. The specification change-set S (specification 2 revision 30, specification 7 revision 29, rows F149 and F150) preceded the task.

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t273p/t273.diff and of the tip files in the clone t273c/c)
- AC1 (the third case): met. The test of class TASK273Rise builds the log (opening, proof, closing, T1, proof, T2) with batch 1: the item reads closed over the prefix to T1 and open over the whole log; the first batch is {1, 0, 0, 0} and the second {1, 0, 1, 1}; the module docstring states the case and cites specification 7 revision 29. See limit (g) for the first batch.
- AC2 (the held list): met for the test and its docstring; NOT met for the module docstring, (d1). The test pins that a refused record.added that repeats the evidence record_id makes the item read open, with the control log.
- AC3 (the purity denylist): met for the list (the present 20 names plus 32, 52 in all; `read` is not in it because the module binds a local name read; the intersection with the module's names and attributes is empty, command and output below). The docstring says more than the list covers, (d3).
- AC4 (wording): not met in three docstrings, (d4); met for "limit (c) of docs/runs/TASK-268-acceptance.md" in the negative-rise test and for the numstat (docstring lines only).
- AC5 (scope and bytes): met. The task commit modifies the two files of the write set and no other (the commit script read the contract's two hashes and the two numstat pairs by command; the route checked the tree and the diff hash); numstat +15 -6 and +59 -13.
- AC6 (CI of the task branch): met. Both runs success; Ran 4197, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 343, findings 0; five "No issues identified."; "GOV-003 base tests: 4728 run, 0 failed" and no FAIL or ERROR line; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison below is led by the run list of its fetch (the run ids, branch, head and conclusion), unedited.
- AC7 (reviews): below.
- AC8 (records and limits): below.

## Departures
Four, none of which changes a number of the flow function (nothing in the code changed), each fixed by DEF-0207:
- (d1) AC2: the module docstring (deferred_flow.py :1-27) never names specification 2 section 6.2 as the place of the limit; it says only "a stated limit" (decider review F1).
- (d2) the writer finding in the module docstring (deferred_flow.py :21-26): "the product does not forbid it" is false as worded (specification 2 :145 says a record_id is unique and idempotent; records.py :85 only says that uniqueness is not checked); claude_code.judge returns a record and does not write one; the record_id of execute comes from the check it is given, whose default derives it; some derived ids extend an event_id that the caller gives (Haiku #1, #8; decider F9, F10). This sentence is the decision agent's own text (D-9917 B2').
- (d3) the purity docstring (test_deferred_flow.py :256-257) says that the list names what "reads input, a clock, an environment or a process, reaches the interpreter's own objects or changes an attribute"; the list does not cover read_text, now, perf_counter, __mro__, gi_frame, f_globals, __code__ or object.__setattr__ (Haiku #2; decider F8).
- (d4) three test docstrings (test_deferred_flow.py :168, :211-212 and :199): the new reason for the TASK-271 test 1 ("the second record repeats the record_id of the evidence") is wrong (the closing and the drop share deferred-<item>-ended); the new TASK273 test 1 docstring says "a log that the recorder never writes" for a log whose only odd record is a second proof; test (4) says "for the first batch" where the window is the second (Haiku #4, #6; decider F2, F3).

## The reviews
Two read-only reviews of the tip dd31b018320da03f41bdc84ff13679eb041b67e1, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent ae629e511d6442420; brief t273p/review_brief_t273.txt 69b94991e9c1604a79072064077846fd7bb29da98734c5def7752b3609fae8d8; record t273p/review_out_raw_t273_t.txt (8394 bytes, sha256 f35dd32756a179204b0bbe729dd91384a91102eaccd538ca422b9beed6844e6b).
- Review g, the decision-agent review: claude-opus-5-5, agent a8c388912bc2e75bb; brief t273p/review_g_brief_t273.txt 5aad6e951439469683fe8f099801195b26080599c011d5493413c2f26df25ec5; record t273p/review_out_raw_t273_g.txt (10918 bytes, sha256 305d5f521587168247342a7a05407ccaf943e136df626b82ba676d90357e3eac).
- Both found the scope exact (two files), no function body changed, the cited writer-search lines right, the denylist count and the empty intersection right, and each new test failing on the wrong implementations of AC7. Their findings are the departures (d1) to (d4) and the limits (e) to (l) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31). A statement of review g, that no ref task/TASK-273 exists in the repository, is a lookup slip of the reviewer (it cannot read git objects; the ref was read at the acceptance).

## Limits, each "Blocks v0.1: no"
- (a) to (d), copied by script from AC8 of the contract (docs/tasks/TASK-273.yaml :158-160): (a) nothing calls the function; (b) the held list is built without the record checker (specification 2 section 6.2); (c) the purity test is a denylist; (d) the base-tests run was made one module per process.
  Limit (b) is followed by: (the rule of specification 2 section 6.2 counts a refused record; Haiku #3).
- (e) (added at the acceptance) only record.added duplicates are pinned; a reader that builds the held list from record.added alone passes both new tests (decider F4, Haiku #5).
- (f) (added) test 2 pins a refused record before the closing, not the closed-to-open turn (decider F5).
- (g) (added) the first batch of AC1 is asserted on a prefix of the log, the last complete batch of events[:4] (Haiku #10).
- (h) (added) the writer search reads quoted type literals only; it names no pass-through callers (adapter.py :276-287, claude_code_channel.py :71-75, claude_code_hook.py :155); some derived ids extend a caller's event_id (violation.py :93, conformance.py :1358, recovery.py :252, t0.py :138, claude_code_pretool_hook.py :57); a type carried in data (execution.py :318, :379) is not seen (Haiku #7, decider F10).
- (i) (added) the denylist bypasses of decider F8 and Haiku #2 (object.__setattr__, gi_frame, tb_frame, f_globals, __traceback__, __code__, __mro__, __bases__, __setattr__, hash, id, read_text, now, perf_counter, monotonic, today; the console names print, input, breakpoint, help of DEF-0205 (i) are not in the categories of the docstring).
- (j) (added) TASK-271 limit (h) still holds: a plain list of plain dicts.
- (k) (added) DEF-0205's optional AST test (the module without its docstring equals the reviewed form) was not built: docstring-only changes are checked by the numstat and by the reviews.
- (l) (added) the closed-to-open case caused by an accepted (not refused) duplicate from a product writer is a limit of specification 2 section 6.2.
- Carried by DEF-0207: (d1) to (d4), (e), (f), (i), and the wording points of the reviews.

## Notes
- N1: the contract's line 2 says that the contract was assembled by assemble_273.py; the run used assemble_273b.py, a copy that differs only in its TEMPLATE line (D-9922); the claim "computed by command, never typed" holds.
- N2: the decider review's brief said "one import and one def"; the module has two defs (_int_in and flow) as at the base: an error of the brief, not of the product.
- N3: routing notes, each ruled in the decision named: the stale header comments of route_t273m.sh and check_main273.sh (D-9933), the unreleased read-only ls-remote (D-9932), the guard-refused `python -I -c` forms (D-9921, D-9931), the OK-line count of 16 for 13 pin files (D-9932).

## The touched items (contract: DEF-0158 is the item of the task; the touch search named DEF-0158, DEF-0205 and DEF-0206)
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built as far as the function and the reader of the key and their repairs; the printing of the flow line, the DEF-0206 and DEF-0207 work, DEF-0201, and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0205: done. Its points: (f) the closed-to-open case pinned, with a limit for the first batch; (g) kept as the rule of specification 2 section 6.2 and pinned as a limit; (i) the denylist widened with a docstring; the wording items done except (d3) and (d4); the points its reviews found moved to DEF-0207. The Status line changes from open to done and one Log line is appended.
- The new item DEF-0207 is opened by the records commit. DEF-0206 is not claimed (it names the key deferred_flow, not the module); DEF-0201 is not touched.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The AC3 intersection command (t273d/names_intersect_273.py over the ASTs of the module and of the test file) and its output
```
denylist size: 52 distinct: 52
module names and attributes: 55
intersection: []
```

## The writer search (contract line 7)
The script is the one in the contract; its unedited output t273d/writer_search_273b_out.txt has 387 lines, sha256 424ca815223c5904471cf4725a969862353cfd43ba262196d80b8767c99d5526.

## The CI of the task branch (the run list t273p/at_t273_branch/runs.json and check_out_t273.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48465053788,"event":"push","headBranch":"task/TASK-273","headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48465053637,"event":"push","headBranch":"task/TASK-273","headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1","status":"completed","workflowName":"aieos-checks"}]
ids: tip dd31b018320da03f41bdc84ff13679eb041b67e1 contract commit db241924d1f93af595414cf76be15ea7a3ceae3d contract base 1e21ba0b5ad9cf42c997b578a99f52f0e7602353 contract sha256 9a04628f90ecc6db3c1bc2b59fa47e9fa36abbbf2640955bcc9c69b419fae332 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t273p/at_t273_branch/log_48465053637.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1"
count 1 (want 1): "headBranch":"task/TASK-273"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-273 contract commit db241924d1f93af595414cf76be15ea7a3ceae3d base 1e21ba0b5ad9cf42c997b578a99f52f0e7602353
count 1 (want 1): G0 contract sha256 9a04628f90ecc6db3c1bc2b59fa47e9fa36abbbf2640955bcc9c69b419fae332
count 1 (want 1): dd31b018320d M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): dd31b018320d M	tests/unit/test_deferred_flow.py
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
count 1 (want 1): G0 scope: task TASK-273, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 343, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 343, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4728 run, 0 failed, tests from 1e21ba0b5ad9cf42c997b578a99f52f0e7602353, src from dd31b018320da03f41bdc84ff13679eb041b67e1
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4197 tests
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

## The CI of main after the landing (the run list rec273l/at_main273/runs.json and check_out_main273.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48467720943,"event":"push","headBranch":"main","headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48467720929,"event":"push","headBranch":"main","headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1","status":"completed","workflowName":"aieos-checks"}]
tip dd31b018320da03f41bdc84ff13679eb041b67e1 prefix dd31b018320d
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"dd31b018320da03f41bdc84ff13679eb041b67e1"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): dd31b018320d M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): dd31b018320d M	tests/unit/test_deferred_flow.py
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
