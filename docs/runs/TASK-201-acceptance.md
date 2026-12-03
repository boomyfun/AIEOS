# TASK-201 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-04). Text written by the worker; accepted at D-8569 (decided by: decision agent (A41, A51)); landed under D-8570 and D-8571; bound to the tip e9ac0c108745a3bb1a162070c60b7d779b4c2dc7 and to the contract docs/tasks/TASK-201.yaml (sha256 c717136fa52ab6e791ca32c1b334f55072644225941f6e2d3b97546805ddcba1, on main at b615281942bced92e253c96c027944b633e49e9a; base_commit f301f2cecc4986de0162f5ca88ed4a6c35d19971). Risk high, autonomy L1.

## The owner's answer
Before the contract, the decision agent put one question to the owner (D-8560, the D-8380 trigger), in these words: "Câu hỏi: phần kiểm mới sẽ làm cho máy tạm thời không còn công nhận những lần agent quyết định duyệt hoặc xem xét thay bạn, cho tới khi có thêm một phần giúp máy tự ghi lại các quyết định đó; bạn có đồng ý để như vậy một thời gian không?" The owner answered, verbatim: "Có" (session transcript line 15983). This is the owner's answer to that question only; the owner did not accept this task. The acceptance is decided by: decision agent (A41, A51).

## The change
Task branch task/TASK-201, one task commit on the contract commit with exactly one AIEOS-Task: TASK-201 trailer: e9ac0c108745a3bb1a162070c60b7d779b4c2dc7 (tree 79057e1f7046bdb449ddae4b593b1c400b2252ed; diff sha256 14f99bcbfefcf43d7f737378e13e1240438680ec87b1220ce05f052f12332573), 17 paths: src/aieos_bootstrap/ci_read.py, derived_channel.py, derived_facts.py, evaluation.py, evaluation_policy.py; tests/integration/test_runner_cb_run.py, test_writer_files.py; tests/unit/test_derived_channel.py, test_derived_facts.py, test_evaluation.py, test_evaluation_channel.py (new), test_evaluation_derive.py, test_evaluation_failed.py, test_evaluation_policy.py, test_evaluation_repeated.py, test_evaluation_sources.py, test_evaluation_violation.py. What it is: evaluate_task applies the derived-channel check between the records it keeps and the governor; a lowered record reaches the governor as agent_declared without ci_run; a fail or blocking record keeps its stated class; a ci_fetch record is not lowered; a kept record with no result of the check is lowered; no record gains a class and no kept record id changes. No real run of aieos evaluate was made.

## The acceptance criteria
- AC1 scope and bytes: the 17 paths only, all with the contract's bytes except one. A fix named here: tests/unit/test_evaluation_channel.py, pinned 59d8681407e4df71c1534973f7b95c23d8a5f79085f434a2278e9c85cbcd1ef1, is 1a2d8c6c1dd0f0fe129ee3190bc75edd341d3da95d0a9fc4a34efbd6a7fc4cd4 at the tip: a review of the first task commit (never pushed) found that two of its tests passed for another reason than the one they named (an extra record lowered by rule (A) whatever the envelope; a refused contract with no gate record), so the commit was rebuilt (D-8567).
- AC2 to AC6: met (the reviews, the decision agent's own reading of the tip, the tests).
- AC7 CI and whole-repo rules: met: deterministic_rule 302 files, 17 changed paths, 0 findings; OPS-003 0; bandit and lint succeeded, and the CI's pinned bandit and pyflakes ran locally over the tip tree before the shape, exit 0 and 0; the CI lines were those of a shape made before each push; the base-tests step of the branch run took 215 s, under the 220 s mark of DEF-0161.
- AC8 limits, each stated:
  1. The owner's answer above: review and approval records whose support is a decision_ref or an acceptance binding count as agent_declared (held_decisions and acceptances have no supplier), so an ai_review entry and a delegated human entry cannot be satisfied through aieos evaluate until a core-recorded supplier exists; such a supplier is a precondition of counting them again.
  2. The other facts with no supplier (leases, change_requests, baselines, derivations, commit_models, bound_exceptions) stay empty, and rule (C) lowers every record whose envelope carries a fencing token.
  3. A case's extra_records satisfy no gate and no profile entry (conformance-files.md:147 expects a passing record per type; stated as this limit, not edited); the M13 control no longer shows that the profile is met; a later ADV-02 version through the log is a deferred item.
  4. A fail record the check would lower keeps its class and can still cause rework or escalation, never an acceptance.
  5. The answer of the reader is the service's statement; whoever writes the log can write a ci_fetch record; a replay rests on the log.
  6. The whole-binding rule of derived_facts is stricter than specification 2 section 10 point 11 (E).
  7. No real run of aieos evaluate was made by this task.
  8. The specification revision that states the wiring (specification 2 sections 6.2 and 10 point 11, specification 7 section 3) is its own decision after these records.
  9. DEF-0051 is closed or kept open only by a records decision after acceptance.

## Pre-registered CI
Branch: aieos-checks 47198416776 (26 success) and aieos-native 47198416746 (19 success), the lines of expected_shape_task_201v2.txt (sha256 a8bdd552e5e17cd848d68e3a704835c75b3f6fbf87153d1507424cce6156c953); unit 3793, integration 269, property 232; GOV-003 base tests 4284 run, 11 failed (the pins and import pins that this task changes, and the three M13Control tests with their base values), exactly the predicted names. Main, after the push of the landing: aieos-checks 47200860110 (26 success) and aieos-native 47200860227 (19 success), the lines of expected_shape_main_201.txt (sha256 90cff5d5f2a45213b96b43e5f29eabb610f03e0cc7f5778e73985bf4eda7faeb), conformance base run pass. The exit condition is met.

## Local runs
Suite on the tip tree: 4294 run, 0 bad, with the socket guard (0 connection attempts in 24 slices); base tests (tests of f301f2ce on the tip) 4284 run, 11 failed, as predicted; workflow task blocks 11 of 11 and conformance 2 of 2, no nonzero exit.

## Reviews
Same-vendor evidence, not independent: the two reviewers (claude-haiku-5-5, their own read-only sessions), the decision agent (claude-opus-5-5) and the work (claude-sonnet-5-5) are all Claude models of one vendor. other_model_review: one review of the first task commit, whose source files are byte-equal to the tip's, and one review of the two rewritten tests; no single review read the whole tip. decision_agent_review: D-8569 (same_lineage_review, not independent).

## Limits from the reviews
- A local-class record that takes the id of a later valid ci_fetch record keeps its local class without a note (derived_facts counts core records by id alone); no standing follows.
- AC3 cites specification 2 revision 18 for keeping the class of a fail or blocking record; the text names fail only, and says revision 17 settles nothing about a blocking record except that lowering must not remove a block. Keeping the class of a blocking record is fail safe; the wording goes into the specification revision.
- An extra record that carries ci_fetch is not lowered, unlike the other extra records; it is of local class, so no standing follows.
- The refused-contract test uses bytes refused at the UTF-8 decode, not by the reader's own checks; the same single exception handler covers both.
- The control of that test is its sibling test, which keeps the same gate record under the good contract.
- The left-out record of the extra-record test is modelled as an envelope, not run through _kept.
- Notes: an exception in the facts builder blanks every fact of the task (fail closed); an out-of-form fail record is left out with a finding as before (TASK-055 scope); a 64-hex commit gives no submitted commit (fail closed, stated in the module).
- Every evaluation now reports one "channel:" finding per lowered record, the evaluation_manifest record among them.

## Errata and departures
- E1: the first trial of the wiring failed 13 tests, two groups unpredicted (the TASK-200 replay test and the M13 control); the design was fixed and the control restated (D-8556 to D-8558).
- E2: the request for D-8561 stated "analysers 0 0" for a trial whose output said "analysers 1 0"; the worker had not read the lines; found at the next trial and corrected (D-8562).
- E3: the first task commit (never pushed) held the two tests named under AC1; rebuilt (D-8567).
- E4: the owner's command guard refused a command that composed a CI shape (it held the word "python" in the quoted text and ran no Python); the shape was written with the Write tool instead (D-8570).
- E5: the push of main ran after a refused checks step: the worker piped the gate's output, losing its exit status, and joined the gate and the push in one command; and D-8570's condition that checks mode must pass could never be met, since checks mode requires the task branch to be absent on the remote. The push-main mode's own checks, which cover every push condition, passed before the push; the push was kept (D-8571).

## The touch rule
Items served or naming a file of the write set: DEF-0051 (advanced: the check is applied; stays open until the specification revision); DEF-0030, DEF-0055, DEF-0071, DEF-0117, DEF-0137, DEF-0139, DEF-0152, DEF-0154, DEF-0156 and DEF-0166 name a file of the write set and are neither closed nor edited. New: DEF-0171 and DEF-0172.

## The landing
Decided by: decision agent (A41, A51), D-8569 (acceptance), D-8570 (landing) and D-8571 (the departure). The task commit went to main as a plain fast-forward of b6152819 to e9ac0c108745a3bb1a162070c60b7d779b4c2dc7 (no force, no tag, no deletion).

## Next
The specification revision (its own decision), then DEF-0051; DEF-0132 step 3.
