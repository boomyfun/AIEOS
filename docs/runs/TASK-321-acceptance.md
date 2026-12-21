TASK-321 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-21, recorded 2026-12-21). Decided by: decision agent (A41, A51), D-11217 (a fresh decider instance, definition revision 16), after the design (D-11188 to D-11195), the code stage (D-11199 to D-11208), push 2 and its two reviews (D-11209 to D-11214), push 2b (D-11215), the C2 slip and the review findings (D-11216) and the CI read of push 2b (D-11217); landed at D-11220 (re-released under D-11221); the landing read-back D-11222; these records D-11224 and D-11225. Not the owner's acceptance and not a governor result. Bound to the two commits of the branch task/TASK-321 on the contract commit 98129ae669d6e42d6aa86e778ef2f191195bc526 (the contract's base_commit is 3de3b7eebdace3978919edefbd1fdc23302ab1f6): the code commit dfaa82839b52aa371d2b5fb4229399b284c66252 and the fix commit 5f32f708d20d52e9fbef49d8049b05e63f13a01d, the accepted tip; and to the contract docs/tasks/TASK-321.yaml (sha256 05647c8e836f8aefcf532ac79ad75eed1b630227bb9b020c6d5b46fea4e3cbb5). Risk high; owner_kept_act false (OPS-002 reads 0 of 8 owner-kept paths); the decision agent accepts under A41 and A51. No human reviewed this change. The high profile (AC12): an other-model review (Haiku 5.5) and a separate decision-agent review, read-only, on the code commit (D-11210) and again on the fix commit (D-11215), each beginning with EVALUATED and the evaluated id. Accepted with named limits; no item closes as done and none is opened.

## The change
Roadmap T4b (docs/plan/v0.1-roadmap.md, row T4): reverify.py (new, pure due(log, values)), the key 'values' of the stale-evidence trigger's answer (stale_trigger.py) and the launcher's step 'reverify' (launcher.py, paragraph 4a), which shows at every start that reconciled one count line and at most 20 entries for the DONE tasks' stale record ids that no later record answers, with the failed answers. It appends nothing, changes no state and never refuses a start. Eight paths from main, three of them outside tests: 3 files and 228 lines added plus removed (rules 20 and 21 hold; D-11207 and D-11213).

## The acceptance criteria
- AC1 to AC4 (due, answered, failed answers and purity, the event-id binding): tests/unit/test_reverify.py, 28 tests, ran 28 failures 0 errors 0 at the fix commit (D-11213 SUc).
- AC5 (the trigger's key 'values'): tests/unit/test_stale_trigger.py, class S6Result, two new tests.
- AC6 (the launcher step): tests/unit/test_launcher_stale.py, class TASK321Reverify (6 tests) and two REVERIFY_NONE assertions.
- AC7 (texts): launcher.py (u1), (u2) and paragraph 4a at the fix commit; reviews of D-11214 and D-11215; the one text inaccuracy found is (u3), in DEF-0030's Log line of these records.
- AC8 (tests and mutants): M1 refers_to not required, killed by the named test in p2t321/mut_d11212.txt; M2 commit binding not required; M3 empty or stale intent_versions answers; M4 agent_declared record answers; M5 answer with no outcome answers; M6 a fail answer dropped instead of listed; M7 a task that is not DONE listed; M10 a record earlier in the log than the latest listing event answers; M11 and M12 (the two mutants added with the fix commit: duplicate event id not deduplicated; task order by log order): each killed by the test that mut_d11212.txt names for it. M8 (the 'values' key returned on a refused result) is killed by test_every_refused_result_gives_values_none (ran 44, failures 1) and M9 (the step refuses a start on a raise) by test_a_raise_keeps_one_line_and_the_start_goes_on (ran 12, failures 2), both D-11201 (MAIN lines "D-11201 (M8)" and "(M9)"); they stand because the fix commit changes no code line of stale_trigger.py or launcher.py. (The test names of M1 to M7 and M10 to M12 below are taken from p2t321/mut_d11212.txt by command, not typed.)
  - M1: test_refers_to_must_be_the_id
  - M2: test_the_commit_must_be_the_trigger_commit_of_the_event
  - M3: test_the_intent_versions_must_be_current_and_not_empty
  - M4: test_an_agent_declared_record_does_not_answer
  - M5: test_a_record_with_no_outcome_does_not_answer
  - M6: test_a_fail_and_a_blocking_answer_end_due_and_are_listed
  - M7: test_a_task_that_is_not_done_gives_nothing
  - M10: test_a_record_before_the_latest_event_does_not_answer
  - M11: test_a_duplicate_event_id_is_ignored
  - M12: test_the_output_is_by_task_then_record_id
- AC9 (scope and bytes): eight paths from main, all in the write set; stale.py, reconcile.py and the workflow unchanged; outside tests 3 files and 228 lines; no TAB and no CR in added lines; Q1b: DEF-0139 found, not taken, reason (4).
- AC10 (the whole suite and CI): at the fix commit the suite gave unit 4590, integration 312, property 249, 0 failing modules (D-11213 SUc, p2t321/suite_fix321_out.txt); the base-test failing list is 31 FAIL lines (27 in test_stale_trigger, 1 in test_launcher, 3 in test_launcher_gone), p1t321/bt_fail_d11205.txt, sha256 2b2ba5718adde0663d52f7008fbb956cbbe065ef1a43f5f9e1b0a4de067c655d; CI of push 2 and of push 2b: 'mismatches: 0'; CI of main at the tip: aieos-checks run 50774499682 and aieos-native run 50774499572, both success, 'mismatches: 0', 74 lines (p3t321/check_out_m321.txt).
- AC11 (DEF-0058 P3 and the real log): the test test_a_stale_answer_after_a_run_refuses_every_later_start_at_that_head (p1t321/ac11_d11202.txt) shows that after a start at the head appended the task's evidence.stale event, a stale answer added to the DONE task makes every later start at that head refuse at the step 'stale_trigger' (the writer's conflict on the same event id, reconcile.py :71-:74) until the head moves; 'Blocks v0.1: yes' (DEF-0058 :7); not fixable inside this task, because stale.py and reconcile.py are outside its write set (TASK-321.yaml :9). The scratch run over a copy of the real .aieos/events.jsonl (p1t321/real_out_d11202.txt): 140 events, 0 evidence.stale events, 0 DONE tasks, 0 due entries, 0 failed answers, nothing appended, EXIT 0.
- AC12 (reviews): round 1 on the code commit (D-11210; R1 Haiku agent a51ee2072e1535562, R2 agent a9e2542efaf28ead4); round 2 on the fix commit: R1 agent-a133cc090ea3e5da8.jsonl :192 and R2 agent-a0ea56947ce3de968.jsonl :156 of the session's subagents folder; no class B; one class U, (u3); W points are the accepted limits below (D-11216 (3)).
- AC13 (closing and limits): the Log lines, the table and the limits below.

## The exit condition
The aieos-checks run of the accepted commit succeeds: run 50774499682 on main at 5f32f708d20d52e9fbef49d8049b05e63f13a01d (p3t321/fetch_out_m321.txt) and on the branch at push 2b (p2t321/fetch_f321.txt).

## The contract's KNOWN LIMITS (TASK-321.yaml :17), each named
(1) carrying out a re-verify (fetching a CI run again or a review) is an act outside the scheduler; (2) an answer bound to a base commit later than the trigger commit is not counted; (3) the scheduler calls stale._event_id, a private name of another module, and the coupling is bound by a test that its id equals the id stale.stale() produces; (4) a stale answer added after a run at the same trigger makes the next append of that run a conflict (reconcile.py :71-:74, DEF-0058 P3), which the scheduler inherits; (5) 'scheduled' is read as 'derived and shown as due', the decision agent's reading, not the concept's meaning; (6) the line shows at most 20 entries; (7) whether a failed re-verify reopens a DONE task stays the governor's open point 7.

## Accepted limits of the reviews (each 'Blocks v0.1: no'; a fix inside the task would be a push 2c, which rule 22 forbids, D-10777)
- AL1 (R1 item 3 of push 2b; D-11211 (3)): the launcher prints a record id with %s, so an id that is not a text prints as its repr; text of a line only; no wrong result.
- AL2 (R1 item 2): reverify counts a record with no source_class as no answer; a record.added on a log that check_log passes always has one (records.py :321-:323, :701-:702, :849), and on an unchecked log the id stays due, which is the safe side.
- AL3 (R2 item 3): an answer needs a record_id that is a text (records.py :324-:326 refuse one that is not); not named in spec 4 item 5; harmless.
- AL4 (R2 item 4): 'can never be answered' holds for one start's values; a later start with other values can answer it; wording only.
- AL5 (R2 item 5): the outer assertion of the order test is partly redundant; the test still fails on log order and M12 was killed; test strength only.
- AL6 (R2 item 6): M1 to M4 and M10 are killed by a KeyError, not by an assertion; each is killed all the same; test strength only.

## Departures, each with the decision that ruled it (found by the worker's Greps and checked in D-11224; a departure with no ruling is a stop)
- X1, 'reverify' added to the import set pinned in tests/unit/test_launcher.py: D-11201 :25 and :59-:62, restated D-11205 :31, D-11209 :344.
- due(log, values) in place of the contract's due(log, intent_current): D-11199 :21 (ruling 2(c)), restated D-11199 :664 and D-11209 :344.
- the launcher paragraph named 4a: D-11199 :664.
- DONE read with a copy of reconcile.accepts inside reverify.py, not by importing reconcile: D-11201 :37, D-11205 :34, D-11209 :344 (4).
- the constant REVERIFY in tests/unit/test_launcher_gone.py: D-11205 :31-:36 and D-11209 :344 (5) (departure 5).
- RL2's form of the real-log run (timeout 110, foreground, PYTHONUNBUFFERED): D-11204 :17 (ruling 2), D-11209 :344 (6).
- D-11195 :33: the DEF-0245 lines go in their own records commit, the contract commit's parent (approved departure from D-11194 (5)).

## Touch list, rule 23 table and Q1b (TASK-321.yaml :7 to :13; one state each)
- DEF-0030: taken in part (the scheduler AC1 to AC6, AC8; (u1), (u2) AC7); still open; 'Blocks v0.1: yes' stays; a dated Log line (below); the call site of specification 4 :83 not taken, reason (4); rule results at the core not taken, reason (3).
- DEF-0058: not listed under rule 23; given a state: scheduled again, its six points unchanged, its carrier the next contract that changes stale.py or reconcile.py; AC11 tested and stated; a dated Log line.
- DEF-0031: not taken, (4). DEF-0101: not taken, (4). DEF-0131: not taken, (3). DEF-0152: not taken, (4). DEF-0156: not taken, (3). DEF-0213: not taken, (4). DEF-0233: not taken, (3). DEF-0235: not taken, (3). DEF-0236: not taken, (3). DEF-0237: not taken, (3). DEF-0238: not taken, (3). Each reason is the one TASK-321.yaml :10 gives; each stays open; no Log line.
- DEF-0056 and DEF-0248: not related. DEF-0142: not taken, not related (TASK-321.yaml :10).
- Q1b: DEF-0139 found by the search over the sixteen ADJUST-ONLY paths; not taken, reason (4); its item names tests/integration/test_writer_files.py :168, which the commit leaves unchanged (D-11209 :344).
- No other item is opened or closed.

## Numbers
Items opened 0; closed as done 0; dated entries 2 (DEF-0030 and DEF-0058); accepted limits 6 (AL1 to AL6). Open items (the DEF files with a Status line open, resumed or waiting-owner), before and after these records: 82 and 82. Of them with 'Blocks v0.1: yes': 13 and 13. Owed clean-up in all: 65, unchanged (the value of docs/runs/TASK-320-acceptance.md :95; TASK-321 closes no item). Class: a PRODUCT task using D-11195's one deferral of batch 26's clean-up (master plan section 6 point (6) (c)): T4b is the next roadmap task and DEF-0030 says 'Blocks v0.1: yes'; the owner is told in the final reply. Batch 27 holds TASK-316, TASK-317, TASK-318, TASK-320 and TASK-321, its fifth task; its count is read after the records commit by count_batches.py and its entries are classified at batch 27's end.

## The landing
Push 3 (D-11220): a fast-forward of GitHub main from 98129ae669d6e42d6aa86e778ef2f191195bc526 to 5f32f708d20d52e9fbef49d8049b05e63f13a01d (two commits, no merge, no force; p3t321/push3_out321.txt, p3t321/lsr_after321.txt). The local main followed by a fast-forward (p3t321/ff3_out321.txt). CI of main: 'mismatches: 0' (p3t321/check_out_m321.txt). The branch task/TASK-321 stays, on GitHub and locally; removing it is its own decision.

## Pins (scratch files; sha256 computed by the records chain)
- p1t321/pin_main321.txt sha256 6123db10cdc7e2c5fc3b2e575d03ea7d28117b3cd4258d0d9325b5b60600fe42
- p2t321/pin_tip321.txt sha256 6c4737ad82768b452972c702f40a802451d5b18b196723738e7f7f0022d9b9a8
- p2t321/pin_fix321.txt sha256 65491e2d15e0f7d200ac5b6ee605ed1ae89ae51a432aa5704d2d22665fbc285c
- p2t321/range_b321.diff sha256 480325425ee4d6220318d81ea7ac94697020a75a8425afb35dcee0a05bae8ea9
- p2t321/range_b321b.diff sha256 45d1f079b6a77a18f7bfa6be4d3512b64f8f9683fbae3bb9b972519fe5a05842
- p2t321/ci_f321.txt sha256 a6299d1aa19ce176385ac9a1ebeeaf7467c3a8101d58a367319edcb516660ae7
- p2t321/fetch_f321.txt sha256 21969a5c526fe2c1205fdf6d78ce57b1b99a0bb754ac909ca2149b6972bba425
- p2t321/mut_d11212.txt sha256 ce1b4f9924349fb346184387e301fdd34aeb76daccf2c0997a592742e096e1fb
- p2t321/suite_fix321_out.txt sha256 fd891468ab95a723cd5dcc66705b48b6a72ca475db7ba6628e082d58ce32c8b7
- p1t321/bt_fail_d11205.txt sha256 2b2ba5718adde0663d52f7008fbb956cbbe065ef1a43f5f9e1b0a4de067c655d
- p1t321/ac11_d11202.txt sha256 79ea8d5c7c06528a608f7ff3d333b3c7043902407d28522501e561d4b68bbaee
- p1t321/real_out_d11202.txt sha256 dee46db3a70d91d1d33f60ee01b56c43ec09f8194cb19aa88e47144576f2bb6d
- p3t321/push3_out321.txt sha256 767d2eb18380302b8e55b57abede86216bd3d728d2f5e642eeb3f615e5bbf5d7
- p3t321/lsr_after321.txt sha256 baa132a27d30450dd3582e61afd27aad1244779d3004436287f2ff39f9823c16
- p3t321/ff3_out321.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p3t321/fetch_out_m321.txt sha256 c771faa907ad8c4e8bfc6283c0bd640fe1372098502806538d046b30cfac7942
- p3t321/check_out_m321.txt sha256 a4244a9a683d74b5c4c5b2dcd719599d89a43745ed37524370b0c2e5620373aa
- p3t321/pins_out_d11220.txt sha256 947e3b0b6cb9c5656b4c29db5fdaf5b09ce42d878a36c3e8b95d23f8472a8038
