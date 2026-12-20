# DEF-0239: text and test reach left after TASK-304

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-304-acceptance.md; the reviews of TASK-304's push 2, R1 2 and 3 and R2 2; D-10794, D-10795)
- Deferred by: decision agent (A41, A51), D-10794, D-10795 and D-10800
- Decision group: A (tests/unit/test_evaluation.py and the texts of src/aieos_bootstrap/evaluation.py and src/aieos_bootstrap/evaluation_sources.py, class high)
- Blocks v0.1: no (a test docstring that claims more reach than its asserts, two incomplete test docstrings, and a cut of a finding's text; no outcome, reason or refusal is wrong)
- Scheduled in: the next task that changes src/aieos_bootstrap/evaluation.py, src/aieos_bootstrap/evaluation_sources.py or tests/unit/test_evaluation.py

## What
- (1) R1 2: the docstring of test_each_failing_read_names_its_read says the finding of each failing read "of the task's commits and of their paths" names the read; the object reads of the mode check (evaluation.py _Objects.typed :585-586 and _Objects.get :597-598) and the out-of-form texts that follow them (:607-:630) are not asserted.
- (2) R2 2: evaluation_sources cuts a finding's detail at 200 characters (_MAX_DETAIL, evaluation_sources.py :92, :101); a long trailer finding passed on from _task_commits now keeps less of its own text, since the commit is named first. It stands beside KNOWN LIMIT (2) of docs/tasks/TASK-304.yaml.
- (3) R1 3: the docstrings of test_a_one_paragraph_message_with_the_trailer_is_refused and test_a_trailer_finding_is_refused do not mention the exact findings they now assert.
Line numbers are at the TASK-304 code commit (main after the landing).
Sources: p2t304/review_out_raw_t304_t.txt and p2t304/review_out_raw_t304_g.txt of the session scratchpad, pinned in docs/runs/TASK-304-acceptance.md.

## Why deferred
Found by the two reviews of TASK-304's push 2 and ruled by D-10794 and D-10795: wording and test reach only, with no behaviour wrong; no push 2b was taken (D-10794), and rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/evaluation.py, src/aieos_bootstrap/evaluation_sources.py or tests/unit/test_evaluation.py.

## Depends on
TASK-304 accepted (D-10795). Related: DEF-0228 (done by TASK-304), DEF-0055 (its point P9).

## Search before opening (rule 19 B5c)
Run read-only at the contract commit of TASK-304 (main before the landing) over docs/Deferred, ignoring case, with the pattern `test_each_failing_read_names_its_read|test_a_one_paragraph_message_with_the_trailer_is_refused|test_a_trailer_finding_is_refused|evaluation_sources|200.character|trailer finding|docstring` (D-10796). The hits on the terms other than docstring:
```
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:29
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:30
docs/Deferred/DEF-0038-the-review-findings-carried-from-task-009.md:32
docs/Deferred/DEF-0055-the-review-findings-and-limits-carried-from-task-027.md:14
docs/Deferred/DEF-0055-the-review-findings-and-limits-carried-from-task-027.md:32
docs/Deferred/DEF-0144-findings-of-the-reviews-of-task-141-that-are-carried-and-not-fixed-by-the-task.md:19
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:43
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:46
docs/Deferred/DEF-0152-the-caller-of-the-gate-maker-must-bind-the-steps-to-the-task-and-the-commit-and-give-plain-data.md:49
docs/Deferred/DEF-0154-the-evaluator-inputs-outside-the-pinned-lists-and-evidence-defining-paths.md:26
docs/Deferred/DEF-0156-the-intent-version-mapper-gives-no-producer-for-intent-versions.md:11
docs/Deferred/DEF-0170-c13-gap-g5-whether-every-reader-of-a-policy-file-uses-policy-ref-is-no.md:26
docs/Deferred/DEF-0212-the-evaluators-walk-ends-at-the-first-commit-without-the-trailer-and-the-cli-path-has-no-g0.md:12
docs/Deferred/DEF-0213-a-hand-edited-task-submitted-line-suppresses-the-unfenced-write-observation.md:29
docs/Deferred/DEF-0215-the-evaluators-walk-end-check-does-not-read-the-trailers-of-the-commits-below-the-ended-commit.md:11
docs/Deferred/DEF-0215-the-evaluators-walk-end-check-does-not-read-the-trailers-of-the-commits-below-the-ended-commit.md:13
docs/Deferred/DEF-0218-the-walk-end-checks-texts-and-findings.md:1
docs/Deferred/DEF-0218-the-walk-end-checks-texts-and-findings.md:14
docs/Deferred/DEF-0218-the-walk-end-checks-texts-and-findings.md:27
docs/Deferred/DEF-0218-the-walk-end-checks-texts-and-findings.md:37
docs/Deferred/DEF-0219-the-agreement-checks-texts-and-tests-in-recovery.md:15
docs/Deferred/DEF-0228-the-walk-end-checks-remaining-tests-and-texts-after-task-295.md:17
docs/Deferred/DEF-0228-the-walk-end-checks-remaining-tests-and-texts-after-task-295.md:31
```
The other 286 hit lines match only the term docstring; the whole output is p2t304/b5c_t304.txt, pinned in docs/runs/TASK-304-acceptance.md.
Ruling (D-10800): DEF-0038, DEF-0144, DEF-0154, DEF-0170, DEF-0212, DEF-0215, DEF-0218 and DEF-0219 are not open; DEF-0228 :17 and :31 are in the item these records close as done. Among the open items, DEF-0055 :14 and :32 name its point P9, the fail-closed refusal of a trailer finding, and its Log, not the cut of a finding's text; DEF-0152 :43, :46 and :49 and DEF-0156 :11 name evaluation_sources as the module of other duties (the loader, intent_versions, the contract digest), not its 200-character cut; DEF-0213 :29 names a trailer finding in the unfenced-write observation of recovery. No item names any of the three tests of points (1) and (3): their names give no hit, and the docstring hits are other items' docstring points. No open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10794, D-10795, D-10800).
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11090): not done. The planning of the clean-up series named it (D-11064 (3)); it left TASK-316, reason (3): its point (2), the 200-character cut, is behaviour, not text (D-11065 (3) (d), D-11066 (2) (a)); TASK-316 changed none of the files it names. Status, Blocks and Scheduled in are unchanged.
- 2026-12-21 (session a8e50aac; TASK-318 accepted as built, D-11127; landed D-11128; docs/runs/TASK-318-acceptance.md; decided by: decision agent (A41, A51), D-11129): closed as done. (1) the docstring of test_each_failing_read_names_its_read is narrowed to the reads it asserts, and names the object reads and the texts that follow them as not asserted (test_evaluation.py :712-:714 at the fix commit); (2) closed by ruling that the bound holds (D-11116 (3)), stated and tested; no behaviour change: the module text of evaluation_sources.py states the 200-character cut and that a _belongs finding that the walk re-prefixes names the commit first (:60-:62), and a new test pins a detail of 200 characters that begins with the commit; it fails when [:_MAX_DETAIL] is removed (554 != 200); (3) the two test docstrings name the exact findings they assert (test_evaluation.py :412-:426). Status: open -> done.
