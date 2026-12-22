# DEF-0225: the texts and tests of the budget forms of the Resume Check (TASK-294)

- Status: done
- Opened: 2026-12-14 (docs/runs/TASK-294-acceptance.md; review findings F1 (its docstring part), F2, F3, F4 (a), F8 and F10, and R2's unnamed key; D-10541, D-10542)
- Deferred by: decision agent (A41, A51), D-10542 and the decision that approves the records commit (D-10549)
- Decision group: A (src/aieos_bootstrap/resume_check.py, src/aieos_bootstrap/resume_log_inputs.py and tests/unit/test_resume_check.py, class high; a change of resume_check.py needs a new pin, a historical copy and its own A66 decision)
- Blocks v0.1: no (each point is a text or a test; every branch of the budget parse fails closed)
- Scheduled in: the next task that changes src/aieos_bootstrap/resume_check.py; point (iv) may be taken alone earlier

## What
Texts:
- (i) F1, the docstring: src/aieos_bootstrap/resume_check.py :11-14 says that a limit "not in the form of specification 2 section 5.1" gives error, while _amount still reads 'd', a unit-less int and leading zeros for tokens, wall_time and human_attention (design D1, docs/tasks/TASK-294.yaml :5). The readings themselves are in DEF-0100's Log line of 2026-12-14.
- (ii) F2: the sentence "A form that cannot be parsed is an error (reading), never uncovered" (:21-22) and the docstring of the test class R11BudgetForms do not except an unreported use, which is not parsed, or the use of a name that the contract does not list, which is ignored.
- (iii) F3: the retries text reading (D2) has no "(reading)" mark of its own (:19-22).
- (iv) F4 (a): src/aieos_bootstrap/resume_log_inputs.py :41-43 says that the retries limit is a str that check 8 does not parse, so that check 8 is inert for every budget of the self-build; since TASK-294 check 8 parses it.
- (v) R2: the error for a budget name other than the four does not name the key.
Tests:
- (vi) F8: the retries uses True, -1 and 2.5 and the limits '', True, 1.0, -1 and None are refused by the base's shape checks, so those subtests do not test D2 or D3; no test covers an int-form wall_time or human_attention; no test checks an error's text; raw values are checked for retries only.
- (vii) F10: an integer text longer than CPython's int-conversion limit gives "an input could not be read: ValueError", not the prefix "an input is missing or malformed: " of AC1 (a); it is still an error.
Line numbers are at the TASK-294 tip 86b97ef5c0105b348464f41058d76cbc505a93f9 (main after the landing).

## Why deferred
Found by the two reviews of TASK-294 after the bytes were pinned, and ruled by D-10541 and D-10542: none is a branch that fails open; a fix now would change resume_check.py again, with a new pin, a historical copy, an A66 change and two new reviews, for texts and test strength. Rule 18 B1 puts a new finding into an item, never into an accepted limit.

## Resume when
At the next task contract that changes src/aieos_bootstrap/resume_check.py or tests/unit/test_resume_check.py; (iv) at the next task that changes src/aieos_bootstrap/resume_log_inputs.py, or alone (D-10541).

## Depends on
TASK-294 accepted (done, D-10542). Related: DEF-0100 (F1's readings and the reading of D3, for specifications 2 and 3); DEF-0226 (the same forms at contract approval); DEF-0035 (R2 e).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_294.py before these records were written, line by line, ignoring case, with the pattern `_parsed|_BUDGET_NAMES|_RETRIES_TEXT|check 8 is inert|cannot be parsed|int-conversion|budget form`: DEF-0100 :8, DEF-0100 :20, DEF-0100 :33, DEF-0100 :57, DEF-0100 :58. Every line is in DEF-0100 (open): :8 is its 'Blocks v0.1' line, which these records change, :20 and :33 are its retries and check 8 points, and :57 and :58 are its Log entries of 2026-11-06 and 2026-12-12; they name the behaviour that TASK-294 fixed, which these records mark done in DEF-0100, not the texts and tests of the fix. No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10549).

## Log
- 2026-12-14: opened (docs/runs/TASK-294-acceptance.md, D-10541, D-10542, D-10549).
- 2026-12-18 (session a8e50aac; TASK-309 accepted as built, D-10890; decided by: decision agent (A41, A51), D-10890): not done. The Resume-when of point (iv) (the next task that changes src/aieos_bootstrap/resume_log_inputs.py) was met by TASK-309's write set, and the point was not taken: the contract does not name it, and rule 15 allows one function per task. Status, Blocks and Resume-when are unchanged.
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; decided by: decision agent (A41, A51), D-10990): point (iv) is done: the limit of src/aieos_bootstrap/resume_log_inputs.py on the retries budget is worded from check 8 of resume_check.py (now :45-:47: check 8 parses the retries limit and compares only the retries use with it; the three unreported budgets are listed as uncovered). Points (i) to (iii) and (v) to (vii) stay open; they need a change of resume_check.py or its tests. Status, Blocks and Resume-when are unchanged.
- 2026-12-21 (session a8e50aac; TASK-320 accepted with named limits, D-11177; landed D-11178; docs/runs/TASK-320-acceptance.md; decided by: decision agent (A41, A51), D-11176 (5), D-11177 and D-11180): not closed. Points (ii), (iii), (v), (vi) and (vii) are done by TASK-320, each as the acceptance shows (resume_check.py :22-:28, :282 and :318-:319 at the landed tip, the tests of R11BudgetForms, and the mutants M7, M8a and M8b; D-11177 (3)); (iv) was done by TASK-313. Point (i) is done except the leading-zero clause. resume_check.py :12-:14 at the landed tip names two ways the parse is wider than specification 2 section 5.1 (a unit-less int; the unit d for wall_time and human_attention), but not the leading zeros that _amount reads for tokens, wall_time and human_attention: '05k' is read as 5000 and '01h' as 3600, while a retries text '01' is refused. Both reviews of round 2 found this (U1, D-11176 (4)). It was not fixed, since a fix would change the engine's hash again for one clause of text (D-11176 (5)). Status, Blocks and Resume-when are unchanged: the clause is taken by the next task that changes src/aieos_bootstrap/resume_check.py.
- 2026-12-22 (session a8e50aac; TASK-326 accepted, D-11302; landed D-11303; docs/runs/TASK-326-acceptance.md; decided by: decision agent (A41, A51), D-11302 and D-11304): done. The clause left of point (i), the leading zeros that _amount reads for tokens, wall_time and human_attention, is named in the docstring of src/aieos_bootstrap/resume_check.py. Points (ii), (iii) and (v) to (vii) were done by TASK-320 and point (iv) by TASK-313. Main's CI at the landed commit succeeded.
