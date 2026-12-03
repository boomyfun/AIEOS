# TASK-198 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-03). Text written by the worker; accepted at D-8516; landed at D-8517; bound to the tip 763e34a048887960b0f5d73b0be5ba5784bfe34e and to the contract docs/tasks/TASK-198.yaml (sha256 38cc1a49b989f11cf8ba455a21278c5fa0456e2574803e5bc2ea184a22f75b43, on main at 1c4228078634ffba37ae263180b34b36c11b54c3; base_commit 9b7801b1cee93309ddef179eb2d3e8ebb35ec450). Risk high, autonomy L1.

## The change
Task branch task/TASK-198, one task commit on the contract commit, with exactly one AIEOS-Task: TASK-198 trailer: 763e34a048887960b0f5d73b0be5ba5784bfe34e (tree 3e83e16caf18f93b589e7316f9d3744a94b2092e), two paths: src/aieos_bootstrap/records.py (M; sha256 0e6c36a6a94c869df790611c22986e1904e21c067cc328ff053df28e77b6f1bd) and tests/unit/test_records_ci_fetch.py (new; sha256 e94fc8a4d1f033912f1ee80701260a0cd00251a6a4389c867ecf526a58132014); diff sha256 053c4645b656a2169e1cf81401a8e8da1086cbbb437acc70e40dda8e72f7ad49. What it is: the record checker accepts the key ci_fetch of specification 2 section 6.2 (revision 17) with its form. It is not wired: no module writes such a record, and no record written today is judged differently.

## The acceptance criteria
- AC1 scope and bytes: the two paths only; the hashes equal the contract's. Met.
- AC2 the key, AC3 the record's other fields, AC4 the value, AC5 the record_id form: met (read by the decision agent in full; the tests).
- AC6 CI and whole-repo rules: met: deterministic_rule 299 files 0 findings; OPS-003 0; bandit "No issues identified." five times; unit 3755, integration 269, property 232 passed.
- AC7 pre-registered CI: met on the branch: aieos-checks 47120766239 (26 success) and aieos-native 47120766310 (19 success), every line of expected_shape_task_198.txt (sha256 6de356c72590ba852493c3b9e95e40513b786dd7a61068e7c9988963faeac22f); GOV-003 base tests 4246 run, 0 failed, about 143 s. Main: met after the landing: aieos-checks 47122792840 (26 success) and aieos-native 47122792823 (19 success, PASS and ok four times), every line of expected_shape_main_198.txt (sha256 080d48674ff5b2b0b771cf0cf4db93566cfddcca5828028e795675d56cedac97), written by hand before the push.
- AC8 limits: stated in the contract and carried below.
- Exit condition: the aieos-checks run of the accepted commit succeeds: met.

## Local runs
Suite on the task tree: unit 3755, integration 269, property 232, 0 bad (suite_t198r_out.txt); base tests (tests of 9b7801b1 on the task source) 4246 run, 0 failed; workflow task blocks 11 of 11 and conformance 2 of 2, no nonzero exit; socket guard 0 attempts.

## Reviews
Same-vendor evidence, not independent: the work by claude-sonnet-5-5; other_model_review runs by claude-haiku-5-5 in their own read-only sessions: two of the draft (findings applied or set aside, D-8509, D-8510) and one of the task commit (D-8515; no blocking, no defect; it computed no hashes and ran no tests); and the decision_agent_review of the tip by the decision agent (same_lineage_review, not independent) in D-8516.

## Limits
- (a) specification 2 section 6.2 (line 152) still says that a record with the key ci_fetch is refused by the bootstrap's record checker until a task adds it; since this task that is stale. It is reworded by the specification revision that goes with the wiring (TASK-200).
- (b) "not wired" is stated in the contract (AC8 (1)) and the commit message, not in records.py (AC8 (6): no docstring change, so that no line moves).
- (c) check_ci_fetch assumes a dict, as check_ci_run does; check_record, its only caller, guards the type.
- The contract's AC8 (1) to (9): not wired; no forbidden key (a ci_fetch record with outcome blocking still blocks); the recorder is not checked and the name ci_fetch without the key is not refused; looser than the reader on the head_sha form, repeated job ids and step numbers and the bound of 100 jobs, stricter nowhere than the reader; a key-carrying record is read by every caller as the same record without the key (a blocking one is now counted, where before the evaluation refused); no test of those callers; the docstring is unchanged; DEF-0051 stays open; the digest of record_id is not recomputed; the intent_versions note.
- Carry-forward for TASK-199, the facts builder: it must recompute the record_id with ci_read.fetch_record_id and ignore a ci_fetch record whose id differs, with a test of a well-formed record carrying a wrong digest.

## Errata and departures
- E1: the first trial failed three tests (two tests pin records.py's imports; one new test case) and the design changed to a form check of record_id without a new import (D-8508).
- E2: the draft contract and tests were corrected after two reviews (D-8509, D-8510).

## The touch rule
Open items naming a file of the write set: DEF-0051 (advanced: the key is accepted; stays open and keeps "Blocks v0.1: yes"); DEF-0024, 0033, 0034, 0056, 0063, 0071, 0100, 0133 and 0142 name records.py and are neither closed nor edited.

## The landing
Decided by: decision agent (A41, A51), D-8516 (acceptance) and D-8517 (landing). The task commit went to main as a plain fast-forward of 1c422807 to 763e34a048887960b0f5d73b0be5ba5784bfe34e (no force, no tag, no deletion).

## Next
TASK-199, the facts builder (D-8501's order), then TASK-200, the wiring.
