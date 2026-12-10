# DEF-0208: The claims of the flow-limit reader that no test pins (TASK-274)

- Status: done
- Opened: 2026-12-10 (decision D-9952, the acceptance of TASK-274; the two reviews of TASK-274's code, D-9951)
- Deferred by: decision agent (A41, A51), D-9952
- Decision group: A
- Blocks v0.1: no (nothing calls the reader; every case below leaves the batch and max_rise values unchanged for any text and blocks nothing, specification 2 section 7)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, and before DEF-0158 is closed, whichever is first. It is not scheduled ahead of the status task: these are docstring claims and change no output.

## What
The reviews of TASK-274 found no change of a value and these departures (the limits are stated in docs/runs/TASK-274-acceptance.md): (d1) flow_limit.py says "stated and pinned" for the str.split on a no-break space and for a no-break-space-led line, and no test pins them with a key; (d2) the module and the test docstring name a shorthand tag that holds a colon, and only the anchor case exists; (d3) the test named for the leading-brace strip cannot fail if the strip is removed; (d4) a line led by a no-break space is called "top-level" against (g2). The exact text of the fix, from the decision D-9952 (part (C) (e)), checked by script against that decision:
- (T1) In TASK274Silent's second test, two subtests that give error: `'&a' + NBSP + 'deferred_flow: 1\n'` (the str.split on a no-break space) and `key() + NBSP + 'other: 1\n'` (a line led by a no-break space, with a key, after the block).
- (T2) In TASK274Silent's first test, the case 'shorthand tag that holds a colon': `'!e!x:y deferred_flow:\n' + tail`, which gives default.
- (T3) In TASK274Gaps' second test, the subtest `'"{deferred_flow": 1\n'`, which gives error (only the leading-brace strip catches it).
- (R1) flow_limit.py :76: "a no-break-space-led top-level line after the block (YAML reads it as a separate key)" becomes "a line led by a no-break space after the block (YAML reads it as a separate top-level key; under (g2) it is not a top-level line)".

If a trial shows that T1 to T3 give another result, the claim is removed instead, and the contract says so.

Method: only T1 to T3 and R1. The denylist and the grammar are not changed. Any new finding of its reviews that changes no number and blocks nothing becomes a stated limit, never a new item. The reader has had five tasks (TASK-269, TASK-270, TASK-272, TASK-274 and this one); anything more is drift.
If this is not done: the first caller of the reader meets docstrings that say "pinned" for cases no test pins, and a test named for the brace strip that does not test it.

## Why deferred
Closing it means a new commit of two docstring lines and four subtests, the trial, the reviews and the pushes of rule 15, and a change of files whose bytes AC6 of the contract of TASK-274 pinned on main (a new contract commit); redoing TASK-274 under a new contract would cost about ten decisions for claims that change no value (D-9952).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-274 (accepted); DEF-0158; DEF-0206 (done); D-9952.

## Log
- 2026-12-10: opened, in the records commit of TASK-274.
- 2026-12-10: done by TASK-276 (D-9978); T1 to T3 and R1 were applied exactly as AC14 states; the points that its reviews found, among them that T1's first case also gives error through the non-ASCII clause and so does not isolate the str.split on a no-break space, are stated limits in docs/runs/TASK-276-acceptance.md, and no new item is opened, by the Method of this item.
