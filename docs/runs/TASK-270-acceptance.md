TASK-270 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9886, after the decisions D-9879 to D-9885; not the owner's acceptance and not a governor result. Bound to the head 7df0454778d97938753eabe1e4e05518590512f0 of the branch task/TASK-270 (one task commit, tree 24ad576c30d696e6d3a2d8cc1dbb7dcf8d3912a9, diff sha256 6d10fa34f24cd0f9d87eff2204a03c072392abe5d6d7715f81332fd4e1923846) and to the contract docs/tasks/TASK-270.yaml (sha256 5529a365242fff4228c589cd5c0994de29ffd0fbfa911dd871af9234dfde8c23, on main at f348fa8e55ba8601f9c6bc08f02badc90a0c89d5, base d830cf4dd6fba74ccfa19b76aaa49dd29c46e149). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-270 trailer MODIFYING two files and adding none: src/aieos_bootstrap/flow_limit.py (191 lines; numstat +61 -26) and tests/unit/test_flow_limit.py (400 lines; numstat +174 -17; 20 tests in the classes TASK269Arguments, TASK269Form, TASK269Ranges, TASK269Defaults, TASK269Purity, TASK270Shape and TASK270Forms). It closes DEF-0203 (the departure d1 of the acceptance of TASK-269, and the other forms of the key, the whitespace rule, the findings of the read and the test gaps named there), as DEF-0158 task (iii) between the reader and the status lines (specification 2 revision 29 section 7, the key deferred_flow; specification 7 revision 27 section 3 "The flow limit"), both still marked "not built" until a decided revision. Nothing calls the reader yet. gov-AIEOS stays at L1.

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t270p/t270.diff and of the tip files in the clone t270c/c)
- AC1 (the shape of the base read): met. read_flow_limit gives refused, both defaults and the one finding "read: result shape" for an answer of read_policy_text that is not a dict of exactly the keys result, text and findings, with result one of present, absent or refused, text a str and findings a list (flow_limit.py :173-175 and :183-184); the tests cover a present answer with no text, with a text that is 5, bytes or None, and a fourth key on a present, an absent and a refused answer, and the good answers are read as before. A consequence that follows from the words of AC1 but is not in its list of examples: an ABSENT or REFUSED answer with a text that is not a str is now refused too (for example {"result": "absent", "text": None, "findings": []} gave default before and gives refused now); the real read cannot give such an answer. Tests: TASK270Shape, 3 tests. This closes departure d1 of the acceptance of TASK-269.
- AC2 (the other forms of the key): met. A line that names the key (its text before the first colon, with the two quote characters and every whitespace character removed, is deferred_flow; the whole line when it has no colon) and is not the one exact key line gives error, both defaults and the one finding (_names_key, :114-116, runs before the block append, :142-148): a space before the colon, a quoted key, an indented key, a key led by a no-break space, a CR, no colon, a nested key, a key inside a block scalar, a key after a good block; a list item, a key that only starts or ends with the name and a comment line do not name the key and give default. Tests: TASK270Forms, 3 tests (one of them is the whitespace test of AC3; note N2).
- AC3 (the whitespace rule): met. A line is skipped only when it holds only ASCII spaces or its text after the leading ASCII spaces starts with # (:110-111); any other whitespace character is a line of its own (:144-145): inside the block it gives error, after a complete block it is ignored, with no key it changes nothing. Tests: TASK270Forms (the whitespace test).
- AC4 (the findings of the read and the docstring): met. A refused read with no findings gives "read: refused", with findings that are not all str the str ones are kept (:189), an Exception of the read gives "entry: <type name>" (:190-191), and the out-of-form finding is never added on the refused path; the module docstring (:22-38) and FLOW_GRAMMAR (:65-81) state this and AC2 and AC3 and are equal line for line, which the purity test checks by equality. Tests: TASK270Shape (the findings test).
- AC5 (the purity test and the test docstrings): met as worded. The purity test reads the source by flow_limit.__file__, checks the exact imports, no global or nonlocal statement, that the module level holds only the docstring, imports, assignments of constants (tuples of constants and re.compile of constants included) and defs, forbids the names and attributes it lists (getcwd, listdir, read_bytes, check_output, scandir, walk and getpid added) and compares FLOW_GRAMMAR with ast.get_docstring; a second test checks that no result is shared between calls; the docstring of the test of the other shapes lists all its cases. Tests: TASK269Purity, 2 tests (note N3). See limits (j) and (k).
- AC6 (scope and bytes): met. The task commit modifies the two files of the write set and no other, with the bytes tried in the scratch clone t270c/c (the commit script read the contract's two hashes and the two numstat pairs by command; it checked the clone's bytes, the working files, the base files, the staged numstat and the committed blobs); numstat as the contract states: 61 26 and 174 17; the tree of the task commit equals the clone's tree plus the contract.
- AC7 (CI): the runs of the task branch (in the comparison below), both success; Ran 4181, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 343, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4707 run, 0 failed"; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below.
- AC8 (reviews): below.
- AC9 (records and limits): below. The words of AC9 (c), (d) and (f) in the contract are incomplete or misworded (both reviews); the limits stated here govern (note N4).

## Departures
None new. Departure d1 of the acceptance of TASK-269 is closed by AC1 (TASK270Shape).

## The reviews
Two read-only reviews of the tip 7df0454778d97938753eabe1e4e05518590512f0, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as read from the file, and each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5 (every model field of its assistant records is claude-haiku-5-5); brief t270p/review_brief_t270.txt ad18e67b153f9af9e3647b5e4fe485407c5d6a85628182f612622effdf0bc080; record t270p/review_out_raw_t270_t.txt (7716 bytes, sha256 10b94d18a0a8c789b2e84a0d1ddca180a0328fa6dfdd1fd5214bddb1543c4597). An Opus advisor tool was offered to this reviewer; it was not used (D-9854 condition 3, D-9865; checked at D-9886).
- Review g, the decision-agent review: claude-opus-5-5; brief t270p/review_g_brief_t270.txt 1ac574d1ebe82d7117afb110af5b96854b82d99059bc0ff363892cba4eaa467d; record t270p/review_out_raw_t270_g.txt (10180 bytes, sha256 60295254031423b7cbcab10eb56da472985e9779975177dff6eb9a0a8e129b4a). The same advisor tool was offered and not used.
- Both found the scope exact (two files, both modified, every hunk mapped to AC1 to AC5), OPS-003 clean, every patch of read_policy_text restored in a finally, no Exception reaching the caller, and FLOW_GRAMMAR equal to the docstring. Their findings are the limits (c), (d), (f), (i), (j), (k) below and the items of DEF-0204. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) Nothing calls the reader.
- (b) The printing of the finding is TASK-272's at the earliest.
- (c) (extended) A nested key named deferred_flow, or such a line inside a block scalar of another key, reads as out of form. So do other keys whose name holds whitespace or a quote inside or at its ends (`deferred _flow:`, `deferred"_flow":`, `" deferred_flow":`, `'deferred_flow ':`) and a plain-scalar continuation line `  deferred_flow`: a false finding with the defaults, never a block.
- (d) (extended) On the read path a CR, a tab or another control character anywhere in the policy file refuses the whole read before the grammar (a CRLF file included); so do a byte-order mark, U+2028 and U+2029, text that is not UTF-8 and text over the size cap (claude_code_shell_allow.py :77, :169-181).
- (e) A BaseException of the base read passes.
- (f) (corrected) A line led by a whitespace character other than the ASCII space that follows a complete block ends the block. It is ignored, unless it names the key, which gives error; and every indented line after it is ignored too, so a third block line written after it is not seen and the result is set with no finding (for example "deferred_flow:\n  batch: 5\n  max_rise: 0\n\t\n  max_rise: 99999\n" gives set 5 and 0). A no-break space passes the read path; a tab or a CR is refused there.
- (g) The flow-map form is not read.
- (h) The base-tests run was made one module per process.
- (i) (new) Forms that a YAML reader would take as the key deferred_flow give default with no finding: `? deferred_flow`, `!!str deferred_flow:`, `&a deferred_flow:`, a quoted key with an escape, a top-level flow map, and the key in a later document after `---`; so do look-alike or invisible characters in the name (U+200B, a Cyrillic letter). The reading of the grammar is stated; the "one finding" of specification 2 line 232 is not met for these forms.
- (j) (new) The purity test is a denylist: it does not see vars(), __dict__, state kept on a function, check_call, write_text, a clock call other than those listed, and its docstring claims more than its list covers.
- (k) (new) Test gaps: the no-shared-result test does not cover the default result; the types of text and findings are tested only for present answers; no test pins the removal of whitespace and quotes INSIDE the key name (a strip-based implementation passes all of TASK270Forms); no test gives a refused answer whose text names the key out of form.
- Carried by DEF-0204: (i), (j), (k), the corrected behaviour of (f), and the wording items of N5.

## Notes
- N1 (D-9882): AC2 says "the quote characters" and "its text before the first colon"; the module's own wording (the two characters " and ', the whole line when there is no colon) governs.
- N2 (D-9882): the class counts of AC1 and AC2 include the AC4 findings test and the AC3 whitespace test.
- N3 (D-9882): the class TASK269Purity of AC5 holds the TASK-270 behaviour test (no result shared between calls).
- N4: the contract's AC9 (f) and the module docstring's limit at flow_limit.py :48 are misworded; the limit (f) above is the correct statement; the docstring is carried by DEF-0204.
- N5: minor wording items, carried by DEF-0204: no type check of the result of the read (a non-str that compares equal to "present" is accepted, and one whose __eq__ raises gives "entry: <type name>"); the docstring of test_the_other_forms_of_the_key_are_out_of_form omits the case "after a good block" and the docstrings of the next tests omit some cases; flow_limit.py :15 says "read: refused" when the read has none, and the fallback also applies when no finding is a str; :30 lists "a second key line" among the lines "not the one exact key line" but it is caught by the seen check; str.isspace also accepts U+001C to U+001F.
- Routing notes (each ruled harmless in the decision named): the conditions of the decision agent that said "64 lines" for the check script and "lines 1 and 24" for the brief difference were its own counting slips (D-9883, D-9885); the stale word "AC4 hash" in a die text of the commit script was written "AC6 hash" in the TASK-270 copy (D-9885); a Python check of the briefs was first written as a heredoc and refused by the guard before it ran, then written to a file (D-9885); the folder t270r named as new by D-9886 already existed, the drafts went to rec270l (D-9886 amendment 2); cp99.md has 8 lines, not 9 (D-9886 amendment 1).

## The touched items (contract line 7: DEF-0158 is the item of the task; DEF-0203 is the other open item that names a file of the write set)
Found by the contract's word search over docs/Deferred at the base_commit: DEF-0158 and DEF-0203.
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built as far as the reader and its repair; the status lines and the printing of the finding (TASK-272 at the earliest), the DEF-0201 and DEF-0202 work and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0203: done. Each of its points is built: the departure d1 (AC1), the reading of the other forms of the key in the direction it gave (AC2), the rule for Unicode whitespace (AC3), the words of the findings and the docstring (AC4), the purity test and the test docstring (AC5). The forms beyond that direction, and the gaps both reviews found, are in the new item DEF-0204, which the records commit opens. The Status line of DEF-0203 changes from open to done and one Log line is appended.
- DEF-0201 and DEF-0202 are not touched (the write set holds none of their modules).

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The comparison of the task branch CI, unedited
```
49090194def553ab02656616c09ad210cb17a690740972555237a16c134a3fbc *check_task270.sh
ids: tip 7df0454778d97938753eabe1e4e05518590512f0 contract commit f348fa8e55ba8601f9c6bc08f02badc90a0c89d5 contract base d830cf4dd6fba74ccfa19b76aaa49dd29c46e149 contract sha256 5529a365242fff4228c589cd5c0994de29ffd0fbfa911dd871af9234dfde8c23 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t270p/at_t270_branch/log_48411980281.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"7df0454778d97938753eabe1e4e05518590512f0"
count 1 (want 1): "headBranch":"task/TASK-270"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-270 contract commit f348fa8e55ba8601f9c6bc08f02badc90a0c89d5 base d830cf4dd6fba74ccfa19b76aaa49dd29c46e149
count 1 (want 1): G0 contract sha256 5529a365242fff4228c589cd5c0994de29ffd0fbfa911dd871af9234dfde8c23
count 1 (want 1): 7df0454778d9 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): 7df0454778d9 M	tests/unit/test_flow_limit.py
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
count 1 (want 1): G0 scope: task TASK-270, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 343, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 343, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4707 run, 0 failed, tests from d830cf4dd6fba74ccfa19b76aaa49dd29c46e149, src from 7df0454778d97938753eabe1e4e05518590512f0
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4181 tests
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
3f076da5d60590147bf2f2a506d5586014f9a16d4e7a8e9f4e2c341d431a15f1 *check_main270.sh
tip 7df0454778d97938753eabe1e4e05518590512f0 prefix 7df0454778d9
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"7df0454778d97938753eabe1e4e05518590512f0"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 7df0454778d9 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): 7df0454778d9 M	tests/unit/test_flow_limit.py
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
