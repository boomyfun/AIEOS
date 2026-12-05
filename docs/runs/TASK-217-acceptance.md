TASK-217 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-05). Decided by: decision agent (A41, A51), the decision that approves this text. Bound to the commit d233bd0b8c044f5056dd2433eef8f2937921477f and to the contract docs/tasks/TASK-217.yaml (sha256 94545bef2d506bc506d9d4f74a0e48af8fa4be1aa7944603aa81bf85ad1dc020, on main at 0821380ac7ffeb098056ba7927e520acd99f1adf, base d2272413fd2d81e5505cde4d57bcba429cdd1305). Risk high, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 0821380ac7ffeb098056ba7927e520acd99f1adf, with one AIEOS-Task: TASK-217 trailer: d233bd0b8c044f5056dd2433eef8f2937921477f (tree d891732701208a6a445bf87275910a9e178d7e20), three paths: src/aieos_bootstrap/records.py (+6 -1), tests/unit/test_records_execution.py (+34 -3), tests/property/test_records_execution_properties.py (+23); diff sha256 2f9ba1153a8836524423846ee0805a3fd21cb2c82cbb64a13b9717d56acb31cf. A decision.execution payload whose checks are of the checked form now gets a "6.4:outcomes_fired" finding when outcomes_fired does not hold exactly the distinct outcomes of its fired checks (specification 3 revision 7 section 9). A clean-up task (master plan section 6 point (6) (c); D-8789, D-8951).

## The acceptance criteria
- AC0 scope and bytes: the three write-set paths; the committed blobs equal the contract's hashes (checked by the commit script and again by git cat-file before this acceptance). Met.
- AC1 the tie and AC2 nothing loosened: the code read by the other model and by the decision agent; the change adds one elif branch and a docstring sentence, so it can add a finding and cannot remove one. Met.
- AC3 tests: the changed tests remove the checks key where the tie could name a case, and give the good cases matching checks; three new unit tests and one new property test. Met.
- AC4 existing records: the suites passed; the CI replay line is 15 decision records, 13 replayed and passed, 0 failed, 2 not replayed, as at the base. Met.
- AC5 CI and whole-repo rules: deterministic_rule 310 files, changed paths 3, 0 findings; OPS-003 0; bandit "No issues identified." in every block; the lint step succeeded; unit 3840, integration 271, property 239 passed; conformance base run outcome pass (no governor file changed, so no candidate run); no newly added MEASURED, ENFORCED or GUARANTEED. Met.
- AC6 pre-registered CI: branch aieos-checks 47500032459 (26 success) and aieos-native 47500032562 (19 success), the lines of expected_shape_task_217.txt (sha256 cc1954adab9ce5911894368f2b35979d4945710cf687f5a6cd5cd50bfed946a6), fixed before the push; GOV-003 base tests 4346 run, 3 failed, exactly the three named in the shape (old tests this task changes). Departure from the heading's words (F1): the AC6 heading says "pre-registered before the task commit exists"; the shape file names the task commit's id and was written after the commit and before the push. The body's rule, a shape file made before the push, is met. Met with that departure, on the branch. The part on main is checked against the landing push's own pre-registered shape, and a departure there is brought back.
- Evidence profile for high: other_model_review by claude-haiku-5-5 (review217t_out.md, sha256 02dd45545cfca5006cd27d11b9002d1fbb3a6cb41957a45eaf9cbf37c5c3c635; the implementer claude-sonnet-5-5) and the decision_agent_review of D-8959 (PASS).
- The contract draft review before the commit (review217_out.md, sha256 44993f8c63f3444f477d1b8c9821e98e4296493271c275872e52abb9decf3499) led to one added sentence in AC7 (3) (D-8953).

## Review findings and limits
- AC7 limits, each Blocks v0.1: no:
  - (1) A record without checks, or without outcomes_fired, is not held to the tie. Blocks v0.1: no (the form rules require no key; the writers read in src/ write both keys (resume_check.py), neither (its error records), or only outcomes_fired (violation.py)).
  - (2) The checker does not tie decision to the fired checks when outcomes_fired is absent. Blocks v0.1: no (same).
  - (3) The Go port under native/** and the ports under bench/** are not changed; the stack benchmark's record-check ports keep the first-value rule without the tie. Blocks v0.1: no (advisory measurement code that no check of the repository reads, D-8953).
  - (4) The pinned identities of governor.py and resume_check.py do not see records.py. Blocks v0.1: no (a standing limit of the module, stated in its docstring).
  - (5) Local runs are on Windows only; Linux rests on CI. Blocks v0.1: no (CI ran on Linux).
- F2: the commit message does not repeat the two conditions (checks of the checked form; only one finding when the form or first-value rule has already fired). Blocks v0.1: no (the docstring and the contract state them).
- F3: no test asserts that a decision mismatch together with a tie mismatch gives one finding; unequal-set cases with a fired STOP: violation, STOP: scope invalid or CONTINUE_WITH are untested, and the random property draws only STOP: runtime insufficient, ESCALATE and BLOCKED with a non-null decision. Blocks v0.1: no (the code compares sets of strings whatever their value).
- F4: the comment at the property module's corrupting test gives a reason for removing checks that the corrupt values do not need. Blocks v0.1: no (a comment).
- F5: AC5's "conformance passes" rests on the base run only. Blocks v0.1: no (the workflow runs a candidate only when a governor file changes).

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-8956).
- E2: the contract was edited after the draft review and not reviewed again by the other model; the decision agent checked the edit (D-8953).
- E3: the AC6 heading departure above (F1). Later contracts say "before the push", or the shape is written before the commit.

## The touch rule (point (6) (b))
DEF-0034: closed as done by this task (F-a's tie; its other parts were already done). Other open items that name records.py are not addressed; none is closed or changed.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 9 of 25 were done; this task closes 1 (DEF-0034): 10 of 25, 15 remaining. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. TASK-217 is the ninth task of batch 9 (TASK-209 first), start 81. Accepted limits in this task: 9 (AC7 (1) to (5), F2 to F5); the batch's running total: 33.

## Counts (point (6) (d))
After the records commit: 183 deferred files, 76 open (77 before), 15 of them "Blocks v0.1: yes"; opened 0, closed as done 1, dropped 0, accepted limits 9. The records commit checks these counts by command.
