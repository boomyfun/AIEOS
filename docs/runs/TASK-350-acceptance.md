# TASK-350: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11610; landed by D-11611; these records D-11612. Not the owner's acceptance. Effect: advisory. Bound to the commit 82465d8a29132f94a83d7e6d0b0b99972ea5df6e on the branch task/TASK-350-b (four commits 7e238d123f4e0d9676b7f42dbf473e41697dae32, b7a72fc7286245b832130282a79f30f4911b6760, 4e6b8a9b1594ce9378a6417bf5373d136ffbfdf0 and it, on main b6c2344a88c703e7b4af518aeabf157d920aaec8) and to the contract docs/tasks/TASK-350.yaml. Risk critical; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## Slips and stops of this task
- The four commits were first made without the line "AIEOS-Task: TASK-350" and pushed to task/TASK-350 (tip aa20ded7fccbd894f1c5df033ddaeabe8d80e96e). Both runs there ended success while G0 printed "no task" and the task steps judged nothing. That run is no evidence. The same trees were committed again with the line on task/TASK-350-b (tree of both tips 51f102b8e60118b664d0a025dcd0332ab5882b4d); the old branch stays. The decision agent's approvals up to D-11607 did not see the missing line either (D-11608 (1)).
- The expected CI shape of the first push said SEC-003 1; the step counts per commit and path and prints 3 (D-11607 (1)).
- A red suite on the third commit of the first round (a comment named a folder that a test refuses), mended in the fourth commit (D-11604).
- A scratch command with another time limit than the guard allows was refused before it ran (D-11606).

## The criteria
- AC1: met. The workflow diff holds W1 to W5; no list, pin, permission, secret or trigger changes. W2 also replaced grep by awk, which reads more lines (stricter only), and a failing diff fails the step at its end, not at once; the paragraph of revision 51 states both.
- AC2: met as the table line states it, shown by the scratch cases at the code commits. AC2's words "no judged file ... give no result for the article concerned" also allow a stricter reading: the step asks only that some file of src/ or tests/ was judged, so a tree with no file in an article's own folder gives "pass". Carried as an open point on DEF-0030.
- AC3: met. The new test fails on the base workflow; mutants M1 to M10 are killed; the unchanged workflow passes (D-11605 (3)). The test compares text only and does not pin the finding texts the table matches.
- AC4: met, with one case where "as before" is not literally true: if the runner cannot write GITHUB_OUTPUT, the step now ends 1 after it printed its findings. It can only turn green into red. main_run's mapping is shown by tests/unit/test_main_run.py, unchanged.
- AC5: met, by Evidence below.
- AC6: the branch part met on task/TASK-350-b. The CI of main is read after the landing.
- AC7: met by Reviews below, with the dated entry on DEF-0030.

## What is true instead of three sentences
- Contract KNOWN LIMITS (10), "on main the step checks no changed path": if main was moved back before the run fetched it, range-base.txt can hold commits and their paths are checked (revision 50). The line the step prints is untrue in that case too.
- Contract W2 and objective, a failing git diff "stops the step": it goes on with the other commits and fails at its end.
- Revision 51, "any other failing command still stops it at once": not true for a command in a condition, one followed by "|| true", and one inside $(...) within echo. These lines are older than the task; the sentence is new.

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: the three verdict steps and the collect step). Dated entry below.
- DEF-0024: open. The contract's reason "not taken (3)" was wrong for three comment points (D-11601 (3)). Dated entry below.
- DEF-0155: open (not taken, reason (3): no pattern changed). Dated line below.
- DEF-0115: open (not taken, reason (3)). Dated entry below on a second case.
- DEF-0020 (2), DEF-0031 (2 and 4), DEF-0042 (3), DEF-0095 (5), DEF-0101 (3), DEF-0121 (2), DEF-0137 (4 and 5), DEF-0139 (5), DEF-0148 (3), DEF-0162 (3), DEF-0168 (3), DEF-0178 (3), DEF-0211 (5), DEF-0213 (3): open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit: 3 files; outside tests 1 file, 112 lines added and 2 removed (limits 8 files, 500 lines).

## Reviews
All of the evaluated commit, each first line naming it: decision agent (claude-opus-5-6, agent-a3ebd72e6e0ff40ff), second separate decision agent review for human_review (claude-opus-5-6, agent-ab375d626c4bb5c03), both same lineage as the worker and not independent; other model (claude-haiku-5-5, agent-a30424ae728a32a7c: all 52 answering messages are claude-haiku-5-5; claude-opus-5-6 stands only in a request-shape record that declares an advisor tool; no call of it was found). Earlier reviews of aa20ded7 (same trees): agent-a34217a916bb254b2 and agent-a5e62ea55b939e768 (claude-opus-5-6), agent-a86bcacfce84497ea (claude-haiku-5-5). No finding is on the stop list of D-11605 (6) as narrowed in the D-11607 addendum. DISSENT on one class, settled by D-11610 (3): the other model classes the rows of the table that reach beyond an article's words (open, .open, a one-argument .replace, a string that only names .aieos) as W and says that B may be preferred; ruled W, for the paragraph of revision 51 states it.

property_test: the CI's run passed. It covers INV-007 among the contract's related articles, not INV-002 or INV-003, and no property test exercises the new behaviour. It gives no evidence about this change. On the strict reading of assurance-model.md :84, that the property test covers the related invariants is met only in part.

## The findings, class and place
Open points carried (dated entry on DEF-0030):
- P1. A path that git quotes (a non-ASCII name) escapes the prefix tests of deterministic_rule (workflow :2581, :2591): INV-004 can print "pass" for a changed file under .aieos/ whose name is an accented e with .json (reproduced in scratch: findings 0, exit 0, inv001, inv002 and inv004 pass; the control .aieos/e.json gives the INV-004 finding and exit 1). Reproduced in scratch after the landing: a package manifest in a folder with such a name, and a file with such a name in a vendored folder, escape the INV-002 path rules in the same way (:2587, :2589). By reading, not run: the steps SEC-003, GOV-003 and OPS-002 read the equally quoted list of the collect step (:612). On a task run G0 scope normally refuses such a path, for its quoted form meets no write-set pattern; on main no changed path is judged. A quoted tests/ name blocks "pass". The gap is older; the article-level "pass" is new. Blocks v0.1: yes (a check can pass a wrong change).
- P2. "pass" with no judged file in the article's own folder (B; D-11605 (4)).
- P3. INV-001 and INV-004 "pass" speak of src/ and changed paths, not of native/, which their policy scope holds; main_run lists the article as passed (B; D-11603 (5)).
- P4. The capture module's and the starter's list messages, DEVNULL and TimeoutExpired kinds, and "from os import *" give no article: the result is never "pass" and the step stays red (B; D-11603 (4)).
- P5. The sentences: "any other failing command" (U), "lets none pass" names only the unnamed kinds, while a named finding outside an article's scope also lets no other article pass (U), known limit (10) and the line at :2576 (U), "a finding under tests/ ... blocks no pass" is untrue for a quoted name (U).
- P6. Two older gaps of the collect step, by reading, not run: when git merge-base fails with an error in the condition at :594, the step can take the tip alone and still succeed, so SEC-001 and SEC-002 cover fewer commits than were pushed; and a file that git calls binary gives no added lines, so these two steps do not see its content commit by commit. Blocks v0.1: as for the item.
- P7. Found by the decision agent while these records were written (D-11612 (4)), by reading, not run, and by none of the reviews: the cut of the added lines (:611) drops every line that begins with three plus signs and a space. An added line whose own text begins with two plus signs and a space looks like that, so SEC-002 does not see it, and SEC-001 sees it only in its scan of the tip tree. The form before this task had the same filter. Blocks v0.1: as for the item.
Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the three reviews and the branch CI):
- L-A. awk reads more lines than grep did; W2 does not say so. Stricter only.
- L-B. "conformance set hash" and "real git file modes" have no condition and are skipped when the collect step failed; disclosed; the run is red.
- L-C. GITHUB_OUTPUT that cannot be written turns a green step red (AC4 above).
- L-D. The new test compares text; a reworded finding would cost a row of the table with every test green.
- L-E. A package-manifest finding is by changed path, so deleting such a file also fails INV-002.
- L-F. Wording and width: the line at :309 is long; "that article" at :2514 has no antecedent; "decision agent's own decisions" lacks an article; "for the three articles" holds per article; the contract's comment speaks of two commits; the test docstring's reason for the hash.

## Evidence
By machine at the evaluated commit: .github/workflows/aieos-checks.yml SHA-256 253e87f4d239d0433660d2c646e5c49669bc994995fc03c875017a3951aab061, 211902 bytes, 2781 lines, numstat from main 112 2; tests/integration/test_ci_main_steps.py SHA-256 ca15d38cb2a1ddf4c57f0007a7ccb4cf35eb005813070c7722355e867ad75706, 5487 bytes, 115 lines, numstat from main 2 2; tests/integration/test_ci_verdict_steps.py SHA-256 a02493c898699694012e0169ac3f4fba0171f43c583c429e95cd5214f10bcadb, 6335 bytes, 121 lines, numstat from main 121 0. Added lines: 235, of which with a byte outside printable ASCII (CR and tab among them): 0.
Rule steps over the four commits: deterministic_rule 367 files, 3 changed paths, 0 findings; OPS-003 367 files, 0 findings. Lint: BANDIT-EXIT 0, PYFLAKES-EXIT 0.
Suite, one module per run, in a clone of the commit: unit 4802, integration 326, property 253; FAILING lines 0; SUITE-GATE-350R WRITER 0.
Branch CI (task/TASK-350-b): aieos-checks run 51934196457 and aieos-native run 51934196330, completed, success, in the shape written before the push; mismatches 0. G0 detect named TASK-350; scope commits 4, paths 3, failures 0; "INV-001 verdict: pass", "INV-002 verdict: pass", "INV-004 verdict: pass"; 31 and 19 conclusions success; deterministic_rule files 367, changed paths 3, findings 0; conformance base run outcome pass; GOV-003 base tests 5377 run, 1 failed (test_the_keys_of_each_step_are_fixed, as the contract names).

## Not yet judged
No real use of main-run is part of this task. Reproduced after the landing in scratch, with the deterministic_rule step of the landed commit: a package manifest setup.py in a folder with a non-ASCII name and a file with a non-ASCII name under vendor/ give findings 0 and three "pass" words, while the same two paths in ASCII each give their INV-002 finding (the open point P1 is therefore shown, not only read, for these two).

## The landing
By D-11611: one push of the four commits to main (b6c2344a88c703e7b4af518aeabf157d920aaec8 to 82465d8a29132f94a83d7e6d0b0b99972ea5df6e), no force, after a secret and e-mail scan of each commit and a dry run, then a guarded fast-forward of the local main. No launched session was running (a process count of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51936168804 and aieos-native run 51936168823: both succeed, mismatches 0 (decided by: decision agent (A41, A51), D-11611; read before these records). Ran 4802 unit, 326 integration and 253 property tests; deterministic_rule: files 367, changed paths 0, findings 0; "INV-001 verdict: pass", "INV-002 verdict: pass", "INV-004 verdict: pass"; OPS-003: files 367, findings 0; five lines "No issues identified."; conformance base run outcome pass on base b6c2344a88c703e7b4af518aeabf157d920aaec8; G0 scope and the GOV-003 base tests printed "no task", as expected; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path).

## Entries added to existing items (master plan revision 24)
Only an entry that records a new finding counts. DEF-0030: counts (the findings (a) to (g)). DEF-0115: counts (a second case of its mechanism). DEF-0024 and DEF-0155: do not count (replacement texts for known points; nothing new). So far in batch 32: 11 entries, 5 that count and 6 that do not.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items 74 (74 before); with 'Blocks v0.1: yes' 7 (7 before). Accepted limits 6 (L-A to L-F); batch 32's running total of limits is 35. Owed in all 131, unchanged; open items 74, so both numbers of revision 24 stand at 131 owed against 74 open and the roadmap orders the tasks. Batch 32: fourth accepted task.
