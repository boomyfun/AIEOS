# DEF-0250: text and test points left after TASK-313

- Status: done
- Opened: 2026-12-19 (docs/runs/TASK-313-acceptance.md; the reviews of TASK-313's push 2b; D-10990)
- Deferred by: decision agent (A41, A51), D-10990 and D-10995
- Decision group: A (src/aieos_bootstrap/decision_replay.py, tests/unit/test_decision_replay.py and tests/unit/test_decision_replay_historical.py, class high)
- Blocks v0.1: no (wording and test strength of a gate that already fails closed; no wrong result is shown)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) The docstring sentence on the watch (decision_replay.py :33-:35) does not say that, when an engine is injected, the historical copies that the entry loads are still loaded under the watch.
- (ii) The second LIMITS entry, 'a wrong one fails later, as a generic finding', overstates: a wrong arity gives 'a step raised TypeError', wrong INPUT_KEYS contents give the specific inputs finding, and names of the right kind with wrong contents may pass.
- (iii) The historical paragraph of the module docstring (:42-:46) says that the copy's compiled bytes are watched, without 'only under the watch'.
- (iv) The test of the kind check admits the variants 'not callable' and 'iterable and not str' of the finding.
- (v) The removals of _safe alone and of _cut alone from the 'FAIL:' line after the records were not run as their own mutants.
Found by the two reviews of F, the push 2b commit of TASK-313 (D-10987, D-10988), and ruled at D-10990, where these are points (i) to (iv) and (vi-b) of D-10988 (2). Line numbers are of decision_replay.py at F, main after the landing.

## Why deferred
Found after the bytes of the push 2b commit were pinned and ruled by D-10990: none is a path that fails open; rule 22 allows one push 2b, so a fix now would be a second fix commit. Rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/decision_replay.py, tests/unit/test_decision_replay.py or tests/unit/test_decision_replay_historical.py (rule 23 takes it by default).

## Depends on
TASK-313 accepted (D-10990). Related: DEF-0238 (open; its point (12), the mutants run per named test), DEF-0241 and DEF-0244 (done by TASK-313).

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred with git grep: Pattern A, the conditions of this item, `under the watch|engine is injected|injected engine|arity|TypeError|not callable|_safe\(|_cut\(|historical cop(y|ies)` (t313/rec/b5c_a313.txt, 14 lines), and Pattern B, the open items that name decision_replay (t313/rec/b5c_b313.txt, 7 files); both are pinned in docs/runs/TASK-313-acceptance.md. Pattern A hits in done items: DEF-0027 :12, DEF-0043 :32 and :33, DEF-0082 :20 ('parity'), DEF-0089 :15, DEF-0123 :11, and DEF-0224 :34 and :35 (each a TypeError or a word of other code). Pattern A hits in open items: DEF-0024 :31 (a TypeError of check_record, governor follow-ups); DEF-0152 :33 (a TypeError of derive_inputs in the gate maker); DEF-0225 :6 and :23 (a historical copy of resume_check.py as the cost of changing it); DEF-0238 :23 (its point (11), read_watermark's TypeError, a startup test); DEF-0244 :15 (its point (v), the kind check, done by TASK-313 and closed by these records). None of these names a point of this item. Pattern B: DEF-0035 (the resume check's carried findings; it names decision_replay.py in a Log line), DEF-0137 (the INV-010 step), DEF-0188 (the drift guard's dynamic forms), DEF-0213 (a hand-edited task.submitted line), DEF-0238 (open, its point (12)), and DEF-0241 and DEF-0244 (closed as done by these records); none names a point of this item. Ruling (D-10995): no open item names a point of this item, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-19: opened (D-10990, D-10995).
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11087 and D-11090): closed as done, point by point: (i) and (iii) the watch sentence and the historical paragraph of decision_replay.py have their text (D3 of the contract); (ii) the overstatement of the second LIMITS entry is removed, and the two claims that the code does not support are not written (D-11074; D-11083 (2)); (iv) the kind-check tests gain the number and dict cases that kill the 'not callable' and 'iterable and not str' variants (the premise was partly wrong: m3 was already killed at main); (v) the removals of _safe alone and of _cut alone are mutants KILLED by named tests (D-11077 (1)). INV-010 gives 21 / 19 / 0 / 2 on the branch CI at B1 and at F. Evidence: docs/runs/TASK-316-acceptance.md (AC3).
