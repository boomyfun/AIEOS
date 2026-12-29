# DEF-0008: Whether and where cross-model review is used

- Status: open
- Opened: 2026-10-05 (../History/2026-10/2026-10-04-1817-idea-to-cs3v2.md)
- Deferred by: owner ("Tôi không yêu cầu thêm một blind pass khác vendor ở bước này.", transcript :2107). The words came in a pasted block written as the trust root's decision (see the source notes in the session History).
- Decision group: B (A6 is an owner decision; decision agent group B, items 6 and 7)
- Blocks v0.1: no (gov-AIEOS settled by the owner at A59, A60 and F14; CR-001 E10 stays open only for AIEOS projects)
- Scheduled in: v0.2 or later (concept section 16): settled for the self-build (A59, A60), open only for AIEOS projects (CR-001 E10); the matter itself stays the owner's

## What
- **The conflict.** Concept §9.2 (line 703) requires `ai_review (cross-model)` in the default profile for high-risk tasks. A6 says only Claude Code builds AIEOS. B18 (4) records a possible conflict for the self-build, including what "cross-model" means. The REG-0-lite closure record says to decide it at A14 step 6.
- **Another vendor's model.** A blind pass or review by another vendor's model is not requested now. Using one later needs a new trust-root decision (:2107). D2 allows output from another vendor only as labelled advisory data (:1664; see the source notes in the session History).
- **Claude's proposal.** Claude proposed cross-model review for reserved changes and specs (:1474). Not decided.
- **Current practice.** All reviews so far, the blind pass and the decision agent use the same model family. The owner accepted this at :2107 and :4361.

## Why deferred
It is not needed before A14 step 6, and the owner did not request it now.

## Resume when
At A14 step 6 (assurance model), or when the owner raises it.

## Depends on
Nothing.

## Log
- 2026-10-05: same-model blind pass accepted for D5 (:2107).
- 2026-10-05: B18 (4) recorded by CS-2 (5390902).
- 2026-10-07 (session 2963e747): CR-001 was approved by the owner ("kết quả: có; đính chính: có", session 02bd7476, transcript :1927) with E10 left open, to be decided at A14 step 6; this item tracks it. Decision files D-055, D-056. ../History/2026-10/2026-10-07-0100-a14-steps-1-5-audit.md
- 2026-10-07 (session 2963e747): the owner was asked how the concept's cross-model review entry is treated for the AIEOS self-build (options a to d, recommendation a; decision file D-061). No answer yet. The proposed assurance model §5 records the consequence while E10 is open: if the high and critical defaults apply before v0.2, such tasks cannot complete their evidence requirement; which profile applies in v0.1 and how such tasks are handled meanwhile are the owner's (decision file D-062). ../History/2026-10/2026-10-07-0100-a14-steps-1-5-audit.md
- 2026-10-07 (session 2963e747): the owner answered "Câu trả lời là b" (:1152), after asking what option b means (:1115; Claude's explanation :1119): high-risk work of the AIEOS self-build is reviewed by a different Claude model, advisory only. Recorded as DM A47 and in the assurance model §5 (decision file D-064). Whether this meets the concept's cross-model entry stays open (CR-001 E10); status stays open. ../History/2026-10/2026-10-07-0100-a14-steps-1-5-audit.md
- 2026-10-07 (session 883bb3d9): the owner chose AI approval in the owner's place for the AIEOS self-build (DM A51), which needs a further errata, CR-002, touching concept line 706 among others (DEF-0019); whether CR-002 also settles E10 is decided when it is drafted. Status stays open. Decision files D-072, D-073.
- 2026-10-07 (session 1dace763): CR-002 (DM A52) keeps CR-001 E10 open. For gov-AIEOS, a review by a Claude model other than the one that did the work now counts for non-cross-model `ai_review` entries (way 2), not for the cross-model entry; for AIEOS, other vendors are not excluded (CR-002 part 9). Status stays open. Decision files D-086, D-087.
- 2026-10-08 (session 48cbdbd4): the owner answered "Kết hợp cách 1 và cách 2" (:1418) to the question of decision D-159 on how high and critical tasks of gov-AIEOS meet the cross-model entry, recorded as DM A59 (revision 36) and read by decision D-162 in its narrower sense: both a review by a Claude model other than the implementer's and the decision agent's own review. CR-001 E10 closes when its text and the follow-on texts are approved, with a Genesis amendment. Status stays open. Decision files D-159, D-162, D-164.
- 2026-10-08 (session 5822a9d1): the owner answered "1 có" (:1433) to the question of decision D-170 on the exact texts of the Genesis amendment to version 2; CR-001 E10 has its text for gov-AIEOS, added by commit 4645125 and ratified as recorded in DM rows A60 and F14: the cross-model entry of high and critical tasks is met only by both a review on a Claude model other than the implementer's and the decision agent's own review. For AIEOS projects E10 stays open, so the status stays open. Decision files D-169 to D-172.
- 2026-10-08 (session 0b380044): DM rows B3 and B4 got dated notes (revision 38) naming the pair that meets the cross-model entry of high and critical tasks of gov-AIEOS; the risk rules revision 2 and the Master Plan revision 2 carry it (DM F15, F17). For AIEOS projects E10 stays open, so the status stays open. Decision files D-175 to D-177.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass D decision D-5256): read in full; the Resume-when event (A14 step 6) was met on 2026-10-07, decision matrix line 109 saying that step 6 is done (D-5256); the owner answered at A47, A59 and A60 (Log); what stays open is CR-001 E10 for AIEOS projects, a concept erratum and so the owner's (A22 as D-5256 read it). State: open; Blocks v0.1: no (gov-AIEOS settled by the owner at A59, A60 and F14; CR-001 E10 stays open only for AIEOS projects); Scheduled in: none.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none"). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11927): the owner answered question 3 of D-11913 with yes (decision matrix row A110): in a user's project a review by another model than the working one counts as independent, though both are of one maker. The point that CR-001 E10 left open for AIEOS projects is answered; its text comes with the one Genesis amendment of `docs/plan/v0.2-plan.md` section 8, and this item closes when that amendment is in force. No new finding. Status and Blocks v0.1 are unchanged.
