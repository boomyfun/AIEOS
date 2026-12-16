# DEF-0218: the walk-end check's texts and findings: the module sentence on the first commit below, another task's trailer, the contract reader's strict decoding, and trailer findings that do not name the commit

- Status: done
- Opened: 2026-12-12 (docs/runs/TASK-288-acceptance.md; reviews R1 3 and R2 F3, F4, F7 and F8; D-10358, D-10362)
- Deferred by: decision agent (A41, A51), D-10362 and the decision that approves the records commit (D-10366)
- Decision group: A (docstrings and finding texts of src/aieos_bootstrap/evaluation.py, class high)
- Blocks v0.1: no (texts and a diagnosis gap; no wrong result)
- Scheduled in: v0.2 or later (concept section 16)

## What
- (1) The module text of evaluation.py left at :138-140 at the task commit (:134-136 at the base) says only the first commit below the task's commits is read by the trailer rule; since TASK-288 every commit down to the base is (R1 3, R2 F3).
- (2) The module limit (evaluation.py :129-131) names only a trailer-less commit as accepted and leaves out a commit with another task's exact trailer, which the _check_walk_end docstring (:503-504) names; the CI's G0 refuses both outside origin/main (.github/workflows/aieos-checks.yml :521-523, :462-463; R2 F4).
- (3) The module limit's sentence that bytes that are not UTF-8 are read with each undecodable byte replaced (:134-135) is true of the line form only; the contract reader gets the strict decode (:471), so a contract that shows a base line is refused (R2 F8).
- (4) A trailer finding or a no-body finding from _belongs for a commit below the ended commit (:391, :396) does not name the commit (R2 F7).
- Line numbers in (1) to (4) are of src/aieos_bootstrap/evaluation.py at the TASK-288 task commit (D-10362 C-B); the draft cited lines of the TASK-288 diff for (2) and (3).

## Why deferred
Found by the two reviews of TASK-288 after the bytes were pinned (AC3 to AC6); none gives a wrong result, and the texts are grouped with DEF-0217 into one clean-up task (rule 18 B1; D-10362 point (ix)).

## Resume when
At the contract of the clean-up task under rule 18 B1 that takes DEF-0217.

## Depends on
TASK-288 accepted (done, D-10362).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (_belongs|another task's trailer|undecodable|strict decod|first commit below|name the commit; case-insensitive; count mode, files with a match), run by the records script make_records_288.py before its writes, printed in grep's path:count form, unedited; the match in DEF-0055 (its point P9) is the fail-closed refusal of a trailer finding in the first commit below the task, which limit (n) of the acceptance extends, not this item's condition, and DEF-0212 and DEF-0215 are the walk-end check's own items, so no match goes under B5a (a):
```
docs/Deferred/DEF-0055-the-review-findings-and-limits-carried-from-task-027.md:1
docs/Deferred/DEF-0212-the-evaluators-walk-ends-at-the-first-commit-without-the-trailer-and-the-cli-path-has-no-g0.md:2
docs/Deferred/DEF-0215-the-evaluators-walk-end-check-does-not-read-the-trailers-of-the-commits-below-the-ended-commit.md:2
```

## Log
- 2026-12-12: opened (docs/runs/TASK-288-acceptance.md, D-10362).
- 2026-12-12 (session a8e50aac; decided by: decision agent (A41, A51), D-10367): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a) (its Blocks line: "texts and a diagnosis gap; no wrong result"); this is the recorded why-not of point (2) and replaces the schedule set by D-10362 point (ix); when taken up it stays grouped with DEF-0217 under rule 18 B1. Status, Blocks v0.1 and Resume when unchanged (docs/runs/TASK-288-acceptance.md, section "Point (6) (f) and the running totals").
- 2026-12-16 (session a8e50aac; TASK-295 accepted as built on 2026-12-14, D-10571; landed D-10574, main at the code commit 689a2dd483161a0422628be3cc5a2986c4359c64; decided by: decision agent (A41, A51), D-10571, D-10576): closed as done; line numbers of src/aieos_bootstrap/evaluation.py at the code commit. (1) The module text at :139-143 says that the commit that ended the walk is read by the trailer rule by the walk itself, and that, when the approved contract bytes name an input_state.base_commit, every first-parent commit from it down to the base (the base not) is read by it too; the old sentence that only the first commit below the task's commits is read is gone (E1). (2) The module limit at :129-131 names as accepted a commit between that has no trailer or another task's exact trailer and changes only other paths, as the docstring of _check_walk_end does, and says that the CI's G0 refuses both outside origin/main (E2). (3) The module sentence at :134-136 says that the reading with each undecodable byte replaced is the line form's, that the contract reader decodes such bytes strictly, so that such bytes that show a base line are refused, and that with no base_commit key line the contract is not checked (E3). (4) In _check_walk_end (:533-538) a _Stop that _belongs raises for a commit on the walk is raised again with reason git, each finding prefixed by "git: commit <id> lies on the walk from the commit that ended the task's commits to the contract base <base>: " and its original text following unchanged, for the trailer finding (:394) and the no-body finding (:399) alike; the docstring of _check_walk_end says so (:509-510) (E4). No reason, outcome or refusal changed. Left, in DEF-0228: E1 does not name the no-body refusal, a prefixed finding holds "git:" twice, and the findings raised inside _task_commits still name no commit.
