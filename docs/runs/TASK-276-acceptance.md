TASK-276 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9978, after the decisions D-9963 to D-9977; not the owner's acceptance and not a governor result. Bound to the head e9dd355e3be9cf17fc0b3ff3315fb40553e60d85 of the branch task/TASK-276 (one task commit, tree b4c8798f7804f08bbb6e6f99ec24104f06b89c8b, diff sha256 4811109f41ef270a18cb523d893183c8f0c3b430c90d8e948490335e200fbfed) and to the contract docs/tasks/TASK-276.yaml (sha256 27e6dbab5fa8d7c313b5dc4d60302f81c26082897b1f31460a2d765daf5c36d1, on main at 308d408a8ce8b5f2e68c303cc6aabcd3915eca94, base c8ff21b7824e178f16bb3c779a25613adda4aa18). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-276 trailer: TWO NEW files and EIGHT MODIFIED. New: src/aieos_bootstrap/status_flow.py (the pure module, flow_lines(events, read_limit); it imports only deferred_flow; numstat +70) and tests/unit/test_status_flow.py (21 tests in four classes; numstat +301). Modified: src/aieos_bootstrap/cli.py (the status docstring, three imports, the helpers _flow_limit_at_head and _flow_text and the return line of _status; +39 -1), src/aieos_bootstrap/execution.py (the new function log_events; +20), src/aieos_bootstrap/deferred_flow.py (one docstring sentence; +2 -2), src/aieos_bootstrap/flow_limit.py (one docstring sentence and DEF-0208's R1; +5 -4), tests/unit/test_cli.py (the import whitelist of TASK091AC5Module.test_imports and its docstring; +5 -3), tests/unit/test_execution_status.py (one expectation; +1 -1), tests/unit/test_flow_limit.py (DEF-0208's T1 to T3; +4 -2) and tests/unit/test_status_deferred.py (one expectation; +1 -1). It builds DEF-0158 task (iii), the printing of the flow lines in `aieos status` (specification 7 :58, specification 2 :232), and closes DEF-0208 (the claims of the flow-limit reader that no test pins). The text form of status ends, after the log-only line, with the exceeded line, the so-far line and the finding of the limit's reader, only when the log holds an accepted task; HEAD is read once in the pinned rev-parse form and the limit at that id; --json, STATUS_KEYS, status_report and every exit code are unchanged. gov-AIEOS stays at L1. The records commit of TASK-275 and this task's contract commit were pushed together (rule 15 push 1, D-9974).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t276k/t276.diff and of the tip files in the clone t276c/c)
- AC1 to AC8 (the behaviour, the finding, the out-of-form and exception lines, the second read, the unchanged outputs, the purity): met. They rest on the 21 tests of test_status_flow.py (the suite in the CI: "Ran 4227 tests") and on the traces of both reviews; the variants: V1 (the flow printed under --json) fails the json test alone, V2 (the limit read with no acceptance) fails the two no-acceptance tests, V3 (a refused finding not printed) fails the head and the finding tests (t276e/variant_276_v1_out.txt, v2 and v3).
- AC9 (the three frozen changes): met; exactly test_execution_status.py :456, test_status_deferred.py :149 and test_cli.py's whitelist and docstring; the TASK-091 AC5 tests hold (os only as os.environ, no compile in cli.py).
- AC10 (scope and bytes): met. The task commit adds or modifies the ten paths of the write set and no other, with the AC10 hashes and the numstat of the contract (the commit script read the ten hashes and the ten numstat pairs by command and checked that the task tree equals the clone's tree plus the contract file; the route checked the tree and the diff hash).
- AC11 (CI of the task branch): met. Both runs success; Ran 4227, 287 and 246 tests; "GOV-003 evaluator change: yes (10 of 10 changed paths)"; deterministic_rule and OPS-003: files 345, findings 0; five "No issues identified."; "GOV-003 base tests: 4739 run, 3 failed" with exactly the three predicted failing names; the comparison with the shape file made before the push printed "mismatches: 0", with the aieos-checks log readable. The CI of main after the landing is compared below; each comparison is led by the run list of its fetch (the run ids, branch, head and conclusion), unedited.
- AC12 (reviews): below.
- AC13 (records and limits): below.
- AC14 (DEF-0208): met. T1, T2 and T3 (test_flow_limit.py :587, :605 and :623) and R1 (flow_limit.py :76-78) are applied exactly as the contract states; the suite passed, so each case gives the result DEF-0208 states.

## Departures
None. T1 to T3 and R1 are DEF-0208's decided texts, applied exactly as AC14 states. A flaw in a decided text is a limit of that text, not a departure of the task (limit (u) below).

## The reviews
Two read-only reviews of the tip e9dd355e3be9cf17fc0b3ff3315fb40553e60d85, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent aac7008731f657215; brief t276k/review_brief_t276.txt 5bce5d849680bed92f12369d0ce792740260eb0e5ef6763b8f2f78a5f1f62892; record t276k/review_out_raw_t276_t.txt (9389 bytes, sha256 ab5554714d94dbc1b09e987d52b6fc8631f9cd3af3c7b3b53e8971fac2989de6). R1's transcript holds claude-opus-5-5 only in the declaration of an advisor tool that was never called (D-9978); every message is Haiku 5.5.
- Review g, the decision-agent review: claude-opus-5-5, agent ab0cc4595d5160337; brief t276k/review_g_brief_t276.txt 6d6f9ef70616310ad85d54b30dd741b741767e14cac3ab56a41a7f3af72e341e; record t276k/review_out_raw_t276_g.txt (10172 bytes, sha256 667d1302a120411b974bc07626a8cc509d155c0edccabb0b323789153b272721).
- Both found the scope exact (ten files), the numstat as AC10 says, the three frozen changes exactly those of AC9, status_flow.py pure by its test (the imports are exactly deferred_flow), no string exactly valid, accepted or approved (OPS-003), and the variant outputs equal to the claims. Their findings are the limits (k) to (x) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) to (j), copied by script from AC13 of the contract (docs/tasks/TASK-276.yaml :167-175): (a) the log is read twice by the status command: an append between the two reads shows only in the flow lines; (b) when the second read gives findings or raises, nothing is printed about the flow; (c) --json holds no flow and starts no git process; (d) HEAD is that of the Git repository that encloses the root; (e) the finding is printed when at least one acceptance exists, and HEAD and the limit are read only then; (f) status_flow's two defaults repeat flow_limit's and a test pins their equality; (g) the purity test is a denylist and not a proof; (h) the flow line is advisory: no exit code changes and nothing is blocked; (i) the base tests were run on a scratch commit; (j) the first whole-unit run timed out and the suite was then run one module per process, three times in all. The "not built" marks of specification 7 :58 and specification 2 :232 are a separate specification change-set after the task.
- (k) (added at the acceptance) the limit is read from .aieos/project.yaml in the top tree of the commit at HEAD of the repository that encloses the root (claude_code_shell_allow.py :388-392), not from the root. When the root is a subfolder of that repository, the limit read is not the project's. Blocks v0.1: no.
- (l) (added) with an accepted task, the text form starts up to four git processes: one rev-parse through gitread.run, and the cat-file calls of read_policy_text. Each has its own timeout, so a hung git delays status. Nothing is blocked, and the delay was not measured. Blocks v0.1: no.
- (m) (added) one finding text, "head: rev-parse HEAD gave no commit id", stands for every HEAD failure: no repository, an unborn HEAD, git not found, a timeout, or a refused form. A project outside Git prints it on every text status that has an acceptance. Blocks v0.1: no.
- (n) (added) a BaseException of the second read, of the helper or of read_limit passes; "never raises" and "nothing escapes" speak of Exception. A ValueError whose `__str__` raises escapes flow_lines, and cli's helper catches it. Blocks v0.1: no.
- (o) (added) the finding line calls the answer's own batch and max_rise "the defaults". flow_limit answers error and refused with 5 and 0, so the printed values are the defaults today, but status_flow does not check it. test_a_finding_is_printed_with_the_defaults uses batch 1. Blocks v0.1: no.
- (p) (added) the finding is printed also when no other flow line is printed. This is AC4's choice, against the words "beside the flow line" of specification 2 :232. Blocks v0.1: no.
- (q) (added) test gaps; on each, a wrong implementation passes all 21 tests: the rise of the exceeded and so-far lines is never told apart from the end count, because every window starts at 0; every test uses max_rise 0, and no test has two complete batches; no HEAD case has a valid id with a non-zero exit, or a 64-hex id; the order test compares only the text before " ("; no variant is saved for HEAD read without the pinned form, it is caught by tracing only, at test_status_flow.py :239; the real gitread.run and flow_limit.read_flow_limit are never run by these tests, and the absolute-root check uses an already absolute ROOT; three command tests assert weakly: the seven deferred keys by count, --json by one line, and the failing second read by the absence of "flow:". Blocks v0.1: no.
- (r) (added) the structural tests of TASK-093 (TASK093AC5Modules and the AC2 test) do not reach _flow_text, _flow_limit_at_head and execution.log_events. Blocks v0.1: no.
- (s) (added) the purity denylist (limit (g)) still does not see: `__class__`, `__subclasses__`, `__bases__`, `__mro__`, `__globals__`, `__builtins__`, `__dict__` and f_globals; type, vars, locals, dir, breakpoint, exit, quit, read_text, perf_counter and monotonic; the attribute chain deferred_flow.deferred_items, transitive imports, and what the injected read_limit does. "Starts no process" holds for status_flow's own code; the callable that cli passes starts git. Blocks v0.1: no.
- (t) (added) wording: cli.py :86 says that a complete batch not exceeded prints nothing, while a finding is still printed there, and the docstring does not list "flow: not computed (...)" or the "head:" finding; cli.py :559 "that read" means the second log read; status_flow.py :18 "gives no line" means no exceeded line; flow_limit.py :91 "through ... status_flow" means through the callable that cli passes to status_flow, and it omits "only when an acceptance exists"; the docstring at test_flow_limit.py :600-603 names five of its seven cases; the docstring at :491-494 and the test name at :619 do not describe the DEF-0208 cases. Blocks v0.1: no.
- (u) (added) DEF-0208's T1 first case ('&a' + NBSP + 'deferred_flow: 1\n') gives error also through the non-ASCII clause (flow_limit.py :179-180). So it pins the false finding, but not the str.split on a no-break space as its cause. Its second case pins the outcome, not the (g2) reading (DEF-0208 (d4)). flow_limit.py :74-78 calls both "stated and pinned". T1's text is DEF-0208's own, and by DEF-0208's Method this is a limit. Blocks v0.1: no.
- (v) (added) specification 7 :58 and specification 2 :232 still say "not built" until the separate specification change-set. Blocks v0.1: no.
- (w) (added) D-9977's model check matched a tool declaration. A later check reads the model only from the assistant messages. Blocks v0.1: no.
- (x) (added) the prompt bytes of the reviews were not machine-compared with the briefs, and the AC12 questions were not word for word (accepted at D-9977). Blocks v0.1: no.
- Carried: no item. DEF-0208 closes by the Method of that item (a new finding of its reviews that changes no number and blocks nothing becomes a stated limit, not a new item).

## Notes
- N1: routing notes, each ruled in the decision named: the miscount of a line count (D-9965, D-9966), the three failing frozen cli tests of the first trial run (D-9967), the broken bandit install and the guard refusals of the venv commands (D-9970, D-9971), the substring count (D-9976), the numbering shift to D-9977 for push 2.
- N2: the aieos-checks log was readable at the push-1 read, the branch read and the main read of this task.

## Touched items not done (the touch search of the contract named these open items besides DEF-0158 and DEF-0208; master plan section 6 point (6) (b), :111; the reasons are those of D-9973)
- DEF-0024: its trigger is the checker, the evaluator or a workflow revision; TASK-276 changes none of them.
- DEF-0030: its trigger is the stale-evidence re-verify task; not this task.
- DEF-0042: scheduled for v0.2 or later.
- DEF-0050: its trigger is resume_check or a caller of stale; TASK-276 changes neither.
- DEF-0055: its trigger is evaluation.py or a state projection; not changed.
- DEF-0056: its trigger is record_evaluation or evaluate_task's event id; not changed.
- DEF-0057: its trigger is drift.violations; not changed.
- DEF-0059: its trigger is a first caller of execute or writer.held_lease; log_events is neither.
- DEF-0071: its trigger is evaluation.py or records.py; not changed.
- DEF-0101: its trigger is the real runtime starter; not changed.
- DEF-0105: its trigger is launcher.import_task, run_task or a task reading .aieos/tasks/; not changed.
- DEF-0131: its trigger is REPLAN or ESCALATE in launcher.py or execution.py; log_events concerns neither.
- DEF-0137: its trigger is the acceptance replay; not changed.
- DEF-0142: not scheduled; it waits for its fix route and an owner answer.
- DEF-0152: its trigger is the contract of BT3; not this task.
- DEF-0157: its trigger is a change of execute, the hook paths, run_task or import_task; log_events is a new reader and changes none of them.
- DEF-0180: its trigger is a change of claude_starter.py; not changed.
- DEF-0185: its trigger is a change of cli.py's evaluate command or of EVIDENCE_DEFINING_PATHS; only the status path changed.
- DEF-0190: its trigger is the derived-channel check or a profile requirement; not changed.
(The reasons are those of D-9973; master plan :111 (b).)

## The touched items (contract: DEF-0158 is the item of the task; DEF-0208 is taken in)
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): touched, NOT done. Task (iii) is built (the function, the reader of the key, their repairs and now the printing of the flow lines in `aieos status`); DEF-0201 and task (iv), the warning line of `aieos approve`, remain. One Log line is added by the records commit. Stays open, Blocks v0.1: no.
- DEF-0208: done. Its T1 to T3 and R1 were applied exactly as AC14 states; the points that its reviews found are the limits (k) to (x) above, and no new item is opened. The Status line changes from open to done and one Log line is appended.
- DEF-0201 is not triggered: nothing here reads the Work Order field deferred_items.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.

## The CI of the task branch (the run list t276k/at_t276_branch/runs.json and check_out_t276.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48511347426,"event":"push","headBranch":"task/TASK-276","headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48511347346,"event":"push","headBranch":"task/TASK-276","headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85","status":"completed","workflowName":"aieos-native"}]
ids: tip e9dd355e3be9cf17fc0b3ff3315fb40553e60d85 contract commit 308d408a8ce8b5f2e68c303cc6aabcd3915eca94 contract base c8ff21b7824e178f16bb3c779a25613adda4aa18 contract sha256 27e6dbab5fa8d7c313b5dc4d60302f81c26082897b1f31460a2d765daf5c36d1 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t276k/at_t276_branch/log_48511347426.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85"
count 1 (want 1): "headBranch":"task/TASK-276"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-276 contract commit 308d408a8ce8b5f2e68c303cc6aabcd3915eca94 base c8ff21b7824e178f16bb3c779a25613adda4aa18
count 1 (want 1): G0 contract sha256 27e6dbab5fa8d7c313b5dc4d60302f81c26082897b1f31460a2d765daf5c36d1
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/cli.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/execution.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): e9dd355e3be9 A	src/aieos_bootstrap/status_flow.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_cli.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_execution_status.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_flow_limit.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_status_deferred.py
count 1 (want 1): e9dd355e3be9 A	tests/unit/test_status_flow.py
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
count 1 (want 1): G0 scope: task TASK-276, commits 1, paths 10, failures 0
count 1 (want 1): deterministic_rule: files 345, changed paths 10, findings 0
count 1 (want 1): OPS-003: files 345, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4739 run, 3 failed, tests from c8ff21b7824e178f16bb3c779a25613adda4aa18, src from e9dd355e3be9cf17fc0b3ff3315fb40553e60d85
lines starting FAIL: or ERROR: 3 (want 3, the failing names of the local base-tests run)
count 1 (want 1): FAIL: test_imports (test_cli.TASK091AC5Module.test_imports)
count 1 (want 1): FAIL: test_over_the_real_status_report (test_execution_status.TASK093AC4Command.test_over_the_real_status_report)
count 1 (want 1): FAIL: test_not_ready_with_a_blocking_item_open (test_status_deferred.TASK264AC2Lines.test_not_ready_with_a_blocking_item_open)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4227 tests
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

## The CI of main after the landing (the run list rec276l/at_main276/runs.json and check_out_main276.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48516124469,"event":"push","headBranch":"main","headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48516123392,"event":"push","headBranch":"main","headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85","status":"completed","workflowName":"aieos-checks"}]
tip e9dd355e3be9cf17fc0b3ff3315fb40553e60d85 prefix e9dd355e3be9
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"e9dd355e3be9cf17fc0b3ff3315fb40553e60d85"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/cli.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/execution.py
count 1 (want 1): e9dd355e3be9 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): e9dd355e3be9 A	src/aieos_bootstrap/status_flow.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_cli.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_execution_status.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_flow_limit.py
count 1 (want 1): e9dd355e3be9 M	tests/unit/test_status_deferred.py
count 1 (want 1): e9dd355e3be9 A	tests/unit/test_status_flow.py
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
