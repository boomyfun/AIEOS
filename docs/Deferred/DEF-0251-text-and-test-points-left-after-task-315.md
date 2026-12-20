# DEF-0251: text and test points left after TASK-315

- Status: done
- Opened: 2026-12-20 (docs/runs/TASK-315-acceptance.md; the reviews of TASK-315's push 2b; D-11054)
- Deferred by: decision agent (A41, A51), D-11054 and D-11058
- Decision group: A (src/aieos_bootstrap/launcher.py, stale_trigger.py and stale.py, tests/integration/test_writer_files.py, class high)
- Blocks v0.1: no (wording and test strength of a path that already fails closed; no wrong result is shown)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) launcher.py :89-:92 (the Limits of step 3b4): 'a log over its bound, or cut inside its last line, refuses every start until the log itself changes' reads as a limit of the trigger. A log cut inside its last line is refused earlier, at recover, and the trigger never sees it (R1 f1; R2 Q3 item 2).
- (ii) launcher.py :92-:93: 'the reads and bytes bounds refuse every start once crossed': the counter is fresh in each run_trigger call, so the crossing depends on the head and the log; 'every start' holds only at the heads where the bound is crossed (R1 f2).
- (iii) The text names neither values_at's max_tasks nor reconcile's max_commits, which also refuse every start once crossed; and for max_tasks the cure 'until a decision or the head changes' is false, because the count is of DONE tasks in the log and only grows (R2 Q3 item 1).
- (iv) 'until the log itself changes' is a necessary condition, not a sufficient one: a log over 16777216 bytes stays refused after recover has appended to it (R2 Q3 item 3).
- (v) stale_trigger.py :23-:24 and :62-:63, 'goes on to stale.stale': the uncovered entry stays in values_uncovered; what reaches stale.stale is the id's absence from intent_current, through reconcile (R2 Q3 item 4).
- (vi) stale_trigger.py :60-:61 and :111-:112: the parenthetical 'an intent file that could not be read or decoded' does not say that a missing file (text ending ' is missing') is excluded from class (b) (R1 f3; R2 Q3 item 6).
- (vii) stale.py :42-:43, 'called at every session start by launcher.start (step 3b4)': a start refused at head, base, root or recover never reaches step 3b4, and run_trigger reaches stale.stale only through reconcile.reconcile (R1 f4; R2 Q3 item 5).
- (viii) tests/integration/test_writer_files.py :1782-:1785: the class docstring says 'recovery and the declaration read are stand-ins', which the new test of F contradicts (it uses the real recover) (R1 f5; R2 Q4 (b)).
- (ix) The same test, :1834: it accepts any 'recover: log: ' finding and does not pin the torn line, as the stand-in test does at :1811 (R2 Q4 (a)).
- (x) The same test infers that the trigger did not run only from the early return; it has no spy on the trigger (R2 Q4 (c)).
- (xi) INTENT_FINDING (stale_trigger.py :56) is narrower than the cases class (b) now covers (D-11037 (2) (C)): form, revisions, entity and argument failures give the same fixed line.
Found by the two reviews of F, the push 2b commit of TASK-315 (D-11051, D-11053; evidence only), and ruled at D-11054 (c). Line numbers are of the files at F, main after the landing.

## Why deferred
Found after the bytes of the push 2b commit were pinned and ruled: none is a path that fails open; rule 22 allows one push 2b, so a fix now would be a second fix commit. Rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/launcher.py, stale_trigger.py, stale.py or tests/integration/test_writer_files.py (rule 23 takes it by default).

## Depends on
TASK-315 accepted (D-11054). Related: DEF-0030 (open; the scheduler and the alignment), DEF-0058 (open; P2 and P3 are limits (b) and (c) of TASK-315), DEF-0238 (open; its point (12)), DEF-0250 (open; the same kind of item for TASK-313).

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred with git grep: Pattern A, the conditions of this item, `max_tasks|max_commits|INTENT_FINDING|stale_trigger|stale-evidence trigger|call site of the stale` (k315/p4/b5c_a315.txt, 11 lines), and Pattern B, the open items that name a changed module, `launcher.py|stale_trigger.py|stale.py|test_writer_files.py` among open items (k315/p4/b5c_b315.txt, 14 files); both are pinned in docs/runs/TASK-315-acceptance.md. Pattern A hits: DEF-0030 :7, :8, :46, :49, :50 and :51 (the stale-evidence trigger as the carrier of the task, and the entry of TASK-283 and TASK-285 that settles the bound of the call site, max_tasks included: it names the bound, not the wording of the module's limits); DEF-0058 :8, :30, :35 and :36 (the same carrier and the six points of TASK-031); DEF-0233 :24 (the pattern of its own search). None names a point of this item. Pattern B: DEF-0030, DEF-0050, DEF-0058, DEF-0101, DEF-0131, DEF-0139, DEF-0142, DEF-0152, DEF-0156, DEF-0233, DEF-0236, DEF-0237, DEF-0238 and DEF-0248; none names a point of this item (the touch list of docs/runs/TASK-315-acceptance.md gives each its state). Ruling (D-11058): no open item names a point of this item, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-20: opened (D-11054, D-11058).
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11087 and D-11090): closed as done, point by point: (i) to (iv) the Limits of step 3b4 in launcher.py say that a log cut inside its last line is refused at recover, that the reads and bytes bounds are counted afresh in each run_trigger call, that max_tasks refuses once crossed and that crossing reconcile's max_commits refuses nothing (the corrected fact of (iii), D-11074; D-11083 (2)), and that a change of the log is needed but not enough; (v) and (vi) the docstring of stale_trigger.py says what reaches stale.stale and that a missing intent file is not class (b); (vii) the caller sentence of stale.py; (viii) to (x) the class docstring, the torn line pinned and a spy on the trigger in tests/integration/test_writer_files.py; (xi) the one fixed INTENT_FINDING line, pinned by a named test, with the refusal, its step and its reason unchanged. The mutants M1 to M7 are KILLED by named tests (D-11077 (1)); the line numbers of this item were wrong at HEAD (TASK-316.yaml :13). The text points that the second round of reviews found in the new wording are in DEF-0252. Evidence: docs/runs/TASK-316-acceptance.md (AC1, AC2).
