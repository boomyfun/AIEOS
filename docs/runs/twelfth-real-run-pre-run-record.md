# The pre-run record of the twelfth real run of the AIEOS loop on the self-build: one concept, judged with weights

- Status: approved by decision D-12107, decided by: decision agent (A41, A51). This record launches nothing and grants nothing.
- Path: docs/runs/twelfth-real-run-pre-run-record.md.
- What the run is for: the end of piece A of `docs/plan/v0.2-plan.md` (revision 6), the first of at most two launches that decision matrix row A112 opens. A launched session gets a new small idea and writes one concept of it. The task is then accepted or refused by its evidence.
- What is fixed here is fixed before the run. A change of sections 3 to 6 after the launch is a departure and is named in the result.
- Facts below were read, or seen in the rehearsal (section 8), at main 8950d655e4748dad747eeb07a3792157df754cdf.
- Where this record says nothing else, the steps, stops and forms are those of `docs/runs/eleventh-real-run-pre-run-record.md` ("the eleventh record") and, through it, of the tenth, the ninth and the eighth. What differs is marked **new**.

## 1. The task

T1. **New:** the idea is `docs/runs/twelfth-real-run-idea.md`: a reminder for watering plants, with a made-up person, their made-up words in Vietnamese and their made-up answers to three first questions. Nothing of the refused concepts is used. No money, no account and no other person's data is in it.

T2. The contract is made by the core with exactly this command:
`aieos run TASK-390 "Write the concept of the idea that docs/runs/twelfth-real-run-idea.md holds." --root E:/AIEOS --class decision_agent --by D-12107 --trace docs/runs/twelfth-real-run-idea.md --owner-kept-act false`
There is no `--write`, so the core makes a drafting task whose write set is the one file `docs/proposals/INT-025-concept.md`.
- **New:** the short order only points to the file and holds no wish that the idea file lacks.
- **New:** the task id is TASK-390 and not the next free one. TASK-389 stands already in the specifications, the contract of TASK-388 and open items as the next task of piece B.

T3 to T5. As in the eleventh record: "owner_kept_act: false"; the idea in traces_to, with the SHA-256 that the decision matrix gives; risk critical. The grant of drafting stands and the policy file is not replaced. claude-sonnet-5-5 writes; claude-haiku-5-5 and claude-opus-5-6 judge. All are of one maker.

T6. **New: the form is read as it stands.** The seven readings of the earlier records stand in the form itself since TASK-382 and TASK-387, so neither the idea nor the briefs carry readings beside it. Two places in its words stay loose (DEF-0273, the entry on TASK-387). In "speaks for the one who decides" the form does not say who that is, where Q7 names the owner of AIEOS. In "No sentence calls it approved" the word "it" can be read as the work and not the concept. Q7 decides both.

T7. **New: helps for the writer.** The idea file has a part "Helps for the one who writes. They are no demand, and nobody judges the concept by them". Its words are:

> - Say each thing once. A small idea needs a short concept.
> - Ask of each thing that the person types, gives or keeps: what if it is empty, missing, there twice, wrong, cannot be saved,
>   damaged, or broken off halfway? And what becomes of what the person already typed?
> - Read the finished text once against itself and against the person's words.
> - In the handoff, name the three choices you are least sure of.

A pass therefore shows the form together with these helps and not the form alone, and the result page says so.

T8. **New: letters.** Since TASK-387 the tool get_work_order gives letters outside ASCII as letters. The bound of a launch counts characters (49,000) and was seen only with letters of one byte. The request for the launch gives the bytes beside the characters; section 8 gives both for the rehearsal.

T9. **New, said openly: what the session may read.** The launched session may read the whole repository, also the pages on the earlier runs and on the trial of the bar. The result page says which of them it opened.

## 2. The steps

As in the eleventh record, each its own decision unless said, with two differences. **New:** this record, the idea with its matrix row, the contract and its approval are committed locally by one decision and go to GitHub in one push. **New:** the survival probe goes before the launch only when it has not passed for the app's version of that day.
From the launch to the landing or a refusal nothing else goes to main. After the run the owner is shown the concept, as information and not as a question.

## 3. What counts as reached

R1. **The run is reached** only when all of this holds: the launch ended "end: done" with "submit: submitted"; the captured commit holds exactly the one file and it is not empty; the core's own reader of a requirement reads its front matter (`intent_files.parse`); a script finds all the person's words in it, unchanged but for the ends of lines; both CI workflows of the branch succeeded; all three reviews of section 5 passed; **new:** the decision agent raised no small fault to one that matters; the governor gave NEEDS_REVIEW with next state IN_REVIEW, then, after the acceptance, ACCEPTED; the commit is on main; `aieos done` gave DONE.

R2. **The run is run but not reached** when the session ended well and one of these is so: the concept is missing, empty, not read by the core's reader or without some of the person's words; a review did not pass; or the decision agent raised a fault to one that matters. The task is then refused and its commit does not land. The order of the last steps is that of R2 of the eleventh record. The questions and weights of section 4 are not changed to fit.

R3. A stop is what R3 of the eleventh record names. Nothing is repaired or retried, and the decision agent rules.

R4. **New: this is the first of at most two launches under row A112.** It counts as soon as a model session was started, also when it ends in a stop. A launch that the core refused before a session started does not count, and a new try then needs its own decision. A second launch comes only after this one was refused and ruled on, by its own decision, with all findings handed over as they were written. If both are refused, nothing more is launched and the owner is told.

## 4. Who judges the concept, and by which questions

No machine step judges whether a concept is good. The reviews do. The questions Q1 to Q8 are those of section 4 of the eleventh record, word for word.

**New, by row A112, for Q2, Q3, Q4 and Q5 only.** This stands in each brief directly after the sentence that one part which does not hold makes the answer "no", and before the sentence that begins '"No" is as good an answer as "yes"':

"For Q2, Q3, Q4 and Q5 this holds instead: name every fault you find, with its line. Then give each a weight, 'matters' or 'small', with the reason in one sentence. A fault matters when it could cost the person one of these: what they typed or own; money; work that must be done again; a result that is wrong and looks right; something sent to other people, or done for good, that they did not ask for; not knowing how to start or use the work. A harm to the person that this list does not name counts as one that matters. For Q2 and Q3, ask what one who builds would have to guess, and what the wrong guess costs. For Q4, ask what the choice that is missing from the list costs; it matters also when a point mentions that choice. For Q5, ask what a wrong understanding costs; a length that would make the person miss something of this kind matters too, and you name what they would miss. A fault about money, an account, a password or a step that cannot be undone always matters. When you are not sure, the fault matters. One fault that matters makes the answer 'no'. Small faults alone leave it 'yes'."

Its sentence on a harm that the list does not name comes from point (4) of the reading in row A112. It stands directly after the list, and it only makes the judging stricter.

**New:** the sentence of the brief on what counts as a choice in Q4 ends so: "where you are unsure, answer by it and name the line. It settles what is a choice; its weight settles whether a missing one makes the answer "no"."

A review passes only when Q1 to Q7 are all "yes" and none of its articles is violated. Each reader weighs its own findings. One fault that matters, named by one of the three, refuses. The decision agent may raise a weight and never lowers one. Nothing is mended inside a launch. The small faults stand on the result page, for the person to see. A "cannot judge" in Q1 to Q7 or for an article is a stop, as before.

## 5. The reviews

V1, V2, V4, V5 and V6 as in the eleventh record: eight entries from three new sessions, none of which sees another's answer or the session's own report. V3 as there, with these differences, all **new**:
- the brief carries the two texts of section 4, and in the form of the answer the line "SMALL: <how many small faults you named>" directly before "VERDICT:";
- it does not carry the part with helps, and says in one sentence that a part with help for writing is left out and holds no demand;
- it carries no readings beside the form, and speaks of no earlier text, because there is none.
V7 of the eleventh record does not apply: there are no earlier findings.

## 6. What a pass does not prove

- That the program would work or be useful: nothing is built. That a real person would understand the concept or agree to it: no person is asked in this run, and the reviewers are models.
- That independent readers agree: the writer and the judges are models of one maker, two of the three reviews come from one model with one definition, and that model also wrote this record and the idea.
- **New:** that the concept is without faults. Small ones pass and are listed, a serious one may have been called small, and a harmful choice that is openly stated may stand.
- That another idea would do as well. That the form alone is enough (T7). That the machine stops a bad concept. That AIEOS puts an agreed concept in its place and cuts tasks from it (piece C). That any level above L1 is reached.
- **New:** how likely a pass was. Nobody has judged a new text with these weights before this run, and the odds are unknown.

## 7. Expected findings, and no other

As in the eleventh record. **New:** the letters arrive as letters, and the session's expected calls hold no Read of an earlier text. More drafting tasks that were refused stand beside this one (TASK-376, TASK-379, TASK-380).

## 8. The rehearsal

In a scratch clone of main with a copy of the local store and no model: the idea was committed with a stand-in row; `aieos run` made the contract of T2 (drafting, critical, owner_kept_act false, one file, the idea bound by its SHA-256); the approval. Then the last steps of a start, each by the core's own function: the inputs, the granted reading "critical for this task alone, the drafting of INT-025", the Resume Check with "CONTINUE" and a lease, the write set, and the Work Order: 26912 characters, 27314 bytes, with the person's letters as letters.
Not rehearsed: the first steps of a start (recovery, the stale-evidence trigger, the scope lines), and the capture, the submission, the end and the evaluations. The eleventh run went through them; the code has changed since. If a step of the start fails, the core refuses before a session starts, and the launch does not count (R4).
Not shown: the real runtime, a real concept, a real CI run of such a branch, and a real review with the weights.

## 9. What stays the owner's

As in the eleventh record: the sign-in and its renewal; any permission prompt; any payment, plan, account or key; any place or number of review sessions beyond the standing yes. The run costs four model sessions at best, and a launch can fail with its cost already spent. The task branch, the concept on it and these pages become public on GitHub and stay so.
