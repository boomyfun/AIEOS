# DEF-0165: the wording points left after TASK-191 (conformance-files notes, the autonomy docstring, the governor-spec prose)

- Status: open
- Opened: 2026-12-02 (../History/2026-12/2026-12-02-1700-m8-stage-8-task-191-conformance-files-revision-13-and-the-autonomy-docstring-landed-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8269 C7, D-8274 C5, D-8276 (findings 2, 3, 7 and 8) and D-8279 R4 (one item, two parts)
- Decision group: A for part A; part B belongs to a document the owner's yes bound (see What)
- Blocks v0.1: no (every sentence at issue is true or openly scoped; no row, code path or fixture depends on them)
- Scheduled in: none; with the next change of any of the files named in Resume when

## What
TASK-191 corrected two texts (docs/specs/conformance-files.md revision 13 and the module docstring of src/aieos_bootstrap/autonomy.py) in three commits, after three reviews. The points below were found and ruled "defer, no fourth commit" (D-8276); none is a defect of the landed text.

Part A (a self-build task, group A; files docs/specs/conformance-files.md, src/aieos_bootstrap/autonomy.py, tests/unit/test_autonomy.py):
1. The section 10 note (revision 13) and the docstring of autonomy.py lines 11-12 now differ in the scope of the status-sourcing rule: the note is the accurate one; P-CRED and CI_CLASS_VERIFIED have no stated source rule. The docstring says "the statuses only from pinned values (assurance-model.md section 6; INV-011)"; INV-011 (docs/pre-genesis/constitution.md :79) requires a pinned read only for the C13 status, and assurance-model.md section 6 (:95) speaks of an approved, versioned policy; it names C13 and P-CRED only as conditions (:90, :97), not where their statuses are read from. The lines date from TASK-036, and the phrase "only from pinned values" is pinned by tests/unit/test_autonomy.py (the docstring phrases it checks, :271-280); correcting the citation needs that test changed with it (D-8276), so it is a task of its own.
2. The docstring bullet of autonomy.py lines 16-17 says "gov-AIEOS gives neither key, so its row 4 stays unreachable"; the "so" covers only the derivation path. `evaluate` accepts `autonomy_allowed` from any direct caller (governor.py :191-192 and :492-493; governor-spec.md section 3.2, the row "autonomy (optional)"); no caller in src does (a grep of src found the literal only in governor.py). Add the direct-caller path.
3. Neither the section 10 note nor the docstring bullet says that the autonomy input is only the policy's half of row 4 (autonomy.py :8-10 and the governor-spec row say it): state it at line 122 of conformance-files.md and in docstring lines 14-17.
4. The section 10 table row `values` (conformance-files.md line 116) says the keys are "the keys of the governor's derivation at the base" and names neither `levels` nor `status`; the note at line 122 supplies them. Name them in the row at the next revision of the file.
5. conformance-files.md line 6 says the proposed choices are "listed in section 11"; since revision 10 they are in section 12 (pre-existing, not touched by TASK-191).

Part B (a document the owner's yes bound: docs/pre-genesis/governor-spec.md): the prose of the row "autonomy (optional)" (section 3.2, line 51) names levels, status and touches as the inputs of the derivation and does not name the risk class and the allowance `auto_accept`, which governor.py :642 and :657-661 also pass to the autonomy input. Fix it at that document's next revision. Its revision 6 was approved by the owner's yes (DM A86, in the Genesis version 5 package), so this part is not decided here and is not a self-build act.

If this is not done: a reader of the notes or of the docstring can take the status checks as the whole condition, or the docstring's "so" as covering a direct call of `evaluate`; none changes what the governor does.

## Why deferred
Each point is outside the scope that TASK-191's contract allowed after the correction route was chosen (a fourth commit would cost about a dozen decisions for sentences that are true or openly scoped, D-8276), and point 1 needs a test changed with a docstring that a test pins.

## Resume when
The next change of docs/specs/conformance-files.md, of the module docstring of src/aieos_bootstrap/autonomy.py or of tests/unit/test_autonomy.py (part A); the next revision of docs/pre-genesis/governor-spec.md (part B).

## Depends on
TASK-191; TASK-190; DEF-0132 (step 3 or any later change of the autonomy input).

## Log
- 2026-12-02: opened, in the records commit of TASK-191 (decisions D-8269 C7, D-8274 C5, D-8276, D-8279 R4).
- 2026-12-09 (session 3f15befe; TASK-257, docs/runs/TASK-257-acceptance.md; decided by: decision agent (A41, A51), D-9673 and D-9675): TASK-257 changed src/aieos_bootstrap/autonomy.py and tests/unit/test_autonomy.py and does not serve or close this item (its contract said by mistake that no open item named these files: the erratum is in the acceptance); the points of this item remain. Status unchanged.
- 2026-12-11 (session a8e50aac; TASK-281, task commit 02c0a203b0a45df94d9159f476086b89e7911aad, docs/runs/TASK-281-acceptance.md; decided by: decision agent (A41, A51), D-10058): stays open. TASK-281 changed the module docstring of src/aieos_bootstrap/autonomy.py (Reading R1 only) and does not serve this item, for the reason its contract gives (docs/tasks/TASK-281.yaml :7): its part A needs a change of a phrase that tests/unit/test_autonomy.py pins and of docs/specs/conformance-files.md, and its part B is the owner's. Status unchanged.
- 2026-12-28 (session a8e50aac; conformance-files revision 18; decided by: decision agent (A41, A51), D-11795 and D-11796): taken: point 3 in the conformance note only, and points 4 and 5. The item stays open for the rest.
- 2026-12-28 (session a8e50aac; TASK-366, docs/runs/TASK-366-acceptance.md; decided by: decision agent (A41, A51), D-11804): points left by the reviews, no behaviour: governor.py:13-14 and :699 still say that nothing supplies the statuses (for the next task that changes governor.py); decision_replay.py:99-102 does not name _record_id; records.py:598-599 says "these four"; evaluation.py:63-65 and :195-198 simplify; evaluate_command.py:41 and :70-73; evaluation_policy.py "exactly the six keys" and the record of p_cred written as <scalar>. Tests, for the clean-up task: the name test_row_4_needs_both_statuses shows less than it says; no test goes from the command to the status with a newly read answer; only the status of the bound values is compared; a test name, an unused name P_CRED and a space; a test comment and pinned base behaviour; the levels={} tests check the derivation's arguments, not the decision. Status unchanged.
- 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11810): two points of governor-spec.md :51, a bound document, so both wait for the next Genesis amendment: it still says that nothing in the self-build supplies CI_CLASS_VERIFIED, while since TASK-366 the evaluation can supply it where the policy holds `levels`, which it does not today; and it says that the self-build's caller does not yet leave out symlinks and submodules, which TASK-192 did (DEF-0132). The line states too little and nothing is accepted wrongly. Status and Blocks v0.1 unchanged.
- 2026-12-28 (session 4f6b121c; TASK-367, docs/runs/TASK-367-acceptance.md; decided by: decision agent (A41, A51), D-11821): answered: "no test goes from the command to the status with a newly read answer" (TASK-366 entry above) by TASK367TheCommandAtL2 in tests/unit/test_evaluation_sources.py. Two wording points of the new tests, for the clean-up task: "the code asks this of all the records" does not say what "this" is, and the class docstring speaks of three changes where the run with the switch off has two. Status unchanged.
- 2026-12-28 (session 4f6b121c; TASK-370, docs/runs/TASK-370-acceptance.md; decided by: decision agent (A41, A51), D-11865 and D-11867): done by TASK-370: the words "these four" in records.py. The points in other files stay. Status and Blocks v0.1 are unchanged.
