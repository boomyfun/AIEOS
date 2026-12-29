# TASK-373: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-29)

Decided by: decision agent (A41, A51), D-11921. Not the owner's acceptance. Effect: advisory. Bound to the commit 5e00b441683835bcdebb074e9954e3bdaca3d3bc on the branch task/TASK-373 (three commits, bbd343f846c02c2cc02bfb34309c68e6072c7979, 3b483ed6ddf356427d7eb54a0936a0b6636154a8 and this one, on main 5d06b761fc6e44b929d4b97b416cc7c96f33fa93) and to the contract docs/tasks/TASK-373.yaml (base_commit 507ebfa59eb3f124c614b25a4d13d257d1798756). Risk critical (.github/**); owner_kept_act false. No human reviewed this change. The writer, the decision agent and both decision agent reviews are the same model (claude-opus-5-6), so those reviews are not independent; the review by claude-haiku-5-5 is the only one by another model.

## What the task did
- Both EVALUATOR lists of .github/workflows/aieos-checks.yml gain '.aieos/project.yaml', the policy file that says up to which risk a runtime may be given a task (DEF-0121; decision matrix row A106, reading (6)). Header paragraph "Revision 57". One new test and the hash of the workflow in the tests.
- In plain words: when this file is changed by a push that the run can see, the run now says that a file which judges the work was changed. It says so and passes; it does not refuse.
- The workflow's exact bytes were approved under row A66 in D-11919 (1): SHA-256 6c8c42be20531c96e58d861e1d972e5add6d2ed1d9cf011e5f0c8ee25862a9a2. No check, pattern, list or boundary is loosened or removed; no permission, secret, token, trigger or setting is added.

## What the runner showed
Task branch: aieos-checks run 52445661918 and aieos-native run 52445662096, success; the read by script ended "mismatches: 0" (64 of 64), against a table written before the push.

## How the commits came about
- D-11915 released the contract. D-11917 held a first, never committed version: its paragraph said that the INV-004 path rule refuses a task's change of the file, which is true on a task branch only. D-11918 approved the workflow commit and the test commit and released three reviews of them.
- Those reviews (R1 agent-a904416faf3e426ff, claude-haiku-5-5; R2 agent-a79e12eaf0c37a978 and R3 agent-a53bede6a853238f4, claude-opus-5-6) found that a push of main can change the file with no report by two routes that no text named. R2 named both routes, R3 the second, R1 neither. True, reproduced in scratch; it held the push. D-11919 approved one mend, the third commit: it changes comment lines of the paragraph, the hash and one docstring sentence, and no behaviour. The first three reviews lapsed with it.
- D-11920 released the push of the three commits.

## Slips and stops of this task
- Two scratch calls sent error output to the null device, and "sed -i" filled two scratch files (D-11917 (5)). No released step stopped and nothing was refused.

## The criteria
- AC1: met. Two equal lists, 44 entries at the base and 45 now; the one new entry is '.aieos/project.yaml'. 16 added lines: 2 entries and 14 of the paragraph; removed 0; without them the file is the base's. The decision agent read the diff whole (D-11919 (1)).
- AC2: met. test_the_policy_file_is_matched_by_both_literals asks each list by itself with the governor's matching function. It fails on the base's workflow and when the entry stands in one list only, whichever it is.
- AC3: met, in scratch with the step's code cut by machine: for .aieos/project.yaml alone the new code answers "yes (1 of 1 changed paths)" and the base's "no (0 of 1 changed paths)"; for a file under src/aieos_runtime/ alone both answer "no (0 of 1 changed paths)".
- AC4: met, read at the tip ("the test commit" of the contract is read so: D-11919 (5)). Bytes under Evidence. Added lines with CR, tab or a non-ASCII character: 0 of 27. Token or address: 0 hits in the push check. The suite passes; rules, bandit and pyflakes are clean.
- AC5: met for the branch. G0 names TASK-373; "GOV-003 evaluator lists: 2 found, equal, 45 entries", one more than at the base; "OPS-002 paths: 0 of 3 changed paths are owner-kept"; one failing base test, the one the contract names. Main's CI: under "The landing".
- AC6: met. The three reviews and the limits stand below. DEF-0121 closes after the landing.

## Where the contract and the commits differ
The contract is not edited.
- SIZE gives 10 added lines outside tests; there are 16 (accepted by name in D-11919 (5)). The other 6 are lines of the paragraph that state limits. For the tests SIZE gives 10 added lines; there are 11, the one more being the docstring sentence of the third commit.
- COMMITS names two commits; there are three.
- KNOWN LIMITS (2) says that the INV-004 path rule refuses already a commit with a task trailer that changes the file. That holds on a task branch only; on main the rule judges no changed path, unless main was moved back (D-11917 (2) and (3)).
- The objective and IT ONLY TIGHTENS speak of every pushed change. The routes below are exceptions.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a240908ae9191fe58, claude-haiku-5-5: no B, 1 U, 3 W by its own classes. (R2) decision_agent_review, agent-a3294881b160880eb, claude-opus-5-6: no B, no U, 4 W. (R3) the second decision_agent_review, which stands for human_review, agent-a9f30310d1b0baddf, claude-opus-5-6: no B, no U, 6 W. Each names the commit on its first line. None ran code. All three answer no to the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads.

## One state for each finding
None holds the push or the acceptance (D-11920 (1) and (2)).
- R3 1: a third route. True; L-A.
- R2 1 (i), R3 2: a push that changes the file and takes the entries out of the lists. True; L-B.
- R2 1 (ii): a push that starts no run. L-C.
- R2 2, R3 6, R1 3: the new test matches with the governor's function, not with the step's. True; L-D.
- R1 1 (R1: U): the diff files do not match their labels. Not so; the brief gave the third commit against its parent and the workflow against main, as it says. True part: it gave no diff of the tests of the second commit; from now on a brief gives the diff of every commit.
- R1 2: a list of the net change; no finding.
- R1 4: "exact spelling" does not speak of evidence_comparison, which folds case. True; no change.
- R2 3, R3 3, R3 4, R2 4, R3 5: the root commit; the word "so"; "on a task branch only"; the dot files of the root. True as written, or looser than the code; no change.

## Accepted limits (each "Blocks v0.1: no")
- L-A: three routes by which a push of main changes the file and "GOV-003 evaluator change" does not name it: (1) main's previous tip is reached only through a later parent of a merge; (2) the new tip does not descend from the previous one; (3) main is moved back before the run of a push fetches it, and a commit left out of main names a task: only the commits that main does not hold are then read. (1) and (2) stand in the paragraph; (3) does not. Moving main back is itself such a push as (2) names: tried in scratch, its run reports the file when the new tip is the commit that changed it, and does not when the new tip is a later commit. The run of any push as in (2), the push that moves main back included, is red all the same: the conformance base run refuses a previous tip that is not an ancestor of the pushed commit (by reading, lines 1618 to 1623 of the workflow; not tried). Under (1), and in the first run of (3), every step that was tried passed. A branch without a task can take route (1) too, but reaches main only by a push of main. No: main holds no merge commit, and our rules forbid moving main back; that is our practice, not a check on GitHub. Not inside: the cause is the collect step, which this contract does not change; its repair is a contract of its own, landed before the first launch of piece C (D-11920 (3); DEF-0030).
- L-B: the run uses the lists of the pushed commit itself, so one push can change the file and take both entries, and the entries that match its other files, out of the lists. No: true of every check kept in the workflow; SEC-003 still counts a path under .github/, and such a change needs its own decision (row A66). Not inside: a list kept outside the pushed commit is another design.
- L-C: a push for which GitHub starts no run is reported by no step. No: it is a matter of the runner, not of the step; not checked. Not inside: no step can speak in a run that does not start.
- L-D: the new test compares each list with the file, not the lists with each other, and by the governor's matching: a list with 'project.yaml' in place of the entry would pass the test and not match in the step. No: the step "GOV-003 evaluator lists equal" holds the equality, and the hash of the whole workflow in test_ci_step_forms.py holds the text. Not inside: a W finding alone causes no new commit.
Count of accepted limits of this task: 4. The contract's own KNOWN LIMITS (1), (3) and (4) stand beside them, and (2) as corrected above.

## The base test failures
GOV-003 base tests: 5600 run, 1 failed, tests from 507ebfa59eb3f124c614b25a4d13d257d1798756, src from 5e00b441683835bcdebb074e9954e3bdaca3d3bc. The one: test_the_steps_are_these_in_this_order (test_ci_step_forms.OrderOfTheSteps.test_the_steps_are_these_in_this_order). The base's file holds the hash of the old workflow; the contract names it.

## Size
Outside tests 1 file, 16 added and 0 removed lines. Tests: 2 files, 11 added and 1 removed lines.

## Evidence
.github/workflows/aieos-checks.yml: SHA-256 6c8c42be20531c96e58d861e1d972e5add6d2ed1d9cf011e5f0c8ee25862a9a2, 234436 bytes, 3065 lines, numstat 16 0
tests/integration/test_ci_step_forms.py: SHA-256 f6603104ab6abaffb120c5b7d13db1c0fc0a790f082373cdae53169d11727773, 16237 bytes, 277 lines, numstat 1 1
tests/unit/test_evaluator_covers_evidence_paths.py: SHA-256 3c0132f0d64a9e6f3fe5fbde1725694bc7d57dfdb3e27cdc7f45c3dde5b5acda, 3199 bytes, 62 lines, numstat 10 0
Commit scan (the push check): 12, 10 and 15 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 378, changed paths 3, findings 0; OPS-003: files 378, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-373, commits 3, paths 3, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD 5e00b441683835bcdebb074e9954e3bdaca3d3bc
GROUP unit: modules 147, tests 5001, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-373 contract commit 5d06b761fc6e44b929d4b97b416cc7c96f33fa93 base 507ebfa59eb3f124c614b25a4d13d257d1798756; G0 scope: task TASK-373, commits 3, paths 3, failures 0; GOV-003 evaluator change: yes (3 of 3 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 3 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 378, changed paths 3, findings 0; OPS-003: files 378, findings 0; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5600 run, 1 failed, tests from 507ebfa59eb3f124c614b25a4d13d257d1798756, src from 5e00b441683835bcdebb074e9954e3bdaca3d3bc; tests run and skipped: unit_test 5001 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0121: done by this task; it closes with its dated line after the landing.
- DEF-0030: not taken; one dated line for the merge route and for the clause on route (3). Still open.
- Every other item the contract lists (DEF-0024, DEF-0031, DEF-0092, DEF-0101, DEF-0115, DEF-0120, DEF-0137, DEF-0139, DEF-0148, DEF-0155, DEF-0162, DEF-0168, DEF-0185, DEF-0195, DEF-0211, DEF-0213, DEF-0264, DEF-0271, DEF-0273): not taken or not related, for the reason given there; nothing changed, except that the condition of DEF-0273 that the evaluator list comes first is met once this commit is on main; its bound stays at low. All still open.

## Running totals
Items opened 0, closed as done 1 (DEF-0121), dropped 0. Accepted limits of this task 4 (L-A to L-D). TASK-373 is the first accepted task of batch 37. Its records add two dated entries to existing items. The one on DEF-0030 records new findings and counts for the batch as one entry. The one on DEF-0121 closes the item and repeats those findings, so it does not count (revision 24). Batch 37 so far: one opening, three entries that count, one item closed as done. Closings owed in all before this task: 170 (docs/plan/v0.1-roadmap.md); the open items are given under The landing.

## The landing
By D-11922: one push of the three commits to main, from 5d06b761fc6e44b929d4b97b416cc7c96f33fa93 to 5e00b441683835bcdebb074e9954e3bdaca3d3bc, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52447800948 and aieos-native run 52447800895, completed, success; the read by script ended "mismatches: 0" (74 of 74 checks). It says "GOV-003 evaluator change: yes (3 of 3 changed paths)" for the three files of this task, not for the policy file, which no commit of the push changes; "GOV-003 evaluator lists: 2 found, equal, 45 entries"; "OPS-002 paths: 0 of 3 changed paths are owner-kept"; and SEC-003 counts 2 changes under .github/, one for each commit that changes the workflow. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5001 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 74 (before 75); items that block v0.1: 0 (before 0).
