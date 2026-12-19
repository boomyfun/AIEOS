# DEF-0241: text and test points left after TASK-306

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-306-acceptance.md; the reviews of TASK-306's push 2; D-10832)
- Deferred by: decision agent (A41, A51), D-10832 and the decision that approves the records commit (D-10835)
- Decision group: A (src/aieos_bootstrap/decision_replay.py and tests/unit/test_decision_replay.py, class high)
- Blocks v0.1: no (text and test strength; every point fails closed: the exit code is 1 wherever a gate fails)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) The case "a tree with no event log" is claimed by the contract and by the docstring sentence of TASK-306 but no test covers it: both new tests use a log that holds no decision record (the first twelve lines of the test log). A mutant that adds `and files` to the condition of the new block passes both tests and the whole suite.
- (ii) The contract's sentence that with records each record prints its own "FAIL <where>: <engine_gate>" line is wrong in two cases. A record in a file that fails the form check prints the form finding and never the gate; a decision.acceptance record without --governor-pin prints "NOT REPLAYED" before the gate check. In both the exit code is 1 and the new block does not run (a record was counted), so the gate's finding is printed nowhere. Example: no accepted pin, and a log whose only record is a decision.acceptance line.
- (iii) engine_gate is not passed through _safe in either FAIL line (the per-record line and the new one), and the historical gate's findings are joined without _cut, so the new line has no length bound. No route for a raw line break into engine_gate was found; the gitread error text is untraced.
- (iv) The docstring sentence says "the finding" where the historical gate joins several, and "one line" omits that the line can follow other failures in the same run.

## Why deferred
Found by the two reviews of TASK-306's push 2 after the bytes were pinned, and ruled by D-10832: none is a path that fails open; a push 2b would cost a full cycle for text and test strength. Rule 18 B1 puts such a finding into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/decision_replay.py or tests/unit/test_decision_replay.py.

## Depends on
TASK-306 accepted (done, D-10832). Related: DEF-0223 (done by TASK-306); DEF-0238 (2); DEF-0137.

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred, ignoring case, with the pattern `engine_gate|no event log|no decision record|each record|_safe|NOT REPLAYED|decision_replay|test_decision_replay`; the whole output is t306/rec/b5c_t306.txt, pinned in docs/runs/TASK-306-acceptance.md. 61 hits. In items that are done: DEF-0033 :13; DEF-0128 :33, :36; DEF-0138 :1, :5, :8, :12, :17, :20, :26; DEF-0143 :22; DEF-0144 :8, :13, :14, :18, :36, :49, :52; DEF-0170 :26; DEF-0191 :11; DEF-0210 :11, :24; DEF-0222 :6, :17, :19, :29, :35; DEF-0224 :35; and DEF-0223 :1, :6, :7, :8, :11, :12, :18, :24, closed as done by these records. In open items: DEF-0035 :40 (changes of resume_check.py), DEF-0188 :16 (a test module's dynamic forms), DEF-0213 :31 (TASK-291's scheduling line) and DEF-0221 :6, :11, :12, :26, :30 (the readers' helpers on the historical path, its search record and a TASK-294 Log line) name no point of this item; DEF-0137 :16, :26, :29, :30, :31, :35 and :44 to :50 name the acceptance replay, the INV-010 step and older wording points, and :35 and :50 the step comment "With no decision record it passes", which is limit (1) of the acceptance with its own Log line in DEF-0137, not a point here; DEF-0238 :6, :13, :18 and :51, where point (2) (:13) is the module docstring's sentence on which lines a gate finding fails, related to (ii) here but a different text, and :51 is its search record. Ruling (D-10835): no open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10832, D-10835).
- 2026-12-18 (session a8e50aac; TASK-309 accepted as built, D-10890; decided by: decision agent (A41, A51), D-10890): not done. Its Resume-when (the next task contract whose write set holds src/aieos_bootstrap/decision_replay.py or tests/unit/test_decision_replay.py) was met by TASK-309's contract (its write set holds decision_replay.py), and none of its points was taken: they need tests/unit/test_decision_replay.py and the gate block of TASK-306, outside TASK-309's one function (rule 15). Status, Blocks and Resume-when are unchanged.
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; landed D-10991 and D-10992; decided by: decision agent (A41, A51), D-10990): closed as done, point by point: (i) a tree with no event log is tested, and the mutant m6 (`and files`) is killed; (ii) the findings of a failed gate are printed once, as 'FAIL: ' and the findings after the records, when no record line printed them (m3, m4); (iii) engine_gate goes through _safe and _cut in both FAIL lines (m5, m5b); (iv) the docstring says 'the findings' and that the line can follow other failures. Evidence: docs/runs/TASK-313-acceptance.md (AC2). The points left in the new text are in DEF-0250.
