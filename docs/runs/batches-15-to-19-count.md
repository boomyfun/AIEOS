# The count of the batches 15 to 19 (master plan section 6 point (6) (c), revision 14): the records file docs/runs/batches-15-to-19-count.md (D-10004 (3), D-10015); batch 20 is shown only as "so far", as it stood when the count was run

Decided by: decision agent (A41, A51), D-10000 to D-10004 and D-10015; not the owner's and not a governor result. Written in session a8e50aac-87a1-4948-a7ea-3f7e99a12969 on 2026-12-10. It states a count that the acceptances from TASK-247 to TASK-277 did not state.

## What was counted
Batches of five accepted tasks, from TASK-247 (batch 14 ended with TASK-246, TASK-246-acceptance.md :127): batch 15: TASK-247, 248, 250, 251, 252; batch 16: TASK-254 to 258; batch 17: TASK-259 to 263; batch 18: TASK-264 to 268; batch 19: TASK-269 to 273; batch 20: TASK-274 to TASK-277 (4 of 5, NOT ENDED when the count was run; its fifth task, TASK-278, is stated below). TASK-249 and TASK-253 were never accepted.
The rule (master-plan.md :111, revision 14): the count at a batch's start is the number of items open, resumed or waiting-owner at the records commit of the task before it; the count at its end is the number of such items at the records commit of its last task, plus the entries added under (a) to existing items since the batch began, plus the items dropped; the rise is the end count minus the start count; accepted limits are left out.
The command: python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py (a copy of count_batches2.py, read-only; the output below is that of its one run); the entries that count are the 44 Log lines of the batches, classified by D-10002 REASONS 5 and D-10003 REASONS 3 (a finding or a limit added to an existing item, or an unsure line, counts; a closing, a task's acceptance of an item, a triage or scheduling line and a wording line count nothing).

## The result (the corrected table)
Batch 15: 68 - 69 + 5 counted entries = 4. Batch 16: 72 - 68 + 1 = 5. Batch 17: 72 - 72 + 5 = 5. Batch 18: 74 - 72 + 3 = 5. Batch 19: 75 - 74 + 0 = 1. The rises are 4, 5, 5, 5 and 1: 20 items owed, none closed. Batch 20: so far, not ended when the count was run.
After the count was run, TASK-278 (the first clean-up task, DEF-0200's) was accepted at D-10013. It is batch 20's fifth accepted task, so batch 20 ends at the records commit of TASK-278; batch 20's count is made at that commit and stated in the records of TASK-278, not here. TASK-278 closed no item as done: DEF-0200 stays open, narrowed (D-10013), so TASK-278 counts toward no rise, and the running totals owed below (40) are unchanged by it.

## The running totals owed (D-10004 REASONS 3)
Batches 15 to 19: 20 (above). Batch 13: 3 (3 of 6, TASK-277-acceptance.md :52). Batch 14: 4 (0 of 4, ibid.). The older series under revision 17: 2 (TASK-246-acceptance.md :127). The first batch under revision 13: 11 (25 of 36, last stated at TASK-229-acceptance.md :75). The second batch: 0 (12 of 12, TASK-189-acceptance.md :119). Total: 40.

## Departures (stated, none excused)
- No rise was computed at the ends of batches 15 to 19, and product tasks were accepted after them (the acceptances of TASK-273 to TASK-277 state only the rises of batches 13 and 14, for example TASK-277-acceptance.md :52).
- No acceptance after TASK-229 states the first batch's running total, although revision 13 requires each acceptance to state it.
- TASK-257 and TASK-258 were accepted without a clean-up task between them while planned items remained (D-9716, D-9717).
- In D-10002 the Edit tool changed two scratchpad files after their creation and some read-only shell calls were not named by a release (accepted with no undo, D-10003 and D-10004); one command began with a cd (a slip of the form).
- The 12 reclassifications of D-10003 REASONS 3 stand; none was disputed.

## The count script's command and path, the first run's output, and the corrected table's last lines (by machine)
15df8555e436abf4fe6015649278465ab959f3107c202d5a37177459dbef9080 *C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py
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
batch 20 (NOT ENDED, 4 of 5): tasks TASK-274 TASK-275 TASK-276 TASK-277
  start f862b1d56318 end b30618e4f48b
  count at start 75; count at end 79 (open 73 + entries 6 + dropped 0); rise 4; rise without entries -2 (so far)
    new: DEF-0208-the (done)
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-274, task commit efda98f744fc1660129031a8543c1cba5a01fcd8, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-275, task commit a2a81ebfc0fa9baa175075cf00db87ac04c8ace8, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-276, task commit e9dd355e3be9cf17fc0b3ff3315fb40553e60d85, acce
    entry: DEF-0158-the: - 2026-12-10 (session a8e50aac; TASK-277, task commit f0e0417c21109ad871700e55f53521f4fd2da069, acce
    entry: DEF-0206-the: - 2026-12-10: done by TASK-274 (D-9952); the points that its reviews found are stated limits in docs
    entry: DEF-0207-the: - 2026-12-10: done by TASK-275 (D-9961); R1 to R6 and T1 to T2 were applied word for word; the point
DONE count
Counted entries: batch 15: 5 (out:5, 6, 7, 8, 9); batch 16: 1 (out:21); batch 17: 5 (out:38 to 42); batch 18: 3 (out:55, 58, 60); batch 19: 0.
The formula (D-10003 REASONS 5): rise = open at end + dropped - open at start + counted entries; the open counts and the starts are those of count_out2.txt (:3, :13, :34, :52, :63).
batch 15: 68 + 0 - 69 + 5 = 4
batch 16: 72 + 0 - 68 + 1 = 5
batch 17: 72 + 0 - 72 + 5 = 5
batch 18: 74 + 0 - 72 + 3 = 5
batch 19: 75 + 0 - 74 + 0 = 1
The rises are 4, 5, 5, 5 and 1: 20 items owed, besides the older batches 13 and 14 and the older series. Batch 20 (not ended): 73 + 0 - 75 + its counted entries (none read here) so far -2 or higher.
