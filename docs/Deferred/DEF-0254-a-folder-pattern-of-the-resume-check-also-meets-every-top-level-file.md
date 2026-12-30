# DEF-0254: a folder pattern of the Resume Check also meets every top-level file

- Status: open
- Opened: 2026-12-22 (docs/runs/TASK-326-acceptance.md; review finding U1 of push 2 of TASK-326; D-11299 (4), D-11302)
- Deferred by: decision agent (A41, A51), D-11302 and D-11304
- Decision group: A
- Blocks v0.1: no (the wrong direction is a stop or a mark where none is needed, never a pass where one is needed)
- Scheduled in: v0.2 or later (concept section 16): specification 3 section 3 states this reading, and its wrong direction is an unneeded stop (master plan section 6 point (6) (g))

## What
resume_check reads a path or pattern with no "/" as "**/<name>" (DEF-0035 R2 b), so a changed top-level file such as README.md meets every pattern <folder>/**, and, since TASK-326, every folder entry "docs/" (read as docs/**). A task whose write-set or read-set holds such a pattern stops (STOP: scope invalid), continues with a mark, or is called stale for a change to a top-level file that is not in the folder. The over-match is older than TASK-326 for <folder>/** entries; TASK-326 widened it to "/" entries (the documented behaviour, pinned by a test).

## Why deferred
It is a change of behaviour (not allowed in a rule-22 fix), and the reading of a path with no "/" serves the patterns too (specification 3 section 3).

## Resume when
A task decides the reading of a changed path with no "/" against a folder pattern, states it in specification 3 and tests it, keeping the safe side.

## Depends on
TASK-326 (accepted, D-11302). Related: DEF-0035 R2 b.

## Search before opening (rule 19 B5c)
Grep on docs/Deferred, pattern `\*\*/|_parts|any folder|top-level|root file|repository root`. Hits: DEF-0035 (R2 b, the line that states the over-match; closed by these records), DEF-0096 (component paths, another condition), DEF-0100 (an intent entity at the repository root, another condition), DEF-0123, DEF-0138, DEF-0158, DEF-0200, DEF-0204, DEF-0206, DEF-0208, DEF-0226, DEF-0242 (top-level lines of the flow_limit reader or of budgets, not paths). No open item names this condition apart from DEF-0035.

## Log
- 2026-12-22: opened (docs/runs/TASK-326-acceptance.md, D-11302).
- 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12036): a new finding, made while task 3a of piece B was drafted: this reading costs more once the floor of specification 2 section 10b adds its critical rule to the rules of every project. The same holds for a write path, not only for a changed one: `_task_risk` compares each write path with the patterns of the rules by meet, so `main.py`, `index.html` or `README.md` at the root meets `.aieos/**` and is critical at the start check, and so does an entry with a wildcard, such as `app/**`, which may meet `**/.claude/**`. aieos run gives a file at the root the class of the project's own rule; it takes no entry with a wildcard, so that case comes from a contract written by hand. For this repository it is so today, by its rules R5 and R10. It fails closed: no runtime without a measurement may be leased such a task. But a small program whose files lie at the root of its project could then not be worked on by a session. Due before the first grant for a software task in another project, at the latest with task 4 of piece B: a way to name one file at the root, or a reading of a write path as the one path that it is, stated in specification 3 section 3 and tested. Until then a task of another project names files below a folder. Status and Blocks v0.1 are unchanged.
- 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision agent (A41, A51), D-12039 (4), D-12040 (5), D-12041 and D-12042): two new findings of the reviews of TASK-384, which go the other way than this item says ("never a pass where one is needed", and "It fails closed" in the entry before this one). (1) A write path with a wildcard in an earlier name, such as `d*/x.py`, can be low at the start check by a rule "docs/**", though it also stands for a program such as data/x.py that no rule names; no pattern of the floor meets it, and nothing says that a path has no rule. aieos run takes no such entry; it comes from a contract written by hand. Low work can be leased with no grant, so this is due before the first start of a session in another project: the contract of task 3b takes it as a criterion, or names the check that stops such an entry there. With the same date: an entry such as docs/../app/x.py is low there too, since the texts are compared; it names no path that Git holds, and aieos run refuses the form; what the hook does with it was not checked. (2) A file at the root named docs, with no ending, also a symbolic link or a submodule of that name, is low by a rule "docs/**", since "**" also stands for no name. Today only the start check's wide reading of a name without "/" stops it, which is the reading that this item is to change. So the task that changes that reading closes this in the same change; due before the first grant for a software task in another project, at the latest with task 4 of piece B. Both stand in the docstring of rules_from_policy and in a test. The acceptance page says that the contract of TASK-384 names the second nowhere, and that the contract's words "lets nothing through" are untrue for the first. Status and Blocks v0.1: no are unchanged: no start in another project goes through today, this repository cannot hold a file named docs beside its folder, and its contracts are approved with their paths read.
