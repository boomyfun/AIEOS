# DEF-0004: Trust-boundary measurements (A14 step 3)

- Status: open
- Opened: 2026-10-05 (../History/2026-10/2026-10-04-1817-idea-to-cs3v2.md)
- Deferred by: owner. The authorization table at transcript :814 (see the source notes in the session History) marks "Đo probes / đánh dấu MEASURED" as "NO". No measurement was authorized at the end of the session.
- Decision group: B (group B, item 4 of the decision agent's lists; DM A30, A31; Claude never sets MEASURED)
- Blocks v0.1: no (the owner chose 'Giữ như hiện nay' and declined P-GH and P-LOC now, A46; C6 and C13 handled by the owner's own check, A69)
- Scheduled in: v0.2 or later (concept section 16), only if the owner raises it (A46, D-038): no measurement is planned; the matter itself stays the owner's

## What
A14 step 3 covers the measurements P-CRED, P-GH, P-LOC and C13 defined in the MP. Their results decide the DM section C rows. The known parts:
- **P-CRED baseline,** at the minimal level of A39: does Claude run inside the owner's Windows session? Under MP §1.5 and §6, the baseline must run, and its finding be approved, before the owner chooses a hardening configuration. The detailed probe checklist stays out of the public repository (MP §1.3).
- **P-GH.**
  - Claude proposed not to run it before P-GH-3, P-GH-4 and P-GH-7 are updated for A34 (:3539; see DEF-0005).
  - Whether a token with the `workflow` scope can change workflow files is to be measured, not assumed.
- **Owner-side preparation** listed at :939:
  - rulesets R1/R2/R3 configured, disabled, for P-GH-1 (DM B16);
  - a signing key with user presence (A23, C14).
- **C6:** the hook behaviour of the installed Claude Code needs a live test: SessionStart after compaction, and Stop-hook loop protection.
- **C15 and P6** depend on the results (see DEF-0009).

## Why deferred
- Each measurement is the owner's decision (A30 to A32).
- On 2026-10-05 Claude deferred the P-CRED baseline, deciding under the owner's delegation (:3802; decision C, :3834).
- The v3 draft of the minimal baseline was not adopted.

## Resume when
The owner authorizes a specific measurement in their own words.

## Depends on
- DEF-0005 (MP fixes).
- The owner's time to run or supervise the authoritative run (A30).

## Log
- 2026-10-05: MP written and committed in 238fae0 (:749, :939).
- 2026-10-05: P-CRED minimal baseline drafted v1 to v3; v3 was shown in chat only (:3677), then deferred (:3834).
- 2026-10-06: the owner said yes to the minimal baseline scope ("đồng ý tất cả.", :4443), recorded as A39 in 79f5a39. Still no measurement authorized.
- 2026-10-06 (session 02bd7476): the owner wrote (:1299), about the questions and the baseline file Claude had sent: "những câu hỏi này hay file lần kiểm tra bào mật đầu tiên chẳng có ý nghĩa gì. Phiên bản Claude hay thông tin về máy chẳng để làm cái gì. ĐỪNG BAO GIỜ HỎI LẠI VỀ VẤN ĐỀ NÀY, NÓ KHÔNG ĐI VÀO TRỌNG TÂM CÔNG VIỆC LÀ BUILD AIEOS, giống như việc tôi yêu cầu Agent phải kiểm soát Claude để Claude làm đúng công việc, không được sai hướng, không lan man. Vậy mà giờ Agent lại đang đi sai hướng, lan man, vòng vo" Status: set aside by the owner (2026-10-06). Claude does not raise this again; it reopens only if the owner raises it in their own words (decision file D-038). ../History/2026-10/2026-10-06-2149-new-duties-and-owner-refocus.md
- 2026-10-06 (session 02bd7476): the owner wrote "hãy hoàn thành nốt đi, hãy làm đầy đủ" (:1711), quoting Claude's account of A14 steps 1-4, and "Hãy hoàn thành đi" (:1723). Status: resumed (2026-10-06) (decision file D-043; DM A45). Next: the A39 minimal P-CRED baseline, run by the owner (A30). ../History/2026-10/2026-10-06-2309-a14-steps-2-to-4.md
- 2026-10-07 (session 02bd7476): the minimal P-CRED baseline (A39) ran: the owner's native check (:1872) and the owner's approval (:1927). Result FAIL, not exhaustive (`docs/pre-genesis/measurements/P-CRED-baseline-2026-10-07.md`). Remaining: the owner's hardening choice (MP §1.5), then the re-measurement, P-GH, P-LOC and C13. ../History/2026-10/2026-10-06-2309-a14-steps-2-to-4.md
- 2026-10-06 (session 02bd7476): the owner chose "c. Giữ như hiện nay" (:2195) among Claude's hardening options, and answered "không" (:2228) to doing P-GH and P-LOC now. Recorded in DM A46. No re-measurement while no hardening is applied; P-GH and P-LOC can be run later. Status stays resumed. ../History/2026-10/2026-10-07-0033-hardening-choice-and-step-3-close.md
- 2026-10-07 (session 2963e747): the Log line above dated 2026-10-06 refers to answers given on 2026-10-07, local time (00:33 and 00:41; session 02bd7476, :2195, :2228). No work on this item is active after A46, so its status goes from resumed to open. It resumes only if the owner asks for P-GH or P-LOC, or chooses hardening option a or b (A46); Claude does not raise it (decision file D-038). Decision files D-055, D-056. ../History/2026-10/2026-10-07-0100-a14-steps-1-5-audit.md
- 2026-10-07 (session 883bb3d9): the owner dropped the signing key (DM A49); the owner-side preparation "a signing key with user presence (A23, C14)" is no longer planned. Status stays open; Claude does not raise this item (decision file D-038). Decision files D-072, D-073.
- 2026-10-15 (session d8eb2eb5): the owner stated at :1762 that every point of D-770's question was checked (the machine guards blocking Claude, and Claude's reach to the owner's passwords and account permissions) and that it is safe, with no result or image kept; and decided at :1920 that this check is a measurement, with no re-measurement or proof needed ("Lời tôi nói là bằng chứng."); and answered "1 có/ 2 có" at :1957 to D-787's two questions. Decided by: the owner; recorded as DM A69 (decisions D-787, D-788) with markers on C6 (measured by the owner, result safe), C13 (its precondition met; C13 itself not measured), the P-CRED baseline record (superseded, kept unchanged) and specification 5's point 14 (lifted), in CS-201 (decision D-789). Main's run 261 at that commit failed its OPS-002 step by design (a change to the owner-kept measurements folder), accepted by decision D-790. ../History/2026-10/2026-10-15-0830-the-benchmark-workflow-accepted-and-on-main.md
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass D decision D-5256): read in full; the Resume-when event (the owner authorizes a specific measurement in their own words) is not met; the owner's words recorded in the Log of 2026-10-06 and the decision file D-038 stand and Claude does not raise this item; since DM A73 (2026-10-30, as D-5256 read it) running and approving self-build measurements is the decision agent's, changes to the measurement protocol stay the owner's; no measurement is planned. State: open; Blocks v0.1: no (the owner chose 'Giữ như hiện nay' and declined P-GH and P-LOC now, A46; C6 and C13 handled by the owner's own check, A69); Scheduled in: none.
- 2026-12-03 (session bd47a24b; the C13 design file `docs/plan/c13-control-design.md`; decided by: decision agent (A41, A51), D-8316): gap G4 of the design: the P-GH-7 run and its owner acts (A46 "not run now"; the rulesets and the token scopes; measurement-protocol section 6 step 3 names the owner while DM A73 puts the running of measurements for the self-build with the decision agent: the design decides neither). Status and Resume-when unchanged; Claude does not raise this item (decision file D-038); no owner question is sent.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none"). Claude does not raise this item (D-038); the final report of v0.1 names it for information, with no question. Status, Blocks v0.1 and Resume when are unchanged.
