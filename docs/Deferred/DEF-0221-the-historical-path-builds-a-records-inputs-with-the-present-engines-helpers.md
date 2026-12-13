# DEF-0221: the historical path builds a record's inputs with the present engine's helpers, and the A4 work list of the historical-engine loader

- Status: open
- Opened: 2026-12-13 (docs/runs/TASK-291-acceptance.md; review R2 F7 and F8, R1 14; D-10493, D-10494)
- Deferred by: decision agent (A41, A51), D-10493, D-10494 and the decision that approves the records commit (D-10497)
- Decision group: A (src/aieos_bootstrap/resume_inputs.py, resume_log_inputs.py and decision_replay.py and their tests, class high; a change of .github/workflows/aieos-checks.yml is its own decision under DM A66)
- Blocks v0.1: no (as DEF-0210's own line: no planned v0.1 item is known to need a change of the helpers below, and a historical record that differs fails closed)
- Scheduled in: before any change of src/aieos_bootstrap/resume_check.py that changes matches, direct_imports, signature_form, meet or INPUT_KEYS, and at the A4 task of DEF-0100 for its work list

## What
- (i) R2 F7: on the historical path of src/aieos_bootstrap/decision_replay.py (TASK-291), only the engine is the record's own; the inputs are still built by the checked tree's readers, which call the present engine's helpers: resume_check.signature_form, resume_check.matches and resume_check.direct_imports (src/aieos_bootstrap/resume_inputs.py :243, :266, :270) and resume_check.INPUT_KEYS (src/aieos_bootstrap/resume_log_inputs.py :232). A change of those helpers (DEF-0035 R2 b and R2 c change meet and matches) can change a historical record's inputs, so such a record fails, closed, even with its copy given. The simulated A4 of TASK-291's trial (AC7) changes one comment line, so it cannot show this. The sentence "only the engine is tied to head_commit by its hash" (decision_replay.py :120) is partly untrue on the historical path.
- (ii) R2 F8, A4's work: tests/integration/test_decision_replay_real_record.py never gives --historical-engine or historical=, so after the A4 pin change its assertions still fail even with PIN updated (test_the_engine_file_that_runs_is_the_pinned_one and the entry test), and its new module docstring dropped the warning that its assertions fail after a pin change.
- (iii) R1 14, A4's work: the comment of the job value AIEOS_HISTORICAL_RESUME_CHECKS in .github/workflows/aieos-checks.yml says that its first value is the job's AIEOS_PINNED_RESUME_CHECK, so that every push checks the copy of the pinned version; nothing checks that the two literals are equal, and the comment becomes false at A4, when the pin changes and the historical value stays.
- Line numbers are at the TASK-291 tip 6a1b1ccb71ecf51e0ea2c5f0065afefc811ac9bb (main after the landing).

## Why deferred
Found by the reviews of TASK-291 after the bytes were pinned, and ruled by D-10493 and D-10494: none is a path that fails open (a record that differs fails closed), and a fix of (i) needs resume_inputs.py and resume_log_inputs.py, which TASK-291's contract forbids; rule 18 B1 puts a new finding into an item, never into an accepted limit. (ii) and (iii) are A4's own work.

## Resume when
Before any change of src/aieos_bootstrap/resume_check.py that changes matches, direct_imports, signature_form, meet or INPUT_KEYS, and at the A4 task for its work list ((ii) and (iii)).

## Depends on
TASK-291 accepted (done, D-10494). Related: DEF-0035 (R2 b and R2 c need this item first); DEF-0100 (A4 carries (ii) and (iii)); DEF-0210 (closed as done by TASK-291).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_291.py before these records were written, line by line, ignoring case, with the pattern `direct_imports|signature_form|INPUT_KEYS|readers from head_commit|historical-engine|historical engine|_historical_gate|engines/__init__|no decision record`: DEF-0035 :40, DEF-0097 :12, DEF-0097 :14, DEF-0137 :29, DEF-0137 :35, DEF-0210 :1, DEF-0210 :11, DEF-0210 :13. DEF-0035 :40 and DEF-0210 :1, :11 and :13 name the loader that TASK-291 built (DEF-0210 is closed as done by these records); DEF-0097 :12 and :14 (done) name the helpers as inputs that the readers read, not their use on the historical path; DEF-0137 :29 names the decision records of a file with a form finding, and DEF-0137 :35 says that the step comment's 'With no decision record it passes' holds only with well-formed pins, a point related to DEF-0223 but different from it. None names a condition of DEF-0221, DEF-0222 or DEF-0223, so none goes under rule 19 B5a (a) (D-10497).

## Log
- 2026-12-13: opened (docs/runs/TASK-291-acceptance.md, D-10493, D-10494, D-10497).
- 2026-12-14 (session a8e50aac; TASK-294 accepted as built, D-10542; landed D-10546, main at the tip 86b97ef5c0105b348464f41058d76cbc505a93f9; decided by: decision agent (A41, A51), D-10542, D-10549): (ii) is done by TASK-294: tests/integration/test_decision_replay_real_record.py replays the record of line 13 through the copy of the engine that wrote it, given as historical= and, to the entry, as --historical-engine, and its module docstring again warns that a pin change needs that copy (:10-13, :24, :57-59); the CI's integration step passed, and the INV-010 replay gave 21 decision records, 19 replayed and passed, 0 failed, 2 on the violation path. (iii) is done: the comment of AIEOS_HISTORICAL_RESUME_CHECKS (.github/workflows/aieos-checks.yml :342-345) now says that the value is the version that AIEOS_PINNED_RESUME_CHECK replaced, not the pinned one. (i) stays open: TASK-294 changed no helper that the readers call (design D6; AC1 (d)), so this item's first condition is unchanged. Status open.
