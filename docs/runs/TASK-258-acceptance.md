TASK-258 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-09). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9711, under A98 (2) and A100 (2) (the allow-list of product code is the decision agent's own decision, told to the owner afterwards) and D-9693 (the allow-list content), D-9694, D-9696, D-9697, D-9698; not the owner's acceptance and not a governor result. Bound to the head 3903114c6d9627afc2f9746cf16059b1f60cce8e of the branch task/TASK-258 (one task commit, tree fc2ef3c8b5bb6a80da5fb04919945abf34d0fc14, diff sha256 d029846dbcbb488da411860d1048b323ed60c48e03246f15cd22c5e22008ef6c) and to the contract docs/tasks/TASK-258.yaml (sha256 3abcc8a3d72871c09cc839d3fde99bb7674b18664654c9751cedccba13cbcd77, on main at d0253cf7dacd090422c23af6592a5e54982ffc58, base e3252b76440c118b236e159986e2aacbfb5de426). Risk high, autonomy L1, owner_kept_act true. No human reviewed this change. The other-model review is by claude-haiku-5-5 and the decision agent's own by claude-opus-5-5 (under A97 (5), A98 (1) a different model is the independence that counts); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-258 trailer adding three files: src/aieos_bootstrap/listed_change_check.py (500 lines; one public function safe(base_text, new_text) that decides with ast only whether the change of a listed file keeps the four promises of D-9693 C3, and returns False for everything it cannot show safe), tests/unit/test_listed_change_check.py (342 lines, 42 tests) and tests/property/test_listed_change_check_properties.py (63 lines, 3 tests). Nothing calls it: no list is written, and governor.py, the policy file, the workflow, the pins and the other tests are unchanged. gov-AIEOS stays at L1 and nothing is auto-accepted by this change. It is step T-B of plan A step 3; the governor version (T-A), the policy keys (T-C), the status suppliers and the workflow change (T-D) and the wiring (T-E) are later tasks.

## The reading of AC2 (e), set by decision D-9707
AC2 (e) says both that no Assign binds a name to an attribute rooted at an imported module unless it is the callee of a call, and that an ast node class of the six of AC4 may be read as the second argument of isinstance. The code applies both together: an ast class that is the second argument of isinstance is not an alias (the base line `names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}` of tests/unit/test_metrics_report.py needs it). The contract text is unchanged.

## The acceptance criteria
- AC1 (interface and purity): met. The module imports only ast (a test reads its own text); safe takes two str and returns exactly True or False; any other argument, text that does not parse, or a recursion error gives False; nothing in the repository imports it.
- AC2 (the grammar): met within the limits below. (a) imports as a sequence equal to the base and every import in the whitelist; (b) a changed top-level statement is a docstring, def, class or Assign of constants; no annotation; (c) def rules; (d) class rules; (e) every use of an imported module or name is a seeded pair, with the isinstance reading above; (f) self and cls; (g) dunders and forbidden names; (h) removal rule. The refusal of the generator-frame, builtins and Path.parser escapes is by the attribute whitelist _ATTRS (the 14 names of kind "other" of the seed run of D-9704).
- AC3 (shadowing, as narrowed by D-9697 C2 (e)): met; tests: a def inserted before the inherited `ROOT = Path` line, a new def named Path, a function-local name.
- AC4 (calls that write): the pair whitelist and the method whitelist are seeded from the base texts (D-9702 C7, D-9704 C3); the never-allowed method names are not in it and a test says so; a method call on any receiver that holds no import-bound name is allowed only by a whitelisted name. Met; the limit AC4 (iii) is named in the module docstring.
- AC5 (tests): met; see the map below.
- AC6 (unchanged): governor.py keeps its sha256 (the pin check passes); the workflow, the policy file, evaluation_policy.py and every existing test are unchanged. The git log of the two listed paths shows one commit, so the grammar was tested by AC5 only.
- AC7 (CI of the task branch): aieos-checks run 48209935245 and aieos-native run 48209935233, both success; Ran 4060, 287 and 246 tests; "GOV-003 evaluator change: yes (3 of 3 changed paths)"; "GOV-003 base tests: 4548 run, 0 failed" (the one number without a precedent, pre-registered and as expected); deterministic_rule and OPS-003: files 333, findings 0; five "No issues identified."; replay 21, passed 19, failed 0, not replayed 2. Met.
- AC8 (reviews): the Haiku 5.5 escape hunt (hand-back at line 37 of its transcript; no escape of the four promises found) and the decision agent's own review; the findings are ruled in D-9710 and D-9711.
- AC9 (records): Log lines in DEF-0194 and DEF-0195 and this record (the records commit); the new deferred item DEF-0200 for the test gaps.
- AC10 (limits): below.

## AC5, item by item: the test that covers it
- aliasing a module: test_the_escapes_of_the_review_of_design_v2_are_refused (`m = records`); getattr, vars, globals, locals, eval, exec, compile, open, setattr, delattr, type, input, breakpoint, memoryview, mock, patch, monkeypatch, MagicMock and dunders: test_forbidden_names_and_dunders_are_refused; __dict__: the same test; __import__: the same test; decorators, default-argument calls, class bodies with calls, annotations and AnnAssign: test_decorators_annotations_and_default_calls_are_refused and test_a_negative_constant_and_a_pass_body_are_not_in_the_grammar; constants that are calls and module-level code: test_module_level_code_other_than_definitions_and_constants_is_refused; a test body that patches machinery: `mock`, `patch` and `monkeypatch` in the forbidden-names test.
- E1 to E6 and G-b, G-c of the review of design v2: test_the_escapes_of_the_review_of_design_v2_are_refused (E1, E4, E5, G-b, G-c); test_e2_e3_e6_reach_nothing_through_a_module_outside_the_whitelist (E2, E3, E6: the bases import pickle, operator and warnings, so these cases are refused by the import rule: design v3 closes E2, E3 and E6 by the import whitelist (design_governor_version_v3_diff.md :17), and the chain tests `json.encoder.ESCAPE_DCT.update({})` (UT:166) and `Path("a").parser.sys.modules.pop("x")` (UT:133) cover a permitted module used in a changed body, as does test_other_escapes_through_whitelisted_modules_are_refused (json.dump, re.sub, ast.literal_eval, records.build, isinstance with a records class) and test_a_pair_that_is_not_seeded_is_refused).
- `Path(x).write_text('')`, `self.p.write_text('')`, `json.dump(obj, fp)`, `(x or y).write_text('')`, `records.check_log(b).write('')`, `p = pathlib.Path(...); p.write_text(...)`: test_the_review_cases_for_receivers_are_refused; the base forms `self.lines.append(x)` and `(match.group(7) or '0')[:6].ljust(6, '0')`: test_the_base_forms_of_the_listed_files_are_safe_when_added.
- `def Path(x)` before the inherited `ROOT = Path`: test_a_def_inserted_before_the_inherited_call_that_reads_it_is_refused; removal cases: the Removal class (four tests); the return type, non-str arguments and text that does not parse: the Interface class.
- the seed-miss test (`_unused = 0` added to every def and method of the two current listed files): the SeedMisses class; it passes with no exception.
- gc, inspect, ctypes, os and subprocess: covered as the base import of a listed file (test_a_base_that_imports_a_module_outside_the_whitelist_is_not_open) and as an added import (:69, and in a function :75-76); each of gc, inspect, ctypes, os and subprocess is covered by those import cases (under this grammar the import rule is the only way such a module can be reached; without an import the name is unbound and any call or read through it is refused by the method and attribute whitelists); their use in a changed body without an import is not tested, and is a test gap carried by DEF-0200, not an AC5 item (D-9711).
- the properties file: never raises, returns a bool, an added import gives False.

## Limits, each "Blocks v0.1: no"
- (1) A base text is assumed vetted: inherited statements are not judged again (the change reading B1, D-9694 C3 amended by D-9696); a base that already holds exec(...) at module level returns True against itself. Reason: the base was accepted under its own rules.
- (2) A call through a class name, such as Log.add(x, 1), can pass an argument to a whitelisted method that mutates its receiver; and a local that holds an object returned by a whitelisted function could be changed in place by a whitelisted method (update, pop, setdefault, add, append): the limit AC4 (iii), named in the module docstring and not tested; and an inherited module-level name that held an imported module's mutable object could be changed in place by a whitelisted method (there is none in the two current bases, which hold only tuples, strings and one compiled pattern at module level, and a listed change cannot add one, because a changed Assign must be a constant display; this follows from limit (1)).
- (3) Effects outside the four promises that the whitelists still allow: read_text reads any file, print writes standard output, unittest.main may be called in a def, re.compile fills the re cache, and ast.parse may write warnings to standard error (AC1 says the function writes nothing).
- (4) The grammar is argued and tested, not proved complete (the fallback of D-9694 C3 stays: option B or an empty list).
- (5) A builtin name missing from the fixed list _BUILTINS is caught only by the other clause of the removal rule (a removed name that remaining code reads); the list is fixed because the project's rule refuses the name __builtins__ (D-9708).
- (6) AC2 (b) accepts nested displays of constants; AC2 (d) does not check dunder or forbidden names of defs inside a class body; AC2 (e) carries an extra restriction that the contract text does not state (non-call attribute reads only for _ATTRS or the class's own stored attributes: D-9703); AC2 (g) adds help, license, credits, copyright, exit and quit (D-9703); AC2 (h) counts Name nodes of every context, so a local variable named like a removed def causes a false refusal on the safe side.
- (7) The module has 500 lines against the contract's header comment of 300 (accepted at D-9703); rule 15's limit is 500.
- (8) Two tests are named "is refused" while their first assertion is a positive control (test_a_pair_that_is_not_seeded_is_refused, tests/unit/test_listed_change_check.py :226-229, and test_removing_a_class_member_that_is_read_is_refused, :277-284): the names are incomplete, the behaviour is right; DEF-0200.
- (9) The list of D-9693 holds one product file and its test, so the first raise (ten landed HIGH tasks on listed paths, A98 (2)) cannot rest on it (AC10 of the contract); nothing calls this module until T-A and T-E.
- (10) The trial ran on Windows with Python 3.14.0; the CI runs on its own (3.12); the branch CI passed.
- (11) The AC2 closing clause ("any node type not named below returns False") is read as: node types outside the forms that the module handles in defs (ordinary control flow and expressions, lines 211-347 of the module) return False; those forms touch none of the four promises, and the base forms of AC5 and the seed-miss test need them (D-9711).
- (12) AC3: base_bound counts any top-level binding of the base, wider than "its own base version"; the rebinding statement is itself judged in full, so the promises hold.
- (13) AC4 (i): the file:line and the reason of each seed pair are in the contract (TASK-258.yaml AC4), not in the module.

## The count (master plan section 6 point (6) (c))
A product task that builds the check of T-B of plan A step 3; DEF-0194 and DEF-0195 stay open (the governor version, the policy keys and the workflow change are later tasks). One new deferred item, DEF-0200.

## The comparison of the task branch CI, unedited
```
07ea9622f777f8c6e5333f88fb76e976457205fd7326590712f4d78080ab5fdf *check_task258.sh
ids: tip 3903114c6d9627afc2f9746cf16059b1f60cce8e contract commit d0253cf7dacd090422c23af6592a5e54982ffc58 contract base e3252b76440c118b236e159986e2aacbfb5de426 contract sha256 3abcc8a3d72871c09cc839d3fde99bb7674b18664654c9751cedccba13cbcd77 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t258p/at_t258_branch/log_48209935245.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"3903114c6d9627afc2f9746cf16059b1f60cce8e"
count 1 (want 1): "headBranch":"task/TASK-258"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-258 contract commit d0253cf7dacd090422c23af6592a5e54982ffc58 base e3252b76440c118b236e159986e2aacbfb5de426
count 1 (want 1): G0 contract sha256 3abcc8a3d72871c09cc839d3fde99bb7674b18664654c9751cedccba13cbcd77
count 1 (want 1): 3903114c6d96 A	src/aieos_bootstrap/listed_change_check.py
count 1 (want 1): 3903114c6d96 A	tests/property/test_listed_change_check_properties.py
count 1 (want 1): 3903114c6d96 A	tests/unit/test_listed_change_check.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-258, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 333, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 333, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4548 run, 0 failed, tests from e3252b76440c118b236e159986e2aacbfb5de426, src from 3903114c6d9627afc2f9746cf16059b1f60cce8e
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4060 tests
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
b843d08950e666e96fb295342505a30684f923d86dac1242c1f6b52faf325eea *check_main258.sh
tip 3903114c6d9627afc2f9746cf16059b1f60cce8e prefix 3903114c6d96
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"3903114c6d9627afc2f9746cf16059b1f60cce8e"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 3903114c6d96 A	src/aieos_bootstrap/listed_change_check.py
count 1 (want 1): 3903114c6d96 A	tests/property/test_listed_change_check_properties.py
count 1 (want 1): 3903114c6d96 A	tests/unit/test_listed_change_check.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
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
