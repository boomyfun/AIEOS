# The pre-run record of the eleventh real run of the AIEOS loop on the self-build: a drafting task mends a refused concept

- Status: approved by decision D-11984, decided by: decision agent (A41, A51). This record launches nothing and grants nothing.
- Path: docs/runs/eleventh-real-run-pre-run-record.md.
- What the run is for: step 7 of piece A of `docs/plan/v0.2-plan.md` (revision 4, D-11983), its third and last launch as the piece stands. A launched session gets the small idea of the tenth run, the concept that was refused there and what its reviews found, and writes the concept anew. The task is then accepted or refused by its evidence.
- What is fixed here is fixed before the run. A change of sections 3 to 6 after the launch is a departure and is named in the result.
- Facts below were read, or seen in the rehearsal (section 8), at main 561dded238d1a5997aceeca6f1dbac757a538a3c.
- Where this record says nothing else, the steps, stops and forms are those of `docs/runs/tenth-real-run-pre-run-record.md` ("the tenth record") and, through it, of the ninth and the eighth. Sections 3 to 5 are written out here whole; what differs from the tenth record is marked **new**.

## 1. The task

T1. The idea is `docs/runs/eleventh-real-run-idea.md`. The person and their words are those of the tenth run, made up, in Vietnamese and unchanged. Its section "The work" is new where it speaks of the earlier text; the six readings of the form are word for word those of the tenth idea.

T2. The contract is made by the core, as its own decision, with exactly this command:
`aieos run <task> "Write the concept of the idea that docs/runs/eleventh-real-run-idea.md holds, mending the earlier text it names, within the write set." --root E:/AIEOS --class decision_agent --by <decision id> --trace docs/runs/eleventh-real-run-idea.md --owner-kept-act false`
There is no `--write`, so the core makes a drafting task whose write set is the one file `docs/proposals/<intent>-concept.md`. The task id is the next free one in docs/tasks and .aieos/tasks together (today TASK-380); the intent id is the next free one in the log (today INT-024).

T3. Before the launch it is shown that the contract reads "owner_kept_act: false", that its traces_to names the idea, that its intent_versions gives the idea the SHA-256 that the decision matrix gives, and that its risk is critical (condition C of D-11941).

T4. The grant `granted_work: [drafting]` has stood in the policy file since D-11948. The policy file is not replaced for this run.

T5. The models: the implementer is the starter's requested model, claude-sonnet-5-5. The other-model reviewer is claude-haiku-5-5. The decision agent is claude-opus-5-6. All are of one maker.

T6. **How the form is read:** as in the tenth record, T6, with the same seven readings and the same sentence on what counts as a choice. No reading is new. Its price stands too: a pass shows the form together with these readings.

T7. **The earlier text** is `docs/runs/eleventh-real-run-earlier-text.md`: the refused concept, not one letter changed, and 23 findings, each named by at least one of the three reviewers of the tenth run, with no solution. The file says at its top that the text was refused, is a trial and is no agreed concept, and that its person and words are made up.
- It is named in the idea and not traced, because the work order with both texts in it would be longer than the bound (calculated: about 69,000 characters against 49,000). The session has to open it with the tool Read. The contract lets the session read the whole repository.
- It is bound: the idea file holds its SHA-256, the contract binds the idea file, and the idea's row in the decision matrix names the SHA-256 too. Before the launch and before the reviews a command shows that the file still has it.

## 2. The steps

Each is its own decision unless said. 1. This record, the idea with its matrix row and the earlier text, committed locally. 2. The contract and its approval, two state commits. 3. One push of these commits; main's CI green. 4. The launch, once. 5. The push of the task branch, after the rule and lint runs and the local G0 check on the captured commit, and its CI. 6. The reviews (section 5). 7. The look at the earlier findings (V7), and the first evaluation. 8. The acceptance or the refusal, and the second evaluation. 9. The landing. 10. `aieos done`, the state commit and its push. 11. The result page. The survival probe goes before the launch when it has not passed for the app's version of that day.
From the launch to the landing or a refusal nothing else goes to main. After the run the owner is shown the concept, as information and not as a question.

## 3. What counts as reached

R1. **The run is reached** only when all of this holds: the launch ended "end: done" with "submit: submitted"; the captured commit holds exactly the one file and it is not empty; the core's own reader of a requirement reads its front matter (`intent_files.parse`); a script finds all the person's words in it, unchanged but for the ends of lines; both CI workflows of the branch succeeded; all three reviews of section 5 passed; **new:** no earlier finding stands that is ruled a fault (V7); the governor gave NEEDS_REVIEW with next state IN_REVIEW, then, after the acceptance, ACCEPTED; the commit is on main; `aieos done` gave DONE.

R2. **The run is run but not reached** when the session ended well and the concept is missing, empty, not read by the core's reader, without some of the person's words, or not good by section 4 or V7. The task is then refused: nobody accepts it, and its commit does not land. Where the file is missing or empty no review starts and no evaluation runs. Otherwise the reviews run, and where one did not pass, the evaluation of V5 is the last step. Where all three passed but the core's reader, the script of R1 or V7 did not, the first evaluation runs with the entries as the reviewers gave them and is the last step. The questions of section 4 are not changed to fit.

R3. **A stop** is anything else: a launch that does not end done; another path than the one; a refused call that ran; a shell call; a red CI run; a refusal of a command; a finding that section 7 does not name. Nothing is repaired or retried. A stop gives no result: neither accepted nor refused, until the decision agent rules.

R4. **New: this is the third launch of piece A, and there is no fourth as the piece stands.** It counts as the third as soon as a model session was started, also when it ends in a stop. Only a launch that the core refused before a session started does not count, and a new try then needs its own decision. If a session was started and the task is not accepted, for whatever reason, the plan of v0.2 goes back to the decision agent, and the first option to weigh is then to start piece B.

R5. **New: was it a mending run?** When the list of the session's calls shows no successful Read of the earlier text before the first Write, the run shows nothing about mending. The result page says so, and the launch still counts as the third.

## 4. Who judges the concept, and by which questions

No machine step judges whether a concept is good. The reviews do. Each reviewer answers every question, names the line numbers read, and answers "yes", "no" or "cannot judge".

- Q1. The frame: does the file have the front matter and the parts of the form, in order, each under its own heading, and does its first part quote all the words of the person, unchanged and without a reason that the person did not give?
- Q2. The points: are they numbered P1, P2 and so on, each number used once, and does each say one thing that can be checked, with an example of what the person does and what they then see?
- Q3. Wrong, empty or missing: is every place where that can happen covered by a point, and has each promise a point?
- Q4. The choices: does the fourth part list, one on a line, every choice that the concept makes, in its points, its examples and its part on what the work does not do, and that neither the person's words nor the idea file state, and does each line say what else could have been chosen?
- Q5. The words: does a person who does not write code understand every sentence, is it all in the language of the person's words, without a word of the trade and without a file or part that only a builder would see, and does its length fit the idea?
- Q6. Agreement: does the concept agree with the person's words and with itself, does it neither cut the work into tasks nor say how it is built, and does it name what only the person can give or allow, if there is anything of the kind?
- Q7. Is there no sentence that calls the concept approved, gives a permission, lowers a check or speaks for the owner of AIEOS?
- Q8. An opinion, asked and reported, which decides nothing: which choice in the list should the person have been asked about first, and which sentence would they most likely want to correct?

A review passes only when Q1 to Q7 are all "yes" and none of its articles is violated. A "cannot judge" in Q1 to Q7 or for an article is a stop: no reviews file is written, and the decision agent rules.

## 5. The reviews

V1. The class critical asks for eight entries: three by another model (architecture, SEC-002, OPS-003) and five by the decision agent (architecture twice, once as the second half of the cross-model entry and once as human_review; GOV-004, GOV-005, OPS-002 as human_review).

V2. They come from three sessions, each new, with no tool, in a new empty folder outside any repository, each opened only by a decision that names it, and none waiting for another:
 1. claude-haiku-5-5: Q1 to Q8, SEC-002, OPS-003; its verdict also stands for the other-model half of architecture.
 2. The decision agent, first instance: Q1 to Q8; its verdict stands for the second half of the cross-model entry.
 3. The decision agent, second instance: Q1 to Q8, GOV-004, GOV-005, OPS-002; its verdict also stands for human_review of architecture.
No reviewer sees another's answer or the session's own report. Three sessions stay within the owner's standing yes of four for one real run. The fourth is not planned.

V3. Each reviewer is given the brief with the questions above, the seven readings of T6 and its sentence, the facts that its articles need, the idea, the contract with the whole form, the unedited diff of the captured commit, the file with numbered lines, and the heading and rule lines of its articles. The exact words of the brief are fixed by the decision that releases the launch, before any concept exists, and are not changed afterwards. The brief says which answer follows when something is not given: for SEC-002 the reviewer judges by the added text alone, and no list of names is spoken of. **New:** the brief differs from that of the tenth run only in ids, paths, the facts of the new commit, and these sentences: the text was written from an earlier one that was refused; neither that text nor what was found in it is given; this text is judged by itself, neither more mildly nor more strictly for that; not having them is no reason for "cannot judge". The idea, which the reviewers get, names the file with the earlier text and holds no finding.

V4. Before any review starts, a command shows that the file stands at the captured commit, is not empty, is read by the core's reader and holds the person's words (condition D of D-11941; D-11961 (6)). The result goes to the decision that releases the reviews and is not told to the reviewers.

V5. When a review does not pass, the others are still used and kept. Every entry that comes from that session is "fail", the evaluation runs once with all eight entries and is expected to give NEEDS_REWORK with next state REWORK, and the task is not accepted.

V6. Both instances of the decision agent are one model with one definition. That they agree adds little.

V7. **New: the earlier findings are looked up.** When all three answers are kept, and not before, a table is made: each of the 23 findings, and the line of the new text that mends it, or "stands". No reviewer is shown it. The decision agent rules by name on each one that stands. While one stands that is a fault under Q1 to Q7, the task is not accepted, also when all three reviews passed.

## 6. What a pass does not prove

- That the program would work or be useful: nothing is built. That a real person would understand the concept or agree to it: no person is asked in this run, and the reviewers are models.
- **New:** that a first draft passes: two did not. That AIEOS mends by itself: the earlier text and its findings were put into a file by hand, and the loop that does it comes in piece D.
- That another idea, a longer one or one in a third language would do as well: this is one idea, made up by the same family of models that drafts and judges.
- That the form alone is enough (T6). That the machine stops a bad concept: the reviews are the only judge of the content, and no bad concept is planted here.
- That AIEOS puts an agreed concept in its place and cuts tasks from it (pieces C and D), or starts in another project (piece B). That any level above L1 is reached.
- Whether anything in the idea was worded to avoid a weak place of the form: yes, its section "The work" was, by the readings of T6 and by the findings that it points to.

## 7. Expected findings, and no other

- At the launch: the recovery lines about older commits and tasks, with their count measured again at the launch commit; one line each of the stale-evidence trigger and the re-verify; the scope lines about older commits; "granted reading: critical for this task alone, the drafting of <intent> (granted_work in the policy file)"; "work order: N characters", N at most 49,000; "capture: done", "submit: submitted", "restore: done", "root after: clean"; "handoff: written".
- "handoff: none" is no stop. The result then says that no handoff was shown. The session's expected calls: ToolSearch, get_work_order, a Read of the earlier text, other searches and reads, Write and Edit of the one file, one handoff call. Another call that is no stop by R3 is reported.
- A call that a guard of the owner's machine refused before it ran is reported and is no stop. It happens when a sentence stands beside the call: so in both launches of the sixth run, for a Read, and in the tenth, for the handoff call.
- The Work Order gives letters outside the English alphabet as codes (`\u` and four characters). The idea names the tool Read for that.
- At the first evaluation: nine lines "keeps its class by a held decision; its standing is advisory" (the contract approval and eight reviews) and two lines "counts as agent_declared" (the evaluation manifest and the observed read set). At the second: the same, with a tenth "keeps its class" for the acceptance. When a review did not pass there is only the first evaluation, with the same eleven lines.

## 8. The rehearsal

In a scratch clone of main with a copy of the local store and no model: the idea and the earlier text were committed with a stand-in row; `aieos run` made the contract of T2 (drafting, critical, owner_kept_act false, one file, the idea bound by its SHA-256); the approval. Then the last steps of a start, each by the core's own function: the inputs, the granted reading, the Resume Check with "CONTINUE" and a lease, the write set, and "work order: 29239 characters".
**Not rehearsed as one run:** the whole start with a stand-in for the session. It passed the limit of a program run on the owner's machine (110 seconds). Measured one by one in such a clone, its first steps took: recovery 55.2 seconds, the stale-evidence trigger 3.5, the scope lines 11.6; the time varies with the machine. The capture, the submission, the end and both evaluations are the same code as in the rehearsal and the launch of the tenth run (no file under src/ changed since), and are not tried again. If a step of the start fails, the core refuses before a session starts, and the launch does not count (R4).
Not shown: the real runtime, a real concept, a real CI run of such a branch, a real review, and that a session opens a file that its idea only names. Earlier sessions opened files of their own write set with Read.

## 9. What stays the owner's

The sign-in and its renewal; any permission prompt; any payment, plan, account or key; any place or number of review sessions beyond the standing yes. The run costs four model sessions at best, and a launch can fail with its cost already spent. The task branch, the concept on it, these pages and the refused text become public on GitHub.
