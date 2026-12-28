# DEF-0235: since recovery runs at start, a cut or changed log refuses every launch and no command re-adopts it; startup.py's limit (6) is stale

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-302-acceptance.md; TASK-302's first decision-agent review, L1)
- Deferred by: decision agent (A41, A51), D-10742 and D-10750
- Decision group: A (src/aieos_bootstrap/startup.py and a command of the product, class high)
- Blocks v0.1: no (it fails closed: nothing is granted over a refused log)
- Scheduled in: the first task of batch 36, before the M8 exit review: a command for the re-adoption, after its specification revision

## What
startup.recover refuses a log cut or changed below its watermark and a malformed watermark row (startup.py limits (7) and (10)); since TASK-302 launcher.start runs it, so every `aieos launch` is then refused with reason "recover"; startup.readopt has no command. startup.py's limit (6) says no command of the product calls recover, which is now false.

## Why deferred
startup.py is outside TASK-302's write set.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/startup.py, or the first launch refused with reason "recover".

## Depends on
TASK-302 (done). Related: DEF-0213.

## Search before opening (rule 19 B5c)
Run as in DEF-0233, with the pattern `readopt|re-adopt|calls recover|reason "recover"|malformed watermark`:
```
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:17
docs/Deferred/DEF-0230-the-watermark-tests-and-texts-after-task-300.md:30
```

## Log
- 2026-12-18: opened (D-10742, D-10750).
- 2026-12-18 (session a8e50aac; TASK-308 accepted as built, D-10867; landed D-10868; decided by: decision agent (A41, A51), D-10867): not done. Its Resume-when was met by this write set (it holds src/aieos_bootstrap/startup.py) and it was not taken (rule 15, one function per task). Status, Blocks and Resume-when are unchanged.
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; decided by: decision agent (A41, A51), D-10990): its second sentence is done: limit (6) of src/aieos_bootstrap/startup.py (:83) now says that since task TASK-302 launcher.start calls recover. The rest stays open: no command re-adopts a refused log (startup.readopt has no command). Note: src/aieos_bootstrap/writer.py :131 still holds the stale sentence 'no command of the product calls startup.recover today, so the guard is inert until one does', outside TASK-313's write set. Status, Blocks and Resume-when are unchanged.
- 2026-12-25 (session a8e50aac; TASK-346, docs/runs/TASK-346-acceptance.md; decided by: decision agent (A41, A51), D-11550 and D-11552): not taken by TASK-346, whose write set holds src/aieos_bootstrap/startup.py (the Resume when): it needs a new command (rule 23, reason 3). Status, Blocks and Resume when are unchanged.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is changed: the item fails closed but leaves a user no way on except losing the local store. No new finding; the item stays open.
- 2026-12-28 (session 4f6b121c; TASK-369, docs/runs/TASK-369-acceptance.md; decided by: decision agent (A41, A51), D-11851 and D-11853): done. TASK-369 (commits c830d17346d6672a17ed8bf7df42924c0ee407d3 and f790b152add0831592b509cd1d0f2b55636c17e6, on main by D-11852) gives the re-adoption its command: aieos readopt shows the state, the length and the SHA-256 of the log, and with --adopt and that value takes the log (src/aieos_bootstrap/cli.py :1224, startup.py :307 and :317). Both findings of a start that step 0 refuses name it. The stale sentence of writer.py :131 is mended too. A test over the real log and store goes from the refused start to the next start that recovers; the command was not run on this project's own log. Its limits are L-A to L-G of the acceptance page. Specifications 7 and 1 still say "not built"; their revision follows with its own decision (D-11854).
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11855): the revision that the line above announces is made by D-11855, not D-11854, which ruled on a search script: specifications 7 (revision 47) and 1 (revision 12) say that the command is built. The status stays done.
