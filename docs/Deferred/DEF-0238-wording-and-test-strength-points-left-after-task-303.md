# DEF-0238: wording and test-strength points left after TASK-303

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-303-acceptance.md; the reviews of TASK-303's push 2 and push 2b; D-10771, D-10777, D-10778)
- Deferred by: decision agent (A41, A51), D-10771, D-10777 and D-10778
- Decision group: A (docstrings and tests of src/aieos_bootstrap/decision_replay.py, launcher.py, startup.py and writer.py and their tests, class high)
- Blocks v0.1: no (wording that is incomplete or under-claims, and test strength; no wrong behaviour is shown)
- Scheduled in: v0.2 or later (concept section 16): text and test strength only

## What
Texts:
- (1) tests/integration/test_launcher_repo.py's module docstring counts observe_gone among "the real writer functions"; its default in launcher.py is read_set_record.observe_gone, a real default but not a writer function.
- (2) decision_replay.py's module docstring says a finding of the engine gate or of the historical gate fails every decision.execution line; when --governor-pin is given, every decision.acceptance line fails too.
- (3) The LIMITS entry on engines/__init__.py says the load of the copy is watched "only on the command line"; an in-process main(..., watch=True) is watched too (the entry under-claims).
- (4) The finding of a reconcile that raises, in startup.recover, is a source line over 120 characters, which the KNOWN LIMITS (5) of docs/tasks/TASK-303.yaml does not name.
Tests:
- (5) No mutant shows that the assertion of set_mark before the append (test_startup.py; DEF-0232 (5)) is the one that fails.
- (6) The why_tree and checked_ok tests of test_decision_replay_historical.py run with the record's value accepted, so their findings are the same on either path; m05 and m23 die only through an AttributeError, and "keeps the record off the historical path" is not shown (pins=[] would show it).
- (7) The compile-hash raise of the watched load is covered only by the existing test_other_bytes_of_the_copy_do_not_run, with no mutant (DEF-0222 (iii)).
- (8) m17 to m20 are placed only before the mapping refusal; the non-mapping and raise paths have no mutant.
- (9) TASK303RealStoreAtStart does not pin start's final result or reason, reads the log back only as non-empty, stands in HEAD, base, config and status (a dirty tree cannot fail it), and its "recover: appended" assertion depends on the history at f216376e.
- (10) test_a_start_with_no_store_releases_no_lease_of_a_submission calls startup.recover; its no-release assertion holds by construction when no lease exists and discriminates only against m24.
- (11) read_watermark's TypeError is tested with '' only.
- (12) Each mutant is run against a whole class or module, so a kill does not name the intended test (m12 for DEF-0232 (6), m16 for DEF-0237 (2), and the others).
Carried in their own items, not here: DEF-0232 (1) and (7); DEF-0237 (1) and (3).
Sources: p2t303/ and p2t303b/review_out_raw_*.txt of the session scratchpad, pinned in docs/runs/TASK-303-acceptance.md.

## Why deferred
Found by the two review rounds of TASK-303 and ruled by D-10771, D-10777 and D-10778: each is wording that is incomplete or under-claims, or the strength of a test that exists; no behaviour is wrong. A push 2c was refused (D-10777); rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds any of the files named, or that takes up DEF-0232 or DEF-0237.

## Depends on
TASK-303 accepted (D-10778). Related: DEF-0232, DEF-0237.

## Search before opening (rule 19 B5c)
Run read-only at 555e03739a36cf146d13303e205d88b8f1b19e31 over docs/Deferred, ignoring case, with the pattern `observe_gone|only on the command line|historical gate|watermark length|TASK303RealStoreAtStart|read_watermark|test_a_start_with_no_store`:
```
docs/Deferred/DEF-0222-the-tests-and-texts-of-the-historical-engine-loader.md:19
docs/Deferred/DEF-0223-a-failed-engine-gate-on-a-log-with-no-decision-record-exits-0-and-prints-nothing.md:11
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:14
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:30
docs/Deferred/DEF-0232-the-test-strength-and-wording-points-of-task-301s-reviews.md:13
docs/Deferred/DEF-0232-the-test-strength-and-wording-points-of-task-301s-reviews.md:14
docs/Deferred/DEF-0232-the-test-strength-and-wording-points-of-task-301s-reviews.md:34
docs/Deferred/DEF-0234-docstring-points-of-recovery-at-start.md:14
docs/Deferred/DEF-0236-gone-records-are-appended-before-recovery.md:11
docs/Deferred/DEF-0236-gone-records-are-appended-before-recovery.md:23
```
Ruling (D-10781): DEF-0222 :19 and DEF-0234 :14 are in items that these records close as done, and their points are the ones TASK-303 built; DEF-0230 :14 and :30 are in an item that is done; DEF-0223 :11 names the exit 0 of a log with no decision record, a behaviour point, not the docstring sentence of point (2); DEF-0236 :11 and :23 name the order of the gone records step and recovery, not the wording of observe_gone in a test docstring; DEF-0232 :13 and :14 are its points (3) and (4), which TASK-303 did, and the test strength they leave is points (10) and (11) here; DEF-0232 :34 is its search record. No open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10771, D-10777, D-10778).
- 2026-12-18 (session a8e50aac; TASK-306 accepted, D-10832; decided by: decision agent (A41, A51), D-10832): not done. The Resume-when (the next task contract whose write set holds any of the files named) was met by TASK-306's contract, and none of its points was taken, because rule 15 allows one function per task and the contract names DEF-0223 only. Status, Blocks and Resume-when are unchanged.
- 2026-12-18 (session a8e50aac; TASK-308 accepted as built, D-10867; landed D-10868; decided by: decision agent (A41, A51), D-10867): partly done: point (4), the finding of a reconcile that raises, whose source line was over 120 characters, is done by this change (the new lines are within 120). The other points are not taken (rule 15, one function per task). Status open, 'Blocks v0.1: no' and 'Resume when' unchanged.
- 2026-12-18 (session a8e50aac; TASK-309 accepted as built, D-10890; decided by: decision agent (A41, A51), D-10890): not done. The Resume-when (the next task contract whose write set holds any of the files named) was met by TASK-309's contract (its write set holds decision_replay.py and tests/unit/test_decision_replay_historical.py), and none of its points was taken, because rule 15 allows one function per task and the contract names DEF-0221 only. Status, Blocks and Resume-when are unchanged.
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; decided by: decision agent (A41, A51), D-10990): partly done: points (1) to (3) and (5) to (11) are done by TASK-313 (docs/runs/TASK-313-acceptance.md, AC3), and (4) was done at TASK-308. Point (12) is not met: the TASK-303 mutants, rebuilt as t303-mNN, were run per class or module, and only the tests that failed were then named; they were not run per named test (R2 F8). t303-m06 dies by a crash, not by the asserted finding; t303-m06, m08, m12 and m14 show ERROR only; t303-m15 was dropped (D-10977). Status open, 'Blocks v0.1: no' and 'Resume when' unchanged.
- 2026-12-20 (session a8e50aac; TASK-315 accepted as built, D-11054; landed D-11055 and D-11056; docs/runs/TASK-315-acceptance.md; decided by: decision agent (A41, A51), D-11058): not done. TASK-315's write set holds files that this item names (D-11005 (2)); its one open point (12), each TASK-303 mutant run per named test, is not taken, reason (3) of D-11005 (2): it needs a rebuild of TASK-303's mutant set and a run per named test, a work product of its own that TASK-315's change does not include. TASK-315 ran its own mutants m1 to m13 per named test. Point (1) was done by TASK-313 (the Log line of 2026-12-19). Status, Blocks and Resume-when are unchanged.
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11090): not done. Its one open point (12), each TASK-303 mutant run per named test, is not taken, reason (3): the TASK-303 mutants ran per class or module and no per-test set is pinned, so it needs a rebuild and a run of its own (TASK-316.yaml :3; scope316d.md section 1). Status, Blocks and Resume-when are unchanged.
- 2026-12-20 (session a8e50aac; TASK-317 accepted as built, D-11108; landed D-11109; docs/runs/TASK-317-acceptance.md; decided by: decision agent (A41, A51), D-11108 and D-11111): not done. Its Resume-when is met, since the item names launcher.py and TASK-317's write set held it (TASK-317.yaml :8-:9); not taken, reason (3): its one open point (12), each TASK-303 mutant run per named test, needs the mutant set rebuilt and run, and TASK-317 is text only with no mutants (TASK-317.yaml :20). Status, Blocks and Scheduled in are unchanged.
- 2026-12-22 (session a8e50aac; TASK-324 accepted, D-11269; landed D-11270; docs/runs/TASK-324-acceptance.md; decided by: decision agent (A41, A51), D-11269): done. Point (12), the one point still open, is met: each of the TASK-303 mutants, as rebuilt at TASK-313, ran against one test named before the run (TASK-313's m7 in place of t303-m15, whose text is gone since TASK-308), and that test killed it (docs/runs/TASK-303-mutants-per-test.md; same-lineage evidence). t303-m12 dies at tests/unit/test_recovery.py :373, so the assertion at :375 still has no mutant that fails it (TASK-324-acceptance.md, limit (6)). Main's CI at e0fd907a5cc4a34b76e5395600e720ce0ce3961e succeeded (aieos-checks run 50983957559).
