# DEF-0269: the write path `docs`, without a folder, is not refused, and no test calls the single template with several paths

- Status: open
- Opened: 2026-12-26 (session a8e50aac; docs/runs/TASK-347-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11568 and D-11569
- Decision group: A (code in src and a test)
- Blocks v0.1: no (the entry covers only files named exactly docs; the repository has none; main behaved the same before TASK-347)
- Scheduled in: v0.2 or later (concept section 16), with the next task that changes _run_kept_path or _run_contract in src/aieos_bootstrap/launcher.py: the repository has no such file

## What
Under this repository's own risk rules the write path `docs`, without a folder, is classed low and _run_kept_path does not refuse it, so `aieos run` can write a single task for it that ends owner_kept_act: false. The entry covers files named exactly docs in any folder, also under .github/, .claude/ and the measurements folder. The root of the case: governor.matches lets a trailing "**" take no name, the matcher of the write set (conformance.path_matches) does not.

Also: no test calls the template for a single task with a write set of several paths, so a change from "all" to "any" there would pass the tests.

## Why deferred
The case needs a file that does not exist; a mend would have cost another suite and two more reviews of TASK-347.

## Resume when
A task changes _run_kept_path or _run_contract.

## Depends on
Related: DEF-0117 (done at TASK-347, its source).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `_run_kept_path|_run_contract|path_matches|governor\.matches`: 2 files, DEF-0057 (its point is the recursion of governor.matches, not this case) and DEF-0072 (another matter). No open item names this condition.

## Log
- 2026-12-26: opened (D-11569).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "the next task that changes _run_kept_path or _run_contract in src/aieos_bootstrap/launcher.py"). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-30 (session 4f6b121c; TASK-378, docs/runs/TASK-378-acceptance.md; decided by: decision agent (A41, A51), D-11964 and D-11969; landed at D-11970): the event of "Scheduled in" came, since TASK-378 changed _run_contract, and the item was not taken: only the one name of a drafting task and a value for its text changed there, while both points of this item concern a single task. It stays open for the start of piece C, which designs the contract of a slip. No new finding. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; TASK-401, docs/runs/TASK-401-acceptance.md; decided by: decision agent (A41, A51), D-12220; landed at D-12221): the harm named here is smaller since TASK-401. Under "What" stands that the write path docs covers files named exactly docs in any folder, also under .github/ and .claude/. For the judge of a session's writes, the capture and the scope drift it is now the one file docs at the root. The scope step of the CI still takes the name in any folder (DEF-0254). `aieos run` still does not refuse that path, and no test calls the template for a single task with several paths, so both points stay open. Status, Blocks v0.1 and Resume when are unchanged.
