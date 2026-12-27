# The result of the eighth real run of the AIEOS loop on the self-build: one correct task taken from launch to done, with its handoff

- Status: a dated record of what the eighth real run showed, written 2026-12-27 in session a8e50aac-87a1-4948-a7ea-3f7e99a12969 and approved by decision D-11745, decided by: decision agent (A41, A51). It is not an acceptance of any task and not by itself evidence for the v0.1 exit criterion (see R17).
- Path: docs/runs/eighth-real-run-result.md. It is a new file; docs/runs/eighth-real-run-pre-run-record.md is not changed.
- Reference: the pre-run record docs/runs/eighth-real-run-pre-run-record.md (called "the record" below).
- Implementer, both reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. TASK-361 was launched once. The session made the two changes the record's T2 asks for and recorded a handoff; the core wrote the handoff file. Both reviews passed the change. The governor decided NEEDS_REVIEW, next state IN_REVIEW; the decision agent accepted the task (D-11740); the second evaluation gave NEEDS_REVIEW, next state ACCEPTED. The evaluated commit went to main, `aieos done` gave "done TASK-361: done", the state commit holds the log lines and the handoff file, and the read-only step of the record's section 2 point 12 names that file as last_handoff.

## 2. What was run

R2. The pre-run record (D-11730), its push (D-11732), the contract and its approval as two state commits and their push (D-11733, D-11734), the survival probe (D-11735), the launch (D-11736).
R3. The launch: "work order: 37478 characters", run returned, end done, handoff written, capture done, submit submitted, commit fcf6bfa0dcb4e20e42a6f619260be888333849a7 on main's 781aa9ab53e39789ffe10d41166521135e08d8e6. The recovery at its start appended 68 observations.
R4. Tool calls, by distinct tool_use id: 9, of which 7 ran and 2 ended in an error. The two errors: the first Edit of DEF-0105 found two matches and changed nothing; the first handoff call was refused by the owner's text guard, did not run, and was sent again alone. The session used one Grep where the record's L3 expected a Read of each file, and two ToolSearch calls, which L3 does not name. No shell call and no change outside the write set.
R5. The session did not check the two new line numbers against docs/plan/master-plan.md, and said so in its handoff; the decision agent read lines 119 and 182 (D-11737, D-11740).
R6. The task branch and its CI (D-11737): runs 52079952699 and 52079952717, both success.
R7. The reviews (D-11738, D-11739): claude-opus-5-6 as aieos-decider and claude-haiku-5-5 as aieos-reviewer, each in its own session, in a new folder rv8 of the session scratchpad; no tool, no MCP server.

## 3. The review answers

R8. Decision-agent review: "passes"; GOV-004, GOV-005, OPS-002 "not violated". claude-haiku-5-5: "passes"; SEC-002, OPS-003 "not violated", with this remark on OPS-003: "The existing "yes" value is not in the diff, so whether it is measured cannot be judged from the diff alone." Each says no file was opened and no search run. Neither checked that lines 119 and 182 are the right targets, because the master plan was not given to them.

## 4. The outcome against the record

R9. Section 5, first evaluation (D-11739): NEEDS_REVIEW, IN_REVIEW; six "keeps its class by a held decision" and two "counts as agent_declared" findings; the command appended 13 events and its decision line; with the two held decisions recorded before it, 16 new log lines.
R10. The acceptance (D-11740): record held-acceptance-b17af3d81e7d82785ff36eb80a0243c9051d6d7d3f9558e2b5968cbbbb67a213-D-11740. Second evaluation: NEEDS_REVIEW, ACCEPTED; seven "keeps its class" and two "counts as agent_declared"; nothing uncovered; nothing appended by the command beyond its decision line.
R11. The landing (D-11741): main fast-forwarded to fcf6bfa0; main's runs 52083659251 and 52083659135, both success.
R12. `aieos done` (D-11742): one line, task.done, seq 732.
R13. The state commit (D-11743) e6c1ad1aa7e5bd19cb03abeff4c78d8bbd684e1b, 97 log lines and the handoff file, pushed (D-11744); main's runs 52085748783 and 52085748745, both success.
R14. Section 6, each line: a launched session made exactly the two changes and recorded a handoff (R3, R4); the core wrote the handoff file with the submitted commit (.aieos/handoffs/TASK-361-launch-7935f5d060ef05d68854045fda473c90.md, "commit" fcf6bfa0); the governor's two results were as section 2 states (R9, R10); the evaluated commit itself is on main (R11); `aieos done` gave DONE (R12); the state commit holds the handoff file (R13); the read-only step gives it as last_handoff, with no unfiled handoff (R15). No stop of section 6 occurred.
R15. The read-only step, at main e6c1ad1a: base_inputs.work_order_inputs gave no finding and last_handoff with the run's handoff file as its ref; base_inputs.unfiled_handoffs gave an empty list.

## 5. The 68 observations

R16. The 68 observations of the launch, with outcome "fail", are about older commits that reached main with a task trailer and without the launcher's fence; they are not about TASK-361 and cannot change its result (record L4). They are public with the state commit.

## 6. Limits and departures

R17. No decision.acceptance record of this run is relied upon, and none is cited for the v0.1 exit criterion, until the refusals of `aieos evaluate` that need the saved CI data or the reviews text are repeated (DEF-0137).
R18. The change is two line numbers. It shows the path from launch to done on a small correct task; it shows nothing about a wrong change (the seventh run showed that) or about a larger one. An abnormal end did not occur and was not tried.
R19. Departures and slips of process, as the decisions name them: repository files or records read several times in a way that a ruling given just before had excluded (D-11730); a scratch trial left seven stray files in the repository folder, moved out under D-11731; an incomplete report of scratch trials, and a guard refusal of a read followed by the read sent alone (D-11733); a turn-final reply without the paragraphs for the owner (D-11734); scratch work before the reading after a context compaction (D-11735); the recording, the acceptance and the second evaluation ran in one local chain, a departure that was asked for and that D-11740 granted; a refused first trial of the state commit (no no-reply identity in the clone) left unreported, and prints left out of a request (D-11742); a wrong count in a request, ten lines stated as one (D-11743); the read-only step of R15 was first run on the repository before it was released, although D-11744 had named it as not released; it wrote nothing and was run again under D-11745. Two stops that the decisions do not count as departures: a network time-out of the first fetch of the CI files, which were then fetched into a new folder (D-11739), and a scratch trial of the landing check that the compaction gate stopped and that was run again after the reading (D-11741). No departure changed a result.

## 7. What stays after the run

R20. The task branch task/TASK-361 stays. The freeze of the record's section 2 ran from the launch to the landing; after the landing only the state commit went on main before this page. The blocking lines of DEF-0095 and DEF-0105 are not changed by this page.
R21. Kept outside the repository, in the lasting folder of the session: eighth-run-launch (outputs, call list, new log lines, transcript, handoff file), eighth-run-reviews, eighth-run-eval-TASK-361, eighth-run-accept-TASK-361, eighth-run-done-TASK-361.
R22. The cost of the sessions was not read, and no figure is claimed.
