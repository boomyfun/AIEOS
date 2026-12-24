# DEF-0258: the launch measures the Work Order with its own source tree, and the session's server may load another

- Status: done
- Opened: 2026-12-23 (docs/runs/TASK-329-acceptance.md; review finding R2 U2 of push 2b of TASK-329; D-11327 (4))
- Deferred by: decision agent (A41, A51), D-11327
- Decision group: A (a check of the product)
- Blocks v0.1: no (the wrong result lets a session start that then cannot read its Work Order and does no work; no wrong change can pass; it happens only when a launch runs from another tree than the one the server loads)
- Scheduled in: M8, before its exit review: the next task that changes src/aieos_bootstrap/launcher.py or src/aieos_bootstrap/mcp_server.py (master plan section 6 point (6) (g): it can make the launch's check give a wrong result)

## What
`aieos launch` compiles and measures the Work Order with the aieos_bootstrap of the launching process (launcher.py, launch_outside's work_order). The launched session's MCP server is started by the runtime's MCP file (C:\Users\Admin\AIEOS-runtime\claude-mcp.json), which loads E:/AIEOS/src. When the two trees differ (a launch run from a clone or a worktree), the measured text is not the text the session gets, and a Work Order over the bound can pass the check. The docstring of launch_outside says the text is the one a session would get and does not name this condition.

Shown by reading, not by a run.

## Why deferred
Rule 22 gives a task one fix round, and TASK-329's was used when the second review found this. The condition below covers every real run until then.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/launcher.py or src/aieos_bootstrap/mcp_server.py.

## Depends on
TASK-329 (accepted, D-11327). Related: DEF-0142 (closed by TASK-329).

## Until it is fixed
The pre-run record and the launch request of every real run show by a command that the launch runs from E:/AIEOS/src, with that tree clean at main (D-11327 (4)).

## Search before opening (rule 19 B5c)
Grep pattern "PYTHONPATH|E:/AIEOS/src|source tree|claude-mcp|ran_from" in docs/Deferred: DEF-0138 :19 (PYTHONPATH), DEF-0140 :13 (claude-mcp). Neither is about the tree the launch measures with.

## Log
- 2026-12-23: opened (docs/runs/TASK-329-acceptance.md, D-11327).
- 2026-12-24 (session a8e50aac; docs/runs/TASK-339-acceptance.md; decided by: decision agent (A41, A51), D-11459, landed by D-11460, recorded under D-11463): done (AC3). The entry line refuses a launch that would measure the Work Order in another source tree than the one the session's server loads. TASK-339 is on main at a2567e4aa668c94fa5fcb19f7419dd66e7926d51, and main's CI read of that commit ended mismatches 0 (aieos-checks run 51567001654, aieos-native run 51567001460). No launch has used the new code. What the check cannot see is in the contract's KNOWN LIMITS (3) to (7).
