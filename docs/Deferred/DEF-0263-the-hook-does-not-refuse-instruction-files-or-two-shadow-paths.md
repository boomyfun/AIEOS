# DEF-0263: the pre-tool hook does not refuse by name the files a tool reads as standing instructions, nor two shadow paths

- Status: open
- Opened: 2026-12-24 (session a8e50aac; docs/runs/TASK-336-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11419 (3), (4) and D-11422 (5), recorded under D-11424
- Decision group: A (a task on the hook, class high; it only narrows what the hook approves)
- Blocks v0.1: yes (a defect inside a check: a contract that names such a file would get an approved edit of standing instructions)
- Scheduled in: M8, the next task contract

## What
The hook's form checks (_plain_path in src/aieos_bootstrap/claude_code_pretool_hook.py) pass CLAUDE.local.md, AGENTS.md and the like when a contract names them. A root-level module or aieos_bootstrap folder can shadow the MCP server's module, and a git.exe at the root can be run by gitread; neither is stated in the docstring. claude_code_shell_allow.py :48-:49 says no policy file exists. The repair: refuse those names with tests and mutants, state the two paths, correct the sentence.

Until the repair no contract names such a file.

What goes wrong if it is not done: a launched session could change the standing instructions of a tool without the owner's prompt.

## Why deferred
TASK-336's write set and contract did not include these names, and its commit was already accepted as stated.

## Resume when
The next task contract is drafted.

## Depends on
Related: DEF-0261 (done, the source), TASK-336.

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `CLAUDE\.local|AGENTS\.md|git\.exe|shadow|standing instruction|_plain_path`: the only files hit are hit by "shadow" in the sense of the Go shadow or of another item's text (DEF-0063, 0107, 0118, 0138, 0139, 0142, 0149, 0163, 0227, 0242); no item names this condition.

## Log
- 2026-12-24: opened (D-11419 (4), D-11422 (5), recorded under D-11424).
