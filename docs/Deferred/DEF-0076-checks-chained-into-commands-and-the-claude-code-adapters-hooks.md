# DEF-0076: checks chained into commands, and what the Claude Code adapter's hooks must expect

- Status: open
- Opened: 2026-10-17 (session 1947b313; decisions D-1200 Q4, D-1205 Q3)
- Deferred by: decision agent (A41), D-1200 Q4, after the owner's "đồng ý theo đề nghị" (:101).
- Decision group: A (inputs to a contract of M5); B for any install or setting.
- Blocks v0.1: no (inputs to the Claude Code adapter's channel; the live coverage is observed at the first real run)
- Scheduled in: v0.2 or later (concept section 16): findings for the design of hooks; that a hook may not fire for every tool stays a stated limit, and gate G0 reads the committed change (master plan section 6 point (6) (f))

## What
- The self-build's call form, which chained a check script into every Bash command, was refused twice by Claude Code's auto-mode safety classifier ("[Auto-Mode Bypass]", session 1947b313 :45, :56). The owner chose to run the check automatically before each command instead (way B, :103), now a PreToolUse hook.
- The question for the part of AIEOS that runs on users' machines (master-plan.md:69; specification 5 section 6): it must not chain checks into commands. As planned it uses hooks, which is the supported form, but the live session also showed:
  - installing hooks and changing settings needs the user's own permission at each step; the classifier refused a Write into the hooks folder in auto mode, and flagged reports that named settings;
  - a hook may not fire, or not refuse, for every tool: a PreToolUse hook with matcher "*" did not refuse a Read it was written to refuse, twice (decisions D-1202, D-1203); specification 5 line 80 already says a hook that does not fire neither refuses nor records, and point 8 (line 105) leaves the tool coverage to the first contract that builds the adapter.
- These are inputs to CC-2 (the channel and the hook entry) and CC-3 (install and measurement, the owner's), not decided here.

## Resume when
- With CC-2's scope, or the owner's word.

## Log
- 2026-10-17: opened (session 1947b313; D-1200, D-1202, D-1203, D-1205).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass F batch 2, decision D-5268 (N3)): read in full; CC-2 (the channel and the hook entry) is built (TASK-061 to TASK-079); specification 5 point 8 and the adapter contracts on tool coverage were not re-read in this pass (the lines DEF-0076 cites have moved); the open points are the live findings (installing hooks needs the user's permission; a hook may not fire for every tool). State: open; Blocks v0.1: no (inputs to the Claude Code adapter's channel; the live coverage is observed at the first real run); Scheduled in: the first real run (master-plan section 7).
- 2026-11-27 (session 228f426b; closure pass 1 of the deferred items, D-7443, D-7444; decided by: decision agent (A41, A51), D-7444): rescheduled: the event named before (the first real run) has passed. Closure pass 2 reads the item.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): moved from M8 to v0.2 or later: findings for the design of hooks; that a hook may not fire for every tool stays a stated limit, and gate G0 reads the committed change. No new finding; the item stays open.
