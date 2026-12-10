TASK-281 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-11). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10058, after the decisions D-10048 to D-10057; not the owner's acceptance and not a governor result. Bound to the head 02c0a203b0a45df94d9159f476086b89e7911aad of the branch task/TASK-281 (one task commit, tree 48e7bc44a49518369f75ba9384df082ecea13a05, diff sha256 c159a54078ec28323508e3b051508c36e35780106694c74ddea6bf80b3c85c35) and to the contract docs/tasks/TASK-281.yaml (sha256 419bf9fc0738bd47cae63155e06b3c285c442ad26cf6ee3d1a13128fe39a9865, on main at da8b8dec8d6a4126b9c589965410e6732ea3364d, base 5b4cdcbdfd837fc4de649ab519cc12daede90f1c). Risk high, autonomy L1, owner_kept_act true (fail closed, docs/tasks/TASK-281.yaml :9; the decision agent accepts, :10). No human reviewed this change. The high profile: an other-model review and a separate decision-agent review, both read-only, written alone and without sight of each other, and bound to the evaluated commit (section "The reviews"); the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-281 trailer, THREE MODIFIED files, docstring text only: src/aieos_bootstrap/autonomy.py (numstat +8 -4: the last four lines of Reading R1 in the module docstring replaced by eight), src/aieos_bootstrap/__init__.py (numstat +1 -1: the line on autonomy in the package docstring) and tests/property/test_autonomy_properties.py (numstat +2 -2: the docstrings of pick and of test_c13_changes_nothing). No statement, constant, name, test or assertion changes, and no file is added. This is the fourth clean-up task after the count of batches 15 to 19 and the third accepted task of batch 21. The contract was pushed in push 1 together with the records of TASK-280 (D-10056).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t281k/t281.diff and of the tip files in the clone t281c/c)
- AC1: met. The tip autonomy.py :44-51 reads as t281.diff :26-33: C13 is no condition because the owner decided on 2026-12-08 to drop it, for the self-build and for the product (DM row A99, decision-matrix.md :160), and no reason of the function depends on it (only P-CRED is read from status, :127-128, and no code line of :54-131 names C13); the texts that first stated it (INV-011 revision 5, assurance-model.md section 6 revision 6 and governor-spec.md revision 7, the Genesis amendment version 6) were ratified on 2026-12-08 (DM row A102, :163); specification 4 section 9 revision 6 (DM row F144, :407) makes C13 no condition and puts the high and critical classes within the L2 bound by default; the P-CRED condition holds for every caller (:103-107 are unconditional and allowed is not reasons, :131). "only the owner may loosen it" is whole at :51, line 1 is unchanged (the diff has no hunk at line 1), and a search of the three tip files for "drafts when this reading was written", "removed it from L2" and "any value" finds nothing. On the word "it" in "the texts that first stated it", see limit (e) and W-note (i).
- AC2: met. The tip property module :25 reads "else one of the given values" for pick, which draws rng.choice(values) (:26), and :84 reads "by one of the values of STATUS" for test_c13_changes_nothing, which draws rng.choice(STATUS) (:89; STATUS at :20); "any value" is gone from the file.
- AC3: met. The tip __init__.py :86 reads "its one caller is governor.py (TASK-190)" in place of "it has no caller" (t281.diff :9-10); in src, governor.py :35 holds the one import of autonomy and :702 the one call of auto_accept_allowed, and no other module of src imports or calls it, which is AC3's own ground. The test modules also call the function; see limit (h) and W-note (i).
- AC4: met. The docstring-blind AST check prints SAME for each of the three files, the base against the tip, and DIFF for the control pair (t281d/ast_281.txt :1-4); the script removes only a str docstring that is the first statement of the module, a class or a function (t281d/ast_nodoc.py :7-16). Every changed line of the diff lies inside a docstring (t281.diff :9-10, :22-33, :45-46, :54-55); no def line is in the diff, no test is added, removed or renamed, and tests/unit/test_autonomy.py is not in the diff. The unit module of autonomy passes in the trial and in the base run ("ran 25 failures 0 errors 0", t281d/trial_unit.txt :56 and t281d/base_unit.txt :56), its twelve pinned phrases included (review t, finding 7; review g, F7); the property module passes ("ran 5 failures 0 errors 0", t281d/trial_prop.txt :16 and t281d/base_prop.txt :16). On the word "unchanged" in AC4, see W-note (ii); on the limits of the AST evidence, see limit (d).
- AC5: met. The whole suite passes with 4256 tests in 132 modules, 287 in 50 and 246 in 52, no module failing (t281d/trial_full.txt :2-4); the counts equal those of TASK-280.
- AC6: met. The diff has three file headers only; the numstat counted from the hunk bodies is __init__.py +1 -1, autonomy.py +8 -4 and the property module +2 -2 (14 changed lines outside tests); "G0 scope: task TASK-281, commits 1, paths 3, failures 0" (t281k/check_out_t281.txt :24); review t's search found no line over 120 characters in the three tip files (finding 10); the blobs, their sizes and the tree rest on checks by command in the commit script and the route, and are worker-supplied.
- AC7: met. Both runs of the branch are success; Ran 4256, 287 and 246 tests; "GOV-003 evaluator change: yes (3 of 3 changed paths)" with three path lines; "OPS-002 paths: 0 of 3 changed paths are owner-kept"; deterministic_rule (files 346, changed paths 3, findings 0) and OPS-003 (files 346, findings 0) find nothing; five "No issues identified."; the conformance base run passes; "GOV-003 base tests: 4789 run, 0 failed" with no failing name (4789 = 4256 + 287 + 246, no test added); the comparison with the shape file made before the push printed "mismatches: 0". The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC8: met. The brief of the other-model review asks every question of AC8 (t281k/review_brief_t281.txt :14-18): each new sentence against the code and the cited texts, the P-CRED sentence, the line that names governor.py as the one caller, the AST evidence and the pinned phrases; both reviews are bound to the tip and were made before any fast-forward of main, which was then the contract commit; review t is other-model and review g is same-lineage (section "The reviews").
- AC9: met by this record: DEF-0197 is closed as done (section "Closing"), and the limits and the numbers of point (6) (d) are stated below.

## Departures
None. W-note (i): AC1 and AC3 prescribe the very sentences on which limits (e) and (h) rest ("The texts that first stated it" and "its one caller is governor.py (TASK-190)"); both are true on their natural reading (D-10058), so they are limits, not departures. W-note (ii): AC4's words "the unchanged unit and property test modules" mean the base property module, since the property module is changed by this task (review t, finding 12); this is AC4's own wording, as W5 was at the acceptance of TASK-279 (D-10028), and it is not a departure.

## The reviews
Two read-only reviews of the tip 02c0a203b0a45df94d9159f476086b89e7911aad, each in its own instance and without sight of the other; each prompt is the text of a brief file passed as the Read tool shows it (the line-number prefixes removed; the pasted bytes were not machine-compared with the file); each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- Review t, the other-model review: claude-haiku-5-5, agent a218f5fdadebc2e04; brief t281k/review_brief_t281.txt 50aac334551a9b7c05449a39daaf4af9d29adcf9e0b776d88f7fe17c19208956; record t281k/review_out_raw_t281_t.txt (7936 bytes, sha256 4b7a4b34ea2a44d90edbfb344c0173066543f4a3ad98385780f4bd1c476db9f6).
- Review g, the decision-agent review: claude-opus-5-5, agent aa96e8d01c0f7fa7c; brief t281k/review_g_brief_t281.txt 7762b1d0b0491b8d716de42feb50bd6b5c71108467769a571f03f20da0b743c5; record t281k/review_out_raw_t281_g.txt (9738 bytes, sha256 e8c76eb66e60fdeca00a98037e9a035f5f2e70b548d1151be34801351efc9d85).
Both found that every new sentence agrees with its cited source (review t, findings 1 and 2; review g, F1), that the P-CRED sentence is right (finding 1; F1), that the AST check removes only docstrings and prints SAME for the three files (finding 6; F6), that the twelve pinned phrases are kept (finding 7; F7), that the property docstrings match the values drawn (finding 8; F8), the scope and the numstat as AC6 says (findings 6 and 10; F8), and no string constant that the OPS-003 step refuses (finding 9; F9). Both found that "the texts that first stated it" can be read two ways (finding 3; F2): limit (e); that "its one caller" holds for src only (finding 5; F5): limit (h); that the control pair of the AST check is coarse (finding 6; F6): limit (d); and that the cited master-plan item still names C13 (finding 11 (i); F3): limit (i). Review t alone found the "(proposed)" marker of specification 4 :94 (finding 4), the stale title of DEF-0132 (finding 11 (ii)), the stale clause on DEF-0196 in two DM rows (finding 11 (iii)), the word "unchanged" in AC4 (finding 12) and the evidence points of findings 12 and 13; review g alone found that the named revisions are superseded (F4) and that the AST and trial runs compared files, not the commit's blobs (F6). No finding is rejected; none makes an AC fail, and none could make a check or the governor give a wrong result, so each is a limit or a W-note and no item is opened (D-10058). Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (review t); review g is the decision agent's own lineage: it is not an independent review and not a human review. Both are advisory (A31).

## Limits, each "Blocks v0.1: no"
Each of (a) to (n) is "Blocks v0.1: no", with its reason on its own line below. Not fixable in the task, in every case: the bytes are pinned by AC6 in a contract that is public on main, and docs/** is forbidden to the task (docs/tasks/TASK-281.yaml :62).
- The contract's limits (AC9 of docs/tasks/TASK-281.yaml :124-130), copied by script: (a) line 1 of autonomy.py still cites specification 4 section 9 without its revision; Reading R1 gives it; (b) DEF-0165 and DEF-0132 stay open, as the TOUCH LIST says; (c) the trial ran on Windows with Python 3.14 and the CI on ubuntu-24.04; (d) the change is text only: the AST check shows no change of code, and it does not judge whether the words are right, which is the reviews' part.
- (a), (b) and (c) are accepted as written; (d) is accepted with the additions below; (e) to (n) are added at the acceptance (D-10058).
- (a) as copied above. Blocks v0.1: no: Reading R1 gives the revision, and the line changes nothing the function does.
- (b) as copied above. Blocks v0.1: no: this limit only records that the two items stay open; each keeps its own Blocks v0.1 field, and this task changes neither item's points (section "Touched items not done").
- (c) as copied above. Blocks v0.1: no: the CI ran the whole suite on ubuntu-24.04 and every test passed (AC7).
- (d) as copied above. Added: the AST check removes only a str docstring that is the first statement of a body and does not compare comments or line numbers; the control pair compares two different files (autonomy.py against __init__.py), so it shows only that DIFF can be printed, not that a one-token change is caught; the AST and trial runs compared working files (the main working tree and the scratch clone), not the commit's blobs, and the link to the commit rests on the pins of AC6 and the tree check by command (review t, finding 6; review g, F6). Blocks v0.1: no: every changed line of the diff lies inside a docstring by reading, and the CI ran the whole suite on the commit (AC7).
- (e) "The texts that first stated it" (autonomy.py :45) means the texts that first stated that C13 is no condition; a reading with "it" as C13 itself is possible and then false (review t, finding 3; review g, F2); "first" holds among the Genesis-bound texts, since A99 and the docstring of TASK-256 said it earlier the same day; "INV-011 revision 5" stands for the constitution, revision 5. Blocks v0.1: no: the sentence is AC1's own prescribed wording, true on its natural reading, and it changes nothing the function does.
- (f) the revisions named in Reading R1 are those A102 ratified; the constitution (revision 6) and the assurance model (revisions 7 and 8) have since superseded them, so the sentence is historical (review g, F4). Blocks v0.1: no: the sentence is true as history, and no check reads it.
- (g) specification 4 :94 still carries the marker "(proposed)", and the header of that specification still calls it a draft; DM row F144 records the delegated decision on its revision 6 (review t, finding 4). Blocks v0.1: no: the citation of F144 covers it, and no check reads the marker.
- (h) "its one caller is governor.py (TASK-190)" (__init__.py :86) is true of src; the unit and property test modules also call the function, and the line writes "governor.py" where the same docstring elsewhere writes the module name alone (review t, finding 5; review g, F5). Blocks v0.1: no: the line sits in the package docstring, which lists the modules of src, and test_no_caller_in_the_package scopes the claim the same way; AC3 prescribes the line.
- (i) the cited master-plan.md section 9 item 5 (:135) still lists "L2 while P-CRED or C13 is not PASS", stale since A99; specification 4 :94 already marks it for its own change; it is left to the next master-plan revision, as its own decision (review t, finding 11 (i); review g, F3). Blocks v0.1: no: it errs in the owner-keeping direction (fail closed), and the function does not read it.
- (j) the title and the file name of DEF-0132 still say that the auto-accept function has no caller, stale since TASK-190 (review t, finding 11 (ii)). Blocks v0.1: no: the item's Log records the wiring by TASK-190 (its Log line of 2026-12-02), and no check reads the title.
- (k) DM rows A102 and F143 say that the function refuses the high and critical classes "until DEF-0196 lands"; DEF-0196 was closed by TASK-257; the rows are dated records and are not rewritten (review t, finding 11 (iii)). Blocks v0.1: no: the new text does not repeat the refusal, and the code has no class refusal.
- (l) older property docstrings, outside DEF-0197's points: "with probability 0.7" in pick is the branch probability, and the first value's overall probability is 0.7 + 0.3/len(values); "replacing" in test_c13_changes_nothing also covers adding C13 when the generated status lacks it (review t, finding 8; review g, F8). Blocks v0.1: no: the docstrings describe test data, and the tests pass (AC4).
- (m) evidence: t281d/trial_full.txt holds group totals only, with no line per module, and the base unit run has the trial's configuration in another clone, not an independent one (review t, findings 12 and 13). Blocks v0.1: no: the CI ran the whole suite with the same counts (AC7).
- (n) the reviews are other-model (review t) and same-lineage (review g) evidence, not proof; the bytes of the tip files are worker-supplied. Blocks v0.1: no: the decision agent traced the load-bearing points itself at the acceptance (D-10058), and the change is docstring text only.

## Notes
- N1: routing notes, each ruled in the decision named: the decision's own wrong expected figures, with the generated files right in every case, at D-10052 (three figures of D-10051), D-10053 (the line count of the task diff, 58) and D-10055 (two figures of D-10054); and text-before-call refusals of the command guard, each sent again alone with no effect. No CI read of TASK-281 needed the lag re-view.
- N2: the two Log lines of DEF-0165 and DEF-0132 are the status lines that the contract's touch list asks for (docs/tasks/TASK-281.yaml :7); they record no finding and are not entries under point (6) (a) (D-10058).

## Numbers (point (6) (d))
- Items opened 0; closed as done 1 (DEF-0197); dropped 0.
- Open (status open, resumed or waiting-owner) 71 after the records commit: the command `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`, run on the working tree at the landed tip, gave 72 (the list is saved in rec281l/open_items_281.txt; DEF-0197 was then open); this commit closes DEF-0197 and opens no item, so the number becomes 71, and the same command is run again after this commit as a check of the records decision.
- Open with "Blocks v0.1: yes" 12 (DEF-0030, DEF-0058, DEF-0095, DEF-0101, DEF-0105, DEF-0117, DEF-0132, DEF-0137, DEF-0149, DEF-0152, DEF-0156 and DEF-0194), by the same command piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes' | wc -l` (rec281l/blocks_yes_281.txt); DEF-0197 is "Blocks v0.1: no", so the number stays 12 after this commit.
- Entries added under point (6) (a) to existing items by this task: 0. The Log line that closes DEF-0197 records a closing, and the Log lines of DEF-0165 and DEF-0132 are touch-list status lines (N2); none is such an entry.
- Accepted limits of this acceptance 14 ((a) to (n)); batch 21's running total of limits 31 (7 at TASK-279, 10 at TASK-280 and 14 here).

## Closing
DEF-0197 is closed as done: every AC of TASK-281 passes; points 1 to 5 of :12-16 and the Log lines :31-32 are served (point 1's line 1 is limit (a), named by the contract). It counts toward batch 13's rise (revision 19's order): 2 -> 1. The running totals owed: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 1, batch 14 4, batches 15 to 19 20 (4, 5, 5, 5, 1): 38 in all. Batch 21: in progress, 3 of 5 accepted tasks (TASK-279, TASK-280, TASK-281), counted entries 1; not ended, so no count script run is owed.

## Touched items not done
- DEF-0165: it stays open, for the reason given at docs/tasks/TASK-281.yaml :7: its part A needs a change of a phrase that tests/unit/test_autonomy.py pins and of docs/specs/conformance-files.md, and its part B is the owner's.
- DEF-0132: it stays open, for the reason given at docs/tasks/TASK-281.yaml :7: its step 3 (the policy chain) is not built.
- DEF-0030: untouched; it names autonomy.py only in a Log line about the acceptance of TASK-036, and its points (the event-log writer and the workflow) are not touched (docs/tasks/TASK-281.yaml :7); no Log line.

## The touched items
- DEF-0197 (docs/Deferred/DEF-0197-the-wording-of-the-autonomy-docstring-and-the-stale-no-caller-line-in-init.md): closed as done; the records commit sets its Status to closed (done) and appends one dated Log line that cites the task commit, D-10058 and this record. Blocks v0.1: no.
- DEF-0165 (docs/Deferred/DEF-0165-the-wording-points-left-after-task-191-conformance-files-notes-the-autonomy-docstring-and-the-governor-spec-prose.md): stays open; the records commit appends one dated Log line, "stays open", with the contract's reason. Blocks v0.1: no.
- DEF-0132 (docs/Deferred/DEF-0132-autonomy-l2-as-a-product-feature-the-auto-accept-function-has-no-caller.md): stays open; the records commit appends one dated Log line, "stays open", with the contract's reason. Blocks v0.1: yes (unchanged).

## The CI of the task branch (the run list t281k/at_t281_branch/runs.json and check_out_t281.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48633910847,"event":"push","headBranch":"task/TASK-281","headSha":"02c0a203b0a45df94d9159f476086b89e7911aad","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48633910837,"event":"push","headBranch":"task/TASK-281","headSha":"02c0a203b0a45df94d9159f476086b89e7911aad","status":"completed","workflowName":"aieos-checks"}]
ids: tip 02c0a203b0a45df94d9159f476086b89e7911aad contract commit da8b8dec8d6a4126b9c589965410e6732ea3364d contract base 5b4cdcbdfd837fc4de649ab519cc12daede90f1c contract sha256 419bf9fc0738bd47cae63155e06b3c285c442ad26cf6ee3d1a13128fe39a9865 log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t281k/at_t281_branch/log_48633910837.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"02c0a203b0a45df94d9159f476086b89e7911aad"
count 1 (want 1): "headBranch":"task/TASK-281"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-281 contract commit da8b8dec8d6a4126b9c589965410e6732ea3364d base 5b4cdcbdfd837fc4de649ab519cc12daede90f1c
count 1 (want 1): G0 contract sha256 419bf9fc0738bd47cae63155e06b3c285c442ad26cf6ee3d1a13128fe39a9865
count 1 (want 1): 02c0a203b0a4 M	src/aieos_bootstrap/__init__.py
count 1 (want 1): 02c0a203b0a4 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): 02c0a203b0a4 M	tests/property/test_autonomy_properties.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-281, commits 1, paths 3, failures 0
count 1 (want 1): deterministic_rule: files 346, changed paths 3, findings 0
count 1 (want 1): OPS-003: files 346, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4789 run, 0 failed, tests from 5b4cdcbdfd837fc4de649ab519cc12daede90f1c, src from 02c0a203b0a45df94d9159f476086b89e7911aad
lines starting FAIL: or ERROR: 0 (want 0)
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4256 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 246 tests
raw aieos-checks log lines containing "No issues identified.": 5 (want 5)
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```

## The CI of main after the landing (the run list rec281l/at_main281/runs.json and check_out_main281.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48639612083,"event":"push","headBranch":"main","headSha":"02c0a203b0a45df94d9159f476086b89e7911aad","status":"completed","workflowName":"aieos-native"},{"attempt":1,"conclusion":"success","databaseId":48639612080,"event":"push","headBranch":"main","headSha":"02c0a203b0a45df94d9159f476086b89e7911aad","status":"completed","workflowName":"aieos-checks"}]
tip 02c0a203b0a45df94d9159f476086b89e7911aad prefix 02c0a203b0a4
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"02c0a203b0a45df94d9159f476086b89e7911aad"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 02c0a203b0a4 M	src/aieos_bootstrap/__init__.py
count 1 (want 1): 02c0a203b0a4 M	src/aieos_bootstrap/autonomy.py
count 1 (want 1): 02c0a203b0a4 M	tests/property/test_autonomy_properties.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (3 of 3 changed paths)
count 3 (want 3): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 3 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): replay: running the entry with 1 accepted engine pin(s); python 3.12
count 1 (want 1): replay: governor pin given: yes
count 1 (want 1): replay: event logs 1, decision records: 21, replayed and passed: 19, failed: 0, not replayed (violation path): 2
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 1 (want 1): G0 scope: no task
count 1 (want 1): GOV-003 base tests: no task
count 1 (want 1): G1 build: no task
count 1 (want 1): unit_test: no task
count 1 (want 1): integration_test: no task
count 1 (want 1): property_test: no task
count 1 (want 1): deterministic_rule: no task
count 1 (want 1): OPS-003: no task
count 1 (want 1): static_security_analysis: no task
count 1 (want 1): lint: no task
count 1 (want 1): conformance base run: outcome pass, record conformance-run-
count 1 (want 1): conformance candidate run: a push to main; no candidate run
count 0 (want 0): Ran 
count 0 (want 0): G0 FAIL
count 0 (want 0): FAIL
count 1 (want 1):      28 "conclusion":"success"
count 1 (want 1):      19 "conclusion":"success"
group-Run pairs (conclusions group-Run): 19 16|28 26| (want 19 16|28 26|)
pairs as wanted
PASS: 4 (want 4)
ok: 4 (want 4)
mismatches: 0
```
