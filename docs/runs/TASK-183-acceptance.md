# TASK-183 acceptance (session 228f426b-33cd-4e2a-bb1d-86cdfeccd36d; 2026-11-29). Accepted; decided by: decision agent (A41, A51), decision D-8025 (the task, bound to commit 264e2de9e9ac130d7709cbaf9b37e28e678daa70, to the contract at 4e6c77240722afe1838bd31882b758c78d30a26c and to the pins). The text is written by the worker from the decisions D-8010 to D-8027 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-183, one task commit 264e2de9e9ac130d7709cbaf9b37e28e678daa70 (tree 4ed956ce151443cf5bac0f2ebcac4742b8d774b4) on the contract commit 4e6c77240722afe1838bd31882b758c78d30a26c (docs/tasks/TASK-183.yaml, sha256 5c06c18d5f8cc0edaca0d6837d56759408e39482d6ae8ae49497dfa4ee396db8, base_commit f6c74f4a520d04ebe32cb372c239c02bc2cc7b19). B2-2 as split by D-8010: DEF-0041 (DEF-0160 is a later task). Risk high. Seven paths (sha256 of the committed bytes):
- M src/aieos_bootstrap/recovery.py 84104759ec61ebbe86e0c168a9973cc8b42985e1efc837d7cecd9638e516382a
- M src/aieos_bootstrap/writer.py 9f8b6a54321b866bce7170b951eb2c6dd828052971faece70e187a8c18b78ef4
- M tests/property/test_recovery_properties.py 89436798d97c8cb1cd37e2883e1bbc7e08379cc67a44898fe0969b0ef81e1395
- M tests/property/test_writer_properties.py 0e65b4dcadc1b97de54ee2e53525f16e9ee702188576d5cf8f137995988e9228
- M tests/unit/test_cli_run.py 61905603743d300450512bbeb0f2a7a946963e0b1fe3c4a1e8792614d8d65a9b
- M tests/unit/test_recovery.py af806a4e7950655d27f664612be3e0d896940d6f42eb61ed52abed9e604b0a98
- M tests/unit/test_writer.py a36b89eb85133a891e426d0d52bc7bbd1dbeb804040c15709ab0fb02d0c6d00a
Diff sha256 c1e838d6d0cfe6f59fbfdc46b1780a0bdbea8ecccd5fac26a66471a44960c7e4. writer.py changes docstrings only. No file of bench, native or .github changes.

## Superseded contract
- TASK-182 (docs/tasks/TASK-182.yaml, f6c74f4a520d04ebe32cb372c239c02bc2cc7b19): never executed and not accepted; superseded by TASK-183, because its AC5 changes a sentence of writer.py that tests/unit/test_cli_run.py (TASK-115 AC4's test) pins and that file was not in its write set; found by the worker before any task work, after the contract was on main (D-8015; L-0019). Neither the draft, its review nor D-8011 and D-8012 had found it.

## The route (decisions)
D-8010 (the split and B2-2's points); D-8011, D-8012 (TASK-182's contract draft, review and commit); D-8013, D-8014 (its branch and main); D-8015 (the conflict; a trial on a scratch clone); D-8016, D-8017 (TASK-183's contract draft, review and commit); D-8018, D-8019 (the contract on its branch and on main); D-8020 to D-8023 (the task work, checks, review, corrections and commit); D-8024 (the branch push); D-8025 (this acceptance, with the decision agent's review); D-8026 (the landing); D-8027 (main's CI).

## The CI
Branch task/TASK-183, head 264e2de9: aieos-checks 46214595440 and aieos-native 46214595405, event push, attempt 1, success; 26 and 19 conclusion fields, all success; read in the fetched logs (log_46214595440.txt sha256 57ef273cf9cf0bd11185128dff82ee5d318ed258368fffb0172290571f615002; log_46214595405.txt 7cdfbd8f43bcbb0f117ccc95ce49c84528343f4dda0db8cb2b2308df024a6794) against the shape written before the push (expected_shape_task_183.txt sha256 9b14b4fb132d4af8a3fbf800e9913d9f7c444960494ad16f6bace276095868c9), judged at D-8025 as matching. Lines:
- "G0 detect: task TASK-183 contract commit 4e6c77240722afe1838bd31882b758c78d30a26c base f6c74f4a520d04ebe32cb372c239c02bc2cc7b19"
- "G0 contract sha256 5c06c18d5f8cc0edaca0d6837d56759408e39482d6ae8ae49497dfa4ee396db8"
- "GOV-003 base tests: 4003 run, 1 failed, tests from f6c74f4a520d04ebe32cb372c239c02bc2cc7b19, src from 264e2de9e9ac130d7709cbaf9b37e28e678daa70"
- "FAIL: test_the_ten_replaced_sentences (test_cli_run.TASK115AC4Stale.test_the_ten_replaced_sentences)" (the one expected failure of AC9: the base test pins the old writer.py sentence; that step reports only)
Also: "G0 scope: task TASK-183, commits 1, paths 7, failures 0"; "Ran 3529 tests", "Ran 256 tests" and "Ran 230 tests", each OK; "deterministic_rule: files 289, changed paths 7, findings 0"; "OPS-003: files 289, findings 0"; bandit "No issues identified."; the lint step printed no finding and passed with the run; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 7 changed paths are owner-kept"; "GOV-003 evaluator change: yes (7 of 7 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; "replay: event logs 1, decision records: 10, replayed and passed: 8, failed: 0, not replayed (violation path): 2"; "conformance base run: outcome pass, record conformance-run-ad33345a199cb6e29cbd86dacfcb52ee7387d6c380876efbbf724182cbd55719"; no candidate run; native PASS and ok on linux and windows. Pins: AIEOS_PINNED_GOVERNOR 2f2dcd7525bcc39dcb3539ada93daff428a624cf2c47876c2d17599cf7ec022f, AIEOS_PINNED_RESUME_CHECK b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76, both previous values empty.
Main, head 264e2de9: aieos-checks 46215789111 and aieos-native 46215789166, event push, attempt 1, success; 26 and 19 success conclusions, read against the shape written before the push of main (expected_shape_main_task_183.txt, sha256 979c7ff707de724fab9d39abd18ce4d519369e993bd4e6980cfb060c8fad4a72) in the fetched logs (log_46215789111.txt sha256 7915a0e8ae0e8db8abb8c9c5cc017b276c08dfb4562020e34ecfc7736838c647; log_46215789166.txt 922aa9bef6ffa743f4306cdc3dc910c4c94f448de26af898021b43cfb373484a), judged at D-8027: no task on main, the seven paths, SEC-003 0, "conformance base run: outcome pass" with the same record id as on the branch, "conformance candidate run: a push to main; no candidate run", and native PASS and ok on linux and windows. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI. On the first candidate (D-8020) and again on the corrected tree (D-8022):
- The suite by 24 slices, each under timeout 110: every slice 0 bad, 1 test skipped.
- The base tests (base_commit's tests) over the task's src, on a clone at the contract commit: one bad test, test_cli_run.py test_the_ten_replaced_sentences, as AC9 expects.
- The broken copies: on the first candidate 14 copies, on the corrected tree 15, each expected test failing; the AC4 copies also with assertions disabled (PYTHONOPTIMIZE=1) (broken2_output.txt sha256 8a7cc8527a5fe28e75e91bc08c788750eff159da22fcbcebc8a1caf2d75522db; broken2_output_b.txt e33d9902c78358bc5ba9f9c6a8fa958ecb284efd17df4f3a4d45b35d64d2b1e3).
- The history check (AC6): "commits reachable from f6c74f4a: 1010, with a task or a finding: 304, read differently: 0".
- The scans of the added lines: secret 0, e-mail or GitHub URL 0, effect labels 0, no added line over 120 characters, no bare assert; exactly the seven paths. Dry and real commit scans 0; OPS-003 0.
- The workflow's eleven task-bound blocks on a scratch commit of the final tree (blocks2_output.txt sha256 7c240edc03117a14101af3243a1a915e8eab0d33180d6773621258bb0409dcdf): all exit 0, deterministic_rule and OPS-003 findings 0. The G1 build, the test steps, the replay, the conformance runs, bandit, pyflakes and the base tests were not run as blocks.
Departures: the trial's SEC and OPS-003 patterns were applied to an uncommitted tree in place of the steps (D-8015 C4, recorded at D-8016); the worker's history check and scans are its own scripts, not the CI's (D-8020); under D-8022 the broken copies ran in a shell loop stopping at the first failure instead of chained calls (accepted at D-8023).

## Reviews
- Contract: one claude-haiku-5-5 review of the draft v1 of TASK-183, saved flagged for one read of a tracked file outside the allowed folders and accepted so (D-8017; review_contract_report_183_FLAGGED.txt cb5a1615596a34e3fe6b31f32bbe9f894b12c3cfd811fd5c1f56ddabc1b27819); its blocking finding (a false claim in AC6 about the other readers) and the small ones applied in v3.
- other_model_review (the task work by claude-sonnet-5-5, the worker's statement; the review by claude-haiku-5-5 in its own session, another model of the same vendor, not an independent review), way-2, over the first candidate: review_task_report_183.txt f6c52d02021c9addb209ee4c19e09edbf58c5682c2af55215cedbc045f2b3b2a, not flagged. F1 (blocking: a fence finding from another line left the exact fence in place, against AC6) fixed with a test; F2 and F3 (the property's session and grant checks) fixed; F4 (forms the AC3 scan does not list) kept as limit L3; F5 and F6 answered by the runs. No second review was run on the corrections (D-8022).
- decision_agent_review: D-8025 (record sha256 5f94cc250374723e257361310cbc4c7a3bcb26ddc4959a553ee310c083dcf40b), bound to the commit, the contract and the pins; same-lineage evidence, not an independent review.

## Readings and stated losses (D-8025 C2, C4)
- replay's caller (correcting AC7's and DEF-0065 :11's words "no caller", out of date for this): replay.replay is called by conformance's capability-boundaries run (src/aieos_bootstrap/conformance.py :1217, :1408-:1414), each case with a fresh in-memory store that opens no file; so the real store is given an epoch only by replay itself on an empty log with counter 0 (replay.py :255-:270), and the carry of (c) to DEF-0030, which stays open, holds (judged at D-8025, AC7).
- AC6, stated losses: a commit with an exact task line and an inexact fence line gives no event in reconcile and a fenced refusal in submit; both fail closed.
- The finding for a line like "AIEOS-Task : TASK-009" says the key "is not at the start of its line"; the words are imprecise and the result fails closed.
- A fence epoch edge is refused for a space or a carriage return only, as AC6 says "a space"; a tab is accepted.

## Accepted limits
- L1 (AC6, the readers' differences; D-8017 C5): gitread.trailers and scope_reconcile read the last paragraph only, so a commit with one exact task line there and another id's line earlier is one task to them, and scope_reconcile can reconcile it although the CI fails its push as naming two tasks; recovery.trailers gives no task for it. Blocks v0.1: no, the CI refuses such a push and recovery gives no task. Not fixed here: scope_reconcile.py is forbidden by this contract. Also noted on DEF-0061.
- L2 (a caller-given epoch with a space at an edge, or holding a line break, which open_store accepts and replay checks only for being a non-empty string, replay.py :92-:93, gives a finding and no fence; the line-break case was not tested). Blocks v0.1: no, it fails closed and the writer's own epochs are hex digits. Not fixed here: refusing such an epoch changes what open_store accepts, outside this task's criteria.
- L3 (D-8022 C5, D-8023 C8): the AC3 scan does not catch getattr, aliases by assignment, __import__ or importlib in tests, os.startfile, os.utime, os.mkfifo, os.mknod or os.lchown; and no broken copy targets the property's session and grant checks added for the review. Blocks v0.1: no, the scan holds the forms AC3 lists and claims no more. Not fixed here: widening past AC3's list would change the contract.

## Evidence by criterion (line numbers at 264e2de9)
- AC1: MET. tests/unit/test_writer.py :153.
- AC2: MET. writer.py append_event's docstring; test_writer.py :1037.
- AC3: MET. test_writer.py :441 (the listed forms), :502, :514, :522.
- AC4: MET. tests/property/test_writer_properties.py :31, :115.
- AC5: MET. writer.py :28, :151, :530; test_writer.py :1043; tests/unit/test_cli_run.py :1244.
- AC6: MET, with the losses and limits above. recovery.py :59-:60, :109; tests/unit/test_recovery.py :159, :172, :184, :190, :195, :205; tests/property/test_recovery_properties.py :109.
- AC7: MET, with the reading of replay's caller above.
- AC8: written by this records commit.
- AC9: MET by the runs above, with the departures there.

## DEF-0041 (D-7753 Q0 forms; the item's lines as at base_commit)
- (a) (:11), (d) (:14), (e) the single-writer scan (:15), (g) (:17), (i) WriteResult.refusal and grant_lease (:19) and the entry of 2026-11-27 on recovery.trailers (:36): done (form 1).
- (c) (:13), its requirement on the first caller: carried by DEF-0030 (:28, :46; form 4), which stays open.
- (b), (f), (h) and (j), and the parts of (e) and (i) that TASK-102 settled: not open (:33).
Every open point is in one of the forms; the item is done. DEF-0030 gets a record note that its writer.py .gitignore sentence carry is done; it stays open.

## Exit condition (TASK-183.yaml exit_conditions)
- "all gates pass": met on the task branch (G0 scope above; G1 and G2: the CI; G3: the CI lines and this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied ... before any fast-forward of main": met (the other_model_review and the decision_agent_review above).
- "the task acceptance by the decision agent before any landing step": D-8025, before D-8026.
- "the CI runs of the accepted commit succeed": met on the branch and on main (D-8025, D-8027).

## GOV-003
The task changes evaluator paths (src/aieos_bootstrap/** and tests/**), so GOV-003 does not hold for the commit and is not claimed to hold (a stated departure, DEF-0110), with two controls: the base tests (the lines above) and the review by another model with the decision agent's reading. The task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: none. human_attention: 0m.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0041: done as above; the records commit sets its Status. No open item's 'Scheduled in' names TASK-183.
### Touch rule (point (6) (b))
The contract's touch list: DEF-0030, DEF-0041, DEF-0059, DEF-0063, DEF-0087, DEF-0092, DEF-0123, DEF-0142. None of the others is done by this task, and none of their "Resume when" events is met by it: DEF-0030's names events of M2 and M3 that are past and not this task's (it gets the record note above); DEF-0059's names a caller of execute or a change of what writer.held_lease gives, and held_lease is unchanged; DEF-0063's carries its points to the next change of its own files of the benchmark route, which this task does not change; DEF-0087's names a text change of writer.py's reads functions, which are unchanged; DEF-0092's names changes of the pretool hook or its wiring; DEF-0123's names the policy grammar or the launcher route; DEF-0142's names a fix route and the owner's answer. All stay open with their schedules.
### Counts (point (6) (d))
At the contract commit: 74 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (160 files). This task: opened 0, dropped 0, closed as done 1 (DEF-0041); open after it 73, of them 14 'Blocks v0.1: yes'. Entries under point (6) (a) added to existing items: 0. Accepted limits 3 (L1 to L3). The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 4 (3 before, 1 this task), 8 remaining; candidates left, each open: DEF-0160 (the next task of B2-2, split from this one by D-8010, a departure of order); DEF-0127, DEF-0155, DEF-0111, DEF-0112 (B2-3); and, for B2-4, DEF-0048, DEF-0093, DEF-0123, DEF-0138, DEF-0091. The first batch's running total is unchanged, 24 of 36. TASK-183 is the second task of the fourth batch, whose start is 77, the open count after TASK-178's records; its accepted limits (3) bring the batch's running total of limits to 13, counted and reported and not in the batch's rise.
