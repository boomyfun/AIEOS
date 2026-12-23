# DEF-0248: the answers and texts of aieos done after a write outside the writer, and the text and test points left after TASK-312

- Status: open
- Opened: 2026-12-19 (docs/runs/TASK-312-acceptance.md; the reviews of TASK-312's push 2; D-10953)
- Deferred by: decision agent (A41, A51), D-10953, D-10957 and D-10958
- Decision group: A (src/aieos_bootstrap/cli.py, done.py and writer.py texts, tests/integration/test_writer_files.py, class high)
- Blocks v0.1: no (the docstrings now state the behaviour, every answer fails closed, and in the common case a retry resolves to duplicate)
- Scheduled in: v0.2 or later (concept section 16): not a contract breach, not a check or governor result, no lost record, no secret and no owner matter (master plan section 6 point (6) (g))

## What
(1) 'done: refused store' is printed although the line may stand: when a program outside the writer changes the log before the writer's read-back of its own line, the read-back raises and the command refuses with the reason 'store' while the task.done line is in the log (done.py :42-:45; the writer's stated limit, writer.py :396-:398). (2) After an outside line that breaks the seq, a retry gives 'refused log', not duplicate (done.py :45-:47). (3) The findings of the writer are dropped on the answers done and duplicate. (4) Text points: cli.py :31-:32 says that a retry then answers duplicate 'when the log holds that line and passes its check', a sufficient condition that fails after a re-approval or a later acceptance (corrected wording: 'only when the log then holds that line and passes records.check_log'); done.py :46-:47 says 'two lines with the same seq', which is narrower than the case (any seq break or parse finding gives 'log'); the read-back wording of writer.py :396-:398. (5) Test strength: the changed-log test of DoneRealWriterFiles does not assert that read_log was called once (the unit D8 test asserts reads == 1). Found by the round-3 reviews of TASK-312 and ruled at D-10953 (rulings (1), (3), (6) and class D).

## Why deferred
Every answer fails closed (a refusal, never a wrong DONE) and the docstrings now state it. Rule 22 allows no push 2c, and a change of the answers is a behaviour change (D-10953).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/done.py or the done path of src/aieos_bootstrap/cli.py (D-10953).

## Depends on
TASK-312 accepted (D-10953). Related: DEF-0119 (done; its carried limit (1)), DEF-0152 (open; the guarded append and the command evaluate, :47 and :49), DEF-0041 (done; a test of the writer's failed read-back).

## Search before opening (rule 19 B5c)
Read-only at main after the landing over docs/Deferred with Pattern A and Pattern B of D-10953 (outputs t312/rec/b5c_a312.txt, 8 lines, and t312/rec/b5c_b312.txt, 8 lines, pinned in docs/runs/TASK-312-acceptance.md; Pattern B without the word-boundary marker). Pattern A names DEF-0041 :11 (done: the writer's failed read-back is tested only through the private _append_line), DEF-0058 :13 (open; not the same), DEF-0119 :30 (done), DEF-0152 :32, :47 and :49 (open; not the same), DEF-0207 :11 (done) and DEF-0237 :11 (open: recovery's read-back test through launcher.start; not the same). Pattern B names DEF-0143 :16 and :37 and DEF-0158 :43 to :48 (other conditions, among them 'store' as a hook reason). Ruling (D-10953): no open item names this condition, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-19: opened (D-10953, D-10958).
- 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md; decided by: decision agent (A41, A51), D-11383, recorded under D-11386; an entry under master plan section 6 point (6) (a)): point (4) is done for cli.py and done.py, and point (5) is done; points (1) to (3) and the words of writer.py in (4) stay. Added, three conditions in which the landing check of TASK-334 could answer True wrongly; nobody ran them: (L1) a refs/replace entry of the local repository is honoured, so the line is read as replaced; (L2) refs/heads/main can move between the check's read and the append; (L3) when refs/heads/main does not exist, Git may resolve another ref of that name shape. If not fixed: a task could be recorded as done although its commit is not on main. Due with this item's Resume when; resolved by the task that takes this item. Blocks v0.1: no: each needs somebody to change the local repository by hand, and that person could write task.done directly. Stays open.
