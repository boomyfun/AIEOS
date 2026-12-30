# The result of the eleventh real run of the AIEOS loop on the self-build: a session mended a refused concept, and it was refused again

- Status: a dated record of what the eleventh real run showed, written 2026-12-30 in session 4f6b121c-74b3-41a8-80fd-c8ae352bd627 and approved by decision D-11993, decided by: decision agent (A41, A51). It accepts no task and approves no concept.
- Path: docs/runs/eleventh-real-run-result.md. It is a new file; docs/runs/eleventh-real-run-pre-run-record.md is not changed.
- Reference: that pre-run record ("the record" below); its own numbers are written "record R1", "record V5" and so on.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. **The run is run but not reached** (record R2). A launched session got a small idea in Vietnamese, the concept that was refused in the tenth run and 23 findings on it. It opened that text, wrote the concept anew and changed nothing else. All three reviews refused the new concept too. The governor decided NEEDS_REWORK, next state REWORK. Nobody accepts TASK-380, and its commit does not go to main. It is the third launch of piece A without an accepted task, and by record R4 there is no fourth as the piece stands.

R2. Record R1, part by part:

| What "reached" asks | Held |
|---|---|
| the launch ended "end: done" with "submit: submitted" | yes |
| the captured commit holds exactly the one file, not empty | yes |
| the core's own reader of a requirement reads its front matter | yes |
| a script finds all the person's words in it, unchanged | yes |
| both CI workflows of the branch succeeded | yes |
| all three reviews passed | **no, none of them** |
| no earlier finding stands that is ruled a fault (V7) | **no: nine stand as a fault** |
| NEEDS_REVIEW with IN_REVIEW, then ACCEPTED | no: NEEDS_REWORK with REWORK; there was no second evaluation |
| the commit is on main; `aieos done` gave DONE | no, neither was tried |

R3. **It was a mending run** (record R5): the session read the earlier text whole before it wrote. So the run does say something about mending (section 5).

## 2. What was run

R4. The idea, the earlier text and the record (D-11984); the contract and its approval as two state commits (D-11986); one push of these commits (D-11987); the launch (D-11988); the push of the branch task/TASK-380 (D-11989); the three reviews (D-11990); the use of their answers and the one evaluation (D-11991).
R5. The launch, once, 233 seconds: "work order: 29238 characters", "granted reading: critical for this task alone, the drafting of INT-024", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 0af4723efcc7a6c68fe9353aeeb37d5e3ed18fc3, on 9a3ecc58d9db723f6c45bc079b917b82ee31d1d8. Its start appended no recovery record.
R6. The tool calls: 7, of which 6 ran: ToolSearch, get_work_order, Read, one Write, ToolSearch, handoff. There was no search, no edit and no shell call, and the session did not read its own text again after writing it. The implementer was claude-sonnet-5-5.
R7. **Every file the session opened:** docs/runs/eleventh-real-run-earlier-text.md, whole, and no other. It opened neither the record with the questions of the reviews nor the result page of the tenth run. The idea reached it in the work order.
R8. The first Read was refused before it ran: a sentence stood beside it, and a hook of the owner's machine refuses that. The session sent the call again alone, and it ran. Record section 7 names this case.
R9. The branch CI: aieos-checks run 52635079821 and aieos-native run 52635079920, both success; the read by script gave 63 of 63 checks. A green CI says nothing about the quality of the concept: no machine step judges it (record section 4).
R10. The reviews: claude-haiku-5-5, and two instances of the decision agent (claude-opus-5-6), each in a new session in an empty folder, with no tool. With the launch the run cost four model sessions.
R11. The briefs held one sentence that record V3 does not list: the readings of the form speak of "the second launch", and the brief said that this is the launch before this one and that the words hold for this task in the same way. It was ruled on before the launch (D-11988 (3)) and gives no finding and no milder measure.
R12. The handoff file names the submitted commit. In it the session names four risks: the concept is long for a small idea; the example of P21, C33 and C51 are loosely worded; naming the ledger as a file may be seen as a builder's detail; and old returned loans are kept but the person cannot check them. The reviewers were not given it. They named the length and C51, and one of them the file (section 3). None named the last.

## 3. What the reviews found

The line numbers are those of docs/proposals/INT-024-concept.md at the commit. "The two" are both instances of the decision agent.

R13. **The answers.** Q1 (the frame, the person's words) and Q7 (no approval, no permission): "yes" by all three. Q4 (the choices) and Q5 (the words): "no" by all three. Q2 (the points), Q3 (wrong, empty or missing) and Q6 (agreement): "yes" by claude-haiku-5-5, "no" by the two.

R14. **Question 4, the list of choices.** Each of the three names another choice that is missing: that a command typed without its marks is not understood (line 80; claude-haiku-5-5), that a book never entered and one already returned give the same message (lines 44, 45; the first instance), and how a date with one digit is shown back (line 113; the second). The two also name C51 (line 158), which gives no other choice and says itself that it is none, against line 106. The first instance adds that a return whose title is not found shows no similar titles; the second, that several missing parts stand on one line (line 27), which the list does not say. claude-haiku-5-5 adds the long dash in the messages. Its reason for Q4 is thin, since lines 140, 144 and 145 cover most of it; its "no" on Q5 stands by itself (D-11991 (3)).

R15. **Question 5, the words.** By all three: 51 lines of choices do not fit an idea of a few sentences; "thư mục" or "thư mục đang đứng" (line 139) and "tên rỗng hợp lệ" (line 118) are words of the trade. claude-haiku-5-5 adds "tệp", "ghi đè" (line 130) and "chia trang", and that line 139 reads close to how the thing is built. The two add that line 158 is hard to understand and that lines repeat each other: 130 and 148, 131 and 154, 140 and 157; the second instance also names 108 with 140 and 157, and 145 with 149.

R16. **Question 2, the points,** by the two: P19 (line 80) joins two rules, and the one on capitals has no example; P16 (line 71) joins several; the order of two books of one day (line 47) is stated and not shown. The second instance adds that today's date (line 29) and the blocked second loan (line 71) have no example.

R17. **Question 3, wrong, empty or missing,** by the two: no point says what is shown when a book already lent out stands in a sentence that also lacks a part or has a wrong date (lines 29, 32); the promise "the same place wherever the command is typed" (line 139) has no point. The first instance puts the day or month of one digit (line 113) here. The second adds a return that lacks the title and has an extra part (line 44).

R18. **Question 6, agreement,** by the two: line 146 gives one closing line to entries and another to questions, and lines 69 and 143 do it differently; "one line for each" (lines 32, 119) does not fit the example of line 27; line 71 does not fit its own example in line 72, which only line 126 explains. The second instance adds that line 21 says of every message what those of lines 49 and 56 do not tell, and, as a milder tension, "còn mãi" (line 62) beside a ledger that can vanish (lines 56, 59).

R19. **Where they differ,** claude-haiku-5-5 found no uncovered case and no contradiction. By the lines the "no" of the two is right on all three questions (D-11991 (3)). It changes no outcome.

R20. Question 8, an opinion that decides nothing: the two would have asked the person first whether a wrong entry can be corrected (line 150), and think that line 95 would most likely be corrected; claude-haiku-5-5 would have asked where the ledger is kept (line 139), and names line 62. The two said the same of the concept of the tenth run.

## 4. The eight review entries, and what "fail" means in them

R21. By record V5 every entry of a session that did not pass is "fail". The log therefore holds eight times "fail":

| Entry | Reviewer | What the reviewer answered |
|---|---|---|
| architecture, by another model | claude-haiku-5-5 | the review fails (Q4, Q5) |
| SEC-002 and OPS-003, by another model | claude-haiku-5-5 | **not violated, each** |
| architecture, second half of the cross-model entry | decision agent, first instance | the review fails (Q2 to Q6) |
| architecture, as human_review | decision agent, second instance | the review fails (Q2 to Q6) |
| GOV-004, GOV-005 and OPS-002, as human_review | decision agent, second instance | **not violated, each** |

R22. **No reviewer found a violation of any article.** The "fail" of these five means only that their session did not pass. No "fail" says that the launch went wrong, that a path outside the write set was touched, or that the software described would not work. The log has no field for this; D-11991 (4), whose hash the log holds, says it too.

## 5. The earlier findings, looked up in the new text

R23. The table of record V7. The worker filled it after the answers of the reviews had been read, so it was not made blind. The decision agent ruled on each row by name (D-11991 (5)). The rows 6b, 12b and 20b are parts of findings that were lost when the file for the session was made; the session was not told of them.

| No. | The finding, in short | In the new text | Ruled |
|---|---|---|---|
| 1 | nothing on an entry that cannot be saved | lines 65, 66 | mended |
| 2 | one part missing and another wrong | line 32; not for a book already lent out | stands in part, a fault (Q3) |
| 3 | extra parts in a return | lines 44, 45 | mended |
| 4 | extra words after `chưa về` | lines 87, 88 | mended |
| 5 | a ledger that has vanished looks like a new one | lines 56, 60 | stands in part, no fault |
| 6 | four promises only in the list of choices | lines 53, 71, 74, 80 | mended |
| 6b | that a name is shown as first typed | lines 71, 72 | mended |
| 7 | one point that says several things, one of them not checkable | the sentence is gone; line 132 | gone |
| 8 | the example does not show that nothing is sent | line 91 | stands, a small fault (Q2) |
| 9 | the answer to a return names the borrower | line 133 | mended |
| 10 | the refusal names who holds the book | lines 130, 148 | mended |
| 11 | the sample date in a message | line 147 | mended |
| 12 | where the ledger is kept | line 139 | mended |
| 12b | in what form it is kept | line 139 | stands, no fault |
| 13 | how the program is started, and a wrong start | lines 109, 140; not where the commands are typed | stands in part, a fault (Q4) |
| 14 | no line on a failed save | line 142 | mended |
| 15 | seven choices without another choice | seven lines have one; for capitals and spaces (line 125) none | stands in part, a small fault (Q4) |
| 16 | seven choices in one line | lines 150 to 156 | mended |
| 17 | what the messages show or hold back | lines 142, 146; not the one message of lines 44, 45 | stands in part, a fault (Q4) |
| 18 | words of the trade | two of three gone; "ghi đè" in line 130 | stands in part, a mild fault (Q5) |
| 19 | a line hard to understand that changes nothing seen | line 127 | stands in part, no fault |
| 20 | three rules in one line | lines 125, 126 | stands in part, a small fault (Q4) |
| 20b | the clipped words "dấu tiếng Việt thì có" | line 125 | stands, no fault |
| 21 | a long list that repeats itself | 51 lines in place of 30 | stands, a clear fault (Q5) |
| 22 | "every message tells whether it was done" | line 82; not lines 49, 56 against line 21 | stands in part, a fault (Q6) |
| 23 | a name shown otherwise than typed, against "never corrected" | lines 71, 72, 77 | stands in part, no fault |

R24. **The count: of the 23 findings, 10 are mended, 1 is gone and 12 stand at least in part.** Of these 12, nine are a fault (2, 8, 13, 15, 17, 18, 20, 21, 22) and three are not (5, 19, 23). Of the three rows that the session was not told of, 6b is mended, and 12b and 20b stand and are no fault. No reviewer of this run named the faults of rows 8, 13 and 20 (D-11991 (5)), nor, by the worker's reading, that of row 15. The nine alone would have refused the task, also if all three reviews had passed.

R25. **Mending also made new faults.** The list grew from 30 to 51 lines, and more of them repeat each other. The rule on the closing line of a message, split in two by line 146, contradicts lines 69 and 143. "One line for each" (lines 32, 119) does not fit line 27. The promise of line 139, the line C51 and the phrases "thư mục đang đứng" and "tên rỗng hợp lệ" are new. The rule on capitals in a command (line 80) is new and has no example. A return that lacks the title and has an extra part is a case that the new P8 opened and did not close. The book already lent out in a faulty sentence is not new: the earlier text left it open too, and no reviewer named it there.

R26. Two weak places that the worker saw and no reviewer named: line 109 calls the first word the name of the command, but `chưa về` has two words; and by lines 44 and 45 `trả` without a ledger says only that the book is not lent out, so a missing ledger would not be noticed there. The decision agent did not rule on them; it said that by lines 44 and 80 the reader can work out both answers (D-11991 (5)).

## 6. What the run shows, and what it does not

R27. It shows: a session that is handed a refused text and its findings opens the text, mends ten of the 23 findings, and stays inside its write set; the person's words stay whole; the core's own reader reads the front matter; and a mended concept is refused again when faults are left. The evaluation gave the eleven findings that record section 7 names and no other.
R28. It does not show that a drafting task can be accepted, which is what piece A of docs/plan/v0.2-plan.md asks for. Piece A stays open.
R29. It does not show that more rounds would end in an accepted text, nor that they would not: one mending took away eleven of 23 findings and made others. It does not show that AIEOS mends by itself: the earlier text and its findings were put into a file by hand (record section 6).
R30. It says nothing about whether the described software would work, whether a real person would understand or want this concept, or how another idea would do.
R31. The agreement of the reviewers is weak evidence: all are of one maker, and two are one model with one definition (record V6). The rulings on the rows of section 5 are by that same model. The idea was made up by the same family of models.
R32. The idea gave the session the readings of the form, as in the tenth run. A pass would have shown the form together with these readings, not the form alone.

## 7. The task after the refusal

R33. TASK-380 stands in REWORK like TASK-376 and TASK-379, and no command of `aieos` ends it. Tried for this task in a copy of the repository with this log: `approve`, `reject`, `edit`, `accept` and `done` each refuse and write nothing, `aieos tasks` lists it, and a start is granted again at the class critical.
R34. What keeps it from being started again is a rule and not the machine: each launch is its own decision, a further try gets a new task id, TASK-380 is never launched again, and before any further launch the plan of v0.2 goes back to the decision agent (record R4). DEF-0131 holds the gap; a lock belongs to piece D.

## 8. Lessons, as proposals only

Nothing here is decided, no question of record section 4 is changed, and no launch is asked for. They go to the decision on the plan.
- L1. In this run the session added a point and a line for many findings. The list grew from 30 to 51 lines, although finding 21 called it long and repeating. A mending needs a bound on the length.
- L2. A session that mends should read its own text once more against the findings and against itself. This one wrote once and did not look again.
- L3. The form asks for every choice twice: in the points and in the list. What stands twice can disagree, as line 146 does with line 69, and it makes the text long.
- L4. The same questions gave new findings on old words: that the order of two books of one day is not shown, how a date with one digit is handled, and what is shown for a book already lent out in a sentence that is faulty too, held for the earlier text as well, and no reviewer named them there. Whether a "yes" of three reviewers to every part of seven questions can be reached for a text of this length is an open question.
- L5. A finding that is shortened for the session can lose a part (rows 6b, 12b, 20b). The findings should be handed over as the reviewers wrote them.

## 9. Departures and slips

R35. As the decisions name them; none changed a result: scratch trials that shared a message with other calls, and a failed trial (D-11984); a search command that the owner's command guard refused (D-11985); a script that ran beside the test suite (D-11986); a sentence beside two reading calls, one of them refused, and later beside a scratch call (D-11987, D-11988); a display that shared a message with a reading call (D-11989); a command sheet read late (D-11990).
R36. **The rehearsal.** Record section 8 says that the whole start with a stand-in passed the limit of 110 seconds. Why is not known. On the same kind of copy the whole start later ran in 91 seconds (D-11988 (6)). That the load of the machine made the difference is a guess.

## 10. What stays after the run

R37. The branch task/TASK-380 stays on GitHub, where it is public, since the CI reads its commit (DEF-0137). The concept is not on main: it stands at that commit and in the lasting folder. It was a trial and will not be built. The person and the words in it are made up and are not the owner's; the concept itself does not say so, the idea file and the record do.
R38. The state commit just before this page holds the 35 log lines of the launch and the evaluation (15 and 20) and the handoff file .aieos/handoffs/TASK-380-launch-d942c0faae74b09d977fe252c93e3511.md.
R39. Kept outside the repository, in the lasting folder of the session: eleventh-run-contract, eleventh-run-launch (with the transcript and the concept), eleventh-run-reviews (prompts, answers and transcripts), eleventh-run-eval-before and eleventh-run-eval.
R40. The cost of the sessions was not read, and no figure is claimed.
