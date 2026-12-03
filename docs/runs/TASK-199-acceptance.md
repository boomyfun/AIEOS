# TASK-199 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-03). Text written by the worker; accepted at D-8532 (decided by: decision agent (A41, A51)); landed at D-8533; bound to the tip a412ab27f6851e18f60022eb65839eaf8fe51c3a and to the contract docs/tasks/TASK-199.yaml (sha256 6cfd9b1b6143499c1de9b860c422c16fb0ea966aeb5aad017ed2afff8cb4c8a2, on main at 8464b69c12d84327a6eb23e763ccc711f8a2b384; base_commit 31187ebaeae4399ab1afdfbb11422feeaa42ae17). Risk high, autonomy L1.

## The change
Task branch task/TASK-199, two task commits on the contract commit, each with exactly one AIEOS-Task: TASK-199 trailer: 8f01e5da0230341640a0d7390e1592f7e236ecf7 (the module and its tests) and a412ab27f6851e18f60022eb65839eaf8fe51c3a (tree 5653902991ccbeb106c2bd36f2bc2ec1c5a0bb4e; two lines of one test file, D-8530, D-8531); six paths in all: src/aieos_bootstrap/derived_facts.py (new), tests/unit/test_derived_facts.py (new), src/aieos_bootstrap/evaluation_policy.py, tests/unit/test_evaluation_derive.py, tests/unit/test_evaluation_policy.py and tests/unit/test_evaluation_sources.py; diff sha256 of the two commits 3265edfce2c7189ef63c8c098ce9db3fd0d8874f1816fa60986134ccfa63315b. What it is: the facts builder of the derived-channel check, which builds from the log's event envelopes and the contract's verification plan the facts that the check reads. It is not wired: no module calls it, and no record counts differently.

## The acceptance criteria
- AC1 to AC8: met (the reviews and the decision agent's reading; the tests).
- AC9 CI and whole-repo rules: met on the branch at the tip: deterministic_rule 301 files, 6 changed paths, 0 findings; OPS-003 0; bandit "No issues identified." five times and no issue line; lint succeeded; unit 3766, integration 269, property 232 passed.
- AC10 limits: stated in the contract and carried below.
- Pre-registered CI: on the branch aieos-checks 47145912676 (26 success) and aieos-native 47145912802 (19 success), the lines of expected_shape_task_199f.txt (sha256 7199d80f7231f007004075ba086a5ac66bd850a025f05416c00fdf84f1078dbe), written before the push; GOV-003 base tests 4256 run, 3 failed (the three tests that pin EVIDENCE_DEFINING_PATHS), about 141 s. Main: the exit condition is met only if the aieos-checks run of the landed tip succeeds; its read is recorded in the history page or the decision that follows the landing.

## Local runs
Suite on the tip tree: unit 3766, integration 269, property 232 (4267), 0 bad; base tests (tests of 31187eba on the tip) 4256 run, 3 failed, the three pins; workflow task blocks 11 of 11 and conformance 2 of 2, no nonzero exit; the CI's own pinned bandit 1.9.4 and pyflakes 4.0.3 over the tip tree: exit 0 and 0 (Python 3.14 locally, 3.12 in CI); the same bandit over the first commit's tree reproduced the CI finding.

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; other_model_review runs by claude-haiku-5-5 in their own read-only sessions: of the drafts (D-8523, D-8524), of the first task commit (D-8529; AC2 to AC8 met) and of the second commit's two lines (D-8531); and the decision_agent_review of the tip in D-8532 (same_lineage_review, not independent). No single review read the whole tip, and both reviewers of the commits are Claude models of the same vendor.

## Limits
- The contract's AC10 (1) to (14): not wired; rule (C) lowers every record whose envelope carries a fencing token, and empty leases lose only the bound-exception path; review and delegated records supported by a decision_ref or an acceptance binding are lowered (held_decisions and acceptances empty; TASK-200 re-checks D-8380's owner trigger against these); the reader's answer is the service's statement and whoever writes the log can write a ci_fetch record; the events argument must be the log's envelopes with the duplicate lines left out, and the builder does not check the log; derived_channel is not yet an EVIDENCE_DEFINING_PATHS entry; DEF-0051 stays open and keeps "Blocks v0.1: yes"; the check keeps a record of a core record id by id alone, so the caller passes it every record of the task; the record checker does not check the head commit's form, and a run run again is taken as keeping its run id and giving new job ids (not measured); a record that makes the builder raise blanks every fact of the task; the whole-binding rule is stricter than specification 2 section 10 point 11 (E) and its sentence goes with the wiring's specification revision; a binding with an incomplete step gives no entry even for a failed step; the end-to-end tests use the G0 scope gate; the intent_versions note.
- The null token: AC3's null value is no longer exercised; a builder that drops a None-valued key would pass (D-8531). A null-token case goes into TASK-200's tests.
- "Copied exactly" is checked as equality, not identity.
- The builder does not repeat the reader's form rules on a stored ci_fetch value (unique step numbers and job ids, job run_id, head_sha form, total_count); under the writer-trust limit no wrong kept record was found.
- The job-level conclusion is not used; steps are judged, as specification 2 section 10 point 11 (E) states.
- A test name in test_evaluation_sources.py still says "six entries"; reword when a later task touches the file.

## Carried to TASK-200 (D-8532)
- No record from extra_records takes a log envelope: the wiring gives the check no envelope fact under which an extra record could be attributed (every extra record of a class that has a rule is lowered by rule (C)), with tests of an extra record that reuses the id of a decision.* event and of an out-of-form log record; the contract names every caller that passes extra_records (at least conformance.py and the callers of evaluate_task) and states, with tests or fixtures, what lowering those records changes for them. This settles the cross-task record_id point of D-8529: records read from the log are attributed by the task's own envelopes, because the evaluation and the builder filter events by the same task.
- A null-token case in tests/unit/test_derived_facts.py, named in the write set.
- The contract's AC10 (8) and the D-8380 owner trigger re-check.

## Errata and departures
- E1: the first local trial of the task failed one test that forbids any other module to name the check; a docstring was reworded (D-8522).
- E2: a blocking review finding of the draft (a gate with a failed sibling step kept its pass step) led to the whole-binding rule (D-8523, D-8524).
- E3: the first task commit's aieos-checks run failed on the bandit step (B105 on a test value None under a key that contains "token"): the worker had not run the analysers or scanned for the form, against L-0018 and L-0056. The second commit replaced the value with an empty list; retry 1 of 3 (D-8530).

## The touch rule
Items served or naming a file of the write set: DEF-0051 (advanced: the facts builder exists; stays open and keeps "Blocks v0.1: yes"); DEF-0152 and DEF-0154 name a file of the write set and are neither closed nor edited.

## The landing
Decided by: decision agent (A41, A51), D-8532 (acceptance) and D-8533 (landing). The two task commits went to main as a plain fast-forward of 8464b69c to a412ab27f6851e18f60022eb65839eaf8fe51c3a (no force, no tag, no deletion).

## Next
TASK-200, the wiring (D-8501's order).
