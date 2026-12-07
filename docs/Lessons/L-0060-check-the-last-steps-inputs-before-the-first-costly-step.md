# L-0060: Check the last step's inputs before the first costly step

Rule: Before the first paid or public step of a run, feed every input that the last step will read to that step's own reading function, or state in the request which input cannot be checked yet and check it the moment it exists.

- Status: active
- Category: verification
- Binding: record only. Related: L-0043, L-0059; decisions D-9353, D-9354, D-9357; DEF-0192.

## Pattern
The order of a run was followed step by step, each step checked against its own rules, while the inputs of the final evaluation were taken as given: a record said a decision-matrix row gives each document its version, and a copy of "the CI data" was approved without asking which form the reader accepts.

## Occurrences
- 2026-12-07 (../History/2026-12/2026-12-07-2355-m8-fourth-real-run-ended-with-no-evaluation-3f15befe.md, session 3f15befe; mine, and the decision agent's by its own statements in D-9354 and D-9357): the fourth real run's evaluation refused twice, first on the saved CI data's file names, then on rows F128 and F129, which name no revision. Two launches, two task-branch CI runs and four reviews had been spent.

## Why it happens
The evaluation is the one step that reads all the inputs, and it comes last. A script that counts six files, or a record that says a row gives a version, looks like a check.

## Prevention and detection
- At the pre-run record: run the intent mapper on the planned documents and rows.
- At the CI save: read the saved files with the intake's own function.
- A check that counts files is not a check of their form.
