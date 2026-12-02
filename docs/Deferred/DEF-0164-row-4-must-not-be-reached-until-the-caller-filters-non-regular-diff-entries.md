# DEF-0164: row 4 must not be reached until the caller filters non-regular diff entries

- Status: closed (2026-12-02, by the task TASK-192 on main at 9b6c9d23: the commits 8a6f4e27 and 9b6c9d23; the acceptance text docs/runs/TASK-192-acceptance.md, decided at D-8294; landed at D-8295)
- Opened: 2026-12-02 (../History/2026-12/2026-12-02-1400-m8-stage-8-task-190-genesis-v5-and-the-governor-landed-def-0132-step-2-done-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8245 C2 (f) and D-8251 C2 (the open limits of TASK-190)
- Decision group: A
- Blocks v0.1: yes (ruled by D-8252: concept line 949 lists "autonomy L1-L2" in v0.1, and L2 auto-accept must not rest on a diff whose entries the caller has not filtered)
- Scheduled in: M8, DEF-0132 step 3 or earlier; before any gate is set above L1

## What
The governor decides row 4 from a list of changed paths. A diff entry that is not a regular file (a symlink or a gitlink, that is a submodule) can name a path inside an open folder while the object it points to lies elsewhere. The code that builds the list from a diff (the caller) does not filter such entries, and the governor cannot see them. TASK-190 left this as an open limit (D-8245 C2 (f), D-8251 C2) because row 4 is unreachable while every gate is at L1 and auto-accept is false for all four classes.

If this is not done: a gate raised above L1 could auto-accept a change that holds a symlink or a gitlink.

## Why deferred
A different module (the caller) than the governor; not part of the contract of TASK-190 (D-8251: not carried by TASK-191).

## Resume when
Before any gate is set above L1, or when the policy chain (DEF-0132 step 3) is planned, whichever comes first.

## Depends on
TASK-190; DEF-0132; the code that builds the changed-path list.

## Log
- 2026-12-02: opened, in the records commit of TASK-190.
- 2026-12-02 (session bd47a24b; TASK-192, accepted at D-8294 by the decision agent (A41, A51; delegated, not an owner decision), tip commit 9b6c9d2305d918e8c5ca546f80c7c3d32b3e19d0, landed on main at D-8295 (main CI runs 46908742627 and 46908742205 success); records in docs/runs/TASK-192-acceptance.md and ../History/2026-12/2026-12-02-2200-m8-stage-8-task-192-the-changed-path-list-fails-closed-def-0164-landed-bd47a24b.md): closed. evaluation._changed_paths now checks the file mode of every changed path against the trees of the commit and of its first parent, read only through the existing form "cat-file -p <id>", and refuses a symlink, a gitlink, a folder, a path found in neither tree, a quoted or out-of-form tree line and a tree that cannot be read (reason git), and more than 512 object reads (reason bound); the governor, its pin, gitread.py and .github are unchanged. Known limit: a tree that holds a name that git quotes (a non-ASCII name, a tab, a quote, a backslash) refuses the task. The other points left are in DEF-0166. Row 4 is still unreachable for gov-AIEOS (no levels, no statuses are given); DEF-0132 step 3 remains.
