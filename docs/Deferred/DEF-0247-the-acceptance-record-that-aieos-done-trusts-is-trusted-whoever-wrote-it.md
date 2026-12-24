# DEF-0247: the acceptance record that aieos done trusts is trusted whoever wrote it

- Status: open
- Opened: 2026-12-19 (docs/runs/TASK-312-acceptance.md; the reviews of TASK-312's push 2; D-10953)
- Deferred by: decision agent (A41, A51), D-10953, D-10957 and D-10958
- Decision group: A (src/aieos_bootstrap/reconcile.py and done.py, class high)
- Blocks v0.1: no (the command adds no power beyond KNOWN LIMIT (4) of TASK-312: a log writer can append task.done directly)
- Scheduled in: v0.2 or later (concept section 16): not a contract breach, not a check or governor result, no lost record, no secret and no owner matter (master plan section 6 point (6) (g))

## What
done.done takes the task's last decision.acceptance as the acceptance when reconcile.accepts says so. reconcile.accepts (reconcile.py :123-:135) checks neither the recorder nor the source class of the event, so any decision.acceptance with an accepting decision counts, whoever wrote it. The phrase 'accepting decision' in the done.py text (:53-:54) is loose: reconcile.accepts takes the decision ACCEPT, and also NEEDS_REVIEW with next_task_state ACCEPTED and a non-blank approval_record. The command does not check that the approval_record string exists in the log (DEF-0119's carried limit (2); KNOWN LIMIT (2) of TASK-312). Found by the reviews of TASK-312's push 2 (D-10953 ITEM 2, ruling (5)).

## Why deferred
The command adds no power: a log writer can already append a task.done event, so a hand-written acceptance gives nothing that KNOWN LIMIT (4) does not. A check of the recorder or the source class changes reconcile's rule for every caller and needs its own design (D-10953).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/reconcile.py or src/aieos_bootstrap/done.py (D-10953).

## Depends on
TASK-312 accepted (D-10953). Related: DEF-0119 (done; its carried limit (2)), DEF-0246 and DEF-0249 (the other items about done's checks).

## Search before opening (rule 19 B5c)
Read-only at main after the landing over docs/Deferred with Pattern A and Pattern B of D-10953 (outputs t312/rec/b5c_a312.txt, 8 lines, and t312/rec/b5c_b312.txt, 8 lines, pinned in docs/runs/TASK-312-acceptance.md; Pattern B without the word-boundary marker). Pattern A names DEF-0041 :11 (done), DEF-0058 :13 (open: P10, a repeated record id; not the same condition), DEF-0119 :30 (done: it names the approval_record trust as a carried limit, closed as a stated limit by TASK-312), DEF-0152 :32, :47 and :49 (open: the gate maker's caller and the command evaluate; not the same), DEF-0207 :11 (done) and DEF-0237 :11 (open; not the same). Pattern B names DEF-0143 :16 and :37 and DEF-0158 :43 to :48 (other conditions). Ruling (D-10953): no open item names this condition, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-19: opened (D-10953, D-10958).
- 2026-12-19 (decided by: decision agent (A41, A51), D-10975 (B) and (C6), recorded at D-10995): re-ruled after reading the code: Blocks v0.1 stays no, and the schedule stays v0.2 or later; no new roadmap task is added (rule 23 and the touch rule gather the items of done.py and reconcile.py into the next contract that touches them). Reading: reconcile.accepts (reconcile.py :123-:135) is a pure test of the payload fields decision, next_task_state and approval_record, and checks no recorder or source class; a decision.acceptance that the governor did not write needs a writer of the log, who can already append task.done or any event (KNOWN LIMIT (4) of TASK-312), so under the log's trust boundary there is no wrong result beyond that limit. Fields unchanged.
- 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md; decided by: decision agent (A41, A51), D-11374 (11), recorded under D-11386): the loose phrase is corrected by TASK-334: done.py now says what an accepting decision is, and that the approval_record and the acceptance record are trusted whoever wrote them. That trust is unchanged. Stays open.
- 2026-12-24 (session a8e50aac; docs/runs/TASK-338-acceptance.md; decided by: decision agent (A41, A51), D-11450, recorded under D-11452): TASK-338 changed reconcile.py, which meets this item's Resume when. It did not take the item, reason (3): a check of the recorder or the source class changes accepts() for every caller and needs its own design (D-10953). Stays open.
