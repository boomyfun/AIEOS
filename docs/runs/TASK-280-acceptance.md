TASK-280 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-11). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10043, after the decisions D-10033 to D-10042; not the owner's acceptance and not a governor result. Bound to the head b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67 of the branch task/TASK-280 (one task commit, tree 8277085f60d2d73c2f47c679fd59c406090d18f8, diff sha256 639f90125463a3148783865d44a79c857f3eff16663951ae8d2143d4b3ab258e) and to the contract docs/tasks/TASK-280.yaml (sha256 91e7deff4ddcd4a54bb702fa5157141f566257874ebb231df24e5e5411a738cc, on main at f851eb0e79108eab88c3c0010a3852dbfe756feb, base bb904b1fb4c3cc66dfe5e56bc52af9b916382bd8). Risk high, autonomy L1, owner_kept_act true (fail closed, docs/tasks/TASK-280.yaml :9; the decision agent accepts, :10). No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-280 trailer, TWO MODIFIED files: src/aieos_bootstrap/listed_change_check.py (numstat +11 -1) and tests/unit/test_listed_change_check.py (numstat +29 -10). In the module, _Judge.attribute refuses a method call unless the new method _Judge.receiver_ok holds for its receiver (:173; receiver_ok at :361-369): every name in the receiver that an import binds must be the function of a call, or the value of the attribute that is the function of a call, and the pair rules then judge those calls as before. In the test module: one new test, TASK278Gaps.test_receiver_a_read_module_value_is_safe_and_a_whitelisted_method_on_a_receiver_holding_it_is_refused; two tests renamed (the old AC3 test and the AC16 test of TASK-278); the docstrings of three tests rewritten (the old AC3, AC8 and AC16 tests). No assertion statement is removed or changed. This is the third clean-up task after the count of batches 15 to 19 and the second accepted task of batch 21. The contract was pushed in push 1 together with the records of TASK-279 (D-10040).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t280k/t280.diff and of the tip files in the clone t280c/c)
- AC1: met. The tip :173 reads "if e.attr not in _METHODS or not self.receiver_ok(v):"; receiver_ok (:361-369) collects, for every call in the receiver, its function, or the value of the attribute that is its function, and requires every import-bound name in the receiver to be one of them, which is AC1's wording; the pair is then judged through :179, as before. The new test (tip test file :488-499) uses a base that imports metrics_report, accepts the plain read and refuses the three inputs. In the variant run the unchanged module against the changed test module gives "ran 61 failures 1 errors 0", the one failure being the new test at its first refused input, def f(): metrics_report.METRIC_NAMES.append(1) (t280d/variant_one.txt :83-97); the changed module gives "ran 61 failures 0 errors 0" (t280d/trial_one.txt :86). Both reviews and the decision agent's own trace read all three inputs as accepted by the unchanged module and refused by receiver_ok alone (review t, finding 6; review g, F4).
- AC2: met. The name is the one the contract prescribes, and the docstring says that the test asserts six uses only (five calls whose method name is not in _METHODS, and os.environ.get("a"), refused because environ is not in _ATTRS), that it does not assert that every call or attribute read on these names is refused, and that the bare-use assertion pins the present behaviour and does not approve it. Departure (d1) of TASK-279 is cured.
- AC3: met. The name and the docstring are the ones the contract prescribes. Traced: the no-alias rule runs first (:299) and decides the first refusal (x += records.SOME), which the value-pair whitelist (:167-168) would still refuse without it; records.A += 1 is refused by the target rule (:154-157). On the reading of "a module attribute as value" in the name, see limit (i).
- AC4: met. The AC8 docstring ascribes ** unpacking to _const_display at module level (:123, :425) and to _Judge.expr inside a function (:239-244), not to reading R2, and keeps "intended behaviour, not a limit"; see the note under "Departures".
- AC5: met. The removed lines of the diff are t280.diff :9 (the changed call line of the module) and :39-41, :55-57, :69 and :72-74 (ten lines of the test module: two def lines and eight docstring lines); none starts with self.assert. The test module holds 61 tests (a count of the def test_ lines at the tip). The unchanged unit and property test modules pass against the changed module ("ran 60 failures 0 errors 0", t280d/base_one.txt :84; "ran 3 failures 0 errors 0", t280d/base_prop.txt :9), and the whole suite passes with 4256, 287 and 246 tests in the trial, no module failing (t280d/trial_full.txt :2-4).
- AC6: met. The diff has two file headers only; the numstat counted from the hunk bodies is src +11 -1 and tests +29 -10; "G0 scope: task TASK-280, commits 1, paths 2, failures 0" (t280k/check_out_t280.txt :23); the blobs, their sizes and the tree rest on checks by command in the commit script and the route, and are worker-supplied.
- AC7: met. Both runs of the branch are success; Ran 4256, 287 and 246 tests; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; deterministic_rule (files 346, changed paths 2, findings 0) and OPS-003 (files 346, findings 0) find nothing; five "No issues identified."; the conformance base run passes; "GOV-003 base tests: 4788 run, 0 failed" with no failing name (4788 = 4255 + 287 + 246, the suite of the base); the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC8: met. The brief of the other-model review asks every question of AC8 (t280k/review_brief_t280.txt :13-18); both reviews are bound to the tip and were made before any fast-forward of main, which was then the contract commit; review t is other-model and review g is same-lineage (section "The reviews").
- AC9: met by this record: the variant result is in AC1, DEF-0200 is closed as done (section "Closing"), and the limits and the numbers of point (6) (d) are stated below.

## Departures
None. Note (i): "intended behaviour, not a limit" in the AC8 docstring is AC4's own wording, which the contract prescribes; the module's docstring does not state the intent (review t, finding 8; review g, F8). This is the same case as W5 at the acceptance of TASK-279 (D-10028), and it is not a departure.

## The reviews
Two read-only reviews of the tip b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent a012524270a01c6e8; brief t280k/review_brief_t280.txt 4fd2d9a7e8dc21bed22f2c98c1bd88856cd59386b3c9ca73ebf6bb9bb182b6a1; record t280k/review_out_raw_t280_t.txt (7782 bytes, sha256 da58e5c7e70399c29dbe039266a966f7fe6bc5984c3291ec61531a6058bcac5a).
- Review g, the decision-agent review: claude-opus-5-5, agent a112552983f98c0b8; brief t280k/review_g_brief_t280.txt f33634ec545fdef59c48ee013196c7761bc20503fe4eb560426ab1b664ef3e1b; record t280k/review_out_raw_t280_g.txt (9817 bytes, sha256 237a666faab2cecd51a4020ee7e606c06245f2c115c170134ea35d1dcab6803b).
Both found that the new test fails on the unchanged module at its first refused input and that the unchanged module accepts all three refused inputs, by reading (review t, finding 6; review g, F4); that no base form of the two listed files is refused (finding 7; F6); the scope exact (two files), the numstat as AC6 says and no assertion removed (finding 9; F10); and no string constant that the OPS-003 step refuses (finding 10; F11). Both read the edited docstrings and names against the code (finding 8; F7 to F9): both found that "intended behaviour" in the AC8 docstring is AC4's wording, which the module does not state (the note under "Departures"), and review g found the new AC3 name wider than the module on one reading (limit (i)). Both found that the docstrings of receiver_ok and of the new test name the pair call, which receiver_ok alone does not check (finding 2; F1): limit (g). Review g found a way around the receiver rule through a name that no import binds (F2), the decision agent found another by its own reading at the acceptance (an unbound builtin method, D-10043), and review t named a candidate that it could not verify (finding 5); all three are the new item DEF-0209. The other points of both reviews are stated as limits. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
Each of (a) to (j) is "Blocks v0.1: no", with its reason on its own line below. A fix is not possible inside this task for the same reason in every case: the bytes are pinned by AC6 in a contract that is already public on main.
- The contract's limits (AC9 of docs/tasks/TASK-280.yaml :124-134), copied by script: (a) the variant runs the unchanged module against the changed tests and shows the failure at the first refused input only (the loop of the new test stops there); that the unchanged module also accepts the other two refused inputs rests on reading, not on a run; it is not mutation testing; (b) receiver_ok follows the words of reading R2: inside a receiver an import-bound name is allowed only as AC1 says, so a value pair or an ast node class elsewhere in a receiver (for example as an argument) is now refused; the base forms of the two listed files still pass (the seed-miss test and the base-tests run); (c) a bare use of a name that the base does not bind, and a whitelisted method or attribute on such a name (os.get, os.name), stay accepted: receiver_ok judges import-bound names only, and such a name fails at run time; (d) limits (c'), (g) and (h) of the acceptance of TASK-278 and limit (f) of the acceptance of TASK-279 stay as they are: this task does not reopen them; (e) the trial ran on Windows with Python 3.14 and the CI on ubuntu-24.04; (f) nothing calls the module (D-9693 C3), so the task changes no behaviour of the product.
- (a), (d), (e) and (f) are accepted as written, (a) and (d) with the additions below; (b) and (c) are accepted as restated below; (g) to (j) are added at the acceptance (D-10043).
- (a) as copied above. Added: the three refused inputs cannot change anything at run time, because METRIC_NAMES is a tuple (src/aieos_bootstrap/metrics_report.py :47); the test pins the word rule of reading R2, not a harm that can be reached (review g, F3). Blocks v0.1: no: the inputs cannot change the value at run time, and nothing in the product calls the module (limit (f)).
- (b) (restated, widened) receiver_ok follows the words of reading R2: a value pair or an ast node class anywhere in a receiver except as a callee is refused, including an ast node class as the second argument of isinstance inside a receiver, (x if isinstance(x, ast.Constant) else x).get("a") (review t, finding 1); this is the safe direction; no test pins these refusals; the base forms of the two listed files still pass (AC5). Blocks v0.1: no: such a refusal refuses more, never less, and nothing in the product calls the module.
- (c) (restated, corrected) a name that the base does not bind, and a whitelisted method or attribute on it, stay accepted, because receiver_ok judges import-bound names only; an unimported module name such as os fails at run time unless the change binds it; a builtin such as dict runs: dict.get(d, "a") (review t, finding 3); the case of a value pair through a builtin method is in DEF-0209. Blocks v0.1: no: such a use reaches no value pair except the case carried in DEF-0209, and nothing in the product calls the module.
- (d) as copied above. Added: limit (h) of TASK-278 and limit (f) of TASK-279 cover the new test too: safe() turns every exception into False, so no CI run shows the ground of the refusal of its second and third inputs (review g, F5). Blocks v0.1: no: those limits were accepted with Blocks v0.1: no and this task does not change them, and both reviews and the decision agent traced the second and third inputs.
- (e) as copied above. Blocks v0.1: no: the CI ran the whole suite on ubuntu-24.04 and every test passed (AC7).
- (f) as copied above. Blocks v0.1: no: no behaviour of the product depends on the module.
- (g) wording: the docstrings of receiver_ok (listed_change_check.py :362) and of the new test (tests/unit/test_listed_change_check.py :489-490) state the whole receiver clause of reading R2; receiver_ok alone checks only the callee half, and the pair is judged after it through :179 (review t, finding 2; review g, F1). Blocks v0.1: no: the module's verdict agrees with those words, no criterion prescribes these two docstrings, and nothing in the product calls the module.
- (h) a non-call attribute read on a receiver is outside the receiver clause of reading R2 and unchanged: (x or metrics_report.METRIC_NAMES).n is accepted, and it only reads (review t, finding 4; the contract's out-of-scope line). Blocks v0.1: no: a read cannot change the value, and nothing in the product calls the module.
- (i) the old AC3 name reads "a module attribute as value" as a value that is, or holds outside a callee, a module attribute: x += records.check_log(b"") is accepted (review g, F7). Blocks v0.1: no: the name is true on that reading, the accepted input calls a seeded pair, and nothing in the product calls the module.
- (j) the reviews are other-model (review t) and same-lineage (review g) evidence, not proof; the bytes of the tip files are worker-supplied. Blocks v0.1: no: the decision agent traced the load-bearing points itself at the acceptance (D-10043), and nothing in the product calls the module.

## Notes
- N1: routing notes, each ruled in the decision named: the stop at D-10034 (the decision's figures for the numstat and the line count of the test file were its own arithmetic error); the stop at D-10036 (the decision's check for "1 tests" also matched "61 tests"); the stop at D-10039 (the decision's expected diff shape of a twin script; the twin was right); the stop at D-10041 (the push-1 read of the CI found an empty job conclusion, a stale job record at GitHub; one read-only re-view showed the job concluded success); and one refused call that had text before it, sent again alone with no effect (D-10043).
- N2: the acceptance decision D-10043 gave "10 lines in all" for a list of 11 removed lines (one in the module, ten in the test module); AC5 above states the list (D-10046).
- N3: DEF-0209's "Scheduled in" says "a task", not "a test-only task" as DEF-0200 :8 does, because closing it changes the module (D-10046).

## Numbers (point (6) (d))
- Items opened 1 (DEF-0209); closed as done 1 (DEF-0200); dropped 0.
- Open (status open, resumed or waiting-owner) 72 at the records commit: the command `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`, run on the working tree at the landed tip, gave 72 (the list is saved in rec280l/open_items_280.txt; DEF-0200 was then open and DEF-0209 not yet written); this commit closes DEF-0200 and opens DEF-0209, so the number stays 72, and the same command is run again after this commit as a check of the records decision.
- Open with "Blocks v0.1: yes" 12 (DEF-0030, DEF-0058, DEF-0095, DEF-0101, DEF-0105, DEF-0117, DEF-0132, DEF-0137, DEF-0149, DEF-0152, DEF-0156 and DEF-0194), by the same command piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes' | wc -l` (rec280l/blocks_yes_280.txt); DEF-0200 and DEF-0209 are "Blocks v0.1: no", so the number stays 12 after this commit.
- Entries added under point (6) (a) to existing items by this task: 0. The Log line that closes DEF-0200 records a closing, and DEF-0209 is a new item counted among the open items; neither is such an entry.
- Accepted limits of this acceptance 10 ((a) to (j)); batch 21's running total of limits 17 (7 at TASK-279 and 10 here).

## Closing
DEF-0200 is closed as done: every AC of TASK-280 passes, the variant result included; with TASK-278 and TASK-279 every point of DEF-0200 :12-14 and of its Log lines :29-30 is done. It counts toward batch 13's rise (revision 19's order): 3 -> 2. The running totals owed: first batch 11, older series of batches 5 to 9 2, batch 13 2, batch 14 4, batches 15 to 19 20 (4, 5, 5, 5, 1), second batch 0: 39 in all. Batch 21: in progress, 2 of 5 accepted tasks (TASK-279, TASK-280), counted entries 1; DEF-0209 opened; not ended, so no count script run is owed.

## Touched items not done
- DEF-0194: it stays open, for the reason given at docs/tasks/TASK-280.yaml :7; its points are the content of the list and the owner's answer, which this change of the module does not settle.

## The touched items
- DEF-0200 (docs/Deferred/DEF-0200-the-test-gaps-and-two-incomplete-test-names-of-listed-change-check.md): closed as done; the records commit sets its Status to closed (done) and appends one dated Log line that cites the task commit, D-10043 and this record. Blocks v0.1: no.
- DEF-0209 (docs/Deferred/DEF-0209-the-receiver-rule-of-listed-change-check-bypassed-through-a-name-no-import-binds.md): opened by the records commit, from the findings of this acceptance (point (6) (a): it could make the check give a wrong result, so it is never only a limit). Blocks v0.1: no: latent, the one value pair is a tuple of str and nothing calls the module.

## The CI of the task branch (the run list t280k/at_t280_branch/runs.json and check_out_t280.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48603217667,"event":"push","headBranch":"task/TASK-280","headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48603217600,"event":"push","headBranch":"task/TASK-280","headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67","status":"completed","workflowName":"aieos-checks"}]
ids: tip b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67 contract commit f851eb0e79108eab88c3c0010a3852dbfe756feb contract base bb904b1fb4c3cc66dfe5e56bc52af9b916382bd8 contract sha256 91e7deff4ddcd4a54bb702fa5157141f566257874ebb231df24e5e5411a738cc log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t280k/at_t280_branch/log_48603217600.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67"
count 1 (want 1): "headBranch":"task/TASK-280"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-280 contract commit f851eb0e79108eab88c3c0010a3852dbfe756feb base bb904b1fb4c3cc66dfe5e56bc52af9b916382bd8
count 1 (want 1): G0 contract sha256 91e7deff4ddcd4a54bb702fa5157141f566257874ebb231df24e5e5411a738cc
count 1 (want 1): b9942255d1c8 M	src/aieos_bootstrap/listed_change_check.py
count 1 (want 1): b9942255d1c8 M	tests/unit/test_listed_change_check.py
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
count 1 (want 1): G0 scope: task TASK-280, commits 1, paths 2, failures 0
count 1 (want 1): deterministic_rule: files 346, changed paths 2, findings 0
count 1 (want 1): OPS-003: files 346, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4788 run, 0 failed, tests from bb904b1fb4c3cc66dfe5e56bc52af9b916382bd8, src from b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4256 tests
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

## The CI of main after the landing (the run list rec280l/at_main280/runs.json and check_out_main280.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48609584216,"event":"push","headBranch":"main","headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48609583997,"event":"push","headBranch":"main","headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67","status":"completed","workflowName":"aieos-checks"}]
tip b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67 prefix b9942255d1c8
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"b9942255d1c8c5cfd7e8753c29e45d63dfbbfc67"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): b9942255d1c8 M	src/aieos_bootstrap/listed_change_check.py
count 1 (want 1): b9942255d1c8 M	tests/unit/test_listed_change_check.py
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
