# DEF-0246: the derived task.done id of the command aieos done is not tied to a cycle and can be predicted

- Status: open
- Opened: 2026-12-19 (docs/runs/TASK-312-acceptance.md; the reviews of TASK-312's push 2; D-10953)
- Deferred by: decision agent (A41, A51), D-10953, D-10957 and D-10958
- Decision group: A (src/aieos_bootstrap/done.py, class high)
- Blocks v0.1: no (a wrong answer of the command in a rare case, not a wrong state: the task stays ACCEPTED and reconcile is not misled; the lock-out needs a log writer, who can already write any event, KNOWN LIMIT (4) of TASK-312)
- Scheduled in: v0.2 or later (concept section 16): not a contract breach, not a check or governor result, no lost record, no secret and no owner matter (master plan section 6 point (6) (g))

## What
done.done derives the id of the task.done event as the sha256 of 'task-done-event', the task id and the record id of the task's last decision.acceptance, joined by newlines. The id is not tied to a cycle of the task. (a) If a task is approved again after DONE and its new decision.acceptance carries the record id of an earlier cycle whose task.done was written under the derived id, the command answers duplicate (exit 0) and the task stays ACCEPTED (whether record ids repeat is the condition of DEF-0058 :13, P10). (b) The id can be predicted from the task id and the record id, so another event written under it makes every run for that cycle refuse with 'conflict' (eventlog.py :187). Found by the reviews of TASK-312's push 2 (D-10953 ITEM 1); the done.py docstring states it (:48-:52).

## Why deferred
The state stays ACCEPTED, so reconcile is not misled (it fails closed); only the command's answer is wrong, and only after a re-approval whose acceptance repeats a record id. The lock-out needs a writer of the log, who can already write anything. A change needs a design (an id tied to the cycle, for example by the position of the task.approved event, and a decision about earlier ids), and rule 22 excluded behaviour changes from TASK-312's push 2b (D-10953).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/done.py, or when the derived id of aieos done is changed for another reason (D-10953).

## Depends on
TASK-312 accepted (D-10953). Related: DEF-0058 :13 (P10, a repeated decision record id: there, among a task's decision.acceptance events with the same record_id the last one counts; related, not the same condition, ruled at D-10957), DEF-0119 (done), DEF-0247 and DEF-0248 (the other items of TASK-312's acceptance).

## Search before opening (rule 19 B5c)
Read-only at main after the landing over docs/Deferred with Pattern A and Pattern B of D-10953 (outputs t312/rec/b5c_a312.txt, 8 lines, and t312/rec/b5c_b312.txt, 8 lines, pinned in docs/runs/TASK-312-acceptance.md; Pattern B without the word-boundary marker). Pattern A names DEF-0041 :11 (done), DEF-0058 :13 (open: P10, not the same condition), DEF-0119 :30 (done), DEF-0152 :32, :47 and :49 (open: the gate maker's caller and the command evaluate; not the same), DEF-0207 :11 (done) and DEF-0237 :11 (open: recovery's read-back test; not the same). Pattern B names DEF-0143 :16 and :37 and DEF-0158 :43 to :48 (other conditions). Ruling (D-10953; the relation to DEF-0058 :13 ruled at D-10957): no open item names this condition, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-19: opened (D-10953, D-10958).
