# DEF-0206: The text of a marker line, the unlisted silent and false forms, the test gaps and the wording of the flow-limit reader (TASK-272)

- Status: done
- Opened: 2026-12-10 (decision D-9908, the acceptance of TASK-272; the two reviews of TASK-272's code, D-9907)
- Deferred by: decision agent (A41, A51), D-9908
- Decision group: A
- Blocks v0.1: no (nothing calls the reader; every case below gives the defaults 5 and 0, or the advisory finding with them, and blocks nothing, specification 2 section 7)
- Scheduled in: the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, and before any caller passes a base to read_flow_limit or any command prints its finding (the status task is the first caller), and before DEF-0158 is closed, whichever is first

## What
The reviews of TASK-272 found no change of batch or max_rise and these departures and gaps (the limits are stated in docs/runs/TASK-272-acceptance.md):
- (d1) AC1's last sentence: the text on a marker line is passed to the key rule (flow_limit.py :186-188, `_names_key(raw[4:])`), so `--- café`, `--- "a\tb"` and `--- {a: my_deferred_flow_x}` give error; (g7) does not say whether the text after a marker counts as top-level; pin it by a test and decide the reading;
- (d2) silent forms not listed in limit (d) and not tested: an anchor or tag before a flow map (`&a {deferred_flow: ...}`, `!!map {...}`, also on a marker line), an anchor or shorthand tag that holds a colon (`&a:b deferred_flow:`), a complex key with a trailing comment (`? deferred_flow # c`), an escape in double quotes that is not first on the line (`!!str "deferred\x5fflow":`), a marker followed by a tab (direct call only); the merge key and the escape spelling of limit (d) have no test; the limit "a spelling by an escape outside double quotes" is empty;
- (d3) AC5's wording items: the module docstring does not say "caught by the seen check" for a second exact key line (:31, :96); the docstring of test_the_whitespace_rule (test file :388-392) does not name the ideographic space, the no-break-space comment line and `  \t`; stale docstrings at test file :357-358 (the old key rule) and :389 ("before the next top-level key" where the code ends the block at any top-level line);
- (h) false findings not listed: `deferred_flow:x`, `'deferred''_flow': 1`, a %YAML directive before the first marker, a no-break-space-led top-level line after the block, a colon-less top-level line with a non-ASCII character (`- café`), a text that is the name only after the removal of invisible characters, a repeated leading marker (`---\n---\n` + key), the split of str.split on a no-break space;
- (k) wording: the header :3 cites specification 7 revision 27 (28 is the revision); "its text after those four characters" for a bare marker; "outer quote characters"; "(a second document is not read)" where the code gives error; the double-quote clause of (g7) reads as top-level only; "the flow-map form is not read" and the inline value; "A nested key ... gives error" for a flow-nested key;
- (l) the denylist: the docstring "names what opens or writes a file" overstates; not seen: attribute stores, mutable defaults, __builtins__, __class__, __globals__, reaching through the imported module, time_ns, process_time, utcnow, urandom;
- (m) test gaps: U+0085, U+001C to U+001E and U+2028; the whitespace test's errors dict that errors under the old rule too; an indented double-quoted key with a backslash; the leading-brace strip; a str subclass of the result; a repeated leading marker;
- (j) limits of TASK-270 that still hold and are not in the contract's list: a BaseException of the base read passes; the read path refuses a CR, a tab, control characters, a byte-order mark and U+2028 or U+2029 (so U+001C to U+001F and U+0085 are reachable only by a direct call); a refused read gives the defaults.
Method (decided at D-9908): this item closes in ONE task. It fixes (d1) and the wording, restates limit (d) as a general clause (any YAML form not named in (g7) may stay silent and the finding is advisory) and pins the named forms. A new silent or false form that its reviews find is stated as a limit and is not a further item, unless it changes batch or max_rise or blocks something. The reader has had four tasks (TASK-269, TASK-270, TASK-272 and this one); without that method it is a chase with no end.
If this is not done: the first caller of the reader meets a false finding on a marker line, a docstring that says less than the code does, silent forms that no limit names, and a purity test that overstates.

## Why deferred
Closing it means a new commit of code, tests and wording, the trial, the reviews and the pushes of rule 15, and a change of files whose bytes AC6 of the contract of TASK-272 pinned on main (a new contract commit); redoing TASK-272 under a new contract would cost about ten decisions for an advisory finding with the defaults unchanged (D-9908).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/flow_limit.py or tests/unit/test_flow_limit.py, or before any caller passes a base to read_flow_limit or any command prints its finding, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-272 (accepted); DEF-0158; DEF-0204 (done); D-9908.

## Log
- 2026-12-10: opened, in the records commit of TASK-272.
- 2026-12-10: done by TASK-274 (D-9952); the points that its reviews found are stated limits in docs/runs/TASK-274-acceptance.md, except the departures (d1) to (d4), which moved to DEF-0208; (m) the leading-brace strip and (h) the str.split on a no-break space are pinned in name only (DEF-0208).
