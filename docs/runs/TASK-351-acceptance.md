# TASK-351: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11624. Not the owner's acceptance. Effect: advisory. Bound to the commit d8cb1a5e497e060f5ccae901f10a69d4f19a440e on the branch task/TASK-351 (three commits 918790e2cd46b2f7af00a2a841ef3630e19a2146, a9c52f64040296e2ec681dcc1d00829d9c231c55 and it, on main 24eee899501c4e552c52a8ce9621f7b4793045f6) and to the contract docs/tasks/TASK-351.yaml (SHA-256 c5590b0bdc349a434943b74cd5315904504c81ef3c690afb1681406d1f8ddb43). Risk critical; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's.

## Slips and stops of this task
- The first push request named the wrong check script (pushcheck_wf.py) and said it had been used for TASK-350, which was untrue (D-11618 ruling (1)). Nothing was pushed with it.
- The push of the first tip was released and withdrawn before it ran, after two reviews found sentences that said too much (D-11619). One mend followed, comment lines, one docstring and one pinned hash only (D-11620).
- A code-commit kit named a clone folder that already existed (D-11620 ruling (3)); found before it ran.

## The two loosenings (names that are not ASCII, which git quoted until now)
- G0 scope accepts a changed path with such a name inside a task's write set; before, it refused it.
- deterministic_rule and OPS-003 judge a tracked file with such a name under src/ or tests/ as any other file; before, the first refused it and the second ended with an error.

## The criteria
- AC1: met. The workflow diff holds W1 to W6; no rule's pattern or list, pin, permission, secret or trigger changes (read whole: D-11621 ruling (3); the three reviews found nothing else).
- AC2: met. Scratch cases with the steps cut by machine from a workflow whose lines other than comment lines equal those of the final file (p271wf/w2 and p274mend/t3, compared by machine), beside the base: with the change a name with an accent gives the answers of its ASCII control in G0 scope (no failure), SEC-003, GOV-003, OPS-002 and deterministic_rule; a double quote, a backslash and a line feed make the collect step fail; a name that is not UTF-8 ends G0 scope, GOV-003, OPS-002 and deterministic_rule with an error. On the base the accented and quoted names escape SEC-003, GOV-003, OPS-002 and deterministic_rule. Run on Windows with PYTHONIOENCODING=utf-8 (one extra run without it for the two first names).
- AC3: met. A binary file, a file under "-diff" and a line that begins with "++ ", each with an address, make SEC-002 fail; the clean file passes; merge-base ends 0 and 1 are read as before and an end above 1 fails the step (shown with a stand-in); a tree without the files of one article's folder gives that article no value.
- AC4: met. The new test fails on the base workflow (five tests); six mutants (one helper without the option, no refusal of a quoted name, merge-base read as a condition, no --text, the cut without the hunk condition, pass without a judged file) are each killed; the unchanged workflow fails none.
- AC5: met, by Evidence below.
- AC6: met. The branch part as under Evidence; the CI of main at d8cb1a5e497e060f5ccae901f10a69d4f19a440e: aieos-checks run 51949932269 and aieos-native run 51949932186, completed, success, mismatches 0 (D-11625).
- AC7: met by Reviews below, with the dated entries on DEF-0030 and DEF-0024.

## Sentences that are wider than what is true
- Contract KNOWN LIMITS (3). True: a name that is not UTF-8 ends GOV-003 and OPS-002 with an error; G0 scope and deterministic_rule end with an error where they read it (not for a run without a task; on main deterministic_rule reads only tracked names under src/ and tests/); OPS-003 ends with an error for such a tracked name under src/ or tests/; a name that also holds a quote, a backslash or a control character is quoted and refused. The run is red.
- Contract objective, "no added line of a pushed commit is lost". True: no added line of a commit that the collect step lists is lost. After a forced push of main to a commit that does not descend from the previous tip, the step lists only the new tip, so the added lines of other new commits below it are read by no pattern step; that run is red because the conformance base run refuses a previous tip that is not an ancestor.

## One state for each finding of the three reviews of the tip
- A (a merge-base end above 1): not mended; SEC-003 then prints its line without having read a list, and succeeds (the review says that the line shows 0; by the reading of the decision agent, not run, its number is empty), and GOV-003 and OPS-002 end with a traceback; by reading, not run, SEC-001 also prints "pushed commits with a hit: 0" and succeeds, for commits.txt is missing and the step has no "set -e". The run is red by the collect step. To DEF-0030.
- B (forced push): older; stated above; to DEF-0030.
- C ("as on a push to main" is inexact when main was moved back): accepted limit L-N.
- D (the comment of verdicts() does not say that a quoted tests/ name blocks "pass"): accepted limit L-B.
- E (KNOWN LIMITS (3) too wide): stated above; no change of the contract.
- F (a name that is not UTF-8 in the contract commit ends G0 detect with a traceback): accepted limit L-M.
- G ("supersedes two sentences", then a third remark): accepted limit L-L.
- Outside the finding lists (D-11622 ruling (I)): (1) grep and a byte that is not UTF-8: SHOWN in scratch here (GNU grep 3.0, locale C.UTF-8: a token directly after such a byte is not matched; locale C matches it; git grep of the tip tree matches it in both). Not shown on the runner. Older than this change. To DEF-0030. (2) a .gitmodules entry with "ignore = all" may hide a changed gitlink: not run; the repository holds no submodule. To DEF-0030.
- From the reviews of the first tip: the older gap of a file or link named exactly .aieos, .github or vendor (no deferred item records it; to DEF-0030); UTF-16 text is read and not matched (to DEF-0030); the other W points are L-K, L-O and L-P.

## Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the three reviews and the branch CI)
- L-A. "conformance set hash" and "real git file modes" are also skipped after a merge-base error or a name that is not UTF-8; the note names them for a quoted name only.
- L-B. The comment of verdicts() (finding D). The code is stricter than the comment.
- L-C. "matches inside it": only a GOV-003 pattern that begins with "**" can match a quoted name.
- L-D. "added lines that begin with '++ '" speaks of the content, not of the diff line.
- L-E. The comment on A, "there is none", also covers a previous tip that is not in the clone.
- L-F. "the run is red by the collect step" holds for the push whose commits list the name.
- L-G. A quoted tracked file also gets the finding "not a Python source file"; no article fails by it.
- L-H. OPS-002 does not report a quoted name under docs/pre-genesis/measurements/ as owner-kept; only the collect step turns that run red. KNOWN LIMITS (5) says this for SEC-003 only.
- L-I. The sentence "With no decision record it passes, unless ..." is complete only with the words before it.
- L-J. The docstring in test_ci_main_steps.py leaves out "unless main was moved back".
- L-K. The new test compares stripped lines, so a re-indentation that makes the findings line conditional would pass it.
- L-L, L-M, L-N. Findings G, F and C.
- L-O. INV-004's scope member ".aieos/" never matches a judged file, so only src/ files give INV-004 its "pass".
- L-P. "both for a name that is not ASCII" can be read to cover every tightening.

## The items of the contract's search: one state each
- DEF-0030: open (taken in part: points (a), (b), (e), (f) and (g)). Dated entry below.
- DEF-0024: open (the four comment sentences done). Dated entry below.
- DEF-0020 (2), DEF-0031 (2 and 4), DEF-0042 (3), DEF-0095 (5), DEF-0101 (3), DEF-0115 (3), DEF-0121 (2), DEF-0137 (4 and 5; its two step comments changed under DEF-0024), DEF-0139 (5), DEF-0148 (3), DEF-0155 (3), DEF-0162 (3), DEF-0168 (3), DEF-0178 (3), DEF-0211 (5), DEF-0213 (3), DEF-0245 (3): open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed):
75	26	.github/workflows/aieos-checks.yml
4	3	tests/integration/test_ci_main_steps.py
112	0	tests/integration/test_ci_path_names.py
7	7	tests/integration/test_ci_verdict_steps.py
Outside tests 1 file (limits 8 files, 500 lines).

## Reviews
All of the evaluated commit, each first line naming it: other model (claude-haiku-5-5, agent-a907e68c4c18227c5; claude-opus-5-6 stands only as the declared advisor model of the request); decision agent review (claude-opus-5-6, agent-ad0565dd8ed3d4c73) and second separate decision agent review for human_review (claude-opus-5-6, agent-a5e1d0e42d7c9e6e8), both of the same lineage as the decision agent and not independent. None of the three could see the third commit's own diff; D-11620 ruling (1) read it and found comment lines, one docstring and one pinned hash. No review reports a third loosening, a name that escapes by its form, a removed assertion or an unmet AC1 to AC5. DISSENT on class: the other model classes A (finding R1-1) and F as B; the two others report no B. No finding is on the stop list of D-11620 ruling (6) (D-11622).

property_test: the CI's run passed; no property test exercises this change, so it gives no evidence about it.

## Evidence
By machine at the evaluated commit:
.github/workflows/aieos-checks.yml: SHA-256 29b9c9b281e247da0169de3a573addf60c83fb1fc7fa5e8f071954546e57e2d4, 216948 bytes, 2830 lines
tests/integration/test_ci_main_steps.py: SHA-256 d08e50b4c63cce9e01ce1753d222e26ab7b4a357edbd18f1ae2ba6f7da66ef23, 5528 bytes, 116 lines
tests/integration/test_ci_path_names.py: SHA-256 97603adf4865345acc5a13deb7070724155e1dc346afd620625b5f812e578262, 5542 bytes, 112 lines
tests/integration/test_ci_verdict_steps.py: SHA-256 3decec9d98f623003f2fad7635da83d13fb740d7bce7e69b157c18bc59da7116, 6421 bytes, 121 lines
Added lines: 198, of which with a byte outside printable ASCII (CR and tab among them): 0.
Rule and lint runs over the three commits: deterministic_rule: files 368, changed paths 4, findings 0; OPS-003: files 368, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0.
Suite, one module per run, in a clone of the commit:
clone HEAD d8cb1a5e497e060f5ccae901f10a69d4f19a440e
GROUP unit: modules 141, tests 4802, modules not exit 0: 0
GROUP integration: modules 55, tests 331, modules not exit 0: 0
GROUP property: modules 53, tests 253, modules not exit 0: 0
FAILING lines: 0
Branch CI: aieos-checks run 51947875290 and aieos-native run 51947875242, completed, success, in the shape written before the push; mismatches 0. G0 detect named TASK-351; scope commits 3, paths 4, failures 0; "INV-001", "INV-002" and "INV-004" verdict pass; deterministic_rule files 368, changed paths 4, findings 0; SEC-003 2; GOV-003 4 of 4; OPS-002 0 of 4; 31 and 19 conclusions success; tests 4802, 331, 253; GOV-003 base tests 5381 run, 3 failed, the three the contract names.

## What no run showed
The runner's awk and grep on binary bytes, and its print of a name that is not ASCII: not shown (the branch holds no such file or name). The merge-base failing end: shown with a stand-in only. The new tests compare the workflow's text only.

## The measurement (D-11616 number 2; script scratchpad p277ms, the way of p164rules/measure.py)
Per accepted task; hours are from the contract commit to the records commit and include every wait.
TASK | hours | commits | later code commits after the first | decision rounds | suite h | review h | CI wait h | decider h
347 | 3.03 | 6 | 3 | 17 | 0.60 | 0.90 | 0.16 | 0.87
348 | 1.64 | 5 | 1 | 9 | 0.33 | 0.42 | 0.22 | 0.54
349 | 1.98 | 4 | 1 | 9 | 0.71 | 0.44 | 0.26 | 0.45
350 | 7.85 | 6 | 3 | 14 | 0.61 | 0.88 | 0.28 | 0.67
(TASK-346, the one before: 2.39 h, 3 commits, 6 rounds.) TASK-350's hours hold a network outage: one gap between rounds is 5.4 h (19512 s), so its hours are not comparable. TASK-351: not measured (no records commit yet).
Later code commits, by their subjects and numstat (diffs not read for this count): docstring or note wording, with or without a test: 8344a69, 6477a5e, 6bd3877, 82465d8 (and, in TASK-351, d8cb1a5); with a change of behaviour or a new test only: 286e911, 0408f25, 4e6b8a9, b7a72fc. So each of TASK-347 to TASK-350 had one later commit that mostly corrected wording.
The time between decision rounds (16.81 h over TASK-346 to TASK-350) also holds suites, reviews, CI waits, the gaps between tasks and the outage, so it cannot be set against those figures. Ruled under section 8 of the rule sheet by D-11624: over TASK-347 to TASK-350 the mean is 12.25 rounds against 10.5 before, and 3.63 h, or 2.27 h without the outage gap, against 3.2 h before.

## Entries to add (master plan revision 24)
Only an entry that records a new finding counts: DEF-0030 counts, DEF-0024 does not. Batch 32 so far: 13 entries, 6 that count and 7 that do not.

## Running totals
Items opened 0, closed as done 0, dropped 0; open items as after TASK-350 (74; not recounted), with 'Blocks v0.1: yes' 7. Accepted limits 16 (L-A to L-P); batch 32's running total of limits is 51. Batch 32: fifth accepted task.

## Dated entry for DEF-0030 (one line)
- 2026-12-26 (session a8e50aac; docs/runs/TASK-351-acceptance.md; decided by: decision agent (A41, A51), D-11624): taken in part: TASK-351 did points (a), (b), (e), (f) and (g) of the entry of TASK-350. New findings, all older than the task or in routes where the run is red, for the next change of the workflow: (h) after a forced push of main to a commit that does not descend from the previous tip, the collect step lists only the new tip, so the added lines of other new commits below it are read by no pattern step; the run is red, for the conformance base run refuses such a previous tip; Blocks v0.1: no. (i) when git merge-base ends above 1, SEC-001 prints "pushed commits with a hit: 0" and SEC-003 prints its line, both without having read a list (by reading, not run), and succeed, and GOV-003 and OPS-002 end with a traceback; the run is red; no case of such an end is known; Blocks v0.1: no. (j) SEC-001's scan of each commit does not match a token directly after a byte that is not UTF-8 in a UTF-8 locale (shown in scratch with GNU grep 3.0, not on the runner; git grep of the tip tree matches it), so a token added and removed inside one push can pass; and a token in a text in UTF-16 is matched by neither scan of SEC-001, nor an e-mail address in it by SEC-002 (both shown in scratch with GNU grep 3.0, not on the runner); Blocks v0.1: yes for both, as for the item, and they are the next contract. (k) the path rules match ".aieos/", ".github/" and "vendor/" and not a file or link named exactly so; no case in the repository; .aieos and .github are tracked folders, so replacing one by a file or a link also lists its deleted paths, which the rules match; Blocks v0.1: no. (l) a .gitmodules entry with "ignore = all" may hide a changed gitlink from the path lists; not run; the repository holds no submodule; Blocks v0.1: no. Remaining: the points (h) to (l) above, the points (c) and (d) of the entry of TASK-350 and what that entry names as remaining. Status, Blocks v0.1 and Scheduled in unchanged.

## Dated entry for DEF-0024 (one line)
- 2026-12-26 (session a8e50aac; docs/runs/TASK-351-acceptance.md; decided by: decision agent (A41, A51), D-11624): taken in part: TASK-351 changed the four comment sentences listed in the entry of TASK-350. The other open points are unchanged. Status, Blocks v0.1 and Scheduled in unchanged.

## The landing
By its own decision: one push of the three commits to main (24eee899501c4e552c52a8ce9621f7b4793045f6 to d8cb1a5e497e060f5ccae901f10a69d4f19a440e), no force (D-11625); the local main followed by fast-forward. The CI of main was read after it: the two runs named under AC6, mismatches 0; G0 detect named no task; deterministic_rule files 368, changed paths 0, findings 0; OPS-003 files 368, findings 0; "INV-001", "INV-002" and "INV-004" verdict pass; the conformance base run passed; tests 4802, 331 and 253.

## The count of batch 32 (master plan section 6 point (6) (c) with revision 24; decided by: decision agent (A41, A51), D-11627)
Appended by the commit after the records commit, before any push, as at TASK-346: the count script reads the records commit itself. TASK-351 is the fifth accepted task of batch 32, so the batch ends at this acceptance. The section "Running totals" above leaves that out, and the number owed; this section states both.
Command: `timeout 110 python C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches.py` (self-build working folder; its SHA-256 checked against docs/runs/batches-15-to-19-count.md :25), run read-only, by the script that wrote this section, at the records commit cb68b691f4a6396f75b8d8c51128adaa2b334ad0. Its lines 364 to 382:

```
batch 32 (ended): tasks TASK-347 TASK-348 TASK-349 TASK-350 TASK-351
  start 79540da9639b end cb68b691f4a6
  count at start 73; count at end 87 (open 74 + entries 13 + dropped 0); rise 14; rise without entries 1
    new: DEF-0269-the (open)
    new: DEF-0270-the (open)
    entry: DEF-0024-ci-: - 2026-12-26 (session a8e50aac; TASK-350, docs/runs/TASK-350-acceptance.md; decided by: decision age
    entry: DEF-0024-ci-: - 2026-12-26 (session a8e50aac; docs/runs/TASK-351-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; docs/runs/TASK-349-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; docs/runs/TASK-350-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0030-eve: - 2026-12-26 (session a8e50aac; docs/runs/TASK-351-acceptance.md; decided by: decision agent (A41, A
    entry: DEF-0077-int: - 2026-12-26 (session a8e50aac; decisions D-11575 (4) and D-11577 (4)): a correction of the entry of
    entry: DEF-0095-the: - 2026-12-26 (session a8e50aac; TASK-348, docs/runs/TASK-348-acceptance.md; decided by: decision age
    entry: DEF-0101-the: - 2026-12-26 (session a8e50aac; decided by: decision agent (A41, A51), D-11573 (2)): the one open po
    entry: DEF-0101-the: - 2026-12-26 (session a8e50aac; TASK-348, docs/runs/TASK-348-acceptance.md; decided by: decision age
    entry: DEF-0105-the: - 2026-12-26 (session a8e50aac; TASK-348, docs/runs/TASK-348-acceptance.md; decided by: decision age
    entry: DEF-0115-a-t: - 2026-12-26 (session a8e50aac; TASK-350, docs/runs/TASK-350-acceptance.md; decided by: decision age
    entry: DEF-0117-the: - 2026-12-26 (session a8e50aac; TASK-347, docs/runs/TASK-347-acceptance.md; decided by: decision age
    entry: DEF-0155-the: - 2026-12-26 (session a8e50aac; TASK-350, docs/runs/TASK-350-acceptance.md; decided by: decision age
DONE count
```

The script is not changed by revision 24 and adds every entry: 73 items at the start, 87 at the end, rise 14. Under revision 24 only an entry that records a new finding counts.
- Count (6): TASK-347's on DEF-0101, TASK-348's on DEF-0077, TASK-349's on DEF-0030, TASK-350's on DEF-0030 and DEF-0115, TASK-351's on DEF-0030.
- Do not count (7): TASK-347's on DEF-0117; TASK-348's on DEF-0095, DEF-0101 and DEF-0105; TASK-350's on DEF-0024 and DEF-0155; TASK-351's on DEF-0024.
So the count at the end is 80 (open 74 + entries 6 + dropped 0) and the rise is 7. It is due in full; its deferral is not used. TASK-348 to TASK-351 closed no item as done, so the totals of docs/runs/TASK-347-acceptance.md :81 stand and this rise is added: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 0; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 12; batch 31 14; batch 32 7; together 138.
Both numbers of revision 24: 138 owed against 74 open, so the roadmap orders the tasks.
