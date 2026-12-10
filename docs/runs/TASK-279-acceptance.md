TASK-279 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10028, after the decisions D-10020 to D-10027; not the owner's acceptance and not a governor result. Bound to the head 975fe8028cdd3155867f4d0c3acb542ef4f26f0f of the branch task/TASK-279 (one task commit, tree 1cc216c942e5c73cb5d004a98f084b25344fa388, diff sha256 7f3ef5313212539e76e64a28019ff8ff747df6743ef3b5b263827a8c6d0c992a) and to the contract docs/tasks/TASK-279.yaml (sha256 c7d71f62a72109687b1c5059ca7eeb52d030649647f7bbe01923b3f7cddc21a7, on main at 45aac2933d8533fe0a83f47a7c6ee22270ed3743, base e4494d464c663692715f2a15c81124af34aff757). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-279 trailer, ONE MODIFIED file: tests/unit/test_listed_change_check.py (numstat +25 -10; one changed path). It adds one test to the class TASK278Gaps, test_ac3_an_augassign_of_a_read_module_value_is_refused_by_the_no_alias_rule, which accepts a plain read of metrics_report.METRIC_NAMES and a plain AugAssign and refuses x += metrics_report.METRIC_NAMES with metrics_report imported; it renames the AC16 test to test_ac16_calls_and_attribute_reads_of_os_gc_inspect_ctypes_and_subprocess_are_refused_in_a_changed_body and adds one assertion to it that pins, as a limit and without approving it, that a bare use of os which the base does not bind is not refused; and it rewrites the docstrings of five tests (the old AC3 test, AC8, AC13, AC15 and AC16). No assertion statement is removed or changed, and src is not changed. This is the second clean-up task after the count of batches 15 to 19 and the first accepted task of batch 21. The contract was pushed in push 1 together with master-plan revision 19, the count page and the records of TASK-278 (D-10026).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t279k/t279.diff and of the tip file in the clone t279c/c)
- AC1: met. The new test is at the tip :369-376. Its first two assertions are positive controls; its third refuses x += metrics_report.METRIC_NAMES, and only the no-alias rule of an AugAssign (listed_change_check.py :299, through :349-359) decides it, because without that line the target is a local (:300) and the value is a value pair (:301). The variant run removes exactly that line (t279d/variant_src.diff, one line removed, none added) and the changed module then runs "ran 60 failures 1 errors 0", the one failure being the new test at its third assertion, while the module as it is runs "ran 60 failures 0 errors 0" (t279d/variant_one.txt, t279d/trial_one.txt). Both reviews read the same.
- AC2: met as written, not met in substance; see departure (d1). The name is the one the contract prescribes, the docstring names calls and attribute reads, and the pin is added ("pins the present behaviour and does not approve it"); but the name and the docstring say more than the module does.
- AC3 and AC4: met. The AC13 and AC15 docstrings read as the contract asks, word for word; "by design" in the AC15 docstring is AC4's own text, and review g reads limit (1) of docs/runs/TASK-258-acceptance.md ("assumed vetted") as having the same meaning: it is not a departure.
- AC5: met as written; see departure (d3).
- AC6: met as written, but inexact; see departure (d2).
- AC7: met. No removed line of the diff starts with self.assert (the 10 removed lines are docstring lines and the AC16 def line); the module holds 60 tests; the suite is 4255 unit, 287 integration and 246 property tests in the trial and in the CI.
- AC8: met. One path, M tests/unit/test_listed_change_check.py; "G0 scope: task TASK-279, commits 1, paths 1, failures 0"; numstat +25 -10 from the hunk bodies (the blob, its size and the tree rest on checks by command in the commit script and the route, and are worker-supplied).
- AC9: met. Both runs of the branch are success; Ran 4255, 287 and 246 tests; "GOV-003 evaluator change: yes (1 of 1 changed paths)"; deterministic_rule and OPS-003: files 346, findings 0; five "No issues identified."; "GOV-003 base tests: 4787 run, 0 failed" with no failing name (the figure derived before the push and printed by the CI); the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC10: met. The two reviews are bound to the tip (below) and answered the four questions of the contract; R2 is same-lineage.
- AC11: below. DEF-0200 is not closed.

## Departures
- (d1) AC2: the name and the docstring of the AC16 test say that calls and attribute reads of os, gc, inspect, ctypes and subprocess are refused by the method and attribute whitelists; the module accepts a call or a read whose method or attribute name is whitelisted: def f(): return os.name is accepted (name is in _ATTRS) and def f(): return os.get("a") is accepted (get is in _METHODS). The test asserts six uses only. The contract itself prescribed the wording, and DEF-0200 :13 carries the same claim. Carried in DEF-0200.
- (d2) AC6: the docstring of the old AC3 test says that both refusals are decided by other rules; the no-alias rule decides the first one (x += records.SOME) first, because it runs before the value check, and the value-pair whitelist would refuse it only without that rule (t279d/variant_one.txt shows the old test still passing in the variant). The exact wording is that it "would still be refused without the no-alias rule". The old AC3 test keeps its name, which says more than the test. The same imprecision is in the committed docs/runs/TASK-278-acceptance.md (d1) and in DEF-0200 :29; those are committed records and are not edited. Carried in DEF-0200.
- (d3) AC5: the AC8 docstring ascribes the behaviour of ** unpacking to reading R2 of the module, which speaks of "a dict display of constants" and does not mention it; the behaviour follows from listed_change_check.py :123 and :239-244. Carried in DEF-0200.

## The reviews
Two read-only reviews of the tip 975fe8028cdd3155867f4d0c3acb542ef4f26f0f, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent a9e70167c94fad2b3; brief t279k/review_brief_t279.txt ab234cfd56fc655becceda67b3c63ed5e69d8eb0ab31f79ae459d80632189238; record t279k/review_out_raw_t279_t.txt (8012 bytes, sha256 4a7796a6e0baa9d25f54164a486aeeb8e5642ba6112f94f0a2efd619048cf576).
- Review g, the decision-agent review: claude-opus-5-5, agent afcd35a9984233847; brief t279k/review_g_brief_t279.txt 8c35c797ca7674b95eb2c66d109e4067d96da25fcf305f3e0855102c52607195; record t279k/review_out_raw_t279_g.txt (8533 bytes, sha256 10a473c95b75d8654c68a3144ece5c1cef40f53f2ebef8ded45e0db5da1c495c).
- Both found that the new test fails without the rule it names and that no assertion of it passes for another reason, the scope exact (one file), the numstat as AC8 says, no existing assertion changed, and no string constant that the OPS-003 step refuses (the three exact words it names). Both found the wording points of (d2) and (d3). Review g found (d1) (os.name and os.get("a") are accepted) and that the old AC3 name is unchanged; review t found that the bare-use pin is narrower than what the module accepts (limit (c)). Review t also found a module finding that no limit named: a whitelisted method called on a value-pair read is accepted although reading R2 of the module refuses it (the receiver finding, added to DEF-0200; see "The touched items"); review g did not name it, and the decision agent confirmed it by its own trace at the acceptance (D-10028). The other points of both reviews are stated as limits. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
Each of (a) to (g) is "Blocks v0.1: no", with its reason on its own line below. A fix is not possible inside this task for the same reason in every case: the bytes of the test file are pinned by AC8 in a contract that is already public on main, and src is outside the write set.
- The contract's limits (AC11 of docs/tasks/TASK-279.yaml :108-112), copied by script: (a) the variant is one mutation of one rule, not mutation testing; (b) the trial ran on Windows with Python 3.14 and the CI on ubuntu-24.04, and AC9 of TASK-278 proves its refusal only where Python parses PEP 695 (3.12 or later); (c) the bare use of an unbound name is accepted by the module and pinned by AC2, not approved; (d) limits (c'), (g) and (h) of the acceptance of TASK-278 stay as they are: this task does not reopen them; (e) nothing calls the module (D-9693 C3), so the task changes no behaviour.
- (a), (b) and (d) are accepted as written. (d) adds that limit (6) of docs/runs/TASK-258-acceptance.md, pinned by the AC13 test, departs from reading R2 of the module at :19 (every dunder name and every name of _FORBIDDEN is refused; a method of a class with such a name is not). (c) and (e) are accepted as restated below.
- (a) as copied above. Blocks v0.1: no: AC1 claims one rule only, and nothing in the product calls the module (limit (e)).
- (b) as copied above. Blocks v0.1: no: the CI ran the whole suite on ubuntu-24.04 and every test passed (AC9), and nothing in the product calls the module.
- (c) (restated, widened) a bare use of any name that the base does not bind and that is not forbidden or a dunder is accepted by the module; only os is pinned (zzz is accepted by reading); at run time such a name is a NameError. Blocks v0.1: no: such a name fails at run time, and nothing in the product calls the module.
- (d) as copied above, with the note on limit (6) of TASK-258 above. Blocks v0.1: no: limits (c'), (g) and (h) were accepted at TASK-278, each with Blocks v0.1: no, and this task does not change them.
- (e) (restated) no product code calls the module; its two test modules (the unit and the property test) import it. Blocks v0.1: no: no behaviour of the product depends on the module.
- (f) limit (h) of TASK-278 applies to the new test too: safe() turns every exception into False (listed_change_check.py :497-500), so only the variant run, which is not repeated in the CI, shows the ground of the third assertion. Blocks v0.1: no: the variant run was made and its output is saved (t279d/variant_one.txt), and nothing in the product calls the module.
- (g) the reviews are other-model (review t) and same-lineage (review g) evidence, not proof; the bytes of the tip file and the blob of the variant copy are worker-supplied. Blocks v0.1: no: the decision agent traced the load-bearing points itself at the acceptance (D-10028), and nothing in the product calls the module.

## Notes
- N1: routing notes, each ruled in the decision named: the stop at D-10021 (the decision's check "no removed line contains assert" counted two removed docstring lines that hold the word "assertion"; no assertion was removed); the stop at D-10023 (the decision's expected diff headers "1c1, 2c2" for two adjacent changed lines; diff merges them as "1,2c1,2"); the slip of D-10025 (drafts were written before the decision that released them; named by the decision and accepted); and the figure of D-10028 (3d) that differed (0 for 2, the decision's own pattern had one digit class too many, D-10029).
- N2: the aieos-checks log was readable at the push-1 read, the branch read and the main read of this task.

## Numbers (point (6) (d))
- Items opened 0; closed as done 0; dropped 0.
- Open (status open, resumed or waiting-owner) 72, by `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`, run on the working tree at the landed tip (the list is saved in rec279l/open_items_279.txt).
- Open with "Blocks v0.1: yes" 12 (DEF-0030, DEF-0058, DEF-0095, DEF-0101, DEF-0105, DEF-0117, DEF-0132, DEF-0137, DEF-0149, DEF-0152, DEF-0156 and DEF-0194), by the same command piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes' | wc -l` (rec279l/blocks_yes_279.txt).
- Accepted limits of this acceptance 7 ((a) to (g)); batch 21's running total of limits 7.

## Closing
DEF-0200 is not closed: AC2 is not met in substance (d1); it counts toward no rise; the running totals are unchanged. The running totals owed: first batch 11, older series of batches 5 to 9 2, batch 13 3, batch 14 4, batches 15 to 19 20 (4, 5, 5, 5, 1), second batch 0: 40 in all. Batch 21: in progress, 1 of 5 accepted tasks (TASK-279), counted entries 1; not ended, so no count script run is owed at this acceptance.

## Touched items not done
- DEF-0194: it stays open, for the reason given at docs/tasks/TASK-279.yaml :7; its points are the content of the list and the owner's answer, which tests of this module do not settle.

## The touched items
- DEF-0200 (docs/Deferred/DEF-0200-the-test-gaps-and-two-incomplete-test-names-of-listed-change-check.md): stays open, narrowed to the wording points (d1) to (d3) and one module finding (the receiver finding of review t: a whitelisted method called on a value-pair read is accepted, def f(): metrics_report.METRIC_NAMES.append(1), by reading, although reading R2 allows a method call only on a receiver that holds no import-bound name except as the callee of a pair call; latent while METRIC_NAMES is a tuple). One Log line is appended by the records commit; it counts as one entry of batch 21. Blocks v0.1: no.

## The CI of the task branch (the run list t279k/at_t279_branch/runs.json and check_out_t279.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48578008541,"event":"push","headBranch":"task/TASK-279","headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48578008500,"event":"push","headBranch":"task/TASK-279","headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f","status":"completed","workflowName":"aieos-checks"}]
ids: tip 975fe8028cdd3155867f4d0c3acb542ef4f26f0f contract commit 45aac2933d8533fe0a83f47a7c6ee22270ed3743 contract base e4494d464c663692715f2a15c81124af34aff757 contract sha256 c7d71f62a72109687b1c5059ca7eeb52d030649647f7bbe01923b3f7cddc21a7 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t279k/at_t279_branch/log_48578008500.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f"
count 1 (want 1): "headBranch":"task/TASK-279"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-279 contract commit 45aac2933d8533fe0a83f47a7c6ee22270ed3743 base e4494d464c663692715f2a15c81124af34aff757
count 1 (want 1): G0 contract sha256 c7d71f62a72109687b1c5059ca7eeb52d030649647f7bbe01923b3f7cddc21a7
count 1 (want 1): 975fe8028cdd M	tests/unit/test_listed_change_check.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (1 of 1 changed paths)
count 1 (want 1): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 1 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-279, commits 1, paths 1, failures 0
count 1 (want 1): deterministic_rule: files 346, changed paths 1, findings 0
count 1 (want 1): OPS-003: files 346, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4787 run, 0 failed, tests from e4494d464c663692715f2a15c81124af34aff757, src from 975fe8028cdd3155867f4d0c3acb542ef4f26f0f
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4255 tests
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

## The CI of main after the landing (the run list rec279l/at_main279/runs.json and check_out_main279.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48582418564,"event":"push","headBranch":"main","headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48582418456,"event":"push","headBranch":"main","headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f","status":"completed","workflowName":"aieos-native"}]
tip 975fe8028cdd3155867f4d0c3acb542ef4f26f0f prefix 975fe8028cdd
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"975fe8028cdd3155867f4d0c3acb542ef4f26f0f"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 975fe8028cdd M	tests/unit/test_listed_change_check.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (1 of 1 changed paths)
count 1 (want 1): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 1 changed paths are owner-kept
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
