# DEF-0193: Three readers still read a git tree as text, so a name that git quotes is not matched

- Status: open
- Opened: 2026-12-08 (decision D-9531, at the supersession of TASK-249)
- Deferred by: decision agent (A41, A51), D-9531
- Decision group: A
- Blocks v0.1: no (a limit of readers that match a name exactly; the repository's own paths are plain ASCII today)
- Scheduled in: none; with the next change of one of the three readers

## What
DEF-0166 changes the file-mode check of the evaluation to read a tree as its raw bytes. Three other readers still read the text of "cat-file -p" of a tree, in which git writes a name with unusual bytes (non-ASCII while core.quotePath is on, a tab, a quote, a backslash) in C quotes:

1. src/aieos_bootstrap/base_files.py (_listing): a tree that holds a name outside its path-name form is refused as a whole, as that module states.
2. src/aieos_bootstrap/task_contract.py (_look).
3. src/aieos_bootstrap/claude_code_shell_allow.py (_entry, through the same form).

What readers 2 and 3 do with a quoted name beside the sought one was not measured when this item was opened.

If this is not done: a repository with such a name can have a read refused, or a quoted name not found, although the file is there.

## Why deferred
D-9531 keeps TASK-250 to the file-mode check of the evaluation.

## Resume when
With the next change of one of the three readers, or when a repository that AIEOS reads holds such a name.

## Depends on
Nothing.

## Log
- 2026-12-08: opened.
