# DEF-0220: the submission row's texts and tests: a row left after a failed append, the docstrings, test gaps and branches no mutant covers, and stale specification sentences

- Status: done
- Opened: 2026-12-13 (docs/runs/TASK-290-acceptance.md; reviews R1 F1 and F2 and R2 Gaps 1 and 2, Q2 and Q4; D-10433, D-10435)
- Deferred by: decision agent (A41, A51), D-10435 and the decision that approves the records commit (D-10439)
- Decision group: A (src/aieos_bootstrap/submit.py, recovery.py, startup.py and writer.py, their tests, and specifications 1 and 2, class high)
- Blocks v0.1: no (every gap concerns a commit that the lease holder really made and whose row the core recorded, and none lets a typed fence line be compensated)
- Scheduled in: v0.2 or later (concept section 16)

## What
- (i) R1 F1: a row is left after an append that raises or is refused (submit.py :202-226 at the base of TASK-290): submit reports refused, while a later start under that counting lease compensates the commit, which its holder really made. To decide: whether the row is kept, removed, or the behaviour only documented.
- (ii) R1 F2: the docstring of writer.record_submission overstates what the writer alone enforces: it does not check the commit's trailer.
- (iii) R2 Gap 1: no test pins that the lease is checked before the row.
- (iv) R2 Gap 2: the test of a failing second CREATE does not show the order.
- (v) No mutant covers startup.py, the row-form checks of recovery._check_arguments, the gate that the append is writer.append_event, or writer.held_submissions; the moved TASK290RealStoreFiles tests never ran against a mutant in their final file.
- (vi) The module docstring of recovery.py does not state that a commit captured before its row is recorded is no longer compensated and may become an unfenced-write observation (specification 1 section 10 point 6 states it; R2 Q2), a reading of the specification and not of the concept.
- (vii) The message at startup.py :167 names the wrong input when the rows are out of form.
- (viii) The wording of writer.py's docstrings: "every other function" (t290f/t290.diff :258-259), stale text at writer.py :40-42, and the names-only check at :44-45, which now also covers the submissions table (no UNIQUE check).
- (ix) The specifications' sentences that say the submission row or the migration is not built, stale after the landing (the contract's OUT OF SCOPE line): spec-01-state-and-event-model.md :114 and :147, spec-02-aieos-file-format.md :44 and :334.
- (x) R2's open check: whether the default row in tests/unit/test_startup.py (t290f/t290.diff :1001-1002, :1014) silently changes an older test's expected outcome.
- Line numbers are at the TASK-290 task commit c429016f040190a2b7698a312c2f076793022b7b (main after the landing) unless another commit or file is named; the diff lines are lines of t290f/t290.diff, the diff of that commit against its parent, pinned in docs/runs/TASK-290-acceptance.md.

## Why deferred
Found by the two reviews of TASK-290 after the bytes were pinned (AC3 to AC6) and ruled by D-10433 and D-10435: none is DEF-0214 surviving and none is a branch that fails open, so none bars the acceptance; rule 18 B1 puts a new finding into an item, never into an accepted limit. Under master plan section 6 point (6) (f) it is scheduled "v0.2 or later (concept section 16)": (i) is a difference between what submit reports and what recovery records for a commit its holder really made, the same compensation the base gave for a crash between the commit and the append, and the others are texts and tests; this is the recorded why-not of point (2). When taken up, the texts and tests are grouped into one clean-up task under rule 18 B1, and (i) needs its own decision on the behaviour.

## Resume when
At the next task contract that changes src/aieos_bootstrap/submit.py, recovery.py, startup.py or the submission functions of writer.py or their tests, or the specification sentences of (ix).

## Depends on
TASK-290 accepted (done, D-10435).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_290.py before these records were written, line by line, ignoring case, with the pattern `record_submission|held_submissions|submission row|submissions table|lease before|failed append|failing list|measured list|cut -c|cut short`: no match (the worker's own search for D-10439 with the first eight terms: no match). With the pattern `submissions`: DEF-0213 :12, DEF-0213 :29, DEF-0219 :11; each match is the name recovery._submissions or startup._submissions, DEF-0213's conditions (the trust in the log and the release by any logged line), not a condition of this item, so none goes under rule 19 B5a (a) (D-10439).

## Log
- 2026-12-13: opened (docs/runs/TASK-290-acceptance.md, D-10435, D-10439).
- 2026-12-17 (session a8e50aac; TASK-301 accepted as built, D-10711; landed D-10713; decided by: decision agent (A41, A51), D-10704, D-10710, D-10711 and D-10714): done (c301/points301.txt :7-:15 and c301/points301b.txt :2). (i) docstrings of submit.py and recovery.py (the row is kept, D-10695 K2); (ii) docstring; (iii) m4; (iv) m5; (v) m6 to m12; (vi) docstring; (vii) m13; (viii) docstrings; (ix) spec-01 :117 and :151, spec-02 :44 and :334; (x) no older test's expected result changed (c301/x_diff.txt). docs/runs/TASK-301-acceptance.md.
