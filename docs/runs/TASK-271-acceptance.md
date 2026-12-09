TASK-271 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9898, after the decisions D-9889 to D-9897; not the owner's acceptance and not a governor result. Bound to the head 05c7959451dd1851e806c41197835893f19a8492 of the branch task/TASK-271 (one task commit, tree 6feb791f5508ac2b39ad13a1adfb72056f2fa09d, diff sha256 68818a2139bdadc99a9cd576d19637c1d0b8b7be5a8e0cb695eeb7d11e491595) and to the contract docs/tasks/TASK-271.yaml (sha256 c774d6f5d55cdbc011ff3969f7559a833e7086154f382ed487fbb67383a97837, on main at 9c15213d72e196e571c49e5dc82e0dfe0a5fc15c, base 33a4e3aa081e585dc3d713b6d80558d739396eda). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-271 trailer MODIFYING two files and adding none: src/aieos_bootstrap/deferred_flow.py (79 lines; numstat +17 -12; the MODULE DOCSTRING only: its code is not changed) and tests/unit/test_deferred_flow.py (236 lines; numstat +50 -9; 15 tests in the classes TASK268Arguments, TASK268Accepted, TASK268Rise, TASK268Cost, TASK268Purity and TASK271Rise). It closes DEF-0202 (the test gaps and the wording of the flow function) as DEF-0158 task (iii), under specification 7 revision 28 section 3 "The flow limit" (decided by D-9889 with the row F148; the "not built" marks of the specifications that this task does not touch stay). Nothing calls the function yet. gov-AIEOS stays at L1.

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t271p/t271.diff and of the tip files in the clone t271ec/c)
- AC1 (the four new tests): met. TASK271Rise: (1) an item opened, closed with its evidence holding and dropped (the drop refused while the closing holds), then a second record that takes the record_id that the closing names as its evidence: closed at the first boundary (rise 0, end 0) and dropped at the second (start 0, end 1, rise 1); (2) a closing with its evidence in the batch and a drop that the item reader refuses: closed, start 0, end 0, rise 0; (3) a negative rise: start 1, end 0, rise -1 and exceeded False (a clamp or an absolute value fails it); (4) an item opened and dropped inside one batch: dropped, start 0, end 1, rise 1. Tests (1), (2) and (4) also assert the item's state through deferred_items.read_items (four assertions, two in test (1)). Traced by both reviews and by the decision agent against deferred_flow.py :58-79 and deferred_items.py :46-83; each named wrong implementation (a reader of the records between two boundaries, a clamp, an absolute value, one that does not count a drop inside one batch) fails a named assertion. Tests: TASK271Rise, 4 tests.
- AC2 (the lists and the docstrings of the existing tests): met. False is in the bad values of batch and of max_rise; the purity denylist gains getattr, globals, __builtins__, compile, input, breakpoint, vars and records and its docstring says that it is a denylist and not a proof of purity; the docstring of the test of the accepted states lists its cases; the module docstring of the test file cites specification 7 revision 28. None of the added names occurs in the module. See limit (i).
- AC3 (the module docstring and no change of code): met. The docstring names specification 7 revision 28, states the non-empty str task_id and the event_id de-duplication, words the end count as the set rule and states the two cases of reading over each prefix. The diff has one hunk in deferred_flow.py, and it is the docstring. The AST of the module without its docstring equals that of the base: ast_equal_271.py printed EQUAL against the draft t271p/deferred_flow.py, and, because that script reads the draft and not the commit, the committed blob (git show of the tip) was written to t271p/committed_deferred_flow.py and compared with the draft at the acceptance: cmp printed nothing and both sha256 are equal (dab0bbde7d40b48fdab8324dbb4a2f0ac400fe80bf2640c863b29b37b23b6142).
- AC4 (point (7) of DEF-0202 withdrawn): met in substance; its stated reason corrected (note N1). The shared id deferred-<item>-ended of a closing and of a drop is the form that records.py:1116-1118 requires for both, a drop with another id is refused by the record checker and so ignored by the item reader (deferred_items.py :65-67; the first trial showed it: two existing tests failed), and the fixtures closing() and drop() are unchanged: no change.
- AC5 (scope and bytes): met. The task commit modifies the two files of the write set and no other, with the bytes tried in the scratch clone t271ec/c (the commit script read the contract's two hashes and the two numstat pairs by command and checked the clone's bytes, the working files, the base files, the staged numstat and the committed blobs); numstat +17 -12 and +50 -9; the tree equals the clone's tree plus the contract.
- AC6 (CI of the task branch): met. Both runs success; Ran 4185, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 343, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4714 run, 0 failed"; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC7 (reviews): below.
- AC8 (records and limits): below. The words of AC8 (c) in the contract and the reason given in AC4 are incomplete or miswritten (both reviews); the limits and the note stated here govern.

## Departures
None new. The wording defects of the contract (AC4's reason, AC8 (c)) are notes N1 and N2 below, not departures of the code.

## The reviews
Two read-only reviews of the tip 05c7959451dd1851e806c41197835893f19a8492, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5 (every model field of its assistant records is claude-haiku-5-5); brief t271p/review_brief_t271.txt 924d0c951860e4be97568c57fbd07de62214417d81f08aee565cf119d1c0b3a2; record t271p/review_out_raw_t271_t.txt (8230 bytes, sha256 7b857bc1dc213b3a8df2d2e6be29fcf7919474de62f47798221d9b703cf2d1dc). An Opus advisor tool was offered to this reviewer; it was not used (D-9854 condition 3, D-9865; checked at D-9898).
- Review g, the decision-agent review: claude-opus-5-5; brief t271p/review_g_brief_t271.txt e17dcadf8db10c1563da16eddf21b59bed436139a521ccb4872293ba228ef9eb; record t271p/review_out_raw_t271_g.txt (8656 bytes, sha256 96f8a0c0f838c25fe38081a29d2dde1e3e6654bc4892b2ffc8360764b21817cc). The same advisor tool was offered and not used.
- Both found the scope exact, the function body identical to the base, the four tests right against the item reader, the state assertions right, the withdrawal of point (7) right as to records.py and the item reader, OPS-003 clean and the added denylist names absent from the module. Their findings are the limits (c), (f), (g), (h) and (i) below and the items of DEF-0205. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) Nothing calls the function.
- (b) The printing of the flow line is TASK-272's at the earliest.
- (c) (corrected) The set rule counts an item that read as closed at one boundary and reads as dropped at the next as a rise of 1. That needs a record that takes the record_id that the closing names as its evidence. The deferred recorder never writes such a record, but any writer of the log can (a tool or CI record; specification 7 line 59). The closing-and-drop logs of tests (1) and (2), and of the TASK-268 test of the closing whose evidence comes later (test_deferred_flow.py :130-136), are logs that the recorder never writes either (TASK-268 limit (m)).
- (d) The purity test is a denylist (see (i)).
- (e) The base-tests run was made one module per process.
- (f) (new) The prefix rule also turns closed into OPEN with no drop at all: log(opening, proof, closing, 'T1', proof, 'T2') with batch 1 gives, in the second batch, start 0, end 1 (the open count), rise 1. No test pins it and specification 7 line 58 names only closed to dropped.
- (g) (new) The evidence's held list (deferred_items.py :46-51) is built from every event of the four record payload types (records.py :148) whose payload has a str record_id, without the record checker; a refused record, or such an event that carries the evidence's id, stops the evidence from holding. Whether product events of those types carry a record_id is not checked.
- (h) (new, TASK-268 limit (o)) Only a plain list of plain dicts is accepted: subclasses are refused (deferred_flow.py :33, type(events) is list).
- (i) (new) The denylist does not see setattr, delattr, hasattr, dir, locals, exit, quit, help, __dict__, __class__, __globals__, __subclasses__, assignments into the imported module, calls through objects that read_items returns, code run at import, or deferred_items.__dict__['records']. Its docstring's categories omit the console names (print, input, breakpoint) and say "the item records" for the module records; the import check is an exact whitelist, which the docstring does not say.
- Carried by DEF-0205: (f), (g), (i) and the notes N2 and N3.

## Notes
- N1: AC4 and the text of D-9891 say that the premise of point (7) "was wrong". The premise ("the recorder would refuse the shared id") is TRUE (deferred_item_record.py :10-12 refuses a record_id that any record of the log already holds and a drop of an item that is not open; specification 7 line 51: the recorder never writes a second record of one id). What was wrong is the REMEDY: a drop with its own id is refused anyway by the record rule (reason form) and ignored by the reader. The fixtures closing() and drop() model a log that the recorder never writes (TASK-268 limit (m)); records.py :85 (uniqueness not checked) is what lets the checker accept such a log. Point (7) is answered "no change".
- N2: wording items, carried by DEF-0205: deferred_flow.py :4 "Nothing calls it yet: the status lines are a later task" leaves out the line of `aieos approve` that specification 7 line 58 also lists as not built; the docstrings of tests (1) and (2) do not say that their logs are logs the recorder never writes; the docstring of test (4) says "did not read as dropped at the previous boundary", loose for the first batch; the docstring of test (3) names "TASK-268 limit (c)" without the record; the purity docstring says "listed here" and the list is in the code.
- N3: a clamp applied only INSIDE the exceeded comparison (max(rise, 0) > max_rise) passes test (3); it gives the same answer for every max_rise from 0 to 100000: it is not a defect.
- N4: the briefs name S\t271p\ast_equal_271.py without defining S (the full path occurs earlier in the same paragraph); accepted at D-9897; no reviewer reported it as an obstacle.
- N5: the AST check was first run against the draft; the committed blob was compared with the draft at the acceptance (AC3).
- N6: the push of the branch (D-9897 (4B)) stopped once at the route's own read-only ls-remote with "Empty reply from server" (a transient network failure before the push line; nothing was pushed) and was re-run once by the decision's amendment 1 (the SubagentHandback at line 174 of agent-a251b68b0538edbe1.jsonl); the re-run passed.
- N7: routing notes, each ruled harmless in the decision named: the stop at the first trial (D-9891), the corrected template wording (D-9893), a reverse check whose own command was wrong and was stopped (D-9896 amendment 1), and the form-check deviation of D-9894 (D-9895 ruling (2)).

## The touched items (contract line 7: DEF-0158 is the item of the task; the touch search named DEF-0158, DEF-0202 and DEF-0204)
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built as far as the function, its reader and their repairs; the status lines and the printing of the flow line (TASK-272 at the earliest), the DEF-0201 work and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0202: done. Its points: (1) the reversal of the prefix rule: a test that pins a rise of 1 (test (1)); (2) the case review t gave (limit (k) of TASK-268): test (2); (3) a negative rise: test (3); (4) an item opened and dropped inside one batch: test (4); (5) False: the bad lists; (6) the purity denylist: widened (limit (i)); (7) the drop fixture's own record_id: answered "no change" (N1); (8) the docstrings: done. The choice of DEF-0202's first point between the set rule and reading the records was decided by specification 7 revision 28 (D-9889, on the base): the set rule stays. The Status line of DEF-0202 changes from open to done and one Log line is appended.
- DEF-0204 is not touched (flow_limit.py is not in the write set; the touch search matched it only by the words of the key). DEF-0201 is not touched.
- The new item DEF-0205 is opened by the records commit.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The comparison of the task branch CI, unedited
```
7273280f4873aebf0a8e7c2787ee115a69e05ca1bcecf1fe12b1b0e53be8d433 *check_task271.sh
ids: tip 05c7959451dd1851e806c41197835893f19a8492 contract commit 9c15213d72e196e571c49e5dc82e0dfe0a5fc15c contract base 33a4e3aa081e585dc3d713b6d80558d739396eda contract sha256 c774d6f5d55cdbc011ff3969f7559a833e7086154f382ed487fbb67383a97837 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t271p/at_t271_branch/log_48430774571.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"05c7959451dd1851e806c41197835893f19a8492"
count 1 (want 1): "headBranch":"task/TASK-271"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-271 contract commit 9c15213d72e196e571c49e5dc82e0dfe0a5fc15c base 33a4e3aa081e585dc3d713b6d80558d739396eda
count 1 (want 1): G0 contract sha256 c774d6f5d55cdbc011ff3969f7559a833e7086154f382ed487fbb67383a97837
count 1 (want 1): 05c7959451dd M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): 05c7959451dd M	tests/unit/test_deferred_flow.py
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
count 1 (want 1): G0 scope: task TASK-271, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 343, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 343, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4714 run, 0 failed, tests from 33a4e3aa081e585dc3d713b6d80558d739396eda, src from 05c7959451dd1851e806c41197835893f19a8492
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4185 tests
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
6635664bb9e8870d36df37bf37cee43f6989538dfde9d2a4ed04aba78c437e21 *check_main271.sh
tip 05c7959451dd1851e806c41197835893f19a8492 prefix 05c7959451dd
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"05c7959451dd1851e806c41197835893f19a8492"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 05c7959451dd M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): 05c7959451dd M	tests/unit/test_deferred_flow.py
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
