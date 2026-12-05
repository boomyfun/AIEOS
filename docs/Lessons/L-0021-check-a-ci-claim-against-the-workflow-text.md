# L-0021: Check a CI claim against the workflow text

Rule: Before a claim about which CI run does what goes into a commit message, a record or a request, read the step's condition in the workflow file and cite its lines (D-814).

- Status: active
- Category: verification
- Binding: record only. Related: decisions D-813, D-814; L-0007 (state what a check proves); L-0020 (a CI step a dry run cannot foresee).

## Pattern
A claim about the CI channel's behaviour (which run checks what, on which base) is written from memory or inference and reaches a public text before the workflow's own condition is read.

## Occurrences
One in session 2026-10-15-1601 (../History/2026-10/2026-10-15-1601-reference-export-contracted-after-the-policy-v4-landing.md):
- **2026-10-15 (D-813, D-814).** The records commit 1121c235's message said RISK-01's first run over policy v4 was the base run of its own push; the conformance base run on main runs only for a head commit with one AIEOS-Task trailer, so run 270 printed "no run". The decision agent accepted the sentence without checking. Corrected in the History and DEF-0063; no history rewrite.
- 2026-11-02 (../History/2026-11/2026-11-02-0522-m8-stage-8-task-114-the-ci-path-for-a-contract-the-core-writes.md, D-4523): I wrote "its detect found docs/tasks/TASK-114.yaml" as an inference from a step's success; the log said "no task" (cp105).

Occurrence in session a0a0bdef, part 2 (2026-11-05; ../History/2026-11/2026-11-05-0204-m8-stage-8-task-118-the-launchers-adapter-name-matches-the-declaration-a0a0bdef.md; D-4845, D-4846:23; the worker's own claim until checked):
- The expectation in the decision of D-4845 that the conformance base run on main would "pass" for the records commit F was wrong: for a push to main whose head commit has no trailer the workflow prints "conformance base run: a push to main whose head commit has 0 trailer lines; no run" (aieos-checks.yml:1067-1068); the decision agent wrote it without reading those lines (D-4846:23), and I reported the real line at D-4846 without marking that it differed. The claim reached a decision text, not a public text.
- The expectation of the CI shape for the landing of TASK-191 (2026-12-02, ../History/2026-12/2026-12-02-1700-m8-stage-8-task-191-conformance-files-revision-13-and-the-autonomy-docstring-landed-bd47a24b.md, session bd47a24b; D-8278 :55; mine, found by the decision agent) said that the base record of the conformance run "names the base commit, which is 63180e16 here and was 99ae1472 on the branch runs, so it is expected to differ"; on a branch the base is origin/main (aieos-checks.yml :1182), so the branch run's record named 63180e16 too, and the record id of the main run was the same (1a905aff…). I had not read the line that sets the base. The operative rule (the id is not predicted) was right and the explanation was wrong; the decision agent bound the comparison before the push (D-8278 C4) and the clause is recorded as an erratum of the shape.

Occurrence in session 3f15befe (2026-12-05):
- 2026-12-05 (../History/2026-12/2026-12-05-0348-m8-stage-8-task-211-two-fixed-switches-for-the-launched-session-landed-3f15befe.md; D-8812; mine): the branch shape of TASK-211 said the base-tests step takes its tests from the contract commit d66c5e5f; the CI printed the contract's base commit 49d6ce45 (the step runs git archive of "$BASE" tests). I wrote the line without reading the step. The two commits hold the same tests and the CI was accepted. Later shapes take that value from the base in their own G0 detect line.
- 2026-12-05 (session 3f15befe, D-8857 and D-8858; the worker's own claim until checked): a released base-test step (D-8851 T4) ran the new tests against the base source, the reverse of the CI's step, which runs the base tests against the new source; the TASK-213 contract states that run in AC6 (the 15 names turned out the same in the right direction). D-8857's reason also named the contract commit where the CI takes the base tests from the contract's base commit.
- 2026-12-05 (session 3f15befe; D-8945 and D-8946; the worker's own claim until checked): the CI shape of a push of two commits to a new branch expected the Collect lines of both; the workflow collects only the tip on a new branch with no task (aieos-checks.yml:497-505), which I had not read. The run succeeded without checking the first commit; it was pushed to its own branch (D-8947) and DEF-0183 opened.

## Why it happens
The request and its review checked the change-set's own bytes, not the workflow's conditions that the sentence described.

## Prevention and detection
- Cite the workflow lines (and, after the run, the run's own log line) for every sentence that says what a CI run will do or did.
