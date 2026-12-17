# DEF-0230: the watermark's tests and texts after TASK-300

- Status: done
- Opened: 2026-12-17 (docs/runs/TASK-300-acceptance.md; the second review pair R1 7, R1 11, R2 Q2 and Q3; the first pair R1 4, R1 10, R1 13 and R2 F3, F6, F7, F8, F11; D-10676 (c); D-10677)
- Deferred by: decision agent (A41, A51), D-10677 and the decision that approves the records commit (D-10680)
- Decision group: A (tests of src/aieos_bootstrap/writer.py and startup.py, their docstrings and messages, and specifications 1 and 2)
- Blocks v0.1: no (test strength, texts and messages; no wrong result is shown, and R1 6 was read as not a wrong move)
- Scheduled in: with DEF-0220's clean-up task under rule 18 B1, within rule 15's limits; (5) by its own change-set of the specifications (docs/** is outside a code task)

## What
- (1) m14 is killed by the test's result assertion (the writer refuses the record), not by its key-set assertion: no mutant shows that assertion to bite (D-10676 (c); f300b/m14_out.txt :117-:124).
- (2) The integration test TASK300WatermarkFiles cuts before[:-1], so the cut log also lacks its final LF and is damaged as well as cut; no end-to-end test cuts at a line boundary.
- (3) No test of a failing CREATE TABLE log_watermark from the three-table form (second pair R2 Q3; first pair R2 F6).
- (4) read_watermark's docstring does not state its ValueError raises (a malformed row, the earlier forms) (first pair R1 13).
- (5) Specification 1 (:107, :118, :152, :153) and specification 2 (:335) still say that the watermark is not built, and spec-01 :118's "set when the store is created" is read by the code as the first start (first pair R1 4; second pair R1 7 and R1 11).
- (6) Step 0's exception finding does not say whether an adoption row was written (second pair R2 Q2).
- (7) The first pair's test gaps: the untested branches of the re-adoption (R2 F3); the no-task append on an earlier form does not assert that the store is unchanged (R2 F7); "adopted before any append of this start" is not checked (R2 F11); the base-style startup stand-in passes step 0 with a length-0 covering mark, and the TASK-300 startup stand-in does not call writer.watermark_covers (R1 10, R2 F8).
Line numbers are at the TASK-300 fix commit 7ed83973dab679786118dfcebcccc22723689f60 (main after the landing).

## Why deferred
Found by the reviews of TASK-300 and ruled by D-10676 and D-10677: test strength, texts and messages, none a wrong result; a fix cycle would add a commit, push 2c, a CI run and two reviews (D-10677). Rule 18 B1 puts a new finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract that changes src/aieos_bootstrap/writer.py or startup.py or their watermark tests, or the sentences of (5), or DEF-0220's clean-up task.

## Depends on
TASK-300 accepted (done, D-10677). Related: DEF-0213 (open; TASK-299 is its C2 (ii)); DEF-0220 (the submission rows' texts and tests).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_300.py before these records were written, line by line, ignoring case, with the pattern `watermark|read_watermark|readopt|set_watermark|log_watermark` (D-10677, D-10680): DEF-0213 :33. The one hit is DEF-0213 :33, the placement line of TASK-296's records, which names design D3 and its watermark; DEF-0213 is the item whose C2 (i) TASK-300 does, and it names none of this item's points (the tests, texts and messages of the watermark). No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10677, D-10680).

## Log
- 2026-12-17: opened (docs/runs/TASK-300-acceptance.md, D-10676, D-10677, D-10680).
- 2026-12-17 (session a8e50aac; TASK-299 accepted as built, D-10691; decided by: decision agent (A41, A51), D-10690 and D-10691): its 'Resume when' fired (TASK-299 changed startup.py); TASK-299 takes none of its points (rule 15: one function). (5) now also covers specification 1 :107 and :112, which still say "not built" for the row clause of step 2 and the release only for an accepted line, both built by TASK-299, and recovery.py's docstring, which cites them (TASK-299 R1 6g, R2 4). Status open, 'Blocks v0.1: no' and 'Resume when' unchanged.
- 2026-12-17 (session a8e50aac; TASK-301 accepted as built, D-10711; landed D-10713; decided by: decision agent (A41, A51), D-10704, D-10710, D-10711 and D-10714): done (c301/points301.txt :17-:23). (1) m14 (c301/mut/m14_unit_test_startup.txt :136-:143); (2) both cuts as subtests (m15, killed again on the fix commit); (3) m16; (4) docstring; (5) S301 (specification 1 revision 9, specification 2 revision 34, F158, F159), on main; (6) m17; (7) m18 to m21, the stand-ins; its stronger cases are DEF-0232 (5) to (7). docs/runs/TASK-301-acceptance.md.
