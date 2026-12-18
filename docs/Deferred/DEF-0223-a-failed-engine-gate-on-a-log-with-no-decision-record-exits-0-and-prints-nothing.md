# DEF-0223: a failed engine gate, present or historical, on a log with no decision record exits 0 and prints nothing

- Status: done
- Opened: 2026-12-13 (docs/runs/TASK-291-acceptance.md; review R1 11; D-10493, D-10494)
- Deferred by: decision agent (A41, A51), D-10493, D-10494 and the decision that approves the records commit (D-10497)
- Decision group: A (src/aieos_bootstrap/decision_replay.py and its tests, class high; a change of the INV-010 step of .github/workflows/aieos-checks.yml is its own decision under DM A66)
- Blocks v0.1: no (no record passes that would fail: with no decision record nothing is replayed; only the gate's finding is missing from the output)
- Scheduled in: v0.2 or later (concept section 16), or the next task contract that changes the entry of decision_replay.py, whichever comes first

## What
In the entry of src/aieos_bootstrap/decision_replay.py (_main), a finding of the present engine's gate or of the historical gate (_historical_gate) is printed only with each decision record that it fails. With a log that holds no decision record, an engine or a copy that fails its gate gives exit 0 and no line (R1 11). The present engine's gate behaved the same before TASK-291, so this is not new, but it now applies to the historical gate too, and the docstring's "fail closed" does not say so. It is a behaviour point, not wording, so it is its own item and not part of DEF-0222 (D-10493).
Related but different: DEF-0137's revision-31 point 3 (DEF-0137 :35), that the step comment's "With no decision record it passes" holds only with well-formed pins.

## Why deferred
Found by R1 after the bytes were pinned and ruled by D-10493 and D-10494: it lets no record pass that would fail, and a fix inside TASK-291 would be a fourth push and would make both reviews lapse; rule 18 B1 puts a new finding into an item, never into an accepted limit. Under master plan section 6 point (6) (f) it is scheduled "v0.2 or later (concept section 16)"; this is the recorded why-not of point (2).

## Resume when
At the next task contract that changes the entry (_main) of src/aieos_bootstrap/decision_replay.py or the INV-010 step of .github/workflows/aieos-checks.yml.

## Depends on
TASK-291 accepted (done, D-10494). Related: DEF-0137 (:35); DEF-0222.

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_291.py before these records were written, line by line, ignoring case, with the pattern `direct_imports|signature_form|INPUT_KEYS|readers from head_commit|historical-engine|historical engine|_historical_gate|engines/__init__|no decision record`: DEF-0035 :40, DEF-0097 :12, DEF-0097 :14, DEF-0137 :29, DEF-0137 :35, DEF-0210 :1, DEF-0210 :11, DEF-0210 :13. DEF-0035 :40 and DEF-0210 :1, :11 and :13 name the loader that TASK-291 built (DEF-0210 is closed as done by these records); DEF-0097 :12 and :14 (done) name the helpers as inputs that the readers read, not their use on the historical path; DEF-0137 :29 names the decision records of a file with a form finding, and DEF-0137 :35 says that the step comment's 'With no decision record it passes' holds only with well-formed pins, a point related to DEF-0223 but different from it. None names a condition of DEF-0221, DEF-0222 or DEF-0223, so none goes under rule 19 B5a (a) (D-10497).

## Log
- 2026-12-13: opened (docs/runs/TASK-291-acceptance.md, D-10493, D-10494, D-10497).
- 2026-12-18 (session a8e50aac; TASK-306 accepted as built, D-10832; landed D-10833; decided by: decision agent (A41, A51), D-10832): done. When the engine gate or the historical gate fails and no decision record is counted, the entry now prints "FAIL: " and the finding and exits 1; the block, one docstring sentence, one LIMITS entry and two tests, test_a_failed_engine_gate_with_no_decision_record_fails and test_a_failed_historical_gate_with_no_decision_record_fails (src +6, tests +20); CI of main 861a3081 success, INV-010 21 records, 19 passed, 0 failed, 2 not replayed (docs/runs/TASK-306-acceptance.md). The points left are DEF-0241.
