TASK-272 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9908, after the decisions D-9901 to D-9907; not the owner's acceptance and not a governor result. Bound to the head 43562afb45a1ad7d7380427ecee59694ebaab4f0 of the branch task/TASK-272 (one task commit, tree 20982a822bdefb008b50cd7604650f2f6e67a99e, diff sha256 26c0cf04c4ec3617eb5d5c4cb14b38c94e2e425e1ceae3a89d7fb70f2ad79254) and to the contract docs/tasks/TASK-272.yaml (sha256 662ddeac0672166c1173fd4fb739aad8d89eb4dc7f7b55bd3a1379d4171f2a44, on main at 3e27ebf8dd7780388d74659a78ee518d77049ea3, base 8b3ead9326bce8bd5fbb7c58b0a9b3cc60f366e6). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-272 trailer MODIFYING two files and adding none: src/aieos_bootstrap/flow_limit.py (the reader of the key deferred_flow; numstat +88 -32) and tests/unit/test_flow_limit.py (30 tests in the classes TASK269Arguments, TASK269Form, TASK269Ranges, TASK269Defaults, TASK269Purity, TASK270Shape, TASK270Forms, TASK272Silent, TASK272Names and TASK272Read; numstat +166 -19). It closes DEF-0204 (the silent YAML forms of the key, a block line led by a whitespace character, the test gaps and the wording of the flow-limit reader) as far as the points below say, as DEF-0158 task (iii). The key rule sees the YAML forms of the key that a line rule can see; a line led by a whitespace character other than the ASCII space after the key line belongs to the block; the result of the base read must be a str; the grammar (g2) is split into (g2), (g6) and (g7). The decision of D-9901 and D-9902: the readings are the task's own under specification 2 line 232 and needed no revision of a specification. Nothing calls the reader yet. gov-AIEOS stays at L1. The order of work changed at D-9901 and D-9902 (the status lines moved later; see the history page), so this task builds neither the status line nor the line of `aieos approve`.

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t272p/t272.diff and of the tip files in the clone t272c/c)
- AC1 (the silent YAML forms): met except (d1) and (d2). A complex key, a tag, an anchor, a double-quoted key with a backslash, a flow map led by the key or holding it on a line led by an opening brace, a zero-width character in the name (top level and indented), a letter outside ASCII before the first colon of a top-level line, the name on a document marker line and a marker after other lines in a text that holds the key line each give error by the key rule (flow_limit.py _names_key and the marker branch of _parse); a first marker and other keys that only look like the name are unchanged. Tests: TASK272Silent (3 tests) and TASK272Read (4 tests, shared with AC4).
- AC2 (a line behind the block): met. After the key line and before the next top-level line a line led by a whitespace character other than the ASCII space belongs to the block and gives error, also after a complete block; after another top-level key it is ignored. The five after-a-complete-block cases of the whitespace test discriminate from the old rule; the limit at the old line :48 is corrected. See (m) for the gaps.
- AC3 (names and false findings): met. TASK272Names (3 tests).
- AC4 (the read): met. The result of the base read must be a str of present, absent or refused; the text and findings types of an absent and a refused answer are checked; the text of a refused or absent answer is never read; no default result is shared between calls (TASK272Read, TASK269Purity).
- AC5 (purity and wording): met except (d3). The denylist gains every name listed (setattr, delattr, vars, locals, dir, breakpoint, exit, quit; check_call, call, getoutput, write_text, write_bytes, unlink, remove, monotonic, perf_counter, today, __dict__) and its docstring says that it is a denylist and not a proof of purity; the module level stays constants, imports and defs, and the imports are re and aieos_bootstrap.claude_code_shell_allow.
- AC6 (scope and bytes): met. The task commit modifies the two files of the write set and no other (the commit script read the contract's two hashes and the two numstat pairs by command; the route checked the tree and the diff hash); numstat +88 -32 and +166 -19.
- AC7 (CI of the task branch): met. Both runs success; Ran 4195, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 343, findings 0; five "No issues identified."; "conformance base run: outcome pass"; replay 21, passed 19, failed 0, not replayed 2; "GOV-003 base tests: 4718 run, 1 failed" and the one failing name that the contract names, test_the_whitespace_rule; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison below is led by the run list of its fetch (the run ids, branch, head and conclusion), unedited.
- AC8 (reviews): below. Each named wrong implementation (the old whitespace rule, a rule that reads only the exact key line, a rule that ignores the markers or the text of a marker line, a non-str result) fails a named assertion, by both reviews.
- AC9 (records and limits): below.

## Departures
Three, each with no change of batch or max_rise (every case gives the defaults 5 and 0, or the advisory finding with them), each fixed by DEF-0206:
- (d1) AC1's last sentence ("a text with a marker and no key line ... unchanged"): the text on a marker line goes to the key rule, so `--- café`, `--- "a\tb"` and `--- {a: my_deferred_flow_x}` give error. The rule (g7) is not stated for the text after a marker. No test pins the case.
- (d2) AC1's "What the line rule cannot see stays silent and is a stated limit with a test that pins it": the tests pin four of the six silent forms of limit (d) (the merge key and the escape spelling have none), and some silent forms are not stated: an anchor or a tag before a flow map (`&a {deferred_flow: ...}`), an anchor or a shorthand tag that holds a colon (`&a:b deferred_flow:`), a complex key with a trailing comment (`? deferred_flow # c`), an escape in double quotes that is not first on the line (`!!str "deferred\x5fflow":`), and a marker followed by a tab (direct call only: the read path refuses a tab).
- (d3) AC5's wording items: the module docstring does not say that a second exact key line is caught by the seen check (it says "as does a second exact key line"); the docstring of test_the_whitespace_rule does not name the ideographic space, the no-break-space comment line and `  \t` (only its subtest labels do); also stale, under AC8's "existing tests still say what they pin": the docstring at test_flow_limit.py :357-358 states the old key rule and :389 says "before the next top-level key" where the code ends the block at any top-level line.

## The reviews
Two read-only reviews of the tip 43562afb45a1ad7d7380427ecee59694ebaab4f0, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent a23c35fcb3f7bf874; brief t272p/review_brief_t272.txt 35c892eec93e7c3c1f7637ebad627492928fd1d499d6fa6bc8275715be9e348a; record t272p/review_out_raw_t272_t.txt (9108 bytes, sha256 ab470e0f58c693b10c84f6b746e18bb7df5272d662367aefe1ea8147d5139237).
- Review g, the decision-agent review: claude-opus-5-5, agent a8e77dd0f0e43ae4d; brief t272p/review_g_brief_t272.txt c6927b54602ed9e53e356182136cdda5b10b12c5b6042d0d5d5ce5553b7dd0df; record t272p/review_out_raw_t272_g.txt (10418 bytes, sha256 aae63e744ab07fbb0dbc8727317c8b30061207c3384bd2612d3d06930274a6bd).
- Both found the scope exact (two files), the base failure exactly the one named, the whitespace and read-type changes right, and each new test failing on the wrong implementations of AC8. Their findings are the departures (d1) to (d3) and the limits (g) to (m) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31). A statement of review g, that no ref task/TASK-272 exists in the repository, is a lookup slip of the reviewer (the ref was read at the acceptance and the push preceded the reviews).

## Limits, each "Blocks v0.1: no"
- (a) nothing calls the reader.
- (b) the printing of the finding is the status task's.
- (c) a false finding follows for a line that only looks like the key (the AC3 list) and for a document marker after other lines in a text that holds the key line.
- (d) the forms that a line rule cannot see stay silent (an alias, a merge key, a key after another entry on a later line of a flow map written over several lines, a key after a verbatim tag that holds a colon, a look-alike letter in an indented key, a spelling by an escape outside double quotes).
- (e) the purity test is a denylist.
- (f) the base-tests run was made one module per process.
- (g) (added at the acceptance) The silent forms that are not listed in (d): see (d2).
- (h) (added) False findings that are not listed in (c): the text on a marker line (d1); `deferred_flow:x` (a plain scalar in YAML); `'deferred''_flow': 1`; a %YAML directive before the first marker; a no-break-space-led top-level line after the block (YAML reads it as a separate key); a colon-less top-level line with a non-ASCII character (for example `- café`); a text that is the name only after the removal of invisible characters; a repeated leading marker (`---\n---\n` before the key gives error and is not pinned); str.split also splits on a no-break space.
- (i) (added) Cases reachable only by a direct call of parse_flow_limit, because the read path refuses them: a marker followed by a tab; the lines led by U+001C to U+001F, U+0085 or U+2028.
- (j) (added) The TASK-270 limits that still hold: a BaseException of the base read passes; the read path refuses a CR, a tab, other control characters, a byte-order mark and U+2028 or U+2029; a refused read gives the defaults and is not a closed failure.
- (k) (added) Wording: the header of flow_limit.py :3 still cites "specification 7 revision 27 section 3" (the contract and specification 7 line 3 say revision 28); "its text after those four characters" is wrong for a bare marker of three characters; "outer quote characters" where the code strips every quote at both ends; "(a second document is not read)" where the code gives error; the double-quote clause of (g7) reads as top-level only where the code applies it to every line; "the flow-map form is not read" does not say that an inline value gives error; "A nested key named deferred_flow ... gives error" is too broad for a flow-nested key (`x: {deferred_flow: 1}` gives default); the limit "a spelling by an escape outside double quotes" is empty (YAML has no escape outside double quotes); the stale test docstrings of (d3).
- (l) (added) The denylist: its docstring "names what opens or writes a file" overstates (write, replace, rename, mkdir, read are not named); it does not see attribute stores (state kept on a function), mutable default arguments, __builtins__, __class__, __globals__, reaching through the imported module (claude_code_shell_allow.os.replace), time_ns, process_time, utcnow or urandom. No added name occurs in the module.
- (m) (added) Test gaps: U+0085, U+001C to U+001E and U+2028 are not tested; the errors dict of the whitespace test errors under the old rule too (only the after-a-complete-block cases discriminate); an indented double-quoted key with a backslash; the leading-brace strip of the first clause; a str subclass of the read's result; a repeated leading marker; the merge key and the escape spelling.
- Carried by DEF-0206: (d1), (d2), (d3), (g) to (m).

## Notes
- N1: the decision agent's own two observations at D-9907 are (k) (the citation) and (h) (the colon-less top-level non-ASCII line).
- N2: the contract's line 2 says that the contract was assembled by assemble_272.py; the run used the amended copy assemble_272b.py (D-9903 E3); the claim "computed by command, never typed" holds.
- N3: routing notes, each ruled in the decision named: the five `cd` calls and the appended tail of D-9901 C4 (D-9902, D-9903, D-9906, D-9907), the check-form deviation of docs272c (D-9905 ruling), the Write tool without a separate failing ls (D-9907), the shape file made from its template by a sed (D-9907).

## The touched items (contract: DEF-0158 is the item of the task; the touch search named DEF-0158 and DEF-0204)
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built as far as the function, the reader of the key and their repairs; the printing of the flow line, the DEF-0206, DEF-0205 and DEF-0201 work, and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0204: done. Its points: (i) the silent forms: done for the forms of AC1, the rest moved to DEF-0206 (d1, d2, g, h); (f) the block rule: done, its test gaps moved (m); (c): kept as stated and tested, the new false findings moved (h); (k) the test gaps: done, the new gaps moved (m); (j) the denylist: widened with an honest docstring, the remaining gaps moved (l); the type check and the wording items: done except (d3) and (k). The Status line of DEF-0204 changes from open to done and one Log line is appended.
- The new item DEF-0206 is opened by the records commit. DEF-0201 and DEF-0205 are not touched.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The comparison of the task branch CI, unedited
```
[{"attempt":1,"conclusion":"success","databaseId":48445126611,"event":"push","headBranch":"task/TASK-272","headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48445126542,"event":"push","headBranch":"task/TASK-272","headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0","status":"completed","workflowName":"aieos-checks"}]
205a4fc46dc8856afc6c43f87494102c5ce9598c44d0891bbe986db7bc5c337c *check_task272.sh
ids: tip 43562afb45a1ad7d7380427ecee59694ebaab4f0 contract commit 3e27ebf8dd7780388d74659a78ee518d77049ea3 contract base 8b3ead9326bce8bd5fbb7c58b0a9b3cc60f366e6 contract sha256 662ddeac0672166c1173fd4fb739aad8d89eb4dc7f7b55bd3a1379d4171f2a44 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t272p/at_t272_branch/log_48445126542.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0"
count 1 (want 1): "headBranch":"task/TASK-272"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-272 contract commit 3e27ebf8dd7780388d74659a78ee518d77049ea3 base 8b3ead9326bce8bd5fbb7c58b0a9b3cc60f366e6
count 1 (want 1): G0 contract sha256 662ddeac0672166c1173fd4fb739aad8d89eb4dc7f7b55bd3a1379d4171f2a44
count 1 (want 1): 43562afb45a1 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): 43562afb45a1 M	tests/unit/test_flow_limit.py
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
count 1 (want 1): G0 scope: task TASK-272, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 343, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 343, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4718 run, 1 failed, tests from 8b3ead9326bce8bd5fbb7c58b0a9b3cc60f366e6, src from 43562afb45a1ad7d7380427ecee59694ebaab4f0
lines starting FAIL: or ERROR: 1 (want 1, the failing names of the local base-tests run)
count 1 (want 1): FAIL: test_the_whitespace_rule (test_flow_limit.TASK270Forms.test_the_whitespace_rule)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4195 tests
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
[{"attempt":1,"conclusion":"success","databaseId":48448309922,"event":"push","headBranch":"main","headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48448309878,"event":"push","headBranch":"main","headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0","status":"completed","workflowName":"aieos-native"}]
6f4042ac15452fcacb8b8e0117f1798992d3d8579332bf7d18f8b3124a6c4ce4 *check_main272.sh
tip 43562afb45a1ad7d7380427ecee59694ebaab4f0 prefix 43562afb45a1
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"43562afb45a1ad7d7380427ecee59694ebaab4f0"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 43562afb45a1 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): 43562afb45a1 M	tests/unit/test_flow_limit.py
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
