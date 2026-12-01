# TASK-187 acceptance (session bd47a24b-7851-480c-b930-298c666391f9; 2026-12-01). Accepted; decided by: decision agent (A41, A51), decision D-8151 (the task, bound to commit 6348caede6a5afb16a9b9b31e55aadce7f58ff25, to the contract at 77f58ccc6a37189fc73d04c27072a11290df5c1d, to its pins and to the whole diff). The text is written by the worker from the decisions D-8136 to D-8152 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-187, two task commits 3bde83c3897c24fa0978d1036c48b7a115b729d9 and 6348caede6a5afb16a9b9b31e55aadce7f58ff25 (tree 6840895c80b9fdaf85937c841cf3e70080b3c190) on the contract commit 77f58ccc6a37189fc73d04c27072a11290df5c1d (docs/tasks/TASK-187.yaml, sha256 168bb02dc0549d92aedda4feee2ee6a95cbcc843446561d69e78cf4dac502142, base_commit a95abf6920cb385de6d90c233aa98a3f5cc9f209). B2-4, the second task of the fourth part of the second batch's clean-up series: DEF-0138 (D-8107). Risk high. Two paths (sha256 of the committed bytes at 6348caed):
- M src/aieos_bootstrap/decision_replay.py ee1ec7f9970c5839e82218f8c9ff3d213f8ad3a5d2f3539aacdc2287bba8bd94
- A tests/unit/test_decision_replay_watch.py b4d19a71527935052415401814167e9ff1dc0fc66ad58263c7546090eaa54a91
Whole diff sha256 dc3d6af70d8ec80c785e94d37029c90019ba61cdd3deffed0f6b290b7978a95c. No file of .github, bench or native changes.

## The route (decisions)
D-8136 (the read-only plan and a probe of the interpreter's "compile" audit event); D-8137 (the first trial, with the real command line on scratch clones); D-8138 to D-8140 (the second and third trials; two stops of the broken-copy runs); D-8141 (the contract review's findings; the fourth trial); D-8142 to D-8144 (the contract commit, its branch and main); D-8145 (the candidate); D-8146 (the first commit 6e50a1f8 in a scratch clone, never pushed, and its review); D-8147 (three test points of that review; the second candidate, commit 3bde83c3 and its review; retry 1 of 2); D-8148 (the branch push; its CI failed the lint step); D-8149 (the second commit 6348caed and its review; retry 2 of 2); D-8150 (the second push); D-8151 (this acceptance, with the decision agent's review); D-8152 (the landing).

## The CI
Branch task/TASK-187, head 3bde83c3: aieos-checks 46686990917 FAILURE in one step, lint (pyflakes 4.0.3): tests/unit/test_decision_replay_watch.py:126:13 'aieos_bootstrap.resume_check' imported but unused; aieos-native 46686991363 success; log_46686990917.txt sha256 6e45c56029024cbbcbb112fc0a01b9faecb4abe8df65c2018e0a5ae27ea06560.
Head 6348caed: aieos-checks 46691472495 and aieos-native 46691472505, event push, attempt 1, success; 26 and 19 conclusion fields, all success; logs log_46691472495.txt sha256 ba23b1dd154b4dacde6178b9c549ceb05f3c4270bc2d16cf6a130b228feae964 and log_46691472505.txt 232e37d14274c88f0947f6ccfb3d351bba438f4034421caa7c0e9e4854eddebe, read against the shape written before the push (expected_shape_task2_187.txt sha256 ce34a303f7dd48ee9a89ea52c7e68f9a47cef0b19c5d7c8d6f8f6791c4f18fa8). Lines:
- "G0 detect: task TASK-187 contract commit 77f58ccc6a37189fc73d04c27072a11290df5c1d base a95abf6920cb385de6d90c233aa98a3f5cc9f209"
- "G0 scope: task TASK-187, commits 2, paths 2, failures 0"
- "GOV-003 base tests: 4045 run, 0 failed, tests from a95abf6920cb385de6d90c233aa98a3f5cc9f209, src from 6348caede6a5afb16a9b9b31e55aadce7f58ff25"
Also: "Ran 3559 tests", "Ran 269 tests", "Ran 231 tests", each OK; "deterministic_rule: files 293, changed paths 2, findings 0"; "OPS-003: files 293, findings 0"; bandit "No issues identified." in each of its five blocks; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 2 changed paths are owner-kept"; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; replay by the new command line on Python 3.12: 10 decision records, 8 passed, 0 failed, 2 not replayed (violation path); "conformance base run: outcome pass, record conformance-run-7474ea84637ddc960b51c3d4cd7b3e4c4960e50a7aabf8cb210235cbab78cac7"; no candidate run; native PASS and ok on linux and windows. The workflow is unchanged from base_commit (sha256 c4c4108186e5eb7a04fb5a73e07128635f1e3bf636018874ebca5ceeb8572997), so are its pins.

The landing (D-8152): main moved from 77f58ccc to 6348caed by a plain fast-forward push. Main, head 6348caed: aieos-checks 46694896134 and aieos-native 46694896108, event push, attempt 1, success; 26 and 19 success conclusions; logs log_46694896134.txt sha256 4bc3945deaea9d1ec30c6890492bfd3b44253987c2fc843a8ad3b16a0b801089 and log_46694896108.txt d5054bbda988d960452bb22c32697e63d2df026b42f5918572de3b3c0e196cd6, matching the shape written before that push (expected_shape_main_task_187.txt sha256 91c17715a7941c4ffe7dff598dce792ae40a0c9f4be570bdc2b34435c58442e5): no task on main, three collected path lines, the same conformance record id, no candidate run, the same replay counts, native PASS and ok. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The time
The base-tests step ran 139 s (16:30:49Z to 16:33:08Z) of its 480 s on 6348caed and 185 s on 3bde83c3, both under the owner's 220 s; the cause of the difference was not looked for.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI.
- Before the contract: the whole suite in 24 slices on scratch clones, four times, no bad test (the last, run_all_trial4_out.txt 91e7989e9f909f861d9397df54fbd9fcd19c90a05109b92e52c99b33c8261285); 20 of 20 broken copies held at the fourth trial (broken_d_first_out.txt c05797661460ea6d6d57795085f8b43195d4b91bac4ca2b350cbc43b87fc9dd3, broken_d_second_out.txt 94a625b9360cbcbe4e938d609e4c2cb1fb3e8c92ef75eff0c21db4fdc32e7cb6); the real command line on clean and changed clones (real_187b_out.txt 9d503e80cf4843a07eb4b8a91c9626ee9451db6ae6e033828c825cdcc0265f3d): the clean clone passed with and without cached bytecode; a changed engine file, with and without cached bytecode of it, failed all 10 records; the base's entry passed the changed engine.
- The final tree 6840895c: the whole suite 24 slices with no bad test (run_all_cand3_out.txt 6825e33468bb381cff438e10d979d3d43ffa0d012d75e7a0c70f6f2032995351); the eleven task-bound blocks of the workflow all exit 0 (blocks_187c_out.txt 567675ba604335d5bd727d4bb4dcbaf276b681f401c586fa1977c56dab7902c9); broken copies 21 of 21 held (broken_f_first_out.txt ea002678065d9d10ab4dfc96b4692c8d3a88c15060b53a888be2bdc57d48cab5, broken_f_second_out.txt 1d0ba112cbf89912e01acae2378d9aba1cc90499c85c4b05fac31d9a135e60a2); no added line over 120 characters.
- On the candidate with the same source file: the base's tests on the task sources 24 slices with no bad test (run_all_bt2_out.txt 91e379f33e323609b04c21e5b72c0b471d7b8e60da4e0f4dba62f5aeb3522b23) and the real command line on a clean and a changed clone (real_187d_out.txt c91374b36fe769cbd62ae2103f00a94e55127002097e8c1771c45fce2e88bccf): 10 records, 8 passed, 2 not replayed on the clean clone; 10 failed on the changed one.
- bandit and the lint tool were not run locally.

## Reviews
All reviews are same-vendor or same-lineage evidence, not independent. The task work was made by claude-sonnet-5-5 (the worker's statement); each reviewer is claude-haiku-5-5 in its own session, another model of the same vendor.
- Contract, an earlier draft: agent a6202e80544379c08; verdict "changes needed"; its one blocking finding (cached bytecode made after the check could run before the refusal) was fixed in code (D-8141); the later text was read by the decision agent only.
- The unpushed commit 6e50a1f8: agent a0046eade4c47d4fd, no blocking finding; ruled at D-8147.
- other_model_review: agent a057c102ba9c894bc on 3bde83c3, whose source file is the evaluated commit's (brief review_task_187b.txt), no blocking finding, six non-blocking ones ruled at D-8148; agent a899ffd2cd8369a4b on the evaluated commit 6348caed, both diffs read in full (brief review_task2_187.txt), one non-blocking finding ruled at D-8150.
- The briefs, kept at C:\Users\Admin\AIEOS-REG0-lite\sessions\bd47a24b-7851-480c-b930-298c666391f9\scratchpad-evidence\TASK-187\review-briefs\: review_task_187.txt 1dd108de172e3c8294ee4785e67f98e46588252cd95699d25c8b99ef8df82092, review_task_187b.txt d9cd5a87c90f2d170bdd9f28a13dd5442b715e09c414e4ba681bfd21e63d10c9, review_task2_187.txt 66c11e3476e4c70afa99e1b8ffc2187a6eaf45f633fa5983065f12351d3357bd. Each names the errata E1.1 to E1.7 of TASK-139.
- decision_agent_review: D-8151 (record sha256 785db642ce874ae2d0b93e19227a0be932bf6a38dab2ee5173997fc0c7abae2a), bound to the commit, the contract, the pins and the diff; it stands for human_review.

## Record notes (none is an accepted limit)
- From D-8148, the second review: the test module's docstring says no file is written, though a plain import may write bytecode when writing is on; the test that sets bytecode aside records the settings during a stand-in loader call (the real import's effect is shown by the real runs); the entry test resolves its root with symlinks followed; the Windows form of the bytecode prefix is shown by the real runs on Windows; the audit event on Python 3.12 is shown by the branch CI.
- From D-8150: no test holds the sys.modules half of the imported-before check alone (an import sets both; the package half has its own test).
- From the first review (D-8147), not applied: the stated residual does not name an ignored or flag-hidden file of another form (the printed limits say ignore keys are not refused); no test runs the real watched load through main (the real runs do); the test's helper restores the whole module table; the test hashes the working-tree engine file; only Exception is caught.

## Evidence by criterion (line numbers at 6348caed)
- AC1: MET. decision_replay.py :247 (_watch_engine), :264 (_load_watched); test_decision_replay_watch.py :71, :83.
- AC2: MET. test_decision_replay_watch.py :100, :109; the real runs above for the changed-file side.
- AC3: MET. test_decision_replay_watch.py :122 to :162.
- AC4: MET. decision_replay.py :823 to :826; test_decision_replay_watch.py :174, :185; the order after the pin gate and before the first record by reading (D-8151).
- AC5: MET. decision_replay.py :919; test_decision_replay_watch.py :199.
- AC6: MET. decision_replay.py :26 to :35; test_decision_replay_watch.py :210.
- AC7: MET. test_decision_replay_watch.py :222; the broken copies above.
- AC8: MET. The diff (read by the reviews and the decision agent); the real runs; no .github change.
- AC9: MET by the runs, the reviews and the CI above, with the departures below.
- AC10: written by this records commit.

## The deferred item (D-7753 Q0 forms)
DEF-0138, every point open at base_commit:
- Item 7 (:18), the engine file that runs is not hashed again: done by change (form 1) for the command-line entry only: decision_replay.py :247, :264, :823 to :826 and :919 at 6348caed.
- Item 4 (:15), a brief of a later review naming the errata: record note (form 2): the briefs above, review_task_187b.txt among them; it is not the change point.
- Item 9's remainder: carried by DEF-0137 (form 4), its Open list at :30 and :43.
- Closed before: items 1, 2, 5 and 6 by TASK-167 (:33); items 3 and 8 (:14, :19).
What AC6 says is not watched (replay_execution, replay_detail and main without watch called in process; the engine's imports; the entry's own modules; an extension module or package put in the engine's place after the status read) is a record note (form 2) outside item 7, by D-8151: no module of src calls this one in process, and the swap needs a writer in the checkout during the run, which the printed limit "this entry and its reader modules run from the tree under check" already states. It is no limit of its own and no new item.
Every open point is in a form and one is done by change; DEF-0138 is marked done.

## Departures and errors
- The first broken-copy run's copies lacked the event log a test reads (D-8139; L-0045). A second run found a test whose "before" an earlier test could supply, so a removed restore line went unnoticed; the test was fixed (D-8140; L-0007).
- Three status sentences went out beside tool calls; the owner's guard refused one of the calls (D-8138; L-0028).
- The first pushed commit failed the CI's lint step on an unused import in the new test; no local check stands for that step (D-8149; L-0018). The fix used the second retry. Before the second commit a proxy listed the imported names the changed test did not use: none.

## Exit condition (TASK-187.yaml exit_conditions)
- "all gates pass": met on the task branch (the CI lines above; G3 also this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied before any fast-forward of main": met (the other-model reviews and the decision agent's review).
- "the task acceptance by the decision agent before any landing step": D-8151, before D-8152.
- "the CI runs of the accepted commit succeed": met on the branch and on main.

## GOV-003
The task changes evaluator paths (src/aieos_bootstrap/** and tests/**), so GOV-003 does not hold for the commits and is not claimed to hold (a stated departure, DEF-0110), with its controls: the base tests (the line above) and the review by another model with the decision agent's reading. Each task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: two of two. human_attention: no question was put to the owner for this task.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0138: done as above; the records commit sets its Status. No other open item's 'Scheduled in' names TASK-187.
### Touch rule (point (6) (b))
The contract's touch list, each other item and why it is not done: DEF-0137 (its open points are the refusals of aieos evaluate that need saved data, older records after a governor change and a violation-payload comparison; this task changes only how the engine is loaded). DEF-0128 gets a Log line naming .github/workflows/aieos-checks.yml :174 and :700 to :701, which still call the point open, and decision_replay.py :9, whose signature of main lacks watch.
### Counts (point (6) (d))
At the contract commit: 70 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (162 files). This task: opened 0, dropped 0, closed as done 1 (DEF-0138); open after it 69, of them 14 'Blocks v0.1: yes' (162 files). Entries under point (6) (a) added to existing items: 0. Accepted limits 0. The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 10 (9 before, 1 this task), 2 remaining; candidates left, each open: DEF-0123 (TASK-188) and DEF-0048 (TASK-189) (D-8107; the third candidate D-8107 named, DEF-0138, closes with this task). They reach exactly 12, so one that does not close stops the series. The first batch's running total is unchanged, 24 of 36. TASK-187 is the sixth task of the fourth batch, whose start is 77; it opened no item and has no accepted limit, so the batch's running total of limits stays 18.
