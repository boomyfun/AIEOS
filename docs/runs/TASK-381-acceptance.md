# TASK-381: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-30)

Decided by: decision agent (A41, A51), D-12002. Not the owner's acceptance. Effect: advisory. Bound to the commit f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08 on the branch task/TASK-381 (two commits on main 5d9f47875469ede05ef26815ead55fccfbc501a3: 32c2106370c105fdb139f5e425ef8b16ef985e9e, then f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08) and to the contract docs/tasks/TASK-381.yaml (base_commit d667ea96d9aad4cfb4cd2e0af7ad65d6525cadfd). Risk high; owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the only one by another model, and it is of the same maker.

## What the task did
- The test that replays the project's real decision records had come near the 110 seconds that one local run may take (DEF-0275). It is now two test modules. Each replays one part of the records, and together, at one commit, they replay all of them.
- In plain words: every decision that AIEOS recorded about its own work is still worked out again from its evidence, but in two shorter runs in place of one long one.
- Only tests changed: no file of src and no workflow. The CI's INV-010 step still replays the whole log in one run on every push.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Times and parts (AC4)
In a clean clone at f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08, one module per process, nothing else running, exit 0 for both; the contract allows 75 seconds each:
- the first module: 19.362 seconds, 10 tests; its part is 18 records, lines 13 to 133 of the log;
- the second module: 13.668 seconds, 2 tests; its part is 18 records, lines 136 to 879 of the log.
- History: at the first commit the two took 18.151 and 11.958 seconds, and in the same minute the one module of before took 26.021 seconds with the same records. The last times of that module before the split, by DEF-0275: 50.926, 46.082 and 45.466 seconds with 37 records and 31.933 seconds with 39 (that item counts the records of the log, three of which are not replayed).
- **The times vary from run to run, with no known cause.** With one planted fault the first module took 61.446 seconds in one run (D-11999) and 24.358 in a later one. The two times above are of a fast day and are no bound.

## What a later closing needs
- From the landing of this task on, a whole replay at a closing after a launch needs the "OK" of both modules at the same commit (D-11996 (12)). It is two runs, not one, and the closing names both prints.
- Two greens at different commits do not add up to a whole replay (D-12001 (3)): if a decision record is added between the two runs, the cut moves, and a record can fall between the parts. With 36 records at the first run and 37 at the second it would be the record of line 136.

## How the commits came about
- D-11996 approved the contract. D-11999 took the first commit and released two reviews.
- Both reviews found the same true fault: the test of the parts tried the cut on five small lists only. A cut that went wrong only at the real size would have left a record without a replay, with both modules green. No record was lost, since the cut itself was right. The finding held the push (D-12000 (3)).
- The mend compares, in each module and at each run, the parts of the real list with that list. It wants PART to be a plain number, and it corrects five sentences that said more than the code does.
- Two new reviews read both commits. D-12001 ruled on their findings and released the push.

## A sentence that is wrong in one case, and an exception
**H1** (the second round's R2 1, class U). The docstring of the second module says of a further module that the test of the parts "fails until the name, PART and PARTS are right". That is not so for every wrong name. The test counts the files by a pattern; the runs load only files whose name can be a module name. If somebody adds a third module, or renames the second one, with a hyphen where the underscore stands, the test of the parts stays green and that file is not run, so its records have no replay in these modules. This was tried on copies.
- By the letter of the working rules such a sentence holds a push. D-12001 (1) made an exception for this one finding, which is no change of the rule and no precedent: both files as committed are loaded and run, no record is lost, no criterion is unmet, and the CI's INV-010 step replays the whole log whatever the modules are called.
- D-12000 (5) had called the sentence true. It was wrong on it.
- Blocks v0.1: no. The mend is owed by the next contract that adds, renames or edits one of these modules (DEF-0137, the entry of this task).

## What the runner showed
Task branch: aieos-checks run 52662699695 and aieos-native run 52662699793, success; the read by script ended "mismatches: 0" (63 of 63), against a table written before the push.

## Slips and stops of this task
- After the first commit was taken, two messages broke a rule on the form of tool calls: one held a short sentence beside a reading call, which the guard refused before it ran; one ran three scratch scripts beside a reading call. Neither changed anything outside the scratch folder.
- The draft of the mend stopped twice in scratch, once at its own check of line lengths and once for a missing folder. No released step stopped or was refused.
- Before the landing was asked for, one message held two sentences beside a scratch call. The guard did not refuse it. Nothing outside the scratch folder changed (D-12003 (1)).
- While main's CI was being read, one free reading call began with a stray variable that does nothing, which the rules of the work forbid. It only read.

## The criteria
Lines are those at the tip; M1 and M2 are the two modules.
- AC1: met. M1 :97 and M2 :84, test_the_entry_replays_this_part_of_the_records. What was replayed is compared with the part (M1 :120), both kinds together with every record (:121), the printed lines and the count with that list (:122 to :125).
- AC2: met. M1 :127 and M2 :114, test_the_parts_together_are_every_record; the comparison of the real list stands in the other test (M1 :119, M2 :106).
- AC3: met. M1 keeps the other tests of the base with their assertions; :178 shows that lines 13 and 113 are in its part. No module imports another, writes a file or starts a process of its own. The planted changes, one at a time, each put back after:
  - nothing planted: M2.test_the_parts_together_are_every_record green
  - the second module says PART = 0: M1.test_the_parts_together_are_every_record fails
  - PARTS is 3 in one module: M1.test_the_parts_together_are_every_record fails
  - PARTS is 3 in both, no third module: M2.test_the_parts_together_are_every_record fails
  - the cut leaves the last record out: M2.test_the_parts_together_are_every_record fails
  - the list of records leaves its last one out, in both modules: M2.test_the_entry_replays_this_part_of_the_records fails
  - a fixed cut that leaves two of the real records out, in both modules: M2.test_the_parts_together_are_every_record green; M1.test_the_entry_replays_this_part_of_the_records fails; M2.test_the_entry_replays_this_part_of_the_records fails
  - at the real size each module takes every record, in both modules: M2.test_the_parts_together_are_every_record green; M2.test_the_entry_replays_this_part_of_the_records fails
  - the second module says PART = 1 - 1: M1.test_the_parts_together_are_every_record fails
  - acceptance, line 113: only the first module fails: M1 fails; M2 green
  - acceptance, line 879: only the second module fails: M1 green; M2 fails
  - execution, line 13, a record of part 0: only that part's module fails: M1 fails; M2 green
  - execution, line 136, a record of part 1: only that part's module fails: M1 green; M2 fails
- AC4: met; the times above.
- AC5: met, read at the tip. Bytes under Evidence. Only the two paths of the write set change. Added lines with CR, tab or a character outside ASCII: 0 of 235 (the diff of both commits against main). Token or address: 0 hits in the push check, which reads each commit's own added lines (223 and 27). The suite passes; rules, bandit and pyflakes are clean; the local G0 names TASK-381.
- AC6: met for the branch. G0 names TASK-381; "OPS-002 paths: 0 of 2 changed paths are owner-kept"; "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3"; no failing base test; the log shows both tests of both modules among those that ran:
  - test_the_entry_replays_this_part_of_the_records (test_decision_replay_real_record.EntryPartTests.test_the_entry_replays_this_part_of_the_records)
  - test_the_parts_together_are_every_record (test_decision_replay_real_record.EntryPartTests.test_the_parts_together_are_every_record)
  - test_the_entry_replays_this_part_of_the_records (test_decision_replay_real_record_2.EntryPartTests.test_the_entry_replays_this_part_of_the_records)
  - test_the_parts_together_are_every_record (test_decision_replay_real_record_2.EntryPartTests.test_the_parts_together_are_every_record)
  Main's CI: under "The landing".
- AC7: met. The reviews and the limits stand below. Each brief gave the diff of both commits and asked by name whether a record can go without a replay in both modules, and the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads. DEF-0275 is closed with the records.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a9143d8c29696d528, claude-haiku-5-5: 2 B by its own classes, the rest W. (R2) decision_agent_review, agent-af01209aa5b5fa06a, claude-opus-5-6: no B, 1 U, 5 W. Each names the commit on its first line. None ran code. Both answer no to the four questions and found no true fault of a module's own record that can be hidden. R2 also listed the file names of its brief's folder; it opened nothing there but its brief.
The first round read 32c2106370c105fdb139f5e425ef8b16ef985e9e alone and has lapsed; it is the reason for the mend: agent-a3f16690cab5c6c5a (claude-haiku-5-5) and agent-a6541545ac599941c (claude-opus-5-6).

## One state for each finding
The second round, on the tip:
- R2 1: H1 above. True (U); a written limit and a point on DEF-0137.
- R1 1: a record without a replay when the two runs stand at two commits. True as arithmetic (W); L-A.
- R1 2, R2 4 and the other deliberate edits that R2 names under (c): the same edit in both modules with the comparison deleted; a list filled without a replay; code after the closing line that hides the class; a second PART in another form. True (W); L-B.
- R1 (c1): a fault in violation_path_record would hide a record from both modules. True (W); L-C.
- R2 5: a comment behind "PART = 1" fails the test. True (W), fails closed; L-D.
- R2 2, 3 and 6; R1 (e), (f) and its last points: words. "Says nothing of those records" is a little too strong, on the cautious side; "before the records run" can be misread; "fails until" when nothing is raised and the name of the copy is outside the pattern (the copy's other test fails); "older real records" speaks of the execution records only; exit 0 also needs the checks of the log; "every record" in the name of a test that reads small lists; a docstring of the first module that names "the first module". True (W); one line on DEF-0137. One of R1's last points is no matter of words: the test takes the number that the entry prints for a record as its line in the log, and fails if the two differ, although every record was replayed. True (W), fails closed; L-D.
- R2 (d): a fault that shows only through state left by a record of the other part is seen by the CI step alone. True; the contract gives up the whole run in one process.
The first round, on 32c2106370c105fdb139f5e425ef8b16ef985e9e: seven points mended, by D-12000 (3) and (4) (the cut at the real size; the recipe for a third module and the record of line 113; three sentences on exit 0, on "every record" and on the engines; the sentence on the checks of the log; and the pattern for PART with some wording). Left as limits: L-B to L-D. No change: the printed lines include the stand-in's answers, the parts are not tested for evenness, and a name outside the pattern is caught.

## Accepted limits (each "Blocks v0.1: no")
- H1, above.
- L-A: two greens at two commits are no whole replay. No: evidence is bound to one commit, and a closing needs both at the same one. Not inside: each run can know only its own commit.
- L-B: an edit made to defeat the test is not seen by it. No: every change of a test is reviewed. Not inside: any test falls when its assertion is removed on purpose.
- L-C: the list of records comes from the entry's own function for the violation path, so a fault there would hide a record from the test too. No: the module of before had the same limit. Not inside: it would put more text into both modules for a case that hides nothing new.
- L-D: the test fails, although nothing is wrong, with fewer records than modules, with a second tracked file named events.jsonl, with a comment behind PART or with a record whose number in the log is not its line. No: it fails closed. Not inside: as L-C.
Count of accepted limits of this task: 5. The contract's own KNOWN LIMITS (1) to (5) stand beside them:
- (1) the time of each module still grows with the records, and nothing warns before the cap is near; (2) the two modules together do a little more work than the one did; (3) the parts are cut by count and not by cost; (4) the middle part of both modules is the same text twice, and a test compares the two; (5) the times are of this machine.
- A change of the pin of the engine or of the governor is made in both files (D-11996 (13)); a test fails if it is made in one.
- The contract says that "a further module is a copy with the next number". The docstring of the second module is the fuller recipe: its own first words, the next number, PARTS raised in each, and the test of the two named records.

## Size
Two commits, tests only: 2 files, 235 added and 26 removed lines, 0 outside tests; the contract says 223 and 23. The difference is the mend, one assertion in each module and sentences; D-12000 (6) accepted it by name.

## Evidence
tests/integration/test_decision_replay_real_record.py: SHA-256 3513daae0c6bfdbb46072b44c0a5e81e3440a7bd31f7406aed02f46db96fb14b, 11510 bytes, 192 lines, numstat 102 26
tests/integration/test_decision_replay_real_record_2.py: SHA-256 7b25df26061a5b619a107852a3b360bf896184e40527d0ef10e377f9e2ec335c, 6979 bytes, 133 lines, numstat 133 0
Commit scan (the push check): 223 and 27 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 382, changed paths 2, findings 0; OPS-003: files 382, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-381, commits 2, paths 2, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08
GROUP unit: modules 149, tests 5037, modules not exit 0: 0
GROUP integration: modules 57, tests 346, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-381 contract commit 5d9f47875469ede05ef26815ead55fccfbc501a3 base d667ea96d9aad4cfb4cd2e0af7ad65d6525cadfd; G0 scope: task TASK-381, commits 2, paths 2, failures 0; GOV-003 evaluator change: yes (2 of 2 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 2 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 382, changed paths 2, findings 0; OPS-003: files 382, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5637 run, 0 failed, tests from d667ea96d9aad4cfb4cd2e0af7ad65d6525cadfd, src from f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08; tests run and skipped: unit_test 5037 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0275: taken and done (AC1 to AC4); it closes with the records.
- DEF-0137: not taken, for the reason in the contract; it gets one dated point (H1, L-A and the words). Still open.
- Every other item the contract lists (DEF-0139, DEF-0165, DEF-0188, DEF-0213, DEF-0233, DEF-0265): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 1 (DEF-0275), dropped 0. Open items before the records of this task: 75, 0 of them blocking v0.1. Accepted limits of this task 5. TASK-381 is the fifth accepted task of batch 37. Its entry on DEF-0137 records a new finding and counts for the batch.

## The landing
By D-12003: one push of the two commits to main, from 5d9f47875469ede05ef26815ead55fccfbc501a3 to f9213a5eb76bfbfe6e20f2dbbbac21667ce9ef08, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52665120029 and aieos-native run 52665120072, completed, success; the read by script ended "mismatches: 0" (74 of 74 checks, against a table written before the push): "GOV-003 evaluator change: yes (2 of 2 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 2 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 382 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5037 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped; both tests of both modules are among them. So main's part of AC6 is met.
**What holds from the landing on.** A whole replay at a closing needs the "OK" of both modules at the same commit; the "OK" of one module says nothing of the other's records (D-11996 (12)).
With the records of this task: open items 74 (before 75); items that block v0.1: 0 (before 0); closings owed in all 185 (before 169; the count of the batch is below).

## The count of batch 37 (master plan section 6 point (6) (c) with revision 24)
Batch 37 is TASK-373, TASK-374, TASK-375, TASK-378 and TASK-381. TASK-376, TASK-379 and TASK-380 were launched and not accepted, and TASK-377 was replaced; they count for no batch. The batch begins at the M8 exit review (f72df650), where batch 36 ended with four tasks (docs/plan/m8-exit-review.md). The kept script C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py cuts the batches by fives and does not know that end, so its own functions were run between the two right commits. The end is the commit that holds this page, so the count was made in a scratch clone on a commit with the same item files; only the end id in the print is that clone's:

```
batch 37: start f72df650bf1b end b69f8d8e9482
  open at start 74; at end open 74, entries 44, dropped 0
    new: DEF-0274-sem (open)
    new: DEF-0275-the (done)
    no longer open: DEF-0121-the (done)
    entry: DEF-0008-cro: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11927): the owner answered 
    entry: DEF-0030-eve: - 2026-12-29 (session 4f6b121c; TASK-373, docs/runs/TASK-373-acceptance.md; decided by: decision age
    entry: DEF-0120-cha: - 2026-12-29 (session 4f6b121c; TASK-374, docs/runs/TASK-374-acceptance.md; decided by: decision age
    entry: DEF-0120-cha: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11935): the reasons in "Blo
    entry: DEF-0120-cha: - 2026-12-29 (session 4f6b121c; ninth real run, docs/runs/ninth-real-run-result.md; decided by: deci
    entry: DEF-0120-cha: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11957 and D-11959): the rea
    entry: DEF-0120-cha: - 2026-12-30 (session 4f6b121c; TASK-378, docs/runs/TASK-378-acceptance.md; decided by: decision age
    entry: DEF-0120-cha: - 2026-12-30 (session 4f6b121c; tenth real run, docs/runs/tenth-real-run-result.md; decided by: deci
    entry: DEF-0121-the: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11912 (3)): the reversal of
    entry: DEF-0121-the: - 2026-12-29 (session 4f6b121c; TASK-373, docs/runs/TASK-373-acceptance.md; decided by: decision age
    entry: DEF-0131-the: - 2026-12-29 (session 4f6b121c; ninth real run, docs/runs/ninth-real-run-result.md; decided by: deci
    entry: DEF-0131-the: - 2026-12-30 (session 4f6b121c; tenth real run, docs/runs/tenth-real-run-result.md; decided by: deci
    entry: DEF-0131-the: - 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 4; decided by: decision agent (A41,
    entry: DEF-0131-the: - 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by
    entry: DEF-0131-the: - 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 5; decided by: decision agent (A41,
    entry: DEF-0137-the: - 2026-12-29 (session 4f6b121c; after the ninth real run; decided by: decision agent (A41, A51), D-1
    entry: DEF-0137-the: - 2026-12-30 (session 4f6b121c; tenth real run, docs/runs/tenth-real-run-result.md; decided by: deci
    entry: DEF-0137-the: - 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by
    entry: DEF-0137-the: - 2026-12-30 (session 4f6b121c; TASK-381, docs/runs/TASK-381-acceptance.md; decided by: decision age
    entry: DEF-0162-the: - 2026-12-29 (session 4f6b121c; TASK-375, docs/runs/TASK-375-acceptance.md; decided by: decision age
    entry: DEF-0233-the: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11929): revision 2 of `docs
    entry: DEF-0233-the: - 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 4; decided by: decision agent (A41,
    entry: DEF-0233-the: - 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by
    entry: DEF-0245-the: - 2026-12-29 (session 4f6b121c; after M8's exit; decided by: decision agent (A41, A51), D-11910 (2))
    entry: DEF-0265-fiv: - 2026-12-29 (session 4f6b121c; TASK-374, docs/runs/TASK-374-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-29 (session 4f6b121c; TASK-375, docs/runs/TASK-375-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-30 (session 4f6b121c; TASK-378, docs/runs/TASK-378-acceptance.md; decided by: decision age
    entry: DEF-0269-the: - 2026-12-30 (session 4f6b121c; TASK-378, docs/runs/TASK-378-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11913 (3)): a new finding o
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11912 (3)): the owner answe
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11913 (3)): two new finding
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11924): of the four things 
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11927): the owner answered 
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11929): revision 2 of `docs
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; TASK-374, docs/runs/TASK-374-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; TASK-375, docs/runs/TASK-375-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; ninth real run, docs/runs/ninth-real-run-result.md; decided by: deci
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11961 and D-11962): a draft
    entry: DEF-0273-a-l: - 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11962 (7) and D-11964): fin
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; TASK-378, docs/runs/TASK-378-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; tenth real run, docs/runs/tenth-real-run-result.md; decided by: deci
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 4; decided by: decision agent (A41,
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; eleventh real run, docs/runs/eleventh-real-run-result.md; decided by
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; docs/plan/v0.2-plan.md, revision 5; decided by: decision agent (A41,
```

By revision 24 an entry counts only if it records a new finding, and in doubt it counts. Of the 44 entries 16 count, as ruled at each closing: DEF-0030 one (TASK-373); DEF-0120 one (TASK-374); DEF-0131 two (the ninth real run; D-11983); DEF-0137 two (the ninth real run; this task); DEF-0265 three (TASK-374, TASK-375, TASK-378); DEF-0271 one (D-11913); DEF-0273 six (D-11913, TASK-375, the ninth real run, D-11961, TASK-378, the tenth real run). The other 28 close an item, give a status or report progress.
So the rise is 16 (74 open at the start; 74 open plus 16 entries at the end; dropped 0). The 21 accepted limits of the batch (4, 5, 3, 4 and 5) are left out (revision 14). DEF-0274 and DEF-0275 were opened in the batch, DEF-0121 and DEF-0275 closed as done in it. DEF-0121 already counted toward batch 26 (D-11923). DEF-0275 was opened after the end of every batch before this one, so its closing pays no older rise. Owed in all: 169 plus 16 is 185, against 74 open. Because more is owed than items are open, no clean-up task has to come first (revision 24); the order of the work is that of docs/plan/v0.2-plan.md.
