# L-0061: Run the base's tests that read a changed file against the changed file

Rule: In a trial, besides the changed tree's own suite, run each test of the base that reads a file the task changes against the changed file, and take the CI's base-test counts from that run, never from the base's totals.

- Status: active
- Category: verification
- Binding: record only. Related: L-0018, L-0021; decisions D-9505, D-9506, D-9507.

## Pattern
A contract predicted that the CI's run of the base's tests against the change would fail nothing, because the changed tree's suite passed. The CI's step runs the OLD tests against the NEW files; a test that pins the old text fails there and nowhere else.

## Occurrences
- 2026-12-08 (../History/2026-12/2026-12-08-0700-m8-task-247-the-set-hash-step-refuses-what-the-runner-refuses-3f15befe.md, session 3f15befe; mine, and not caught in D-9500 or D-9502): TASK-247's contract said "4495 run, 0 failed"; one base test counted the old step's guards. Found while writing the CI shape, before the branch push.

## Why it happens
The trial runs the suite as it will be after the change, so the old tests are never seen again until the CI.

## Prevention and detection
- When a task changes a file that existing tests read, copy those tests' base versions into a scratch tree with the changed file and run them.
- Write the base-test line of the contract only after that run.
