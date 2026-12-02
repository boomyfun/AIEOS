# DEF-0164: row 4 must not be reached until the caller filters non-regular diff entries

- Status: open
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
