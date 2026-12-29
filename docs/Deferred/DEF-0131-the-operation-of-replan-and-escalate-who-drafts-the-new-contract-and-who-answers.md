# DEF-0131: the operation of REPLAN and ESCALATE: who drafts the new contract version, who answers an escalation, and with what notice

- Status: open
- Opened: 2026-11-06 (../History/2026-11/2026-11-06-1701-m8-stage-8-the-decision-files-d5198-to-d5236-and-the-coverage-map-ce14b08a.md)
- Deferred by: decision agent (A41, A51), D-5246 (the gaps of the coverage map, D-5245)
- Decision group: A (self-build)
- Blocks v0.1: no (in v0.1 each session needs a launch and no session starts the next one, specification 7 line 51, so a task left blocked by ESCALATE or stopped waits for the next launch, which fails safe; the decisions themselves, concept line 943, are built)
- Scheduled in: v0.2 or later (concept section 16), a candidate for the first work of v0.2: no command writes a new version of an approved contract, a limit that the exit review tells the owner

## What
The Resume Check's decisions and their state effects are built: REPLAN gives one `task.stale`, and `task.replanned` "is appended later, when a new contract version is drafted; the Resume Check does not append it"; ESCALATE gives `task.blocked` with reason `escalate`, "unblocked only through an authority record that answers the escalation" (specification 3 section 10, lines 149 and 151). Not built or not settled: who drafts the new contract version after a REPLAN and appends `task.replanned`; who answers an escalation and how the person is told (a notice); what a session does after STOP or ESCALATE. The concept's loop (concept section 5.1, lines 255-258) shows CONTINUE, REPLAN and STOP/ESCALATE returning to the start of the loop.

## Why deferred
The coverage map (decisions D-5244 and D-5245) found the decisions built and the operation open; nothing in DEF-0059, DEF-0030 or the milestone reviews covers the drafting step or the notice. It needs a launched session to try, which is an owner act (A51 item (4)).

## Resume when
After the first real run (master-plan section 7) has shown how a REPLAN or an ESCALATE arises in practice, or when a task touches `launcher.py` or `execution.py` for this.

## Depends on
DEF-0059 (the limits of the execution path; its resume-when, the first caller of `execute`, has occurred); DEF-0030 point (i) (the READY to STALE difference, specification 3 line 156).

## Log
- 2026-11-06: opened (session ce14b08a; decisions D-5245, D-5246).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass F batch 3, decision D-5269): read in full; fields as written at opening (Blocks v0.1: no; Scheduled in: M8); the Resume-when event (after the first real run, or when a task touches launcher.py or execution.py for this) is not met: no first real run yet, and launcher.py was changed by TASK-115, 117 and 118 not for this. State: open; Blocks v0.1: no (in v0.1 each session needs a launch and no session starts the next one, specification 7 line 51, so a task left blocked by ESCALATE or stopped waits for the next launch, which fails safe; the decisions themselves, concept line 943, are built); Scheduled in: M8.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): stays in M8: master-plan.md :170 lists it as a gap of the loop with milestone M8, and it concerns the operation of the execution decisions that concept line 943 puts in v0.1; its Resume when is re-read at the second real run's acceptance. Schedule unchanged.
- 2026-12-23 (moved from DEF-0142 at its closing, D-11317 (8)): no core command revises an approved contract; a revision needs an executor script (writer.write_contract is create-only; nothing in src appends task.replanned).
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is changed: no command writes a new version of an approved contract, a limit that the exit review tells the owner. No new finding; the item stays open.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "the M8 exit review, which gives it its state and tells the owner the limit in plain words: no command writes a new version of an approved contract (master plan section 12, gap 1)"). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; ninth real run, docs/runs/ninth-real-run-result.md; decided by: decision agent (A41, A51), D-11955 and D-11956): a new finding: no command ends a refused task. TASK-376 stands in REWORK, a state from which the core leases a task (`execution.py` :154, `launcher.py` :433, `writer.py` :166). Tried in a scratch copy: `approve`, `reject`, `edit`, `accept` and `done` refuse it, `aieos tasks` lists it with eleven older ones, among them the planted wrong task TASK-332, and a start is granted again. An event `task.blocked`, appended by hand through the writer, takes it off the list and refuses the start, but no command writes it for a task that was given up, and nothing writes the event that would lift it. What goes wrong if it is not done: nothing today, since each launch is its own decision and nothing starts by itself; but a loop that picks the next task from that list would take a refused or a planted one. It belongs to piece D of docs/plan/v0.2-plan.md and is due before any loop picks a task by itself; the state in which a given-up task ends is a question for specification 1. Blocks v0.1: no, for the reason above. Status and Resume when are unchanged.
