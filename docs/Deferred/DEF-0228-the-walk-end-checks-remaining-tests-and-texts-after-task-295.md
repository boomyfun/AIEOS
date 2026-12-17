# DEF-0228: the walk-end check's remaining tests and texts after TASK-295

- Status: done
- Opened: 2026-12-16 (docs/runs/TASK-295-acceptance.md; reviews R1 3 and 11 and R2 T1, T3, X1 and E-a; KNOWN LIMIT (1) of docs/tasks/TASK-295.yaml :14; D-10570, D-10571)
- Deferred by: decision agent (A41, A51), D-10571 and the decision that approves the records commit (D-10576)
- Decision group: A (tests/unit/test_evaluation.py and the texts of src/aieos_bootstrap/evaluation.py, class high)
- Blocks v0.1: no (test strength and texts of branches that fail closed, as designed; no wrong result is shown)
- Scheduled in: the next task that changes src/aieos_bootstrap/evaluation.py or tests/unit/test_evaluation.py

## What
Tests:
- (i) R2 T1: no test asserts the unchanged tail of E4's finding after its prefix (an assertEqual of the whole finding); test_a_one_paragraph_message_with_the_trailer_below_the_ended_commit_is_refused checks that the finding names the commit and holds "a message with no body names", and test_a_trailer_finding_below_the_ended_commit_is_refused that it begins with the prefix and holds "trailers give a finding".
- (ii) R2 T3 and R1 2: M18 (the refusal of a failing diff-tree in _check_walk_end removed) is killed at the outcome assertion of test_a_failing_read_between_is_refused (tests/unit/test_evaluation.py :601), before its text line, so no mutant shows the diff-tree text assertion failing.
- (iii) R1 3: no test asserts the text of a failing cat-file read in _task_commits (src/aieos_bootstrap/evaluation.py :420-423) or of a failing diff-tree read in _changed_paths (:675-678) (test_each_failing_read_is_refused_with_nothing_appended, tests/unit/test_evaluation.py :433, checks the outcome only); no test asserts _read_failure's texts "gave no result" (:381) and "was not run or did not finish" (:383) or an exit code other than 128; no test asserts "git: the paths of %s are out of form" of _check_walk_end (:548).
Texts:
- (iv) KNOWN LIMIT (1) of TASK-295: a finding of _belongs raised inside _task_commits (:428), for the commit that ended the walk too, names no commit; E4 prefixes only the findings raised on the walk below it (the case of DEF-0055's point P9).
- (v) R2 X1 and R1 11: E1's parenthetical (:141-142) names trailer findings but not the refusal of a one-paragraph message that names the task ("a message with no body names", :399), which E4 also prefixes.
- (vi) R2 E-a: a prefixed finding holds "git:" twice ("git: commit <id> lies on the walk ...: git: a commit's trailers give a finding: ...").
Line numbers are at the TASK-295 code commit 689a2dd483161a0422628be3cc5a2986c4359c64 (main after the landing).

## Why deferred
Found by the two reviews of TASK-295 after the bytes were pinned, and ruled by D-10570 and D-10571: none is a branch that fails open, and no reason, outcome or refusal is wrong; a fix now would need a new code commit, a new CI run and two new reviews (D-10571). Rule 18 B1 puts a new finding into an item, never into an accepted limit.

## Resume when
At the next task contract that changes src/aieos_bootstrap/evaluation.py or tests/unit/test_evaluation.py.

## Depends on
TASK-295 accepted (done, D-10571). Related: DEF-0055 (its point P9); DEF-0217 and DEF-0218 (done by TASK-295).

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_295.py before these records were written, line by line, ignoring case, with the pattern `_belongs|_read_failure|exited with|out of form|walk.end|names the commit|no body` (D-10571): DEF-0030 :44, DEF-0042 :42, DEF-0058 :29, DEF-0059 :13, DEF-0059 :28, DEF-0061 :14, DEF-0061 :31, DEF-0061 :36, DEF-0095 :30, DEF-0095 :31, DEF-0097 :14, DEF-0098 :13, DEF-0101 :30, DEF-0101 :40, DEF-0104 :37, DEF-0123 :12, DEF-0158 :52, DEF-0204 :12, DEF-0204 :15, DEF-0212 :11, DEF-0212 :12, DEF-0212 :24, DEF-0212 :28, DEF-0215 :1, DEF-0215 :12, DEF-0215 :25, DEF-0215 :27, DEF-0215 :32, DEF-0216 :1, DEF-0216 :11, DEF-0216 :32, DEF-0217 :1, DEF-0218 :1, DEF-0218 :12, DEF-0218 :14, DEF-0218 :27, DEF-0218 :30, DEF-0218 :31, DEF-0220 :17. Every hit was read for whether an open item names this item's condition. Among the open items, DEF-0030 :44, DEF-0042 :42, DEF-0058 :29 and DEF-0059 :28 are Log lines of the M4 exit (exited with named limits); DEF-0059 :13 (leases out of form in the property worlds), DEF-0095 :30 and :31 (the handoff file of the claim tools), DEF-0101 :30 and :40 (the launcher's answers out of form) and DEF-0220 :17 (the message of startup.py when the submission rows are out of form) name other modules; DEF-0217 and DEF-0218 are TASK-295's own items, which these records close. DEF-0061, DEF-0097, DEF-0098, DEF-0104, DEF-0123, DEF-0158, DEF-0204, DEF-0212, DEF-0215 and DEF-0216 are not open. DEF-0055 (open) has no hit; its point P9 is the fail-closed refusal of a trailer finding in the first commit below the task, not the naming of the commit, so this item carries point (iv). No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10576).

## Log
- 2026-12-16: opened (docs/runs/TASK-295-acceptance.md, D-10570, D-10571, D-10576).
- 2026-12-18 (session a8e50aac; TASK-304 accepted as built, D-10795; landed D-10796; decided by: decision agent (A41, A51), D-10794 and D-10795): done: (i), (iii) by tests; (ii) by mutant m05 over the existing assertion; (iv), (v), (vi) by text; the gaps left are DEF-0239. docs/runs/TASK-304-acceptance.md.
