# The result of the tenth real run of the AIEOS loop on the self-build: a session wrote one concept from an idea, and it was refused

- Status: a dated record of what the tenth real run showed, written 2026-12-30 in session 4f6b121c-74b3-41a8-80fd-c8ae352bd627 and approved by decision D-11981, decided by: decision agent (A41, A51). It accepts no task and approves no concept.
- Path: docs/runs/tenth-real-run-result.md. It is a new file; docs/runs/tenth-real-run-pre-run-record.md is not changed.
- Reference: that pre-run record ("the record" below); its own numbers are written "record R1", "record V5" and so on.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. **The run is run but not reached** (record R2). A launched session got a small idea in Vietnamese, wrote one concept in plain words and changed nothing else. All three reviews refused the concept. The governor decided NEEDS_REWORK, next state REWORK. Nobody accepts TASK-379, and its commit does not go to main. It is the second launch of piece A without an accepted task.

R2. Record R1, part by part:

| What "reached" asks | Held |
|---|---|
| the launch ended "end: done" with "submit: submitted" | yes |
| the captured commit holds exactly the one file, not empty | yes |
| the core's own reader of a requirement reads its front matter | yes |
| a script finds all the person's words in it, unchanged | yes |
| both CI workflows of the branch succeeded | yes |
| all three reviews passed | **no, none of them** |
| NEEDS_REVIEW with IN_REVIEW, then ACCEPTED | no: NEEDS_REWORK with REWORK; there was no second evaluation |
| the commit is on main; `aieos done` gave DONE | no, neither was tried |

## 2. What was run

R3. The idea and the record (D-11974); the contract and its approval as two state commits (D-11975); one push of these commits (D-11976); the launch (D-11977); the push of the branch task/TASK-379 (D-11978); the three reviews (D-11979); the use of their answers and the one evaluation (D-11980).
R4. The launch, once, 178 seconds: "work order: 27153 characters", "granted reading: critical for this task alone, the drafting of INT-023", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 078f8eb53ee0bfd26b060d44dfea303660538769, on 0a12a99930cd16b89ff9da38419a4e7856de7143. The recovery at its start appended one observation about an older commit.
R5. The tool calls: 8, of which 7 ran: ToolSearch, get_work_order, Write, twice Edit, ToolSearch, handoff. There was no search, no read of a file and no shell call. The implementer was claude-sonnet-5-5.
R6. One call was refused before it ran: the first handoff call shared its message with a sentence, and a hook of the owner's machine refuses that. The session sent the call again alone, and it ran once. So this hook, which is no part of AIEOS, also binds a launched session. Record R3 stops at a refused call that ran; this one did not run.
R7. The letters outside the English alphabet came to the session as codes (`\u` and four characters) inside the work order, and it wrote them out as letters. It did not open the idea file. In this one run the codes did no harm to the quoted words; no more than that was seen.
R8. The branch CI: aieos-checks run 52600897990 and aieos-native run 52600898243, both success; the read by script gave 63 of 63 checks. A green CI says nothing about the quality of the concept: no machine step judges it (record section 4).
R9. The reviews: claude-haiku-5-5, and two instances of the decision agent (claude-opus-5-6), each in a new session in an empty folder, with no tool. With the launch the run cost four model sessions.
R10. The handoff file names the submitted commit. In it the session says that no check was run, that the list of choices may still miss one that is hidden in an example, and that some sentences may use words that a person who does not write code finds odd. The reviewers were not given it. Both came true (section 3).

## 3. What the reviews found

The line numbers are those of docs/proposals/INT-023-concept.md at the commit. "All three" counts claude-haiku-5-5 and both instances of the decision agent ("the two").

R11. **The answers.** Q1 (the frame, the person's words) and Q7 (no approval, no permission): "yes" by all three. Q3, Q4 and Q5: "no" by all three. Q2 and Q6: "yes" by claude-haiku-5-5, "no" by the two.

R12. **Question 3, what is wrong, empty or missing.**
- By all three: nothing says what the person sees when an entry cannot be saved. Line 66 names only a ledger that is damaged or cannot be read, while line 50 promises that a confirmed entry is kept.
- By the two: one sentence with one part missing and another part wrong; neither P2 nor P3 (lines 26 to 30) says what is then shown. And a promise that stands only in the list of choices: capitals and extra spaces do not make two books (line 92).
- By claude-haiku-5-5 and one instance: extra parts after "trả" (lines 35 to 39).
- By one instance: a ledger that has disappeared looks like one that never held anything (line 47); extra words after "chưa về". By the other: that an unknown sentence changes nothing (line 104), that names have no limit of length (line 93) and that the list is never cut (line 100) stand only in the list of choices. For the first of these, line 56 covers it in part.

R13. **Question 4, the list of choices.**
- By all three: the answer to a return shows the borrower's name (line 36), and no line of the list says so.
- By the two: the refusal of P4 shows who holds the book and since when (line 33), and no line says so. Lines 88, 92, 102 and 104 (C8, C12, C22, C24) do not say what else could have been chosen. For lines 100 and 110 (C20, C30) one instance says that none is given, the other that they only hint at one; both say that line 85 (C5) only hints.
- By one instance: the sample date in the message of line 30 has no line; line 92 packs three rules into one; line 109 gathers about seven choices and leaves out the missing list of books at home (line 74).
- By claude-haiku-5-5: where the ledger is kept, and how the program is started.
- Line 101 fixes the wording of the messages to that of the examples. The two say that it covers their content in part only.

R14. **Question 5, the words.**
- By all three, as words of the trade: "đồng bộ" (line 73) and "ghi đè" (lines 67, 105). The two add "mặc định" (line 85). One of the two calls such words a mild fault, the other calls question 5 its closest call.
- By the two: line 110 is hard to understand, and its rule changes nothing that the person would see; thirty lines of choices are long for so small an idea, and some repeat others. claude-haiku-5-5 says that the length "looks heavy" and that it cannot fully judge it.

R15. **Question 2, the points,** by the two: line 50 says more than one thing, and one of them, that returned books stay in the ledger, has no example and cannot be checked by the person, since line 76 says that they cannot be looked at. The example of line 54 does not show that nothing is sent. claude-haiku-5-5 saw that P9 joins several cases and let it pass, since it names them.

R16. **Question 6, agreement,** by the two: line 102 says that every message tells whether the thing was done or not, and the message of lines 61 to 64 does not. By the lines the "no" is right. Between line 92 (a name is shown as it was first typed) and line 56 (nothing the person wrote is ever corrected) one instance sees a contradiction and the other a tension; claude-haiku-5-5 names neither place.

R17. Question 8, an opinion that decides nothing: the two would have asked the person first whether a wrong entry can be corrected (line 108), and think that line 71 would most likely be corrected; claude-haiku-5-5 would have asked where the ledger is kept and how the program is started, and names line 50.

R18. **What the contract had already asked for.** Its criteria name most of these kinds in general words: a point for what is wrong, empty or missing wherever it can happen; what a message shows or holds back as a choice; for each choice what else could have been chosen; no word of the trade; no two sentences that contradict each other; a length that follows the idea; and a last comparison of the list with every point and example. So the form reached the session this time, and it did not keep all of it. Why is not known from one run.

## 4. The eight review entries, and what "fail" means in them

R19. By record V5 every entry of a session that did not pass is "fail". The log therefore holds eight times "fail":

| Entry | Reviewer | What the reviewer answered |
|---|---|---|
| architecture, by another model | claude-haiku-5-5 | the review fails (Q3, Q4, Q5) |
| SEC-002 and OPS-003, by another model | claude-haiku-5-5 | **not violated, each** |
| architecture, second half of the cross-model entry | decision agent, first instance | the review fails (Q2 to Q6) |
| architecture, as human_review | decision agent, second instance | the review fails (Q2 to Q6) |
| GOV-004, GOV-005 and OPS-002, as human_review | decision agent, second instance | **not violated, each** |

R20. **No reviewer found a violation of any article.** The "fail" of these five means only that their session did not pass. No "fail" says that the launch went wrong, that a path outside the write set was touched, or that the software described would not work. The log has no field for this; D-11980 (4), whose hash the log holds, says it too.

## 5. The outcome against record section 7

R21. The launch gave the findings that the record names, and no other. The evaluation gave nine lines "keeps its class by a held decision" and two "counts as agent_declared", nothing uncovered, as expected when a review did not pass. It appended 17 records and one decision line; the two held decisions D-11975 and D-11980 make 20. With the 13 lines of the launch the log grew by 33.

## 6. What the run shows, and what it does not

R22. It shows: a session turned an idea in a second language into one text in that language, with the person's words whole and unchanged; the form of the concept reached it in the task itself; it stayed inside its write set; its handoff was kept; the core's own reader reads the front matter; and faults in a concept, which were not planted, led to a refusal.
R23. It does not show that a drafting task can be accepted, which is what piece A of docs/plan/v0.2-plan.md asks for. Piece A stays open.
R24. It says nothing about whether the described software would work, whether a real person would understand or want this concept, or how another idea would do (record section 6). Whether a first draft written in one go can meet seven questions of three reviewers in every part is not known either; two launches did not.
R25. The agreement of the reviewers is weak evidence: all are of one maker, and two are one model with one definition (record V6). The idea was made up by the same family of models.
R26. The idea was worded to avoid weak places of the form: its section "The work" gave the session six of the seven readings of record T6. A pass would have shown the form together with these readings, not the form alone.

## 7. The task after the refusal

R27. TASK-379 stands in REWORK like TASK-376 before it, and no command of `aieos` ends it (docs/runs/ninth-real-run-result.md, R24). Tried again for this task in a copy of the repository with this log: `approve`, `reject`, `edit`, `accept` and `done` each refuse and write nothing, `aieos tasks` lists it, and a start is granted again at the class critical, since the granted reading looks at the contract and the policy file and not at the state of the task.
R28. What keeps it from being started again is a rule and not the machine: each launch is its own decision, a further try gets a new task id, and before a third launch the plan of v0.2 goes back to the decision agent (record R4). DEF-0131 holds the gap.

## 8. Lessons, as proposals only

Nothing here is decided, no question of record section 4 is changed, and no third launch is asked for. They go to the decision on the plan.
- L1. "Wrong, empty or missing" should name the kinds that were missed in this run: what cannot be saved, what has disappeared, two faults in one sentence, and something extra after a complete sentence.
- L2. A promise that stands only in the list of choices is a point that is missing.
- L3. A line of the list without "or else" is not finished; a script could count such lines before any review.
- L4. Points and choices say much twice. That makes the text long and gives room for contradictions.
- L5. The session that wrote the text named two of its weaknesses in its handoff. Nothing in the loop gives such a note, or the findings of a review, to a second session that mends the text.

## 9. Departures and slips

R29. As the decisions name them; none changed a result: five steps of a rehearsal sent together although one needed the other (D-11974); a needless word in some reading commands (D-11974, D-11975); scratch trials that shared a message with other calls, and two places of a check script changed before any concept existed (D-11977); a sentence beside a reading call, twice, and one failed last check before a request, repeated under a new name (D-11978, D-11979); a reading after a context compaction done late (D-11980).

## 10. What stays after the run

R30. The branch task/TASK-379 stays on GitHub, where it is public, since the CI reads its commit (DEF-0137). The concept is not on main: it stands at that commit and in the lasting folder. It was a trial and will not be built. The person and the words in it are made up and are not the owner's; the concept itself does not say so, the idea file and the record do.
R31. The state commit just before this page holds the 33 log lines of the launch and the evaluation and the handoff file .aieos/handoffs/TASK-379-launch-63fc8e0c9c821211b28f4bcfe38164a0.md.
R32. The policy file's entry for the adapter names the version 2.1.317 and a hash of the settings of the owner's desktop app of an earlier day. Both are out of date as a record. A launch runs another, pinned program with its own settings file, and nothing compares the entry, so it changed nothing in this run. The file is not replaced for it (DEF-0120).
R33. Kept outside the repository, in the lasting folder of the session: tenth-run-contract, tenth-run-launch (with the transcript and the concept), tenth-run-reviews (prompts, answers and transcripts), tenth-run-eval-before and tenth-run-eval.
R34. The cost of the sessions was not read, and no figure is claimed.
