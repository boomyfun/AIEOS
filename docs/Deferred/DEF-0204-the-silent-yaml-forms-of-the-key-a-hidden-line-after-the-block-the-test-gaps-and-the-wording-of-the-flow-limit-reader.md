# DEF-0204: The silent YAML forms of the key, a hidden line after the block, the test gaps and the wording of the flow-limit reader (TASK-270)

- Status: done
- Opened: 2026-12-10 (decision D-9886, the acceptance of TASK-270; the two reviews of TASK-270's code, D-9885)
- Deferred by: decision agent (A41, A51), D-9886
- Decision group: A
- Blocks v0.1: no (nothing calls the reader; every case below gives the defaults 5 and 0 or a finding with the defaults and blocks nothing, specification 2 section 7)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, and before any caller passes a base to read_flow_limit or any command prints its finding (TASK-272 at the earliest), and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-270 (the repair of the reader of the key deferred_flow: flow_limit.parse_flow_limit and flow_limit.read_flow_limit) found no departure of the code from the contract and these gaps; none blocks anything today (the limits are stated in docs/runs/TASK-270-acceptance.md):
- limit (i): forms that a YAML reader takes as the key deferred_flow give default with no finding: `? deferred_flow`, `!!str deferred_flow:`, `&a deferred_flow:`, a quoted key with an escape, a top-level flow map, the key in a later document after `---`; look-alike or invisible characters in the name (U+200B, a Cyrillic letter) too; decide the reading against specification 2 line 232 ("one finding" for a key out of form), state it and test it;
- limit (f), the behaviour: a line led by a whitespace character other than the ASCII space after a complete block ends the block and every indented line after it is ignored, so a third block line is not seen and the result is set with no finding; decide it (a direction: any line after the key line and before the next top-level line that is not skipped counts for the block) and test it; and correct the limit's words in the module docstring (flow_limit.py :48);
- limit (c): other keys whose names hold whitespace or a quote (`deferred _flow:`, `deferred"_flow":`, `" deferred_flow":`, `'deferred_flow ':`) and a plain-scalar continuation line give a false finding; keep it as stated or narrow it, and test whichever is decided;
- limit (k), the test gaps: a test that no result is shared between calls for the default result; tests of the types of text and findings for an absent and a refused answer; tests that pin the removal of whitespace and quotes inside the key name (`deferred _flow:`, `deferred_ flow:`, `" deferred_flow":`); a test of a refused answer whose text names the key out of form;
- limit (j): the purity test is a denylist; extend it (check_call, call, getoutput, write_text, write_bytes, unlink, remove, monotonic, perf_counter, today, vars, __dict__, state on a function) or reword its docstring (test_flow_limit.py :249-250) to say what it covers;
- the wording items: a type check of the result of the read (a non-str that compares equal to "present" is accepted); the docstring of the test of the other forms of the key and of the next tests (the cases "after a good block", "x: deferred_flow", the ideographic space, the no-break-space comment line and `  \t`); the module docstring (flow_limit.py :15, "read: refused" is also the fallback when no finding is a str; :30, a second exact key line is caught by the seen check and not by the key test); the comment "an answer that raises" of the test (the read raises); str.isspace also accepts U+001C to U+001F.
If this is not done: a later caller of read_flow_limit meets a key written in another YAML form that is silently ignored, a block line hidden behind a whitespace-led line, and tests that a wrong implementation of the key rule passes.

## Why deferred
Closing it means a new commit of code, tests and wording, and a repeat of the trial, the reviews and the pushes of rule 15, and a change of the files whose bytes AC6 of the contract of TASK-270 pinned on main (a new contract commit). No finding changes a value or blocks anything today (D-9885, D-9886).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, or before any caller passes a base to read_flow_limit or any command prints its finding, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-270 (accepted); DEF-0158; DEF-0203 (done); D-9885; D-9886.

## Log
- 2026-12-10: opened, in the records commit of TASK-270.
- 2026-12-10: done by TASK-272 (task commit 43562afb45a1ad7d7380427ecee59694ebaab4f0, accepted at D-9908, docs/runs/TASK-272-acceptance.md); the points not met and those found by its reviews moved to DEF-0206.
