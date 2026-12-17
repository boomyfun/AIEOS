# DEF-0219: the agreement check's texts and tests in recovery: the docstring's limits, the proposed source sentence and the D2 effect, five missing or weak tests, and a commit id given twice

- Status: done
- Opened: 2026-12-12 (docs/runs/TASK-289-acceptance.md; reviews R1 F1 to F5, F7 and F8 and R2 F1 to F5 and F7; D-10391)
- Deferred by: decision agent (A41, A51), D-10391 and the decision that approves the records commit (D-10394)
- Decision group: A (the module docstring of src/aieos_bootstrap/recovery.py and tests/unit/test_recovery.py, class high)
- Blocks v0.1: no (texts and missing tests; no wrong result: the code refuses each branch that has no test)
- Scheduled in: v0.2 or later (concept section 16)

## What
- (1) The module docstring's limit (src/aieos_bootstrap/recovery.py :49-52) says that an edited event copying the logged task and token still counts and that a cut log gives the observation. As corrected at the acceptance (D-10391 point (ii)): a form-valid line, edited or added, whose task and token copy the named commit's own trailer still names it, so a fenced commit under an expired or lost lease loses its observation with no finding (R2 F1); a cut log gives the commits it no longer names the observation, or a compensating task.submitted when a held, unexpired lease of that task and token exists (R1 F1, R2 F2; :296-306); and startup._submissions releases every held lease whose (task, token) any logged task.submitted carries, including a line that recovery reports as disagreeing (startup.py :230-239, :335-350; R1 F2, R2 F3). The conditions are DEF-0213's (its entry of 2026-12-12); this item is their statement in the docstring.
- (2) The docstring cites specification 1 section 8 for "every submission and its commit's trailer carry the token of the lease" (:13-15) without the mark "(proposed; spelling: specification 2)" that spec-01 :114 gives that sentence; AC1 of docs/tasks/TASK-289.yaml cites it the same way (R1 F3).
- (3) The docstring does not say that a disagreeing line, which names nothing, still gives its task and token to the used pairs (:270; D2), so it still blocks a compensating submission under that pair, and a second commit under it gets the observation (R1 F4 (a)).
- (4) Tests missing or weak in tests/unit/test_recovery.py: no test of a commit whose trailer gives no task, nor of a finding on the task key (the trailer-finding test uses fence='bad', :354, a finding on the fence key alone) (R1 F5, R2 F5); no test of an integer epoch in the agreement check (only step 1 has one; R1 F7); test_an_event_with_another_token_than_the_trailer_is_reported (:341-347) asserts the kinds only, not that the compensating event names C1 with counter 3 as its docstring says (R2 F5); the control test (:349-351) and the trailer-finding test (:353-357) have no docstrings, and the control is the same check as test_a_commit_already_submitted_is_skipped (:285-287) (R2 F4, F5).
- (5) recovery._check_arguments (:193-215) does not refuse one commit id given twice; reconcile's map of what each trailer gives then keeps the last copy whose trailer gives a task and no finding (:253-257), and under the mutant M7 a later copy with a trailer finding would overwrite a good copy, so M7's equivalence holds for every input Git can produce, not for every input the function accepts (R1 F8, R2 F7).
- Line numbers in (1) to (5) are at the TASK-289 task commit 19a6b78150f7594551a1e557acdaf847e8244c7f (main after the landing), of src/aieos_bootstrap/recovery.py unless another file is named.

## Why deferred
Found by the two reviews of TASK-289 after the bytes were pinned (AC3 to AC6); none gives a wrong result (the code refuses each branch that has no test: recovery.py :256, :264), so none bars the acceptance (D-10391 point (vii)). Under master plan section 6 point (6) (f) it is scheduled "v0.2 or later (concept section 16)": it names no concrete wrong result of the kind of point (6) (a); this is the recorded why-not of point (2). Being texts and tests, it is grouped into one clean-up task under rule 18 B1 when taken up.

## Resume when
At the next task contract that changes src/aieos_bootstrap/recovery.py or tests/unit/test_recovery.py.

## Depends on
TASK-289 accepted (done, D-10391).

## Search before opening (rule 19 B5c)
The search of D-10392 (10), run read-only on docs/Deferred before these records: `grep -n -i -E -e '_check_arguments|given twice|same commit id|duplicate commit|integer epoch|_token_text|test_recovery|agreement check|docstring.*(recovery|reconcile)|(recovery|reconcile).*docstring|recovery\.py' docs/Deferred/DEF-*.md` (run with the paths under E:/AIEOS). Its unedited output (the scratch file rec289l/b5c_search_289.txt, sha256 15ae52cf3a5382d6575e00660413cd1132a31070c42c283ed10c7fbe11d1b6b3, 22 lines) is cited by file and line, as the records script make_records_289.py printed them from that file after running the same search again and finding the same lines; the matched texts are not copied, so that later searches of docs/Deferred do not match this item on other items' words (rule 18 B4; D-10394):
```
docs/Deferred/DEF-0030-event-log-writer-and-workflow-revision-6.md:53
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:11
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:12
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:13
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:14
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:15
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:22
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:29
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:30
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:32
docs/Deferred/DEF-0041-the-review-findings-carried-from-task-016.md:37
docs/Deferred/DEF-0052-the-review-findings-carried-from-task-024.md:29
docs/Deferred/DEF-0058-the-review-findings-and-limits-carried-from-task-031.md:19
docs/Deferred/DEF-0063-the-stack-benchmarks-route-after-task-040.md:22
docs/Deferred/DEF-0063-the-stack-benchmarks-route-after-task-040.md:24
docs/Deferred/DEF-0063-the-stack-benchmarks-route-after-task-040.md:26
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:42
docs/Deferred/DEF-0170-c13-gap-g5-whether-every-reader-of-a-policy-file-uses-policy-ref-is-no.md:26
docs/Deferred/DEF-0213-a-hand-edited-task-submitted-line-suppresses-the-unfenced-write-observation.md:6
docs/Deferred/DEF-0213-a-hand-edited-task-submitted-line-suppresses-the-unfenced-write-observation.md:12
docs/Deferred/DEF-0214-a-fence-line-in-a-commit-message-makes-reconcile-append-a-compensating-submission.md:6
docs/Deferred/DEF-0214-a-fence-line-in-a-commit-message-makes-reconcile-append-a-compensating-submission.md:12
```
Ruling (D-10394): no match names a condition of this item, so none goes under rule 19 B5a (a). DEF-0030 :53 is the torn last line of the log. DEF-0038, DEF-0041, DEF-0052 and DEF-0170 are closed as done (DEF-0038's argument cases were a non-UTC time, an extra key, a recorder that is not a string and a tuple of commits, not a commit id given twice). DEF-0058 :19 is the docstring of reconcile.py, another module. DEF-0063 :22, :24 and :26 are the benchmark ports of recovery. DEF-0152 :42 is a docstring of evaluation_derive.py. DEF-0213 :6, :12 and DEF-0214 :6, :12 are those items' own conditions (the trust of the log, and the fence read from a commit message); this item takes only the docstring's statement of DEF-0213's remainder ((1)).

## Log
- 2026-12-12: opened (docs/runs/TASK-289-acceptance.md, D-10391).
- 2026-12-13 (session a8e50aac; TASK-290 accepted as built, D-10435; landed D-10437; decided by: decision agent (A41, A51), D-10441): its 'Resume when' fired: TASK-290 changed src/aieos_bootstrap/recovery.py and tests/unit/test_recovery.py. TASK-290 takes none of its points (docs/tasks/TASK-290.yaml :6, out of scope); it stays open with 'Blocks v0.1: no', and 'Resume when' is unchanged, now meaning the next task contract after TASK-290 that changes either file. The points at the TASK-290 task commit (main after the landing; the item's own line numbers stay those of the TASK-289 task commit, :16): (1) the docstring's limit is now recovery.py :54-57 and still says only that a cut log gives the observation for the commits it no longer names; the statement owed follows DEF-0213's entry of 2026-12-13: a cut log gives those commits the observation, or nothing at that start when a lease counts and no submission row is given, or a compensating task.submitted when a counting lease and a submission row of that commit, task and token are given (recovery.py :318-333), and DEF-0213's other two conditions are unchanged; the missing sentence on a commit captured before its row is recorded is DEF-0220 (vi), and the two are best taken in one task; (2) unchanged, the citation is now :18; (3) unchanged, the used pairs are now :292; (4) unchanged: the named tests are now tests/unit/test_recovery.py :361-367, :369-371 and :373-377 (fence='bad' at :374), and the check that the control repeats is test_a_commit_already_submitted_is_skipped at :305-307; StepTwoAgreementTest (:338-390) still has no test of an event naming a commit whose trailer gives no task, of a finding on the task key, or of an integer epoch (the integer-epoch test at :256-257 is of step 1); (5) unchanged: recovery._check_arguments, now :199-235, still does not refuse one commit id given twice, and the map of what each trailer gives is now :275-279.
- 2026-12-17 (session a8e50aac; TASK-299 accepted as built, D-10691; decided by: decision agent (A41, A51), D-10691): its 'Resume when' fired: TASK-299 changed src/aieos_bootstrap/recovery.py and tests/unit/test_recovery.py. TASK-299 takes none of its points (rule 15: one function); it stays open with 'Blocks v0.1: no', and 'Resume when' is unchanged, now meaning the next task contract after TASK-299 that changes either file. Point (1) changes: startup._submissions is removed and a lease is released only for a line that named its commit (DEF-0213's entry of 2026-12-17), and the docstring's sentence on startup._submissions is replaced by the limits of the release and of the watermark; the statement still owed is the cut log's, as in the entry of 2026-12-13. Points (2) to (5) are unchanged; their line numbers are not restated.
- 2026-12-17 (session a8e50aac; TASK-301 accepted as built, D-10711; landed D-10713; decided by: decision agent (A41, A51), D-10704, D-10710, D-10711 and D-10714): done (c301/points301.txt :2-:6). (1) to (3) docstrings of recovery.py; (4) tests, mutants m1 and m2 killed, the control test kept and documented (D-10704 (d)); (5) the refusal of a commit id given twice, m3 killed. (4)'s counter-3 assertion without a mutant is DEF-0232 (6). docs/runs/TASK-301-acceptance.md.
