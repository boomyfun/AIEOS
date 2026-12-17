# DEF-0222: the tests and texts of the historical-engine loader of TASK-291

- Status: done
- Opened: 2026-12-13 (docs/runs/TASK-291-acceptance.md; reviews R1 4 to 10, 12 and 13, R2 F1 to F5 and F9; D-10493, D-10494)
- Deferred by: decision agent (A41, A51), D-10493, D-10494 and the decision that approves the records commit (D-10497)
- Decision group: A (src/aieos_bootstrap/decision_replay.py, src/aieos_bootstrap/engines/__init__.py and their tests, class high)
- Blocks v0.1: no (both reviews found no path that fails open; each point is a missing test or a text)
- Scheduled in: v0.2 or later (concept section 16), or the next task contract that changes these files, whichever comes first

## What
Tests:
- (i) R1 5, R2 F1: in test_the_copy_of_the_value_replays_the_record_when_the_checked_engine_differs, give a present engine that raises, so that the mutant that runs the present engine on the historical path dies in the unit module.
- (ii) R1 6, R2 F2: no unit test of _historical_gate with watch=True; the mutants "if False:" and "False in place of watch" survive.
- (iii) R1 7, R2 F3: fail-closed branches with no test or mutant: the copy missing at HEAD, the refusal of a copy that is not a file, import errors other than RuntimeError, the historical path with checked_ok false, why_tree and the head read, the raise of the compile hash, and the guard "hist is None and"; and the hex edge cases (upper case, 63 and 65 characters).
- (iv) R1 12: no test ties each key of HISTORICAL to its e_<key> function except through PIN.
Texts:
- (v) R1 4: the integration module's docstring says it was "moved out of test_decision_replay_real_record.py by D-10455"; that holds of the drafts only, not of the repository (that module keeps its 7 tests).
- (vi) R2: the citations "TASK-291 AC4 (D4)" in the new integration module (t291f/t291.diff :1208, :1242).
- (vii) R1 13, R2 F9: the usage line of the entry and the module docstring's synopsis (decision_replay.py :10) omit --historical-engine, and the engine-gate paragraph is silent on the historical gate.
- (viii) R1 9, R2 F5: step 3 of the docstring, "(d) one of accepted_engines", is unqualified, while the historical path does not make that check (the AC1 (a) reading in docs/runs/TASK-291-acceptance.md).
- (ix) R1 8, R2 F4: the in-process historical= mapping is trusted, as engine= is, and no docstring says so.
- (x) R1 10: src/aieos_bootstrap/engines/__init__.py runs unwatched when a copy is imported, and LIMITS does not name it (a substitution through it is caught because the watched copy must be seen exactly once).
- Line numbers are at the TASK-291 tip 6a1b1ccb71ecf51e0ea2c5f0065afefc811ac9bb (main after the landing) unless another file is named; the diff lines are lines of t291f/t291.diff, the diff of the code commit against its parent, pinned in docs/runs/TASK-291-acceptance.md.

## Why deferred
Found by the two reviews of TASK-291 after the bytes were pinned and ruled by D-10493 and D-10494: none is a branch that fails open, so none bars the acceptance, and a fix inside TASK-291 would be a fourth push and would make both reviews lapse (rule 15; D-10493 (b) (i)); rule 18 B1 puts a new finding into an item, never into an accepted limit. Under master plan section 6 point (6) (f) it is scheduled "v0.2 or later (concept section 16)": the points are tests and texts of a path that fails closed; this is the recorded why-not of point (2). When taken up, they are grouped into one clean-up task under rule 18 B1.

## Resume when
At the next task contract that changes src/aieos_bootstrap/decision_replay.py, src/aieos_bootstrap/engines/__init__.py, tests/unit/test_decision_replay_historical.py or tests/integration/test_decision_replay_historical_record.py.

## Depends on
TASK-291 accepted (done, D-10494). Related: DEF-0221; DEF-0223; DEF-0137.

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_291.py before these records were written, line by line, ignoring case, with the pattern `direct_imports|signature_form|INPUT_KEYS|readers from head_commit|historical-engine|historical engine|_historical_gate|engines/__init__|no decision record`: DEF-0035 :40, DEF-0097 :12, DEF-0097 :14, DEF-0137 :29, DEF-0137 :35, DEF-0210 :1, DEF-0210 :11, DEF-0210 :13. DEF-0035 :40 and DEF-0210 :1, :11 and :13 name the loader that TASK-291 built (DEF-0210 is closed as done by these records); DEF-0097 :12 and :14 (done) name the helpers as inputs that the readers read, not their use on the historical path; DEF-0137 :29 names the decision records of a file with a form finding, and DEF-0137 :35 says that the step comment's 'With no decision record it passes' holds only with well-formed pins, a point related to DEF-0223 but different from it. None names a condition of DEF-0221, DEF-0222 or DEF-0223, so none goes under rule 19 B5a (a) (D-10497).

## Log
- 2026-12-13: opened (docs/runs/TASK-291-acceptance.md, D-10493, D-10494, D-10497).
- 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: decision agent (A41, A51), D-10777 and D-10778): done: (i), (ii), (iv), (v), (vi), (vii), (viii), (ix), (x) by text or test; (iii) by tests and mutants m04 to m08 and m21 to m23, the compile-hash raise by the existing test_other_bytes_of_the_copy_do_not_run; what remains is test strength (DEF-0238 (6), (7)). docs/runs/TASK-303-acceptance.md.
