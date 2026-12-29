# DEF-0273: a launched session can be given only a task of the lowest risk class

- Status: open
- Opened: 2026-12-29 (D-11903 (3); found while the reading for v0.2 was made)
- Deferred by: decision agent (A41, A51), D-11903 (3)
- Decision group: A (self-build)
- Blocks v0.1: no (the refusal is the concept's own rule, lines 290 and 501, applied to the bound that the owner set at DM A74; no task of v0.1 can remove it without a new owner answer; it fails closed and the exit review tells the owner)
- Scheduled in: v0.2 or later (concept section 16), a candidate for the first work of v0.2; raising the bound stays the owner's

## What
The Resume Check answers "STOP: runtime insufficient" (check 7) for every task above the class low, so a session can be launched only for a low task:
- **A drafting task.** Every `aieos import`, and every `aieos run` whose paths are not all low, writes a task of risk critical (`launcher.py` :2048 and :2283), although the files that a drafting task writes (`docs/proposals/**`) are low by rule R1.
- **A change of code.** In the self-build a change under `src/` or `tests/` is high, because rule R3 covers both folders until an architecture names the components (`resume_log_inputs.py` :41 and :42).
- The run templates allow no shell command (`launcher.py` :2222), so such a session could run no test.

Raising `max_risk` in `.aieos/project.yaml` changes nothing by itself. Four things hold the bound: `adapter_declaration.py` :225 and :226 answer "low" for every declared adapter; `writer.write_policy` is create-only (DEF-0120); the evaluator list needs the owner's reversal of A82 (DEF-0121); the form of a measurement is open and the owner's (specification 2 :252 and :253).

Found by reading and from the tests of TASK-117, not by a launch. All 23 contracts in `.aieos/tasks` are low.

If this is not done: no launched session can draft the proposals of an idea or write software.

## Why deferred
The bound is the owner's (DM A74): every higher class stays blocked until a measurement.

## Resume when
The owner answers a question on the bound, or the plan of v0.2 is drawn up.

## Depends on
Nothing. Related: DEF-0101, DEF-0105, DEF-0120, DEF-0121.

## Log
- 2026-12-29: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-11903 (3) and D-11909).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11912 (3)): the owner answered a question on the bound: decision matrix row A106. AIEOS may give an AI the drafting of a task list and the writing and trying of software, with no further measurement awaited. Two facts that "Why deferred" leaves out: row A69 (2) of 2026-10-15 had already allowed Claude tasks above low risk through the AI tool, and D-4737 read it together with A74, so that A69 kept its effect outside the core while the launcher stayed at low. The first event of "Resume when" has come. The code is not changed: the four things that hold the bound still hold it, and the evaluator list comes first (DEF-0121). No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11913 (3)): two new findings of the reading for the plan of v0.2 (`docs/plan/v0.2-plan.md` section 2; by reading, nothing was run). (F5) A drafting task that `aieos run` makes cannot be accepted even when a session may be given it: its plan has G0 and "G3 review" (`launcher.py` :2272 to :2286), the governor takes gate results only from CI (`governor.py` :446), and no CI step is a review, so the answer is INSUFFICIENT_EVIDENCE. Row A82 (2) let that check be replaced for small tasks only (DEF-0153, done); for drafting tasks the owner is asked (question 1 of D-11913). (F7) A session cannot run the software it writes: the lists of allowed commands are empty, and their check refuses a first word such as `python` on purpose; that form is carried by DEF-0077. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11924): of the four things that "What" says hold the bound, the evaluator list no longer does: `.aieos/project.yaml` stands in both lists since TASK-373 (landed at D-11922; DEF-0121 is done). Three still hold it: `adapter_declaration.py` :225 and :226 answer "low" for every declared adapter; `writer.write_policy` is create-only (DEF-0120); the form of a measurement is open and the owner's. For a drafting task the third is no longer awaited: specification 2 revision 55 states a reading that rests on the grant of row A106 and on no measurement. It is text only; the code still answers "low". No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11927): the owner answered question 1 of D-11913 with yes (decision matrix row A108): in the plan of a drafting task, from an idea or from an existing project, rule checks may stand in place of the check "review". That opens step 5 of piece A, which takes finding F5 with a contract of its own. The code of the bound is TASK-374, only for the task that `aieos run` makes; the task of `aieos import` stays at low. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11929): revision 2 of `docs/plan/v0.2-plan.md` names the import half of this item as the work of its new piece C2: the task of `aieos import` stays at "low", while its template is critical and says "owner_kept_act: true", so no existing project can start that way yet, and the owner wants existing projects in v0.2 (decision matrix row A111). TASK-374 is unchanged. No new finding. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; TASK-374, docs/runs/TASK-374-acceptance.md; decided by: decision agent (A41, A51), D-11933; landed at D-11934): the code of the bound is built, only for the task that `aieos run` makes: `adapter_declaration.granted_reading`, called by step 6a of `launcher.start`, gives "critical" when the policy file holds the line `granted_work: [drafting]`. The policy file does not hold it, so today every launched session is still given low tasks only. The task of `aieos import` stays at low with the grant too, and the writing of software waits for piece C. Still to come for a drafting task: rule checks in place of the check "review" (step 5 of piece A, row A108) and the grant itself (step 7), each with its own decision. No new finding. Status and Blocks v0.1 are unchanged.
