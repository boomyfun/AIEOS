# DEF-0205: The closed-to-open reversal, the held list built without the checker, the denylist and the wording of the flow function (TASK-271)

- Status: done
- Opened: 2026-12-10 (decision D-9898, the acceptance of TASK-271; the two reviews of TASK-271's code, D-9897)
- Deferred by: decision agent (A41, A51), D-9898
- Decision group: A
- Blocks v0.1: no (nothing calls the function; every case below changes only a number of the advisory flow line, and nothing is blocked, specification 7 section 3)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/deferred_flow.py, tests/unit/test_deferred_flow.py or src/aieos_bootstrap/deferred_items.py, and before any command or status line prints the flow line (TASK-272 at the earliest), and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-271 (the tests and the wording of the flow function deferred_flow.flow) found no departure of the code from the contract and these gaps; none blocks anything today (the limits are stated in docs/runs/TASK-271-acceptance.md):
- limit (f): the prefix rule also turns an item from closed to OPEN with no drop: log(opening, proof, closing, T1, proof, T2) with batch 1 gives a rise of 1 in the second batch; add a test and decide whether specification 7's wording of the rule should name this case (that needs a decided revision of specification 7);
- limit (g): the evidence's held list of the item reader (deferred_items.py :46-51) is built from every event of the four record payload types whose payload has a str record_id, without the record checker; check whether the product writes violation.detected, decision.acceptance or decision.execution payloads with a record_id, and decide whether held should count only events that pass the checker (a question of specification 2 section 6.2);
- limit (i): the purity denylist does not see setattr, delattr, hasattr, dir, locals, exit, quit, help, __dict__, __class__, __globals__, __subclasses__, assignments into the imported module, calls through returned objects and code run at import; extend the list or turn it into a whitelist of names, and fix its docstring (the console names print, input and breakpoint, "the item records" meaning the module records, the import check being an exact whitelist, the list living in the code);
- the wording items (note N2 of the acceptance record): deferred_flow.py line 4 leaves out the line of `aieos approve`; the docstrings of the tests (1) and (2) do not say that their logs are logs the recorder never writes; the docstring of test (4) is loose for the first batch; the docstring of test (3) names "TASK-268 limit (c)" without the record;
- a test, if wanted, that the module's AST without its docstring equals the reviewed form (the AST script of TASK-271 read the draft and the committed blob was compared by cmp at the acceptance).
If this is not done: a later command that prints the flow line meets a closed-to-open case that no test pins, an evidence that a refused record can break, and a purity test with named blind spots.

## Why deferred
Closing it means a new commit of tests, wording and perhaps the item reader, a repeat of the trial, the reviews and the pushes of rule 15, a change of the files whose bytes AC5 of the contract of TASK-271 pinned on main (a new contract commit), and for (f) and (g) possibly a decided revision of specification 7 or 2. No finding changes a value that anything uses or blocks anything today (D-9897, D-9898).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/deferred_flow.py, tests/unit/test_deferred_flow.py or src/aieos_bootstrap/deferred_items.py, or before any command or status line prints the flow line, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-271 (accepted); DEF-0158; DEF-0202 (done); DEF-0204 (the reader of the key, due before the same event); D-9897; D-9898.

## Log
- 2026-12-10: opened, in the records commit of TASK-271.
- 2026-12-10: done by TASK-273 (D-9932); limits (g) and (i) are stated limits; the departures and the points its reviews found moved to DEF-0207.
