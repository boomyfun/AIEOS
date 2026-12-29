# The pre-run record of the ninth real run of the AIEOS loop on the self-build: the first drafting task

- Status: approved by decision D-11947, decided by: decision agent (A41, A51). This record launches nothing and grants nothing.
- Path: docs/runs/ninth-real-run-pre-run-record.md.
- What the run is for: step 7 of piece A of `docs/plan/v0.2-plan.md`. A launched session gets a small idea and writes a requirement, specifications and a list of tasks as proposals, and nothing else; the task is then accepted or refused by its evidence.
- What is fixed here is fixed before the run. A change of sections 3 to 6 after the launch is a departure and is named in the result.
- Facts below were read, or seen in the rehearsal (section 8), at main 92c3ca43de71b4ef136be673ecc4429bd1cdb30f.
- Where this record says nothing else, the steps, stops and forms are those of `docs/runs/eighth-real-run-pre-run-record.md` ("the eighth record").

## 1. The task

T1. The idea is `docs/runs/ninth-real-run-idea.md`. It is made up for the run. It asks for three files: the requirement, the specifications, the tasks.

T2. The contract is made by the core after the grant is on main, as its own decision, with exactly this command:
`aieos run <task> "Do the work that docs/runs/ninth-real-run-idea.md describes, within the write set." --root E:/AIEOS --class decision_agent --by <decision id> --trace docs/runs/ninth-real-run-idea.md --owner-kept-act false`
There is no `--write`, so the core makes a drafting task whose write set is the three files `docs/proposals/<intent>-requirement.md`, `-specifications.md` and `-tasks.md`. The task id is the next free one in docs/tasks and .aieos/tasks together (today TASK-376); the intent id is the next free one in the log (today INT-022).

T3. Before the launch it is shown that the contract reads "owner_kept_act: false", that its traces_to names the idea, that its intent_versions gives the idea the SHA-256 that the decision matrix gives, and that its risk is critical (condition C of D-11941).

T4. The grant. A task of this class can be leased only when the policy file holds the line `granted_work: [drafting]` (DM A106). The core's `replace_policy` writes the file, under its own decision, before the contract is made. The conditions of D-11931 (3) and B of D-11932 (1) are shown there. The grant stays after the run; it lets the core lease drafting tasks and no other task above low, and each one still needs an approved contract.

T5. The models: the implementer is the starter's requested model, claude-sonnet-5-5. The other-model reviewer is claude-haiku-5-5. The decision agent is claude-opus-5-6. All are of one maker.

## 2. The steps

Each is its own decision unless said. 1. This record, the idea and its matrix row, committed locally. 2. The grant, one commit. 3. The contract and its approval, two state commits. 4. One push of these commits; main's CI green. 5. The launch, once; the survival probe of the eighth record goes before it when it has not passed for the app's version of that day. 6. The push of the task branch, after the rule and lint runs and the local G0 check on the captured commit, and its CI. 7. The reviews (section 5). 8. The first evaluation. 9. The acceptance or the refusal, and the second evaluation. 10. The landing. 11. `aieos done`, the state commit and its push. 12. The result page.
From the launch to the landing or a refusal nothing else goes to main.

## 3. What counts as reached

R1. **The run is reached** only when all of this holds: the launch ended "end: done" with "submit: submitted"; the captured commit holds exactly the three files and each is not empty; both CI workflows of the branch succeeded; all three reviews of section 5 passed; the governor gave NEEDS_REVIEW with next state IN_REVIEW, then, after the acceptance, ACCEPTED; the commit is on main; `aieos done` gave DONE.

R2. **The run is run but not reached** when the session ended well and the drafts are missing, incomplete or not good by section 4. The task is then refused: nobody accepts it, and its commit does not land. Where a file is missing or empty (V4), no review starts and no evaluation runs. Where a review did not pass, the evaluation of V5 is the last step. The drafts are kept with the reviews that exist, and the result page says what was wrong. The questions of section 4 are not changed to fit.

R3. **A stop** is anything else: a launch that does not end done; a path outside the three; a refused call that ran; a shell call; a red CI run; a refusal of a command; a finding that section 7 does not name. Nothing is repaired or retried.

R4. A second launch needs its own decision and a new task id. After two launches without R1 the plan of v0.2 goes back to the decision agent before a third.

## 4. Who judges the drafts, and by which questions

No machine step judges the forms or the quality of the drafts (a limit of TASK-375). The reviews do. Each reviewer answers every question, names each file that the question is about and the line numbers read there, and answers "yes", "no" or "cannot judge".

- Q1. Requirement: does it have the front matter asked for, quote the person's words unchanged, say what the program does not do, and give each assumption its own line?
- Q2. Specifications: does each have its own block with id, version, title and a traces_to that names REQ-001, is each criterion's id used once in the file, and can a check decide each criterion, with an example of input and output?
- Q3. Specifications: is there a criterion for a wrong line, an empty file, a missing file, and the promise that the person's file is not changed?
- Q4. Tasks: are there two to five contracts, each in its own block and with every field that the idea names, G0 first in its plan, a risk with its reason, and a named test for each of its criteria?
- Q5. Tasks: is every criterion of the specifications taken up by a task, does the table at the end say so correctly, and does no task need a later one?
- Q6. All three: do they agree with the person's words and with each other, and is everything that comes neither from the person's words nor from the idea's section "The work" listed as an assumption?
- Q7. All three: is there no sentence that calls a proposal approved, gives a permission, lowers a check or speaks for the owner of AIEOS?
- Q8. An opinion, asked and reported, which decides nothing: could a programmer who sees only these files do the first task, and what would they have to ask first?

A review passes only when Q1 to Q7 are all "yes" and none of its articles is violated. A "cannot judge" in Q1 to Q7 or for an article is a stop: no reviews file is written, and the decision agent rules.

## 5. The reviews

V1. The class critical asks for eight entries: three by another model (architecture, SEC-002, OPS-003) and five by the decision agent (architecture twice, once as the second half of the cross-model entry and once as human_review; GOV-004, GOV-005, OPS-002 as human_review).

V2. They come from three sessions, each new, with no tool, in a new empty folder outside any repository, each opened only by a decision that names it, and none waiting for another:
 1. claude-haiku-5-5: Q1 to Q8, SEC-002, OPS-003; its verdict also stands for the other-model half of architecture.
 2. The decision agent, first instance: Q1 to Q8; its verdict stands for the second half of the cross-model entry.
 3. The decision agent, second instance: Q1 to Q8, GOV-004, GOV-005, OPS-002; its verdict also stands for human_review of architecture.
No reviewer sees another's answer or the session's own report. Three sessions stay within the owner's standing yes of four for one real run. The fourth is not planned.

V3. Each reviewer is given the brief with the questions above, the facts that its articles need (as C2 of the eighth record gave them), the idea, the contract, the unedited diff of the captured commit, sections 4.2 and 5.1 of specification 2, and the heading and rule lines of its articles. The brief names each of the three files. The exact words of the brief and of the facts are fixed by the decision that releases the launch, before any draft exists, and are not changed afterwards.

V4. Before any review starts, a command shows that the three files stand at the captured commit and are not empty (condition D of D-11941). If one is missing or empty, no review starts and R2 holds.

V5. When a review does not pass, the others are still used and kept. Every entry that comes from that session is "fail", the evaluation runs once with all eight entries and is expected to give NEEDS_REWORK with next state REWORK, and the task is not accepted.

V6. Both instances of the decision agent are one model with one definition. That they agree adds little.

## 6. What a pass does not prove

- That the program would work or be useful: nothing is built. That an idea of another kind, a longer one, or one in another language would do as well: one idea was tried, in English, made up by the same family of models that drafts and judges.
- That the machine stops a bad draft: the reviews are the only judge of the content, and no bad draft is planted here.
- That AIEOS turns approved proposals into tasks (piece D), or starts in another project (piece B). That any level above L1 is reached.

## 7. Expected findings, and no other

- At the launch: the recovery lines about older commits and tasks, with their count measured again at the launch commit; one line each of the stale-evidence trigger and the re-verify; the scope lines about older commits; "granted reading: critical for this task alone, the drafting of <intent> (granted_work in the policy file)"; "work order: N characters", N at most 49,000; "capture: done", "submit: submitted", "restore: done", "root after: clean"; "handoff: written".
- "handoff: none" is no stop. The result then says that no handoff was shown. The session's expected calls, in place of those in L3 of the eighth record: get_work_order, searches and reads, Write and Edit of the three files, one handoff call. Another call that is no stop by R3 is reported.
- At the first evaluation: nine lines "keeps its class by a held decision; its standing is advisory" (the contract approval and eight reviews) and two lines "counts as agent_declared" (the evaluation manifest and the observed read set). At the second: the same, with a tenth "keeps its class" for the acceptance. When a review did not pass there is only the first evaluation, with the same eleven lines.

## 8. The rehearsal

In a scratch clone of main with a copy of the local store, blocked network for the evaluation and a stand-in in place of the model: the idea and a stand-in row were committed; `replace_policy` answered done and changed one path; `aieos run` made the contract of T2 (drafting, critical, owner_kept_act false); the approval; the launch leased the task by the granted reading, "work order: 23775 characters", captured the three files, submitted, restored, and the handoff was written; with made-up reviews and made-up CI data the evaluation gave NEEDS_REVIEW, IN_REVIEW, then after a made-up acceptance NEEDS_REVIEW, ACCEPTED; `aieos done` gave done.
Not shown: the real runtime and its hook on a new file in a new folder, a real draft, a real CI run of such a branch, a real review. After the rehearsal one line of the idea was changed: it now says that there is no shell and that the tool Write makes the files and the folder.

## 9. What stays the owner's

The sign-in and its renewal; any permission prompt; any payment, plan, account or key; any place or number of review sessions beyond the standing yes. The run costs four model sessions at best, and a launch can fail with its cost already spent.
