# DEF-0216: two docstrings of evaluation.py misstate the walk-end check, and the docstrings of its tests are incomplete

- Status: done
- Opened: 2026-12-12 (docs/runs/TASK-287-acceptance.md; reviews R1 2, 3, 13 and 17 and R2 F4, F11, F13 and F14; D-10313, D-10315)
- Deferred by: decision agent (A41, A51), D-10315 and the decision that approves the records commit
- Decision group: A (a change of src/aieos_bootstrap/evaluation.py and of two tests)
- Blocks v0.1: yes (as D-10313 set: the docstrings of a control misstate its coverage; closed by the closing step of DEF-0215)
- Scheduled in: the next task contract after TASK-287, with DEF-0215; closed by the next task

## What
- Two docstrings of src/aieos_bootstrap/evaluation.py misstate the walk-end check: the module limit says the CI's G0 judges such commits as main's, but G0 refuses a trailer-less commit outside main and does not judge commits already on origin/main; the docstring of _check_walk_end says each commit it reads is a trailer-less one that the walk skipped, which is true only of the ended commit.
- With them: the docstrings of tests/integration/test_evaluation_repo.py lines 1-3 and 63-65 (R2 F14), the fixture docstrings at diff :245-247 and :316 (R1 13) and the docstring of test_a_base_line_out_of_form_is_refused (R2 F4).
- Also: "that commit" in the module limit (diff :13) can be read as the ended or the evaluated commit (R1 17); the module Limits text does not name the write_set refusal or the non-UTF-8 handling (R2 F13). The diff lines are lines of the diff of the TASK-287 task commit against its parent.

## Why deferred
Found by the reviews of TASK-287; the bytes are pinned by AC4 and the false statements change no result.

## Resume when
At the next task contract.

## Depends on
TASK-287 accepted (done, D-10315).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (G0 judges|trailer-less one|judges such commits; case-insensitive; count mode), before the items of the records commit were written, printed in grep's path:count form, unedited:
```
(no file matched)
```

## Log
- 2026-12-12: opened (docs/runs/TASK-287-acceptance.md, D-10315).
- 2026-12-12 (session a8e50aac; TASK-288 accepted, D-10362; landed D-10365): closed as done. Each docstring it names is corrected in TASK-288's task commit: the module limit and the docstring of _check_walk_end in evaluation.py, the module docstring of test_evaluation_repo.py and that of test_the_evaluation_of_task_026 (the walk-end check reads the ended commit and the contract commit below it: test_evaluation_repo.py :24-25, :92-95 at the task commit), and the unit docstrings it names (TASK-288 R2 Q3). Statements still incomplete after the change are in DEF-0218.
