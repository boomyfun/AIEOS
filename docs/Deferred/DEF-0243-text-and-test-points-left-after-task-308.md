# DEF-0243: text and test points left after TASK-308

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-308-acceptance.md; the reviews of TASK-308's push 2; D-10867)
- Deferred by: decision agent (A41, A51), D-10867 and D-10871
- Decision group: A (src/aieos_bootstrap/startup.py and tests/unit/test_startup.py, class high)
- Blocks v0.1: no (every point is wording or test strength; no wrong result and no false sentence about a committed behaviour is shown)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result for a committed contract, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) The finding of a reconcile that raises (startup.py :429-:431) is given for any exception in the try block at :425-:427, not only for reconcile's argument checks: an exception in reconcile's body after the checks (for example a RecursionError or a MemoryError in records.check_log) or in iterating r.findings is also reported as "reconcile raised X on the commits, the log, ...", naming the inputs as the cause. The gap was there before TASK-308 and is not in its limits. The order "the commits, the log" is also the reverse of reconcile's own (log, commits) at recovery.py :295; the contract's claim of reconcile's order is false for those two words (stated in the acceptance).
- (ii) Part (ii) of test_the_stand_in_store_holds_its_own_watermark does not assert that release, expire and set_mark were not called (the existing test at test_startup.py :937-:939 does), and run() leaves set_mark as the real writer.set_watermark, so a regression that called it would not fail an assertion.
- (iii) The docstring of Store.mark_state says that the default length-0 mark "covers every log"; that is true only for a bytes log, since writer.watermark_covers raises ValueError for another type (writer.py :795-:797).
- (iv) The new test sits in class TASK299Release while its docstring says TASK-308, and its docstring's "with no mark_state given" means given to run() (recover does receive store.mark_state).
- (v) The default Store cannot reach the no-mark branches of startup.py :401-:421 (no watermark row found, adoption); those are tested only through state_of.
File names are of the session scratchpad and are pinned in docs/runs/TASK-308-acceptance.md.

## Why deferred
Found by the two reviews of TASK-308's push 2 after the bytes were pinned, and ruled by D-10867: none is a path that fails open; a push 2b would cost a full cycle (commit, CI, two reviews, acceptance) for wording and test strength. Rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/startup.py or tests/unit/test_startup.py.

## Depends on
TASK-308 accepted (done, D-10867). Related: DEF-0232 (done by TASK-308), DEF-0238, DEF-0235.

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred, ignoring case, with the pattern `reconcile raised|the commits, the log|mark_state|watermark_state|set_mark|TASK299Release|covers every log|no-mark|state_of`; the whole output (4 hits) is t308/rec/b5c_t308.txt, pinned in docs/runs/TASK-308-acceptance.md. In items that are done: DEF-0231 :11, :13 and :14 (test and text points of TASK-299; DEF-0231 was closed as done by TASK-301, docs/runs/TASK-301-acceptance.md :1). In an open item: DEF-0238 :17 (point (5), that no mutant shows that the assertion of set_mark before the append is the one that fails) names a test-strength point of another test of the same module, not a point of this item. Ruling: no open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10867, D-10871).
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; landed D-10991 and D-10992; decided by: decision agent (A41, A51), D-10990): closed as done, point by point: (i) the finding of a reconcile that raises names reconcile's own checks in its own order, its own body and the reading of its findings (m7); (ii) part (ii) of the stand-in test asserts that none of release, expire and set_mark was called (m11, m11b, m11c); (iii) Store.mark_state's docstring says every bytes log; (iv) the test sits in the class TASK308Watermark of tests/unit/test_startup.py; (v) the default Store reaches the no-mark branches (m10). Evidence: docs/runs/TASK-313-acceptance.md (AC4). Stale citation: :15 cites startup.py :401-:421 as at TASK-308; TASK-313 changed startup.py, so those line numbers no longer hold (D-10990).
