# TASK-181 acceptance (session 228f426b-33cd-4e2a-bb1d-86cdfeccd36d; 2026-11-29). Accepted; decided by: decision agent (A41, A51), decision D-8003 (the task, bound to commit 97731c878780bc8f81c23562afde56cc1e585a39, to the contract at 6dc22e91c0a8fd579413d3065f72db604fbeec50 and to the pins). The text is written by the worker from the decisions D-7973 to D-8006 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-181, one task commit 97731c878780bc8f81c23562afde56cc1e585a39 (tree 381b89743239ea32f745466eaeb6808bfc1421a2) on the contract commit 6dc22e91c0a8fd579413d3065f72db604fbeec50 (docs/tasks/TASK-181.yaml, sha256 cd5f906e2122821a5061688b05d54094acedbcfbc4559950b97f4e38c7a42ca7, base_commit 4886a53e7a7f3ca7ad1b5a716b21efe889d36b3b). B2-1, the first task of the second batch's clean-up series (DEF-0027, DEF-0067, DEF-0069; D-7967, D-7973). Risk high. Seven paths, tests only (sha256 of the committed bytes):
- M tests/integration/test_conformance_rc_set.py b0fa82cdbe74e4f1339dcd077b123c51450504deed485871aee385c1d0f1a998
- M tests/integration/test_writer_files.py fa6f3b78550e0e29dd774ef3e7bfcf1ac8b3fcef098522ba412566d2455bf963
- M tests/unit/test_adapter.py 1af64df531519bd9b9d71e10122b6092cc2bb510fbd29a71e2e4df44b8c08789
- M tests/unit/test_conformance_rc_files.py 273e692ad1c312e6607ca5952fc5c3722ec4ceb9ba5eb318dd479e5d06a40b7f
- M tests/unit/test_evaluation_violation.py 2147d7c9cefc2c49f6f3daab7a087129eec9c3448f4ee4eb43c5688361c58212
- M tests/unit/test_replay.py ff033827f0543e2cda001c783b49f6058c86e81bd648edfa41194fd9fb9e35b4
- M tests/unit/test_violation.py 713ebe96bc26eac95934e983053c2805c25e87b2667ff03cfa78fdc96ed47322
Diff sha256 4bfff08ae96b555d14c4043aab762ecb199b031a8302a38c00374fd4e066a680. No file of src, bench, native or .github changes.

## Superseded contracts
- TASK-179 (docs/tasks/TASK-179.yaml, 822946229bc033ba7bf65a91a886c9f4bfa5a611): never executed and not accepted; superseded by TASK-180, because the repository test R9OwnTests refused the naming it ordered and G0 reads only the commit that adds a contract file (D-7981, D-7982; L-0019).
- TASK-180 (docs/tasks/TASK-180.yaml, 4886a53e7a7f3ca7ad1b5a716b21efe889d36b3b): run (task commit f6dc02ff2c36b745551e728086b5631de4de7771), failed the CI at deterministic_rule (one finding, run 46192240290: the new module tests/integration/test_violation_writer.py imports tempfile, which that step allows in three writer test modules only), not accepted, superseded by TASK-181 (D-7993; L-0019). The branch task/TASK-180 stays, locally and on GitHub.

## The route (decisions)
D-7973 and D-7974 (B2-1 and TASK-179's points); D-7975 to D-7980 (TASK-179's contract and its work); D-7981, D-7982 (supersession by TASK-180); D-7983 to D-7988 (TASK-180's contract, on main); D-7989 to D-7992 (its work, review, commit and push); D-7993 (its CI failure; TASK-181); D-7994, D-7995 (TASK-181's contract draft, review and commit; D-7993's premise on TASK-178 withdrawn); D-7996, D-7997 (the contract on its branch and on main); D-7998 to D-8001 (the task work, checks, review and commit); D-8002 (the branch push); D-8003 (this acceptance, with the decision agent's review); D-8004 (the landing); D-8005 (main's CI).

## The CI
Branch task/TASK-181, head 97731c87: aieos-checks 46198491869 and aieos-native 46198491877, event push, attempt 1, success; 26 and 19 conclusion fields, all success; read in the fetched logs (log_46198491869.txt sha256 99f61e3b5347b2c492c0c76820afe2b9fac33777f187bfa0a93263392eb8d218; log_46198491877.txt 989e430582d1799f515b6d11be6acf3ec8ab6c302a5c0dbcd2322f3ad04ecb3f) against the shape written before the push (expected_shape_task_181.txt sha256 4352357c36e4da583e46483ecd2ab96d08cdfdc5e9b52b4edd91cb27f76ea5a0), judged at D-8003 as matching. Lines:
- "G0 detect: task TASK-181 contract commit 6dc22e91c0a8fd579413d3065f72db604fbeec50 base 4886a53e7a7f3ca7ad1b5a716b21efe889d36b3b"
- "G0 contract sha256 cd5f906e2122821a5061688b05d54094acedbcfbc4559950b97f4e38c7a42ca7"
- "GOV-003 base tests: 3996 run, 0 failed, tests from 4886a53e7a7f3ca7ad1b5a716b21efe889d36b3b, src from 97731c878780bc8f81c23562afde56cc1e585a39"
Also: "G0 scope: task TASK-181, commits 1, paths 7, failures 0"; "Ran 3518 tests", "Ran 256 tests" and "Ran 229 tests", each OK; "deterministic_rule: files 289, changed paths 7, findings 0"; "OPS-003: files 289, findings 0"; bandit "No issues identified."; the lint step printed no finding and passed with the run; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 7 changed paths are owner-kept"; "GOV-003 evaluator change: yes (7 of 7 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; "replay: event logs 1, decision records: 10, replayed and passed: 8, failed: 0, not replayed (violation path): 2"; "conformance base run: outcome pass, record conformance-run-c4a103e8e93dd894668141e075de3968c2881db6284ac67ee658a08fa03162d0"; no candidate run; native PASS and ok on linux and windows. Pins: AIEOS_PINNED_GOVERNOR 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f, AIEOS_PINNED_RESUME_CHECK b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76, both previous values empty.
Main, head 97731c87: aieos-checks 46199626548 and aieos-native 46199626673, event push, attempt 1, success; 26 and 19 success conclusions, read against the shape written before the push of main (expected_shape_main_task_181.txt, sha256 10de33791d32ce0ce05d609384d0f5b3f5cfb609cd74659e79b199900ef16997) in the fetched logs (log_46199626548.txt sha256 b8516f59122f07d8a1d76326d8c50c5ef675c87821484697a25edfd08b3e069d; log_46199626673.txt 1b6d8eb2cf5cd0098850deffdc2e006e7fd62f375189dcc71c0a832430f86fb0), judged at D-8005 as matching: no task on main, the seven paths, SEC-003 0, "conformance base run: outcome pass" with the same record id as on the branch, "conformance candidate run: a push to main; no candidate run", and native PASS and ok on linux and windows. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI.
- The suite by 24 slices, each under timeout 110: on the task tree 4003 run, 0 bad, 1 skipped; on a clone at 6dc22e91 3996 run, 0 bad, 1 skipped; each union equal to the discovered modules (D-7998). Reading (the worker's and D-7998's, not the contract's words): the task changes only tests/, so the base commit's suite on that clone is AC9's "base tests on the task tree"; the CI's GOV-003 base-tests line is quoted above.
- The seven changed test files alone: all passed (D-7998).
- The workflow's eleven task-bound blocks on a scratch commit of the final tree (D-7993 C3; blocks_task.txt sha256 951202c916457d273737958dafea7d97557b7ee28be53ef5e0505513acda5914): all exit 0, deterministic_rule and OPS-003 findings 0. The G1 build, the test steps, the replay, the conformance runs, bandit, pyflakes and the base tests were not run as blocks.
- The scans of the added lines: secret 0, e-mail or GitHub URL 0, effect labels 0; no added line over 120 characters; exactly the seven paths. Dry and real commit scans 0; OPS-003 0.

### The broken copies (AC9)
broken_181.py (broken_out_181.txt sha256 242b4e067661547f85b6eb14673ca1009e5ed16cbcdfd5a192765ce783938f29): on 13 copies every expected test failed (AC1; AC2 with one byte appended to each pinned file; AC3 two; AC4; AC5; AC6; AC7 three; AC10). AC2 asks for one byte changed: broken2_181.py failed before running any copy, because tests/conformance/set.py holds no comment line it assumed (the worker's unchecked assumption); under D-8000 broken2b_181.py ran three copies with exactly one byte changed at equal length and the pin test failed on each, with no errors, so each failure was an assertion failure (broken2b_out_181.txt sha256 be5983009b1537e1a4477e41eb67c151e48375f16c2064d71bbcb3fc8f34489a).

## Reviews
- Contract: one claude-haiku-5-5 review of the draft v1, not flagged (review_contract_report.txt 950056778f6d5edf152de1833a21e70a4a3e6061fb7f1e1e9d8867529e37e891); findings applied in v2 or kept with reasons (D-7995). Its first finding showed that a statement of the worker (that a departure in TASK-178's CI had been missed) was false; docs/runs/TASK-178-acceptance.md :16 records it. D-7995 withdrew the part of D-7993 that rested on it.
- other_model_review (the task work by claude-sonnet-5-5, the worker's statement; the review by claude-haiku-5-5 in its own session, another model of the same vendor, not an independent review), way-2, over the change: review_task_report.txt c0b5081583294a3d37d339968eaafa2d41b151cdf0be4c29dbab6ef345cc6c79, not flagged; no logic defect found; its point on the CI's deterministic_rule forms answered by the local block run and the CI; its other points are the limits below or wording (D-8001).
- decision_agent_review: D-8003 (record sha256 d6a933757e163adc26d4f0d41b003b24fd7b948e22022d8114bc37b5022bb83a), bound to the commit, the contract and the pins; AC1 to AC7 and AC10 found met as written; same-lineage evidence, not an independent review.

## Known limits of the tests (D-8003 C5)
- The refused write of tests/unit/test_violation.py answers the reason "store", which is not a reason the writer returns; violation.py reads no reason there.
- The AC7 test counts a kept violation by equality of payload, as evaluation._kept reads payloads without their event type.
- The stand-in grant of tests/unit/test_evaluation_violation.py keeps the three rules AC7 names and omits the writer's session and expiry checks.

## Evidence by criterion (line numbers at 97731c87)
- AC1: MET. test_conformance_rc_files.py :385 (RC-09 excepted from the max_risk part only), :663.
- AC2: MET. test_conformance_rc_set.py :61 (the pins), :115.
- AC3: MET. test_violation.py :275, :292, :306.
- AC4: MET. test_replay.py :498.
- AC5: MET. test_replay.py :521.
- AC6: MET. test_writer_files.py :1176, :1180.
- AC7: MET. test_evaluation_violation.py :90, :304, :347, :436.
- AC8: written by this records commit.
- AC9: MET by the runs above, with the AC2 and base-tests statements there.
- AC10: MET. test_adapter.py :32, :351.

## The three items (D-7753 Q0 forms)
Each accepted limit states "Blocks v0.1: no", one line why, and why it is not fixed in this task (master plan section 6 point (6) (c), revision 14). The lines of the form-1 changes are those at 97731c87; the lines cited by the record notes, the limits and the carried points are those of the contract's base_commit 4886a53e, as AC8 cites them (tests/** lines moved with this task).

DEF-0027 (done):
- R5-3 (:37 of the item's Log of 2026-11-27) and R3-2 (:13): done (form 1; test_conformance_rc_files.py :385, :663; test_conformance_rc_set.py :61, :115).
- Record notes: its Resume when (:28) names TASK-005b, which does not exist; the D-278 point (:22): TASK-014 changed the two tests (test_conformance_rc_set.py :21, :110, :158); the item's Log of 2026-11-27 calls the RC-09 exception of check_placeholders check_given's; the Log of 2026-10-30 cites the D-278 point as :20, which is :22; R4-1 (:14) overtaken (the Resume Check exists and no module docstring of TASK-005's three says otherwise).
- Not open: R1-1, R4-2, R4-3, R5-2 and R5-4 to R5-9, settled by TASK-102 (the Log, :35).
- L1 (R5-1, :15). Blocks v0.1: no, no expected element depends on the placeholder. Not fixed here: the fixtures are frozen (DM F29) and no fixture changes in this task.
- L2 (the stale sentence naming TASK-005b, src/aieos_bootstrap/resume_check.py :31). Blocks v0.1: no, it is docstring wording and changes no result. Not fixed here: the file is pinned by hash and changes only by its own upgrade; src is outside the write set.

DEF-0067 (done):
- D6, D7, D9 and the real-writer test (:11, :14): done (form 1; test_violation.py :275; test_replay.py :498, :521; test_writer_files.py :1176).
- Record notes: "acceptance does not reject" (TASK-053 changed it; test_evaluation_violation.py :201-:222); "record called only by adapter.violation" (adapter.py :287; claude_code_channel.py :263 and session_violation.py :190 now call adapter.violation); readings c2 and c3 (:12) and D3's reading (:15); D1 (:15: no defect exists unless the name is changed); D5 settled by TASK-102 (test_replay.py :433 adds the case without a submission). Reading c1 is held by D9's test.
- Carried: F-a by DEF-0065 :11 (form 4). Not open: D11 (done earlier); D3's test gap, D8, D10, D12, D14, D15 and D16, settled by TASK-102 (:22).
- L3 (:11, READY with no lease after STOP: violation). Blocks v0.1: no, the governor rejects every later evaluation of the task (violation.py :32-:35). Not fixed here: a fix needs a revision of specification 3 or 5 (spec-05 :127 leaves it open).
- L4 (:11, no bound on repeated STOP: violation). Blocks v0.1: no, each repeat stops the session and the evaluation rejects. Not fixed here: the bound is an open point of specification 5 (:127).
- L5 (:11, a fence refusal's record labelled refused_submission). Blocks v0.1: no, the refusal is recorded and nothing is accepted. Not fixed here: a new label is an event-log change of src and of the specification.
- L6 (:11, no hook observed; C6 unmeasured). Blocks v0.1: no, it is stated as unmeasured and claims nothing. Not fixed here: it needs a hook observation, which this tests-only task cannot make.
- L7 (:11, no observed read-set call). Blocks v0.1: no, it is stated as unobserved. Not fixed here: it needs a hook or a measurement, neither made here.
- L8 (D4, :15: str and dict subclasses pass the argument check). Blocks v0.1: no, the writer checks the form and the fence again, so nothing fails open. Not fixed here: a change rewrites violation.py, whose code test_evaluation_violation.py :294-:310 pins, and src is outside the write set.
- L9 (D13, :15: reads of the writer's result outside a try). Blocks v0.1: no, unreachable with the real writer by the item's reading, and test_writer_files.py :1180 runs the real writer. Not fixed here: src is outside the write set.

DEF-0069 (done):
- D4, D9 and the real-writer test (:13, :14): done (form 1; test_evaluation_violation.py :304, :436; test_writer_files.py :1176).
- Record notes: TASK-054's part (:11) and D1 (:12) done (the Log of 2026-10-16; D1 closed for blocking records, its "fail" gap carried by DEF-0070, done; evaluation.py :337-:340); D10: erratum E1 to AC2 of TASK-053, decision D-1016 (not the "E1 to E3" of its contract revision 1, D-1013, TASK-053.yaml :8), recorded in the decision files with the contract unchanged (D-359), already says that a rerun while the task is still evaluable gives "duplicate" and after a REJECT is refused with reason "state" (evaluation.py :45-:46; test_evaluation_violation.py :213-:214, :336-:337; the History page of 2026-10-16 1712, :40 and :42; DEF-0068 :9, :19); "no conformance set or fixture changed" (ADV-02's fixture is frozen by TASK-059, test_conformance_rc_set.py :30-:32); violation.py :49, replay.py :56 and evaluation.py :133 and :138-:139 state the limits of TASK-052, of TASK-051 and TASK-052, and of TASK-053, true as stated and now complemented by the test of AC6. D6 not open.
- Shared limits stated above and cited, not recounted: READY (L3), no bound (L4), refused_submission (L5), C6 (L6), observed read-set (L7). F-a carried by DEF-0065 :11 (form 4).
- L10 (:14, the whole-log span: a violation makes every later evaluation reject where the task is evaluable). Blocks v0.1: no, it fails closed. Not fixed here: a narrower span was rejected because a violation could be laundered by re-approving (TASK-053.yaml :19-:23).

## Exit condition (TASK-181.yaml exit_conditions)
- "all gates pass": met on the task branch (G0 scope above; G1 and G2: the CI; G3: the CI lines and this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied ... before any fast-forward of main": met (the other_model_review and the decision_agent_review above).
- "the task acceptance by the decision agent before any landing step": D-8003, before D-8004.
- "the CI runs of the accepted commit succeed": met on the branch and on main (D-8003, D-8005).

## GOV-003
The task changes evaluator paths (tests/**), so GOV-003 does not hold for the commit and is not claimed to hold (a stated departure, DEF-0110), with two controls: the base tests (the line above) and the review by another model with the decision agent's reading. The task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: none. human_attention: 0m.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0027, DEF-0067 and DEF-0069: done as above; the records commit sets their Status. No open item's 'Scheduled in' names TASK-181.
### Touch rule (point (6) (b))
The contract's touch list: DEF-0027, DEF-0047, DEF-0067, DEF-0069, DEF-0139. DEF-0047: not done, its Resume when met by this task, because F4 is a method point on a scratch line checker and F7 a recorded reading (DEF-0047 :27-:28). DEF-0139 (its body names test_writer_files.py, citing :168; at base_commit the skip it means is at :171): not done, its Resume when not met by this task. Both stay open with their schedules.
### Counts (point (6) (d))
At the contract commit: 77 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (160 files). This task: opened 0, dropped 0, closed as done 3 (DEF-0027, DEF-0067, DEF-0069); open after it 74, of them 14 'Blocks v0.1: yes'. Entries under point (6) (a) added to existing items: 0. Accepted limits 10 (L1 to L10). The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 3 (this task), 9 remaining; candidates left, each open: DEF-0041, DEF-0160 (B2-2); DEF-0127, DEF-0155, DEF-0111, DEF-0112 (B2-3); and, for B2-4, DEF-0048, DEF-0093, DEF-0123, DEF-0138, DEF-0091 (11 candidates for 9 closures). The first batch's running total is unchanged, 24 of 36. TASK-181 is the first task of the fourth batch, whose start is 77, the open count after TASK-178's records; its accepted limits (10, the batch's running total of limits) are counted and reported and are not in the batch's rise.
