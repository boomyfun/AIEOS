TASK-274 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9952, after the decisions D-9936 to D-9951; not the owner's acceptance and not a governor result. Bound to the head efda98f744fc1660129031a8543c1cba5a01fcd8 of the branch task/TASK-274 (one task commit, tree b0f180ac409e498842d07231decd863629878a6d, diff sha256 dc41a3629af64a077a9c7cb40a804ae84a01d7d8c4750c378bcb08ea14d5183b) and to the contract docs/tasks/TASK-274.yaml (sha256 b5e82ad805fa07610152989cef21a891b402508c02a99bf7d4e034b5f77cd3a9, on main at d33e3249687bf6e38ab0e8eb67c67199359f6935, base f862b1d563185e956a5d23dab200919e9fbc0efe). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-274 trailer MODIFYING two files and adding none: src/aieos_bootstrap/flow_limit.py (the text after a document marker is read with the clauses of (g7) that name the key, the brace clause and the double-quote clause, and not with the clause for a top-level text with a character outside ASCII: `_names_key(raw, after_marker=False)` and the marker call with True; the module docstring and the quoted FLOW_GRAMMAR, which stay one text, state it, the general clause for the forms that (g7) does not name, the stated false findings and the corrected wording; numstat +50 -32) and tests/unit/test_flow_limit.py (the classes TASK274Marker (2 tests), TASK274Silent (2) and TASK274Gaps (3), corrected docstrings, the denylist NOT widened; numstat +105 -16; 37 tests in the module). It closes DEF-0206 (the text of a marker line, the unlisted silent and false forms, the test gaps and the wording of the flow-limit reader) as far as the points below say, as DEF-0158 task (iii). Nothing calls the reader yet. gov-AIEOS stays at L1. The records commit of TASK-273 and this task's contract commit were pushed together (rule 15 push 1, D-9946).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t274k/t274.diff and of the tip files in the clone t274c/c)
- AC1 (the text after a document marker): met. TASK274Marker: the old reading fails the first test (five subtests), a reading that drops the double-quote clause on a marker line fails two, a reading that ignores the marker text fails ten (eight in TASK274Marker's second test and two cases of TASK272Silent): the three variant outputs t274c/variant_v0_out.txt, variant_v2_out.txt and variant_v3_out.txt show the same numbers, and both reviews confirm it (review t, review g). The deciding lines of the tip: flow_limit.py :171-179 (the clauses) and :205-206 (the marker call).
- AC2 (the silent forms): met. The general clause is flow_limit.py :79-80; the eleven named forms are pinned (TASK274Silent first test).
- AC3 (the false findings): met for its five cases (TASK274Silent second test). The module lists more than it pins, (d1).
- AC4 (wording): met item by item (the header, (g6), (g2), (g7), the flow-map and nested-key limits, the purity docstring, one text for the docstring and FLOW_GRAMMAR), with the departures (d1), (d2), (d4) and see (d3).
- AC5 (the test gaps): met as worded (TASK274Gaps: the lines led by U+0085, U+001C, U+001D, U+001E and U+2028 after a complete block; an indented double-quoted key with a backslash and a name led by braces; a str subclass); (d3) for the leading-brace strip.
- AC6 (scope and bytes): met. The task commit modifies the two files of the write set and no other (the commit script read the contract's two hashes and the two numstat pairs by command and checked that the task tree equals the contract tree with the two files replaced; the route checked the tree and the diff hash); numstat +50 -32 and +105 -16.
- AC7 (CI of the task branch): met. Both runs success; Ran 4204, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule and OPS-003: files 343, findings 0; five "No issues identified."; "GOV-003 base tests: 4730 run, 0 failed" and no FAIL or ERROR line; the comparison with the shape file made before the push printed "mismatches: 0", with the aieos-checks log readable. The CI of main after the landing is compared below; each comparison below is led by the run list of its fetch (the run ids, branch, head and conclusion), unedited.
- AC8 (reviews): below.
- AC9 (records and limits): below.

## Departures
Four, none of which changes a batch or max_rise value (nothing calls the reader), all wording in the code that claims more than the tests pin, each fixed by DEF-0208; (d1) to (d3) are claims in the code that no test pins ("pinned in name only"):
- (d1) flow_limit.py :74-78 says "stated and pinned" for "the splitting of str.split on a no-break space"; no test pins it (the character occurs in the test file only at :22, :369 and :398-415, none with `&`, `?` or `!`), and "a no-break-space-led top-level line after the block" is pinned only by a line that holds the character alone (:405), not by such a line with a key (both reviews).
- (d2) flow_limit.py :80-83 ("Named and pinned ... or a shorthand tag that holds a colon") and test_flow_limit.py :577 name a tag case; only the anchor case exists (review g; checked at the acceptance by a search of the tip test file).
- (d3) the test named for the leading-brace strip (test_flow_limit.py :618-623) cannot fail if `.lstrip('{')` is removed: the brace clause also catches both inputs; DEF-0206 (m) "the leading-brace strip" is closed in name only; the input '"{deferred_flow": 1\n' is caught only by the strip (review g).
- (d4) flow_limit.py :76 calls a no-break-space-led line "top-level", against (g2) at :25-26, under which a line led by an isspace character is not a top-level line (review g).

## The reviews
Two read-only reviews of the tip efda98f744fc1660129031a8543c1cba5a01fcd8, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent ad9c8a0b8afb6ead2; brief t274k/review_brief_t274.txt 90cc49c7234443ce94c59776726c2bf70a11c41e27a7cbb137552b34d048a4da; record t274k/review_out_raw_t274_t.txt (6821 bytes, sha256 242444dd30d05766abf2dbc85e8e9a93f141bcdd837a33f364e8409928321bd5).
- Review g, the decision-agent review: claude-opus-5-5, agent a8c90bcc2d8b704de; brief t274k/review_g_brief_t274.txt 0a9e1e3dcd32a567cacda4caf2744a03a80648182034ce2e2610dac214f911bb; record t274k/review_out_raw_t274_g.txt (8618 bytes, sha256 61c99727f1c0288f40b1da992d307b4db30e048cab6803c18075a955a1c32449).
- Both found the scope exact (two files), the numstat as AC6 says, the denylist not widened, no string exactly valid, accepted or approved (OPS-003), and the three variant outputs equal to the numbers of AC8. Their findings are the departures (d1) to (d4) and the limits (i) to (s) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31). Neither review read the variant sources, only their outputs: limit (s).

## Limits, each "Blocks v0.1: no"
- (a) to (h), copied by script from AC9 of the contract (docs/tasks/TASK-274.yaml :141-147): (a) nothing calls the reader; (b) the printing of the finding is the status task's; (c) false findings are advisory (the list of AC3 and the marker-line cases of AC1); (d) the forms that (g7) does not name may stay silent (the general clause); (e) the purity test is a denylist and is not widened; (f) the base-tests run was made one module per process; (g) specification 2 line 232 names TASK-269, TASK-270 and TASK-272 and not TASK-274, to be corrected by the next change-set of specification 2 section 7; (h) the tests of TASK274Silent and TASK274Gaps and the error cases of TASK274Marker pass on the base source (they pin behaviour that the base already has; only the first test of TASK274Marker drives the change).
  Limit (c) is followed by: (a false finding gives the defaults 5 and 0 in place of any values in the text, by the default rule of specification 2 line 232; the stated false findings are the module's whole list, flow_limit.py :61-63 and :67-78, not only those of AC1 and AC3). Limit (g) is followed by: (specification 7 line 58 also omits TASK-274).
- (i) (added at the acceptance) the marker-line false findings `--- deferred_flow` and `--- "deferred_flow"` are not listed.
- (j) (added) a block-scalar line with an anchor (`note: |` then `  &a deferred_flow: 1`) gives error and is not listed.
- (k) (added) U+000B, U+000C and U+2029 after a complete block are not pinned.
- (l) (added) (g2) and the read-path limit (flow_limit.py :64-66, :88-89) do not name U+2028, U+2029 or the byte-order mark, which the read path refuses (claude_code_shell_allow.py :20, :77).
- (m) (added) "the quote characters at its two ends" (AC4's text) reads as one per end, while the code strips any number.
- (n) (added) the gloss "(a second document gives error)" (flow_limit.py :71) does not fit the %YAML case.
- (o) (added) the "old rule" sentences in the test docstrings (test_flow_limit.py :393-395, :611-613) are unclear, and the second does not name the rule.
- (p) (added) the denylist does not see help(), gitread.subprocess.getstatusoutput, the attribute calls .replace, .rename, .touch, .mkdir, .write and .read, os.execv, os.fork, os.kill, stdin, localtime, gmtime or `__builtins__['open']`; its docstring gives examples, not a complete list.
- (q) (added) the DEF-0206 (j) points stay as limits of TASK-270: a BaseException of the base read passes (stated :90); the read path refuses a byte-order mark and U+2028/U+2029 (see (l)); a refused read gives the defaults (stated :59).
- (r) (added) raw Cyrillic and raw U+2028 characters are typed in test strings (test_flow_limit.py :554, :557 and :614).
- (s) (added) neither review read the variant sources, only their outputs.
- Carried by DEF-0208: (d1) to (d4) only.

## Notes
- N1: routing notes, each ruled in the decision named: the stops at D-9936 to D-9950 (counts taken from displays or from the decision's own text, a guard refusal of `python -I -c`, the log of one CI job that GitHub no longer holds: the aieos-checks log of push 1, HTTP 404 BlobNotFound, three read routes, accepted as a departure at D-9949 and covered here by the readable log of the branch run), the unreleased read-only displays, the pin check of D-9951 (3a) (ruled not a deviation at D-9952), the stale header comments of route_t274m.sh and check_main274.sh (D-9953).
- N2: the (3a) practice: when a deviation is believed, the chain stops first.

## The touched items (contract: DEF-0158 is the item of the task; the touch search named DEF-0158 and DEF-0206)
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built as far as the function and the reader of the key and their repairs; the printing of the flow line, the DEF-0207 and DEF-0208 work, DEF-0201, and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0206: done. Its points (DEF-0206's own labels): (d1) the text after a marker; (d2) the silent forms stated as a general clause and pinned; (h) the false findings listed and pinned, except the str.split on a no-break space, pinned in name only (departure (d1) above); (k), (d3) and (l) the wording; (m) the test gaps, except the leading-brace strip, pinned in name only (departure (d3) above); (j) stated as limit (q). The points its reviews found are limits (i) to (s), except the departures (d1) to (d4), which moved to DEF-0208. The Status line changes from open to done and one Log line is appended.
- The new item DEF-0208 is opened by the records commit. DEF-0207 is not touched (it is the next task); DEF-0201 is not touched.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The CI of the task branch (the run list t274k/at_t274_branch/runs.json and check_out_t274.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48479297312,"event":"push","headBranch":"task/TASK-274","headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48479297287,"event":"push","headBranch":"task/TASK-274","headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8","status":"completed","workflowName":"aieos-native"}]
ids: tip efda98f744fc1660129031a8543c1cba5a01fcd8 contract commit d33e3249687bf6e38ab0e8eb67c67199359f6935 contract base f862b1d563185e956a5d23dab200919e9fbc0efe contract sha256 b5e82ad805fa07610152989cef21a891b402508c02a99bf7d4e034b5f77cd3a9 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t274k/at_t274_branch/log_48479297312.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8"
count 1 (want 1): "headBranch":"task/TASK-274"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-274 contract commit d33e3249687bf6e38ab0e8eb67c67199359f6935 base f862b1d563185e956a5d23dab200919e9fbc0efe
count 1 (want 1): G0 contract sha256 b5e82ad805fa07610152989cef21a891b402508c02a99bf7d4e034b5f77cd3a9
count 1 (want 1): efda98f744fc M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): efda98f744fc M	tests/unit/test_flow_limit.py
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
count 1 (want 1): G0 scope: task TASK-274, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 343, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 343, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4730 run, 0 failed, tests from f862b1d563185e956a5d23dab200919e9fbc0efe, src from efda98f744fc1660129031a8543c1cba5a01fcd8
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4204 tests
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

## The CI of main after the landing (the run list rec274l/at_main274/runs.json and check_out_main274.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48482467034,"event":"push","headBranch":"main","headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48482467019,"event":"push","headBranch":"main","headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8","status":"completed","workflowName":"aieos-checks"}]
tip efda98f744fc1660129031a8543c1cba5a01fcd8 prefix efda98f744fc
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"efda98f744fc1660129031a8543c1cba5a01fcd8"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): efda98f744fc M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): efda98f744fc M	tests/unit/test_flow_limit.py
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
