# TASK-349: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11594; landed by D-11595; these records D-11596. Not the owner's acceptance. Effect: advisory. Bound to the commit 6bd387736120d1f1e8e597ba291b25a02c1c5c3f on the branch task/TASK-349 (two commits, 21a75348668cdcfeb67b55bbcd128135b097ec90 and it, on main f828525157ad4dd772b048126f7fa5ad9bd5c552) and to the contract docs/tasks/TASK-349.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## The criteria
- AC1: met. main_run.record reads the run once through ci_read.read_run and refuses another branch, event, workflow or an unfinished run, a head that is not found on the first-parent line of refs/heads/main within MAX_LINE commits, and a mapped step name found twice.
- AC2: met. Only a mapped step that concluded failure gives a rule result; a success makes its article "passed", any other conclusion or an absent step "unjudged".
- AC3: met. With drift_only only the trigger commit is walked and no evidence.stale is made; without it reconcile and run_trigger behave as before.
- AC4: met. A run of the real run_trigger, reconcile and drift with a stand-in connection appends one violation.detected, and the same run again appends none (scratch output, below). Failed articles with no event are listed with why.
- AC5: met. "main-run <run id> --root <path> --repo <path> [--json]", exit codes and lines as contracted.
- AC6: met after the second commit. U2 and U3 below name sentences that still say too much or too little; none of them is a statement that AC6 asks for.
- AC7: met, by Reviews and Evidence below. The CI of main at the landed commit is read after the landing.

## What is true instead of three sentences of the contract
- KNOWN LIMITS (1): a commit inside a push is not judged by a step that reads the tip alone. The SEC-002 step reads every pushed commit, and its failure is recorded against the tip.
- KNOWN LIMITS (6): a run that was started again is refused when a mapped step name then comes twice, not always.
- AC3, "reads no accepted task": no DONE task's accepted commit is looked up. The records of a task whose last acceptance evaluated the trigger are still read.

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: the call that gives rule results to the trigger for main's CI run). Dated entry below.
- DEF-0247: open (not taken, reason (3); its resume condition is met).
- DEF-0115 (4), DEF-0101 (5), DEF-0105 (5), DEF-0185 (4), DEF-0248 (4): open (not taken, with the reason numbers of the open-items rule, as D-11587 ruled).
- DEF-0168: not related.

## Size
By machine from main to the evaluated commit: 12 files; outside tests 5 files, 207 lines added and 20 removed (limits 8 files, 500 lines). The contract's comment says 179 added and 15 removed for its scratch draft; the difference is the correction of D-11589 and the second commit's sentences.

## Reviews
First commit 21a75348668cdcfeb67b55bbcd128135b097ec90: decision agent (claude-opus-5-6, agent-afe1ef8aaf5227265, same lineage as the worker) and other model (claude-haiku-5-5, agent-a7ca6675e34db8840). Their findings led to the second commit (D-11592).
Second commit, the evaluated commit (both first lines name it): decision agent (claude-opus-5-6, agent-a0eb03e470e5df2dc, same lineage, not independent) and other model (claude-haiku-5-5, agent-ac5a4737ab8ebadd7; claude-opus-5-6 stands in its transcript only in the request's tool list, which declares an advisor tool, and in the metadata field advisorModel; no call or result of that tool was found). No class B from either. The other model reports no class U. The decision agent review reports U1 to U8 and W1 to W5. DISSENT, settled by D-11594 (3): the other model finds none of the contract's limits (1) to (7) untrue; the decision agent review finds (1) and (6) untrue in part (U5, U6), and aieos-checks.yml :573 to :575 and :631 to :635 show it for (1), main_run.py :97 to :101 for (6).

## The findings of the second round
- U1 (main_run._on_main: after MAX_LINE commits it says the head "is not on" the line, though it was not found within the bound), U2 (stale_trigger: "an article with none given stays uncovered" holds for an applicable article of a head that is no merge), U3 (main_run's docstring does not name the merge head), U7 (launcher.py cites lines of stale_trigger.py, and specification 4 :84 lines of reconcile.py, that moved): carried in the dated entry on DEF-0030. Each "Blocks v0.1: no".
- U4: after main's history was moved, the SEC-002 step may read the tip alone. Accepted limit, "Blocks v0.1: no": it needs a main whose history was moved, which would be its own decision.
- U5, U6: the contract's limits (1) and (6), answered above.
- U8: the new test of test_reconcile.py has no docstring of its own; its class names the criterion. Accepted limit, "Blocks v0.1: no".

## Accepted limits (each "Blocks v0.1: no")
Why no mend inside the task: D-11592 ruling (9) ends the polishing; a change of the code lapses both reviews.
- L-A. U4 above.
- L-B. U8 above.
- L-C. With drift_only the trigger still calls values_at, so an unreadable intent of a DONE task or decision matrix refuses the whole main-run; it fails closed and every failed article is listed.
- L-D. No test in the suite runs main_run through the real run_trigger, reconcile and drift; the test stand-ins do not assert the arguments of read_run or the clock value given to record; one test docstring names AC1 for what AC4 says. The scratch run below shows AC4 once, for the step "INV-001 verdict".
- L-E. Wording and line width: the module docstring of cli.py names no TASK-349 in its task list and does not describe main-run's exit codes and lines; reconcile_values' sentence is oblique; main_run does not say that refs/heads/main is the local ref of --repo; some lines are over 120 characters.
- L-F. Specification 7 does not name main-run, neither among its commands (section 3) nor in sections 5 and 7; outside the write set, owed with its next revision.

## Evidence
By machine at the evaluated commit: src/aieos_bootstrap/cli.py SHA-256 1d62d5a752863084f980b2c0f16eaf73a6edc8139e685b1e6823a9b107a204af, 78870 bytes, 1262 lines, numstat from main 54 9; src/aieos_bootstrap/main_run.py SHA-256 58474de1a2aa0f60061f5747650b340c9efb9f9241cde053149542f5ca4f06c0, 7878 bytes, 131 lines, numstat from main 131 0; src/aieos_bootstrap/reconcile.py SHA-256 ced760a52f56b3a5d777ee6449c70da4f29e05d4cecb4db6b293494c68a5483a, 29618 bytes, 514 lines, numstat from main 7 3; src/aieos_bootstrap/reconcile_values.py SHA-256 0ec5246457e07ca42722792f08266b17dfb7de8ead4550684b6020a6e2421e9e, 10975 bytes, 236 lines, numstat from main 1 1; src/aieos_bootstrap/stale_trigger.py SHA-256 0679b67732d17553ccfa7c934e94d28975648cb6495aebbdeda97b596a6a2fa6, 11773 bytes, 188 lines, numstat from main 14 7; tests/unit/test_cli.py SHA-256 5ab18a9a12f06c89321c56cfcc397f42cf819ee21bf68162717387417dc94e46, 27163 bytes, 505 lines, numstat from main 1 1; tests/unit/test_cli_init.py SHA-256 1f1c7725c4a945b0cf3b7a3a06a760898ff16077aeb6698a3fd29b8e559e0db1, 18546 bytes, 368 lines, numstat from main 1 1; tests/unit/test_cli_main_run.py SHA-256 363a24872336ca095cb677940b6b01e00f7ff62be96827b2ccbf007a8d9383d7, 4291 bytes, 93 lines, numstat from main 93 0; tests/unit/test_execution_status.py SHA-256 1f5d315166b4ede861ecfb2b67517c6c1f26b8a0ee9356442424afbd9843b430, 28095 bytes, 547 lines, numstat from main 1 1; tests/unit/test_main_run.py SHA-256 4cac7b04e9ad8d295f2fadbe0a5d09ff713060e0a80146cec237136486208b43, 9560 bytes, 171 lines, numstat from main 171 0; tests/unit/test_reconcile.py SHA-256 5985255e06255e92df79607ce8e95a226021546ca0d657e0048b582040fcd018, 62707 bytes, 1103 lines, numstat from main 22 0; tests/unit/test_stale_trigger.py SHA-256 5b2f05415118cee5086adcc20ff3059306903df67b388e7aa188640456efe7f6, 29101 bytes, 617 lines, numstat from main 27 0. Added lines: 523, of which with a byte outside printable ASCII (CR and tab among them): 0.
Rule steps over both commits: deterministic_rule 366 files, 12 changed paths, 0 findings; OPS-003 366 files, 0 findings. Lint: BANDIT-EXIT 0, PYFLAKES-EXIT 0.
Suite, one module per run, in a clone of the commit: unit 4802, integration 322, property 253; FAILING lines 0; SUITE-GATE-349M WRITER 0.
The scratch run of AC4, at the evaluated commit: "RUN 1 | result done | findings [] | appended 1 | duplicate 0 | unrecorded [] | log lines added 1 ['violation.detected']", "RUN 2 | result done | findings [] | appended 0 | duplicate 1 | unrecorded [] | log lines added 0 []".
Branch CI (task/TASK-349): aieos-checks and aieos-native completed, success, in the shape written before the push; mismatches 0. G0 scope commits 2, paths 12, failures 0; conformance base run outcome pass; GOV-003 base tests 5351 run, 3 failed (test_imports of test_cli, test_the_other_commands_still_parse of test_cli_init, test_the_cli_docstring_and_usage of test_execution_status, each pinning the import or command list).

## Not yet judged
The workflow has no per-article verdict step yet, so a real run shows INV-001, INV-002 and INV-004 as unjudged. Each real use reads an external service and is its own decision; none has run.
Measured in scratch after the acceptance (D-11596), with the text of the SEC-002 step (aieos-checks.yml :624 to :639) in bash 5.2.37 on Windows, not on the runner: with no list of pushed commits the step ends with exit 1, so main-run would record a violation although nothing was read; the other model had read success for this case. With an empty list, or with a commit whose file of added lines is missing, it ends with exit 0 and prints 0, so main-run would list the article as passed. Carried in the dated entry on DEF-0030.

## The landing
By D-11595: one push of the two commits to main (f828525157ad4dd772b048126f7fa5ad9bd5c552 to 6bd387736120d1f1e8e597ba291b25a02c1c5c3f), no force, after a secret and e-mail scan of each commit and a dry run, then a guarded fast-forward of the local main. No launched session was running (a process count of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51881825721 and aieos-native run 51881825746: both succeed, mismatches 0 (decided by: decision agent (A41, A51), D-11595; read before these records). Ran 4802 unit, 322 integration and 253 property tests; deterministic_rule: files 366, changed paths 0, findings 0; OPS-003: files 366, findings 0; five lines 'No issues identified.'; conformance base run outcome pass on base f828525157ad4dd772b048126f7fa5ad9bd5c552; G0 scope and the GOV-003 base tests printed 'no task', as expected; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path).

## Entries added to existing items (master plan revision 24)
DEF-0247 gets no entry: its resume condition is met, as stated above, and nothing new was found (D-11596 (4)).
Counting from batch 32 on: only an entry that records a new finding. TASK-349's records, DEF-0030: counts, it records that a step failing for lack of input is read as a failed rule, and three sentence points. So far in batch 32: 7 entries, 3 that count and 4 that do not.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items 74 (74 before); with 'Blocks v0.1: yes' 7 (7 before). Accepted limits 6 (L-A to L-F); batch 32's running total of limits is 29. Owed in all 131, unchanged; open items 74, so both numbers of revision 24 stand at 131 owed against 74 open and the roadmap orders the tasks. Batch 32: third accepted task.
