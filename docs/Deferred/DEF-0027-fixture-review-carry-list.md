# DEF-0027: TASK-005's review findings carried to a later task

- Status: done
- Opened: 2026-10-10 (decision files D-278 C1 and D-279)
- Deferred by: decision agent (A41), D-278 C1: TASK-005 is accepted without a fix, since a fix is a new commit that makes every review and the CI run stale (assurance-model.md line 39; D-204, D-212).
- Decision group: A (test and wording changes in a later fixture task).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: M8, the conformance and runner test-fix task, before the M8 exit review

## What
Non-blocking findings of TASK-005's way-2 reviews, round 2 (commit 61ff86fd15a7ec457f72f9e261d710d89f9b11ee), to settle in TASK-005b's contract or a later task:
- R1-1: the property module's `canon` raises TypeError, not ValueError, on a float; a mutation that made a float would fail the test for the wrong reason.
- R3-2: the tests read the bound scenario file, the set file and TASK-002's records from the tree under evaluation; a check against the base's pinned hashes (the contract's intent_versions) would anchor them.
- R4-1 to R4-3: the module docstrings should say that no Resume Check exists and every RC scenario is NOT_RUN; the names of the INV-005 to INV-008 property tests should say they check the fixture data only; `rule_risk`'s docstring should say "as specification 3 section 3 decides" instead of "as check 7 computes it".
- R5-1: in RC-02 to RC-06, `head_commit` differs from the id of the single commit of base..HEAD (a placeholder no expected element depends on).
- R5-2 to R5-4: `check_given`'s exceptions for RC-03, RC-09 and RC-11 are wider than AC4's text.
- R5-5: no failing case for Δ meeting an interface's component or a schema's file.
- R5-6: no unit failing case for unsorted keys, an extra final LF, uppercase \u escapes or unneeded escapes.
- R5-7: the path-rule test checks a helper the test re-implements.
- R5-8: the INV-007 property does not assert that RC-06 is the only fixture whose intent is not current.
- R5-9: the folder check ignores sub-folders, and the check of tests/conformance/fixtures/ looks only for the rc_ prefix.
- From the decision agent's review (D-278): TASK-005b, which names the fixtures in the set file, must change the two integration tests of `tests/integration/test_conformance_rc_set.py` that assert the set file unchanged and its RC entries null, and its write set must include them.

## Why deferred
D-278 C1: none of the gaps lets an unfaithful fixture through (the decision agent checked the 11 fixtures itself); fixing them in TASK-005 would redo all eight reviews.

## Resume when
At TASK-005b's contract (after TASK-008), which must cite this item.

## Depends on
TASK-005 accepted (D-279) and its 11 files frozen (DM F29).

## Log
- 2026-10-10: opened (decision files D-278 and D-279).
- 2026-10-30: TASK-102 (accepted by decision D-3707 at f25b4576; range fb90baaf..f25b4576; records d3a328bd; the map is docs/records/TASK-102.jsonl :44): settled R1-1 (tests/property/test_conformance_rc_properties.py:39), R5-2 and R5-4 (tests/unit/test_conformance_rc_files.py:395-398 area), R5-5 to R5-9 and the read-set case (test_conformance_rc_files.py:491, :505, :632, :640; test_conformance_rc_properties.py:146; tests/integration/test_conformance_rc_set.py:167); also done though not in the map: R4-2 (the INV-005 to INV-008 test names, tests/property/test_conformance_rc_properties.py:122-156) and R4-3 (rule_risk's docstring, tests/unit/test_conformance_rc_files.py:353); open R5-3 (test_conformance_rc_files.py:385, :458), R4-1 (overtaken), R5-1 (leaves); not shown by the map: R3-2 and the D-278 item on the two integration tests (DEF-0027 :20). Status stays open.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 1, decision D-5264): read in full; the Resume-when text names TASK-005b's contract, and no TASK-005b exists (only docs/tasks/TASK-005.yaml; git log --all finds no TASK-005b file), so the event cannot occur as written; resume_check.py still names TASK-005b in a stale sentence; open per the Log of 2026-10-30: R5-3, R4-1 (overtaken), R5-1 (leaves), R3-2 and the D-278 item. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the conformance and runner test-fix task, before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7486): stays in M8 under point (6) (f): R5-3, check_given's exception for RC-09 skips the max_risk and write-set coverage checks (tests/unit/test_conformance_rc_files.py :385, :458), wider than TASK-005's AC4 text. Schedule unchanged.
- 2026-11-29 (session 228f426b; TASK-181, accepted at D-8003, commit 97731c878780bc8f81c23562afde56cc1e585a39, docs/runs/TASK-181-acceptance.md; main CI runs 46199626548 and 46199626673 success): closed, done, point by point (D-7753 Q0). R5-3 and R3-2 done: tests/unit/test_conformance_rc_files.py :385, :663; tests/integration/test_conformance_rc_set.py :61, :115. Record notes: "Resume when" names TASK-005b, which does not exist; the D-278 point was done by TASK-014; the Log of 2026-10-30 cites that point as :20, which is :22; the RC-09 exception is check_placeholders', not check_given's; R4-1 overtaken. R5-1 and the stale sentence at src/aieos_bootstrap/resume_check.py :31: accepted limits L1 and L2 of that acceptance. The other points were settled by TASK-102.
