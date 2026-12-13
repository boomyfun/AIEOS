# DEF-0210: A pinned Resume Check change fails every replayed record until a historical-engine loader exists

- Status: done
- Opened: 2026-12-11 (decisions D-10185 and D-10186)
- Deferred by: decision agent (A41, A51), D-10185 and D-10186
- Decision group: A (a self-build task; any change under .github/ is its own decision under DM A66)
- Blocks v0.1: no (no planned v0.1 item is known to need a change of src/aieos_bootstrap/resume_check.py; this item blocks only such a change, DEF-0035's open engine points among them; if a v0.1 item comes to need one, this line becomes yes by its own decision)
- Scheduled in: before the first task that changes src/aieos_bootstrap/resume_check.py, after a decision on the loader's design

## What
src/aieos_bootstrap/decision_replay.py replays a decision.execution record only when four values are equal: the SHA-256 of the engine (src/aieos_bootstrap/resume_check.py) at the record's head_commit, the record's code_sha256, the SHA-256 of the engine at the checked commit, and one of the accepted pins (:19-25; the code is :442-463). An engine at head_commit that differs from the checked tree's fails with "engine at head_commit differs from the checked tree's engine; no historical-engine loader (erratum E1)" (:460-461). The module states the limit itself (:117-118, and in its printed limits, :203). The INV-010 replay step of .github/workflows/aieos-checks.yml (:882-920) gives the entry only the pins AIEOS_PINNED_RESUME_CHECK and AIEOS_PINNED_RESUME_CHECK_PREVIOUS (:900, :916), so a previous pin lets an old record past the code_sha256 check but not past the check of the engine at the checked commit. At commit 4fbbbcca (2026-12-11), .aieos/events.jsonl holds 20 decision.execution lines, 18 of them with a code_sha256 (:13 to :136), and all 18 carry one value, the current pin b03c0b8a.

Wanted: a way for the replay to run, for a record written under an older engine, the engine that the record names (a historical-engine loader), within the module's rule that the engine is reached by a plain import statement with no exec, compile or importlib (:19-21), and with the bytes that run tied to the record's code_sha256 as the command line ties them now (:26-29). It is a design question first.

If this is not done: any change of resume_check.py, a fix or an upgrade, fails the INV-010 replay of every replayed record at its landing and at every later push, so the Resume Check cannot be fixed; DEF-0035's open points R2 b, R2 c, R2 d (with R5 F5), R5 F3, R4 and R3 wait on it.

## Why deferred
Found by the decision agent's reading at D-10185, while a task for DEF-0035 R2 c and R2 d as a pinned upgrade was being drafted; the loader is a design larger than one clean-up task, and planning it is its own decision (D-10185, option (c)).

## Resume when
A task must change src/aieos_bootstrap/resume_check.py, or a decision plans the loader's design.

## Depends on
Erratum E1 of the replay (decision D-6325, cited at decision_replay.py :19). Related: DEF-0035; DEF-0137.

## Log
- 2026-12-11: opened, in the records commit of decisions D-10185 and D-10186; DEF-0035's open engine points wait on it.
- 2026-12-13 (session a8e50aac; TASK-291 accepted as built, D-10494; landed D-10496, main at the tip 6a1b1ccb71ecf51e0ea2c5f0065afefc811ac9bb; decided by: decision agent (A41, A51), D-10494, D-10497): closed as done: the historical-engine loader exists (design A of D-10443: a repeatable flag, a literal table, a byte-identical copy of the pinned engine under src/aieos_bootstrap/engines, a start gate, a watched load); the trial showed the simulated A4 run replays all 19 replayable records and fails the 18 execution records without the flag; the ten mutant families were all killed; the known limit of the old integration module's closeness to the 110 s cap is named. Not covered: a historical record's inputs are still built by the checked tree's readers, which call the present engine's helpers; see DEF-0221.
