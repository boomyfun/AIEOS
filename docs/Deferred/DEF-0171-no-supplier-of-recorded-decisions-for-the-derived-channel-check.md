# DEF-0171: no supplier of recorded decisions: the derived-channel check counts every decision-agent review and approval as agent_declared

- Status: done
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-0900-m8-stage-8-task-201-the-derived-channel-check-applied-landed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8560 (the question to the owner), D-8569 C3; the owner's answer to that question, verbatim: "Có" (session 3f15befe transcript line 15983)
- Decision group: A (a design and a task; a future writer of acceptance-kind approvals is also covered by the D-8380 owner trigger)
- Blocks v0.1: yes (proposed by the decision that approves this item: aieos evaluate cannot satisfy an ai_review entry or a delegated human entry, so no task whose profile needs one can be accepted through the core)
- Scheduled in: M8, before the exit review

## What
Since TASK-201 a record whose support is a decision_ref or an acceptance binding counts as agent_declared, because nothing the core records supplies held_decisions or acceptances (src/aieos_bootstrap/derived_facts.py). The owner was asked: "Câu hỏi: phần kiểm mới sẽ làm cho máy tạm thời không còn công nhận những lần agent quyết định duyệt hoặc xem xét thay bạn, cho tới khi có thêm một phần giúp máy tự ghi lại các quyết định đó; bạn có đồng ý để như vậy một thời gian không?" and answered "Có". This item is that part: a core-recorded fact of the decisions (and of acceptance-kind approvals) that the check can resolve, designed so that the implementer cannot give itself standing (DEF-0051: a record the implementer makes counts only as agent_declared).

If this is not done: the machine never marks as met an entry that rests on the decision agent's review or approval; such tasks are accepted only outside the core, as today.

## Why deferred
TASK-201 applies the check first (fail closed, lowering only); the supplier needs its own design so that it cannot be used to grant standing.

## Resume when
After the specification revision that states the wiring.

## Depends on
Specification 2 section 10 point 11 (A); D-8379, D-8380, D-8560; DEF-0051.

## Log
- 2026-12-04: opened, in the records commit of TASK-201.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8583 and the decision that approves the records commit): for v0.1 this item is met by an advisory recorder of held decisions (a core-recorded supplier that refuses a task lease token, restores only the decision agent's and same-lineage review classes, and states that a writer without a token is not caught); a design whose decisions are signed or kept outside the machine (a key, account or service) stays a later question for the owner, not asked now.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8599, D-8600 and the decision that approves the records commit): specification 2 and 7 revision 20 (F107, F108) state the design, and TASK-202 (main ac415338) made the record checker accept the key held_decision; nothing writes or reads it yet, so this item stays open and keeps "Blocks v0.1: yes". Next: the facts and evaluation task, then the command task.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8613, D-8614 and the decision that approves the records commit): TASK-203 (main 37f7cb9e) made the facts take held decisions and the evaluation resolve them, advisory; nothing writes a held_decision record yet; next: the command task. Specification 2 point 11's sentence that a decision covering several tasks resolves for one of them is to be made precise in its next revision (a repeated id resolves for none).
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8631, D-8633, D-8634 and the decision that approves the records commit): TASK-204 (main 1b4fc106) added the command aieos decision record, the supplier; no decision has been recorded on gov-AIEOS yet. Carried: the docstring of cli.py _parse does not name the note of decision (fix at the next change of cli.py); AC4's "a file that gives no bytes within 1 MiB" lets an empty file be recorded and no test covers it, and --line takes at most 18 digits and a value beginning "--" cannot be given (both for the next revision of specification 7). Next: the acceptance review of this item.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8638, D-8639 and the decision that approves the records commit): reviewed. With held decisions a delegated human entry met by the decision agent's review is marked met, and is not met without them or with a tokened held record; the ai_review entry and the cross-model pair are not met whatever is held (DEF-0175); no acceptance approval can count (DEF-0176). This item stays open and keeps "Blocks v0.1: yes" until DEF-0175 closes or a decision narrows its blocking reason.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8983, D-8984, D-8985 and the decision that approves this records commit): closed, done: its blocking reason ends with DEF-0175 done. With held decisions a delegated human entry (D-8638, D-8639), an ai_review entry (DEF-0175's closing check) and the cross-model pair (a component trial of evaluation._channel and governor._entry with made-up records, D-8984; not a measurement and not end to end through aieos evaluate, since no high-risk task exists on gov-AIEOS) are met, advisory. In the trial, run once on a clone of e4bd68f4, the pair was satisfied only with both reviews held and the implementer model equal to the requested one; three controls (no held decision, no requested model, another implementer model) did not satisfy it. Its byte gate failed only on CR line endings that Python writes to a redirected file on Windows; the text compared equal after CR was removed (D-8985). The v0.1 form is the advisory recorder of held decisions (D-8583). Acceptance approvals stay with DEF-0176 and the model asked for rather than observed with DEF-0181; a signed or off-machine design stays the owner's later question.
