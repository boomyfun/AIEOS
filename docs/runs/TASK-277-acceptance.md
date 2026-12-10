TASK-277 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-9992, after the decisions D-9980 to D-9991; not the owner's acceptance and not a governor result. Bound to the head f0e0417c21109ad871700e55f53521f4fd2da069 of the branch task/TASK-277 (one task commit, tree d0e4617892010a9230a4cedd986cbcc2810ac09a, diff sha256 abe603714c7c52762c2495cea578a4495eee6b3f3070afc393fb4b18af8b3903) and to the contract docs/tasks/TASK-277.yaml (sha256 1bfbcaa55b3e70904163171159a28038c7e2be3930473f7bb35af977946cdf94, on main at b1024457e16788a976375783bdd2d61336e29409, base 386e806283877ac75ed94f2bf5663451a4b380be). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-277 trailer: ONE NEW file and THREE MODIFIED. New: tests/unit/test_cli_approve_flow.py (10 tests in two classes, TASK277Line and TASK277Docs; numstat +187). Modified: src/aieos_bootstrap/cli.py (the helper _approve_flow, two lines of _approval and the approve paragraph of the module docstring; +26 -2), src/aieos_bootstrap/deferred_flow.py (one docstring clause; +2 -2) and src/aieos_bootstrap/flow_limit.py (one docstring clause; +2 -2). It builds DEF-0158 task (iv), the warning line of `aieos approve` (specification 7 :58): the "done" answer, and no other answer or command, ends its findings with the exceeded line "flow: limit exceeded (...)", in the text form as a `finding:` line and under --json as the last entry of findings (the four keys unchanged), only when the log holds an accepted task and the last complete batch is over the limit; the log is read a second time after approval_act; nothing is blocked and no exit code changes. No existing test changes. gov-AIEOS stays at L1. The records commit of TASK-276 and this task's contract commit were pushed together (rule 15 push 1, D-9987).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t277k/t277.diff and of the tip files in the clone t277t/c)
- AC1 to AC9 (the line in the text form and under --json, no acceptance, edit and reject, the refused and out-of-form answers, the exceeded line only, the failures, the order of the second read, the three docstrings and no change of an existing test): met. They rest on the 10 tests of test_cli_approve_flow.py (the suite in the CI: "Ran 4237 tests") and on the traces of both reviews, which judged by reading (no variant was run: none was released, D-9983, D-9985).
- AC10 (scope and bytes): met. The task commit adds or modifies the four paths of the write set and no other, with the AC10 hashes and the numstat of the contract (the commit script checked the four hashes and the four numstat pairs by command and that the task tree equals the clone's tree plus the contract file; the route checked the tree and the diff hash).
- AC11 (CI of the task branch): met. Both runs success; Ran 4237, 287 and 246 tests; "GOV-003 evaluator change: yes (4 of 4 changed paths)"; deterministic_rule and OPS-003: files 346, findings 0; five "No issues identified."; "GOV-003 base tests: 4760 run, 0 failed" with no failing name (src from the tip); the comparison with the shape file made before the push printed "mismatches: 0", with the aieos-checks log readable. The CI of main after the landing is compared below; each comparison is led by the run list of its fetch (the run ids, branch, head and conclusion), unedited.
- AC12 (reviews): below.
- AC13 (records and limits): below.

## Departures
None. Limit (d) of the contract counts the git processes wrongly; it is corrected as limit (j) below, in this record, and the docstring is not changed (AC10 pins the bytes of cli.py).

## The reviews
Two read-only reviews of the tip f0e0417c21109ad871700e55f53521f4fd2da069, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only (D-9978). The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent ad2a754b0c29c8e7b; brief t277k/review_brief_t277.txt 0e5e775d3b4ac90bc64f7e3056288320cb360d96b0a21d58b346347513616a86; record t277k/review_out_raw_t277_t.txt (8732 bytes, sha256 0e818783f6954734469941b3a9411f9aa1bd8e2cce01b046fcdbe04be6f20e5d).
- Review g, the decision-agent review: claude-opus-5-5, agent a1a5ed703fb580996; brief t277k/review_g_brief_t277.txt 5f62cb90c7f52e030ba2dc56e051d8a8b1b7f32a444647fe48433a4b71c8c36c; record t277k/review_out_raw_t277_g.txt (7312 bytes, sha256 df94f6a0713990c8d4f126963434a6bcf88f66617dd11fddc579655e5b685aed).
- Both found the scope exact (four files), the numstat as AC10 says, no existing test changed (the TASK-091 AC5 and TASK-096 tests hold), the wording and place of the line as specification 7 :58 says, no string exactly valid, accepted or approved (OPS-003), and answered the cases of AC12 one by one. Both found limit (d) wrong. Their findings are the limits (j) to (q) below. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) to (i), copied by script from AC13 of the contract (docs/tasks/TASK-277.yaml :128-140): (a) the log is read a second time after approval_act: an append between the two reads shows only in the line (approve's own two appends are neither an acceptance); (b) a second read that gives findings or raises, or a raise in the helper, prints nothing; (c) the limit is read at HEAD of the repository that encloses the root; (d) up to four git processes start, only when the log holds an accepted task, after the records are written and also under --json; no timeout bound is stated; (e) the line is about the whole log, not the task approved; (f) the finding of the limit's reader and every "not computed" case are not shown by approve: when the limit read gives error or refused, the line uses the defaults (batch 5, max_rise 0); (g) the local per-module cap of 110 s: tests/unit/test_writer.py, which this task does not touch, ran 213 tests in 98.6 s at TASK-276 and was cut off at 110 s in the first run of this trial (exit 124, every test reported before the cut ok); its rerun alone ran 213 tests with no failure; (h) the tests use stand-ins for the log read, git and the limit reader, never the real ones; (i) the specification change-set (the stale citation, the "not built" marks and the prefix reading) is a separate change after the task.
- (j) (added at the acceptance; correction of (d)) with an accepted task in the log, the done answer of `aieos approve` starts at most five git processes: one rev-parse through gitread.run (timeout 30 s) and up to four cat-file calls of read_policy_text (the commit, the root tree, the state tree and the policy blob, 10 s each; claude_code_shell_allow.py :388, :392, :395). That is about 70 s in the worst case, not measured. The count "up to four" and the words "no timeout bound is stated" in (d) are wrong. The docstring of cli.py :138 ("up to four git processes start") and limit (l) of docs/runs/TASK-276-acceptance.md carry the same undercount. Neither is repaired in place: the bytes pinned by AC10 and the committed record stand. Blocks v0.1: no.
- (k) (added) test gaps; on each, a wrong implementation passes all the tests: the defaults (batch 5, max_rise 0) on a refused, error or raising limit read, or a failed rev-parse, under approve (limit (f) untested); the exceeded line together with a so-far line or a reader finding; a complete batch that is not exceeded; a second read giving events and findings together; the approval_act raise subtest checks only the exit code and the helper count, not the output, and patches no flow stand-in; no test shows that commands other than approve, edit and reject print no flow line; the arguments given to the log, gitread.run and read_flow_limit stand-ins are never checked; the JSON order is not tested with a non-empty findings list. Blocks v0.1: no.
- (l) (added) TASK277Docs checks only that 'TASK-277' and 'aieos approve' occur. The base docstrings of cli.py and flow_limit.py already held 'aieos approve', and "prints only the exceeded line" is never checked. Blocks v0.1: no.
- (m) (added) tests/unit/test_cli_approve.py :5-7 ("no test ... runs Git or starts a process; the only files read are ...") is now stale. The TASK-096 done paths call the real execution.log_events on 'C:/approve-root-96' and pass only because no log is there; with a log holding an acceptance, git would start. The new module's docstring claim that every test uses stand-ins does not hold for the raise subtest and TASK277Docs. Limit (h) does not cover this. Blocks v0.1: no.
- (n) (added) "Never raises" in the docstring of _approve_flow speaks of Exception. A BaseException passes, as elsewhere. Blocks v0.1: no.
- (o) (added) limit (g) quotes only TASK-276's 98.6 s. This trial's rerun of tests/unit/test_writer.py ran 213 tests in 99.881 s, about 10 s under the 110 s cap. Blocks v0.1: no.
- (p) (added) the trial's base-tests output names the clone commit of the trial, not the tip. The binding base-test run is the CI's: "4760 run, 0 failed, ... src from" the tip. Blocks v0.1: no.
- (q) (added) the second log read runs on every approve done answer, and its cost is unbounded and not measured. A line computed with the defaults gives no sign that defaults were used. Blocks v0.1: no.
- Carried: no item.

## Notes
- N1: routing notes, each ruled in the decision named: the miscount of a file's string count (D-9989), the miscount of a script's line count (D-9990), the numbering shifts to D-9991 for push 2, the guard form of the brief check and of the checkpoint text (D-9989, D-9991).
- N2: the aieos-checks log was readable at the push-1 read, the branch read and the main read of this task.

## Touched items not done
- DEF-0101: its trigger is the real runtime starter; not changed.
- DEF-0105: its trigger is launcher.import_task, run_task or a task reading .aieos/tasks/; not changed.
- DEF-0142: not scheduled; it waits for its fix route and an owner answer.
- DEF-0152: its trigger is the contract of BT3; not this task.
- DEF-0180: its trigger is a change of claude_starter.py; not changed.
- DEF-0185: its trigger is a change of cli.py's evaluate command or of EVIDENCE_DEFINING_PATHS; only the approve path changed.
- DEF-0190: its trigger is the derived-channel check or a profile requirement; not changed.
(The reasons are those of D-9973 and of TASK-276's acceptance; master plan :111 (b).)

## The touched items
- DEF-0158 (docs/Deferred/DEF-0158-the-product-s-controls-against-deferred-work-growth.md): stays open. Task (iv) is built; the specification change-set (the "not built" marks of specification 7 :58 and specification 2 :232, the stale citation and the prefix reading) is still owed, and the item becomes done when that change-set lands. One Log line is added by the records commit. Blocks v0.1: no.

## The count (master plan section 6 point (6) (c))
A product task. Rises as at TASK-255, unchanged by product tasks: batch 13's rise 3 of 6, batch 14's rise 0 of 4. DEF-0158 stays open.
## The CI of the task branch (the run list t277k/at_t277_branch/runs.json and check_out_t277.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48531097540,"event":"push","headBranch":"task/TASK-277","headSha":"f0e0417c21109ad871700e55f53521f4fd2da069","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48531097173,"event":"push","headBranch":"task/TASK-277","headSha":"f0e0417c21109ad871700e55f53521f4fd2da069","status":"completed","workflowName":"aieos-native"}]
ids: tip f0e0417c21109ad871700e55f53521f4fd2da069 contract commit b1024457e16788a976375783bdd2d61336e29409 contract base 386e806283877ac75ed94f2bf5663451a4b380be contract sha256 1bfbcaa55b3e70904163171159a28038c7e2be3930473f7bb35af977946cdf94 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t277k/at_t277_branch/log_48531097540.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"f0e0417c21109ad871700e55f53521f4fd2da069"
count 1 (want 1): "headBranch":"task/TASK-277"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-277 contract commit b1024457e16788a976375783bdd2d61336e29409 base 386e806283877ac75ed94f2bf5663451a4b380be
count 1 (want 1): G0 contract sha256 1bfbcaa55b3e70904163171159a28038c7e2be3930473f7bb35af977946cdf94
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/cli.py
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): f0e0417c2110 A	tests/unit/test_cli_approve_flow.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-277, commits 1, paths 4, failures 0
count 1 (want 1): deterministic_rule: files 346, changed paths 4, findings 0
count 1 (want 1): OPS-003: files 346, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4760 run, 0 failed, tests from 386e806283877ac75ed94f2bf5663451a4b380be, src from f0e0417c21109ad871700e55f53521f4fd2da069
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4237 tests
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

## The CI of main after the landing (the run list rec277l/at_main277/runs.json and check_out_main277.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48534627026,"event":"push","headBranch":"main","headSha":"f0e0417c21109ad871700e55f53521f4fd2da069","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48534626873,"event":"push","headBranch":"main","headSha":"f0e0417c21109ad871700e55f53521f4fd2da069","status":"completed","workflowName":"aieos-native"}]
tip f0e0417c21109ad871700e55f53521f4fd2da069 prefix f0e0417c2110
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"f0e0417c21109ad871700e55f53521f4fd2da069"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/cli.py
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/deferred_flow.py
count 1 (want 1): f0e0417c2110 M	src/aieos_bootstrap/flow_limit.py
count 1 (want 1): f0e0417c2110 A	tests/unit/test_cli_approve_flow.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (4 of 4 changed paths)
count 4 (want 4): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 4 changed paths are owner-kept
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
