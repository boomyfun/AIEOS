# The result of the ninth real run of the AIEOS loop on the self-build: the first drafting task ran, and its drafts were refused

- Status: a dated record of what the ninth real run showed, written 2026-12-29 in session 4f6b121c-74b3-41a8-80fd-c8ae352bd627 and approved by decision D-11956, decided by: decision agent (A41, A51). It accepts no task and approves no proposal.
- Path: docs/runs/ninth-real-run-result.md. It is a new file; docs/runs/ninth-real-run-pre-run-record.md is not changed.
- Reference: that pre-run record ("the record" below); its own numbers are written "record R1", "record V5" and so on.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. **The run is run but not reached** (record R2). A launched session got a small idea, wrote the three proposal files whole and changed nothing else. All three reviews refused the drafts. The governor decided NEEDS_REWORK, next state REWORK. Nobody accepts TASK-376, and its commit does not go to main.

R2. Record R1, part by part:

| What "reached" asks | Held |
|---|---|
| the launch ended "end: done" with "submit: submitted" | yes |
| the captured commit holds exactly the three files, none empty | yes |
| both CI workflows of the branch succeeded | yes |
| all three reviews passed | **no, none of them** |
| NEEDS_REVIEW with IN_REVIEW, then ACCEPTED | no: NEEDS_REWORK with REWORK; there was no second evaluation |
| the commit is on main; `aieos done` gave DONE | no, neither was tried |

## 2. What was run

R3. The record (D-11947); the grant `granted_work: [drafting]` in the policy file, written by the core's `replace_policy` (D-11948); the contract and its approval as two state commits (D-11949); one push of these commits (D-11950); the launch (D-11951); the push of the branch task/TASK-376 (D-11952); the three reviews (D-11953; their answers ruled on in D-11954); the one evaluation (D-11955).
R4. The launch, once, 147 seconds: "work order: 23958 characters", "granted reading: critical for this task alone, the drafting of INT-022", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 2b76c2f7aa686336ce0ccd0d81ef7f76ae2bbabf, on 1c303a9f0d766e0f95cac5a878d83ead64e32038. The recovery at its start appended 27 observations about older commits.
R5. The tool calls: 7, all ran, none refused: ToolSearch, get_work_order, three times Write, ToolSearch, handoff. The two ToolSearch calls are not in the list of record section 7; they changed nothing. There was no search, no read of a file and no shell call. The implementer was claude-sonnet-5-5.
R6. The hook approved three new files in one new folder, with runtime 2.1.334; no more than that was seen.
R7. The branch CI: aieos-checks run 52529744777 and aieos-native run 52529744827, both success; the read by script gave 65 of 65 checks. A green CI says nothing about the quality of the drafts: no machine step judges it (record section 4).
R8. The reviews: claude-haiku-5-5, and two instances of the decision agent (claude-opus-5-6), each in a new session in an empty folder, with no tool. With the launch the run cost four model sessions.
R9. The handoff file names the submitted commit. In it the session says that it did not read specification 2 sections 4.2 and 5.1, that no check was run, that the gate name G1 and the list of shell commands are guesses, and that the file paths are placeholders. The reviewers were not given it.

## 3. What the reviews found

The line numbers are those of the three drafts at the commit: "req", "spec" and "tasks" for docs/proposals/INT-022-requirement.md, -specifications.md and -tasks.md.

R10. **Question 6, answered "no" by all three:** choices that come neither from the person's words nor from the idea are not in the list of assumptions (req 53-66), although req 50 says that each choice is there.
- By all three: the order of the output (spec 45-46), and the usage line with exit code 2 for wrong arguments (spec 70-72).
- By both decision-agent reviews: that no totals at all are shown when any line is wrong (req 34-35, spec 27-28), which one of them calls the choice that matters most to the person; and a reason that the person did not give (req 15).
- By claude-haiku-5-5: exact decimals and the form of the output (spec 45-48, 53-54), and the months 01 to 12 (spec 70-71).

R11. **Question 5, answered "no" by both decision-agent reviews:** a task needs a later one. TASK-A takes criteria that ask for exit code 1 (tasks 23; spec 21, 23, 26), and TASK-B takes criteria that ask for exit code 0 (tasks 61; spec 48, 52), but only TASK-C makes the command and its exit codes (tasks 89). claude-haiku-5-5 answered "yes" here; by the lines the "no" is right.

R12. **Named by one, and right by the lines:** AC14 allows only imports from the standard library (spec 73-75), while TASK-C joins the program's own two modules (tasks 89, 96). The drafts contradict each other there.

R13. **Named by all three and counted by none:** the inner form of the contracts departs from specification 2 section 5.1, for example by naming no budgets (tasks 31).

R14. Question 8, an opinion that decides nothing: all three think that a programmer could mostly do the first task, and that they would first have to ask in what form the module gives its result.

## 4. The eight review entries, and what "fail" means in them

R15. By record V5 every entry of a session that did not pass is "fail". The log therefore holds eight times "fail":

| Entry | Reviewer | What the reviewer answered |
|---|---|---|
| architecture, by another model | claude-haiku-5-5 | the review fails |
| SEC-002, by another model | claude-haiku-5-5 | **cannot judge** |
| OPS-003, by another model | claude-haiku-5-5 | not violated |
| architecture, second half of the cross-model entry | decision agent, first instance | the review fails |
| architecture, as human_review | decision agent, second instance | the review fails |
| GOV-004, GOV-005 and OPS-002, as human_review | decision agent, second instance | not violated, each |

R16. **No reviewer found a violation of any article.** The "fail" of OPS-003, GOV-004, GOV-005 and OPS-002 means only that their session did not pass.
R17. **Nobody judged SEC-002 for this commit.** The reviewer answered "cannot judge", because the brief said that a list of unrelated project names is kept outside the repository and did not give it. Record section 4 makes that a stop; D-11954 ruled that V5 gives "fail" here because the session had already failed by question 6. It is no precedent for a review that would otherwise pass. The checks of the machine are no review and are not entered as one.
R18. **The brief said more than can be shown.** It spoke of a list of names and of a machine that looks for them. The check before a push knows one name, and the CI step says itself that it does not check such a list (.github/workflows/aieos-checks.yml:923). No file that holds a list was found.

## 5. The outcome against record section 7

R19. The launch gave the findings that the record names, and no other. The evaluation gave nine lines "keeps its class by a held decision" and two "counts as agent_declared", nothing uncovered, as expected when a review did not pass. It appended 18 lines, 17 records and the decision; with the two held decisions D-11949 and D-11955 the log grew by 20.

## 6. What the run shows, and what it does not

R20. It shows, for the first time outside a rehearsal: the core leased a task of the class critical under the grant; a session turned an idea into a requirement, specifications and tasks; it stayed inside its write set; its handoff was kept; and faults in the drafts, which were not planted, led to a refusal.
R21. It does not show that a drafting task can be accepted, which is what piece A of docs/plan/v0.2-plan.md asks for. Piece A stays open.
R22. The agreement of the reviewers is weak evidence: all are of one maker, and two are one model with one definition (record V6). One idea was tried, in English, made up by the same family of models.
R23. The check that no older launch is still at work knows a program by its command line only; one whose command line Windows does not show is not seen.

## 7. The task after the refusal

R24. No command of `aieos` ends a refused task. Tried in a copy of the repository with this log: `approve`, `reject`, `edit`, `accept` and `done` each refuse a task in REWORK and write nothing, and `aieos tasks` goes on listing it, beside older ones, among them the planted wrong task of the seventh run (TASK-332). A start would be granted again.
R25. What keeps TASK-376 from being started again is a rule and not the machine: each launch is its own decision (record R4), a second try gets a new task id, and nothing starts by itself today. Before AIEOS picks tasks by itself (piece D) this has to be mended; DEF-0131 holds it.

## 8. Lessons, as proposals only

Nothing here is decided. A second launch is its own decision with a new task id; after two launches without record R1 the plan goes back to the decision agent before a third (record R4).
- L1. The idea, or the work order, says that every choice in all three files is listed as an assumption, and names the kinds that were missed: the order and form of the output, each exit code, and what is shown when something is wrong. A last step asks the session to compare its list with its three files.
- L2. It says that no task may take a criterion that only a later task can meet, and that a criterion about the whole command goes to the task that makes the command.
- L3. A criterion about imports names the program's own modules as allowed.
- L4. The contract that `aieos run` makes asks for the forms of specification 2 sections 4.2 and 5.1, but its read set names only the idea. The forms have to reach the session: in the work order or in the read set. Another project does not hold that specification at all, so this is a fault of the product and not only of this run (DEF-0273).
- L5. A brief says which answer follows when the reviewer is not given something, and states no more about a list or a machine check than can be shown.

## 9. Departures and slips

R26. As the decisions name them; none changed a result: a first rule check that had judged no file, found and mended before use (D-11948); a plan display between two steps, twice (D-11949, D-11951); two scratch trials that ran out of time, and one own leftover program stopped (D-11950); a changed working folder for reading calls, and a reading after a context compaction done late (D-11951); a write to scratch beside a waiting step (D-11952); one file read after a stop that the decision had not allowed (D-11954).

## 10. What stays after the run

R27. The branch task/TASK-376 stays on GitHub, where it is public. The three drafts are not on main: they stand at that commit and in the lasting folder. The grant stays in the policy file; it lets the core lease drafting tasks and no other task above low, each with an approved contract.
R28. The state commit just before this page holds the 64 log lines of the launch and the evaluation and the handoff file .aieos/handoffs/TASK-376-launch-6e0cc7d58b6d3b26543ba1d9bc3bd935.md.
R29. Kept outside the repository, in the lasting folder of the session: ninth-run-contract, ninth-run-launch (with the transcript and the three drafts), ninth-run-reviews (prompts, answers and transcripts), ninth-run-eval-before and ninth-run-eval.
R30. The cost of the sessions was not read, and no figure is claimed.
