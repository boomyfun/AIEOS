TASK-340 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-24, recorded 2026-12-24). Decided by: decision agent (A41, A51), D-11473; landed by D-11474; these records D-11475. Not the owner's acceptance. Effect: advisory. Bound to the commit 74ace61dfc910a2c83e143792778f98ec37dba99 on the branch task/TASK-340 (four commits on main a991fecdaa63472d68dbbb340c8f222e66853773) and to the contract docs/tasks/TASK-340.yaml (sha256 6397fe03dade8c0f14a960bd624847dd6a255648a4c4a40179327d5e4e39b26d). Risk critical; owner_kept_act false (contract :11, :115). No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; no item is closed, and DEF-0030 stays open.

## The change
Eight task steps of .github/workflows/aieos-checks.yml (G1 build, unit_test, integration_test, property_test, deterministic_rule, OPS-003, static_security_analysis, lint) now also run on a push to main. On every other ref each condition gives what it gave before. G0 detect, G0 scope and the GOV-003 base tests are unchanged. A new test module and one line of the lint test. Three paths, the write set; one under .github/, its two exact diffs approved by D-11467 and D-11471 (DM A66).

## The acceptance criteria
- AC1: met: the diff read whole by the decision agent (p81w340/diff471.txt, D-11467, D-11471).
- AC2: met: p80f340/mut3.txt (21 cases, "cases not as expected: 0"; the base, M1, M2, M3 and N1 to N7 killed, M0 clean).
- AC3: met: NO_TASK_LINE only (p81w340/tac471.txt, numstat 2 and 1: one assignment on two lines); the lint tests pass in the branch run.
- AC4: met: p78t340/beh_sh2.txt and beh_py1.txt ("problems: 0"). The runs tested the first draft; a later comparison showed the tested text equal to the committed one (BS).
- AC5: met: bytes by p81w340/tac471.txt (hashes, sizes, lines, numstat: workflow 34 and 13, lint test 2 and 1, new module 115 and 0; no CR, tab or non-ASCII). Suite: local p81w340/suite_u_out.txt 4716, 318 and 253 tests with no failing line, one replay module past the local cap (exit 124, ran none); that evidence gap is closed by the branch CI, which ran 4716, 320 and 253 tests with both historical replay tests ok (p81w340/ci340.txt).
- AC6, branch part: met: p81w340/ci340.txt "mismatches: 0" (expected shape written before the push: p81w340/expect_ci340b.md): both workflows succeed; rule steps 0 findings; 3 of 3 evaluator paths; OPS-002 0 of 3 owner-kept; base tests 5285 run, exactly the 3 named lint tests failed; conformance base run pass. aieos-checks job: 14:18:20Z to 14:24:02Z on 2026-12-24 (5 min 42 s; run file in p81w340/at_t340_branch), against the 15-minute job limit.
- AC6, main part: met: main's CI at the landed commit (aieos-checks run 51608065282, aieos-native run 51608065262: both succeed, mismatches 0). None of the eight steps left with 'no task': G1 build compiled src and tests; 4716 unit, 320 integration and 253 property tests ran, with no FAIL line and both historical replay tests ok; deterministic_rule: files 360, changed paths 0, findings 0; OPS-003: files 360, findings 0; static_security_analysis: 5 lines 'No issues identified.'; lint: no FAIL line. G0 scope and the GOV-003 base tests printed 'no task', as expected. The checks job took 194 seconds (2026-12-24T14:48:09Z to 2026-12-24T14:51:23Z), against the 15-minute job limit.
- AC7: met by this text: reviews R1 (claude-haiku-5-5, way-2), R2 (claude-opus-5-6, decision_agent_review) and R3 (claude-opus-5-6, a separate instance, standing for human_review), all on the tip; R2 and R3 are of the worker's model family and are not independent. No class B finding.

## Review findings and rulings (D-11472 (4))
U, each with a carrier (contract not edited):
- R2-U1 and R3-U2: specification 7 :107 ("finds no task and the deterministic rule stops") and gate_records.py :76 to :77 and :88 to :89 (these steps exit 0 with no task) are untrue for a push to main after the landing. No code depends on them. The contract's B5B sentence (:8) is wrong: it says no such sentence exists in docs/specs or src. Carriers: DEF-0030 and DEF-0152.
- R1-1, R2-U2, R3-U1: Revision 50's "G0 scope and the base tests still do not run there" is untrue in the rare case of a main moved back, where detect writes a task and both run (stricter). The G0 scope step also starts on main and leaves at once (R1's other half: W). Carrier: DEF-0024.
Test strength (accepted limits, Blocks v0.1: no; no further commit, D-11469 (6); no push 2b for them):
- R1-2 (the two "import os" lines untested; without it deterministic_rule fails on every ref, but OPS-003 only in a run with no task, such as main, where main's CI read shows it), R1-3 (module-level lines before def main()), R1-4 (on:, job if, detect and scope not covered), R2-W1 (a step's check command not held), R2-W2 (`|| :`, raise SystemExit, a second findings list, job-level keys), R3 (d) (the same class), R3-W4 ("switches a shell option off" checked only as set +), R3-W5 (the step keys, not the job keys).
W (true as written): R1-5 (Revision 50 clarity), R2-W3 (the contract says two commits), R3-W1, R3-W2, R3-W3.

## Accepted limits known before reviews 2 (D-11469 (5); as listed to the reviewers in brief_h471.txt)
Each: Blocks v0.1: no; not fixed inside this task (D-11469 (6)).
Labels of reviews 1 (D-11469 (5)): 1 = R2-W3 and the rest of R3-U1; 2 = R3-G3; 3 = R1-9 and R3-R3; 4 = R3-R1; 5 = R3-R2; 6 = R3-R4; 7 = R3-R5; 8 = R3-R6; 9 = R3-R7; 10 = R2-W2; 11 = R3-W3; 12 = R3's two PROPERTY_TEST points.
Reviews 1 (the second commit, D-11469): R1 classed three points B, ruled not class B (D-11469 (3)); the points ruled for fixing there went into the third and fourth commits before the first push, and reviews 1 lapsed with them.
1. On main the printed line and the comment say changed paths are not checked, also in the rare moved-back case, where they are checked. Why no: the behaviour is the stricter one and changing the print changes more than a comment.
2. Nothing ties the step list to the workflow; the tests compare text only. Why no: KNOWN LIMITS (1) and (2).
3. Main runs the suites, bandit and pyflakes within 15 minutes, not measured on Linux before the branch run. Why no: the branch run took 5 min 42 s with the base tests.
4. A push of documents or a contract can turn main red through tests that read contracts. Why no: a red run reports only and is read after every push to main.
5. Only the tip of a push is tested on main. Why no: the tip holds the tree main has.
6. A red run caused from outside may become usual. Why no: each red main run is a stop of its chain.
7. More pushed code now runs on main. Why no: it ran on its task branch before.
8. The first proof of a run on main comes after the landing. Why no: the landing's CI read checks it.
9. A task branch can be green and main red. Why no: the same CI read.
10. AC3's "one line" is one assignment on two lines. Why no: one value changed.
11. AC4's runs tested the first draft; a later comparison showed the tested text equal to the committed one. Why no: the gap is closed.
12. property_test: see below. Why no: no invariant is broken.

## R3's risks
(1) Tests replay the real records of .aieos/events.jsonl at HEAD, so an event-log push can turn main red. (2) The replay module's time grows with the log; a timeout on main would look like a failure of main. (3) A red main does not say whose fault it is and nothing names who reads it: main's CI is already read after every push to main, and a red run there is a stop of that chain; no new rule (D-11474, ruling (5)): rule 15, each landing decision and the checkpoint cover it; a red main left unread would be the new evidence for one.

## PROPERTY_TEST
The property_test entry is met by type only; no property module tests the workflow's guards. INV-007: covered in part (a record bound to another commit never satisfies; the intent version is not varied). INV-002: no property test; deterministic_rule checks it, now also on main. INV-003: no property test, and its check is judgment; the change adds only conditions in CI and text tests. INV-001 and INV-004: named by DEF-0030, the traced document, and left out by the contract without a reason on that naming leg; the reason: DEF-0030 names them for the writer and the Git reader, which this change does not touch, so neither needs a new property test. This does not say that property_test covers the related invariants.

## Known limits (contract :15)
(1), (2), (4), (5), (7) true. (6) true only with the indentation counted. (3) is untrue in the rare moved-back case: changed paths are checked, and G0 scope and the base tests run.

## Items the contract lists (contract :7, :8)
- DEF-0030: taken in part (option (i)); AC1 to AC6-branch met; stays open with a dated entry.
- DEF-0115: not taken (3); still open; gets a dated line.
- DEF-0024, DEF-0101, DEF-0148, DEF-0155, DEF-0162, DEF-0168, DEF-0213: not taken (3); still open. DEF-0024 gets the Revision 50 entry.
- DEF-0031: not taken (2) and (4); still open. DEF-0121: not taken (2); still open. DEF-0137: not taken (4) and (5); still open. DEF-0139, DEF-0211: not taken (5); still open. DEF-0152: not taken (4); still open; gets the gate_records.py entry.
- B5B: DEF-0030, DEF-0115, DEF-0137, DEF-0139, DEF-0152, DEF-0213: as above. docs/plan/c13-control-design.md :17 (every task-bound step prints "no task" on a push with no task): a dated design analysis, now untrue for main, not edited.

## Departures and slips
- Four commits on the task branch, not two (rule 22; D-11469 (6)); "the test commit" of AC5 and AC6 means the tip.
- AC4's runs on the first draft (closed by BS). One replay module past the local cap (closed by the branch CI). The wrong B5B sentence.
- D-11470: the worker's own 121-character line stopped that chain once (decided in D-11470).
- D-11472 chain: two shell calls in one message; the compaction step ran late, after the read-only count that showed it; three searches of review transcripts outside the free list; two free searches timed out. None changed anything (D-11473 ruling (2)).

## Reviewers
R1 (claude-haiku-5-5, agent af7af02310087ce84): other_model_review. R2 (claude-opus-5-6, agent a26e4a10fc3d19721): decision_agent_review, same lineage as the author, not independent. R3 (claude-opus-5-6, a separate instance, agent a924e7d59d1a6094d): standing for human_review, same lineage, not independent.

## The landing
By D-11474: one push of the four commits to main (a991fecdaa63472d68dbbb340c8f222e66853773 to 74ace61dfc910a2c83e143792778f98ec37dba99) after a dry run and a secret and e-mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched. One compaction came between the push and the fast-forward; its reading step ran late, after the read of main's CI; every print was the stated one (D-11475, ruling (1)).

## The CI of main at the landed commit
aieos-checks run 51608065282 and aieos-native run 51608065262: both succeed, mismatches 0. This is the first run of the eight steps on main (AC6, main part). The conformance base run has outcome pass; no candidate run on a push to main. Replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); OPS-002 0 of 3; SEC-001 and SEC-002 0; SEC-003 records the changes under .github/ (approved by D-11467 and D-11471, DM A66).

## Numbers
- Items opened 0, closed as done 0, dropped 0; dated lines on other items 4 (DEF-0024, DEF-0030, DEF-0115, DEF-0152); accepted limits 27 (7 of the contract, 12 listed before reviews 2 and 8 test-strength points of reviews 2), so batch 30's running total of limits is 76 (49 before). Open items 76 before and after; with 'Blocks v0.1: yes' 10 before and after.
- TASK-340 closes no item, so it is not a clean-up task; it is the fourth accepted task of batch 30. It changes none of the owed rises. Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 3; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; together 108. The batch count at main is read after the records commit by records-route/count_batches.py of the self-build working folder.
