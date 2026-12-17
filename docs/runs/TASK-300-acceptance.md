TASK-300 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-17, recorded 2026-12-17). Decided by: decision agent (A41, A51), the acceptance decision D-10677 (a fresh decider instance, agent aea38ca20d6e3f4fd, definition revision 16, not the instance of the second review and not that of D-10676), after the decisions D-10641 to D-10676 (the contract D-10641, the code commit D-10653, push 2 D-10662, the CI failure of the code commit and the fix D-10663 to D-10674, push 2b D-10675, the read-back D-10676); landed by D-10679 (push 3, prepared under D-10678); records D-10680, whose instance authored their texts; not the owner's acceptance and not a governor result. Bound to the head 7ed83973dab679786118dfcebcccc22723689f60 of the branch task/TASK-300 (two task commits, the code commit 973c2e8b7df9ba0c44c9242d9b6e9b72c968778f and the fix commit 7ed83973dab679786118dfcebcccc22723689f60, on the contract commit 13b3ca1062e4fc02df5d9651812ed8dad6545434; tree 1fadac2992bfb82b472a19c8bd1dedf99e943a07) and to the contract docs/tasks/TASK-300.yaml (sha256 3d81673698087f712dc01795a759cf02e828f6207f037c06cf9f01e59e458e60, base 52ab5efbbfe110c2afd3e7ef0b1710e4b6024137). Risk high; owner_kept_act false (docs/tasks/TASK-300.yaml :209; the decision agent accepts, :55-:56). No human reviewed this change. The high profile (AC11): an other-model review and a separate decision-agent review, both read-only and bound to the evaluated commit before any fast-forward of main (section "The reviews"); the standing is advisory (A31). Accepted as built, with the stated gaps of AC3 and AC7 and the limits below; DEF-0213 stays open, and the points left are in DEF-0230.

## The change
Two task commits change five paths of the write set (docs/tasks/TASK-300.yaml :102-:109), all M, each with the AIEOS-Task: TASK-300 trailer as its last message line (rec300l/checks_out_main300.txt). The code commit 973c2e8b7df9ba0c44c9242d9b6e9b72c968778f does the design W1 to W5 (:13-:42): the sixth table log_watermark and its readers and setter (writer.py), the move of the watermark in append_event only under the four conditions of specification 1 section 8, recovery's step 0 and the explicit re-adoption (startup.py), with their tests. The fix commit 7ed83973dab679786118dfcebcccc22723689f60, whose one parent is the code commit, answers the CI failure of the code commit (deterministic_rule: two open(..., 'wb') calls in the writer tests, which may open only 'rb' and 'ab') and the first reviews (D-10663): FX1 the two tests write the edited or cut log with 'ab' as the new log of a second temporary root whose store is a sqlite3 backup of the first; FX2 the re-adoption's exception finding says whether its record may stand or stands, with a new test; FX3 the docstring limits (4) and (8) widened and (9) and (10) added, and the stand-in sentences updated; FX4 the payload's exact key set asserted and a held-back case that cannot occur removed. The path tests/integration/test_startup_repo.py of the write set is unchanged. TASK-300 is the redo of the void TASK-298 (D-10641), which redid the void TASK-297 (D-10627, D-10628).

## The acceptance criteria (numbering of the contract; D-10677)
- AC1: met. Tests in tests/unit/test_writer.py class TASK300Watermark (the five-table migration, the failing CREATE TABLE log_watermark, a form with reads and log_watermark but no submissions refused, the no-task append on an earlier form), R4Store and R15; both reviews judged the store form correct (second review pair: R1 :13, R2 :32-:36). The failing CREATE is tested only from the five-table form (DEF-0230 (3)).
- AC2: met. The TASK300Watermark move tests and the mutants m3 to m8 (AC7); neither review found an input that moves the watermark against the four conditions of specification 1 section 8 (second pair: R2 :8-:12, R1 Q1).
- AC3: met. The step-0 tests in tests/unit/test_startup.py cover an edited byte, a cut and a malformed row; a cut at a line boundary is covered only through a read_log stand-in. The integration test TASK300WatermarkFiles cuts before[:-1], which also drops the final LF, so its cut log is damaged as well as cut (DEF-0230 (2)).
- AC4: met. The adoption, damaged-log and no-store tests, the no-store finding also with a damaged log (second pair: R2 :18-:28, R1 :10-:11).
- AC5: met. The re-adoption tests, the FX2 test included; recover never calls the re-adoption, by name or by attribute (an AST check) (second pair: R2 :18-:28).
- AC6: met. TASK300WatermarkFiles runs the hole of revision 7 end to end over real files (second pair: R2 :18-:28).
- AC7: met as written, with a stated gap (D-10676 (c)). Fourteen mutants (f300/mutants300b.py :15-:36), all killed (f300b/m1_out.txt to m14_out.txt; controls f300b/m0_unit_startup.txt and m0_unit_writer.txt): m1 no_check_at_start, m2 adoption_without_finding, m3 move_after_every_append, m4 move_without_read_back, m5 move_after_edit_below, m6 appended_row_not_checked, m7 move_on_fence_record_without_check, m8 malformed_row_raises, m9 readopt_unchecked_log, m10 malformed_not_refused_at_start, m11 no_store_finding_only_undamaged, m12 set_mark_result_ignored, m13 exception_forgets_record, m14 extra_payload_key. The nine that AC7 names are m1 to m9. The output files carry no names; the mapping follows the order of the MUTANTS table. m14 is killed by the test's result assertion (the writer refuses the record; m14_out.txt :117-:124), not by its key-set assertion: no mutant shows that assertion to bite (DEF-0230 (1)). m7 also breaks a base test (R3Refusals).
- AC8: met. The docstrings of writer.py and startup.py state the four conditions and limits (1) to (10); this page states the limits beyond the contract. The reviews found no added line over 120 characters or holding a CR, a tab or a non-ASCII character (R1; R2 Q5).
- AC9: met, read at the evaluated tip (D-10663 (c)). The clone was at the code commit 973c2e8b7df9ba0c44c9242d9b6e9b72c968778f, with the five changed paths at the tip's content (f300b/suite_s_out.txt :1-:2). Unit: 135 modules, 4442 tests. Integration: 51 modules, 293 tests, with test_decision_replay_historical_record.py out of the 110 s cap in the suite and passing alone (2 tests, 50 s; f300b/alone_s_decision_replay.txt). Property: 53 modules, 249 tests. FAILING lines 0. The base tests failing are exactly the 15 lines of the BASE TESTS line (f300b/suite_b/failing.txt).
- AC10: met, read at the evaluated tip (D-10663 (c)). CI of task/TASK-300 at 7ed83973dab679786118dfcebcccc22723689f60: aieos-checks 49984232477 (28 success) and aieos-native 49984232478 (19 success) (p2t300b/fetch_out_t300b_1.txt); unit 4442, integration 295, property 249 (p2t300b/check_out_t300b.txt :55-:57); the rule steps report 0 findings (:40-:41); OPS-002 0 of 5 owner-kept (:34); the GOV-003 base tests step ran 4959 tests with 15 failed, the lines of the BASE TESTS line (:48-:50); "mismatches: 0" (:69). The code commit's run at 973c2e8b7df9ba0c44c9242d9b6e9b72c968778f failed only in deterministic_rule (p2t300/check_out_t300.txt); AC10 names the code commit, and it is read at the evaluated tip.
- AC11: met. R1, an aieos-reviewer on Haiku 5.5 (agent a8fce8fe922304905), and R2, a fresh decision-agent instance on Opus 5.5 (agent a00ab7acf5124b18a); both records begin "EVALUATED 7ed83973dab679786118dfcebcccc22723689f60" and were made while main was still the contract commit (section "The reviews"; the models were read in the agents' transcript records by D-10680).
- AC12: met by these records and by the hook check. The user's Claude settings name two hook commands, the bash guard and the text-block guard, and no hook file names the store. The decision agent read this (D-10677), and the push-3 checks repeated it by machine (rec300l/checks_out_main300.txt :1).

## Limits beyond the contract (D-10663 (d), D-10676 (d), D-10677)
The contract's KNOWN LIMITS (1) to (8) (docs/tasks/TASK-300.yaml :77-:84) stand. The fix commit's docstrings widen two of them and add two:
- (4) adds: "such a task.submitted line still releases its lease at start until TASK-299";
- (8) reads: "a COMMIT or a read of the store that fails after the line is written raises, with the line standing";
- (9) step 0 and the re-adoption read the log and the watermark in two steps, and step 0 reads a missing row and sets it in two transactions. So an append between them can make them refuse a log that is not cut (they fail closed) or leave the watermark at the shorter log that was read;
- (10) an unreadable line makes recovery and the re-adoption refuse the log until it is repaired by hand, and a malformed watermark row refuses every start until the re-adoption, which has no command, replaces it.

What the contract's limits already mean (R1 3, R1 4, R1 5 and R1 10 of the second review pair):
- By (3), everything past the watermark is unchecked at start, including the lines between the watermark and a held line. A watermark of length 0 (an empty or absent log adopted) guards no byte.
- By (4) and (10), any unreadable line past the watermark holds it back, not only a task.submitted line.
- By the MIGRATION line, a store of an earlier form is refused by every writer function and by recovery until migrate_store runs.

Accepted limits (rule 18 B1; Blocks v0.1: no):
- The re-adoption's exception finding says "the record stands" on the strength of the append's result, so its text is wrong if another writer changes the log between the append and the read (second pair R2 Q2). Why: the refusal is still given; only its text can be wrong. Not fixed: any re-read has the same race, and the module assumes that nothing else writes the log or the store while it runs.
- The re-adoption refuses a damaged log before its "nothing to do" case, where W5 says it "otherwise does nothing" (first pair R1 5). Why: it fails closed, and the docstring states the code's order. Not fixed: an approved contract's design text is not changed after approval.
- Every append re-reads the whole log, so its cost grows with the log (first pair R2 F2). Why: this is cost, not correctness. Not fixed: an incremental check needs a design of its own.

Moved to items, not accepted: the row anchoring (DEF-0213's Log line of 2026-12-17), and the further points of DEF-0230.

## Facts read (R1 6)
A boolean fencing counter does not reach the comparison of the move: src/aieos_bootstrap/records.py :841 and :843 check the fencing_token of every line that carries one; :733-:734 require _is_int(counter, 0), and the epoch goes through _is_str or _is_int; _is_int excludes bool (:239); a line with a finding has event None (:179); and _unanchored (src/aieos_bootstrap/writer.py :833-:839) returns True for event None, so the watermark is held back. D-10677 read writer.py in a copy of the source said to be at the tip; the records script checks these lines in the repository at the tip (D-10680). This is not a wrong move (D-10677 (b)).

## The reviews
Two read-only reviews of the tip 7ed83973dab679786118dfcebcccc22723689f60, each in its own instance, each bound by its brief to the tip, the contract and the pins; each record is the transcript's hand-back, extracted unchanged by a create-only script (the files are pinned in section "Pins"). R1, the other_model_review: an aieos-reviewer on Haiku 5.5 (agent a8fce8fe922304905); brief p2t300b/review_brief_t300b.txt; record p2t300b/review_out_raw_t300b_t.txt. R2, the decision_agent_review: a fresh decision-agent instance on Opus 5.5 (agent a00ab7acf5124b18a); brief p2t300b/review_g_brief_t300b.txt; record p2t300b/review_out_raw_t300b_g.txt. Both records begin "EVALUATED 7ed83973dab679786118dfcebcccc22723689f60" and were made while main was still the contract commit. Neither finds the four conditions broken or a scope breach; their one disagreement, on m14, is settled for R1 (D-10676 (c), D-10677). The first pair reviewed the code commit (p2t300/review_out_raw_t300_t.txt and p2t300/review_out_raw_t300_g.txt) and led to FX1 to FX4 (D-10663). Under A97 (5) and A98 (1) only R1, by a model other than the main session's and the decision agent's, counts as independent; R2 is the decision agent's own lineage. Both are advisory (A31).

## The findings (D-10663, D-10676, D-10677)
Rule 18 B1: a new finding is fixed, an accepted limit or an item; "recorded only" is not an option for a code finding (D-10677 (c)). The texts are in the review records (section "Pins"); "second pair" are the reviews of the tip, "first pair" those of the code commit.
- Fixed in the fix commit 7ed83973dab679786118dfcebcccc22723689f60: the first pair's findings that D-10663 took (FX1 to FX4, section "The change").
- Into DEF-0213's Log line, not a limit, because the event log is a check of the product (master plan point (6) (a)): second pair R1 2 and R2 Q1, the watermark moving over a hand-written task.submitted line that a submission row matches (DEF-0220 (i) when the row was left by a failed append).
- Restatements of the contract's own limits, with no new behaviour: second pair R1 3, R1 4, R1 5 and R1 10 (section "Limits beyond the contract").
- Accepted limits (Blocks v0.1: no): second pair R2 Q2; first pair R1 5; first pair R2 F2 (section "Limits beyond the contract").
- Into DEF-0230: m14 (1); the integration cut (2); the three-table CREATE (3; second pair R2, first pair R2 F6); read_watermark's raises (4; first pair R1 13); the spec texts (5; second pair R1 7 and R1 11, first pair R1 4); step 0's exception text (6; second pair R2); the first pair's test gaps (7; R2 F3, F7, F11, F8 and R1 10).
- Evidence notes only, no code finding: second pair R1 8, R1 9 and R1 12; first pair R1 7 (m7 also breaks a base test) and R1 12 (the 110 s cases, resolved by the alone run); the mutant files carry no header.

## The landing (D-10678, D-10679)
Push 3 moved GitHub main from 13b3ca1062e4fc02df5d9651812ed8dad6545434 to 7ed83973dab679786118dfcebcccc22723689f60 by a fast-forward of the two task commits, with no force (rec300l/push_out_main300.txt), and the route's ff mode then moved the local main to 7ed83973dab679786118dfcebcccc22723689f60 (rec300l/ff_out_main300.txt, rec300l/post_out_main300.txt). The CI of main at 7ed83973dab679786118dfcebcccc22723689f60: aieos-checks 49990143320 and aieos-native 49990143295 completed with success (rec300l/fetch_out_main300_1.txt); G0 detect "no task"; SEC-001, SEC-002 and SEC-003 0; GOV-003 evaluator change 5 of 5; OPS-002 0 of 5; the INV-010 step printed "replay: running the entry with 1 accepted engine pin(s); python 3.12" and "replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2"; the conformance base run passed with record conformance-run-91b360d236c1cf4c29a55417fff7b30ec76604e37cedcebc452e8b81b35047bb and base 13b3ca1062e4fc02df5d9651812ed8dad6545434, its notice reading "resume check a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5; base resume check file a6d5842624ab82caad899f100630adfb687061068de71919bb5ae7bc5c6088c5; base 13b3ca1062e4fc02df5d9651812ed8dad6545434 (the tip main held before the push of 7ed83973dab679786118dfcebcccc22723689f60)" with 32 results, every one PASS, RC-11 PASS included (read by the records script make_records_300.py from the run's raw log, rec300l/at_main300/log_49990143320.txt); "mismatches: 0" against the pinned shape (rec300l/check_out_main300.txt). On main the task-gated steps report "no task", so the test counts are the branch run's (AC9, AC10). The exit condition "the aieos-checks run of the accepted commit succeeds" holds on the branch and on main.

## Touch list and B5b
The touch list is the contract's (docs/tasks/TASK-300.yaml :48) and the rule 19 B5b list is the contract's (:49); both are checked against the contract's text by the records script make_records_300.py, which also runs the B5b search again, read-only, over docs/Deferred and refuses unless it finds the 15 hits that the contract's search found at the base (DEF-0041 :11, :12, :16 and :19; DEF-0086 :9; DEF-0087 :11, :13, :24, :25 and :27; DEF-0135 :29; DEF-0142 :35; DEF-0152 :47; DEF-0213 :33; DEF-0220 :15), and unless this record names every item of both.
- DEF-0213 (the task's item; touch list; B5b): still open; D-10584 C2 (i) is done by TASK-300 and C2 (ii) is TASK-299; its Log line of 2026-12-17 states what remains; Status open and 'Blocks v0.1: yes' unchanged.
- DEF-0220 (touch list; B5b): still open. Its 'Resume when' fires (startup.py and writer.py changed), but its texts and tests are a clean-up of their own (rule 18 B1; rule 15: one function), not this task (AC12); DEF-0230 is scheduled with that clean-up.
- DEF-0219 (touch list): still open; its 'Resume when' does not fire, because recovery.py and its tests are unchanged (AC12).
- DEF-0030 (touch list): still open, not related: its open point is the stale-evidence trigger and the re-verify scheduler.
- DEF-0059 (touch list): still open, not related: execute has no caller and held_lease is unchanged.
- DEF-0087 (touch list; B5b): still open, not related: the texts of the writer's reads functions are not changed.
- DEF-0092 (touch list): still open, not related: none of its points is the watermark, and TASK-300 changes no hook file and no workflow.
- DEF-0139 (touch list): still open, not done: TASK-300 changed tests/integration/test_writer_files.py, which its item 4 names, but the Windows skip that item means stays (now :234); claude_starter.py, the G0 detection and SEC-002 are unchanged, and none of its 'Resume when' events is met (D-10680).
- DEF-0142 (touch list; B5b): still open, not related: the read-set limit of the Work Order compiler is unchanged.
- DEF-0228 (touch list): still open, not related: evaluation.py and its tests are unchanged.
- DEF-0152 (B5b): still open, not related: the caller of the gate maker is unchanged.
- DEF-0041, DEF-0086 and DEF-0135 (matched by the B5b search): closed items, not related.
- New item: DEF-0230, after the rule 19 B5c search cited in it; the open item that the search matched, DEF-0213, does not name its condition, so none goes under B5a (a).
No hook of the user's Claude settings reads the store (AC12): the push-3 checks found two hook commands, both known guards, and no hook file naming the store (rec300l/checks_out_main300.txt :1).

## Numbers
- Items opened 1 (DEF-0230); closed as done 0; dropped 0.
- Open 80 before this commit and 81 after it (counted by the records script make_records_300.py with the pattern of `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`; run again after the commit as a check of the records decision).
- Open with 'Blocks v0.1: yes' 13 before and 13 after (the same list piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes'`: DEF-0230 opens with no).
- Entries added to existing items by this task: 1 (DEF-0213, the partly-done line of C2 (i)).
- Accepted limits of this acceptance that no item carries: 10 (the contract's KNOWN LIMITS (1), (5), (6), (7) and (8), the fix commit's (9) and (10), and the three accepted limits of rule 18 B1); (2), (3) and (4) are carried by DEF-0213; batch 24's running total of limits 6 + 10 = 16 (docs/runs/TASK-296-acceptance.md :67).

## Batches and running totals
TASK-300 is the second accepted task of batch 24 (TASK-296 the first; TASK-297 and TASK-298 are void and were never accepted). It closes no item, so batch 23's rise stays 1 of 10 with 9 owed and batch 22's stays 4 of 9 with 5 owed (docs/runs/TASK-296-acceptance.md :70); DEF-0230 was opened in batch 24 and counts toward neither. The other running totals of point (6) (c), revision 19, are unchanged (docs/runs/TASK-296-acceptance.md :70): owed in all 11 + 0 + 2 + 0 + 2 + 20 + 5 + 9 = 49. Batch 24 is in progress, 2 of its 5 accepted tasks (TASK-296, TASK-300); which of the Log lines it added to existing items count as entries is read at its count, made at the acceptance of its fifth task. The count script count_batches.py of the records route is run read-only after this commit, after a sha256 check against docs/runs/batches-15-to-19-count.md :25 (D-10680); batch 24 is not ended, so its output is not quoted here.

## Departures
The decision numbers of the route are those that D-10677 planned: D-10678 the preparation of push 3, D-10679 push 3, the fast-forward and the CI read of main, D-10680 the read-back and these records. D-10680 corrects three facts of the approved draft: the state of DEF-0139 (its item 4 names tests/integration/test_writer_files.py, which TASK-300 changed; the skip it means stays), the line of DEF-0092 (tests did change), and the facts of R1 6, whose lines the records script now checks in the repository at the tip. TASK-300's contract has no BATCH line; it is batch 24's second accepted task because the count reads only records commits named "Records of TASK-N: the acceptance". This record cites the outputs of the CI and of the runs by their pinned files instead of copying them (section "Pins").

## Notes
13b3ca1062e4fc02df5d9651812ed8dad6545434 is the branch base, the contract commit, which was main before push 3; 52ab5efbbfe110c2afd3e7ef0b1710e4b6024137 is the contract's base_commit, its parent (the records commit of the void TASK-298). Stops and slips of the route, from the contract to these records, are each ruled in the decision that followed them (D-10641 to D-10680) and are not restated here (rule 18 B4).

## Pins (scratch files of the session scratchpad; sha256 computed by the records script. Each is pinned in the session checkpoint, or in f300b/pins_f300b.txt, which the checkpoint pins, or, for the wait, fetch and check outputs of main's CI and its two raw logs, in rec300r/pins_main300.txt, written before these records and pinned by the checkpoint part after this commit)
- d300/src300.diff sha256 4ecd74bbb1564acfdf6587a2852a202dd52ba6dc2fa3f60affe5fde4f434a10d
- d300/tests300.diff sha256 9f5152e3e68c42a4e68863289001f2446d79586e09dd4484b20efbc0aa07b563
- f300/fix300.diff sha256 ae10598e6b714f5b2c26021a4ef4e2d5b8abca4a4807edadb273bbea780e6d9d
- f300b/pins_f300b.txt sha256 562c2ccff2932de04513a275b2a5643ceadb157aa16860e50bc2f987e4d04a6c
- p2t300/review_brief_t300.txt sha256 57ed3173c5ff7ec1d0d33b36eab56f9002282046c1c03dffef664cb898747833
- p2t300/review_g_brief_t300.txt sha256 a726d4af8dbec2f6bf7322a3954a31ea115d043b8efff61dd56361f17855d762
- p2t300/review_out_raw_t300_t.txt sha256 842623ea4e995f833236e9dcd5341a244cc021fd353955736a11276f2c2e9f7b
- p2t300/review_out_raw_t300_g.txt sha256 4c210b84c4bf771a013296f4bf24a6078a85c45096e3e2bda6435b7e0b184436
- p2t300/check_out_t300.txt sha256 4e24349253a2fb2b0693c026f13b964b14ba7d126f7cb503ed972ba6bfa351e6
- p2t300b/pins_ids_t300.txt sha256 2e52d0462d9f2f6663e1ec0741e88b23331ada757375f5d382e18be8904f0699
- p2t300b/review_brief_t300b.txt sha256 d6272c29204c2bce17d92cad1982cd02e87cce5dc43bac39a9517becb79e7985
- p2t300b/review_g_brief_t300b.txt sha256 07f5fc4f4244f03c597f025116237f945e9cc4429a916da76c14babfb35c433b
- p2t300b/review_out_raw_t300b_t.txt sha256 d5dd431ba33af6befcec9b13a3f82554e46d4f60348b041ddd2e648035b57b5e
- p2t300b/review_out_raw_t300b_g.txt sha256 ad24c414909f9c6cf5bca3f76208d3dfe64139da09590b1585e1817cbf3b43e0
- p2t300b/fetch_out_t300b_1.txt sha256 73e2b4e79e1c00583d7ccc7f58b2ab17900ff84e01ae234f9b85699be94aaa8f
- p2t300b/check_out_t300b.txt sha256 3cf266b099e77aca0d4faaa43cc6dd9d67fd49fef5382d3c83012caa18ed5457
- rec300l/checks_out_main300.txt sha256 b08ab8b520e28acf1fa5b3ba4c2f01843a8320a14afc94be98461ba2ca99aacd
- rec300l/push_out_main300.txt sha256 29eee152f921b54d33382d76de82cb1d7441a179e0f995f7ea1dc26bb689dfc0
- rec300l/ff_out_main300.txt sha256 3dfa840185ad089d192572b8d5b0329d65273fb69a72f4f36d9672f3c56dc766
- rec300l/post_out_main300.txt sha256 866edf9cd52284de39579f023d75b3a31786d5f70aaeac1f740e35fc0d389695
- f300/mutants300b.py sha256 53f1c87df3330215bf9e56d49f6546d04da6e31d8775585c31c755b9321d5d9d
- f300b/suite_s_out.txt sha256 ebfdb7c82e2d73bd097ffb074e499e19147e7ed18935f5c221a21413179864b6
- f300b/alone_s_decision_replay.txt sha256 918ce9db2bc1b8542a35022c445e254382e572f05dd8bb43e30479745245d0fd
- f300b/suite_b/failing.txt sha256 820fc2ded7f68635cd8ecefe405441e50ee8b6c941fad617882737d69a7b5671
- f300b/m0_unit_startup.txt sha256 2d0e0d76614b5ff0431c724c686919fd04bf3c2e4658663c30f2fac633e4463b
- f300b/m0_unit_writer.txt sha256 1e1f2b3412ec4de9f1d793f72b047056a8f61c19aa74419d0c9121d201509063
- f300b/m1_out.txt sha256 0b0de8fde8a83f3b7281809b837f01995c0660d7f73cb97c65d590d69e57447e
- f300b/m2_out.txt sha256 2d6e89b95b00b40bf3c5eeb062d16a6fafbc8eb4187c112be510b4b340d5d530
- f300b/m3_out.txt sha256 87af66ce67672b6df4055c29a014fc6fba67c54a134fb393420ab48a757b07a2
- f300b/m4_out.txt sha256 ba1a1a189fd8e9c1c0117caebccae68c1bd725753e994f3bb34ff6a889cc6169
- f300b/m5_out.txt sha256 1f49aebc79a2f7e64072d8141b15ae125574064194c0454131f37695868daa82
- f300b/m6_out.txt sha256 5bbba00e7b4877405a6bd7d47a85d55790584fdef33da99c97ebecabfce7d0e9
- f300b/m7_out.txt sha256 c4c8e09a632ff578795575c82c91f79022c16ea341a101e5e3d7589c6272d00f
- f300b/m8_out.txt sha256 6b3d6c2127af49759c4f2a2364e74a2505228c62565092c9fd27f59e3c987fff
- f300b/m9_out.txt sha256 c2e174193a3f7ddd95b8c6bed2f4f3e1fa45c0154ded7329c19495873d51256a
- f300b/m10_out.txt sha256 bad2653e828a5deec1271976931a71553262b7a09324b9e9c31e5643d04e2268
- f300b/m11_out.txt sha256 d04a02913bce647cf2fcdea008943faccefd86018ee2df3923ead7db9e1d5270
- f300b/m12_out.txt sha256 d934d2fa045ddd91b52634e2c28caf1ec385259b552ceb0f740a1f23301efbe6
- f300b/m13_out.txt sha256 4ff0aca644194c8f752e6e3fc7256c7cdd5b3a5747ebe7e6f0d3df1ba871e8a0
- f300b/m14_out.txt sha256 23a1ca00ba583261dc4795d897358e51012798702a46a5fc79857a2a21d65cdb
- rec300l/wait_out_main300.txt sha256 3c54631888c95a78d82e05f598bc5620a08a652d78d9963c0194ab7143e97158
- rec300l/fetch_out_main300_1.txt sha256 26efa6ff700ecfd4ff21093927420cde04842d6727e8de3f7ce1a0ed42ba3da0
- rec300l/check_out_main300.txt sha256 a2e93f48032f55902f0aaaa67747a0d75dd0100e45441290fff35e8082b35f35
- rec300l/at_main300/log_49990143320.txt sha256 c688dc0be10b6116f3c023f12640addeed2af0e1f01092d4af019e02ddf11c56
- rec300l/at_main300/log_49990143295.txt sha256 682fa491fb54b4d5da8d3b47aca15fe17d53dad0c1d82a73d4680dd101c99975
