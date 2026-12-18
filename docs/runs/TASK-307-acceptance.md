TASK-307 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), D-10850 (a fresh decider instance, definition revision 16), after the planning D-10838, the contract D-10839 and D-10840 (with the stop D-10841), push 1 D-10842, the code preparation D-10843 (with the stop D-10844), the code commit D-10845 (with the stop D-10846), the push-2 kit D-10847 (with the stop D-10848), push 2 D-10849; landed by D-10851, read back by D-10852; records D-10852 and D-10853; not the owner's acceptance and not a governor result. Bound to the code commit deb0f77e960793118dc4a5694bb9ffa759fcddaf of the branch task/TASK-307, on the contract commit 8cc3d37e7aacb546ce91fbcb8486822613890565, and to the contract docs/tasks/TASK-307.yaml (base 34adb4de992d5ba9df12c2044bb770471fdaaf84). Risk high; owner_kept_act false (OPS-002 reads 0 of 2 owner-kept paths); the decision agent accepts under A41 and A51. No human reviewed this change. The high profile (AC6): an other-model review and a separate decision-agent review of the pushed tip, read-only and bound to it before any fast-forward of main; the standing is advisory (A31). Accepted as built; DEF-0226 is closed as done; the points that remain are in the new item DEF-0242.

## The change
The third clean-up task of revision 21's planned items and the second of batch 23 (TASK-307.yaml :2; D-10838, D-10839), and the fifth and last accepted task of batch 25 (D-10838 (2)), on src/aieos_bootstrap/task_contract.py and tests/unit/test_task_contract.py, one commit with the trailer AIEOS-Task: TASK-307. parse_contract now reads the budgets of a contract's autonomy section in its two committed forms (an indented "  budgets: {...}" line, and the one-line "autonomy: {max_level: <v>, budgets: {...}}") and refuses, under reason "parse", a budgets line out of form, a repeated budget name, a name other than tokens, wall_time, retries and human_attention, and a limit that the Resume Check cannot read, with the findings "parse: budgets line out of form", "parse: repeated budget name", "parse: budget name out of form" and "parse: budget limit out of form". The reading is mirrored from resume_check.py in eight constants and two functions (_limit_ok and _budgets), held equal to it by a unit test; the module docstring states the flow, the reason table and the limits. Size: src +52 -3 (55 changed lines outside tests, at most 60), tests +67 -1.

## The acceptance criteria
- AC1: met, with points stated. Both forms are read, in the order the contract states. The only new code paths fire on a top-level autonomy line that names "budgets" or on an autonomy-section line that begins "budgets:". Over-refusal that the contract did not name: valid flow forms and autonomy lines naming "budgets" in a comment or another key are refused (DEF-0242 (i)); it fails closed, and no committed contract is affected. The 288 contracts in docs/tasks (287 at the planning, plus TASK-307 itself) read identically under the base module and the new one (t307/contracts_base.txt and contracts_new.txt, equal, CR1c CMP 0). AC1 and BASE TESTS hold for every docs/tasks/*.yaml at the base but TASK-297.yaml, void since D-10627/D-10628 (DEF-0213), which the base module and the new one refuse alike with "parse: base_commit out of form" (CR1c, CMP 0); 287 of 288 read in both (D-10844 (C-h)).
- AC2: met, under the reading of D-10843 (c): "the new tests fail on the base" means the refusal tests, the shapes test and the mirror test (18 failures and 1 error on the base, t307/base_new_tests.txt); test_budgets_that_read passes on the base by design, as it guards behaviour that does not change. The four new tests pass on the new module (t307/new_tests.txt, Ran 4, OK). Mutants m01 to m04 each killed (t307/mut_1.txt; the output shows the return code only, and each mutant names one test: t307/mut.py, t307/run_names.py). Departure (D-10843 (e)): the equality table has no int forms, because the mirror reads text only. The existing tests, the imports test included, are unchanged.
- AC3: met. No added line longer than 120 characters or holding a CR, a tab or a non-ASCII character; no string constant exactly valid, accepted or approved; no assigned name in task_contract.py holding token, pass, secret or pwd; only the two write_set paths change; numstat 52/3 and 67/1; OPS-003 and deterministic_rule report 0 findings.
- AC4: met by the worker's run in a clone at the contract commit with the two files (t307/suite_a_out.txt: unit 4494, integration 302, property 249, no module failing); CI of the task branch reproduces the counts.
- AC5: met. CI of task/TASK-307 at the tip: aieos-checks 50230574301 and aieos-native 50230574322, success; rule steps 0 findings; OPS-002 0 of 2; INV-010 prints 21 decision records, 19 replayed and passed, 0 failed, 2 not replayed; GOV-003 base tests 5041 run, 0 failed; "mismatches: 0" (p2t307/check_out_t307.txt; the base tests line: p2t307/fetch_out_t307_1.txt).
- AC6: met. R1, an aieos-reviewer on Haiku 5.5 (agent a0bca049a188b15c8), and R2, a fresh decision-agent instance on Opus 5.5 (agent af45f063e1504afe8); R1's record begins "EVALUATED" with the tip; R2's first line has a typing slip (deeb0f77...) that R2 corrected itself on its line 6, ruled at D-10850 and checked by machine (K-e). Neither found wrong code for any committed contract. Both reviewers were launched in the background, a departure that D-10849 asks to name (as at D-10818 (2)), ruled D-10850 slip (d).
- AC7: met by these records (the touch list, B5b and point (6) (e) below).

## Limits (accepted; each 'Blocks v0.1: no')
(1) The reading is mirrored from resume_check.py, not shared, because the module's imports are fixed by TASK-071 AC5; one unit test holds the constants and 17 sample texts equal. Blocks v0.1: no, the two readings agree on every text in the table and on all committed contracts; not fixed here because an import would change the pinned import list.
(2) The reading is of plain text, so a value that a YAML loader types otherwise (retries 03, a bare number for wall_time) is refused here and accepted by the Resume Check. Blocks v0.1: no, it fails closed in that direction only; not fixed here because the module has no loader.
(3) A contract with no autonomy section, no budgets, or budgets in a form that the line reader does not see (a quoted key, "budgets :", a complex key, a merge key) is read here and refused later by the Resume Check (DEF-0242 (iii); stated wider than the contract, D-10850). Blocks v0.1: no, it is the original gap of DEF-0226 for unusual forms only and no worse than the base; not fixed here because it needs a real reader of the section.
(4) The governor's reader of retries (src/aieos_bootstrap/eval_inputs.py) stays a third reading (DEF-0100, DEF-0225). Blocks v0.1: no; outside the write set.
(5) The CI's G0 copies of parse_contract in .github/workflows/aieos-checks.yml are not changed; G0 is the wider reader. Blocks v0.1: no; a workflow change is its own decision under DM A66.
(6) DEF-0227's native shadow of the Resume Check keeps the old reading. Blocks v0.1: no; native/** is outside the task.

## The reviews and their points (D-10850; no push 2b)
Both reviews found that no committed contract is refused that the base read, and that the tests fail on the base for the stated reasons. Points left, none a way to pass what should fail, are in DEF-0242: (i) over-refusal of valid flow forms and of autonomy lines that name budgets; (ii) upper-case or spaced names and units get the shape label; (iii) budgets the line reader cannot see still read here; (iv) budgets_seen is set only by the indented form; (v) docstring wording; (vi) test and mutant strength. Recorded only, no action: the clone's blobs not hashed against the commit (bound by D-10845 K6, K11 and P4, and the CI reruns the suite on the commit); the 288 versus 287 count and TASK-297 (the sentence of AC1); the AC2 wording (the reading above); which test killed each mutant (run_names.py runs only the named tests).

## Touch list and B5b
- DEF-0226 (the task's item): closed as done.
- DEF-0242 (new): opened at the next free number found by script (t307/rec/next_def307.txt); the rule 19 B5c search before it is t307/rec/b5c_t307.txt, pinned below, ruled in DEF-0242.
- DEF-0152: still open; a Log line records that parse_contract also reads and refuses autonomy budgets and that the observation of :31 stands; Resume-when (the contract of BT3) is not met.
- DEF-0091, DEF-0097 and DEF-0193: done already; no change.
- B5b: DEF-0100, DEF-0142, DEF-0225 and DEF-0227 are open and their Resume-when are not met (resume_check and the native shadow are unchanged).
- Point (6) (e): the open items marked 'Blocks v0.1: yes' whose 'Scheduled in' reads none or not scheduled are a standing departure from (e), carried to the next planning decision; DEF-0194 is the only one of the thirteen (the hand check's whole output: t307/rec/hand_e307.txt, pinned below).

## Numbers
- Items opened 1 (DEF-0242); closed as done 1 (DEF-0226); dropped 0; accepted limits 6.
- Open 83 before the records commit and 83 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records chain).
- Owed cleanup (revisions 19 and 21; the values before are those of docs/runs/TASK-306-acceptance.md :36, the change is D-10850 C3): first batch 11; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 4; batch 23 4 -> 3 (DEF-0226); batch 24 7; owed in all 50 -> 49. TASK-307 is the fifth accepted task of batch 25 and its acceptance ends batch 25; the end count is a later section appended by its own commit (the form of docs/runs/TASK-302-acceptance.md :89), and this record states no count of batch 25.

## Departures
Stops and slips of this task, each ruled where it arose: the owner's command guard refused the form "python -I -B" in the decider's release at D-10840, ruled D-10841 (the decider's fault); the decider expected 288 contracts to read on the base, while TASK-297.yaml was already refused, ruled D-10844; a wrong hunk list in the decider's gate, ruled D-10846; the owner's text guard refused a text line of the worker before an Edit at (ED3) of D-10843, the Edit then resent at once instead of going with the next request, ruled D-10845 (2) (a), and before a Write at (W4) of D-10847, ruled D-10848; R2's typing slip, the MAIN lines of D-10849 (10) waived (as at D-10818 and D-10832) and the items the push-2 read-back request did not carry, ruled D-10850 slips (a) to (e); shell reads used to prepare requests without a named release (D-10840 (r0), D-10842 (r2), D-10843 (a)); the second records request that asked the decider to author the texts (D-10852, as D-10834); two read-only shell calls before the drafts that D-10852 did not name (rule 14; ruled D-10853, nothing written). The :5 comment of each extractor names the file as its own twin (carried from D-10831, not repaired). The over-refusal of the diff is stated in AC1 and DEF-0242.

## The landing
D-10851 released push 3, a fast-forward of GitHub main from 8cc3d37e7aacb546ce91fbcb8486822613890565 to deb0f77e960793118dc4a5694bb9ffa759fcddaf with no force, and the local main followed by fast-forward. CI of main at deb0f77e: aieos-checks 50233405534 and aieos-native 50233405522, success; "mismatches: 0" (p2t307/check_out_m307.txt). On main the task-gated steps report "no task", so the test counts are the branch run's. D-10852 read the landing back as clean.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t307/range307.diff sha256 c235a9038b7a04f40b4dd2c28c31ee193a4e2c7ab8389719660c0acdd4a09008
- t307/mut.py sha256 ecac2cad09fe5e3b93d779d61ddc4b601acb3e940fa442b211e3de8e522b768c
- t307/mut_1.txt sha256 f65b46b06777d46b029d930128fa5d924084a3fa21ad0c266f346794cc8d10bc
- t307/run_names.py sha256 ae31c0ccffa92349276242739b516e1320039fd1c8d1056205c877af8dcbd4d0
- t307/suite_a_out.txt sha256 d4f3afcadb67e74fb692efbaadc69f0cff3cadff1c35a10bce67769bb638a14b
- t307/contracts_base.txt sha256 efaf3996e82d781c64bd729d87ed1daf93163ad3263a46f1fd799f8230b5c060
- t307/contracts_new.txt sha256 efaf3996e82d781c64bd729d87ed1daf93163ad3263a46f1fd799f8230b5c060
- t307/base_new_tests.txt sha256 779497e4724cf10a03a8413e0d2e736b20b68e94d593944a41f7140d92717ab8
- t307/new_tests.txt sha256 4a203f958ef9d765ff1f89816631e1bdf553b4acf1d56449f1d10ad92bb46ff3
- p2t307/push_out_t307.txt sha256 5fbce01dae130f09ff1c302758526d11c2f793a664f32fedb05b08194928fede
- p2t307/wait_out_t307.txt sha256 794d6814b9d6ea458e7e5651074d505f07c85e4384f60dd5ade9fbd7e035f956
- p2t307/fetch_out_t307_1.txt sha256 2fd7be528e8bd9733fca6fe020420528400422092665ea2590b7f8326e048434
- p2t307/check_out_t307.txt sha256 a438ed8083728d2e9981ecc512d54ae9a3362d693cc1012d60162ad36ee5b1d1
- p2t307/review_out_raw_t307_t.txt sha256 c3683dd464b0b8c39ad8b9f4b783b0a0416427e1cbae465b04f2235a355032d4
- p2t307/review_out_raw_t307_g.txt sha256 7c2bd0c972e44e4526ad524a9be20d621f72a5e289c2e61a3d870a138aeee088
- p2t307/lsr_before307.txt sha256 8669cb842ba6cde2565cedb3f8cdd3da6b9e4b2e73b6c232b30819e6705a5f2e
- p2t307/diffs_d10851.txt sha256 2517db8bca72992e5b299c4edacaefd7e4f99aef18333d0af8d002aacbf0677f
- p2t307/push3_out307.txt sha256 69d6e4642b20b929beaf73c206737890a23df51837ba97fe8bc06e18ab886805
- p2t307/lsr_after307.txt sha256 37370c8284b21ed7ef91d6dadd27a137193e9c938fcedba8844e36e17f9120f5
- p2t307/ff3_out307.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p2t307/wait_out_m307.txt sha256 3c54631888c95a78d82e05f598bc5620a08a652d78d9963c0194ab7143e97158
- p2t307/fetch_out_m307.txt sha256 8e3c2c980e62071a96401eb8f85a353de9ab975a0f4593fc6348de8c8a14c5cd
- p2t307/check_out_m307.txt sha256 194cbcc07facb59b47303fb3fb16fa4438b11c5d44a5b598bbd5e97bc83ed251
- t307/rec/b5c_t307.txt sha256 ce341e5f5b4845ccb1bb5fe2831549ce49e759b364a9cb0ae22e9810df250365
- t307/rec/hand_e307.txt sha256 427db3e4adc1237662f8412a8024c0241442446aca22a7ccabef79af5fe62ade

## The count of batch 25 (master plan section 6 point (6) (c), revision 21; decided by: decision agent (A41, A51), D-10854)
This section is appended by the commit after the records commit of this acceptance, before any push, as at TASK-302 (docs/runs/TASK-302-acceptance.md, from :88): the count script reads the records commit itself, so the end state of batch 25 could be counted only after that commit.
- The command, with its lasting path: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py < /dev/null`, run read-only on the repository after the records commit (D-10853 (C2)). The script's sha256 is stated in docs/runs/batches-15-to-19-count.md :25 and was checked against it before the run (D-10853 (C1)). No twin and no trial commit were used.
- The output for batch 25 is quoted at the end of this section: lines 179 to 200 of the run's output (the lines of batch 25 and the script's end line), unedited but for the removal of the CR bytes that a Windows run prints. Lines 1 to 178, for batches 15 to 24, are not repeated here (rule 18 B4).
- The counts: at the start of batch 25, 84 items open, resumed or waiting-owner (the end state of batch 24, the records commit of TASK-302; docs/runs/TASK-302-acceptance.md :92); at its end 96 by the script's raw reading (83 open + 13 entries + 0 dropped), a raw rise of 12; without entries, -1.
- Which entries count, and why (the rule of docs/runs/TASK-288-acceptance.md :224): an entry counts only if it is a finding or a limit added to an existing item, or if there is doubt; a closing, a task-acceptance progress line, a touch-list status line, a triage, planning or scheduling line, a point opened as its own item and a wording line count nothing; accepted limits are left out under revision 14. The thirteen listed entries, by the item's Log line:
  - DEF-0024 :41 (D-10827): a dated entry that adds a finding to the item (the owner's command guard refused a command because it read the word python after a semicolon inside a quoted string), as DEF-0024 :38 recorded an earlier false positive; COUNTS ONE.
  - DEF-0137 :51 (TASK-306): a dated entry that adds a finding to the item (the step comment at .github/workflows/aieos-checks.yml :905 and the line at :172 say that with no decision record the INV-010 step passes, which since TASK-306 is false when the engine gate or the historical gate fails); COUNTS ONE.
  - DEF-0121 :26 (D-10823): a planning line (no longer a planned clean-up item of revision 21; it closes, drops or moves nothing); counts nothing, as DEF-0035 :40 at batch 22 (docs/runs/TASK-288-acceptance.md :227).
  - DEF-0152 :59 (TASK-307) and DEF-0194 :30 (TASK-305): touch-list status lines (not done; status unchanged); they count nothing.
  - DEF-0232 :48 and DEF-0237 :38 (TASK-303): progress lines (partly done; the open points restated, with no new point); they count nothing.
  - DEF-0209 :30 (TASK-305), DEF-0222 :39 (TASK-303), DEF-0223 :28 (TASK-306), DEF-0226 :27 (TASK-307), DEF-0228 :35 (TASK-304) and DEF-0234 :33 (TASK-303): closings, whose remaining points are opened as their own items (DEF-0238 to DEF-0242); they count nothing.
  - Listed entries counted: 2 (DEF-0024 :41 and DEF-0137 :51).
- The entries the script does not list: the script compares the Log lines only of items that existed at the batch's start (records-route/count_batches.py :88-94). Read by hand (D-10854), the dated Log lines of the five items opened in batch 25, DEF-0238 to DEF-0242, are their opening lines and one more: DEF-0238 :55 (TASK-306), a touch-list status line (not done; none of its points taken), which counts nothing. Counted entries in all: 2.
- The rise of batch 25: open 83 + dropped 0 - start 84 + counted entries 2 = 1. Batch 25 has a rise of 1: under point (6) (c), which applies as before from batch 25 on (revision 21), the next task is a clean-up task that closes as done, with cited evidence, at least 1 item, before new feature work; the one deferral that point (6) (c) allows is not used (D-10854). Owed in all goes from 49 to 49 + 1 = 50 (section "Numbers" above); batch 25: 1. Revision 21 names no place for batch 25 in its order of rises; until a later decision or revision sets one, no product task is accepted (D-10854). This section closes, drops or moves no item.
- Accepted limits recorded in batch 25: 23 (TASK-303 5 and TASK-304 4, the contract's KNOWN LIMITS in their sections "Limits", which those acceptances' Numbers lines do not state, a departure from point (6) (d); TASK-305 5; TASK-306 3; TASK-307 6), left out of this count under revision 14 and listed at the M8 exit review.
- The output of the count script for batch 25 (lines 179 to 200, as above):
```
batch 25 (ended): tasks TASK-303 TASK-304 TASK-305 TASK-306 TASK-307
  start 81d4b394088b end 3105040b2eeb
  count at start 84; count at end 96 (open 83 + entries 13 + dropped 0); rise 12; rise without entries -1
    new: DEF-0238-wor (open)
    new: DEF-0239-tex (open)
    new: DEF-0240-tex (open)
    new: DEF-0241-tex (open)
    new: DEF-0242-tex (open)
    entry: DEF-0024-ci-: - 2026-12-18 (session a8e50aac; D-10827, decided by: decision agent (A41, A51), D-10827; recorded by
    entry: DEF-0121-the: - 2026-12-18 (session a8e50aac; D-10823, decided by: decision agent (A41, A51), D-10823; recorded by
    entry: DEF-0137-the: - 2026-12-18 (session a8e50aac; TASK-306 accepted, D-10832; decided by: decision agent (A41, A51), D
    entry: DEF-0152-the: - 2026-12-18 (session a8e50aac; TASK-307 accepted, D-10850; decided by: decision agent (A41, A51), D
    entry: DEF-0194-the: - 2026-12-18 (session a8e50aac; TASK-305 accepted, D-10819; decided by: decision agent (A41, A51), D
    entry: DEF-0209-the: - 2026-12-18 (session a8e50aac; TASK-305 accepted as built, D-10819; landed D-10820; decided by: dec
    entry: DEF-0222-the: - 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: dec
    entry: DEF-0223-a-f: - 2026-12-18 (session a8e50aac; TASK-306 accepted as built, D-10832; landed D-10833; decided by: dec
    entry: DEF-0226-the: - 2026-12-18 (session a8e50aac; TASK-307 accepted as built, D-10850; landed D-10851; decided by: dec
    entry: DEF-0228-the: - 2026-12-18 (session a8e50aac; TASK-304 accepted as built, D-10795; landed D-10796; decided by: dec
    entry: DEF-0232-the: - 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: dec
    entry: DEF-0234-doc: - 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: dec
    entry: DEF-0237-tes: - 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: dec
DONE count
```
