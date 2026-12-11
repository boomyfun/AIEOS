TASK-284 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; 2026-12-11). The two comparisons of the CI at the end of this record (the task branch and main after the landing) were inserted unedited, by command. Decided by: decision agent (A41, A51), the acceptance decision D-10139, after the decisions D-10115 to D-10138; not the owner's acceptance and not a governor result. Bound to the head 70b3ddc9b05025bc8ae3cebf978afd571c43004a of the branch task/TASK-284 (one task commit, tree 0331f8877a0740b5be541b5eb192eead90f6235f, diff sha256 ab72cf5201dcd817be1907f4a53cad14876afa453542bdf3cfabcbf91be99cff) and to the contract docs/tasks/TASK-284.yaml (sha256 3b9fe3ebb3a20bd7e4402eb988fea5693be1c3ab043c3b8669bac3b1400582ad, on main at a47d77e1771b7bf982af340e532fafa31a6a9b0e, base 5df62ced47d931a04a048857ac09d71bda6dbb40). Risk critical, autonomy L1, owner_kept_act false (docs/tasks/TASK-284.yaml :208, :210, :220; the decision agent accepts, :11). No human reviewed this change. The critical profile (AC14): an other-model review, a decision-agent review and a second decision-agent review that stands for human_review and checks that the CI property_test covers the related invariants, all read-only, each written alone and without sight of the others, and bound to the evaluated commit before any fast-forward of main (section "The reviews"), with the CI's property_test; the standing is advisory (A31).

## The change
One task commit with one AIEOS-Task: TASK-284 trailer that changes the fifteen files of the write set and adds none (docs/tasks/TASK-284.yaml :31-47): the three source modules src/aieos_bootstrap/base_files.py, src/aieos_bootstrap/task_contract.py and src/aieos_bootstrap/claude_code_shell_allow.py, and twelve existing test modules. base_files reads each tree by cat-file -t, which must answer exactly "tree", and then by cat-file tree, and parses the raw bytes, a name decoded as UTF-8 with surrogateescape; it checks the path-name form only for the names that list_paths lists. task_contract and claude_code_shell_allow decode a tree's text with surrogateescape, so the refusal "tree: tree text not UTF-8" goes. src/aieos_bootstrap/__init__.py is not changed and no import line changes. This is revision 19's clean-up task after TASK-283 (DEF-0193, "Blocks v0.1: no"; D-10115, D-10116, D-10121) and the first accepted task of batch 22. The contract was pushed in push 1 together with the records of TASK-283 (D-10130).

## The acceptance criteria (the numbering is that of the contract; the lines are those of the diff t284k/t284.diff, of the CI check t284k/check_out_t284.txt and of the trial outputs in t284d; D-10139 REASONS 1 to 15)
- AC1: met, with limit (i). The code (t284.diff :89-91) asks cat-file -t, which must answer "tree" and a newline, and then cat-file tree; no cat-file -p of a tree remains, and every tree read goes through _listing. TASK284RawTrees.test_trees_are_read_by_type_then_raw fails under M2 (m2.txt :87) and in V0 (v0_bf.txt :117). test_fixed_forms_and_timeout passes on the base code and under M2, so it does not show "never by cat-file -p" (F2).
- AC2: met, with limit (k). test_listing_lines fails in V0 (v0_bf.txt :137) and test_the_mode_gives_the_kind in V0 (:294). The parse (t284.diff :102-119) equals scope_reconcile.py :232-250 but for "." and "..", which AC2 itself requires to give findings. The mapping of 160000 and 120000 to a kind is observed by no test (F5).
- AC3: met, with limit (h). test_sibling_names_out_of_form fails under M1 (m1.txt :87) and in V0 (:87, a TypeError). The contract's "now agree" is false for "." and ".." (t284.diff :110 against scope_reconcile.py :242), and the conformance test has no such case (F1); AC3's own text keeps "." and ".." as findings, so the code is what the contract asks. test_path_forms is unchanged.
- AC4: met, with limit (n). M3 fails test_links_submodules_and_names_below and test_list_paths_checks_every_name_it_lists (m3.txt :87, :100); the check is at t284.diff :127-128.
- AC5: met, with limit (n). The decode is at t284.diff :188. V0 of test_task_contract.py gives ran 30, failures 7, errors 0 (v0_tc.txt :197), on "tree text not UTF-8"; M4 gives the same figures (m4.txt :197). The sibling test compares (result, findings) only (F8).
- AC6: met. The decode is at t284.diff :153 and the docstring at :140-141. V0 of test_claude_code_shell_allow.py gives ran 19, failures 4, errors 0 (v0_sa.txt :128), and M5 the same (m5.txt :140). The docstring's citation of DEF-0092 R-4 for the hook's other copies holds (DEF-0092 :37; F11 rejected).
- AC7: met, with limit (r). The decision agent read t284m_after.txt :1-30: with core.quotePath at its default and false and each kind of name, read_file reads, list_paths refuses, the sought name is refused at the argument check, and readers 2 and 3 give what they give with no such name; all three reviewers checked the twelve cases line by line. This is scratch evidence that the worker ran, not a test that the CI runs.
- AC8: met, with limit (e). The stand-in changes are forms and call counts; their gaps (F15) are limit (e).
- AC9: met. The src hunks (t284.diff :1-191) change no import line; task_contract and claude_code_shell_allow change only their decode and their docstrings; the three tests named pass in the trial and in the CI suite.
- AC10: met, with limit (j). V0: test_base_files.py ran 42, failures 14, errors 4 (v0_bf.txt :307), test_task_contract.py 30, 7, 0 and test_claude_code_shell_allow.py 19, 4, 0; the mutants: M1 42, 1, 1; M2 42, 1, 0; M3 42, 2, 0; M4 30, 7, 0; M5 19, 4, 0; every name that AC10 lists is among the failures. V0 of base_files fails on the stand-in's refusal of cat-file -p, not on the old refusal of a sibling (F3), and M1 refused through the "twice" text (F4). The mutant sources were not saved.
- AC11: met. The whole suite passes with unit 4286 in 133 modules, integration 287 in 50 and property 248 in 53, no module failing (t284d/trial_full_284b.txt :2-4); the CI ran 4286, 287 and 248 (check_out_t284.txt :48-50).
- AC12: met. check_out_t284.txt :10-24 and t284k/push_out_t284.txt :2-16 show fifteen M paths, exactly the write set (docs/tasks/TASK-284.yaml :33-47); no path is under .github and __init__.py is not touched. One reviewer hand-counted the numstat of all fifteen files and another of six, all matching AC12; the line-length and carriage-return searches are the reviewers'. The blob sha256 values and the tree check are worker-supplied; the route checked the tree and the diff hash again at push time.
- AC13: met. Both workflows of the branch completed (check_out_t284.txt :2-9) and succeeded (:55-61); SEC 0 0 0 (:25-27); "GOV-003 evaluator change: yes (15 of 15 changed paths)" with fifteen path lines, 43 entries, and "OPS-002 paths: 0 of 15 changed paths are owner-kept" (:28-31); G0 scope 1, 15, 0, deterministic_rule files 349, changed paths 15, findings 0, and OPS-003 files 349, findings 0 (:36-38); the conformance base run passes, with no candidate run (:39-40); "GOV-003 base tests: 4816 run, 165 failed", the tests of the base commit against the src of the tip, with the same 165 FAIL and ERROR lines as the local run, all in the eleven changed test modules other than test_claude_code_shell_allow.py, as predicted (:41-43; t284k/base_tests_284_out.txt); Ran 4286, 287 and 248 (:44-50); five "No issues identified." (:51); replay 21, 19, 0, 2 (:52-54); the comparison with the shape file made before the push printed "mismatches: 0" over 61 lines, with no lag case. The CI of main after the landing is compared below; each comparison is led by the run list of its fetch, unedited.
- AC14: met. The brief of the other-model review quotes AC14 word for word (t284k/review_brief_t284.txt :13) and asks its questions Q1 to Q8; R1 is the other_model_review, R2 the decision_agent_review and R3 a second decision-agent review that stands for human_review and checks the CI property_test invariant by invariant; all three are bound to the tip through t284k/pins_ids_t284.txt and were made while main was the contract commit, before any fast-forward of main (section "The reviews").
- AC15: met by this record: DEF-0193 is closed as done, with evidence for all three readers (AC3 to AC7) and the wording of finding F18 (limit (d)); each other open item that the touch-list search matches has one line in section "Touched items not done", DEF-0152 staying open since parse_contract is not changed; the running totals and every number of point (6) (d) are stated, the open items with "Blocks v0.1: yes" counted by command; the contract's limits (a) to (g) are stated, with (a) corrected and (b) to (f) widened (section "Limits").

## Departures
None from the plan. Restated from the contract (docs/tasks/TASK-284.yaml :13; D-10121): the new real-git integration module of D-10116 was dropped, because the CI step deterministic_rule refuses tempfile, os.makedirs and open under tests/; its evidence is the measurement of AC7. The departures of the route are in section "Notes" (N1); none changed a committed byte.

## The reviews
Three read-only reviews of the tip 70b3ddc9b05025bc8ae3cebf978afd571c43004a, each in its own instance, each launched only after the one before had returned and written without sight of the others; each prompt is the text of a brief file; each brief is bound to the tip, the contract and the pins; each review's record is the transcript of the reviewer, the SubagentHandback call, input.message, extracted bytes unchanged by a create-only script; the model of each was read from the assistant messages only. The tokens are the sha256 of each file.
- R1, the other_model_review: claude-haiku-5-5, agent acb5fff8e0e9d1303; brief t284k/review_brief_t284.txt 3bf55ff8b8aec0b191d34798529f48289faa6e9fdd17ea845137dde8c2d3e264; record t284k/review_out_raw_t284_t.txt (17713 bytes, sha256 da4b6856abd636ae6fa9ee26eaa8eaeafe8c1fb78477fc4c85599e12a1ff77b4).
- R2, the decision_agent_review: claude-opus-5-5, agent a0eeda19ba13fb899; brief t284k/review_g_brief_t284.txt 0e73f8742a7e44d63eca2a82a4bc20fe313e18a8d10d17d4485d43fb40bee368; record t284k/review_out_raw_t284_g.txt (15405 bytes, sha256 4c9798c0a73bce3b51a660f5de8827d4b047ee109e3367b27bd275733e48fdf7).
- R3, the second decision-agent review, standing for human_review: claude-opus-5-5, agent a2ecf2f0edf138193; brief t284k/review_h_brief_t284.txt 7fe77201177043f61d90e200f21c4cf7118cb71f867254375650899f97cbfe21; record t284k/review_out_raw_t284_h.txt (12853 bytes, sha256 b06af6ce3398470eb0d7a991eb16e313f9193c69cf9aaea7fab4ddb95496dce0).
No review found a lost refusal that guards evidence or a sought path that reads a different blob after the change; the decision agent read t284.diff :102-128 for the second. The three do not contradict each other except on F11. R1 alone found F11 and parts of F8; R2 alone found F17 and the two points of R2 5e; R3 alone found F18 and the peeling point. No finding is a defect of the code against the contract. Under A97 (5) and A98 (1) the review by a model other than the main session's and the decision agent's is the independence that counts (R1); R2 and R3 are the decision agent's own lineage: they are not independent reviews and not human reviews, and R3 stands for human_review only in the form of the profile. All three are advisory (A31).

## The finding rulings (D-10139; R1 and R3 by finding number, R2 by section)
- F1 (R1 #1, R2 2b, R3 #8): true; limit (h), and limit (b) widened. It fails closed.
- F2 (R1 #3, R2 1a, R3 #2): true; limit (i), with the point that the -t answer check is driven on a sub tree only, never on the root (R1 #3, R3 #4).
- F3 and F4 (R2 1b and 1c, R3 #1 and #5, R1 #4): true; limit (j), with the points that M2 removed the answer check, not the call, and that M4 and M5 raise a decode error rather than restoring the base's refusal.
- F5 (R1 5e, R2 1d, R3 #3): true; limit (k).
- F6 (R2 1d, R3 #4): true; limit (l).
- F7 (R2 1e, R3 #7): true; limit (m).
- F8 (R1 #11, R2 1f, R3 #6): true; limit (n), with R2 1f.
- F9 (R2 5a, R3 #17): true; limit (a) corrected (test_base_files_repo.py :62-87; test_task_contract_repo.py :65-104 calls read_contract on the repository).
- F10 (R3 #11, R1 #6): true; limit (o): neither task_contract nor claude_code_shell_allow uses hashlib, sha1 or sha256.
- F11 (R1 #8): rejected. DEF-0092's R-4 was widened on 2026-10-23 to "claude_code_shell_allow's tree walk is a third hand-kept copy of task_contract's walk" (DEF-0092 :37), and the docstring (t284.diff :137-139) cites it for the hook's other copies; the citation holds.
- F12 (R2 5d, R3 #19): true; limit (f) widened.
- F13 (R1 #10, R2 7, R3 #24-25): true; limit (p).
- F14 (R1 #8, R2 4e, R3 #15, #22): true; limit (q).
- F15 (R1 #7, R2 4, R3 #13-16): true; limit (e) widened.
- F16 (R2 6, R3 #22): true; limit (r); its point that the measurement ran on the scratch commit, not the tip, is answered by the CI's base-tests step on the tip (AC13).
- F17 (R2 3e): true; limit (s).
- F18 (R3 #20): true; limit (d) and the closing wording of DEF-0193.
- R2 5e, ruled with the rest: gitread.py :10-11 names cat-file tree as scope_reconcile's form only (limit (c)); readers 2 and 3 do no type check of a tree id (limit (d)).
- Evidence-general points (the sha256 values, the model strings and the agent ids are worker-supplied; the reviews are evidence, not proof): limit (t).

## Limits, each "Blocks v0.1: no"
Each of (a) to (t) is "Blocks v0.1: no", with its reason on its own line below. The common reason: every one is a test-strength, wording or evidence-scope point; each named refusal fails closed (a sibling that still refuses refuses the read and never reads a wrong blob), and base_files still hash-checks every blob it returns. Not fixable in the task, in every case: the bytes are pinned by AC12 in a contract that is public on main.
- The contract's limits (AC15 of docs/tasks/TASK-284.yaml :193-200), copied by script: (a) no test that the CI runs reads real git trees for these three readers, and the real-git evidence is the measurement of AC7; (b) a path with a name outside the path-name form still cannot be read or listed by base_files, and list_paths refuses when such a name lies under its prefix; (c) specification 7 section 6 still names cat-file -p of each tree as the walk's form; (d) task_contract and claude_code_shell_allow still read the text of cat-file -p, so a name that git quotes is a line that never equals a sought one; (e) the stand-ins of the unit tests build raw trees from their own entries, not from git; (f) each distinct tree now costs two read calls; (g) the trial ran on Windows with Python 3.14.0 and the CI on ubuntu-24.04.
- Of the contract's limits, (g) is accepted as written; (a) is corrected and (b) to (f) are widened below; (h) to (t) are added at the acceptance (D-10139).
- (a) corrected (F9): the CI does read real git trees through base_files (test_base_files_repo.py :62-87) and through task_contract (test_task_contract_repo.py :65-104), but no CI test reads a real tree that holds a name outside the path-name form or a name that is not UTF-8, and no CI test reads claude_code_shell_allow on real git; for such names the real-git evidence is the measurement of AC7. Blocks v0.1: no: the common reason.
- (b) as copied above, widened (F1): beside a sought path, the names ".", "..", an empty name, a name with "/", a malformed entry or a name listed twice in a tree walked through still make read_file refuse. Blocks v0.1: no: the common reason.
- (c) as copied above, plus: gitread.py :10-11 names cat-file tree as scope_reconcile's form only (R2 5e). Blocks v0.1: no: the common reason.
- (d) as copied above, plus: readers 2 and 3 do no type check of a tree id (R2 5e); the title of DEF-0193, "Three readers still read a git tree as text", stays true of readers 2 and 3 after its closing; what is done is that a sibling name no longer makes them refuse (F18). Blocks v0.1: no: the common reason.
- (e) as copied above, widened (F15): GitStore answers "commit" to cat-file -t of a blob; no stand-in peels cat-file tree of a commit; the nine raw_tree helpers rebuild raw bytes from -p text, so they cannot hold raw non-ASCII, tab or newline names or SHA-256 ids, and they do not sort as git does; the Hostile stand-in answers cat-file tree of any known id; test_base_inputs' bound of 5 may hide one extra distinct read; test_cli_run's 27 does not catch a misplaced read. Blocks v0.1: no: the common reason.
- (f) as copied above, widened (F12): the cat-file -t output is not counted by _counted, and the worst-case wall time is two times MAX_TREES times TIMEOUT. Blocks v0.1: no: the common reason.
- (g) as copied above. Blocks v0.1: no: the common reason.
- (h) F1: the module docstring (t284.diff :27-29), the _listing docstring (:72-75), AC3's "now agree" and the conformance test's docstring overstate the agreement with scope_reconcile._listing: "." and ".." are refused by base_files and kept by scope_reconcile, and no test has such a case. Blocks v0.1: no: the common reason; base_files is the stricter.
- (i) F2: test_fixed_forms_and_timeout passes on the base code and under M2, so "never by cat-file -p" rests on test_trees_are_read_by_type_then_raw alone; the -t answer check is driven on a sub tree only, never on the root. Blocks v0.1: no: the common reason.
- (j) F3 and F4: V0 of test_base_files.py fails on the stand-in's refusal of cat-file -p, not on the old refusal of a sibling; M1 refused through the "twice" text; M2 removed the answer check, not the -t call; M4 and M5 raise a decode error rather than restoring the base's refusal; the mutant sources were not saved. Blocks v0.1: no: the common reason.
- (k) F5: a defect that maps mode 160000 or 120000 to another kind is observed by no test; the tests check only that something is refused. Blocks v0.1: no: the common reason.
- (l) F6: no test checks that a cached tree gets no second cat-file -t; the counts of the tests and of the property stand-in count cat-file tree only. Blocks v0.1: no: the common reason.
- (m) F7: test_conformance_on_hostile_listings was run neither on the base code nor under a mutant, and its "both" cases assert only that read_file gives findings. Blocks v0.1: no: the common reason.
- (n) F8 and R2 1f: the task_contract sibling test compares (result, findings) only, not the whole read; the claude_code_shell_allow test has no quote or backslash names; the "on the way" case of list_paths is at the root only, with no control character. Blocks v0.1: no: the common reason.
- (o) F10: task_contract and claude_code_shell_allow do not hash-check the blobs they read; the contract's "each blob hash-checked" (docs/tasks/TASK-284.yaml :10, :20-21) holds for base_files only. Blocks v0.1: no: the common reason; this task changes only how these two readers decode a tree's text.
- (p) F13: the property reference ref_listing copies the code's logic, the property tests are SHA-1 only, list_paths is called only with "", and a sibling out of form is not reached, so M1 passes every property test. Blocks v0.1: no: the common reason.
- (q) F14: no SHA-256 repository is read anywhere. Blocks v0.1: no: the common reason.
- (r) F16: list_paths beside its prefix, the policy tree of claude_code_shell_allow, SHA-256, a newline in a name, "." and "..", peeling and Linux are not measured, and the measurement ran on the scratch commit; the CI's base-tests step ran on the tip (AC13). Blocks v0.1: no: the common reason.
- (s) F17: list_paths' finding about a name out of the path-name form now carries the raw printable characters of the name, where with core.quotePath at its default it carried git's quoted form before. Blocks v0.1: no: the common reason.
- (t) evidence: the sha256 values, the tree, the model strings, the agent ids and that each reviewer worked alone are worker-supplied; the reviews are other-model (R1) and same-lineage (R2, R3) evidence, not proof. Blocks v0.1: no: the common reason; the CI ran the whole suite on the commit (AC13).

## Notes
- N1: routing notes, each ruled in the decision named, none changing a committed byte: in the trial, a miscount of the decision agent's own at D-10118 and a stop of its own cause at D-10120; refusals of the worker's calls by the command guard at D-10122, D-10123, D-10127, D-10129, D-10132 and D-10140, each the worker's slip and each ruled with the rest of its chain released again; a wrong gate figure of the decision agent's own ("4 lines") at D-10127, corrected at D-10128; the decision agent's "ten twins" miscount (nine) at D-10132; a command of the decision agent's own written as timeout 60 without its input redirect, refused and replaced at D-10133; text slips before calls accepted without a redo at D-10134 and D-10137; a wrong figure from a check run in a changed form at D-10138. No CI read of TASK-284 needed the lag re-view.
- N2: the comment on line 4 of the landing route script (rec284l/route_t284m.sh) still says "the two paths", an artefact of the sed that made it from the TASK-283 twin; it is a comment, changes no check, and was not hand-edited because the scripts are pinned (D-10140).
- N3: the twelve touched items other than DEF-0193 get one line each in this record and no Log line in their own files, as the contract's touch list asks (docs/tasks/TASK-284.yaml :8; D-10139).

## Touched items not done
Each item below stays open: TASK-284 changes only how base_files, task_contract and claude_code_shell_allow read a git tree, which the item does not carry (docs/tasks/TASK-284.yaml :8; D-10139); none is closed or scheduled by this task.
- DEF-0030 (the stale-evidence trigger): stays open, for the reason above.
- DEF-0065 (the adapter and replay limits): stays open, for the reason above.
- DEF-0077 (interpreter entries): stays open, for the reason above.
- DEF-0078 (the safe character set): stays open, for the reason above.
- DEF-0084 (the hook process drafts): stays open, for the reason above.
- DEF-0090 (reads lost under a lease): stays open, for the reason above.
- DEF-0092 (the findings and limits carried from TASK-072): stays open; its R-4 copy, claude_code_shell_allow's hand-kept copy of task_contract's tree walk, is kept in step by this task, not retired; native takeover (A11) retires it.
- DEF-0093 (the AIEOS base for specifications 5 and 7): stays open, for the reason above.
- DEF-0100 (the resume-check inputs): stays open, for the reason above.
- DEF-0105 (the zero-friction links): stays open, for the reason above.
- DEF-0142 (the work-order session): stays open, for the reason above.
- DEF-0152 (the caller of the gate maker): stays open, since parse_contract is not changed (the contract's own reason, AC15).

## The touched items
- DEF-0193 (docs/Deferred/DEF-0193-three-readers-still-read-a-git-tree-as-text.md): closed as done; the records commit replaces its Status line and appends one dated Log line, which says what is done for all three readers and that the title stays true of readers 2 and 3 (limit (d)).

## Numbers (point (6) (d))
- Items opened 0; closed as done 1 (DEF-0193); dropped 0.
- Open (status open, resumed or waiting-owner) 69 after the records commit: the command `grep -l -E -e '^- Status: (open|resumed|waiting-owner)' docs/Deferred/DEF-*.md | wc -l`, run on the working tree at the contract commit and again at the landed tip, gave 70 (the lists are saved in rec284l/open_items_284.txt and rec284l/open_items_284_tip.txt; DEF-0193 was then open); this commit closes DEF-0193 and opens no item, so the number becomes 69, and the same command is run again after this commit as a check of the records decision.
- Open with "Blocks v0.1: yes" 12 (DEF-0030, DEF-0058, DEF-0095, DEF-0101, DEF-0105, DEF-0117, DEF-0132, DEF-0137, DEF-0149, DEF-0152, DEF-0156 and DEF-0194), by the same command piped to `xargs grep -l -E -e '^- Blocks v0\.1: yes' | wc -l` (rec284l/blocks_yes_284_tip.txt); DEF-0193 is "Blocks v0.1: no", so the number stays 12 after this commit.
- Entries added under point (6) (a) to existing items by this task: 0. The Log line that closes DEF-0193 records a closing and is not such an entry; no item is opened for a finding, since each finding is an accepted limit and none is "Blocks v0.1: yes" (D-10139).
- Accepted limits of this acceptance 20 ((a) to (t)); batch 22's running total of limits 20.

## Closing
DEF-0193 is closed as done: none of the three readers refuses a read any more for the name of a sibling, with evidence for each (AC3 to AC7); readers 2 and 3 still read the text of cat-file -p, so the item's title stays true of them (limit (d)). It counts toward batch 14's rise (revision 19's order; batch 13's is reached): 4 -> 3. The running totals owed: first batch 11, second batch 0, older series of batches 5 to 9 2, batch 13 0, batch 14 3, batches 15 to 19 20 (4, 5, 5, 5, 1): 36 in all (from 37 at docs/runs/TASK-283-acceptance.md :100, re-checked at D-10142). Batch 22: in progress, 1 of 5 accepted tasks (TASK-284), counted entries 0, started with 70 items open; not ended, so no count script output is quoted; the lasting script is run after this commit and before any push, as a check of the records decision.

## The CI of the task branch (the run list t284k/at_t284_branch/runs.json and check_out_t284.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48741780193,"event":"push","headBranch":"task/TASK-284","headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48741779931,"event":"push","headBranch":"task/TASK-284","headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a","status":"completed","workflowName":"aieos-native"}]
ids: tip 70b3ddc9b05025bc8ae3cebf978afd571c43004a contract commit a47d77e1771b7bf982af340e532fafa31a6a9b0e contract base 5df62ced47d931a04a048857ac09d71bda6dbb40 contract sha256 3b9fe3ebb3a20bd7e4402eb988fea5693be1c3ab043c3b8669bac3b1400582ad log C:/Users/Admin/AppData/Local/Temp/claude/s/469930166335/scratchpad/t284k/at_t284_branch/log_48741780193.txt
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a"
count 1 (want 1): "headBranch":"task/TASK-284"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: task TASK-284 contract commit a47d77e1771b7bf982af340e532fafa31a6a9b0e base 5df62ced47d931a04a048857ac09d71bda6dbb40
count 1 (want 1): G0 contract sha256 3b9fe3ebb3a20bd7e4402eb988fea5693be1c3ab043c3b8669bac3b1400582ad
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/base_files.py
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/claude_code_shell_allow.py
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/task_contract.py
count 1 (want 1): 70b3ddc9b050 M	tests/integration/test_base_files_repo.py
count 1 (want 1): 70b3ddc9b050 M	tests/property/test_base_files_properties.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_base_files.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_base_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_claude_code_shell_allow.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_cli_run.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_deferred_touch.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_intent_layer.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_launcher.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_resume_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_resume_log_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_task_contract.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (15 of 15 changed paths)
count 15 (want 15): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 15 changed paths are owner-kept
count 1 (want 1): conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d
count 1 (want 1): real git file modes: 5 cases as expected
count 0 (want 0): ::error::
count 0 (want 0): deterministic_rule FAIL
count 1 (want 1): G0 scope: task TASK-284, commits 1, paths 15, failures 0
count 1 (want 1): deterministic_rule: files 349, changed paths 15, findings 0
count 1 (want 1): OPS-003: files 349, findings 0
count 1 (want 1): conformance base run: outcome pass
count 1 (want 1): conformance candidate run: no governor file changed by the pushed commits; no candidate run
count 1 (want 1): GOV-003 base tests: 4816 run, 165 failed, tests from 5df62ced47d931a04a048857ac09d71bda6dbb40, src from 70b3ddc9b05025bc8ae3cebf978afd571c43004a
lines starting FAIL: or ERROR: 165 (want 165, the failing lines of the local base-tests run)
failing lines: the same 165 lines as the local base-tests run
count 0 (want 0): group did not run
count 0 (want 0): G0 FAIL
count 0 (want 0): G0 detect: no task
count 1 (want 1): G1 build: compiled src and tests
count 1 (want 1): Ran 4286 tests
count 1 (want 1): Ran 287 tests
count 1 (want 1): Ran 248 tests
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

## The CI of main after the landing (the run list rec284l/at_main284/runs.json and check_out_main284.txt, unedited)
```
[{"attempt":1,"conclusion":"success","databaseId":48749551806,"event":"push","headBranch":"main","headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a","status":"completed","workflowName":"aieos-checks"},{"attempt":1,"conclusion":"success","databaseId":48749551720,"event":"push","headBranch":"main","headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a","status":"completed","workflowName":"aieos-native"}]
tip 70b3ddc9b05025bc8ae3cebf978afd571c43004a prefix 70b3ddc9b050
count 1 (want 1): statuses: completed completed
count 1 (want 1): "headSha":"70b3ddc9b05025bc8ae3cebf978afd571c43004a"
count 1 (want 1): "headBranch":"main"
count 1 (want 1): "workflowName":"aieos-checks"
count 1 (want 1): "workflowName":"aieos-native"
count 0 (want 0): "workflowName":"aieos-bench"
count 1 (want 1): G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)
count 0 (want 0): G0 detect: task
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/base_files.py
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/claude_code_shell_allow.py
count 1 (want 1): 70b3ddc9b050 M	src/aieos_bootstrap/task_contract.py
count 1 (want 1): 70b3ddc9b050 M	tests/integration/test_base_files_repo.py
count 1 (want 1): 70b3ddc9b050 M	tests/property/test_base_files_properties.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_base_files.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_base_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_claude_code_shell_allow.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_cli_run.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_deferred_touch.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_intent_layer.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_launcher.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_resume_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_resume_log_inputs.py
count 1 (want 1): 70b3ddc9b050 M	tests/unit/test_task_contract.py
count 1 (want 1): SEC-001 tip tree files with a secret pattern: 0; pushed commits with a hit: 0
count 1 (want 1): SEC-002 pushed commits whose added lines hold an e-mail address or a GitHub URL: 0
count 1 (want 1): SEC-003 changed paths under .github/ in the pushed commits: 0
count 1 (want 1): GOV-003 evaluator change: yes (15 of 15 changed paths)
count 15 (want 15): GOV-003 evaluator path:
count 1 (want 1): GOV-003 evaluator lists: 2 found, equal, 43 entries
count 1 (want 1): OPS-002 paths: 0 of 15 changed paths are owner-kept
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
