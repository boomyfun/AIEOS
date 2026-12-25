TASK-345 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-25). Decided by: decision agent (A41, A51), D-11539; landed by D-11540; these records D-11541. Not the owner's acceptance. Effect: advisory. Bound to the commit 448c968587718f6933be0a2282175736891dde03 on the branch task/TASK-345 (three commits on main 013bd9c26c337de5a6158ba804ebd58e8539de47) and to the contract docs/tasks/TASK-345.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0137 stays open.

## The change
decision_replay replays a decision.acceptance record made by an older governor when it is given that governor's hash with --historical-governor and the repository holds a byte-identical copy of it under src/aieos_bootstrap/engines. evaluate_task takes the optional keyword gov, which only decision_replay passes. One copy (the present governor) is listed. Seven paths, the write set; nothing under .github/.

## The first CI run of the branch failed
The second commit's CI failed in two steps: deterministic_rule (the new unit test module imported a sibling test module, which the import rule refuses) and lint (an unused import in the same file). No code under src was at fault and main did not move. Two earlier decisions (D-10663 (e), D-11407 (8)) already ordered a local run of these steps before a push of a task branch; D-11534 to D-11536 did not carry them and the worker did not name them. The third commit gives the test module its own copy of the shared test world and a test that the copy stays equal; both rule steps, bandit and pyflakes passed locally on that commit, after they had shown the same faults on the red tip.

## The acceptance criteria
- AC1: met: the copy's blob equals governor.py's blob at the base (p153w345/prepush345b_out.txt, "ok: the copy's blob is governor.py's blob at B"); one plain import from HISTORICAL_GOVERNORS; no importlib, exec, eval or compile.
- AC2: met: form, duplicate and table checks, the need for --governor-pin, the gate after the engine gate and before any record, one finding once; engine loader texts unchanged.
- AC3: met.
- AC4: met.
- AC5, in the suite: met. Outside the suite: met, run on the second commit's src, which the third commit does not change (prepush345b_out.txt: the pushed range changes one test path): the records of log lines 113, 612, 628 and 631, each in process with the watched load, passed with the flag and failed without it (p149m345/ax_one.txt); the command-line entry ran only over the log cut after line 113 (p149m345/ax_cli.txt). INV-010 counts of the branch CI equal to main's: met: 30 decision records, 27 replayed and passed, 0 failed, 3 on the violation path, in both (p153w345/ci345b.txt line 70; p145r532/fetch_out.txt line 30).
- AC6: met.
- AC7: met, with one sentence of _replay_acceptance that leaves a case out (below, Opus U2).
- AC8: below.
- AC9: locally met: numstat, sizes, hashes; the whole suite in a clone at the tip (p78t340/suite_v_out.txt: unit 4761, integration 322, property 253, no failing line, none cut); the new integration module timed alone (p149m345/at345m.txt, the same bytes); the CI shape written before the push (p153w345/expect_ci345b.md); two reviews bound to the tip. CI of the task branch: met: aieos-checks and aieos-native completed success on the tip, mismatches 0 (p153w345/ci345b.txt; 28 and 19 success conclusions, unit 4761, integration 322, property 253, base tests 5316 run with the two expected failures). Main's CI at the landed commit: met (below).

## AC8
(a) INV-005 to INV-008: no module under tests/property imports decision_replay; test_evaluation_properties runs the changed evaluate_task on its default path, without gov. No property test runs the loader.
(b) One state for each item of the contract's search:
- DEF-0137: done in part (AC1 to AC7); stays open for the test gaps of decision_replay_texts.
- DEF-0265: point (i) done; the other points open (other files).
- DEF-0030, DEF-0100, DEF-0115, DEF-0117, DEF-0213: not taken (3); open.
- DEF-0055: not taken (3); open; its Resume when is met: dated line with this task's records.
- DEF-0071: not taken (5); open; dated line.
- DEF-0056, DEF-0188, DEF-0190: not taken (4); open.
- DEF-0266: not taken (5); open.
(c) Open items that block v0.1: 10. Search: the files docs/Deferred/DEF-*.md that have a line "- Blocks v0.1: yes" and a line "- Status: open|resumed|waiting-owner": DEF-0030, 0095, 0101, 0105, 0117, 0132, 0137, 0162, 0194, 0213.
(d) Ruled (D-11539 (3)): DEF-0137 stays open with "Blocks v0.1: no" from the records commit on, after main's CI has passed; the count is then 9. For: its stated reason (a red replay step blocks every acceptance) is gone, and a change of the governor can keep the old records green by the copy and the flag in one commit; what remains refuses or is text. Against: the workflow gives no --historical-governor yet, so a pin change without the workflow flag still fails the four records (known limit (5)). DEF-0132, open and blocking v0.1, carries that duty: its dated line of AC8 goes into the same records commit.

## Reviews: three rounds; only round 3 binds the tip
Round 1 (first commit; lapsed): R1 claude-haiku-5-5 (agent a130cb97e55110899), R2 claude-opus-5-6 (agent a5e2b07b156392ae5). D-11535 (2) to (7): Opus U1 mended; Opus U2 (engines/__init__.py) to DEF-0265; Haiku 1 and 3 ruled not B; Opus W1, W3, W4, W5, W8, W9 mended; Opus W2, W6, W7, W10 to W14 and Haiku 2, 4 to 8 accepted limits.
Round 2 (second commit; lapsed): R1 claude-haiku-5-5 (agent a1b48a20697c79adf), R2 claude-opus-5-6 (agent a369603d24a615241). D-11536 (3), (4): no class B; Haiku 1 to DEF-0265; Haiku 2 accepted limit with a dated sentence on DEF-0137 (no case gives the listed bytes under another name); Opus W1 to W5 accepted limits (W3: the checkout that replays a record through decision_replay_texts must also hold the record).
Round 3 (the tip): R1 claude-haiku-5-5 (agent a4565bf685e8b03b0), R2 claude-opus-5-6 (agent a3fbddc0bbf0bd054; decision_agent_review; same model family as the worker, not independent in kind). No class B. D-11538 (3):
- Opus U1 (engines/__init__.py :1 to :2 untrue with a governor copy): a dated entry in DEF-0265's Log; the file is forbidden.
- Opus U2 (decision_replay.py :938 to :939: not plainly false, but it leaves out that with --governor-pin X --historical-governor X a record of X takes the present path): class U; a dated entry in DEF-0265's Log. The code and the module docstring (:100) are right. Blocks v0.1: no.
- Opus U3 (test_decision_replay_governor.py :466 to :473 claims more than it shows): test strength; accepted limit, with one sentence in the dated line of DEF-0137.
- Haiku 1 ("byte-identical" while the test compares after line ends are made equal): W; the two texts are byte-identical, cut by machine; accepted limit.
- Opus W1, accepted limit (AC3 allows it): a record made after a governor change whose contract still rests on a commit with the older governor is also replayed through the copy; nothing compares times. Blocks v0.1: no; no push 2c.
- Opus W2 (the sentence at :143 to :144 can read as if the flag were enough), W3 (listed_governor_copy checks only the folder name "engines"), Haiku 2 (:86 to :96 not updated for the copy; :96 to :99 say it), Haiku 3 (LIMITS :280 to :284 reads as a guarantee), Haiku 4 (TheSources' docstring is wider than its assignment check): accepted limits, each Blocks v0.1: no; true as written or coverage only; not fixed here because there is no push 2c.
- Haiku 5: the rule it did not find is the import check of deterministic_rule in aieos-checks.yml; no change.

## Readings and known limits
- AC5 "starts no process" read as "of its own"; AC2 governs a failed gate, AC3 a passed one; "older" is decided by the hash a record names.
- KNOWN LIMITS (1) to (5) of the contract.

## Departures
Three commits on the task branch, not one (a mend before the first push, D-11535; a mend after the red CI, D-11537); one push 2b, no push 2c; a new suite run and two new reviews each time.

## Reviewers of the accepted commit
R1 (claude-haiku-5-5, agent a4565bf685e8b03b0): other_model_review. R2 (claude-opus-5-6, agent a3fbddc0bbf0bd054): decision_agent_review, same lineage as the author, not independent.

## Accepted limits (each Blocks v0.1: no)
The reviews of the third round found L1 to L8 (D-11538 (3)); no further push was made (no push 2c), so they are stated instead of mended. The reviews of the first two rounds found L9 to L15, ruled accepted limits in D-11535 (7) and D-11536 (3). Those reviews lapsed, but the points still hold at the accepted commit; each is incomplete wording or test strength only.
- L1. A test of the watched load's finding claims more than it shows (Opus U3; test strength).
- L2. A sentence says "byte-identical" while the test compares after line ends are made equal; the two texts are byte-identical, cut by machine (Haiku 1).
- L3. A record made after a governor change whose contract still rests on a commit with the older governor is also replayed through the copy; nothing compares times (Opus W1; AC3 allows it).
- L4. The sentence at decision_replay.py :143 to :144 can read as if the flag were enough (Opus W2).
- L5. listed_governor_copy checks only the folder name "engines" (Opus W3).
- L6. decision_replay.py :86 to :96 is not updated for the copy; :96 to :99 say it (Haiku 2).
- L7. The LIMITS entry at :280 to :284 reads as a guarantee (Haiku 3).
- L8. The docstring of the test class TheSources is wider than its assignment check (Haiku 4).
- L9. No test in the suite loads the governor copy under the real watch; the test of the watched load uses a stand-in, so for this copy it rests on the runs outside the suite (round 1 Opus W10, Haiku 8 (b) and (c)).
- L10. Some tests of the texts are weaker than they look: the LIMITS entry of TASK-345, or the new paragraph in the module docstring of evaluation.py, can be removed and no test fails; and the test that only the replay passes gov does not see a call through a mapping (round 1 Opus W12 and W13; round 2 Opus W1 and W2).
- L11. No test shows that decision_replay_texts refuses a record of an older governor; that rests on reading (round 1 Haiku 8 (a)).
- L12. The way round of the contract's limit (2) works only when the log of the checked-out commit also holds the record; a record logged only after the governor changed has no such commit (round 2 Opus W3).
- L13. decision_replay.py :297 leaves out that the gate of the older governors also tells its finding once when the log holds only execution records; :80 to :82 say it (round 2 Opus W5).
- L14. Three short wordings: "start gate" is not explained in the docstring of _replay_acceptance, the comment at decision_replay.py :1120 leaves out the line told once at the end, and one test name can be read in two ways (round 1 Haiku 4, 5 and 6).
- L15. No test gives the listed bytes under another name, so the name check of AC6 is not shown alone (round 2 Haiku 2). Like L1, it is also named in the Log of DEF-0137, for the next task that changes test_governor.py.

## The landing
By D-11540: one push of the three commits to main (013bd9c26c337de5a6158ba804ebd58e8539de47 to 448c968587718f6933be0a2282175736891dde03) after a dry run and a secret and e-mail scan, then a guarded fast-forward of the local main. No launched session was running at either step (two process counts of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51783325932 and aieos-native run 51783326008: both succeed, mismatches 0. None of the eight task steps left with 'no task': 4761 unit, 322 integration and 253 property tests ran; deterministic_rule: files 363, changed paths 0, findings 0; OPS-003: files 363, findings 0; static_security_analysis: 5 lines 'No issues identified.'. G0 scope and the GOV-003 base tests printed 'no task', as expected. Replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path), the same counts as main's last read before the landing (p145r532/fetch_out.txt). The checks job took 197 seconds (2026-12-25T12:14:04Z to 2026-12-25T12:17:21Z).

## Slips
None changed anything of the repository or of GitHub beyond the released steps. The stops and slips are on the History page of these records.

## Numbers
- Items opened 0, closed as done 0, dropped 0; dated lines on items 6 (DEF-0024, DEF-0055, DEF-0071, DEF-0132, DEF-0137, DEF-0265). Open items 75, unchanged. Items with 'Blocks v0.1: yes' 9 (10 before): DEF-0137's line is "no" from these records on (D-11539 (3)); the count of 10 in AC8 (c) is the state at the acceptance.
- Accepted limits 19: the contract's known limits (1) to (4), counted as 4 (its (5) is carried by the open item DEF-0132), and 15 numbered above. Points of the first two rounds that repeat a contract limit or one of L1 to L8 are not counted twice (D-11541 (3)). TASK-345 is the fourth accepted task of batch 31, so batch 31's running total of limits is 41 (22 before).
- TASK-345 closed no item as done, so it is a product task, not a clean-up task (contract, BATCH), and it closes no rise. Owed in all does not change. Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 2; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 13; together 120.
