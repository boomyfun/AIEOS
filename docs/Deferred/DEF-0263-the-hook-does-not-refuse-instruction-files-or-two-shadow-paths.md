# DEF-0263: the pre-tool hook does not refuse by name the files a tool reads as standing instructions, nor two shadow paths

- Status: done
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
- 2026-12-24 (session a8e50aac; docs/runs/TASK-337-acceptance.md; decided by: decision agent (A41, A51), D-11437, recorded under D-11439): done. TASK-337 is on main at e13dbee97bf312c96f1862e495922642f750a656, and main's CI read of that commit ended mismatches 0 (aieos-checks run 51490869913, aieos-native run 51490869945). The hook approves no edit of CLAUDE.md, CLAUDE.local.md, AGENTS.md, a root-level shadow of the MCP server's imports or a program file; claude_code_shell_allow.py's sentence is corrected. The judge compares the root by ASCII letter case only. A root-level git.exe is refused by the program endings; the reason stands in the contract's AC4, not in the docstring. No launched session has run with this hook.
- 2026-12-24 (session a8e50aac; decided by: decision agent (A41, A51), D-11440, D-11441, D-11451, recorded under D-11452): a probe in a scratch folder on build 2.1.334: a root-level python.vbs was not started (the controls left their markers); .js could not be tested here, because the user's own choice for .js is an app, and it is not called safe; no item is opened; no root-level python.js, git.js or node.js is created. The state of this item is unchanged (done).
