# DEF-0240: text and test points left after TASK-305

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-305-acceptance.md; the reviews of TASK-305's push 2; D-10818, D-10819)
- Deferred by: decision agent (A41, A51), D-10819 and the decision that approves the records commit (D-10821)
- Decision group: A (src/aieos_bootstrap/listed_change_check.py and tests/unit/test_listed_change_check.py, class high)
- Blocks v0.1: no (text and test strength; every point fails closed, and nothing calls the module (D-9693 C3))
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (1) The `type(s) is ast.Assign` guard of the rebinding rule is untested: without it a def or class is refused by an exception that safe() turns into False (an equivalent mutant).
- (2) Two readings of immutable differ: the rule accepts any ast.Constant, the immutability test only str, int, bool, None, tuple and frozenset.
- (3) No accept case for a flat tuple of str constants (AC1 of TASK-305 names one; the test accepts the nested ("c", ("d",))).
- (4) The module's Limits paragraph is not updated; the receiver sentence of reading R2 is unqualified; "a value pair is seeded only for a value immutable through and through" is enforced only by the test.
- (5) The sentence that the result of unittest.main holds a module in .module is checked by no test.
- (6) The docstring of test_every_value_pair_is_immutable_through_and_through says more than the test asserts (it checks immutability, not the reaches).

## Why deferred
Found by the two reviews of TASK-305's push 2 after the bytes were pinned and ruled by D-10818 and D-10819: none is a path that fails open; a push 2b would cost a full cycle for text and test strength. Rule 18 B1 puts such a finding into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/listed_change_check.py or tests/unit/test_listed_change_check.py.

## Depends on
TASK-305 accepted (done, D-10819). Related: DEF-0209 (done by TASK-305); DEF-0194.

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred, ignoring case, with the pattern `_frozen_tuple|value pair|value-pair|_VALUE_PAIRS|seeded only|TASK305Gaps|unittest\.main|METRIC_NAMES`: hits only in DEF-0200 (done) :29-:31 and DEF-0209 (closed as done by these records) :7, :11-:12, :14-:17 and :20; the whole output is t305/rec/b5c_t305.txt, pinned in docs/runs/TASK-305-acceptance.md. Ruling (D-10821): no open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10818, D-10819, D-10821).
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11090): not done. The planning of the clean-up series named it (D-11064 (3)); it left TASK-316, reason (3): its point (2), the two readings of immutable, is behaviour, not text (D-11065 (3) (d), D-11066 (2) (a)); TASK-316 changed none of the files it names. Status, Blocks and Scheduled in are unchanged.
- 2026-12-21 (session a8e50aac; TASK-318 accepted as built, D-11127; landed D-11128; docs/runs/TASK-318-acceptance.md; decided by: decision agent (A41, A51), D-11129): closed as done, point by point, at the fix commit. (1) the Limits of listed_change_check.py (:14-:42) say that the guard `type(s) is ast.Assign` of the rebinding rule is defence in depth and untested (an equivalent mutant), and when its raise happens; (2) closed by ruling that the code's reading of immutable holds (D-11116 (3)): every value an ast.Constant can hold is immutable, and the test's frozen() now accepts exactly those types and tuples and frozensets of them (test_listed_change_check.py :519); (3) one assertion that a flat tuple of str constants is safe (:534); (4) the receiver sentence of reading R2 and the meaning of immutable through and through are stated in the Limits; (5) one test that the object unittest.main returns holds the module in .module, added and not narrowed (:549); (6) the docstring of test_every_value_pair_is_immutable_through_and_through says what it asserts. Status: open -> done.
