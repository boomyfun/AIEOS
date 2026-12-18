# DEF-0232: test strength and wording points of TASK-301's reviews

- Status: done
- Opened: 2026-12-17 (docs/runs/TASK-301-acceptance.md; the reviews of the code commit and of the fix commit; D-10704, D-10710, D-10711)
- Deferred by: decision agent (A41, A51), D-10711 and the decision that approves the records commit (D-10714)
- Decision group: A (tests and docstrings of src/aieos_bootstrap/recovery.py, startup.py and writer.py, class high)
- Blocks v0.1: no (test strength and wording; no wrong result and no false sentence is shown)
- Scheduled in: a later clean-up under rule 18 B1, within rule 15's limits

## What
- (1) B1: the reconcile finding names only some inputs (p2t301/review_out_raw_t301_g.txt :29).
- (2) X3: the kept-row sentence says "compensates", which is not true when the line stands after a raise (:48).
- (3) X4: read_watermark's docstring lists only its ValueError cases (:51).
- (4) T2: test_a_start_with_no_store does not show the difference DEF-0231 (3) names (:70).
- (5) T3: "adopted before any append" is checked by bytes, not by order (:74).
- (6) T4: the C1 and counter 3 assertion has no mutant (:77).
- (7) T6: the stand-ins use writer.watermark_covers with no mutant of it, and the stand-in's length-0 mark still always covers (:84).
- (8) X1-a: "nothing at this start when such a lease is given" relies on the unused-pair condition (p2t301b/review_out_raw_t301b_g.txt :13).
- (9) X1-b: "else the observation" omits an append that eventlog.append refuses (:14).
- (10) B2-a: an earlier argument check can raise before the duplicate check (:19).
- (11) R1 1: no sentence or test states that a line appended in this start counts as used (p2t301b/review_out_raw_t301b_t.txt :7).
File names are of the session scratchpad and are pinned in docs/runs/TASK-301-acceptance.md.

## Why deferred
Found by the reviews of TASK-301 and ruled by D-10704, D-10710 and D-10711: narrower wording or test strength, no false text and no wrong result in a way a criterion names; rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract that changes src/aieos_bootstrap/recovery.py, startup.py or writer.py or their tests.

## Depends on
TASK-301 accepted (done, D-10711). Related: DEF-0213 (open).

## Search before opening (rule 19 B5c)
Run read-only by the records script make_records_301c.py at the contract commit a7fdd1b30a70bb3c24ca5ef08667305d4af2ca7a over docs/Deferred, ignoring case, with the pattern `adoption may stand|submission rows read|watermark_covers|test_a_start_with_no_store|used pairs|compensates|read_watermark's|duplicate check` (D-10712 (e)). Its hits, by file and line (the script refuses unless they are these seven):
```
docs/Deferred/DEF-0032-task-007-review-findings.md:12
docs/Deferred/DEF-0214-a-fence-line-in-a-commit-message-makes-reconcile-append-a-compensating-submission.md:30
docs/Deferred/DEF-0219-the-agreement-checks-texts-and-tests-in-recovery.md:13
docs/Deferred/DEF-0219-the-agreement-checks-texts-and-tests-in-recovery.md:57
docs/Deferred/DEF-0220-the-submission-rows-texts-and-tests-and-a-row-left-after-a-failed-append.md:11
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:14
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:17
```
Ruling (D-10714): DEF-0032 :12 and DEF-0214 :30 are in items that are not open; DEF-0219 :13 and :57, DEF-0220 :11 and DEF-0230 :14 and :17 are in items that these records close, and their points are the ones TASK-301 built. No open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-17: opened (docs/runs/TASK-301-acceptance.md, D-10710, D-10711, D-10714).
- 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: decision agent (A41, A51), D-10778): partly done: (2), (3), (4) within TASK-303's KNOWN LIMITS (1), (5), (6), (8), (9), (10), (11). Open: (1), the reconcile finding does not name now and recorder; (7), m13 runs only against TASK300WatermarkFiles and the stand-in's length-0 mark still always covers. Status open, 'Blocks v0.1: no' and 'Resume when' unchanged.
- 2026-12-18 (session a8e50aac; TASK-308 accepted as built, D-10867; landed D-10868; decided by: decision agent (A41, A51), D-10867): done. Points (1) and (7), the last two open: the finding of a reconcile that raises in startup.recover now names the recovery time and the recorder among reconcile's inputs (startup.py, src +3 -2), and the stand-in Store of tests/unit/test_startup.py takes a keyword mark that its mark_state returns, with one new test through recover that a mark of a shorter prefix covers and a mark of another log does not (tests +29 -6); mutants mA, mB1 and mB2 (watermark_covers returns True, run against test_startup alone and against test_writer alone) and mC each killed; in the CI run of task/TASK-308 (fetch_out_t308_1.txt, pinned in docs/runs/TASK-308-acceptance.md) unit 4495, integration 302 and property 249 passed with 0 failing, and GOV-003 base tests 5045 run, 1 failed, the one being the rows-finding test whose expected string the change moves, CI of main bb6953af success. The points left, wording and test strength, are DEF-0243.
