# DEF-0264: the two Edit rules made for one run still stand in the live settings file

- Status: open
- Opened: 2026-12-24 (session a8e50aac; docs/runs/TASK-336-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11422 (4), recorded under D-11424
- Decision group: owner act at the prompt (a change of the live settings file, master-plan.md :117, DM A73)
- Blocks v0.1: no (the two rules let two files be edited without a prompt; the hook still keeps a launched session to its write set, and no path of the zero-friction work needs their removal)
- Scheduled in: M8, before the M8 exit review, with the next change of the live settings file (an owner-kept act; master plan section 6 point (6) (g))

## What
DEF-0261 point 2, carried from DEF-0149: the two Edit rules (claude-settings.json :37, :38) were to be removed after the run they were made for, on the owner's typed word (step 5e). They still stand. While they stand, those two files do not depend on the hook's approval.

What goes wrong if it is not done: two files stay editable by a launched session without a prompt for longer than meant.

## Why deferred
Removing them changes the live settings file, which needs the owner's permission at the prompt.

## Resume when
A change of the live settings file is taken up, or the M8 exit review.

## Depends on
Related: DEF-0261 (done), DEF-0149 and DEF-0146 (done, the sources).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `Edit rule|step 5e|claude-settings\.json`: four files hit, DEF-0261 (closed by the same records commit), DEF-0149, DEF-0146 and DEF-0140 (done). No open item names this condition.

## Log
- 2026-12-24: opened (D-11422 (4), recorded under D-11424).
