# DEF-0178: a launched session is given the user's auto memory, the git status and the user's e-mail address besides the Work Order

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-2040-m8-stage-8-the-def-0175-trial-launch-did-no-work-def-0178-opened-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8736 and the decision that approves the records commit
- Decision group: unknown (the starter's arguments and the runtime settings; a change of the settings file may meet a permission prompt, which is the owner's)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, to be analysed before the next launched trial is read as evidence

## What
Observed in the transcript that the runtime itself wrote for the one launch of TASK-207 (build 2.1.334, session 18e722ee-b38b-42df-b220-95bd5522e969 in the user's .claude/projects folder; sha256 077d2ec972ca36ba4e461f96cc10f62d537cea6e2fe8d1c92876b26deb14dbb7; 47 lines; read only, no content copied here):
- line 4: the prompt is the starter's PROMPT;
- line 12: an attachment of type "instructions" with one file, the worker's auto memory index (MEMORY.md, type AutoMem);
- line 13: an attachment of type "session_context" with the git status of the repository and the user's e-mail address;
- the session's final text spoke of the worker's working rules and of the modified event log, which neither the prompt nor the tool's answer holds.

The session is therefore not given only the Work Order. The starter passes no option that limits the user, project and local settings or the memory (claude_starter.py; docs/runs/first-real-run-pre-run-record.md says of an earlier form that those settings load).

Not measured: whether the session can read the other memory files; whether an option or a setting of the build turns these attachments off; whether any earlier launch was given the same.

If this is not done: a launched session can act on rules and notes that are not in its contract, and a trial of the runtime is not a clean observation of what the Work Order alone does.

## Why deferred
Found in the review of the failed trial; the first blocker is DEF-0142, and any change of the starter, its pins or the settings file is its own decision.

## Resume when
After the DEF-0142 fix is planned, and before the next launched trial is read as evidence.

## Depends on
DEF-0142; DEF-0175; DEF-0177 (the pinned build); specification 6 (the Work Order).

## Log
- 2026-12-04: opened, in the records commit of the failed DEF-0175 trial.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8775 and the decision that approves the records commit): analysed for the TASK-209 launch before it was read as evidence, from the runtime's own transcript (build 2.1.334, session fe688842-9266-4d36-bb42-09dfca7771aa; sha256 551bc3e8618e4ef0397bdd8f08f636520855a8a8416474eb53041e152aafc619; 73 lines; no content copied here): (1) the session was again given an "instructions" attachment holding the worker's auto memory index and a "session_context" attachment with the git status and the user's e-mail address; (2) it answered in Vietnamese although the prompt, the contract and the task document are English and ask for none, so the memory index changed its behaviour; (3) its tool calls were ToolSearch, get_work_order, Read, Edit and Read, with no memory file read; the one changed line is the line the task document gives, so no effect on the change itself was found; (4) it was offered a server tool "advisor" with another model (DEF-0179); (5) the app's "silent turn" reminder was injected into it. Still open and blocking.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51, A92), D-8805, D-8806, D-8813 and the decision that approves the records commit): TASK-211 (a72ed103 on main) passes CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 to the runtime for the memory index; its effect on build 2.1.334 is not shown. Not set, and why (D-8806): CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS (documented to remove the built-in commit and pull-request instructions besides the git status snapshot: wider than the part), CLAUDE_CODE_USER_EMAIL (undocumented), CLAUDE_CODE_DISABLE_CLAUDE_MDS (stops the repository's own CLAUDE.md). The git status and e-mail parts stay open; closing needs a later launched trial's transcript. Still open and blocking.
- 2026-12-05 (session 3f15befe; the switches trial TASK-212, docs/runs/TASK-212-acceptance.md; decided by: decision agent (A41, A51), D-8832, D-8833 and the decision that approves the records commit): the memory-index part is shown for one run: with CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 the launched session got no AutoMem attachment, no attachment naming MEMORY.md and made no memory-folder call, and the memory folder was unchanged (one run on build 2.1.334, no second arm). The session_context attachment still holds the git status and the user's e-mail address, and the session saw the user's agent definitions (DEF-0180). Still open and blocking for those parts.
