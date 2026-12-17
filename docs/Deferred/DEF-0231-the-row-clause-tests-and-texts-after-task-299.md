# DEF-0231: the row clause's tests and texts after TASK-299

- Status: done
- Opened: 2026-12-17 (docs/runs/TASK-299-acceptance.md; reviews R1 1, R1 6b, R1 6d, R1 6e and R1 6f, and R2 2, R2 3 and R2 4; D-10690 (c); D-10691)
- Deferred by: decision agent (A41, A51), D-10690, D-10691 and the decision that approves the records commit (D-10694)
- Decision group: A (tests of src/aieos_bootstrap/recovery.py and startup.py, and the docstrings of startup.py, recovery.py and writer.py, class high)
- Blocks v0.1: no (test strength and texts; no wrong result is shown, and the mutant of (1) that no test kills fails closed)
- Scheduled in: with DEF-0220's clean-up task under rule 18 B1, within rule 15's limits, together with DEF-0230

## What
- (1) No test puts a task.submitted line before a shorter, non-zero watermark through startup.recover: TASK299Release uses a mark of length 0 or one covering the whole log, and TASK299RowFiles's mark ends at a record.added line; so a mutant that gives reconcile mark_length 0 when the watermark covers a shorter prefix would survive every test, by reading (R2 3; R1 6e). It fails closed: more observations and no release.
- (2) The refusal of a mark_length out of form (AC5) has no mutant; by reading, removing it fails test_a_mark_length_out_of_form_is_refused, but no run shows it (R1 6b).
- (3) The 'no store' case of TASK299Release.test_a_line_that_needs_no_row_releases passes only because the test's Store stand-in gives a held lease with no store, while writer.held_leases gives none without a store; no integration test covers a start with no store (R1 1).
- (4) Texts that say more or other than the code: the docstring of test_a_disagreeing_line_gives_no_name says "with its row or without" but runs only the case with the row and mark_length None (R1 6d); TASK299Release.test_a_line_that_needs_no_row_releases says "a line below the watermark", but its 'covered' case is a mark covering the whole log (R1 6e; R2 3); startup.py's step 6 says "recover gives reconcile the watermark's length" without the condition that the watermark covers a shorter prefix (f299/code299.diff :168-:169; R1 6f; R2 2); startup.py :55 "since the release is decided on that log" is stale, the release being decided on reconcile's named (R2 2); recovery.py's limit that mark_length None means no line is past the watermark and that "startup.recover gives it whenever a line can be past it" (f299/code299.diff :35-:36), like the contract's F3, does not say that with no store every line counts as lying before the watermark (R1 1; the corrected sentence is in docs/runs/TASK-299-acceptance.md).
- (5) writer.py :126 still says that such a task.submitted line "still releases its lease at start until TASK-299" (R2 4); writer.py was forbidden to TASK-299.
Line numbers of files are at the contract commit 924f3c3c7ca18d10760f7adff202f819a188fe06; writer.py is the same at the TASK-299 task commit 30c1a20e15bb942173509ebc5dde26546f9f3ede, and startup.py :55 is :56 there. Diff lines are lines of f299/code299.diff, the diff of the task commit against its parent, pinned in docs/runs/TASK-299-acceptance.md.

## Why deferred
Found by the reviews of TASK-299 and ruled by D-10690 and D-10691: test strength and texts, none a wrong result against specification 1 or a failed criterion; a fix cycle would add a commit, a push, a CI run and two reviews (D-10690 (c)). Rule 18 B1 puts a new finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract that changes src/aieos_bootstrap/recovery.py, startup.py or writer.py or their tests, or DEF-0220's clean-up task.

## Depends on
TASK-299 accepted (done, D-10691). Related: DEF-0213 (open; its condition (1) when no store exists); DEF-0220 and DEF-0230 (the clean-up this item is scheduled with).

## Search before opening (rule 19 B5c)
Run read-only at the contract commit 924f3c3c7ca18d10760f7adff202f819a188fe06 over docs/Deferred, ignoring case, with the pattern `mark_length|_NO_STORE|no store|named_leases|RecoveryResult|until TASK-299` (D-10690 (S1)). Its output (the scratch file p2t299/search_item_t299.txt, pinned in docs/runs/TASK-299-acceptance.md) is cited by file and line, not copied (rule 18 B4):
```
docs/Deferred/DEF-0041-the-review-findings-carried-from-task-016.md:18
docs/Deferred/DEF-0085-the-next-text-change-of-the-store-lookup.md:10
docs/Deferred/DEF-0087-the-findings-and-limits-carried-from-the-reads-table.md:13
```
Ruling (D-10691): no match names a point of this item, so none goes under rule 19 B5a (a). DEF-0041 :18 and DEF-0085 :10 are in closed items (writer functions raising when no store exists; the hook's lexical store lookup). DEF-0087 :13 is the "no store result" of the reads table's functions, not recovery or startup.

## Log
- 2026-12-17: opened (docs/runs/TASK-299-acceptance.md, D-10690, D-10691, D-10694).
- 2026-12-17 (session a8e50aac; TASK-301 accepted as built, D-10711; landed D-10713; decided by: decision agent (A41, A51), D-10704, D-10710, D-10711 and D-10714): done (c301/points301.txt :24-:28). (1) m22; (2) m23; (3) m24, its stronger case is DEF-0232 (4); (4) texts and tests; (5) writer.py docstring. docs/runs/TASK-301-acceptance.md.
