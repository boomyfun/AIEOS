# TASK-188 acceptance (session bd47a24b-7851-480c-b930-298c666391f9; 2026-12-02). Accepted; decided by: decision agent (A41, A51), decision D-8170 (the task, bound to commit b763c74746aa4117caf6ef8abe6f2eca6f26c805, to the contract at 7c57163597e85071aea1494d68e54e2b0f2f99a9, to its pins and to the whole diff). The text is written by the worker from the decisions D-8156 to D-8171 and is the worker's record of the route; the acceptance is the decision agent's; the evidence is same-lineage, not independent.

Task branch task/TASK-188, one task commit b763c74746aa4117caf6ef8abe6f2eca6f26c805 (tree 6ce087202d7efc06de30ee3c9e862d754619a305) on the contract commit 7c57163597e85071aea1494d68e54e2b0f2f99a9 (docs/tasks/TASK-188.yaml, sha256 3b16c61b689b1b1858ea84bf62b0d456d3491669d1b24d0f852eba2a01434639, base_commit 5fed80b1a47319e5ff373376816a1bfef22b12a3). B2-4, the third task of the fourth part of the second batch's clean-up series: DEF-0123 (D-8107, D-8156). Risk high. Five paths (sha256 of the committed bytes):
- M src/aieos_bootstrap/adapter_declaration.py f3df832c5bec9225506e839647454bbf07c12e8729f68d92ab61ecb4061b34aa
- M src/aieos_bootstrap/launcher.py f1c256de54278deab32af30004a6ea5a2438912116978e3c0863e75ee873655a
- M tests/unit/test_adapter_declaration.py 9aa9f10232ea552f44a32ba159b59064d99fbd79da5bf4f788a452a2282a2545
- M tests/unit/test_cli_launch.py cf9aad7de4f303c9319c894a2c1459394c5f491f5cc1d9f085c82f25b3636e56
- M tests/unit/test_launcher.py abe418c94935bc7fad0346c4d311963db427aa070c11f3d0e84dd651e4828382
Whole diff sha256 9098a7156a41b3a22f3b71d06382bcf5239e026792a5e695f6f43572acee29bd. No file of .github, bench or native changes.

## The route (decisions)
D-8156 (the read-only plan and the form of each point); D-8157 (erratum E1 of TASK-117, the pin scan, the first trial; also the reading of the owner's message on real runs); D-8158 (the grammar rule g2 approved as its own element; fill, check and review of the contract draft); D-8159 (the review's findings; the second draft and second trial); D-8160 (the third draft: one line was over 120 characters); D-8161 (the owner's command guard refused a heredoc command of the worker; not retried); D-8162, D-8163 (the contract commit, its branch and main); D-8164 (the candidate; it stopped on two added lines over 120 characters); D-8165 (the re-wrap and the second candidate); D-8166 (no base-test failure where one was predicted); D-8167 (the task commit and its review); D-8168 (the findings ruled; the branch push); D-8169 (one line of the CI shape was predicted wrongly); D-8170 (this acceptance, with the decision agent's review); D-8171 (the landing).

## The CI
Contract commit 7c571635: branch run 46707322304 (26 success); main runs 46708555836 (26) and 46708555792 (19), all success.
Task commit, branch task/TASK-188: aieos-checks 46715468280 and aieos-native 46715468140, event push, attempt 1, success; 26 and 19 conclusion fields, all success; logs log_46715468280.txt sha256 844294cd1d66c611092a4c8604dd2a10d281ef9bcfd9b199139406be70fca93b and log_46715468140.txt 444b0f4ec741b75a445035277ebfb819319d92534422dd3986058146232f5671, read against the shape written before the push (expected_shape_task_188.txt sha256 f5f09f3d1ca76a8ae64d9b639074fbe4f3b69867e0cad983182537c81e41ecb8). One line differed from the shape, the worker's own wrong prediction (D-8169): the base tests are taken from the contract's base_commit, not from the contract commit. Lines:
- "G0 detect: task TASK-188 contract commit 7c57163597e85071aea1494d68e54e2b0f2f99a9 base 5fed80b1a47319e5ff373376816a1bfef22b12a3"
- "G0 scope: task TASK-188, commits 1, paths 5, failures 0"
- "GOV-003 base tests: 4059 run, 0 failed, tests from 5fed80b1a47319e5ff373376816a1bfef22b12a3, src from b763c74746aa4117caf6ef8abe6f2eca6f26c805"
Also: "Ran 3564 tests", "Ran 269 tests", "Ran 231 tests", each OK; "deterministic_rule: files 293, changed paths 5, findings 0"; "OPS-003: files 293, findings 0"; bandit "No issues identified." in each of its five blocks; SEC-001 0 and 0, SEC-002 0, SEC-003 0; "OPS-002 paths: 0 of 5 changed paths are owner-kept"; "GOV-003 evaluator change: yes (5 of 5 changed paths)"; "GOV-003 evaluator lists: 2 found, equal, 40 entries"; replay: 10 decision records, 8 passed, 0 failed, 2 not replayed (violation path); "conformance base run: outcome pass, record conformance-run-02039725e16db56b47e5471b6f0b355414d5ffa6bb4402146fee4b46679db0f5"; no candidate run; native PASS and ok on linux and windows. The workflow is unchanged from base_commit (sha256 c4c4108186e5eb7a04fb5a73e07128635f1e3bf636018874ebca5ceeb8572997), so are its pins.

The landing (D-8171): main moved from 7c571635 to b763c747 by a plain fast-forward push. Main, head b763c747: aieos-checks 46718602804 and aieos-native 46718602699, event push, attempt 1, success; 26 and 19 success conclusions; logs log_46718602804.txt sha256 f9b31b5e8bf874aed8a483d224923c77090a81e13f9effb279af6a78f47db96e and log_46718602699.txt a34d595d58b1b78e675ae49b7061f74f97cf8e6f5cc8c367ae162b12ca84dc31, matching the shape written before that push (expected_shape_main_task_188.txt sha256 b6a4e14e7bcecce328470f84ab043ba9ba1b1a97d8f5d9ec95a9ace751880e97): no task on main, five collected path lines, the same conformance record id, no candidate run, the same replay counts, native PASS and ok. A main run shows no task-bound step; for those the evidence is the branch run of the same commit.

## The time
The base-tests step ran 136 s (18:32:57Z to 18:35:13Z on 2026-12-01) of its 480 s, under the owner's 220 s.

## The local runs
All are the worker's own runs, outside the task's shell and filesystem capabilities; none is part of CI.
- Before the contract: the whole suite in 24 slices on two scratch clones, no bad test (the second, run_all_trial2_out.txt 6d885e87066a67c607ccd40cc6f4513df1744547bc09ca9431ca23e7a3fa2ff3); 13 of 13 broken-copy cases held, the unchanged copy among them (broken_b_first_out.txt 20f307018cbd5c9d0086270d20c4061e75fa44b778f3fff07b94512d0b6a65a1, broken_b_second_out.txt 1c5d50e2bd6a40b14b3de0065cac0b305f38f3b1ca1afa03216ae21758c10810, broken_b_third_out.txt 965dc7b6be553f823ce8c5dee4e6602eda608b41161d2d6f501d0bfc1a86ac54).
- On the candidate whose tree is the task commit's (6ce08720): the whole suite 24 slices, no bad test, one skip (run_all_cand2_out.txt 79f0d5ae931c211d12957721b5825f1f3b11b5b27b631816e2cac6ca5195b496); the base's tests on the task sources 24 slices, no bad test (run_all_bt2_out.txt 925523b11983f9cea43e5c40caf43649225bee6cbb8ffa78da229c3c3a711640); the eleven task-bound blocks of the workflow all exit 0 (blocks_188b_out.txt 4938a797d6e26c0864904058f3946ab5bad5673b34cc4dde205a182d88bc1ec1); no added line over 120 characters, no hit of the proxy for bandit's forms and no new unused import or local name (make_task_188b_out.txt f2c49586a81d38838e68541d210cac491c692805ab3a4f0db2a41697ef105a67); 13 of 13 broken-copy cases held (broken_d_first_out.txt, broken_d_second_out.txt and broken_d_third_out.txt, each byte-equal to the trial's output of the same part).
- bandit and the lint tool were not run locally.

## Reviews
All reviews are same-vendor or same-lineage evidence, not independent. The task work was made by claude-sonnet-5-5; each reviewer is claude-haiku-5-5 in its own session, another model of the same vendor (model ids counted in the transcripts, D-8170).
- Contract, the first draft: agent a6aa011bde43b260b; verdict "changes needed"; its blocking finding (a text whose only adapters line is led by U+FEFF or another non-ASCII character reads none) was settled by the decision agent as fail-closed, unchanged behaviour, stated in AC8 and AC10 (D-8159); the later drafts were read by the decision agent only.
- other_model_review: agent aaca4711daa33c43c on b763c747, no blocking finding, five numbered non-blocking findings and a GOV-003 verdict of UNCLEAR, ruled at D-8168 (brief review_task_188.txt).
- The briefs, kept at C:\Users\Admin\AIEOS-REG0-lite\sessions\bd47a24b-7851-480c-b930-298c666391f9\scratchpad-evidence\TASK-188\review-briefs\: review_contract_188.txt a869f3249d9d4299f1e11a9876733a06b29399fc8acc692604148f60a578cf95, review_task_188.txt 003695e9da46ee8bf3a1e2b3be6c9dbe08424f18bed8dc23c3f1caaec355b941.
- decision_agent_review: D-8170 (record sha256 2f0b327841d7d4f00313bf3437fd186893ccfdf9064074c9ab21de7baab08c47), bound to the commit, the contract, the pins and the diff; it stands for human_review.

## Open limits (D-8170; none is fixed in this task)
- L1 (AC3): the pin of the launcher docstring's phrase 'the tier the one step "declaration" gave' is still a phrase pin (tests/unit/test_cli_launch.py :573). Blocks v0.1: no, the behaviour is held by the check-7 detail and the granted-case tests; the pin guards wording only. Not fixed here: AC3 asks for a phrase pin.
- L2 (AC8): a line before the adapters line led by a non-ASCII character is ignored as before, so a text whose only adapters line is so led reads as no block (none, never low); the read path refuses U+FEFF. Blocks v0.1: no, the result fails safe (check 7, the no-declaration path) and is never above low. Not fixed here: AC8 requires no other change.
- L3 (D-8168, reviewer findings 1 and 3 and finding 5): the test that compares the grammar constant with its quoted docstring copy folds whitespace, a TASK-117 test unchanged here (the worker's byte check found the two texts equal, D-8168; the decision agent read them line by line, D-8170); a printable-ASCII top-level line ends the block, so an indented item after it is not counted, which is g2's "top-level lines of any other key are ignored"; one test names "as TASK-188 AC2 states them" where AC7's example says "changes it". These are notes. Blocks v0.1: no, no behaviour differs from the contract. Not fixed here: a further commit would have repeated the review and CI route for a docstring.
- L4 (GOV-003): the departure stated by the contract (below), under the stated policy of DEF-0110 (done, D-7737). Blocks v0.1: no by D-8170; nothing new is added. Not fixed here: it is that policy's handling of a task that changes evaluator paths, not a defect of this task.

## Erratum E1 of TASK-117's contract (D-8157; docs/tasks/TASK-117.yaml unchanged)
AC1 (line 80, read at 5fed80b1) says a refused result's finding is, by form: 'argument: repo' or 'argument: base'; a 'git: ...' finding, exactly one of 'git: result shape', 'git: error', 'git: exit not an int', 'git: exit N', 'git: out not bytes' and 'git: run raised <type name>'; and a fixed word for a blob or byte-check refusal. read_policy_text gives more forms than these. The forms the code gives, with their lines in src/aieos_bootstrap/claude_code_shell_allow.py: 'argument: repo' (:383), 'argument: base' (:385); 'git: result shape' (:101), 'git: error' (:103), 'git: exit not an int' (:105), 'git: exit N' (:107), 'git: out not bytes' (:109), 'git: run raised <type name>' (:113); of the reused commit check 'git: commit text over the cap' (:120), 'git: commit text not UTF-8' (:124), 'git: commit out of form' (:127); of the reused tree check 'tree: tree text over the cap' (:143), 'tree: tree text not UTF-8' (:147), 'tree: line out of form' (:149 and :154), 'tree: repeated name' (:158), and 'tree: <name> not a tree' or 'tree: <name> not a 100644 blob' (:165), where <name> is the state folder's name or "policy"; of the byte check 'bytes: over the cap' (:172), 'bytes: not UTF-8' (:176), 'bytes: byte-order mark' (:178), 'bytes: control character' (:180); and 'entry: <type name>' for any other exception (:410). Each gives result refused with an empty text. No acceptance criterion, test or line of code changes. Recorded with it (D-8157): the forms outside AC1's closed list are the three 'git: commit ...' forms and 'entry: <type name>'; the 'tree:' and 'bytes:' forms are AC1's "fixed word for a blob or byte-check refusal", listed for completeness.

## Evidence by criterion (line numbers at b763c747)
- AC1: MET. adapter_declaration.py :98, :151-:152, :161, :173; test_adapter_declaration.py :445, :455, :643.
- AC2: MET. adapter_declaration.py :23-:29 and :60-:66; test_adapter_declaration.py :461.
- AC3: MET. test_launcher.py :1224 (the real read: the exact detail :1261 and the granted case); test_cli_launch.py :573; L1.
- AC4: MET. launcher.py :60, :551; test_launcher.py :1192-:1219.
- AC5: MET. The g2 text as approved byte for byte at D-8162; constant and docstring copy byte-equal; test_adapter_declaration.py :257, :651; no specification file changes.
- AC6: MET. The whole suite and the CI above; no file under tests, .github or src holds a hash of a write-set file (the scan of D-8157).
- AC7: MET. The broken-copy cases above; the test docstrings name their criteria (L3 for one wording).
- AC8: MET. The whole diff (read by the review and the decision agent); L2.
- AC9: MET by the runs, the review and the CI above, with the departures below.
- AC10: written by this records commit.

## The deferred item (D-7753 Q0 forms; docs/Deferred/DEF-0123, its What paragraphs at :9 to :12)
- (a) (:9): done (form 1), AC1.
- (b) (:10): done (form 1), AC2: the g2 text now states what stays in the block.
- (c) (:11): note N1 and the granted case: done (form 1), AC3. (c)(ii), the same finding as F9: done (form 1), AC3, with L1 as a record note. (c)(i), the same finding as F5: record note (form 2), citing D-4775. (c)(iii): record note (form 2), citing review117_way2c, line B, sub-checks (1) to (4), as :11 states. Note N2: record note (form 2): the decision record holds runtime.max_risk (src/aieos_bootstrap/resume_check.py :688).
- (d) (:12) F10 and F11: done (form 1), AC4.
- F1 (:12): record note (form 2): docs/specs/spec-02-aieos-file-format.md :248 reports A69, and the same paragraph resolves no measurement.
- F3 (:12): by erratum E1 above (form 2).
- F2, F4, F6, F7 (:12): record notes (form 2): met by the records (F2); the named tests pass through the helper's mapping (F4); TASK-117's acceptance departure 1 (F6); decision ids in code comments are kept as modules of src do (F7).
- F8 (:12): record note (form 2), citing docs/Deferred/DEF-0122 :23.
Every open point is in a form and several are done by change; DEF-0123 is marked done.

## Departures and errors
- The contract draft shown for a decision had a line over 120 characters; the draft check stopped it (D-8160; L-0004).
- The worker sent a command with a heredoc, which the owner's command guard refused before it ran; not retried (D-8161; L-0010).
- The trials did not check line length: two added test docstring lines of 121 characters stopped the first candidate; re-wrapped before any task commit (D-8165; L-0004).
- The worker predicted one base-test failure; there was none, because the base test asserts only the findings' first word (D-8166; L-0051).
- The worker's CI shape named the contract commit where the CI takes the base commit (D-8169; L-0051).

## Exit condition (TASK-188.yaml exit_conditions)
- "all gates pass": met on the task branch (the CI lines above; G3 also this text; GOV-003 as stated below).
- "the evidence profile of risk high is satisfied before any fast-forward of main": met (the other-model review of b763c747 and the decision agent's review).
- "the task acceptance by the decision agent before any landing step": D-8170, before D-8171.
- "the CI runs of the accepted commit succeed": met on the branch and on main.

## GOV-003
The task changes evaluator paths (src/aieos_bootstrap/** and tests/**), so GOV-003 does not hold for the commit and is not claimed to hold (a stated departure, DEF-0110), with its controls: the base tests (the line above) and the review by another model with the decision agent's reading. The task commit carries exactly one AIEOS-Task trailer line; the pushes are the worker's route under their own decisions.

## Budgets
Tokens and wall time were not measured against the contract's budgets; no figure is claimed. Retries: none of two used (one task commit; the second candidate was made before it). human_attention: no question was put to the owner for this task.

## Exit review of the deferred items (master plan section 6, points (2), (3), (5) (c) and (6))
### The items the contract traces to
DEF-0123: done as above; the records commit sets its Status. No other open item's 'Scheduled in' names TASK-188.
DEF-0106: its Resume-when event (the next task that changes launcher.py or cli.py) is met by this task (point (2)); its text points are outside this task's criteria and none is done; it stays scheduled in the M8 launcher text-fix task. No entry is added to it.
### Touch rule (point (6) (b))
The contract's touch list holds, besides DEF-0123, the open items that name launcher.py: DEF-0101, DEF-0106, DEF-0131, DEF-0142, DEF-0145, DEF-0147, DEF-0151, DEF-0152 and DEF-0156. This task changes in that file only the docstring of step 3c and one finding's sentence (AC4), which are DEF-0123's own points; it does the point of none of those items, which are outside its acceptance criteria and keep their schedules.
### Counts (point (6) (d))
At the contract commit: 69 open, resumed or waiting-owner items, 14 of them 'Blocks v0.1: yes' (162 files). This task: opened 0, dropped 0, closed as done 1 (DEF-0123); open after it 68, of them 14 'Blocks v0.1: yes' (162 files). Entries under point (6) (a) added to existing items: 0. Accepted limits 2 (L1 and L2, which AC10 names as record notes and D-8170 states with the fields of an accepted limit, so they are counted); L3 holds notes (D-8168) and L4 a departure under DEF-0110's stated policy. The records commit recomputes the counts by script and stops if they differ.
### The clean-up and the batches (point (6) (c), revision 14; D-7967 C4)
The second batch's rise of 12: closed as done toward it 11 (10 before, 1 this task), 1 remaining; the candidate left, open: DEF-0048 (D-8107), exactly the one owed. The first batch's running total is unchanged, 24 of 36. TASK-188 is the seventh task of the fourth batch, whose start is 77; it opened no item, and its two accepted limits bring the batch's running total of limits to 20, counted and reported and not in the batch's rise.
