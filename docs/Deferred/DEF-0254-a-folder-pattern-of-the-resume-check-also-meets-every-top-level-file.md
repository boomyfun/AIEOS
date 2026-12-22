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
