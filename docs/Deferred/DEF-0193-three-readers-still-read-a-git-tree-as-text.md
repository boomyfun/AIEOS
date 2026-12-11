# DEF-0193: Three readers still read a git tree as text, so a name that git quotes is not matched

- Status: closed (done; 2026-12-11, by the clean-up task TASK-284, the commit 70b3ddc9b05025bc8ae3cebf978afd571c43004a on main; the acceptance text docs/runs/TASK-284-acceptance.md, decided at D-10139; landed at D-10141)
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
- 2026-12-11 (session a8e50aac; TASK-284, task commit 70b3ddc9b05025bc8ae3cebf978afd571c43004a, accepted at D-10139 after the three reviews released at D-10136 and landed on main at D-10141, docs/runs/TASK-284-acceptance.md; decided by: decision agent (A41, A51), D-10139): closed as done. Done by TASK-284: none of the three readers refuses a read any more for the name of a sibling (AC3 to AC7); base_files reads each tree by cat-file -t and then cat-file tree and parses its raw bytes, checking the path-name form only for the names that list_paths lists; task_contract and claude_code_shell_allow decode a tree's text with surrogateescape, so "tree: tree text not UTF-8" is gone. Readers 2 and 3 still read the text of cat-file -p, so the title of this item stays true of them: a name that git quotes is a line that never equals a sought one (limit (d) of the acceptance); what is done is that such a name beside the sought one no longer makes them refuse. Kept as limits of the acceptance, none "Blocks v0.1: yes": base_files cannot read or list a path whose name is outside its path-name form (limit (b)), and no CI test reads a real tree that holds such a name (limit (a)). It counts toward batch 14's rise (revision 19's order, batch 13's being reached): 4 -> 3.
