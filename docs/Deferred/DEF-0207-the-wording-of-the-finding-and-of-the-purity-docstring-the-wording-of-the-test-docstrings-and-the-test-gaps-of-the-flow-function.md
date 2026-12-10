# DEF-0207: The wording of the finding and of the purity docstring, the wording of the test docstrings and the test gaps of the flow function (TASK-273)

- Status: done
- Opened: 2026-12-10 (decision D-9932, the acceptance of TASK-273; the two reviews of TASK-273's code, D-9931)
- Deferred by: decision agent (A41, A51), D-9932
- Decision group: A
- Blocks v0.1: no (nothing calls the function; every case below leaves the numbers of the flow function unchanged for a log the product writes, and blocks nothing, specification 2 section 7)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/deferred_flow.py or tests/unit/test_deferred_flow.py, and before any command or status line prints the flow line, and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-273 found no change of a number and these departures (the limits are stated in docs/runs/TASK-273-acceptance.md): (d1) AC2 is not met in the module docstring (it never says "a limit of specification 2 section 6.2"); (d2) one sentence of the writer finding is false ("the product does not forbid it") and two clauses are inexact (claude_code.judge returns a record and does not write one; the record_id of execute comes from the check it is given, whose default derives it; some derived ids extend an event_id that the caller gives); (d3) the purity docstring claims more than the list covers; (d4) three test docstrings give a wrong reason or a wrong batch. The exact text of the fix, copied by script from the decision D-9932 (part (C) (d)):
- (R1) In the module docstring, the sentence "A writer of the log can repeat … so the case is a stated limit." becomes: "Specification 2 section 6.2 says that a record_id is unique, and some writers refuse a repeat, but the record checker and the log do not check it (records.py :85), so a writer of the log can repeat the record_id of a closing's evidence: the case is a limit of specification 2 section 6.2."
- (R2) In the same docstring: "claude_code.judge" becomes "claude_code.judge (which returns the record for its caller to write)"; "(the record_id of the Resume Check's record)" becomes "(the record_id of the record that its check returns; the default check derives it)"; and "derived from their inputs" gains "(some from an event_id that their caller gives)".
- (R3) TASK-271 test 1: "(the second record repeats the record_id of the evidence)" becomes "(the closing and the drop share the record_id deferred-<item>-ended, which the recorder writes once for one item)".
- (R4) TASK273 test 1: "The log is one that the recorder never writes (the second record repeats the evidence's record_id)." becomes "The second proof is a record that a writer of the log other than the deferred recorder can add: specification 2 section 6.2 says a record_id is unique, and nothing checks it."
- (R5) Test (4): "(for the first batch, as here, none did)" becomes "(at T1, the previous boundary, no item had read as dropped)".
- (R6) The purity docstring: "it names what opens … changes an attribute" becomes "it names only the names of this list; a name or attribute not in it (for example a frame, code or class attribute, object.__setattr__, read_text or a clock function not listed) is not seen".
- (T1) One test: a violation.detected event after T1 that repeats the evidence record_id gives open and rise 1.
- (T2) One test: a refused record.added after T1 that repeats it turns closed into open.

Method (decided at D-9932): this item closes in ONE task. It fixes only R1 to R6 and T1 to T2; the denylist is not widened again; any new finding of its reviews that changes no number and blocks nothing becomes a stated limit, not a new item. The function has had three wording tasks (TASK-268, TASK-271, TASK-273); without that method it is a chase with no end.
If this is not done: the first caller of the function meets a docstring that says the product does not forbid a repeated record_id although the specification says it is unique, a purity test that overstates, and test docstrings that name a wrong reason.

## Why deferred
Closing it means a new commit of docstrings and two tests, the trial, the reviews and the pushes of rule 15, and a change of files whose bytes AC5 of the contract of TASK-273 pinned on main (a new contract commit); redoing TASK-273 under a new contract would cost about ten decisions for defects that change no number (D-9932).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/deferred_flow.py or tests/unit/test_deferred_flow.py, or before any command or status line prints the flow line, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-273 (accepted); DEF-0158; DEF-0205 (done); D-9932.

## Log
- 2026-12-10: opened, in the records commit of TASK-273.
- 2026-12-10: done by TASK-275 (D-9961); R1 to R6 and T1 to T2 were applied word for word; the points that its reviews found are stated limits (g) to (q) in docs/runs/TASK-275-acceptance.md, and no new item is opened, by the Method of this item.
