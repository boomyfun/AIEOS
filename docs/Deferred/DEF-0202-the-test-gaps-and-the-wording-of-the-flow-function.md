# DEF-0202: The test gaps and the wording of the flow function (TASK-268)

- Status: done
- Opened: 2026-12-10 (decision D-9866, the acceptance of TASK-268; the two reviews of TASK-268's code, D-9864 and D-9865)
- Deferred by: decision agent (A41, A51), D-9866
- Decision group: A
- Blocks v0.1: no (nothing calls the function and the flow line is advisory; the two reviews and the decision agent's own reading found no behaviour defect: a rise of 0 or less never exceeds)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/deferred_flow.py or tests/unit/test_deferred_flow.py, and before any command or status line prints the flow line (TASK-270), and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-268 (the pure function deferred_flow.flow) found these gaps; each is a test or a wording and none changes a behaviour:
- no test of the reversal of the prefix rule (limit (j) of the acceptance): an item closed at the previous boundary that reads as dropped at the next one, when a second record with the closing's record_id makes the evidence stop holding; the code over-counts it as a rise of 1; decide whether to keep the set rule as it is or to read the records, and test it;
- no test of the case review t gave (limit (k)): a closing with its evidence inside the batch, then a drop that the item reader refuses; the answer is 0; the specification's wording "a dropped record ended" is to be aligned by a decided revision of specification 7 that changes its "not built" marks, stating the set rule and the reversal in its place;
- no test of a negative rise: an implementation that clamps the rise to 0 or compares its absolute value passes every test (limit (c) of AC9 is untested);
- no test of an item opened and dropped inside one batch (it adds 1, as specification 7 line 58 says);
- max_rise False is missing from the list of bad values of TASK268Arguments;
- the purity test of TASK268Purity is a name denylist: add getattr, globals, __builtins__, compile, input, breakpoint, vars and access through deferred_items.records;
- the fixtures closing() and drop() give one item the same record_id (deferred-<item>-ended), which the recorder would refuse; give the drop its own id;
- docstrings: the module docstring (src/aieos_bootstrap/deferred_flow.py lines 6-7) leaves out the non-empty str task_id and the event_id de-duplication; the test docstring of the case x7 (tests/unit/test_deferred_flow.py lines 87-89) misdescribes it; deferred_flow.py lines 10-12 state the set rule, not the specification's wording.
If this is not done: a later change of the function could break its invariants without a test failing, and the flow line (TASK-270) could print on a rule that the specification words differently.

## Why deferred
Closing it means a new commit of tests and wording, and a repeat of the trial, the reviews and the pushes of rule 15 for a function that nothing calls yet. No finding breaks a promise of the contract (D-9864, D-9865).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/deferred_flow.py or tests/unit/test_deferred_flow.py, or before any command or status line prints the flow line, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-268 (accepted); DEF-0158; D-9864; D-9865.

## Log
- 2026-12-10: opened, in the records commit of TASK-268.
- 2026-12-10: done in TASK-271 (task commit 05c7959451dd1851e806c41197835893f19a8492, accepted at D-9898, docs/runs/TASK-271-acceptance.md): the four tests of the reversal, the refused drop, the negative rise and the item opened and dropped in one batch, False in the bad values, the wider purity denylist and the docstrings are built; point (7) (an own record_id for the drop fixture) is answered "no change" because the shared id is the form that the record rule requires; the first point (the set rule or the records) was decided by specification 7 revision 28; the gaps found by the reviews of TASK-271 are in DEF-0205.
