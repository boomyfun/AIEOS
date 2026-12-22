# The result of the fifth real run of the AIEOS loop on the self-build: stopped at the first launch, with no evaluation

- Status: a dated record of what the fifth real run showed, written 2026-12-22 in session a8e50aac-87a1-4948-a7ea-3f7e99a12969 and approved by the decision that approves these bytes (named in the commit message), decided by: decision agent (A41, A51). It is not an acceptance of any task and not evidence for the v0.1 exit criterion.
- Path: docs/runs/fifth-real-run-result.md. It is a new file; docs/runs/fifth-real-run-pre-run-record.md is not changed.
- Reference: the pre-run record docs/runs/fifth-real-run-pre-run-record.md (called "the record" below).

## 1. The result in short

R1. The run stopped at the launch of task 1 (TASK-327). The launched session did no work: its Work Order was too large to be returned inline, and the session was stopped as a violation when it tried to read the saved file with the shell. Task 2 (TASK-328) was not launched. No task was submitted, reviewed or evaluated. The run therefore gives NO finding on its question, and the v0.1 exit criterion of master-plan.md on the real run stays open (D-11313).

## 2. What was run

R2. Two contracts were made and approved: TASK-327 (D-11309) and TASK-328 (D-11310), each with the write set of the record's T1; their state commits are on GitHub main (D-11311). The owner's yes to the place of the reviews is the owner's words "có, cho mở bốn lượt kiểm tra ở thư mục rv5" (session a8e50aac, main transcript line 428816). No review session was started and the folder was not made.

R3. TASK-327 was launched once (D-11312), on 2026-12-22 from 21:42:20 to 21:43:25 local time, at main 7259358ac2eafd6fad5cd33d4d41436102258a34. The launcher's answer: run returned, end done, handoff none, "capture: none" ("no changed path in the working tree"), no submission, "root after: clean", exit code 0. The recovery's findings are those of the rehearsal; the output differs from it only at the capture, submit and restore lines (D-11313, step A4). The whole launch took 65 seconds. The recovery alone was not timed, so DEF-0233's condition of a recovery of a minute or more is not shown to be met.

R4. Tool calls of the session, by distinct tool_use id (M6 of the record): 4. Two ran: ToolSearch and the get_work_order tool. Two were refused by the AIEOS hook: a shell call (recorded as a violation) and then a Read of the saved tool-result file (answer "store": the session had already been stopped). The session changed no file of the repository. Its final text says that it did no work and did not try another way around the hook.

R5. The core added 418 lines to the log: 414 observations of commits made with no lease (the recovery at start, the count the record's M7 expected), the start's decision.execution, one violation.detected, the decision.execution "STOP: violation" of TASK-327 and the session's observed read-set record. They are committed as they are, in the commit before this page's (D-11313). The store holds 0 leases after the run.

## 3. The outcome against the record's expectations

R6. E1 (the decision for each task): not reached for either task. E3 (the findings of each evaluation): not reached, since nothing was evaluated. E4 (when the run stops, nothing retried): applied. The session ended without a change, and its only shell call was refused as a violation, after which the task cannot be accepted. Whether a session makes the change its document asks for (DEF-0145) was not tested: no session read its Work Order. The items of the record's section 9A that this run was to judge (DEF-0156 first) are not judged, and their status is unchanged.

## 4. The cause

R7. The Work Order of TASK-327 was about 62,900 characters, by the session's own figure. The runtime saves a tool result above its inline limit to a file and tells the model to read it from there. Seen before: 32,239 characters came inline (commit 0a947c30); 72,140 were saved (DEF-0143). The limit itself (50,000 characters) is a citation in DEF-0143, not a measurement. The Work Order holds the articles of the constitution, both files of the write set whole, and the task document twice (in the traced layer and in the files layer).

R8. The session's first attempt to read the saved file was a shell call. The contract's shell allow list is empty, so the hook refused it, recorded the violation and stopped the session. The hook did what it is for; its rule is not loosened.

R9. The fault was known and was not checked before a paid launch. Lesson L-0057 orders that the Work Order of the exact task is compiled at the launch commit and its expected size named before a launch, and DEF-0142 carries the size limit as open. Neither the worker's requests, nor the decision that released the launch (D-11312), nor the record's section 9A named either. Both the worker and the decision agent missed it.

## 5. What stays after the run

R10. TASK-327 and TASK-328 stay READY and are never launched again, evaluated or cancelled. The violation makes any later evaluation of TASK-327 reject (src/aieos_bootstrap/violation.py, its stated limits). No task branch was made. The citation ":165" on line 7 of the two DEF files is still stale and is not hand-edited. The freeze of the record's T5 ended when the run stopped (D-11313).

R11. A further real run waits for a task that fixes this fault (DEF-0142, now "Blocks v0.1: yes"), and needs its own pre-run record with new task ids. The owner's yes for the review folder was for this run only.

## 6. Departures of the run, named

R12. (a) In the chain of D-11312 the step that compares the recovery's lines with the rehearsal's was left out and run later, under D-11313. (b) In the same chain several commands were sent in one message against the chain's rule, once including the append of the checkpoint block before its gate's print had been seen; the later check of the block passed.

R13. The cost of the session was not read, and no figure is claimed. A cost already spent cannot be taken back.

R14. Kept outside the repository, in the lasting folder of session a8e50aac-87a1-4948-a7ea-3f7e99a12969 (fifth-run-task-1-launch): the launch outputs, the leases, the line count, the session list, the new log lines, the call list and the session's transcript.
