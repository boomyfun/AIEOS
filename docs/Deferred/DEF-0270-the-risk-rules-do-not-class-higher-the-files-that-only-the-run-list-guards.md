# DEF-0270: the risk rules do not class higher the files that only the list of `aieos run` guards

- Status: open
- Opened: 2026-12-26 (session a8e50aac; docs/runs/TASK-347-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11562 (2) and D-11569
- Decision group: A (the repository's risk rules)
- Blocks v0.1: no (the list of `aieos run` refuses these files; the question is a second guard)
- Scheduled in: v0.2 or later (concept section 16): a second guard, while the first one stands; a change of the risk rules is its own decision

## What
Rule R1 of this repository's risk rules ("docs/**" and "*.md") classes low some files that carry an act the owner keeps: CLAUDE.local.md and AGENTS.md in any folder that no higher rule names, and, where they lie under docs/, .mcp.json, a folder .claude, CODEOWNERS, .env files and plugin manifests. At the root the files of the second group that no rule names get no class. `aieos run` refuses all of them by its list (TASK-347); for those classed low, nothing in the risk rules makes a change of them more than low. The question is whether the risk rules should class them higher.

## Why deferred
It is a decision on the risk rules, not on code; TASK-347's write set does not hold them.

## Resume when
The risk rules are revised.

## Depends on
Related: DEF-0117 (done at TASK-347), DEF-0269.

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `CLAUDE\.local|AGENTS\.md|\.mcp\.json|CODEOWNERS|claude-plugin`: 3 files, DEF-0005 (the measurement protocol), DEF-0167 (no CODEOWNERS file and no ruleset) and DEF-0263 (done; the hook). No open item asks whether the risk rules should class these files higher.

## Log
- 2026-12-26: opened (D-11569).
- 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12034): the question is answered in the text: the floor of specification 2 section 10b (revision 62) makes the files named under What critical for every project, this repository included, by one rule that the core adds; the risk rules themselves are not changed. By a trial it changes the class of no file that is here today and of none of the 27 recorded start decisions that name a commit and a runtime. Not built: task 3a of piece B builds it, and this item is closed with that task's acceptance. Status and Blocks v0.1 are unchanged.
