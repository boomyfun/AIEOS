# DEF-0270: the risk rules do not class higher the files that only the list of `aieos run` guards

- Status: done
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
- 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision agent (A41, A51), D-12042): done: the parser that every reader of the risk rules calls (`rules_from_policy` in scope_reconcile.py) adds one rule that classes the files named under What critical, for this repository and for every project; the risk rules themselves are not changed. Shown by test_what_the_floor_raises_and_what_it_does_not_see (tests/unit/test_scope_reconcile.py), which tries each path, and by test_why_the_names_are_listed_under_this_repository_rules (tests/unit/test_cli_run.py), which now expects critical for docs/CODEOWNERS, docs/AGENTS.md and docs/.env. A comparison by script at five commits of main found no file that is there and no recorded start decision with another class. A limit: only `aieos run` finds these names in another letter case; the other readers compare letters as they are written (DEF-0271).
