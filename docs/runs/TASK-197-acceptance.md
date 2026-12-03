# TASK-197 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-03). Text written by the worker; accepted at D-8495; landed at D-8496; bound to the tip 97a5219be76f4075b91b5cc4ba33ac8d9367c681 and to the contract docs/tasks/TASK-197.yaml version 2 (sha256 1aeae2b2b15dffa4f3c57abed6e22c359f7b592da92ab6e295d95796793fd159, on main at 202b8f4a5e889accf92c10fa190c23f2251db9ef; base_commit e396995bc92726216d322f7bd33dc0873525213c). Risk high, autonomy L1.

## The change
Task branch task/TASK-197, one task commit on the contract commit, with exactly one AIEOS-Task: TASK-197 trailer: 97a5219be76f4075b91b5cc4ba33ac8d9367c681 (tree ef264c7fe0ae0077a8db67923951ff8955b1aa0d), six paths: src/aieos_bootstrap/ci_read.py (new; sha256 4f638a69dccf9e05275bdde53a48abb51822443b151cad2c117c834c7a38f645), tests/unit/test_ci_read.py (new; sha256 676cb4b9f25a26180211019fb831ea0e6da95d1f64d82af2e7e60932dbec45e9), src/aieos_bootstrap/evaluation_policy.py (ci_read.py as the 20th EVIDENCE_DEFINING_PATHS entry), tests/unit/test_evaluation_derive.py, test_evaluation_policy.py and test_evaluation_sources.py (the pins of that list); diff sha256 92354b087e0f18a8581b89b2b4c31dcc2c9fa0efdf756f34342d80161b3f3beb. What it is: the reader of one CI run and its jobs without a sign-in, for the re-fetch of rule (E) of specification 2 revision 17 (DM F101, F102). It is not wired: nothing in the governor calls it, and no level, record or acceptance behaviour changes.

## The contract versions
Contract version 1 (e396995b, sha256 9302d4390ba9723802ff8e8cdbaa19d8ff8bed08c593d27f08cd45bf74618feb) was replaced by version 2 (202b8f4a) after the first review. The CI's G0 lines name version 1's commit, base and bytes, because G0 reads the contract only at the commit that adds the file. Versions 1 and 2 have the same write_set and forbidden. The acceptance is judged against version 2's criteria; version 1's AC1 hashes describe the first draft, which was not accepted. Line 4 of version 2's header overstates what G0 reads.

## The acceptance criteria (version 2)
- AC1 scope and bytes: the six paths only; the two new files carry the contract's hashes. Met.
- AC2 reader, AC3 the run's keys, AC5 record form: met (read by the decision agent in full; second review).
- AC4 repository constant: met.
- AC6 evidence-defining path: met (20th entry; the three pin tests updated).
- AC7 not wired: met (no module imports ci_read).
- AC8 tests touch no network: met (every read_run call passes a stand-in; the local suite ran under a socket guard with 0 attempts).
- AC9 CI and whole-repo rules: met: deterministic_rule 298 files 0 findings; OPS-003 0; bandit "No issues identified." five times; the lint step printed no finding; unit 3745, integration 269, property 232.
- AC10 pre-registered CI: met on the branch: aieos-checks 47098913605 (26 success) and aieos-native 47098913448 (19 success), every line of expected_shape_task_197v2.txt (sha256 fda5312d78e97b1b195237fe1ef226b2a6df431b0d29c7b718645b019c39f4de); the report-only step GOV-003 base tests 4223 run, 3 failed, exactly the three pins of EVIDENCE_DEFINING_PATHS, about 196 s.
- AC11 limits: stated in the contract and carried below.
- Exit condition: the aieos-checks run of the accepted commit succeeds: met: on the task branch, and on main after the landing: aieos-checks 47101415141 (26 success) and aieos-native 47101414954 (19 success, PASS and ok four times), every line of expected_shape_main_197.txt (sha256 56ea229c1341f6040d218afd28a77c57d73dbbe302a0995b0d61c463a7479681); that shape was written by hand before the push.

## Local runs
Suite on the task tree: unit 3745, integration 269, property 232, bad 0 (suite_t197v2r_out.txt); base tests 4223 run, 3 failed (the three pins; bt_t197v2r_out.txt); the workflow's task blocks 11 of 11 and the conformance runs 2 of 2, no nonzero exit.

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; two other_model_review runs by claude-haiku-5-5 in their own read-only sessions: one of the first draft (D-8483, D-8484; its findings fixed under version 2) and one of the version 2 bytes (D-8485, D-8487; no blocking finding; AC2 and AC8 met); and the decision_agent_review of the tip by the decision agent (same_lineage_review) in D-8495. The second Haiku review computed no hashes; that its files are the committed bytes rests on the worker's hashes.

## Limits (the contract's AC11, and from the reviews)
- AC11 (1) to (7): not wired; the reads work only while the repository is public; 60 requests an hour per address; one page of 100 jobs across attempts; logs are not read; the answer is the service's statement; no real request is made by this task; the socket guard of the local suite does not reach a process a test starts; DEF-0051 stays open; the intent_versions note.
- First review, findings 8 (a test uses the private _context) and 9 (a test's name says six).
- Second review, finding 1 (the case of a 5000-digit number needs Python 3.11 or later; CI runs 3.12), findings 2, 3 and 6 (coverage gaps) and finding 4 (docstring wording).
- Owner of the fixes: the wiring task of DEF-0051.

## Errata and departures
- E1: three commands of the worker were refused by the owner's guard before running (D-8476, D-8486, D-8491); the second also held an unreleased addition.
- E2: a version 2 route assumed that CI reads version 2; the local run printed version 1's lines and the shape maker refused before any push (D-8493).
- E3: the CI of the task branch was fetched in three tries, the first two ending "NOT READY" (waiting, not a rerun).

## The touch rule
Open items naming a file of the write set: DEF-0051 (advanced: the reader exists, not wired; stays open and keeps "Blocks v0.1: yes").

## The landing
Decided by: decision agent (A41, A51), D-8495 (acceptance) and D-8496 (landing). The task commit went to main as a plain fast-forward of 202b8f4a to 97a5219be76f4075b91b5cc4ba33ac8d9367c681 (no force, no tag, no deletion).

## Next
The wiring task of DEF-0051: the facts builder, the ci_fetch record key, the fetch in aieos evaluate, the logged answers and their replay, derived_channel as an evidence-defining path.
