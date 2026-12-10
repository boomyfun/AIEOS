TASK-278 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-10). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10013, after the decisions D-10003 to D-10012; not the owner's acceptance and not a governor result. Bound to the head c6e9a76877543206bd7a318af94f7e90276e1526 of the branch task/TASK-278 (one task commit, tree 7870d28b8f000a4ebf6942df77b0b470f7c7f486, diff sha256 21f353b9da0c7c26756bb14a197fddc8df422413f1908e6aad6847cf16fee053) and to the contract docs/tasks/TASK-278.yaml (sha256 5e165ebf30c84fe1ae2d2d165240d93d08b91d91fb29507495518a7a7a6f5e9f, on main at 6b6b3bfd7e30471d6f05b8a211d8f290fa94838b, base 1db6e8249f8862ab906c93031839178db5c0db16). Risk high, autonomy L1, owner_kept_act false. No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-278 trailer, ONE MODIFIED file: tests/unit/test_listed_change_check.py (numstat +139 -2). It renames two existing tests so that their names say what they test (test_a_pair_that_is_not_seeded_is_refused becomes test_a_seeded_pair_is_safe_and_a_pair_that_is_not_seeded_is_refused, and test_removing_a_class_member_that_is_read_is_refused becomes test_removing_a_class_member_that_nothing_reads_is_safe_and_one_that_is_read_is_refused; no assertion changes) and adds the class TASK278Gaps with 17 tests, one for each point of DEF-0200 (nested displays of constants, unittest.TestCase as a base, an AugAssign alias, try-handler names, with-as targets, del, keyword-only and lambda keyword defaults, dict unpacking, PEP 695 type parameters, isinstance with three arguments or keywords, class-body names equal to import names, removal of a constant or a class, dunder or forbidden names of defs, the shared-state limit, an unvetted base, and the names os, gc, inspect, ctypes and subprocess in a changed body). src is not changed and nothing calls the module, so no behaviour changes. This is the first clean-up task after the count of batches 15 to 19. No existing test changes. gov-AIEOS stays at L1. The contract commit was pushed alone (rule 15 push 1, D-10010).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t278k/t278.diff and of the tip file in the clone t278c/c)
- AC1, AC2, AC4 to AC12, AC14 and AC17: met. Each test exists, and the unit suite in the CI of the branch ran "Ran 4254 tests" with no FAIL: or ERROR: line. Both reviews traced, by reading, a negative and a positive case for each. Gaps of strength are the limits (g) and (h) below. No variant (a deliberately wrong module) was run: none was released.
- AC3: NOT met in substance, see departure (d1).
- AC13 to AC15: the tests exist and pin present behaviour; they are stated below as limits, not resolved and not approved; see (d3) for their wording.
- AC16: the test passes, and the whitelists named in the contract do refuse the five names in a call or an attribute read; see departure (d2) and limit (h).
- AC18 (no existing expectation changes): met. "GOV-003 base tests: 4770 run, 0 failed" with no failing name (src from the tip), the figure derived before the push (4237 + 287 + 246) and then printed by the CI.
- AC19 (scope and bytes): met. One path, M tests/unit/test_listed_change_check.py; "G0 scope: task TASK-278, commits 1, paths 1, failures 0"; numstat 139 and 2 (the commit script checked the hash and the numstat by command; the route checked the tree and the diff hash).
- AC20 (CI of the task branch): met. Both runs success; Ran 4254, 287 and 246 tests; "GOV-003 evaluator change: yes (1 of 1 changed paths)"; deterministic_rule and OPS-003: files 346, findings 0; five "No issues identified."; the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC21 (reviews): below.
- AC22 (closing and limits): below.

## Departures
- (d1) AC3: the test of the AugAssign alias passes without the rule it names. The rule is the no-alias check at listed_change_check.py :299; both negatives of the test (x += records.SOME and records.A += 1) are refused by other rules (the value-pair whitelist at :165-168 and the target rule at :155). The only input that :299 alone decides, an AugAssign of the value pair metrics_report.METRIC_NAMES with metrics_report imported, is untested, and the test name says more than the test. DEF-0200 is therefore not closed; this point is carried in DEF-0200.
- (d2) AC16: the name and the docstring of the test say that the five names "are refused", which is wider than the module: a bare use of the unbound name (def f(): return os) is accepted. The test covers calls and attribute reads. Carried in DEF-0200.
- (d3) The docstrings of AC13, AC15 and AC8 are wider than the module or lack the words "limit" and "not approved": AC13 does not say that it pins limit (6) of docs/runs/TASK-258-acceptance.md; AC15 says "an unchanged or lightly changed text is safe", where the module only inherits; AC8 uses the limit wording "pins the present behaviour" for behaviour the contract calls intended. Carried in DEF-0200.

## The reviews
Two read-only reviews of the tip c6e9a76877543206bd7a318af94f7e90276e1526, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent a827869b330d1b244; brief t278k/review_brief_t278.txt 81873180e93280a45111229ba97662a9b061c9690b25acdf2b392760b9896926; record t278k/review_out_raw_t278_t.txt (8145 bytes, sha256 c58017c87a19ff464c05057dcedc5cc4f9a18396f3558a9c025514785a38e64d).
- Review g, the decision-agent review: claude-opus-5-5, agent afe8a3eb78250ad50; brief t278k/review_g_brief_t278.txt 6cdb026c3ae5d5b254e5a38b5f7ecd611bc6c3b5315a3ef4859e50fd9ba990b2; record t278k/review_out_raw_t278_g.txt (9409 bytes, sha256 097ba6650c199e8cf7dda9ec899b90a185f178e4992ce8256ae3f9b66d5aae20).
- Both found the scope exact (one file), the numstat as AC19 says (+139 -2), only the two def lines of existing tests changed, no string exactly valid, accepted or approved (OPS-003), and limits (a), (d), (e) and (f) of the contract honest. Both found limit (c) incomplete and the AC3 test, the AC16 test and the wording of AC13 and AC15 as the departures above say. They disagreed on AC10: the first found that two negatives are decided by the value rule and not by the form check; the second, tracing the code, found that two of the three negatives do decide the form check and that only the classinfo= case is decided by the value rule; the second reading is the one adopted, and (g) names the classinfo= case. The first review labelled the two ids of the pins file in reverse (the tip and the contract commit swapped), which is harmless: it read the file whose bytes AC19 binds. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
- (a) to (f), copied by script from AC22 of the contract (docs/tasks/TASK-278.yaml :135-146): (a) the tests were written from the code and the docstring of the module and no variant (a deliberately wrong module) is run unless a later decision releases it; (b) AC13, AC14 and AC15 pin present behaviour that is a stated or accepted limit; the acceptance states them as limits and does not call them resolved or approved, and a change of that behaviour is a change of machinery and is never auto-accepted; (c) the docstring sentence at listed_change_check.py :19 is wider than the code (AC13); (d) AC9 proves the refusal only where Python parses PEP 695 (3.12 or later): the trial ran on Python 3.14 and the CI on ubuntu-24.04, and on an older Python the test passes without proving it; (e) the trial suite ran on the working tree (the base plus the one file, bound by its status line and by the cmp of the saved copy) before the scratch commit; (f) nothing calls the module (D-9693 C3), so the task changes no behaviour.
- (c') (added at the acceptance; widens (c)) the sentence at listed_change_check.py :19 is also wider than the code for the names of keyword arguments of calls: call() judges only k.value and never k.arg (:208-209), so a call such as dict(__class__=1) is accepted. A reviewer's reading, not traced to a result, adds that class-body names equal to builtins read by inherited statements may be accepted (reading R3, :25-27). Neither is repaired: a change of the module is a change of machinery and is never auto-accepted. Blocks v0.1: no.
- AC13, AC14 and AC15 are each a pinned limit: they pin present behaviour that is a stated or accepted limit of the module (limit (6) of docs/runs/TASK-258-acceptance.md, limit (2) and limit (1)); they are not resolved and not approved. Blocks v0.1: no.
- (g) (added) test gaps, each of the strength kind: AC1 has no non-constant dict key and no non-constant inside a set among its refusals; the refusal of AC2 uses unittest.Mock, so a module that checks only the attribute name passes; AC5 has no tuple target and no with context expression inside a def; the else and finally bodies of a try are untested; AC6 has no del records[0]; AC7 has no lambda keyword default that is a call; the classinfo= case of AC10 is decided by the value rule and not by the form check; AC14 uses json.loads, so nothing is shared, and Log.add(x, 1), add and append are not pinned; AC17 checks the names as text only. Blocks v0.1: no.
- (h) (added) safe() turns every exception into False (:497-500), so no refusal test shows the ground of its refusal, and the test of AC16 would pass for a refusal on another ground (the question of AC21: yes). Blocks v0.1: no.
- (i) (added) the first review labelled the two ids of the pins file in reverse; it read the file in the scratch clone whose bytes AC19 binds. Blocks v0.1: no.
- (j) (added) the two reviews are same-lineage and other-model evidence, advisory, not proof; Blocks v0.1: no.
- Carried: no item.

## Notes
- N1: routing notes, each ruled in the decision named: the numbering of the clean-up series (D-10005 to D-10009), the ordering conflict between the revision-19 chain and the contract commit, whose chain was held until after the landing (D-10010), the guard of the record number of the landing route (five digits, D-10014), the stop at D-10015 (C5) for the 85 CR bytes of the count-page draft (D-10016: the page is committed without CR, the checks re-run against an LF copy), the slip of D-10016 (L1) and (L2) run in one call, and the stop at D-10017 (4f), where the decision gave a wrong line count for a file that was right (D-10018); the slips of D-10013 (the three diffs in one call, the ten pins in one loop).
- N2: the aieos-checks log was readable at the push-1 read, the branch read and the main read of this task.

## Touched items not done
- DEF-0194: it stays open, for the reason given at docs/tasks/TASK-278.yaml :7; the task changes only tests of the module that DEF-0194 also names.
(The reasons are those of the contract; master plan :111 (b).)

## The touched items
- DEF-0200 (docs/Deferred/DEF-0200-the-test-gaps-and-two-incomplete-test-names-of-listed-change-check.md): stays open, narrowed to the AC3 test and the wording of the AC16, AC13, AC15 and AC8 tests. One Log line is added by the records commit (it counts as one entry, below). Blocks v0.1: no.

## The count of batch 20 and the closing (master plan section 6 point (6) (c), revision 19)
TASK-278 is the fifth accepted task of batch 20 (TASK-274, TASK-275, TASK-276, TASK-277 and TASK-278), so batch 20 ends at the records commit of this acceptance.
- The command, with its lasting path: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py < /dev/null`. The script's sha256 is stated in docs/runs/batches-15-to-19-count.md :25.
- Where the output below comes from: a twin of the script that differs in its line 14 only (the repository path), run on a scratch clone of main at the count-page commit plus one trial commit with the same subject as this records commit and the same DEF files (the one added Log line of DEF-0200). The script reads only the committed DEF files and the subjects of the records commits, so the trial equals this commit in everything it reads. The "end" id it prints is the trial commit's. The decision that released this commit (D-10019) requires the lasting script, run on the repository after the commit and before any push, to print an output that differs from the one below in that id only.
- The output is quoted below, unedited but for the removal of the CR bytes that a Windows run prints. Its batches 15 to 19 equal the count page of the earlier count, line for line.
- The counts: at the start of batch 20, 75 items open, resumed or waiting-owner; at its end 80 by the script's raw reading (72 open + 8 entries + 0 dropped), a raw rise of 5.
- Which listed entries count, and why (D-10002 REASONS 5, D-10003 REASONS 3 and 5: an entry counts only if it is a finding or limit added to an existing item, or if there is doubt; a closing, a task-acceptance progress line, a triage or scheduling line and a wording line count nothing). The eight entries: the Log lines of DEF-0158 for TASK-274, TASK-275, TASK-276 and TASK-277 are task-acceptance progress lines and count nothing; the Log line of DEF-0158 for its specification change-set closes the item and counts nothing; the Log lines of DEF-0206 (done by TASK-274) and DEF-0207 (done by TASK-275) are closings whose other points are stated limits of those acceptances, and count nothing; the Log line of DEF-0200 added by this records commit adds findings to an existing item (departures (d2) and (d3): the wording of the AC16, AC13, AC15 and AC8 tests; the AC3 remainder is the item's own point and adds nothing, D-10013 REASONS 8), and COUNTS ONE. DEF-0208 is listed as new and is done: it was opened in the records of TASK-274 for that task's departures and done by TASK-276, both inside the batch, so it is not in the open count; the lines that name it (DEF-0158 for TASK-274, and DEF-0206) point to points opened as their own item and count nothing, as D-10003 REASONS 3 ruled for DEF-0203 to DEF-0205 in batch 19 (ruled at D-10019).
- The rise of batch 20: open 72 + dropped 0 - start 75 + counted entries 1 = -2. Batch 20 has no rise. Accepted limits are left out (revision 14); the limits of this acceptance, (a) to (f), (c'), (g), (h), (i) and (j) and the pinned limits of AC13, AC14 and AC15, are stated above, each "Blocks v0.1: no".
- The running totals owed, unchanged by this task: the first batch 11, the older series of batches 5 to 9 2, batch 13 3, batch 14 4, batches 15 to 19 20 (4, 5, 5, 5 and 1), the second batch 0: 40 in all. Batch 20 adds nothing, and batch 21 begins with the next accepted task. Items opened by this task: 0; closed as done: 0; dropped: 0; open at its end: 72 (the script's reading); accepted limits of this acceptance: the eleven lettered limits and the three pinned limits named above. Not stated, a departure from point (6) (d) and revision 14: the number of items open with "Blocks v0.1: yes" (the script does not read it, and the acceptances of TASK-274 to TASK-277 do not state it either) and the batch's running total of accepted limits; not repaired here.
- The closing: DEF-0200 is NOT closed: its AC3 point is not met in substance (departure (d1)), so TASK-278 closes no item as done, and nothing counts toward the 40 owed. DEF-0200 stays the first planned item of revision 19, and TASK-279 (test-only, the same test file) is the next clean-up task for what is left of it.

## The count script's output for batch 20 (the trial run, rec278l/count_out_b20_lf.txt, unedited but for the removal of CR bytes)
```
batch 15 (ended): tasks TASK-247 TASK-248 TASK-250 TASK-251 TASK-252
  start 54363a07cf20 end b61093e4873e
  count at start 69; count at end 74 (open 68 + entries 6 + dropped 0); rise 5; rise without entries -1
    new: DEF-0193-thr (open)
    entry: DEF-0158-the: - 2026-12-08 (session 3f15befe; TASK-248, commit 3d333c1921eb1061375a3a236c03a3ebc13dc38c, docs/runs
    entry: DEF-0158-the: - 2026-12-08 (session 3f15befe; TASK-252, commit c8f0fcdf61faebdda2432d5c0b3b3695a25454c4, docs/runs
    entry: DEF-0166-the: - 2026-12-08 (D-9531): TASK-249 was not accepted and not landed: "cat-file tree" follows a commit or
    entry: DEF-0166-the: - 2026-12-08 (session 3f15befe; TASK-250, commit 5c433ac7779b34a961c816693689850d60b6ccf3, docs/runs
    entry: DEF-0166-the: - 2026-12-08 (session 3f15befe; TASK-251, commit 19bc458716ad31808e7908b6cdecffdb4773ac77, docs/runs
    entry: DEF-0184-the: - 2026-12-08 (session 3f15befe; TASK-247, commit 78d3031d3376cace9db953ff6ffacdf8f16fb6cb, docs/runs
batch 16 (ended): tasks TASK-254 TASK-255 TASK-256 TASK-257 TASK-258
  start b61093e4873e end 6bc1701985e0
  count at start 68; count at end 83 (open 72 + entries 11 + dropped 0); rise 15; rise without entries 4
    new: DEF-0194-the (open)
    new: DEF-0195-wha (open)
    new: DEF-0196-the (closed)
    new: DEF-0197-the (open)
    new: DEF-0198-ass (open)
    new: DEF-0199-spe (closed)
    new: DEF-0200-the (open)
    entry: DEF-0132-aut: - 2026-12-08 (session 3f15befe; TASK-256, commit 0c275b9b1c09f5af99972881127848e438829de5, docs/runs
    entry: DEF-0132-aut: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9650): the owner answered "
    entry: DEF-0132-aut: - 2026-12-09 (session 3f15befe; TASK-257, commit d80e15d584080e47fc645073fbbfa8faaf8dd129, docs/runs
    entry: DEF-0145-the: - 2026-12-08 (session 3f15befe; TASK-254, commit 07ab66300f41ca0d6caa77d11eff84565a818915, docs/runs
    entry: DEF-0158-the: - 2026-12-08 (session 3f15befe; TASK-255, commit 1ba6dd9ac1de28bbe44d7d748552e820fb85f80c, docs/runs
    entry: DEF-0165-the: - 2026-12-09 (session 3f15befe; TASK-257, docs/runs/TASK-257-acceptance.md; decided by: decision age
    entry: DEF-0167-c13: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9596, D-9597 and D-9607): l
    entry: DEF-0167-c13: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no
    entry: DEF-0168-c13: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no
    entry: DEF-0169-c13: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no
    entry: DEF-0170-c13: - 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no
batch 17 (ended): tasks TASK-259 TASK-260 TASK-261 TASK-262 TASK-263
  start 6bc1701985e0 end 10bf7fd5636f
  count at start 72; count at end 87 (open 72 + entries 15 + dropped 0); rise 15; rise without entries 0
    entry: DEF-0056-the: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned 
    entry: DEF-0090-a-c: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned 
    entry: DEF-0132-aut: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9715): the count of plan A 
    entry: DEF-0137-the: - 2026-12-09 (session a8e50aac; D-9718 S1, D-9720; decided by: decision agent (A41, A51), D-9720): s
    entry: DEF-0137-the: - 2026-12-09 (session a8e50aac; TASK-259, task commit 3a40c42930f831809bb35e7c2f53f45c03a1f071, acce
    entry: DEF-0137-the: - 2026-12-09 (session a8e50aac; the design note of D-9733, ruled at D-9734; decided by: decision age
    entry: DEF-0137-the: - 2026-12-09 (session a8e50aac; TASK-260, task commit b4880fca9f98019ad70c9f5863b8442489b76089, acce
    entry: DEF-0137-the: - 2026-12-09 (session a8e50aac; TASK-261, task commit 5848ed77e81f1f6b67d933fdcdb0ee613b0d8245, acce
    entry: DEF-0158-the: - 2026-12-09 (session a8e50aac; TASK-262, task commit 7032542d772484c0089680b53553d17fb0d07733, acce
    entry: DEF-0158-the: - 2026-12-09 (session a8e50aac; TASK-263, task commit 177a42202bf97f85463831c8cefe5fa018d1feb5, acce
    entry: DEF-0162-the: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned 
    entry: DEF-0168-c13: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned 
    entry: DEF-0187-a-l: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9717): no longer a planned 
    entry: DEF-0194-the: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9715): the count of plan A 
    entry: DEF-0200-the: - 2026-12-09 (session a8e50aac; decided by: decision agent (A41, A51), D-9715): stays open, Blocks v
batch 18 (ended): tasks TASK-264 TASK-265 TASK-266 TASK-267 TASK-268
  start 10bf7fd5636f end 8c2b02c58847
  count at start 72; count at end 80 (open 74 + entries 6 + dropped 0); rise 8; rise without entries 2
    new: DEF-0201-the (open)
    new: DEF-0202-the (open)
    entry: DEF-0142-the: - 2026-12-10 (session a8e50aac; TASK-267 accepted, task commit 27e8a091b5847204176cf12d2d142a3181f16
    entry: DEF-0158-the: - 2026-12-09 (session a8e50aac; TASK-264, task commit eddaffb102c225f6a5ed849210e4a5e9eacd6edf, acce
    entry: DEF-0158-the: - 2026-12-09 (session a8e50aac; TASK-265, task commit 911bc0bbdbddc1b1768c2a5b6515d5eb7e601e58, acce
    entry: DEF-0158-the: - 2026-12-09 (session a8e50aac; TASK-266, task commit 8bc7944f89ae42b2f0fad25ce8121d949fa3b543, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-267, task commit 27e8a091b5847204176cf12d2d142a3181f16ad3, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-268, task commit 32d9c31da20e89c731085b3b9ea47b1b9019e61e, acce
batch 19 (ended): tasks TASK-269 TASK-270 TASK-271 TASK-272 TASK-273
  start 8c2b02c58847 end f862b1d56318
  count at start 74; count at end 81 (open 75 + entries 6 + dropped 0); rise 7; rise without entries 1
    new: DEF-0203-the (done)
    new: DEF-0204-the (done)
    new: DEF-0205-the (done)
    new: DEF-0206-the (open)
    new: DEF-0207-the (open)
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-269, task commit 7fa4ef7f64f81d052351347bc2236f5c7d7ef8c4, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-270, task commit 7df0454778d97938753eabe1e4e05518590512f0, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-271, task commit 05c7959451dd1851e806c41197835893f19a8492, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-272, task commit 43562afb45a1ad7d7380427ecee59694ebaab4f0, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-273, task commit dd31b018320da03f41bdc84ff13679eb041b67e1, acce
    entry: DEF-0202-the: - 2026-12-10: done in TASK-271 (task commit 05c7959451dd1851e806c41197835893f19a8492, accepted at D-
batch 20 (ended): tasks TASK-274 TASK-275 TASK-276 TASK-277 TASK-278
  start f862b1d56318 end 3f234df11866
  count at start 75; count at end 80 (open 72 + entries 8 + dropped 0); rise 5; rise without entries -3
    new: DEF-0208-the (done)
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-274, task commit efda98f744fc1660129031a8543c1cba5a01fcd8, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-275, task commit a2a81ebfc0fa9baa175075cf00db87ac04c8ace8, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-276, task commit e9dd355e3be9cf17fc0b3ff3315fb40553e60d85, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-277, task commit f0e0417c21109ad871700e55f53521f4fd2da069, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; the specification change-set of DEF-0158, decisions D-9996, D-9997 a
    entry: DEF-0200-the: - 2026-12-10 (session a8e50aac; TASK-278, task commit c6e9a76877543206bd7a318af94f7e90276e1526, acce
    entry: DEF-0206-the: - 2026-12-10: done by TASK-274 (D-9952); the points that its reviews found are stated limits in docs
    entry: DEF-0207-the: - 2026-12-10: done by TASK-275 (D-9961); R1 to R6 and T1 to T2 were applied word for word; the point
DONE count
```

## The CI of the task branch (the run list t278k/at_t278_branch/runs.json and check_out_t278.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48554036977,"event":"push","headBranch":"task/TASK-278","headSha":"c6e9a76877543206bd7a318af94f7e90276e1526","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48554036809,"event":"push","headBranch":"task/TASK-278","headSha":"c6e9a76877543206bd7a318af94f7e90276e1526","status":"completed","workflowName":"aieos-native"}]
ids: tip c6e9a76877543206bd7a318af94f7e90276e1526 contract commit 6b6b3bfd7e30471d6f05b8a211d8f290fa94838b contract base 1db6e8249f8862ab906c93031839178db5c0db16 contract sha256 5e165ebf30c84fe1ae2d2d165240d93d08b91d91fb29507495518a7a7a6f5e9f log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t278k/at_t278_branch/log_48554036977.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"c6e9a76877543206bd7a318af94f7e90276e1526"
count 1 (want 1): "headBranch":"task/TASK-278"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-278 contract commit 6b6b3bfd7e30471d6f05b8a211d8f290fa94838b base 1db6e8249f8862ab906c93031839178db5c0db16
count 1 (want 1): G0 contract sha256 5e165ebf30c84fe1ae2d2d165240d93d08b91d91fb29507495518a7a7a6f5e9f
count 1 (want 1): c6e9a7687754 M	tests/unit/test_listed_change_check.py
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
count 1 (want 1): G0 scope: task TASK-278, commits 1, paths 1, failures 0
count 1 (want 1): deterministic_rule: files 346, changed paths 1, findings 0
count 1 (want 1): OPS-003: files 346, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4770 run, 0 failed, tests from 1db6e8249f8862ab906c93031839178db5c0db16, src from c6e9a76877543206bd7a318af94f7e90276e1526
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4254 tests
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

## The CI of main after the landing (the run list rec278l/at_main278/runs.json and check_out_main278.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48558072757,"event":"push","headBranch":"main","headSha":"c6e9a76877543206bd7a318af94f7e90276e1526","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48558072741,"event":"push","headBranch":"main","headSha":"c6e9a76877543206bd7a318af94f7e90276e1526","status":"completed","workflowName":"aieos-checks"}]
tip c6e9a76877543206bd7a318af94f7e90276e1526 prefix c6e9a7687754
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"c6e9a76877543206bd7a318af94f7e90276e1526"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): c6e9a7687754 M	tests/unit/test_listed_change_check.py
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
