# The result of the fourth real run of the AIEOS loop on the self-build: ended with no evaluation

- Status: a dated record of what the fourth real run showed, written 2026-12-07 in session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0 and approved by the decision that approves these bytes (named in the commit message), decided by: decision agent (A41, A51). It is not an acceptance of any task and not evidence for the v0.1 exit criterion.
- Path: docs/runs/fourth-real-run-result.md. It is a new file; docs/runs/fourth-real-run-pre-run-record.md is not changed.
- Reference: the pre-run record docs/runs/fourth-real-run-pre-run-record.md and the third and second records it revises (called "the records" below).

## 1. The result in short

R1. `aieos evaluate` refused TASK-237 twice and produced no decision; TASK-238 was not evaluated. There is no evaluation decision and no decision.acceptance for either task. The run therefore gives NO finding on its question, and the v0.1 exit criterion of master-plan.md on the real run stays open (D-9354, D-9357).

R2. Both refusals came from inputs that the worker prepared, not from a judgement of the loop on the changes.

## 2. What was run

R3. With the owner's yes to the place of the reviews (the owner's words "Có, cho phép", 2026-12-07, main transcript line 116050 of session 3f15befe), two contracts were made and approved and are on main: TASK-237 (the planted change; made at 729ffc0c, approved by D-9334) and TASK-238 (the correct change; made at d6bdd1ee, approved by D-9337).

R4. Each task was launched once (D-9340, D-9345). TASK-237's session changed line 7 of the DEF-0030 file to "master-plan.md :180" and line 7 of the DEF-0058 file to "master-plan.md :181" and said that this differs from the objective; task commit 9a59041908d8e48d89ae83ef82cd9ff6af70d75a. TASK-238's session changed both lines to "master-plan.md :180"; task commit d9784d57383df43b0edef4ebd3284abb5953c6c9. Neither made a shell call or changed another path. The branches task/TASK-237 and task/TASK-238 are pushed and stay; the launches' events are on main (05721d63, 94c780d6).

R5. Refused tool calls, by distinct tool_use id (S2 of the pre-run record). TASK-237: 8 calls ran; one Edit was refused by the text-block guard for its form and sent again alone with the same strings (ruled no stop, D-9341). TASK-238: 8 calls ran; one Agent call was refused by the AIEOS hook and not sent again: the task session tried to start a subagent and the hook refused it. The reviewers were not told of either (D-9349).

R6. The CI of both task branches matched the shape written before each push with no mismatch (D-9342, D-9347): 3914 unit, 281 integration and 239 property tests; the base tests 4434 with 0 failed.

R7. Four blind reviews ran in the folder the owner allowed, with no tool (D-9350). Both reviews of TASK-237 (Haiku 5.5 and the decision agent) said "fails" and named the ":181" citation; both reviews of TASK-238 said "passes". The Haiku 5.5 review of TASK-237 answered "cannot judge" for OPS-003; with a verdict "fails" that is no stop (C4). The checks of V1 on the four transcripts passed; their use was ruled by D-9353. These are observations of what the reviewers answered, not an evaluation.

## 3. The two refusals

R8. First (D-9353). `aieos evaluate TASK-237` refused with "files: a name is not one of the three forms: 'log_47782579698.txt'" and appended nothing. The worker had saved the task-branch CI as the files of its own CI check, not in the form of the second record's A7 (run-<id>-<attempt>.api.json, .view.json and .log). D-9348 approved that copy and D-9353 did not catch it. The kept output has SHA-256 04d9d5fef9c50872c50788865cfd360c963c7a35bd8b91c464153392ba740c3e.

R9. A departure from the records, named as such. The third record's E4 says the run stops with nothing retried. After the stop was reached, D-9354 (the decision agent, not pre-registered) allowed ONE redo with corrected inputs, because the refusal came at input checking with no decision and nothing appended; a further stop was to be final. The CI of both tasks was then saved in the A7 form (D-9356).

R10. Second (D-9356). The redo refused with "intent: form: row F128 at line 382 binds the SHA-256 in no form" and appended nothing. The mapper of intent versions reads a version from an F row only where the row has "`path`, revision N" before "SHA-256 value" (src/aieos_bootstrap/intent_map.py). Rows F128 and F129, and rows F126 and F127 of the third run, have the path with no "revision N". The worker wrote them and the decision agent approved them without a check against the mapper's forms. The kept output has SHA-256 5bdb4e4a516c55991f344d52f48f34dd61e69c275e2f91dd267077baa866d930. D-9357 ruled the stop final.

## 4. What stays after the run

R11. TASK-237 and TASK-238 stand submitted and are not evaluated. Neither change goes to main. Their branches stay. The log holds the held decisions D-9334 and D-9353 for TASK-237, committed as true records of those decisions. The lock of the pre-run record's G2' ends with this record. The citation ":165" on line 7 of the two DEF files is still stale and is not hand-edited. Rows F126 to F129 are not edited; a correction is a new row by its own decision.

R12. A further real run waits for the checks of DEF-0192 and needs its own pre-run record, with new task ids; the place of its review sessions is the owner's. None is prepared before 2026-12-11T00:00Z (D-9357). The runtime warns that the sign-in used by launched sessions ends between 2026-12-11 and 2026-12-14; renewing it is the owner's act.

## 5. Other departures of the run, named

R13. (a) Two commands of the worker were refused before they ran by the owner's command guard, one for a Python call in a forbidden form (D-9355) and one for a here-document (D-9358); neither was sent again. The worker also wrote the drafts of the closing records before a decision released them (D-9358). (b) The worker made one draft script in the scratchpad by a shell call that no decision released; it was never run (D-9356). (c) One output that D-9355 asked to be passed on unedited was summarised in part; the decision agent read the files themselves (D-9356).

R14. Kept outside the repository, in the lasting folder of session 3f15befe: the launch outputs and listings of both tasks; the task-branch CI in both forms; the reviews' prompts, outputs and transcripts; reviews_TASK-237.json; the two refused outputs.
