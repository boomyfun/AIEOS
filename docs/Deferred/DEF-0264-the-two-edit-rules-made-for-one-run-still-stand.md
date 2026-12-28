# DEF-0264: the two Edit rules made for one run still stand in the live settings file

- Status: open
- Opened: 2026-12-24 (session a8e50aac; docs/runs/TASK-336-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11422 (4), recorded under D-11424
- Decision group: owner act at the prompt (a change of the live settings file, master-plan.md :117, DM A73)
- Blocks v0.1: no (the two rules let two files be edited without a prompt; the hook still keeps a launched session to its write set, and no path of the zero-friction work needs their removal)
- Scheduled in: v0.2 or later (concept section 16), with the next task that moves the starter's settings pin: the file is held by hash in four places, so the two rules cannot be removed alone; the owner's yes is asked in that task

## What
DEF-0261 point 2, carried from DEF-0149: the two Edit rules (claude-settings.json :37, :38) were to be removed after the run they were made for, on the owner's typed word (step 5e). They still stand. While they stand, those two files do not depend on the hook's approval.

What goes wrong if it is not done: two files stay editable by a launched session without a prompt for longer than meant.

## Why deferred
Removing them changes the live settings file, which needs the owner's permission at the prompt.

## Resume when
A task moves the starter's settings pin (SETTINGS_SHA256), or a change of the live settings file is taken up.

## Depends on
Related: DEF-0261 (done), DEF-0149 and DEF-0146 (done, the sources).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `Edit rule|step 5e|claude-settings\.json`: four files hit, DEF-0261 (closed by the same records commit), DEF-0149, DEF-0146 and DEF-0140 (done). No open item names this condition.

## Log
- 2026-12-24: opened (D-11422 (4), recorded under D-11424).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (5) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "M8, before the M8 exit review, with the next change of the live settings file (an owner-kept act; master plan section 6 point (6) (g))"). The hash of the settings file stands in src/aieos_runtime/claude_starter.py :45 (checked at :112, so a changed file alone makes every launch refuse), in .github/workflows/aieos-checks.yml :1826 and in tests/unit/test_claude_starter.py :264, and the whole workflow is held by its hash in tests/integration/test_ci_step_forms.py :56. "Resume when" is changed with it. Status and Blocks v0.1 are unchanged.
