# DEF-0201: The test gaps, the budget of the field and the wording of the touch (TASK-267)

- Status: closed (done; 2026-12-11, by the clean-up task TASK-282, the commit dabe07836e9c3f16f2af7dd4f7cc0b7a07298c5a on main; the acceptance text docs/runs/TASK-282-acceptance.md, decided at D-10076; landed at D-10081)
- Opened: 2026-12-10 (decision D-9855, the acceptance of TASK-267; the three reviews of TASK-267's code, D-9853 and D-9854)
- Deferred by: decision agent (A41, A51), D-9855
- Decision group: A
- Blocks v0.1: no (the touch fails closed and no finding changes a behaviour; the three reviews found no defect: a Work Order that touches no item is unchanged by the reading of the code and by the equality test)
- Scheduled in: the next task that changes src/aieos_bootstrap/context_compiler.py or src/aieos_bootstrap/base_inputs.py, and before any adapter or command reads the field deferred_items, and before DEF-0158 is closed

## What
The reviews of TASK-267 (the touch: deferred_touch.touched, the key deferred_items of work_order_inputs, the field deferred_items of context_compiler) found these gaps; each is a test or a wording and none changes a behaviour:
- no property test of the field: the hash over Work Orders with touched items, and unchanged bytes when the list is empty (the CI property_test covers the hash only for Work Orders without the field: tests/property/test_context_compiler_properties.py :35-61, :80-126; random_inputs never sets deferred_items); a property for touched() (the order of the openings; only open items; the met paths) and for the order and the entries of EVIDENCE_DEFINING_PATHS; the contract of TASK-267 forbade tests/property/**;
- no purity test for src/aieos_bootstrap/deferred_touch.py (AC1: it reads no file and appends nothing), as base_inputs has;
- tests/unit/test_deferred_touch.py: test_a_malformed_field_gives_a_finding_and_no_work_order asserts any finding and passes on the old code (it should assert the finding text of each bad value); TASK267Touched passes on any base (it distinguishes only by the import);
- no fixed old-hash pin for "byte for byte as before" for a Work Order with no touched item;
- no test of an explicit None for deferred_items, of the tie with a wildcard path or a path with no "/", or of a write_set that is not a map or has no paths (AC3's text says "absent write_set read as no pattern"; the code gives the finding "deferred_items: the patterns are not a list of strs": to be decided: change the code or the text);
- the used-attribute pins of test_base_inputs.py (:765-770) and test_resume_inputs.py (:532-537) do not name deferred_touch;
- the budget of the field: deferred_items sits outside the layers and BUDGETS, so a Work Order that touches many open items can exceed the sum of the layer budgets (the same class as the contract field; DEF-0142 records a 705088-byte Work Order before this change): a bound or a measure;
- docstrings: context_compiler.py :1 ("specification 6 revision 7"), :20-22 (the parenthetical makes "the SHA-256 of the canonical form" read as if it described the field) and the Stated choices (the field's place outside the budgets); mcp_server.py :61-64 (the Work Order now also depends on the touched items; forbidden to TASK-267);
- not verified: whether records.check_log refuses a lone surrogate written as a JSON escape in a title (if not, the compiler's _json_value refuses the Work Order of every task that touches that item: fails closed); no test of a name that ends with "/" in an item's paths or in a write set: such a name meets no file below it (resume_check.meet; DEF-0035 R2 c), so the touch can miss an item (limit (o) of the acceptance).
If this is not done: a later change of the compiler or of work_order_inputs could break the field's invariants without a test failing.

## Why deferred
Closing it means a new commit of tests and wording, and a repeat of the trial, the reviews and the pushes of rule 15 (and, for the property tests, a task whose contract names tests/property/**). No finding breaks a promise of the contract (D-9853, D-9854).

## Resume when
In the next task whose write set holds src/aieos_bootstrap/context_compiler.py or src/aieos_bootstrap/base_inputs.py, or before any adapter or command reads the field deferred_items, or before DEF-0158 is closed, whichever is first.

## Depends on
TASK-267 (accepted); DEF-0158; DEF-0142 (the budget); D-9853; D-9854.

## Log
- 2026-12-10: opened, in the records commit of TASK-267.
- 2026-12-11 (session a8e50aac; TASK-282, task commit dabe07836e9c3f16f2af7dd4f7cc0b7a07298c5a, accepted at D-10076 after the reviews of D-10074 and D-10075 and landed on main at D-10081, docs/runs/TASK-282-acceptance.md; decided by: decision agent (A41, A51), D-10076): closed as done. Done by TASK-282: a property test of the field deferred_items and one of deferred_touch.touched (point 1); a purity test of deferred_touch.py (point 2); the exact findings of the malformed-field test, None included (point 3, first half); a fixed pin of the bytes of a Work Order with no touched item (point 4); tests of the ties, of a write_set that is not a map of paths, of a lone surrogate and of a name that ends with "/" (points 5 and 9); the used-attribute pins name deferred_touch (point 6); the size of the field is closed by a stated choice in context_compiler.py and stays with DEF-0142 (point 7); the docstrings of context_compiler.py and mcp_server.py say what specification 6 revision 11 says (point 8). Point 3's second half (TASK267Touched) is served by the property test of touched, not by a change of TASK267Touched (limit (g) of the acceptance). Departure, restated from the contract: the Resume when of this item said "or before DEF-0158 is closed"; DEF-0158 was closed on 2026-12-10 and no task took this item up then, nor did a Log line say why (D-10063); TASK-282 closes that gap. It counts toward batch 13's rise (revision 19's order): 1 -> 0.
