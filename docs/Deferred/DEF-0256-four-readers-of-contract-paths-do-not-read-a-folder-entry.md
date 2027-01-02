# DEF-0256: four readers of contract paths do not read an entry ending "/" as its folder

- Status: open
- Opened: 2026-12-22 (docs/runs/TASK-326-acceptance.md; review finding R1 item 1 of push 2b of TASK-326; D-11293, D-11302 (6) (c))
- Deferred by: decision agent (A41, A51), D-11302 and D-11304
- Decision group: A
- Blocks v0.1: no (no contract in docs/tasks has a write_set path ending "/", and task_contract.py :202 and launcher.py :1332 refuse such a path; read_set folder entries exist and their files can be missed, see What)
- Scheduled in: v0.2 or later (concept section 16): the write side is refused at contract approval, and the read side costs text in a Work Order, not a check (D-11293; master plan section 6 point (6) (g))

## What
TASK-326 made resume_check read an entry ending "/" as its folder (specification 3 section 3; checks 2, 3, 6, 7, the conflict paths and stale). Four other readers still compare such an entry as written:
1. src/aieos_bootstrap/context_compiler.py :376 (declared = write_set paths and read_set paths, :353): no file under a declared "<folder>/" is chosen for the Work Order by that entry. They can still enter by a schema, the derived read set or a named component. Component selection at :358 uses resume_check.meet on the same entries: by reading meet, a final "/" leaves an empty last name, so a component path that is the folder itself, above it, or a pattern such as <folder>/** or <folder>/* is still met, and one that names a file or a subfolder below it is not.
2. src/aieos_bootstrap/base_inputs.py :653: the prefix listing is made but resume_check.matches selects no file below it, so the text of the files of a read_set folder is missing from the compiler's inputs.
3. src/aieos_bootstrap/deferred_touch.py :31: a pattern "<folder>/" touches no open item whose path lies below it. It takes write_set paths only, which task_contract.py refuses with a final "/".
4. src/aieos_bootstrap/resume_inputs.py :273-274 (_derived): a write entry without "*" is compared by equality, so "<folder>/" selects no .py file and their imports are missing from derived_read_set. Write entries only, so the same limit as 3 applies. Shown by a run on the landed tip: the entry "tests/unit/" gives 0 derived paths and "tests/unit/**" gives 70.
Points 1 to 3 are read in the code, not shown by a run.

## Why deferred
Each file is outside TASK-326's write set (resume_inputs.py is in its forbidden list), and specification 3 limits the "/" reading to the Resume Check's checks. The behaviour of these readers is the same before and after TASK-326.

## Resume when
A task decides the reading for these readers, states it in the specifications and tests it; or before a read_set folder entry is relied on to carry files into a Work Order.

## Depends on
TASK-326 (accepted, D-11302). Related: DEF-0035 R2 c (closed by TASK-326), DEF-0096 (done: component paths), DEF-0201 (done: its test of a name ending "/" for touched()).

## Search before opening (rule 19 B5c)
Grep on docs/Deferred, pattern `resume_inputs|derived_read_set|derived read|context_compiler.*(/|folder)|deferred_touch` and `ending (in|with) "/"|ends with "/"|folder entry|"/" entr|trailing slash`. Files hit: DEF-0035 (closed by these records), DEF-0096, DEF-0097, DEF-0098, DEF-0116, DEF-0158, DEF-0166, DEF-0201, DEF-0221, DEF-0244 (all done or closed), DEF-0142 (open: the size of the touched field, another condition). No open item names this condition.
Entries ending "/" in docs/tasks: two multi-line Greps find a list entry ending "/" inside a read_set block in 27 contracts and inside a write_set block in none; the entries are not counted per key.

## Log
- 2026-12-22: opened (docs/runs/TASK-326-acceptance.md, D-11302).
- 2026-12-23 (session a8e50aac; decided by: decision agent (A41, A51), D-11327 (5) and D-11329): three points for the next task that changes context_compiler.py or base_inputs.py; points (2) and (3) moved from DEF-0142 at its closing. (1) context_compiler.py :42 to :44 says no bound is set and the size of a whole Work Order stays with DEF-0142, which is now closed; the new text: "no bound is set here; the launch refuses a Work Order over launcher.LAUNCH_WORK_ORDER_MAX characters (DEF-0142)". (2) A traced file at the root makes the compiler list the whole repository, which can pass the listing bounds; the compiler then refuses. (3) The field deferred_items has no budget and no bound of its own, so a task that touches many open items can pass the launch's bound and is refused. (2) and (3) fail closed, and `aieos launch` refuses before a session starts. Blocks v0.1: no for the three points.
- 2026-12-27 (session a8e50aac; TASK-356, docs/runs/TASK-356-acceptance.md; decided by: decision agent (A41, A51), D-11682): point (1) of the line of 2026-12-23 is done: context_compiler.py's words on the Work Order's bound now name the launch bound. Points (2) and (3), and the points on folder entries, remain. Status unchanged.
- 2026-12-31 (session 4f6b121c; TASK-385; decided by: decision agent (A41, A51), D-12052 and D-12059): base_inputs.py was changed, so points (2) and (3) of the entry of 2026-12-23 were due: a traced file at the root makes the compiler list the whole repository, and the field deferred_items has no budget. Neither was taken: both fail closed and need a design. They stay due with the next task that changes context_compiler.py or base_inputs.py. The points on folder entries were not taken either; in a project with risk rules of its own a write path that ends in "/" is now refused at the start. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision agent (A41, A51), D-12190; landed at D-12191): one word more for the next task that changes context_compiler.py: its docstring (:45) says "characters" of the bound of a Work Order, and the launch counts bytes of UTF-8 since TASK-398. For a text in ASCII both are the same. Due with points (2) and (3), at the latest with the first contract of task 6 of piece B. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; decided by: decision agent (A41, A51), D-12198): TASK-399 takes the word on the bound of a Work Order in the docstring of context_compiler.py. Points (2) and (3) of the entry of 2026-12-23 were due at the latest with the first contract of task 6 and are not taken there: both fail closed and need a design, and that contract has eight files. They are due with the second contract of task 6a, which changes base_inputs.py. Status and Blocks v0.1 are unchanged.
