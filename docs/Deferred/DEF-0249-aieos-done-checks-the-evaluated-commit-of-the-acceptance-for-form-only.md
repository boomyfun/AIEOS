# DEF-0249: aieos done checks the evaluated_commit of the acceptance for form only

- Status: done
- Opened: 2026-12-19 (docs/runs/TASK-312-acceptance.md; the reviews of TASK-312's push 2; D-10953)
- Deferred by: decision agent (A41, A51), D-10953, D-10957 and D-10958
- Decision group: A (src/aieos_bootstrap/done.py and reconcile.py, class high)
- Blocks v0.1: no (a different commit needs an acceptance record that the governor did not write, which is DEF-0247's trust)
- Scheduled in: v0.2 or later (concept section 16): not a contract breach, not a check or governor result, no lost record, no secret and no owner matter (master plan section 6 point (6) (g))

## What
done.done checks that the evaluated_commit of the task's last decision.acceptance has the form of a commit hash (done.py :168-:171), and not that it is a commit named by one of the task's task.submitted events (reconcile.py :250-:251 collects those commits). Found by the reviews of TASK-312's push 2 (D-10953 ITEM 4); the done.py docstring states it (:55-:56).

## Why deferred
A different commit needs an acceptance record that the governor did not write, which is the trust of DEF-0247; a check against task.submitted needs a decision on which submitted commit counts (the last one, or any), which is a design (D-10953).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/done.py or src/aieos_bootstrap/reconcile.py (D-10953).

## Depends on
TASK-312 accepted (D-10953). Related: DEF-0247 (the same trust) and DEF-0119 (done).

## Search before opening (rule 19 B5c)
Read-only at main after the landing over docs/Deferred with Pattern A and Pattern B of D-10953 (outputs t312/rec/b5c_a312.txt, 8 lines, and t312/rec/b5c_b312.txt, 8 lines, pinned in docs/runs/TASK-312-acceptance.md; Pattern B without the word-boundary marker). Pattern A names DEF-0041 :11 (done), DEF-0058 :13 (open: P10; not the same condition), DEF-0119 :30 (done), DEF-0152 :32, :47 and :49 (open; not the same), DEF-0207 :11 (done) and DEF-0237 :11 (open; not the same). Pattern B names DEF-0143 :16 and :37 and DEF-0158 :43 to :48 (other conditions). Ruling (D-10953): no open item names this condition, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-19: opened (D-10953, D-10958).
- 2026-12-19 (decided by: decision agent (A41, A51), D-10975 (B) and (C6), recorded at D-10995): re-ruled after reading the code: Blocks v0.1 stays no, and the schedule stays v0.2 or later; no new roadmap task is added. Reading: reconcile.py :250-:251 only collect a task's task.submitted commits inside _task_facts and are not used by done.py, which checks evaluated_commit for form only (done.py :168-:171), as reconcile's own coverage does (:233); a different commit needs a decision.acceptance that the governor did not write, which needs a writer of the log, who can already append any event (KNOWN LIMIT (4) of TASK-312). Fields unchanged.
- 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md; decided by: decision agent (A41, A51), D-11383, recorded under D-11386): done by TASK-334. For an ACCEPTED task, done.done refuses unless the evaluated_commit of the acceptance is the commit of a task.submitted of the task after its last task.approved; any such submission counts. The trust of the acceptance record itself stays with DEF-0247.
