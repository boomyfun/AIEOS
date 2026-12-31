# The result of the thirteenth real run of the AIEOS loop on the self-build: a refused concept, mended and judged with weights, and refused again

- Status: a dated record of what the thirteenth real run showed, written 2026-12-31 in session 4f6b121c-74b3-41a8-80fd-c8ae352bd627 and approved by decision D-12122, decided by: decision agent (A41, A51). It accepts no task and approves no concept.
- Path: docs/runs/thirteenth-real-run-result.md. It is a new file; docs/runs/thirteenth-real-run-pre-run-record.md is not changed.
- Reference: that pre-run record ("the record" below); its own numbers are written "record R1", "record V7" and so on.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. **The run is run but not reached** (record R2). A launched session got the refused concept of the twelfth run with everything that was found in it, and wrote the concept anew. All three reviews refused the new text. The governor decided NEEDS_REWORK, next state REWORK. Nobody accepts TASK-391, and its commit does not go to main. It is the second and last launch under row A112 of the decision matrix, and the fifth launch of piece A without an accepted task.

R2. Record R1, part by part:

| What "reached" asks | Held |
|---|---|
| the launch ended "end: done" with "submit: submitted" | yes |
| the captured commit holds exactly the one file, not empty | yes |
| the core's own reader of a requirement reads its front matter | yes |
| a script finds all the person's words in it, unchanged | yes |
| both CI workflows of the branch succeeded | yes |
| all three reviews passed | **no, none of them** |
| the decision agent raised no small fault to one that matters | **no: two were raised** (R16) |
| none of the ten earlier grounds still stands | **no: ground 2 stands in part** (R21) |
| NEEDS_REVIEW with IN_REVIEW, then ACCEPTED | no: NEEDS_REWORK with REWORK; there was no second evaluation |
| the commit is on main; `aieos done` gave DONE | no, neither was tried |

R3. **It was a mending run** (record R5). MENDING yes: the session read the earlier text before it wrote. WHOLE yes: it read that file to its last line.

R4. **In one sentence:** nine of the ten old grounds were answered as they were written, and what was added to answer them brought new faults, among them the one that weighs most: a plant can drop out of the daily list without a word.

## 2. What was run

R5. The papers, the contract and its approval (D-12116); one push (D-12117); the launch (D-12118); the push of the branch task/TASK-391 (D-12119); the three reviews (D-12120); the use of their answers and the one evaluation (D-12121).
R6. The launch, once, 235 seconds: "work order: 29903 characters", "granted reading: critical for this task alone, the drafting of INT-026", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 72054b0eef3f621b9b4fd12351f9ff313bb897fa, on 929f316b3e4af6c967ecdee6cf9d0688140f5a71. The Work Order had 30,305 bytes; the bound of 49,000 counts characters.
R7. The tool calls: 14, of which 11 ran. Three ended in an error and none did harm: two were refused by a guard of the owner's machine before they ran, because a sentence stood beside them (record section 7 names this kind), and one Edit found no match. The implementer was claude-sonnet-5-5.
R8. **What it opened** (record T9): with Read only the earlier text, docs/runs/thirteenth-real-run-earlier-text.md. It opened no result page, not this run's record and not the page on the trial of the bar. One search went into its own file.
R9. **It changed its file after writing it and did not read it again.** After the one Write four Edits ran. The session says itself that it did not read the file back. The third help of the idea file asked for that; a help is no demand.
R10. The branch CI: aieos-checks run 52994068360 and aieos-native run 52994068339, both success; the read by script gave 63 of 63 checks. A green CI says nothing about the quality of a concept.
R11. The reviews: claude-haiku-5-5, and two instances of the decision agent (claude-opus-5-6), each in a new session in an empty folder, with no tool. **The run cost four model sessions: one launch and three reviews.**
R12. In the handoff file the session names the three choices it is least sure of: the number of days before the name; that a new plant is due on the day it is added; that a list which the person deletes is taken as first use, without a warning. No reviewer refused for one of these. The reviewers were not given that file.

## 3. The faults that matter

The line numbers are those of docs/proposals/INT-026-concept.md at the commit. "The first" and "the second" are the two instances of the decision agent; "haiku" is claude-haiku-5-5.

R13. **The answers.** No article was found violated.

| Question | haiku | the first | the second |
|---|---|---|---|
| Q1, the frame and the person's words | yes | yes | yes |
| Q2, the points | yes | yes | yes |
| Q3, wrong, empty or missing | **no** | **no** | **no** |
| Q4, the choices | yes | yes | yes |
| Q5, the words | **no** | yes | yes |
| Q6, agreement | **no** | **no** | **no** |
| Q7, no approval, no permission | yes | yes | yes |
| Faults called "matters", and small ones | 4, 4 | 2, 12 | 1, 12 |

R14. The faults that refused, as the reviewers weighed them. The decision agent lowered none (D-12121 (4), (5)).

| No. | The fault | Lines | Who names it, and how |
|---|---|---|---|
| 1 | **A plant recorded under a wrong later date of the machine.** Once the date is right again the plant is not listed, no "Chú ý:" line comes, and the person may read that nothing has to be watered. The advice in P10 (`tuoi lui`) can lead there. The weightiest fault. | 41, 54, 57, 60 | matters: the first, the second (Q3). haiku does not name it. |
| 2 | **Part 5 does not name `tuoi lui`,** which takes back a report without asking. A report of an earlier day cannot be entered again. | 41, 120, 159, 178, 179 | matters: the first (Q6); the second makes it a ground of its "no" on Q6. haiku says that part 5 names the two things that only the person can allow. |
| 3 | **A name with another character,** such as a hyphen or a full stop: nothing says whether it is refused. | 25 | matters: haiku (Q3); small: the first, the second |
| 4 | A name of spaces only has no point. | 25, 28, 29 | matters: haiku (Q3). The decision agent reads line 29 as the answer and lowers nothing. |
| 5 | Line 25 disagrees with itself on what a name may hold. | 25 | matters: haiku (Q6). The decision agent sees no contradiction there and lowers nothing. |
| 6 | **The length:** 179 lines, 25 points and 43 choices for a small idea. | whole | matters: haiku (Q5); small: the first, the second |

R15. **Three more places where the text disagrees with itself,** named by the second alone. Weights exist for Q2 to Q5 only, so each of them makes Q6 "no" by itself (D-12121 (5)):
- line 21 says that only the first fault is named; the messages of lines 28 and 69 name two;
- line 153 promises the right way of typing whenever something is missing; the two messages of line 71 do not give it;
- the test of line 111 says that the number of plants does not change after each of the commands, `lam-lai` among them; after `lam-lai` (line 105) the list is empty. This holds for the test only.

R16. **Two weights were raised by the decision agent** (D-12121 (6)), both from small faults of the first:
- lines 43 and 60: after two reports in a row under a wrong later date `tuoi xong` is refused and points to `tuoi lui`, and the second `tuoi lui` is refused too. The one way out is to remove the plant and record it again, and no line says so;
- line 80: it is not said what the question before removing a plant shows when the plant was never watered. This is raised by the letter of the brief, by which a fault about a step that cannot be undone always matters; the likely cost is low.

R17. **"Small" has no force under Q6.** The first (Q6) and the second (Q3) both name that after one `tuoi lui` the message of line 43 says there is no report, while by line 41 the plant still has an earlier one. Both call it small. It is the text against itself and counts under Q6 (D-12121 (6)).

## 4. The small faults, for the person to see

R18. Row A112 asks that small faults are told and not hidden. The reviews name 4, 12 and 12, that is 28. "H 3" is the third small fault of haiku in the order of its answer, "A" stands for the first and "B" for the second instance. Their own words are kept outside the repository (section 9).

| Lines | The small fault, in short | Named by |
|---|---|---|
| 25, 60, 62-65, 92-97, 99, 105 | several points hold more than one thing to check | H 1, A 2, B 2 |
| 25, 33 | names with a hyphen, a dot or brackets: the same as fault 3 | A 1, B 1 |
| 43, 41 | "không có lần báo nào" is said although an earlier report is there: **counts under Q6** (R17) | A 11, B 5 |
| 60, 43 | two wrong dates in a row: **raised to one that matters** (R16) | A 4 |
| 80 | the question before removing a plant that was never watered: **raised to one that matters** (R16) | A 3 |
| 105, 132-174, whole | the text is long for so small an idea: the same as fault 6 | A 10, B 12 |
| 64 | that renaming keeps the days and the date is not in the list of choices | A 7, B 8 |
| 23, 37, 41, 63 | that the confirmations show the next date is not in the list | A 5, B 9 |
| 21, 99, 173 | it is not said where the command is typed | A 9, B 11 |
| 125, 126 | two promises of part 3 (no weather, no hours) have no point in part 2 | H 2 |
| 105, 170 | when a list counts as damaged is not said and not listed | H 3 |
| 41, 23 | two examples with different dates for one plant: **no fault,** they show two states (D-12121 (6)) | H 4 |
| 41, 63, 142, 160 | that the due day falls back to the day of recording is not in the list | A 6 |
| 137, 138, 165, 174 | several lines of the list hold more than one choice | A 8 |
| 101, 168 | that the commands which only show still work when saving fails stands in the list and not in the point: **an omission, no contradiction** (D-12121 (6)) | A 12 |
| 101 | the point on failed saving has no example | B 3 |
| 32, 25 | "47 chữ" counts letters, while line 25 uses the word for words | B 4 |
| 141 | "no limit on the number of plants" has no point in part 2 | B 6 |
| 105 | that `lam-lai` is refused for a sound list is not in the list of choices | B 7 |
| 21, 105 | < > marks what the person types, and in line 105 what the program fills in | B 10 |

R19. The worker wrote six points down before any review folder existed (2026-12-31, 22:46:44 and 22:48:30, local time). They were shown to no reviewer. Four of them speak of faults, and reviewers found all four too: a `tuoi lui` typed by mistake (fault 2) and the day of recording under a wrong clock (fault 1), which the worker had not weighed; line 153 against line 71 (R15); and what renaming keeps (A 7, B 8).

## 5. What became of the earlier findings

R20. Record V7 asked for a table of the 54 earlier pieces and the two of the worker, finished before any answer was opened. It says: 47 mended, none gone, 9 stand. Its file is kept unchanged; the decision agent ruled on it by name after the answers (D-12121 (7)).

R21. **The ten grounds of the record** (its section 5). Nine come from the reviews of the twelfth run. The tenth is a finding of the worker, seen by no reviewer and weighed by the decision agent, so this run also rests on a finding of the worker.

| Ground | The old fault, in short | As it was written | What was found at its place now |
|---|---|---|---|
| 1 | a damaged list has no way out | mended | R15, line 111; else small |
| 2 | a watering with a date in the future stays | **mended in part:** one wrong report can be taken back, two in a row cannot (R16). The table said "mended"; the ruling says that this alone would refuse. | also fault 1 |
| 3 | a watering reported for the wrong plant cannot be put right | mended | the way back that was added is itself not named in part 5 (fault 2) |
| 4 | a name of two words | mended | the new rule for names has a gap (fault 3) |
| 5 | a missing name taken for a missing number | mended | line 28 names two faults (R15); fault 4 |
| 6 | the next date counts from the real watering | mended | nothing |
| 7 | "Chú ý:" when no plant is due | mended | that line does not come in the case of fault 1 |
| 8 | part 5 was missing | mended | the kind of fault came back: one step is missing in it (fault 2) |
| 9 | the text against itself on the closing line of messages | mended | the kind came back at other lines (R15, R17) |
| 10 | a vanished list looks like the first use | mended: the text now says so | it still looks like the first use, as a stated limit |

R22. **Of the nine rows that stand,** six are small. The three on the length are small for the old text; for the new text haiku's "matters" stands beside them. The fault of one of the six, the promise of the right way of typing, now counts under Q6 (R15). One row that the table calls mended is not: "chữ" for letters and for words (line 32), small.

R23. **What the mending did.** It answered nine of ten grounds as written, and one in part. The text grew from 141 to 179 lines, from 22 to 25 points and from 33 to 43 choices, although the first help asked for a short text and for changing a line before adding one. The three weightiest new faults (1, 2 and the two dates in a row) all touch what was added: the day of recording as the first due day, and the command `tuoi lui`. The earlier mending, in the eleventh run, had mended ten of 23 findings and made new faults too. That was another text, judged without weights, so the two are no measure of getting better.

## 6. The eight review entries, and what "fail" means in them

R24. By record V5 every entry of a session that did not pass is "fail". The log therefore holds eight times "fail":

| Entry | Reviewer | What the reviewer answered |
|---|---|---|
| architecture, by another model | claude-haiku-5-5 | the review fails (Q3, Q5, Q6) |
| SEC-002 and OPS-003, by another model | claude-haiku-5-5 | **not violated, each** |
| architecture, second half of the cross-model entry | decision agent, first instance | the review fails (Q3, Q6) |
| architecture, as human_review | decision agent, second instance | the review fails (Q3, Q6) |
| GOV-004, GOV-005 and OPS-002, as human_review | decision agent, second instance | **not violated, each** |

R25. **No reviewer found a violation of any article.** The "fail" of these five means only that their session did not pass. No "fail" says that the launch went wrong, that a path outside the write set was touched, or that the software described would not work. The log has no field for this; D-12121 (3), whose hash the log holds, says it too. The evaluation gave the eleven findings that the eleventh record names and no other.

## 7. What the run shows, and what it does not

R26. It shows: a session that is given a refused text and its findings reads them whole, answers most of them, and writes one file and nothing else; a table of the old findings can be finished before the answers are opened; and new readers find faults in what a mending adds.
R27. It does not show that a drafting task can be accepted, which is what piece A of docs/plan/v0.2-plan.md asks for. Piece A stays open.
R28. **It gives no odds.** Six drafts have been judged by now, and none has passed: the three files of the ninth run, the four concepts of the tenth to the thirteenth, and one concept written with care for the trial of the bar. The bar, the ideas and the ways of judging were not the same each time. One reader is enough to refuse, and in this run each of the six faults of R14 was called "matters" by at most two of the three.
R29. A pass or a refusal here shows the form **together with** the reading of part 5 that the record fixed (T6), the four helps and the whole findings. It does not show the form alone. That reading has a share in fault 2: under the looser reading of the twelfth run part 5 could have been left out.
R30. The brief told the reviewers that the text was written from an earlier one that was refused, and that they should judge neither more mildly nor more strictly for that. The word "refused" can still colour a reader. Whether it did cannot be told.
R31. **The agreement of the reviewers is weak evidence.** All are of one maker, and two of the three are one model with one definition. The rulings of D-12121 are by that same model, which also approved the idea and the record. None of them is an independent check in the full sense.
R32. What record section 6 names stays open too: that a first draft passes; that AIEOS mends by itself, since the findings were put into a file by hand; whether the software would work or be useful; and whether a real person would understand the concept or want it. Nobody asked a person who does not write code.

## 8. The task after the refusal

R33. TASK-391 stands in REWORK like TASK-376, TASK-379, TASK-380 and TASK-390, and no command of `aieos` ends it. Tried for this task in a copy of the repository with this log: `approve`, `reject`, `edit`, `accept` and `done` each refuse and write nothing, `aieos tasks` lists it, and a start is granted again at the class critical.
R34. What keeps it from being started again is a rule and not the machine: each launch is its own decision, a further try gets a new task id, and TASK-391 is never launched again. DEF-0131 holds the gap; a lock belongs to piece D.
R35. **Row A112 has no launch left.** Nothing more is launched for piece A without a word of the owner (record R4). The owner is asked one plain question; it is not part of this page. Until it is answered, the work of piece B goes on.

## 9. What stays after the run

R36. The branch task/TASK-391 stays on GitHub, where it is public, since the CI reads its commit (DEF-0137). The concept is not on main: it stands at that commit and in the lasting folder. It will not be built as it stands. The person and the words in it are made up and are not the owner's; the concept itself does not say so, the idea file and the record do.
R37. The state commit just before this page holds the 37 log lines of the launch and the evaluation (17 and 20) and the handoff file .aieos/handoffs/TASK-391-launch-21daf1f0dfb8602e607e9e4626fe360c.md.
R38. Kept outside the repository, in the lasting folder of the session: thirteenth-run-contract, thirteenth-run-launch (with the transcript and the concept), thirteenth-run-reviews (prompts, answers and transcripts), thirteenth-run-eval-before and thirteenth-run-eval.
R39. The cost of the sessions was not read, and no figure is claimed.

## 10. Lessons, as proposals only

Nothing here is decided, no question of record section 4 is changed, and no launch is asked for.
- L1. A step that is added to mend a fault is itself something the person types. It needs the same questions as every other step: what if it is wrong, comes twice, or cannot be undone? Faults 1 and 2 and the two dates in a row are answers that were not asked this.
- L2. Where dates are kept, every kept date can be wrong, not only the one that a finding names.
- L3. A help that asks for a last reading is not enough: the session had it and did not follow it. A check on the transcript could tell, before any review is paid for, whether the file was read after its last change.
- L4. The help "say each thing once" did not keep the text short. The form asks for every choice made for the person, and each mended fault adds some.
- L5. The reviewers agree more on "no" than on why. With one "matters" of one reader refusing, a text has to satisfy the strictest reader on every point at once.

## 11. Departures and slips

R40. In the record and the briefs: none was found.
R41. In the table of V7: two rows say "mended" where the ruling differs (R21, ground 2; R22).
R42. In the work, as the decisions name them; none changed a result: text or a display beside a call (D-12116, D-12120), scripts that shared a message (D-12117, D-12118, D-12121), calls that came before the reading that follows a compaction (D-12117, D-12121), and a reading call that the owner's command guard refused before it ran (D-12118).
