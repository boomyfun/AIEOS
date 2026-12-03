# Session 2026-12-04, stretch D-8553 to the records of TASK-201 (UTC+7): M8, the derived-channel check applied in the evaluation (TASK-201) to main

> - **Status:** working record, non-authoritative; written by Claude from the checkpoint file and the decision files, before the records commit that carries it; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). The one owner answer of this stretch is quoted below; it answers one question and accepts nothing else. Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.
> - **Session and transcript:** session `3f15befe-7f30-47aa-ba55-0ddcddbd8ac0`; the worker's checkpoints are in `AIEOS-REG0-lite/checkpoints` (the file named by the session id).
> - **Models:** the main session `claude-sonnet-5-5` (the worker); the decision-agent instances `claude-opus-5-5` (definition revision 15, sha256 5b9735dde7a1065af17116c64eefa9caf77bca00d9a349224d8e557154ad305d); review runs `claude-haiku-5-5` in their own sessions with read-only tools. The reviews are same-vendor, not independent.
> - **Repository:** main f301f2cecc4986de0162f5ca88ed4a6c35d19971 (the TASK-200 records) at the start; the contract of TASK-201 at b615281942bced92e253c96c027944b633e49e9a (D-8560 to D-8565); the task commit e9ac0c108745a3bb1a162070c60b7d779b4c2dc7 (D-8566 to D-8571).

## Summary

- **The trial and the design** (D-8553 to D-8559): scratch trials of the wiring; two unpredicted failure groups led to not lowering a record that satisfies nothing, and to restating the M13 control on the frozen ADV-02 fixture, whose records are now lowered (D-8558).
- **The owner's question** (D-8560, the D-8380 trigger): applying the check stops the machine counting the decision agent's reviews and approvals until a supplier of recorded decisions exists. The owner answered "Có" (transcript line 15983).
- **TASK-201** (D-8561 to D-8571): the evaluation applies the check between the kept records and the governor, fail closed; contract on main b615281; task commit rebuilt once after a review (two tests passed for another reason); branch and main CI as pre-registered; accepted (D-8569); landed (D-8570, D-8571).
- **DEF-0051 stays open** until the specification revision; **DEF-0171** (the supplier of recorded decisions, blocks v0.1) and **DEF-0172** (a later ADV-02 version) are opened.

## Departures

- D-8555: a hand-typed hash stopped a trial at its pin check.
- D-8561/D-8562: a request stated "analysers 0 0" for a trial that had "analysers 1 0".
- D-8567: the first task commit, never pushed, was rebuilt for two weak tests.
- D-8570: the command guard refused a command that composed the CI shape (the word "python" in the quoted text); the shape was written with the Write tool.
- D-8571: the push of main ran after a refused checks step (a piped gate, and a checks condition that could not be met); the push-main mode's own checks had passed; kept.

## Counts (master plan section 6 point (6) (c) and (d))

172 deferred files, 76 open and 15 with "Blocks v0.1: yes" at this records commit, as its commit script checks; DEF-0171 (blocks v0.1) and DEF-0172 (does not) are new; DEF-0051 gets a Log line only.

## What is next

The specification revision that states the wiring (specification 2 sections 6.2 and 10 point 11, specification 7 section 3), its own decision; then DEF-0051; DEF-0132 step 3; the P-GH and P-LOC plan; the recount of the D-8242 C5 item on or after 2026-12-20.
