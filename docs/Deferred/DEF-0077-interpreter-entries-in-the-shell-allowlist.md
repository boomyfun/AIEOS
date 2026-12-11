# DEF-0077: interpreter entries in the Claude Code adapter's shell allowlist

- Status: open
- Opened: 2026-10-18 (session dfcb097a; decision D-1223)
- Deferred by: decision agent (A41), D-1223, after the way-2 re-review of TASK-061 (R5's ruling (b)).
- Decision group: A (an input to CC-2's contract); B for any install or setting.
- Blocks v0.1: no (open allowlist-entry kinds; the module states them as limits)
- Scheduled in: M8, the adapter, violation-path and Claude Code hook fix task (adapter, replay, violation, claude_code, claude_code_channel, claude_code_reads, claude_code_shell_allow, claude_code_read_hook, claude_code_store, claude_code_pretool_hook, task_contract, session_violation, mcp_server), before the M8 exit review

## What
- TASK-061's judge (src/aieos_bootstrap/claude_code.py) matches each simple command against the caller's allowlist (specification 5 section 11 point 6). An entry for a program that runs code (bash, sh, powershell, cmd, python, a script) admits whatever that code does, a push built from parts included; the module states this as a limit and cannot see inside the program.
- To decide in CC-2 (the channel and the hook entry): forbid bare interpreter entries in the allowlist the adapter is given, or admit them only with fixed arguments, and say how the allowlist is set and checked.

## Resume when
- With CC-2's scope, or the owner's word.

## Log
- 2026-10-18: opened (session dfcb097a; D-1223).
- 2026-10-18: added (session 3d8844e1; D-1231): besides interpreters, entries for git with any arguments (git -c with help.autocorrect, or a setting that runs a program), xargs, find with -exec and timeout admit whatever they run; CC-2 checks every entry against the safe set and refuses an entry holding any whitespace other than a space (TASK-061's split treats other Unicode whitespace in an entry as a space). TASK-062's outline takes this as its AC4 (D-1236).
- 2026-10-18: noted (session 89ad39be; D-1244, D-1247): TASK-062's allowlist form check refuses a minimum of first words, script suffixes and git forms (its AC4); names outside those lists that run code still pass and are named in the module's docstring: other interpreter names and versions (python3.12, pythonw, iex, Invoke-Expression, source, ".", wscript, cscript, mshta, bun), other script suffixes (".vbs", ".jar"), a name with a trailing dot or space, and git options after the subcommand (git log --output=); to be decided with the next allowlist contract.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass F batch 2, decision D-5268 (N5)): read in full; CC-2 is built and TASK-062's AC4 took a minimum (Log of 2026-10-18); names outside its lists that run code still pass (other interpreter names, script suffixes, names with a trailing dot or space, git options after the subcommand). State: open; Blocks v0.1: no (open allowlist-entry kinds; the module states them as limits); Scheduled in: M8, the adapter, violation-path and Claude Code hook fix task (adapter, replay, violation, claude_code, claude_code_channel, claude_code_reads, claude_code_shell_allow, claude_code_read_hook, claude_code_store, claude_code_pretool_hook, task_contract, session_violation, mcp_server), before the M8 exit review.
- 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a); decisions D-10250 and D-10254): the condition of this item is wider than interpreters. Verified by run (t286b/repro_A2.py): REPRO A2: WRONG verdict allow (concern shell, reason allowlist), no record, for "git checkout -- src/other.py" with write_set [docs/**] and allowlist [git checkout]. A shell command is admitted by an allowlist entry that matches the program and the first words (claude_code.py :345-349) and its arguments are not checked against the write set, so an entry such as 'git checkout' admits 'git checkout -- src/other.py' outside the write set; the module states that writes made by a shell command are not judged against the write set (claude_code.py :36-38) and the allowlist is the caller's (:13). Why Blocks stays no: the committed change is judged against the write set again by the evaluator's changed_paths and by G0 scope, and the hook is not placed in the runtime (DM A51 (4)); that reason holds fully only once the walk of the evaluator is fixed (the item opened for A3). Blocks v0.1: no (unchanged).
