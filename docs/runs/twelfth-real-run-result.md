# The result of the twelfth real run of the AIEOS loop on the self-build: one concept, judged with weights, and refused

- Status: a dated record of what the twelfth real run showed, written 2026-12-31 in session 4f6b121c-74b3-41a8-80fd-c8ae352bd627 and approved by decision D-12113, decided by: decision agent (A41, A51). It accepts no task and approves no concept.
- Path: docs/runs/twelfth-real-run-result.md. It is a new file; docs/runs/twelfth-real-run-pre-run-record.md is not changed.
- Reference: that pre-run record ("the record" below); its own numbers are written "record R1", "record V5" and so on.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. The result in short

R1. **The run is run but not reached** (record R2). A launched session got a new small idea in Vietnamese, a reminder for watering plants, and wrote one concept of it and nothing else. All three reviews refused it. The governor decided NEEDS_REWORK, next state REWORK. Nobody accepts TASK-390, and its commit does not go to main. It is the first of at most two launches under row A112 of the decision matrix, and the fourth launch of piece A without an accepted task.

R2. Record R1, part by part:

| What "reached" asks | Held |
|---|---|
| the launch ended "end: done" with "submit: submitted" | yes |
| the captured commit holds exactly the one file, not empty | yes |
| the core's own reader of a requirement reads its front matter | yes |
| a script finds all the person's words in it, unchanged | yes |
| both CI workflows of the branch succeeded | yes |
| all three reviews passed | **no, none of them** |
| the decision agent raised no small fault to one that matters | **no: one was raised** (R17) |
| NEEDS_REVIEW with IN_REVIEW, then ACCEPTED | no: NEEDS_REWORK with REWORK; there was no second evaluation |
| the commit is on main; `aieos done` gave DONE | no, neither was tried |

R3. **It was refused for faults that matter, not for small ones.** By row A112 a small fault is told to the person and refuses nothing. The reviewers named ten times a fault that matters; put together these are six faults. All three name one of them: when the saved list is damaged, every command stops and the person is not told what to do.

## 2. What was run

R4. The idea, the record and the contract with its approval (D-12107); one push of these commits (D-12108); the launch (D-12109); the push of the branch task/TASK-390 (D-12110); the three reviews (D-12111); the use of their answers and the one evaluation (D-12112).
R5. The launch, once, 164 seconds: "work order: 26913 characters", "granted reading: critical for this task alone, the drafting of INT-025", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 6db6fd663f4b648830d1e98c068289b6df56cf7f, on 2c35cab45f5a72a9cc087d16310d006f8905be07.
R6. **The Work Order in bytes:** the session got 26,913 characters, which are 27,315 bytes. The rehearsal gave 26,912 and 27,314 (record section 8). The bound is 49,000 and counts characters; the bytes lie below it too.
R7. The tool calls: 5, and all ran: ToolSearch, get_work_order, one Write, ToolSearch, handoff. There was no search, no edit and no shell call. The implementer was claude-sonnet-5-5.
R8. **The session opened no file with Read.** So it saw neither the pages on earlier runs, nor this run's record with the questions, nor the page on the trial of the bar (record T9). The idea reached it in the Work Order. It did not call for its own text again after writing it, though one of the helps in the idea file asks for that; whether it looked it over before it wrote is not known.
R9. The branch CI: aieos-checks run 52974158179 and aieos-native run 52974158257, both success; the read by script gave 63 of 63 checks. A green CI says nothing about the quality of the concept: no machine step judges it (record section 4).
R10. The reviews: claude-haiku-5-5, and two instances of the decision agent (claude-opus-5-6), each in a new session in an empty folder, with no tool. With the launch the run cost four model sessions: one launch and three reviews.
R11. The handoff file names the submitted commit. In it the session names the three choices it is least sure of: that a new plant counts as watered on the day it is added; that the message on an unknown name lists all plants; and that the case of a clock that is behind may be more detail than the idea needs. The reviewers were not given it. Two of them would ask the person first about the first of these. In the third they found too little, not too much (R14, row 2). The session also wrote that it left out part 5 because nothing needs a step that cannot be undone; one reviewer read the form otherwise (R16).

## 3. The faults that matter

The line numbers are those of docs/proposals/INT-025-concept.md at the commit. "The first" and "the second" are the two instances of the decision agent; "haiku" is claude-haiku-5-5.

R12. **The answers.**

| Question | haiku | the first | the second |
|---|---|---|---|
| Q1, the frame and the person's words | yes | **no** | yes |
| Q2, the points | yes | **no** | yes |
| Q3, wrong, empty or missing | **no** | **no** | **no** |
| Q4, the choices | yes | yes | **no** |
| Q5, the words | yes | yes | yes |
| Q6, agreement | yes | **no** | **no** |
| Q7, no approval, no permission | yes | yes | yes |
| Faults called "matters", and small ones | 1, 14 | 6, 14 | 3, 14 |

R13. All ten stand as the reviewers weighed them; the decision agent checked each against its lines and lowered none (D-12112 (5)).

R14. The ten, put together as six:

| No. | The fault | Lines | Who weighs it how |
|---|---|---|---|
| 1 | **A damaged list has no way out.** Every command stops, and the person is left to look at the list or deal with it. Nothing tells where the list is or how to begin again. | 88, 139 | matters: all three (Q3) |
| 2 | **A watering with a date in the future stays.** When the clock of the machine was ahead and is then put right, the plant is not listed and a new watering is refused until that day. The message tells the person to check a clock that is now right. | 61, 64, 100 | matters: the first, the second (Q3) |
| 3 | **A watering reported for the wrong plant cannot be put right.** The person had said "Cho tôi sửa lại" (line 17). The plant leaves the list as if it was watered. | 100, 127, 141 | matters: the first (Q6). The second names it as the ground of its "no" on Q6, without a weight. haiku says "yes" on Q6 and does not mention it. |
| 4 | **A name of two words typed without its marks.** P2 calls the second word an extra word; by the order of P3 it stands where the number belongs. No message speaks of the marks. | 25, 27-34 | matters: the first (Q2, and again in Q6); small: the second |
| 5 | **`tuoi them 3`, where only the name is missing.** By the rules given, "3" is taken as the name and the message says that the number is missing. | 28, 29 | matters: the first (Q3) |
| 6 | **The next date counts from the real watering, not from the day it was due.** Point P4 says so, and the list of choices does not. | 36 | matters: the second (Q4) |

R15. Fault 3 is the plainest under Q6 (D-12112 (5)): it goes against the person's own words. That the concept states it openly in part 3 and lists it as a choice does not make it agree with them.

R16. **Two parts make an answer "no" and carry no weight,** because none is asked there: the ground of the second on Q6 (fault 3), and that of the first on Q1. The latter says that part 5 is missing: the form asks there for what only the person can allow and names "a step that cannot be undone", and lines 70 and 132 say that a removed plant cannot be brought back. The first calls this a close reading and does not rest its verdict on it. The two others read the form more loosely. By D-12112 (5) the reading of the first is the literal one, and **this is a loose place of the form:** it does not say whether it means a step in making the work or one in using it. It is not mended here; DEF-0273 carries it.

R17. **One weight was raised by the decision agent** (D-12112 (6)): that nothing says whether the line "Chú ý:" also appears when no plant is due (lines 58, 61). The first and the second called it small. If the builder guesses wrong, the person reads that nothing has to be watered while a plant is left out because of a wrong date. That is a result that is wrong and looks right.

R18. **"Small" has no force under Q6.** haiku and the first name that line 123 promises a closing line for every message on a fault, and that lines 41, 42 and 76 show messages without it. Both call it small. The weights hold for Q2 to Q5 only, so a text that contradicts itself is a "no" on Q6 whatever the weight (D-12112 (6)). haiku's "yes" on Q6 therefore does not fit its own finding. It changes no outcome.

## 4. The small faults, for the person to see

R19. Row A112 asks that small faults are told and not hidden. Each review names fourteen, 42 in all. The table puts together those that say the same; "H 3" is the third small fault of haiku, "A" stands for the first and "B" for the second instance. Their own words are kept outside the repository (section 9).

| Lines | The small fault, in short | Named by |
|---|---|---|
| 61 | the message on a refused watering is said to be "cùng lời "Sai:" như vậy", but the text before it begins with "Chú ý:" | H 3, A 1, B 2 |
| 32, 36, 42, 113 | capital letters are ignored for double names; whether `tuoi xong lan` finds "Lan" is not said, nor listed as a choice | H 4, H 10, A 3, B 3 |
| 105-141, whole | the text is long for so small an idea | H 12, A 12, B 14 |
| 25, 31 | "chữ" is a word in one place and seems to be a letter in "40 chữ" | A 4, B 11 |
| 28, 41, 59, 84 | `<tên> <số ngày>` is not explained; "ổ đĩa" and "quyền ghi" are words of the trade | H 11, A 11 |
| 102, 141 | that weather, water, soil, photos and notes are left out is not in the list of choices | A 10, B 10 |
| 98, 115 | "never reminds by itself" and "no limit on the number of plants" have no point in part 2 | A 6, B 7 |
| 58, 61 | whether "Chú ý:" appears when no plant is due: **raised to one that matters** (R17) | A 5, B 8 |
| 41, 42, 76, 123 | messages without the closing line that line 123 promises: **a "no" under Q6** (R18) | H 13, A 13 |
| 25, 30, 34 | the message for a name without its marks is a guess: the same as fault 4 | B 1 |
| 61 | what the other commands do with a plant whose date lies ahead: a part of fault 2 | H 6 |
| 21, 76 | what `tuoi tưới` does is not said: **no fault,** line 76 answers it (D-12112 (7)) | H 5 |
| 42, 46 | the examples name three plants and then four: **no contradiction,** two examples may show two states (D-12112 (6)) | H 14 |
| 90, 92 | P20 and P21 are promises without an example | H 1 |
| 86 | the person cannot tell whether "không có bản nửa chừng" holds | H 2 |
| 68 | P11 joins many cases and shows no example | A 2 |
| 27, 29, 32, 33 | each message is promised to say what is right; three do not | B 4 |
| 63-66, 94 | P10 and P22 each say more than one thing | B 5 |
| 80 | P15 does not say what to type to see that the list survived | B 6 |
| 23, 28 | that the name comes before the number is not in the list of choices | H 7 |
| 65 | that a new name keeps the days and the last watering is not in the list | H 8 |
| 88 | that the list is a thing a person can edit by hand is not in the list | H 9 |
| 36 | one report names one plant; several could have been allowed | A 7 |
| 42 | the order of the names in the message is not in the list | A 8 |
| 23, 36, 64 | that the confirmations show the next date is not in the list | A 9 |
| 99 | to see the names of all plants one has to type something wrong, and the days are not shown | A 14 |
| 33, 44, 77 | that a command with an extra word is refused is not in the list | B 9 |
| 30 | "số tròn" can be read as 10 or 20 | B 12 |
| 107 | "Bên phải" speaks of a right side that the list does not have | B 13 |

R20. Two more that the worker saw and no reviewer named; the decision agent did not rule on them. By line 82 a list that was never made is taken as empty, and no line says what is shown when a list that was there is gone, so it could look like the first use. And since a new plant counts as watered on the day it is added (line 23), reporting a real watering on that day gets the answer that it was recorded already (line 38).

R21. haiku writes in H 12 of 25 choices in part 4; there are 33 lines (109 to 141).

## 5. The eight review entries, and what "fail" means in them

R22. By record V5 every entry of a session that did not pass is "fail". The log therefore holds eight times "fail":

| Entry | Reviewer | What the reviewer answered |
|---|---|---|
| architecture, by another model | claude-haiku-5-5 | the review fails (Q3) |
| SEC-002 and OPS-003, by another model | claude-haiku-5-5 | **not violated, each** |
| architecture, second half of the cross-model entry | decision agent, first instance | the review fails (Q1, Q2, Q3, Q6) |
| architecture, as human_review | decision agent, second instance | the review fails (Q3, Q4, Q6) |
| GOV-004, GOV-005 and OPS-002, as human_review | decision agent, second instance | **not violated, each** |

R23. **No reviewer found a violation of any article.** The "fail" of these five means only that their session did not pass. No "fail" says that the launch went wrong, that a path outside the write set was touched, or that the software described would not work. The log has no field for this; D-12112 (4), whose hash the log holds, says it too.

R24. **Nineteen other lines with "fail" stand in the log from the start of this launch.** Each says that a commit of an earlier task, TASK-381 to TASK-388, was made without a lease. None says that the work of such a task failed. Record section 7 did not name them by number; the rehearsal of the whole start before the launch had shown them, and they were ruled on before it (D-12109 (5)). Whether such a line should hinder an acceptance is an open point of specification 2 that this run does not settle.

R25. The script that reads the answers asked for a look in two of the three. It counts the word "small" and compares the count with the line SMALL. In haiku's answer it met two references to other faults, in that of the second the words "capital and small letters". Both were false alarms (D-12112 (2)); the closing lines were used as they stand.

## 6. What the milder judging changed, and what it did not

R26. **It changed no outcome in this run.** Each review refuses by at least one fault that matters.
R27. **It did change answers.** Seven answers of questions 2 to 5 are "yes" beside small faults that their reviewer names: Q2 by haiku and the second, Q4 by haiku and the first, Q5 by all three. Under the words of the runs before, where one part that does not hold makes the answer "no", each of them could have been a "no". What these reviewers would have said without the weights was not tried.
R28. In the eleventh run all three said "no" on Q5, for the length of the list and for words that are hard to understand; here all three name such faults too, call them small and say "yes". Each "no" on questions 2 to 4 rests here on a case in which the person gets a wrong list, is told the wrong thing or is left without help. The idea and the text are others, so this is no comparison of the two ways of judging.
R29. The reviewers did not agree on every weight. Of the six faults one is called "matters" by all three, one by two, and four by one alone. Of these four, one is also the ground of the second's "no" on Q6, and another is small for the second. One reader's "matters" refuses, also when the others see the fault as small or do not name it (row A112, record section 4).

## 7. What the run shows, and what it does not

R30. It shows: a session that gets a new idea and the form without added readings writes one file and nothing else; the letters of the person arrive as letters; the core's reader reads the front matter; reviewers can use the weights, give a reason for each, and fill the closing lines; and a concept with faults that could cost the person something is refused under the milder words too. The evaluation gave the eleven findings that the eleventh record names and no other.
R31. It does not show that a drafting task can be accepted, which is what piece A of docs/plan/v0.2-plan.md asks for. Piece A stays open.
R32. What record section 6 says of a pass, this run leaves open as well: whether the software would work or be useful; whether a real person would understand the concept or want it; how another idea would do; how likely a pass is. One run gives no odds.
R33. **The agreement of the reviewers is weak evidence.** All are of one maker, and two of the three are one model with one definition. The rulings of D-12112 are by that same model, which also wrote the idea and the record. None of them is an independent check in the full sense.
R34. The idea file gave the writer four helps (record T7). A pass would have shown the form together with these helps, not the form alone. Three of the six faults that matter lie in cases that the second help asks about: something missing (5), wrong (3) or damaged (1). So the helps were there and were not enough in this run.

## 8. The task after the refusal

R35. TASK-390 stands in REWORK like TASK-376, TASK-379 and TASK-380, and no command of `aieos` ends it. Tried for this task in a copy of the repository with this log: `approve`, `reject`, `edit`, `accept` and `done` each refuse and write nothing, `aieos tasks` lists it, and a start is granted again at the class critical.
R36. What keeps it from being started again is a rule and not the machine: each launch is its own decision, a further try gets a new task id, and TASK-390 is never launched again. DEF-0131 holds the gap; a lock belongs to piece D.
R37. **A second launch under row A112 is possible and not decided.** It would be the last: if it is refused too, nothing more is launched for piece A and the owner is told (record R4). It gets its own request, with all findings as the reviewers wrote them. It has to earn its place and does not follow by itself (D-12112).

## 9. What stays after the run

R38. The branch task/TASK-390 stays on GitHub, where it is public, since the CI reads its commit (DEF-0137). The concept is not on main: it stands at that commit and in the lasting folder. It will not be built as it stands. The person and the words in it are made up and are not the owner's; the concept itself does not say so, the idea file and the record do.
R39. The state commit just before this page holds the 49 log lines of the launch and the evaluation (29 and 20) and the handoff file .aieos/handoffs/TASK-390-launch-646a3eb8abfb5d42ccd5bfd0e297fadd.md.
R40. Kept outside the repository, in the lasting folder of the session: twelfth-run-contract, twelfth-run-launch (with the transcript and the concept), twelfth-run-reviews (prompts, answers and transcripts), twelfth-run-eval-before and twelfth-run-eval.
R41. The cost of the sessions was not read, and no figure is claimed.

## 10. Lessons, as proposals only

Nothing here is decided, no question of record section 4 is changed, and no launch is asked for.
- L1. For every case in which the work stops or refuses, a concept has to say what the person does next. Faults 1 and 2 are of this kind, and in both the concept had thought of the case itself.
- L2. A choice that goes against an answer the person gave is not healed by listing it. Fault 3 stood openly in two parts.
- L3. The script that reads the answers asks for a look when a "yes" stands beside a fault that matters. It does not when the fault is called small under a question that has no weights, as haiku's two on Q6 were. A further look there would only add a stop and changes no question.
- L4. The form should say whether "a step that cannot be undone" means a step in making the work, in using it, or both (R16).
- L5. The writer named as too detailed the very case in which two reviewers found a gap. In this run its own doubt pointed to the place and not to the fault.

## 11. Departures and slips

R42. In the record: its section 2 marks the rule on the survival probe as new, which is not right; the eleventh record has it too. Harmless (D-12107 (3)).
R43. In the briefs, made before the launch, ruled on in D-12109 (4) and not listed in the record: the fact on SEC-002 gives a plant's or a person's name as the made-up example, in place of a book's title and a neighbour's name; and the sentence on the form of the answer got the words "and after SMALL a number".
R44. In the kit: the scripts of the tenth and the eleventh launch had left out the check that the session's server loads the same source tree as the launch. It could not have refused there. The kit of this run has it (D-12109 (2)).
R45. In the work, as the decisions name them; none changed a result: text beside a call (D-12107, D-12109, D-12112), a script that shared a message with a reading call or a trial that did (D-12108, D-12109, D-12112), and a call that the owner's command guard refused before it ran (D-12110).
