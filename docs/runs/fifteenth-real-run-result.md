# The result of the fifteenth real run: round 2 of the concept of the first small program, a text that was not judged

- Status: a dated record of what round 2 showed (row A113 of the decision matrix). It accepts no task and approves no concept.
- Path: docs/runs/fifteenth-real-run-result.md. The pre-run record of this round ("the record") is docs/runs/fifteenth-real-run-pre-run-record.md, unchanged.
- The implementer and the decision agent are AI models of one maker.

## 1. In short

R1. A launched session mended the concept of round 1. It changed one line outside the places that it had been given, so the round ended before any review (record R3; D-12147). **The text, docs/proposals/INT-028-concept.md in its own folder, is not accepted and not judged.** Nobody knows whether it is better or worse than the text of round 1, or whether it mended the nine faults.

R2. TASK-394 stands submitted. It is not evaluated and not launched again, and no log entry says why: the decision D-12147 and this page do.

## 2. What was run

R3. The round ran in a folder of its own, a copy of the repository without a remote, so that main could stand still and the text of round 1 could still land (D-12143). Nothing of it was pushed and GitHub's CI did not run on it. The checks at the commit of its papers, 03f0cccac4ea0a4c134f753468d789c7c4fc0b61, were run on the owner's machine: one module ran out of time in the whole run and passed in one repeat, alone (D-12145).

R4. The launch, once, 256 seconds (D-12146): "work order: 31871 characters", run returned, end done, handoff written, capture done, submit submitted, restore done, root after clean. The commit is 642f9164de1fcb0e25d2f94640f74c17fcedf70d; the text has 146 lines. The implementer was claude-sonnet-5-5.

R5. Seven tool calls, all of which ran: two searches for tools, the Work Order, one Read of the earlier text with its findings, one Write of the one file, one Read of it after that, the handoff. The reading after the last change was whole.

R6. The hook was seen at work: one Write that was allowed, and two readings. No refusal by the hook was seen in this launch, and nothing more can be said from it.

R7. **One model session.** No review was started. The three briefs of this round were made and never used.

## 3. Why it ended

R8. Before the launch the papers fixed which lines may change. 93 lines had to stay. A script compared them, and exactly one of the 93 had changed:
- line 81 before: "Không khuyên nên mua hay không mua; chỉ cho thấy những gì có trong tệp."
- after: the same words with "(đã hứa ở P21)" at the end.

R9. Record R3 lets such a change stand only when it had to follow from a named mending. P21 is a new point that serves none of the nine faults, and it can stand without the pointer. So the condition was not met.

R10. **The harm of this change is small, and the round was lost over it all the same.** The list had been fixed before the launch and told to the session. It was not widened after the result was seen.

R11. Row A113 (9) speaks of "the places that the findings name". Small findings of round 1 do name line 81. So the owner's row was not broken; what was broken is the narrower list that was made for this round.

R12. The session did not name line 81 in its handoff. It named a like risk: that it may have changed a line outside the allowed places and could not compare by program.

## 4. What followed

R13. Round 3 mended the text of round 1 again and not this one. Its session was not shown this text, its wording or its handoff. For round 3 the session changed the file in place instead of writing it anew.

R14. The text of this round stands on main only as a document, docs/runs/fifteenth-real-run-text.md, marked "not accepted, not judged", with its commit and its hash, SHA-256 d343a69478054545dc11537585b707766ab78a0c0f4d3923b5ee242e26bb5ab7.

## 5. What the run shows, and what it does not

R15. It shows that a rule on places can be checked by a script, line by line, and that a session which writes a whole file anew can add a word where it was told not to.

R16. It shows nothing about the quality of the text.

## 6. Lesson, as a proposal only

L1. A session that has no way to compare by program should change a file in place and not write it again whole. Round 3 did so and kept to its places.

## 7. Where this round is kept

R17. **The log on main does not hold this round.** Its contract, approval and launch stand in the log of its own folder, which has 1016 lines and the SHA-256 7923fc72b67c1adefb276886d50b430ac76289fa7c17aee726924977ea776e1c; the store there has 4635a0b689d4bbbbf779a0133cf64e8a57620341faf78f5fa43adaf12ab1df10. Nobody deletes that folder without a decision of its own. The transcript, the text and the handoff are kept in the lasting folder of the session: fifteenth-run-contract and fifteenth-run-launch.

R18. The papers of the round stand on main since the commit of this page, copied without a change: the record, docs/runs/fifteenth-real-run-idea.md and docs/runs/fifteenth-real-run-earlier-text.md. The idea was approved in that folder by a row F279 of its copy of the decision matrix (D-12144). Main's matrix does not hold that row. The papers are records here, and no task on main rests on them.

R19. **The number INT-028 will come twice.** The core gives the highest number in its log plus one, and main's log ends at INT-027. So a later concept on main gets INT-028 again. Papers that speak of the text of this round name its commit as well. TASK-394 and F279 are not used again.

## 8. What the reader has to know beside it

R20. The text that goes on is that of round 1, accepted with a list of 13 faults that matter (docs/proposals/INT-027-read-first.md). The person and their words are made up by an AI. The implementer, the readers of the other rounds, the decision agent and the main session are AI models of one maker.

R21. Slips, as the decisions name them; none changed a result: calls that did not stand alone and a sentence beside a call (D-12144, D-12146), and a display before the closing step (D-12146). The time-out of R3 is no slip; DEF-0277 holds it.
