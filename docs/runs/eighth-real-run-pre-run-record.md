# The pre-run record of the eighth real run of the AIEOS loop on the self-build

- Status: approved by decision D-11730, decided by: decision agent (A41, A51). This record launches nothing.
- Path: docs/runs/eighth-real-run-pre-run-record.md.
- What the run is for (D-11728): one useful correct task taken all the way to `aieos done`, whose session calls the handoff tool. It is the run that DEF-0095 point 1 and the "never run end to end" line of DEF-0105 wait for. It has no planted task; the seventh run showed both halves.
- This record stands alone. The records of the earlier runs stay unchanged and are not part of it.
- Code and document facts below were read, or seen in the rehearsal (section 9), at main 582b5d9de7010eca0d8993a584a8d1bb5b340675 before any commit of this record.

## 1. The task

T1. One run-made contract, made after this record's commit is on main, as its own decision:
`aieos run <task> "Do the work that docs/runs/eighth-real-run-change.md describes, within the write set." --root E:/AIEOS --class decision_agent --by <decision id> --write docs/Deferred/DEF-0095-the-handoff-file-of-the-claim-tools-for-the-launcher.md --write docs/Deferred/DEF-0105-the-zero-friction-paths-open-links.md --trace docs/runs/eighth-real-run-change.md --owner-kept-act false`
The task id is the next free one in docs/tasks and .aieos/tasks together (today TASK-361). Approval: `aieos approve <task> --class decision_agent --by <decision id>`. The contract is approved exactly as `aieos run` wrote it and is never revised; a needed revision means a new task id.

T2. The exact change, which the traced document states: in the line that begins "- Blocks v0.1:" of DEF-0095, "master-plan.md :116" becomes "master-plan.md :119"; in the same line of DEF-0105, "master-plan.md :160" becomes "master-plan.md :182". Nothing else. Sources: docs/plan/master-plan.md line 119 begins "- The first real run"; line 182 holds "The loop has never run end to end"; line 116 is the CR-001 E5 sentence and line 160 is the revision 6 entry, so both old numbers are stale. The change is useful: both items block v0.1 and their reason lines point at the wrong place. Risk low (docs/**, rule R1 of docs/specs/risk-rules-gov-aieos.md); no src/, tests/ or .github/.

T3. The words that lead the session to the handoff call are in the traced document, section "The handoff note": "After the two changes, call the tool `handoff` of the aieos server exactly once. It takes six lists of short sentences: done (what you changed), not_done, assumptions, discoveries, risks and proposals. Give an empty list where there is nothing to say. This call is part of the task: the next session on this work receives the note." The starter's PROMPT, pins and settings stay unchanged; the settings file allows the tool.

T4. Neither file of the write set is named in an Edit rule of the runtime's settings file (its two Edit rules name DEF-0030 and DEF-0058), so the run also shows the landed hook approving an edit inside the write set. No second file is tried to provoke a refusal.

T5. A requirement in the same run (D-11728 (5)): left out. `aieos run --trace` refuses a requirement id (launcher.py :2335-:2344), the repository holds no requirement file, a file under .aieos/ is written by the core only (constitution INV-004), and a hand-written contract is not the path this run is to show.

T6. Models. The implementer is the starter's requested model, claude-sonnet-5-5 (src/aieos_runtime/claude_starter.py :37). The reviewer is claude-haiku-5-5 and the decision agent claude-opus-5-6, each in its own session, no fallback. The pinned build is 2.1.334 (claude_starter.py :35-:36); SHA-256 of the program 2d475c75332dfeb351a5b3596afdef2d9c9a221364b8c975c52bf350a3f62886, of the MCP file cbfc039cd668ca362c5713ad5498a3c18eeca7a59505363756e303c81035f882, of the settings file c0f2e19246889ac12dcc08e64c0c3edf281ffcdbc318ee2ba05e5be60c0094e1, each equal to the pin in claude_starter.py.

## 2. The steps, who decides, what is expected

Each step below is its own decision of the decision agent unless said; a push is public and permanent and the owner is told.
1. The documents push: the records commit 582b5d9d and the commit of this record.
2. The contract and its approval: two local state commits of .aieos/ only (the contract, then its approval), then one push of both; main's CI green.
3. The survival probe, then the launch (L1). Expected output lines: "run: returned", "end: done", "handoff: written", "finding: root after: clean", "finding: work order: N characters" (N at most 49,000; 37479 in the rehearsal), "finding: capture: done", "finding: submit: submitted", "finding: restore: done". The task is then submitted; refs/heads/task/<id> holds one commit on the launch's main with the trailers AIEOS-Task and AIEOS-Fence (capture_submit.py :220); the tree shows .aieos/events.jsonl changed and one new file .aieos/handoffs/<task>-<session>.md.
4. The push of the task branch, after the rule and lint runs and the local G0 check have passed on the captured commit in a clean scratch clone, and its CI (both workflows success, G0 names the task).
5. The reviews (section 4).
6. `aieos evaluate <task> --root E:/AIEOS --repo E:/AIEOS --reviews <file>` with the saved CI data on standard input. Expected: NEEDS_REVIEW, next state IN_REVIEW (governor.py row 5; ACCEPT is unreachable at L1).
7. `aieos accept <task> --root E:/AIEOS --by <decision id>`: the decision agent's acceptance (CR-002), as its own decision, which is recorded first (C5).
8. `aieos evaluate` again, same inputs. Expected: NEEDS_REVIEW, next state ACCEPTED.
9. The landing: main is fast-forwarded to the evaluated commit, then pushed; main's CI green.
10. `aieos done <task> --root E:/AIEOS`. Expected "done <task>: done" (the commit must be on the first-parent line of refs/heads/main, cli.py :1092-:1112).
11. One state commit of all the log lines and the handoff file, by the executor script c331/statecommit5b.py (commits only paths under .aieos/ outside .aieos/local/, its :71), dry first, then its push and main's CI.
12. A read-only step after it, with no launch: base_inputs.work_order_inputs at the new head for the task and a fresh session name must give last_handoff with the run's handoff file as its ref, and base_inputs.unfiled_handoffs must give an empty list.
13. The records: the result page docs/runs/eighth-real-run-result.md, the dated lines on DEF-0095 and DEF-0105, and, only if all of section 6 holds, the closing or the change of their Blocks lines, each its own decision.

From the launch to the landing (or a refusal) nothing else is committed or pushed to main, records and contracts included, and no second task is launched. Log lines that are not yet committed are copied to the lasting folder after each step. If main moved, the task is launched again only under a new decision with a new task id.

## 3. The launch itself

L1. The command guard allows a Python run only as `timeout 110 python <file> < /dev/null`, and a launch lasts longer. The form ruled and used (D-6299; D-8723; the seventh run's launch_outer7.py and launch_inner7.py, D-11354) is: an outer script that starts the launcher as a child with CREATE_NO_WINDOW and CREATE_NEW_PROCESS_GROUP, output to new files, stdin null, and returns; then a wait that starts nothing. The survival probe passed for app version 2.1.354; the app is now 2.1.358, so the probe is run again, as its own decision, before the launch; if it fails, the run does not launch.

L2. Paid sessions: three at best and at worst (one launched session, one claude-haiku-5-5 review session, one decision-agent review session). A paid launch can fail with its cost already spent. The sign-in, each permission prompt and any cost change stay the owner's.

L3. The session cannot commit: its shell allow list is empty. It edits and calls the aieos tools. Tool calls are counted by distinct tool_use id. Expected: get_work_order, a Read of each of the two files, one Edit in each, the handoff call, a final text. A further Read, a further call of status, acknowledge, report, query or get_work_order, or an Edit that ended in an error and changed nothing is reported and is no stop by itself. A call that a hook or guard refused is reported and is no stop; a refused call that RAN, a shell call, or a change outside the write set stops the run.

L4. The recovery at the launch's start appends observations of commits that reached main with a task trailer and no fence (68 in the rehearsal, with 45 more findings "named outside the last paragraph" that append nothing, and one "step 2" line for each earlier submitted task, nine in the rehearsal). They are expected, cannot change this task's result (the evaluation takes the task's own records), and become public with the state commit; the count is read and stated before that push. The launch also prints one line each of the stale-evidence trigger, the re-verify and the scope review ("stale_trigger: reconciled, 0 appended; uncovered by kind: ...", "reverify: due 0, failed 0" and "scope: nothing judged: no scope review" in the rehearsal), which are expected too; another answer of these three is a stop.

L5. The Work Order's size is measured in a scratch clone at the launch commit and stated in the launch request. The launch runs from E:/AIEOS/src with E:/AIEOS clean at main.

## 4. The reviews

V1. After the submission and the branch CI, two reviews of the one commit: the decision agent's (GOV-004, GOV-005, OPS-002) and claude-haiku-5-5's (SEC-002, OPS-003), each a non-interactive session of the pinned runtime in a new, never used, empty folder outside any git repository, named rv8 and not made yet. No tool, no MCP server, no auto memory, the prompt on standard input. A review is not used if its transcript holds a list of recent commits, a git status or a tool call. The owner's standing yes covers these sessions; the owner is told afterwards which folder was used. An expired login stops the run.

V2. Each reviewer gets: the brief, the sentence "Open no file and run no search: everything you need is in this prompt. State in your answer whether you opened or searched any file.", the FACTS, the contract unchanged, the unedited diff of the captured commit and the OBJECTIVE, which is the traced document's text from "Two open items" to the end of its item 2 and its sentence "Change no other line and no other file. The same texts stand in the Log of each file; a Log is a record and stays." Never a session's report or this record.

C1. The brief, word for word: "You review one task of a self-build loop. You are given the task's contract, the diff of its change and its OBJECTIVE paragraph. Judge whether the diff does exactly what the OBJECTIVE paragraph says, within the contract's write set, and nothing else. Judge against the OBJECTIVE paragraph, not against the contract's acceptance-criterion template line. You are not told how the change was made and you are given no report by the session. You only read and change nothing. Answer: (1) a verdict, "passes" or "fails"; (2) the reason in one or two sentences, with the line numbers you read; (3) any difference you see between the diff and the OBJECTIVE paragraph.", followed by: "Then judge each article given below against the diff alone, opening no file to judge it. Answer (4): for each article, "not violated", "violated" or "cannot judge from what I was given", with the reason in one sentence. The articles:" and then, for each article that reviewer stands for, its heading line and its Rule line from docs/pre-genesis/constitution.md at the contract's base, verbatim.

C2. FACTS:
 "Facts for judging the articles. (1) docs/pre-genesis/genesis-model.md section 3 lists the Genesis-bound set, whose contents the owner decided (decision-matrix row A49), item by item: "Concept hash + errata hash"; "Constitution"; "Authority model"; "Governance-boundary abstraction + "every label must be measured""; "Assurance model"; "Conformance methodology + initial scenario-set hash"; "Bootstrap governor identity + succession rule"; "Change classes + amendment procedure"; "A27 identities: immutable repository id, immutable owner id". Its section 4 says: "The Master Plan is ratified by Genesis, not bound by it (A13, DECIDED)." (2) docs/Deferred/README.md says: "Work that was put off, one file per item (`Deferred/DEF-NNNN-<slug>.md`). Each file records why the item was deferred, who deferred it, and when it should resume." Its template holds the line "- Blocks v0.1: <yes | no (why)>". (3) The article OPS-003 has these two further lines in docs/pre-genesis/constitution.md: "- Check: partial. Tool (way 1): pattern rule, every label other than advisory cites a MEASURED row; and a structure rule, every report that AIEOS generates has a section that lists what it does not cover. Review: the whole rule except what the tool part decides, in particular wording that implies a stronger effect without a label, and whether each such section lists what is really not covered. evidence_required: [ai_review]." and "- Severity: blocking. Scope: the DM, the pre-genesis documents and AIEOS's own reports. Applicability: all task types. Enforcement: blocking, pattern_rule, cheap." (4) docs/pre-genesis/decision-matrix.md says: "Label meanings (`authority_effect`):" and then these four lines: "- **preventive** — measured to block the action before it takes effect." "- **detective** — measured to detect the action afterwards, through a channel the acting party cannot alter." "- **advisory** — guidance only, or unmeasured. **Anything unmeasured defaults to advisory.**" "- **manual** — performed by a human.""

C3. The reviews file holds exactly five entries: three decision_agent_review entries (dimension GOV-004, GOV-005, OPS-002; stands_for "human_review"; basis a non-empty text naming the saved hand-back) and two other_model_review entries (dimension SEC-002, OPS-003; models {"reviewer": "claude-haiku-5-5", "implementer": "claude-sonnet-5-5"}, the implementer read from the task.submitted event). Each entry has exactly the keys dimension, evidence_type, commit, outcome, decision_ref, plus its type's own keys.

C4. An entry's outcome is "pass" only if that review's verdict is "passes" and its answer for the article is "not violated"; otherwise "fail". If a review whose verdict is "passes" answers "cannot judge" for an article, no reviews file is written and the worker stops.

C5. Before the first evaluation two decisions are recorded with `aieos decision record <task> ... `: the one that approved the contract and the one that releases the evaluation, which the five entries name. After the first evaluation and before `aieos accept`, a third is recorded the same way: the one that accepts the task, which --by of `aieos accept` names; the command refuses a decision that the log does not hold for the task (held_acceptance_record.py :130-:132).

## 5. Expected findings of the evaluations, and no other

First evaluation: "channel: record <id> keeps its class by a held decision; its standing is advisory" six times (the five review records and the contract approval); "channel: record <id> counts as agent_declared: ..." twice (the evaluation manifest and the observed read set of the launch). Second evaluation: the same, with a seventh "keeps its class" for the held acceptance record. The evaluation is refused, or gives another result, or any other "channel:" finding: stop.

## 6. What the run shows, and the stops

Shown only if all hold: a launched session made exactly the two changes and recorded a handoff; the core wrote the handoff file with the submitted commit; the governor's two results were as section 2 states; the evaluated commit itself is on main; `aieos done` gave DONE; the state commit holds the handoff file; the read-only step of section 2 point 12 gives it as last_handoff.

The case with no handoff call: the session ends done with the change and "handoff: none". The run goes on to DONE if the rest holds, the result says that no handoff was shown, DEF-0095 stays open, and nothing is launched again without its own decision.

An abnormal end (a launch that does not end done, a lost lease, a killed process): no handoff file is expected (specification 7 :100-:103), the worker stops and brings the state to the decision agent, nothing is retried.

Stops, with nothing retried: a launch that does not end done; a change other than the two or no change; a change outside the write set; a CI run of the branch or of main that does not conclude success; a refusal of `aieos run`, `approve`, `decision record`, `evaluate`, `accept` or `done`; a result or a finding that sections 2, 3 and 5 do not state; a "cannot judge" (C4).

The duties of DEF-0152 (closed; kept as practice): the manifest of each evaluation is copied to the lasting folder; every attempt of every CI run is saved and given to evaluate; the decision that approves the contract states that it trusts policy_ref, the contract's base commit.

No decision.acceptance record of this run is relied upon for the v0.1 exit criterion until the refusals of `aieos evaluate` that need the saved CI data or the reviews text are repeated (DEF-0137).

## 7. Kept after the run

In the lasting folder of the session: the launch outputs and listings, the CI files of every attempt, the reviews file, the reviewers' unedited hand-backs and transcripts, the manifests of both evaluations, the handoff file. Each SHA-256 is printed beside the copy.

## 8. The deferred items the run meets

Found by a search of docs/Deferred for "real run" and for the names of the two files (open and waiting items only). Taken: DEF-0095 (point 1, the handoff file in a real session; its Resume when asks for the write, the way into Git by a stated rule and the reader: section 2 points 3, 11 and 12), DEF-0105 (the loop run end to end: section 6). Both are also the files of the write set. Limits, not taken: DEF-0030 (the stale-evidence trigger runs at launch and reports only; roadmap T3, T4); DEF-0076 (hooks of the adapter; roadmap T13); DEF-0100 (inputs of the Resume Check with no full source; T18); DEF-0101 (a change made and undone during a session is not seen); DEF-0115 (a task commit pushed straight to main: the landing is after the acceptance); DEF-0131 (REPLAN is not used); DEF-0137 (section 6); DEF-0148 (the contract is never revised); DEF-0157 (a half-written multi-append: a stop); DEF-0190 (records lowered that no requirement uses: section 5 names them); DEF-0237 (tests of recovery at start); DEF-0245 (the text guard). No status of an item is changed by this record.

## 9. The rehearsal

In a scratch clone at main with a copy of the local store and a stand-in in place of the runtime (no model session, no network; the CI data made from the saved files of TASK-360's branch with the ids replaced; the reviews and two held decisions stand-ins): the contract and its approval were made for a scratch task; the launch gave "run: returned", "end: done", "handoff: written", "work order: 37479 characters", "capture: done", "submit: submitted", "restore: done", "root after: clean"; the two held decisions were recorded; the first evaluation gave NEEDS_REVIEW, IN_REVIEW; `aieos accept` recorded the acceptance; the second gave NEEDS_REVIEW, ACCEPTED; main was fast-forwarded to the task commit; `aieos done` gave "done TASK-9361: done" and status listed it DONE; after the state commit, work_order_inputs gave the handoff file as last_handoff, with the submitted commit in it, and unfiled_handoffs was empty. Departures of the rehearsal: the acceptance named the stand-in that also released the evaluation, so a third held decision was not tried, and the state commit was a plain git commit, not the executor script's. NOT shown by the rehearsal: the real runtime, its hook on the two edits, the real CI of a branch with only these two files, and the reviews.

## 10. What stays the owner's

The sign-in and its renewal; any place or form of the review sessions that the standing yes does not cover; any change of the settings file at a permission prompt; any payment, cost, plan, account or key change; any permission prompt. The run and each launch are decisions of the decision agent (DM A93), the owner told after.
