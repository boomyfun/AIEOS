# DEF-0179: a launched session is offered an "advisor" server tool with another model, which the recorded model cannot show

- Status: done
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-0030-m8-stage-8-the-def-0175-trial-observed-task-209-landed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8775 and the decision that approves the records commit
- Decision group: unknown (the starter's arguments and the runtime settings; a change of the settings file may meet a permission prompt, which is the owner's)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, with the analysis of DEF-0178

## What
In the transcript the runtime wrote for the one launch of TASK-209 (build 2.1.334, session fe688842-9266-4d36-bb42-09dfca7771aa), the request shapes the runtime sent (lines 18 and 30) offered a server tool of type advisor_20260301 with the model claude-opus-5-5, while the starter asked for claude-sonnet-5-5. By the worker's count it was not called in that session (no advisor message; the cost state's modelUsage names claude-sonnet-5-5 only). The decision agent could not separate "offered" from "called" with its own reading (D-8775).

If this is not done: a launched session can take another model's advice, and its commit would still be recorded with the one requested model (task.submitted requested_model; commit_models, DEF-0175), so a review by "another model" (specification 2 section 10 point 11) could be counted for a commit that the same model helped to make.

Not measured: whether the tool can be turned off by an option or a setting of the build; whether earlier launches were offered it; what a call would leave in the transcript.

## Why deferred
Found in the review of the trial; any change of the starter, its pins or the settings file is its own decision.

## Resume when
With the analysis of DEF-0178, and before commit_models is relied on for an other-model review.

## Depends on
DEF-0175; DEF-0178; DEF-0177 (the pinned build).

## Log
- 2026-12-05: opened, in the records commit of the TASK-209 trial.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51, A92), D-8805, D-8813 and the decision that approves the records commit): TASK-211 (a72ed103 on main) passes CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1 to the runtime; the documentation read says it disables the advisor tool; whether build 2.1.334 honours it is not shown. Closing needs a later launched trial's transcript. Still open and blocking.
- 2026-12-05 (session 3f15befe; TASK-211 on main at a72ed103 and the switches trial TASK-212, accepted at D-8833, landed at d92065f5, docs/runs/TASK-212-acceptance.md; decided by: decision agent (A41, A51), D-8832, D-8833 and the decision that approves the records commit): done. The starter passes CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1, and in the one launched session of TASK-212 on build 2.1.334 no request shape offered an advisor type (the TASK-209 session was offered advisor_20260301); the counting script was checked positive on the two earlier transcripts. Limit: one run, no second arm. Reopen if a later launched transcript offers an advisor tool.
