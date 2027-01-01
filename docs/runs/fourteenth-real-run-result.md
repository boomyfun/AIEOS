# The result of the fourteenth real run: round 1 of the concept of the first small program, a text accepted with a list of 13 faults that matter

- Status: a dated record of what round 1 showed (row A113 of the decision matrix). It accepts no task and approves no concept; D-12155 did, with the list.
- Path: docs/runs/fourteenth-real-run-result.md. The pre-run record, docs/runs/fourteenth-real-run-pre-run-record.md ("the record"), is not changed.
- The implementer, all three reviewers and the decision agent are AI models of one maker; the governor's results are advisory.

## 1. In short

R1. A launched session wrote the concept of a small program that looks up a list of books, docs/proposals/INT-027-concept.md, 118 lines. **No reviewer named anything that refuses it, and the round left nine faults that matter** (D-12142). By record R4 it was not accepted then, and the next round mended it.

R2. Round 2 ended without a judged text, and the text of round 3 was refused. So by record R5 this text goes on, with a list of its known faults. **After the faults that round 3 brought to light were looked for here too, the list holds 13 that matter** (D-12152, D-12153). With that list the text was accepted (D-12155), and it is on main since D-12156. **Read docs/proposals/INT-027-read-first.md before the text.**

R3. Nobody may write that this text passed without that number (record V7). In the log "pass" means "nothing that refuses".

## 2. What was run

R4. The contract and its approval (D-12136), two pushes of documents (D-12137, D-12138), the launch (D-12139), the push of the branch task/TASK-393 (D-12140), three reviews (D-12141), the ruling (D-12142).

R5. The launch, once, 154 seconds: "work order: 28583 characters", "granted reading: critical for this task alone, the drafting of INT-027", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 682fa1a4942e8a0c0b8dd0968d56526c274f6d1c, on 05516b0f4928aa14a2081aea87b2f19ad110fac4. The implementer was claude-sonnet-5-5.

R6. Six tool calls, all of which ran: two searches for tools, the Work Order, one Write and one Edit of the one file, the handoff. The session did not read its file again after the last change; in this first round that was only reported (record R6). It said so itself.

R7. The branch CI: aieos-checks run 53043015623 and aieos-native run 53043017057, both success; the read by script gave 63 of 63 checks. A green CI says nothing about the quality of a concept.

R8. Three reviews, each in a new session in an empty folder, with no tool: claude-haiku-5-5 and two instances of the decision agent (claude-opus-5-6). The error output of both Opus sessions holds the line "unrecognized_model"; they ended with 0 and name claude-opus-5-6, so their answers were used. **Four model sessions: one launch and three reviews.**

R9. A small departure from record V3: in the brief the example for SEC-002 had been changed (D-12139 (4)).

## 3. What the readers answered

"The first" and "the second" are the two instances of the decision agent.

| Question | haiku | the first | the second |
|---|---|---|---|
| Q1, the frame and the person's words | yes | yes | yes |
| Q2, the points | **no** | **no** | **no** |
| Q3, wrong, empty or missing | **no** | **no** | yes |
| Q4, the choices | **no** | **no** | **no** |
| Q5, the words | yes | **no** | yes |
| Q6, agreement | yes | **no** | yes |
| Q7, no approval, no permission | yes | yes | yes |
| Articles | not violated | none asked | not violated |
| It misreads the person | no | no | no |
| Faults that matter, and small ones | 4, 7 | 7, 11 | 3, 9 |
| Verdict | passes | passes | passes |

R10. The decision agent counted six small faults of haiku, not seven, and found that haiku's "no" on Q2 rests on one small fault and should be "yes" by the brief. The answer itself stays as it was given. It raised and lowered no weight.

R11. **The nine faults by name.** The 14 findings that matter name nine; five of them are joined to another. The line numbers are those of the concept.

| | Fault | Lines |
|---|---|---|
| F1 | where the file is looked for, and how to name one elsewhere | 30, 57, 90 |
| F2 | which ways of saving letters can be read | 57, 108, 109 |
| F3 | accents count in the search words, with no hint, and the choice is not listed | 39, 79 |
| F4 | special signs in the search words | 92 |
| F5 | the message for "no match" says more than was checked | 37, 41, 92 |
| F6 | a forgotten file name: three points, three answers | 43, 57, 59 |
| F7 | part 5 leaves out that only the person can let the work be put on their machine and run there | 118 |
| F8 | two file names in a search | 82 |
| F9 | "no guessing of near names" has no point | 79 |

R12. Two points lie close to a misreading and were not called one by any reader of this text: the search without accents (line 39), and the words as one phrase in the typed order (lines 37, 92, 93). On the second a reader of the next text was in doubt, and that refused the next text (docs/runs/sixteenth-real-run-result.md).

## 4. What was added later

R13. Four more faults stand in this text and were added when the two texts were compared (D-12152 (6), (7)):

| | Fault | Lines | Where it comes from |
|---|---|---|---|
| M | the search asks for one phrase in the typed order | 37, 92, 93 | the doubt of a reader of round 3 |
| G4 | punctuation, and the two places of a tone mark, are not named as a choice | 78, 79, 95 | round 3 |
| G5 | the guide on the screen shows < and > and does not say that they are not typed | 61 to 64 | round 3; one reader of this round had called it small |
| G8 | a missing file and an extra word after `dem`: two answers | 57, 59 | round 3 |

R14. **Two of the 13 can end with the person's list overwritten** (F4 and G5). Tried in scratch with a made-up file: the sign > empties the list and >> changes it in both command windows, whatever the program does. No program can prevent it. The answers to both name what the tasks have to hold (D-12153 (3)).

## 5. The list

R15. The list holds 13 items, each with its own answer and its price, and the small findings after them. Its two added readings R-a and R-b stand in D-12153. The decision agent answered in the person's place; the owner was shown the whole list on 2027-01-01, as information, before anything was built. Where the list and the concept differ, the list goes first. It stands at docs/proposals/INT-027-list.md, SHA-256 9ada60788e05833214947587bc2a8423833d611afe57a5b0a0f779570b31e93e.

R16. The answers come from the same maker as the text and its readers. Nobody independent looked at them.

## 6. The evaluation, the acceptance and the landing

R17. **Eight entries, each "pass", and "pass" means only "nothing that refuses the text"** (record V7; D-12154). Beside them stand 13 faults that matter.

| Reader | Entries | "no" on | Faults that matter | Small ones |
|---|---|---|---|---|
| haiku | 3: architecture, SEC-002, OPS-003 | Q2, Q3, Q4 | 4 | 7 as written, 6 by the count of the decision agent |
| the first | 1: architecture | Q2, Q3, Q4, Q5, Q6 | 7 | 11 |
| the second | 4: architecture, GOV-004, GOV-005, OPS-002 | Q2, Q4 | 3 | 9 |

R18. The evaluation ended NEEDS_REVIEW with the next state IN_REVIEW. The acceptance is D-12155, decided by: decision agent (A41, A51). The second evaluation, with the same entries, ended with the next state ACCEPTED. **The acceptance holds only with the list.** Its record has no field for one; the tie is the SHA-256 of the file of D-12155 in the log, and that file names the list. So docs/proposals/INT-027-read-first.md stands beside the text.

R19. The landing (D-12156): one push of the one commit to main, from 05516b0f4928aa14a2081aea87b2f19ad110fac4 to 682fa1a4942e8a0c0b8dd0968d56526c274f6d1c, a fast-forward, no force. Main's CI at it: aieos-checks run 53076027684 and aieos-native run 53076027641, both success; the read by script gave 65 of 65 checks. Tests run there: unit_test 5121, 1 skipped; integration_test 358; property_test 258. It says nothing about the quality of the text.

R20. **At the landing 13 faults that matter were known, and the list was not yet on main.** It came with the commit of this page. In between nothing else went to main and no task of the program was cut.

R21. `aieos done` ended "done". The state commit just before this page holds the 38 log lines of the launch, the two evaluations, the acceptance and that end, and the handoff file .aieos/handoffs/TASK-393-launch-b5ef56d7c8eacd001dde379a4288a9f8.md. The first of the lines is the launch's own note that the commit of TASK-392 was written with no lease; all others are of TASK-393.

## 7. What the run shows, and what it does not

R22. It shows that a launched session can write a text that no reader refuses, and that its known faults can be named, joined and answered one by one. It is the first task of a launched drafting session that was accepted.

R23. It does not show that an AI writes a concept without faults that matter, that the answers of the list are right, that a person who writes no code could answer such a list alone, or that another idea would do as well (record section 6). It shows the form together with the five sentences of record T6, and not the form alone.

R24. **The agreement of the readers is weak evidence.** All three, the decision agent and the main session are of one maker; two of the readers, the decision agent and the main session are one model.

R25. The person in the concept and their words are made up by an AI. The idea file says so; the concept does not.

## 8. What stays after the run

R26. This concept used 9 of the 24 sessions of row A113 in its three rounds: 4, 1 and 4. No fourth round follows.

R27. The branch task/TASK-393 stays on GitHub, since the CI reads its commit. Outside the repository, in the lasting folder of the session: fourteenth-run-contract, -launch, -reviews, -eval, -accept and the copies made before the last two, and first-program-list. The cost of the sessions was not read.

## 9. Departures and slips

R28. One small departure from the record: R9.

R29. In the work, as the decisions name them; none changed a result: a sentence or a second call beside a call (D-12139, D-12140, D-12141, D-12143, D-12156), a display that did not stand alone (D-12156), a display between two steps of a push that stopped the chain before anything was sent (D-12138), and a brief question of the app answered at the cost of one test more (D-12137).
