# TASK-352: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11640. Not the owner's acceptance. Effect: advisory. Bound to the commit 71afa54862a30ea057c1740bf1487a63aa273ec6 on the branch task/TASK-352 (three commits a6899a501f042ec639182eec41a12a5c033bd12b, c739539e9cea05a9f3ef377ec433a2e838edfc55 and it, on main 5ee33ad9feb65d2de1b35b824fc261534fcc1a2c) and to the contract docs/tasks/TASK-352.yaml (SHA-256 1ea3c834f8aff58d0be7cc89b9c24dd8a9ca1df042b1d584f8f56413e36c8e56). Risk critical; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## Slips and stops of this task
- The last sentence of AC4 (one test runs W2's listing command on a small repository) could not be carried out: the step deterministic_rule refuses a test that starts a process or writes files. The decision agent had written that sentence into the contract without checking the rule. Corrected before the test commit (D-11633).
- The push of the first tip c739539e was released and withdrawn before it ran (D-11636): two reviews found a gap no text named, comment sentences that said too much and mutants the test let pass. One mend followed (D-11637): workflow comment lines and the rewritten test.
- The push of the mended tip was held until all three reviews had been ruled (D-11638, D-11639). No push 2b: what is left changes only wording or test strength, or is a gap that stands on DEF-0030, and one more push would cost another suite, three reviews and a CI run (D-11639 ruling (10)).
- After the compaction at line 590316 of the session transcript, the re-reading that the working rules ask for was not done before the CI read, the draft of this page and the request D-11640. The request named line 590328 as that step; that line is the compaction summary itself. The decision agent found this at D-11640, checked this page against its sources and corrected it, and required the reading before anything was written outside the scratchpad.

## The one loosening
With LC_ALL=C, SEC-002's search for a GitHub address no longer takes a look-alike letter such as the dotless i for an "i" (scratch: 1 in C.UTF-8, 0 in C). What locale the runner used before is not shown.

## The correction to the contract (D-11633, made before the test commit)
"Correction to the contract of TASK-352 (decision D-11633, made before the test commit): the last sentence of AC4 (one test runs W2's listing command on a small repository) is NOT carried out, because the step deterministic_rule refuses a test that starts a process or writes files. The words of the header about that run (the line on tests/integration/test_ci_secret_scan.py and limits (4) and (6)) fall with it. The new test compares the workflow's text only. That the listing names a file with a zero byte was shown by scratch runs with Git for Windows and by no run on the GitHub runner. A count of 0 on the runner does not show that the listing can find such a file."

## The criteria
- AC1: met. The workflow diff holds W1 to W4 and their comments; no rule's pattern or list, pin, permission, secret or trigger changes (the three reviews found nothing else; the mend's workflow part is comment lines only, compared by machine: the other lines of the workflow commit and of the tip are equal).
- AC2: met. Scratch cases with the steps cut by machine from a workflow whose lines other than comment lines equal those of the final file, the base beside it: a token and an address in UTF-16 and UTF-32 of both byte orders, with and without a byte order mark, make SEC-001 (tip tree and commit) and SEC-002 fail; the base passes each. A token after a byte that is not UTF-8 makes the commit scan of SEC-001 fail, where the base passes it. A clean file passes both. Run on Windows with Git for Windows.
- AC3: met. Over main 5ee33ad9 (1923 entries in the tip) and its last 8 commits both steps count 0, base and new.
- AC4: met except its last sentence (D-11633; correction above). The mended test fails on the base workflow (two tests) and passes the new one; each of 32 mutants is killed.
- AC5: met, by Evidence below.
- AC6: met. The branch part as under Evidence; the CI of main at 71afa54862a30ea057c1740bf1487a63aa273ec6: aieos-checks run 51967171376 and aieos-native run 51967171268, completed, success, mismatches 0 (D-11641).
- AC7: met by Reviews below, with the dated entry on DEF-0030.

## Sentences that are wider or narrower than what is true
- Contract objective. True: in the cases named under Evidence, a token or address in UTF-16 or UTF-32 text, and in a commit a token after a byte that is not UTF-8, is no longer passed. Not for every such text: see the limits of revision 53 and the neighbouring-byte point below. For a tip file without a zero byte, what the runner's git grep does after a byte that is not UTF-8 is not shown.
- Contract KNOWN LIMITS (1). True: in UTF-16 or UTF-32 text a token is not matched when, after the zero bytes are removed, the byte directly before it is a letter, a digit or "_". It can come from a character that is not ASCII (U+3000: shown in scratch in UTF-16 and UTF-32 of both byte orders) or from a letter, a digit or "_" before a zero character (shown in the same four forms; a 4-byte length such as 50 00 00 00 before a UTF-16LE token is of this kind, by reading, not run).
- Contract LOOSENS NOTHING: untrue in the one point above.
- Contract KNOWN LIMITS (4) and (6): their words on the test's run fall with the correction.
- Revision 53, "when the byte beside the token is a letter, a digit or '_'": true only of the byte after the zero bytes are removed.
- The code is stricter than W2 of the contract: a file whose own bytes count in the C locale and that git grep did not list is added too.

## One state for each finding of the three reviews of 71afa548
Reviewers: (A) agent-a8f908fff672a4cef, claude-opus-5-6, decision_agent_review; (B) agent-afd4c8da04e5baed0, claude-opus-5-6, second decision_agent_review; (C) agent-a7f10c057853d70a6, claude-haiku-5-5, other_model_review. Rulings: D-11639.
- A1, B W5 (a tip file name with a line break is printed raw; the log can get a "::error::" line and the count is 2 for one file): true; the step is red; to DEF-0030. What other runner commands such a name could give was not run.
- A2, B U2, the loosening against "LOOSENS NOTHING": true; stated above.
- A3, B U1, C9 (misses by the neighbouring byte): true; stated above; to DEF-0030.
- A4, B U3, C4, C6 (limits that stand in revision 53 and not in the contract: message up to its first zero byte, the runner's awk, a failing grep or tr, the tip without a zero byte): stated in revision 53; to DEF-0030 (points (m) and (n)), for the check could give a wrong "pass".
- A5, B W2 (the step comment omits "and its count is not 0"), A6 ("a failing grep or tr" broad for tr), A8, B W1 ("only" means errors), A9 ("is not shown" for "not shown on the runner"), B W6: wording; to be put right with the next revision of these lines.
- A7, B B1, C7 (SEC-001's lines before the git grep line are compared by no test: a dropped pattern or an early exit would pass): true, test strength; AC4 does not name them; to DEF-0030.
- A10, B (d) (a symlink's target text is not read in the tip tree, only as an added line of a pushed commit; author and committer names are read by neither step): older than the task; to DEF-0030.
- B U4: stated above (the code is stricter). B U5, C2: settled by the correction.
- B W3 (when only a blob cannot be read, the summary shows 0 and 0 and no line says why): display only; accepted limit.
- B W4 (../zero.lst cannot be written): borne out in scratch: with ../zero.lst already there as a folder the new SEC-001 ends 0 and counts 0 over a tip with a UTF-16 token as over a clean one. It needs a fault of the runner's own folder; the base never read such a token. To DEF-0030.
- C1 (a missing object would fail the step): not true of the behaviour: the scratch run ends 0 on both sides, so git cat-file did not run for that file.
- C3 (silent zero counts when grep or tr fails): stated in revision 53; a possible wrong "pass", so it goes to DEF-0030 (point (n)) and is not only a limit.
- C5: stated in revision 53 ("is not shown"). C8: no fault.

## Accepted limits (each "Blocks v0.1: no": wording or display only, put right with the next change of these lines; a change of the code lapses the three reviews and the branch CI)
- L-A. The comment sentences of A5, A6, A8, A9 and B W6.
- L-B. B W3.
- L-C. The contract's header sentences above; the contract is not edited.

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: point (j) of the entry of TASK-351). Dated entry below.
- DEF-0020 (2), DEF-0024 (2), DEF-0031 (2 and 4), DEF-0095 (5), DEF-0101 (3), DEF-0115 (3), DEF-0121 (2), DEF-0137 (4 and 5), DEF-0139 (2 and 5), DEF-0148 (3), DEF-0155 (3), DEF-0162 (3), DEF-0168 (3), DEF-0178 (3), DEF-0211 (5), DEF-0213 (3): open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed):
61	6	.github/workflows/aieos-checks.yml
102	0	tests/integration/test_ci_secret_scan.py
Outside tests 1 file (limits 8 files, 500 lines).

## Reviews
All of the evaluated commit, each first line naming it: the three named above. The two claude-opus-5-6 reviews are of the same lineage as the decision agent and are not independent. DISSENT (D-11639): finding C1 was settled against the review by a scratch run; reviewers B and C class the uncompared SEC-001 lines as a defect (B), reviewer A as W, and the decision agent treats it as test strength. No finding holds the push (D-11639).

property_test: the CI's run passed; no property test exercises this change, so it gives no evidence about it.

## Evidence
By machine at the evaluated commit:
.github/workflows/aieos-checks.yml: SHA-256 6336087d58de3582c9e7a773b21a798f60a90b02c833abf2815cc46e59032d52, 220922 bytes, 2885 lines
tests/integration/test_ci_secret_scan.py: SHA-256 e983a326b05934230f650ed119f9ddfe698688d59cba079055deb43fcdc13029, 4293 bytes, 102 lines
Added lines: 163, of which with a byte outside printable ASCII (CR and tab among them): 0. Token and address scan of the three commits: 0 hits.
Rule and lint runs over the three commits: deterministic_rule: files 369, changed paths 2, findings 0; OPS-003: files 369, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0.
Suite, one module per run, in a clone of the commit:
clone HEAD 71afa54862a30ea057c1740bf1487a63aa273ec6
GROUP unit: modules 141, tests 4802, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 53, tests 253, modules not exit 0: 0
FAILING lines: 0
Branch CI: aieos-checks run 51964617682 and aieos-native run 51964617547, completed, success, in the shape written before the push; mismatches 0. G0 detect named TASK-352; scope commits 3, paths 2, failures 0; SEC-001 0 and 0; SEC-002 0; "INV-001", "INV-002" and "INV-004" verdict pass; deterministic_rule files 369, changed paths 2, findings 0; OPS-003 files 369, findings 0; SEC-003 2; GOV-003 2 of 2; OPS-002 0 of 2; 31 and 19 conclusions success; tests 4802, 333, 253; GOV-003 base tests 5386 run, 0 failed.

## What no run showed
On the runner: the loop over files with a zero byte (the tip holds none), so also that the listing can find one; what its awk and grep do with zero bytes and bytes that are not UTF-8; the loosening's locale. A count of 0 on the runner does not show that the listing can find such a file. The new tests compare the workflow's text only.

## The measurement (D-11616 number 2)
TASK-351, from its contract commit 24eee89 to its records commit cb68b69: 2.34 h, one later code commit (d8cb1a5). The other columns were not measured. TASK-352: not measured (no records commit yet).

## Entries to add (master plan revision 24)
DEF-0030 records new findings and counts. Batch 33: first accepted task.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items as after TASK-351 (74; not recounted), with 'Blocks v0.1: yes' 7. Accepted limits 3 (L-A to L-C); batch 33's running total of limits is 3. Batch 33: first accepted task. Both numbers of master plan revision 24: owed in all 138 (docs/runs/TASK-351-acceptance.md, the count of batch 32, with its parts; this task closed no item, so each part stands) against 74 open, so the roadmap orders the tasks (D-11642).

## Dated entry for DEF-0030 (one line)
- 2026-12-26 (session a8e50aac; docs/runs/TASK-352-acceptance.md; decided by: decision agent (A41, A51), D-11640): taken in part: point (j) of the entry of TASK-351 (SEC-001 and SEC-002 read text with zero bytes with those bytes removed; SEC-001 reads a commit's texts as bytes). One very small loosening (a look-alike letter in SEC-002's GitHub address). Remaining, for the next change of these lines: (m) no run on the runner shows that the listing finds a file with a zero byte; the step should get a small case of its own that fails when the listing misses it; nor is it shown there that the git grep of the tip matches a token directly after a byte that is not UTF-8 in a file without a zero byte; (n) a token is not matched when, after the zero bytes are removed, the byte directly before it is a letter, a digit or "_", which can come from a character that is not ASCII (U+3000, shown in scratch in UTF-16 and UTF-32 of both byte orders) or from a letter, a digit or "_" before a zero character (shown in the same four forms; a 4-byte length such as 50 00 00 00 before a UTF-16LE token is of this kind, by reading, not run); a commit message is read only up to its first zero byte; that the runner's awk keeps zero bytes is not shown; a failing grep or tr counts 0; (o) a tip file name with a line break is printed raw into the log; (p) SEC-001's pattern and the lines before its git grep line are compared by no test; (q) with ../zero.lst not writable the second reading is skipped and the step stays green over a token (shown in scratch; it needs a fault of the runner's own folder), and a tip file whose object is missing did not fail the step in a scratch run, on the base neither; (r) author and committer names are read by neither step, and a symlink's target text is not read in the tip tree, only as an added line of a pushed commit; (s) the step comments that say too much or too little (revision 53, "byte beside the token", "only", "a failing grep or tr", "is not shown", "and its count is not 0"). Blocks v0.1: yes for (m), (n), (q) and, in (r), for author and committer names, as for the item, for a secret could pass; no for (o) (the step is red), (p) (no result of today's steps changes), the symlink part of (r) and (s) (wording). These gaps were there before the task and need a design of their own, so they are not the next contract (D-11640 ruling (8)). Also remaining: the points (h), (i), (k) and (l) of the entry of TASK-351 and what that entry names as remaining. Status, Blocks v0.1 and Scheduled in unchanged.

## The landing
By its own decision: one push of the three commits to main (5ee33ad9feb65d2de1b35b824fc261534fcc1a2c to 71afa54862a30ea057c1740bf1487a63aa273ec6), no force (D-11641); the local main followed by fast-forward. The CI of main was read after it: the two runs named under AC6, mismatches 0; G0 detect named no task; deterministic_rule files 369, changed paths 0, findings 0; OPS-003 files 369, findings 0; "INV-001", "INV-002" and "INV-004" verdict pass; the conformance base run passed; tests 4802, 333 and 253.
