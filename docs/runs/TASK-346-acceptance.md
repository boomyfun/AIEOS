# TASK-346: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-25)

Decided by: decision agent (A41, A51), D-11550; landed by D-11551; these records D-11552. Not the owner's acceptance. Effect: advisory. Bound to the commit 5e6d0136eb210bfa48179c3aa987f797b257e08f on the branch task/TASK-346 (one commit on main 41b748de546206eda4dfdba6c09547aab8c902e8) and to the contract docs/tasks/TASK-346.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0236 and DEF-0266 are done.

## The items of the contract's search (AC5): one state each
- DEF-0266: closed as done (AC1 to AC3). AC3: real_record 22 s (8 tests), historical_record 15 s (2 tests), both exit 0, limit 90 s (p166c346/times346.txt :1 and :2; MAIN 562445, TIMED-346-OK). The base's observation: DEF-0266 :12, 107.9 s for the real module; :33, 59.769 s for the historical module with another suite running beside it. Times are of this machine (contract limit 3). The whole suite gave a result for both (p78t340/suite_x_out.txt: 0 modules not exit 0).
- DEF-0236: closed as done (AC4, AC5). The two specifications agree since specification 1 revision 10, which the base holds: docs/specs/spec-01-state-and-event-model.md :104 (status line :3), matrix row F188 (docs/pre-genesis/decision-matrix.md :452); the docstring of startup.py at the evaluated commit agrees: :4, :65 and :66 (p166c346/new/src/aieos_bootstrap/startup.py).
- DEF-0265: open; point (ii) done (the real module's docstring); the other points lie in other files (not taken, 5). A dated Log line, which also carries the comment at startup.py :399 (below).
- DEF-0235: open (not taken, 3). Its Resume when is met by this write set: a dated Log line.
- DEF-0030: open (not taken, 3).
- DEF-0137: open (not taken, 5).
- DEF-0213: open (not taken, 3).
- DEF-0233: open (not taken, 3).
- DEF-0011 (named by hand): open (not taken, 5).

## Reviews of the evaluated commit
- R1, claude-haiku-5-5 (agent a02dd80bb18d65ae0): no class B. Finding 1, class U ("minor"): the module docstrings and contract limit (1) say "made once", which leaves out reads answered with an error. Findings 2 to 9 class W or confirmations.
- R2, decision_agent_review, claude-opus-5-6, same lineage as the worker (agent af974302f360217be): no class B. U1: startup.py :399, a comment the commit does not touch. U2: contract limit (1) is too wide. W1 to W4.

## Rulings on the findings (D-11549 (3))
- The docstring sentence (R1 1, R2 W4): class W, no mend. kept_read's own docstring and the comment on KEPT, in the same module, state the exception. Accepted limit, L1. DISSENT kept: R1 classed it U.
- R2 U2: no edit of the contract. The exact limit: within one module, an equal Git read of a replay that is given kept_read is made once if it was answered with error None; a read with an error is made again; test_line_13_fails_without_the_copy reads directly.
- R2 U1 (startup.py :399, "before reconcile and before any append of this start"): class U, outside AC4 (only docstring lines may change), so not fixed here; a dated entry in the Log of DEF-0265. Blocks v0.1: no.

## Accepted limits
Contract (TASK-346.yaml :22), counted as 3: (1) as stated exactly above; a repository that changes while the module runs is not seen by a later equal read. (2) The CI's replay step is not faster. (3) Times are of this machine.
From the reviews, each "Blocks v0.1: no":
- L1. The "made once" sentence of both module docstrings leaves out that a read with an error is made again (R1 1, R2 W4). Why no: the rule stands in the same file.
- L2. An answer with a non-zero exit code and error None is kept, so a passing git failure would repeat to later equal reads (R1 2, R2 (b)). Why no: it cannot turn a failed read into a good one, and neither review found a test that passes wrongly through it; the three tests of L5 accept any failure, as before this change.
- L3. The key is the repository and the arguments: the timeout is not in it, and a tuple of arguments would be answered where gitread.run takes only a list (R1 4 and 7, R2 (b)). Why no: the replay's callers pass lists, and a time-out is never kept.
- L4. A live read is no longer repeated, so a fault that shows only on a second equal Git read would not be seen (R2 (c)). Why no: no test names that.
- L5. The two refusal tests and the no-pin entry test assert only "not ok" or exit 1 (R1 5, R2 (c)). Why no: the weakness is older than this change, and AC2 keeps the assertions.
- L6. startup.py :65 names only the append of gone sessions' records: the launcher step also removes the stored reads and covers only the gone sessions of the task being started (R1 6, R2 W1). Why no: the sentence is true of what it names.
- L7. startup.py :66 "nothing else writes the log or the store while recovery runs" rests on one task at a time, which no longer stands beside it as its reason (R2 W2). Why no: the line before states one task at a time.
- L8. "its copy" in the real module's docstring can be read as a copy of the record; it means the copy of that other governor (R2 W3). Why no: the flag named beside it says which.
No item is opened.

## Batch count
TASK-346 closes two items as done, so it is a clean-up task. It is the fifth accepted task of batch 31 (TASK-342 to TASK-346), so batch 31 ends at this acceptance; its count is made after the records commit with records-route/count_batches.py of the self-build working folder and stated in its own section, as at TASK-302.
- DEF-0236 was opened by TASK-302, inside batch 24 (its fifth task), and was open at that batch's end: its closing counts toward batch 24, whose remaining figure falls from 2 to 1.
- DEF-0266 was opened by TASK-337, inside batch 30: its closing counts toward batch 30, whose remaining figure falls from 13 to 12.
- Owed in all falls from 120 to 118. Source of the figures before: docs/runs/TASK-345-acceptance.md :85.
- Accepted limits of this task: 11 (3 of the contract, L1 to L8); batch 31's running total of limits is 52 (41 before, docs/runs/TASK-345-acceptance.md :84).
- Items opened 0, closed as done 2 (DEF-0236, DEF-0266), dropped 0; open items 73 (75 before, :83); with 'Blocks v0.1: yes' 9, unchanged (neither closed item blocks).

## Evidence (AC6)
By machine at the evaluated commit (MAIN 562472): numstat startup.py 3 3, historical_record 16 3, real_record 22 9; startup.py 499 lines, 29442 bytes, SHA-256 f2cd8620bb56f2a813e3b827e73104f519983e78fd17c3512888052208d75f3c; historical_record 113 lines, 5800 bytes, SHA-256 48bcfb49a83d5844cfa42e1675eb93e0fab7358c6185f15effb25940ef6b89a7; real_record 116 lines, 7717 bytes, SHA-256 f0687f1309e14f9352965e9d707d8df1a4e7230eb7c618c08eec8e6c376b5072; BAD-BYTES 0.
AC2: the lines with "def test_" or "self.assert" are equal to the base's (MAIN 562467: SAME 3 ASSERTS 2).
AC1: met, by R2's answer (a) and the decision agent's own reading of the diff (p166c346/diff346.txt).
AC4: the syntax trees of startup.py without docstrings are equal and both versions have 499 lines (MAIN 561952, EDITS-346-OK); that file was then compared byte for byte with the drafted copy (MAIN 562363, BUILT-548) and that copy with the commit (MAIN 562467, SAME 3).
DEF-0236 and DEF-0266 are closed only by the records commit, after main's CI read at the landed commit ends CHECK-OK.
Rule steps: deterministic_rule 363 files, 3 changed paths, 0 findings; OPS-003 363 files, 0 findings (p166c346/rules346.txt :3 and :6). Lint: BANDIT-EXIT 0, PYFLAKES-EXIT 0 (p166c346/ana346.txt :143 and :145).
Suite, one module per run, in a clone of the commit (p78t340/suite_x_out.txt): unit 4761, integration 322, property 253; FAILING lines 0.
Branch CI (task/TASK-346): aieos-checks and aieos-native completed, success, in the shape written before the push (p167w346/expect_ci346.md); p167w346/ci346.txt :61 "mismatches: 0" (MAIN step CK2: CHECK-OK). Ran 4761, 322 and 253 tests (:44 to :46), equal to main's run; G0 scope commits 1, paths 3, failures 0 (:33); conformance base run outcome pass (:36); base tests 5336 run, 0 failed (:40); replay 30 records, 27 passed, 0 failed, 3 not replayed (:55); the five replay tests end ok in the raw log (p167w346/at_t346_branch). Full output: p167w346/fetch346.txt.
Main's CI at the landed commit: met (below).

## The landing
By D-11551: one push of the commit to main (41b748de546206eda4dfdba6c09547aab8c902e8 to 5e6d0136eb210bfa48179c3aa987f797b257e08f) after a dry run and a secret and e-mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51812418322 and aieos-native run 51812418330: both succeed, mismatches 0. None of the eight task steps left with 'no task': 4761 unit, 322 integration and 253 property tests ran; deterministic_rule: files 363, changed paths 0, findings 0; OPS-003: files 363, findings 0; static_security_analysis: 5 lines 'No issues identified.'. G0 scope and the GOV-003 base tests printed 'no task', as expected. Replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path), the same counts as main's last read before the landing (p163r547/check_out.txt). The checks job took 197 seconds (2026-12-25T16:11:03Z to 2026-12-25T16:14:20Z).

## Slips
None changed anything of the repository or of GitHub beyond the released steps. The stops and slips are on the History page of these records.

## Running totals
Open items 73; with 'Blocks v0.1: yes' 9. Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 1; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 12; together 118. The count of batch 31 follows in its own section.

## The count of batch 31 (master plan section 6 point (6) (c); decided by: decision agent (A41, A51), D-11552)
Appended by the commit after the records commit, before any push, as at TASK-302: the count script reads the records commit itself.
Command: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py` (self-build working folder; its SHA-256 checked against docs/runs/batches-15-to-19-count.md :25), run read-only at the records commit 79540da9639b03cb1f520750c0c07a69cd7fd62f. Its lines 343 to 364:

```
batch 31 (ended): tasks TASK-342 TASK-343 TASK-344 TASK-345 TASK-346
  start c38848385339 end 79540da9639b
  count at start 76; count at end 90 (open 73 + entries 17 + dropped 0); rise 14; rise without entries -3
    new: DEF-0268-a-c (done)
    entry: DEF-0024-ci-: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0055-the: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0071-the: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0115-a-t: - 2026-12-25 (session a8e50aac; TASK-342, docs/runs/TASK-342-acceptance.md; decided by: decision age
    entry: DEF-0132-aut: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0137-the: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0162-the: - 2026-12-25 (session a8e50aac; decided by: decision agent (A41, A51), D-11487 and D-11490): the sam
    entry: DEF-0162-the: - 2026-12-25 (session a8e50aac; TASK-342, docs/runs/TASK-342-acceptance.md; decided by: decision age
    entry: DEF-0162-the: - 2026-12-25 (session a8e50aac; decided by: decision agent (A41, A51), D-11510, D-11512 and D-11513)
    entry: DEF-0162-the: - 2026-12-25 (session a8e50aac; TASK-344, docs/runs/TASK-344-acceptance.md; decided by: decision age
    entry: DEF-0173-the: - 2026-12-25 (session a8e50aac; decided by: decision agent (A41, A51), D-11489): revision 38 of spec
    entry: DEF-0235-a-r: - 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision age
    entry: DEF-0236-gon: - 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-25 (session a8e50aac; TASK-345, docs/runs/TASK-345-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision age
    entry: DEF-0266-one: - 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision age
    entry: DEF-0267-no-: - 2026-12-25 (session a8e50aac; TASK-342, docs/runs/TASK-342-acceptance.md; decided by: decision age
DONE count
```

At its start 76 items; at its end 90 (open 73 + entries 17 + dropped 0); rise 14, without entries -3. All 17 listed entries count, closing and status lines among them (the method of D-11226 (2) (b), used since batch 26); the rise is 14 and is due in full, its deferral not used: a clean-up of at least 14 items closed as done is owed. Owed in all: 118 + 14 = 132.
Read by hand: DEF-0268 is the only item opened in the batch; its two dated lines are its opening and its closing, which count nothing more.
