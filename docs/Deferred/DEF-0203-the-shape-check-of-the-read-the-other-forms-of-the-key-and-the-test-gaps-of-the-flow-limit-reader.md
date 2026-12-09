# DEF-0203: The shape check of the read, the other forms of the key and the test gaps of the flow-limit reader (TASK-269)

- Status: done
- Opened: 2026-12-10 (decision D-9877, the acceptance of TASK-269; the two reviews of TASK-269's code, D-9875 and D-9876)
- Deferred by: decision agent (A41, A51), D-9877
- Decision group: A
- Blocks v0.1: no (nothing calls the reader; every case below gives the defaults 5 and 0 and blocks nothing, specification 2 section 7)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, and before any caller passes a base to read_flow_limit or any command prints its finding (TASK-270), and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-269 (the reader of the key deferred_flow: flow_limit.parse_flow_limit and flow_limit.read_flow_limit) found one departure from the contract and several gaps; none blocks anything today:
- departure (d1) from AC4: an answer of read_policy_text that is "present" with a text that is missing or not a str, or whose key set is not exactly result, text and findings, gives error and the out-of-form finding (flow_limit.py :148-151); AC4's words say refused with "read: result shape" and no out-of-form finding. The fix: a present answer needs a str text and exactly the three keys, else refused with "read: result shape"; a test case for each (a missing text, a non-str text, an extra key). The real read cannot give such an answer (claude_code_shell_allow.py :395), so the code departs from the contract's words on no path in use today;
- limit (g): other YAML forms of the key (`deferred_flow :`, a quoted key, an indented key) read as absent, with no finding, and a tab-led line after the block is ignored when the parser is called directly; decide the reading (specification 2 line 232 says a key not in the form gives one finding; a direction: a line whose strip, without quotes and the spaces before the colon, is the key gives the finding), state it in the module's limits and test it;
- limit (i): a block line made only of Unicode whitespace is skipped by g1 where g5 says a tab or a CR gives error; decide which rule wins and test it;
- limit (j): the module docstring (lines 12-13) says refused passes the read's findings; the code keeps only str findings, falls back to "read: refused" for none and adds "read: result shape" and "entry: <type name>"; fix the words and test the fallback and a non-str finding;
- limit (k): the purity test is a denylist; add a check that nothing keeps state (no global, no nonlocal, no module-level mutation), extend the forbidden attributes (getcwd, listdir, read_bytes, check_output), and make the grammar check survive python -OO (the docstring is None there);
- limit (l): the docstring of the test of the other shapes omits cases (non-ASCII, one space, four spaces, repeated key) and does not say that the prefixed key gives default; fix it;
- a note for TASK-270: on the read path a CR, a tab or another control character anywhere in the policy file, a CRLF project.yaml included, is refused by read_policy_text before the grammar ("bytes: control character"), so the defaults are used and the one finding printed beside the flow line should make that understandable.
If this is not done: a later caller of read_flow_limit meets a departure from AC4's own words, and a key written in another YAML form is silently ignored.

## Why deferred
Closing it means a new commit of code, tests and wording, and a repeat of the trial, the reviews and the pushes of rule 15, and a change of the files whose bytes AC6 of the contract pins on main (a new contract commit). No finding changes a value or blocks anything today (D-9875, D-9876).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, or before any caller passes a base to read_flow_limit or any command prints its finding, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-269 (accepted); DEF-0158; D-9875; D-9876.

## Log
- 2026-12-10: opened, in the records commit of TASK-269.
- 2026-12-10: done in TASK-270 (task commit 7df0454778d97938753eabe1e4e05518590512f0, accepted at D-9886, docs/runs/TASK-270-acceptance.md): the departure d1, the other forms of the key in the direction given above, the whitespace rule, the words of the findings and the docstring, and the purity test and the test docstring are built; the forms beyond that direction and the gaps found by the reviews of TASK-270 are in DEF-0204.
