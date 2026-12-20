# DEF-0252: text points of the Limits of launcher step 3b4 left after TASK-316

- Status: done
- Opened: 2026-12-20 (docs/runs/TASK-316-acceptance.md; the second round of reviews of TASK-316, on its push 2b commit; D-11087)
- Deferred by: decision agent (A41, A51), D-11087 and D-11090
- Decision group: A (src/aieos_bootstrap/launcher.py, class high)
- Blocks v0.1: no (text only: the code fails closed or behaves as coded, and both reviews found no behaviour change)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
The Limits of step 3b4 in the module docstring of src/aieos_bootstrap/launcher.py (:89-:102 at main after TASK-316's landing):
- (i) :90-:92, 'or that the matrix does not map ... refuses every start', also covers an intent file whose why is no_row, which stale_trigger._intent_failures does not refuse (stale_trigger.py :126-:128); the sentence is untrue for that case. Naming the four refusing reasons (form, revisions, entity, argument) would fix it (R1 1, R2 1).
- (ii) :92-:93, 'a missing intent file refuses nothing: values_at leaves its entity out and it stays uncovered': a missing file or a no_row result can still lead to evidence.stale through stale.stale, where an id absent from intent_current is stale by intent_version (stale.py :168-:170), so 'stays uncovered' understates the effect (R2 2).
- (iii) :98-:100, 'only a change of the code's max_tasks lifts that', holds for start's default callers only (the trigger= and read_log= arguments can change it), and the ceiling of 10000 also bounds it (R1 2, R2 3).
- (iv) :94-:95, 'a change of the log is needed but not enough', is unclear (R1 5).
- (v) :94-:96 hold for the real recover and read_log only (R2 6).
- (vi) The short line at :93.
Found by the two reviews of F, the push 2b commit of TASK-316 (D-11086; evidence only: R1, Haiku 5.5, agent a443aa0c4236d40a8, and R2, Opus 5.5, agent a4c081a21706e78fa), and ruled at D-11087 (2).

## Why deferred
Found after the bytes of the push 2b commit were pinned: none is a path that fails open; rule 22 allows one push 2b per task and no push 2c, so a fix now would be a second fix commit. Rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item; a fix is possible, so it is not an accepted limit (D-11087 (2)).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/launcher.py (rule 23 takes it by default).

## Depends on
TASK-316 accepted (D-11087). Related: DEF-0251 (done by TASK-316; its points (i) to (iv) gave the text this item names), DEF-0030 (open; the bound of the call site), DEF-0058 (open; P2 and P3 are limits (b) and (c) of TASK-315).

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred with git grep: Pattern A, the conditions of this item, `no_row|step 3b4|max_tasks` (r316/b5c_a316.txt, 10 lines), and Pattern B, the open items that name launcher.py (r316/b5c_b316.txt, 12 files); both are pinned in docs/runs/TASK-316-acceptance.md. Pattern A hits: DEF-0030 :50 (the entry that settles the bound of the call site, max_tasks included: it names the bound, not the wording of the module's limits) and :54 (TASK-315's Log line); DEF-0058 :37 (TASK-315's Log line); DEF-0214 :30 and DEF-0231 :13 and :14 (done items; no_row of other code); DEF-0251 :11, :13, :17 and :34 (the item that TASK-316 closes as done in the same records). None names a point of this item. Pattern B: DEF-0030, DEF-0058, DEF-0101, DEF-0131, DEF-0142, DEF-0152, DEF-0156, DEF-0233, DEF-0236, DEF-0237, DEF-0238 and DEF-0251; none names a point of this item (the rule 23 table of docs/runs/TASK-316-acceptance.md gives each its state). Ruling (D-11090): no open item names a point of this item, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-20: opened (D-11087, D-11090).
- 2026-12-20 (session a8e50aac; TASK-317 accepted as built, D-11108; landed D-11109; docs/runs/TASK-317-acceptance.md; decided by: decision agent (A41, A51), D-11108 and D-11111): closed as done, point by point, in the Limits of step 3b4 of launcher.py at the tip (launcher.py :89-:111): (i) the four refusing reasons form, revisions, entity and argument are named and no_row is excluded (:94 and :96); (ii) a missing file or a no_row result can lead to evidence.stale through stale.stale (:97-:99); (iii) the text holds for start's default callees only, and the ceiling of 10000 bounds max_tasks (:90 and :105-:108); (iv) 'no change of the log lifts it, since the log is only appended to' replaces 'needed but not enough' (:100-:101); (v) one scope sentence names the trigger=, recover=, read=, read_log= and append= arguments of start (:90-:92); (vi) no short line remains. The two commits (the code commit and the push 2b fix commit) change no behaviour, and both reviews of both rounds say so. The omissions that round 2 found (u1 and u2) are in DEF-0030's Log, not here; eight wording points are accepted limits in the acceptance. Evidence: docs/runs/TASK-317-acceptance.md (AC1).
