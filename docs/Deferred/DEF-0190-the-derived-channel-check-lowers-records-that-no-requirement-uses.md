# DEF-0190: the derived-channel check lowers records that no requirement uses, the core's own evaluation manifest among them, and the run record's stop wording covers every record

- Status: open
- Opened: 2026-12-07 (decision D-9269)
- Deferred by: decision agent (A41, A51), D-9269 (C5)
- Decision group: A (a checker and a run record within the self-build).
- Blocks v0.1: no (proposed: none of the three records met or failed a requirement or a gate of the decision of TASK-233)
- Scheduled in: v0.2 or later, or before a requirement of the profile reads a deterministic_tool_local record or an approval record, whichever comes first

## What
The evaluation of TASK-233 (second real run, 2026-12-07) returned NEEDS_REWORK with three findings "channel: record <id> counts as agent_declared: ...", each on a record that no requirement uses:
1. The evaluation_manifest record that the same `aieos evaluate` run wrote (recorder "aieos cli evaluate"): "the core did not write it and no pinned check derived it". The core does not recognise its own manifest record.
2. The observed read-set record that the launch wrote: the same text.
3. The contract approval record: "(A) the decision named by decision_ref is not among the decisions the core holds". The approving decision (class decision_agent) is never recorded with `aieos decision record`, so every such approval record is lowered at evaluation.
The code is src/aieos_bootstrap/evaluation.py (the derived-channel check between the kept records and the governor).
The pre-run record of the second real run (docs/runs/second-real-run-pre-run-record.md, A4) names the finding form "counts as agent_declared" as unexpected without saying "review record", so the run stopped on findings that every evaluation of a launched task produces.

If this is not done: every real evaluation of a launched task gives these findings, a reader cannot tell a lowered review from noise, and a later requirement that reads an approval record or a manifest would find it lowered.

## Why deferred
D-9269: the findings did not change the decision; a change of the code during the run would need a revision of the run record and new task ids.

## Resume when
A requirement of the profile reads a deterministic_tool_local record or an approval record, or a task changes the derived-channel check or the facts it reads.

## Depends on
DEF-0137 (the refusals of `aieos evaluate` that the replay does not repeat); DEF-0051 (the derived channel).

## Log
- 2026-12-07: drafted after the evaluation of TASK-233 (decision D-9269).
- 2026-12-07 (D-9277 and the decision that approves that record): settled for the third real run by its pre-run record (docs/runs/third-real-run-pre-run-record.md, E2 to E4), with no change of code: the two forms on the manifest and the read set are named as expected, and the contract approval decision is recorded as a held decision before each evaluation. The item stays open and does not block v0.1.
