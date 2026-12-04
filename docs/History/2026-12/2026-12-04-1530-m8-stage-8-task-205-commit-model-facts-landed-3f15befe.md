# Session 2026-12-04, stretch D-8643 to the records of TASK-205 (UTC+7): M8, the commit-model facts (TASK-205, DEF-0175 task 1) to main

> - **Status:** working record, non-authoritative; written by Claude from the checkpoint file and the decision files, before the records commit that carries it; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). The owner gave no new decision in this stretch (only the instruction to keep working without stopping). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.
> - **Session and transcript:** session `3f15befe-7f30-47aa-ba55-0ddcddbd8ac0`; the worker's checkpoints are in `AIEOS-REG0-lite/checkpoints` (the file named by the session id).
> - **Models:** the main session `claude-sonnet-5-5` (the worker); the decision-agent instances `claude-opus-5-5` (definition revision 15, sha256 5b9735dde7a1065af17116c64eefa9caf77bca00d9a349224d8e557154ad305d); review runs `claude-haiku-5-5` in their own sessions with read-only tools. The reviews are same-vendor, not independent.
> - **Repository:** main 75d789edd809b6761bf8faac6711c4a2010160f3 (specification revision 21) to a2a14ec90ca6bdde22e96589e2b40f02d49576e5 (the contract of TASK-205), e3fadab2ffd764a7f9025df349b1f7855d396391 (its version 2) and 98a2991afee95ee700ce1ebe2660723f9009e9d0 (the task commit).

## Summary

- **TASK-205** (D-8643 to D-8677): the record checker accepts requested_model on a task.submitted that is not compensating, submit and the capture step pass it on, and the facts builder gives commit_models, one model per commit. Nothing passes it yet. Accepted (D-8675), landed (D-8677; main runs 47297337346 and 47297337314). DEF-0175 stays open: task 2 (the launcher and the starter) is next.

## Departures

- D-8647/D-8648: before the contract, the committed rows F109 to F111 of the revision 21 records did not match the approved text (a dropped space) and I had reported no departure; fixed by a second commit.
- D-8652/D-8653 and D-8655/D-8656: the owner's guard refused a command of mine holding a here-document, then a search whose text held the same two characters, then an approved run with a time limit above 110 seconds inside a command (my own error in the request); each was replaced by another approach.
- D-8664: a slice tag already used by an earlier trial stopped a base-test run before any test.
- D-8666/D-8667: the first task commit (ac8f41b4) failed the CI unit_test step on Linux: a new test used the path C:/root-205, absolute only on Windows. Contract version 2 and a second task commit followed; ac8f41b4 stays on the branch task/TASK-205.
- D-8668/D-8669: the version 2 contract review found that a statement of mine about the pathological str subclass was false (D-8665 had cited it); corrected in the contract.
- D-8671: the owner's text-block hook refused a read call that had a sentence of mine before it.
- D-8676: the owner's guard refused a Bash write of the main CI shape, whose text named a Python version.

## Counts (master plan section 6 point (6) (c) and (d))

177 deferred files, 80 open and 18 with "Blocks v0.1: yes" at this records commit, as its commit script checks; DEF-0175 gets a Log line and stays open.

## What is next

DEF-0175 task 2 (the starter passes the pinned model; the runtime pin of DEF-0177; then a launched trial, which needs the owner's money yes); DEF-0174; DEF-0176; DEF-0132 step 3; the P-GH and P-LOC plan; the recount of the D-8242 C5 item on or after 2026-12-20; the carried points of the next specification revision.
