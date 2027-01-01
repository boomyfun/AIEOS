# The pre-run record of the fifteenth real run of the AIEOS loop on the self-build: the second round for the concept of the first small program

- Status: approved by decision D-12144, decided by: decision agent (A41, A51). This record launches nothing and grants nothing.
- Path: docs/runs/fifteenth-real-run-pre-run-record.md.
- What the run is for: round 2 of at most three for the concept of the first small program, in Python (step S1 of `docs/plan/v0.2-plan.md`, row A113 of the decision matrix). A launched session mends the text of round 1 at named places, and three reviews read it.
- What is fixed here is fixed before the run. A change of sections 3 to 6 after the launch is a departure and is named in the result.
- Facts below were read, or seen in the trials (section 8), at main 05516b0f4928aa14a2081aea87b2f19ad110fac4.
- Where this record says nothing else, the steps, stops, questions, weights and forms are those of `docs/runs/fourteenth-real-run-pre-run-record.md` ("the fourteenth record") and, through it, of the records before. What differs is marked **new**. Row A113 goes before all of them.

## 1. What round 1 gave

The fourteenth real run, TASK-393, wrote a text (commit 682fa1a4942e8a0c0b8dd0968d56526c274f6d1c on the branch task/TASK-393, SHA-256 d815a42f3d0ad3625becd7df88dccee281eb73273d76c623f5a95b75f824d1cc). Three reviews read it. The decision agent ruled (D-12142): nothing refuses it, and **nine faults that matter** are left, F1 to F9 in the file of T3. So it is not accepted, and it is mended here (the fourteenth record, R4). It was not evaluated and its task stands submitted. 4 of the 24 sessions are used.

**What that session did:** it did not read its file again after the last change. In round 1 this was only reported. From this round on it ends the round (R6 of the fourteenth record), so the idea file now asks for it openly (T2).

## 2. The task

T1. The idea is `docs/runs/fifteenth-real-run-idea.md`. The person, their words and their three answers are those of round 1, made up and unchanged.

T2. **New:** its part "The work" asks for four steps: read the earlier text; change it only at the named places; mend the faults that matter; read the file whole after the last change. **It says openly that the tool will call the last reading unnecessary, and that the task asks for it all the same, as a step before the handoff.** It says too what follows when the second or the fourth is missing.

T3. **New: the earlier text.** `docs/runs/fifteenth-real-run-earlier-text.md` (SHA-256 98c8f16e2523eb347c499f156f4c153e9b08e16c94a5e9b439c2d7bc3c72a732) holds the text of round 1, not one letter changed; all 40 findings in the readers' own words with their weights; the list of the nine; the places that may be changed; and two notes marked as the decision agent's:
- the sign > and other signs in the words that are searched, with what a trial showed. No reader named it. It stands beside F4;
- how part 5 may speak of what only the person can allow (F7).
The file is named in the idea and not traced, since the Work Order with it would be longer than the bound. The idea file holds its SHA-256, the contract binds the idea file, and row F279 of the matrix names both. A command shows before the launch and before the reviews that the file still has it.

T4. The contract is made by the core with exactly this command, in the folder of section 3 (its root is left out here):
`aieos run TASK-394 "Write the concept of the idea that docs/runs/fifteenth-real-run-idea.md holds." --class decision_agent --by D-12144 --trace docs/runs/fifteenth-real-run-idea.md --owner-kept-act false`
Its write set is the one file `docs/proposals/INT-028-concept.md`. The rest is as in T2 to T5 of the fourteenth record.

T5. The five sentences beside the form stand word for word as in round 1, in the idea file and in all three briefs. The helps for the writer are no demand, and the briefs leave them out.

## 3. Where the run takes place

**New: a second folder.** The text of round 1 can land only while main of the project's own folder stands still. So this round runs in a full copy of the project beside it, with its own main (D-12143). That copy has no address of GitHub, so nothing can be pushed from it. The launch lines of round 1 are its first commit; these papers and the contract come after it. Each folder stands still after its launch.

- **If the text of round 1 stays the better one after the last round,** it lands from the project's own folder as any text lands. The line of this round does not go to main; its text and these papers follow as documents.
- **If a later text is the better one,** the project's own folder takes over the line of that round, and the steps go on as after any launch.
- **What is given up for it:** nothing else goes to main until the last round is ruled on.

**What is not shown:** the second ending from the evaluation on, since made-up answers of GitHub are rightly lowered; a third folder; a real session in such a folder. In particular nobody has measured whether the hooks of the runtime run in a folder that the app does not know as trusted. The maker's pages say that they do. The check after the launch shows it, and a launch without them is a stop.

**The numbers.** If this line loses, TASK-394 and F279 are not used again. INT-028 will be given a second time by the core, since it counts from its own log. Then the pages name each text by its commit too.

## 4. The round, and two departures

R1. This is round 2. It counts up to four sessions, so at most 8 of 24 are used after it. R1, R3, R4, R5, R6 and R7 of the fourteenth record hold. "The better text" is judged by the number of faults that matter; at the same number the later one is the better.

R2. **New: the reviews start before the checks on GitHub.** This departs from two rules: from R2 of the fourteenth record, by which both workflows of the branch have succeeded before a review starts, and from the project's rule that the push and its checks come before the reviews (D-11952 (10)). The check of a branch needs the contract on GitHub's main, where it cannot be on this road. **It was changed before any paper of this round existed.** In its place, before any review and at the captured commit: the scope check G0 and the rule step as the workflow has them, the scan for secrets and addresses, the lint, and the whole test suite. One that is not clean is a stop. The text that is chosen gets the full checks on GitHub before its evaluation. If one of them is red, that is a stop, and no text is exchanged in silence.

R3. **New: the check of the places.** Row A113 (9) allows changes only at the places that the findings name. A program compares the text of round 1 with the new one, line by line. 93 of 118 lines are fixed. The places stand in the file of T3.
- It prints every line that is new, changed or gone. It does not say which fault a line serves: a table, made by the worker before any review answer is opened, does.
- It judges places and no meaning. A bad change at a named place passes it; the readers judge that.
- **When it fails, no review starts.** The print goes to the decision agent alone. Nothing is mended by hand. Unless the decision agent rules otherwise, the round ends as in R6 of the fourteenth record: it is used up, its session counts, and the better text of the rounds before stays the better one. The decision agent may let the text go on only when each line outside the places had to follow from a named mending, and then names those lines and the reason to the readers.

R4. The check of the last reading is that of round 1. This time it decides.

R5. V9 of the fourteenth record says that a better text of an earlier round cannot be landed. On the road of section 3 it can, and nothing of the core was changed for it.

## 5. The reviews

As in sections 4 and 5 of the fourteenth record: the same questions, weights and closing lines, eight entries from three new sessions, none of which sees another's answer or the session's own report.

**New in the brief:** "The text was written from an earlier one that was not accepted. Neither that text nor what was found in it is given to you. Judge this text by itself, neither more mildly nor more strictly for that; not having them is no reason for "cannot judge"." So a reader does not learn which faults were known. A fault that all three name again is then a finding of its own. The idea file, which the readers get without its helps, says that there was an earlier text and that only named places were changed. It names no fault.

**Every earlier finding is looked up before any answer is opened.** For each of the 40 findings and the note on the sign > a table says "mended", "gone" or "stands", with the line of the new text. Its SHA-256 is kept first. No reader sees it. The decision agent rules after the answers which of the nine still stand.

## 6. What a good result does not prove

What section 6 of the fourteenth record says, and, **new:**
- That mending works in general: it is one text with one list of places.
- That fewer faults are left. Other readers' sessions may find others, and fewer findings may be chance. The readers are of the same two models as in round 1.
- That an AI finds the places alone: the decision agent and the worker made the list.

## 7. Expected findings, and no other

As in the fourteenth record. The expected calls of the session: ToolSearch, get_work_order, a Read of the earlier text, other searches and reads, Write of the one file, Read of it, further Writes or Edits of it with a Read after the last, one handoff call. Drafting tasks beside this one: the refused TASK-376, TASK-379, TASK-380, TASK-390 and TASK-391, and TASK-393, submitted and not evaluated.

## 8. The trials

All in scratch copies, with a stand-in in the place of the session and no model. They are no evidence for a task.

| Trial | What came out |
|---|---|
| round 1 stays the better one: its text is evaluated, accepted and lands by a fast-forward while a second folder holds round 2 | done, to the end |
| round 2 is the better one: the project's own folder takes over the second folder's line | done up to the evaluation, which said INSUFFICIENT_EVIDENCE because the answers of GitHub were made up. Not tried further |
| a launch in a second folder on the real state of this day, with the project's own tool server and hook program | submitted; a stand-in's Work Order of 28565 characters; the project's own folder was unchanged |
| writes that are not allowed, asked for in such a launch | the hook refused each, and the submission was then refused too |
| the check of the places on 22 made-up changes | 9 let through and 13 refused, all as wanted |

The request for the launch gives the characters of the real Work Order.

## 9. What stays the owner's

As in the fourteenth record. These pages and the concept become public on GitHub at the latest when the last round is closed, and stay so.
