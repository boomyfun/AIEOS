# L-0019: An erratum cannot widen a write-set

Rule: An erratum cannot add write-set paths: G0 reads the write-set only from the commit that adds the contract; a wider write-set needs a new contract (D-776).

- Status: active
- Category: verification
- Binding: record only. Related: decisions D-359 (G0 reads a contract only where it is added), D-774, D-776 (C5); L-0004 (check before showing).

## Pattern
A contract conflict found during the code is fixed by an erratum that adds paths to the write-set, and the task's commit then touches paths that G0 scope does not see in the contract.

## Occurrences
One in session 2026-10-15-0830 (../History/2026-10/2026-10-15-0830-the-benchmark-workflow-accepted-and-on-main.md):
- **2026-10-15 (D-774 to D-776).** Erratum E2 to TASK-038 added two earlier tests to its write-set; the first task commit 7c6596a0 failed CI run 255 only in G0 scope ("path outside the write-set" for both); TASK-039's contract, with E1 and E2 written into its text, superseded TASK-038.

One in session 2026-10-23-1555 (../History/2026-10/2026-10-23-1555-the-pages-d1960-to-d1964-task-076-landed-specification-2-revision-9-and-m5s-exit.md):
- **2026-10-23 (D-1979).** The missed R8 pin of TASK-075 (L-0026) needed `tests/unit/test_writer.py` in the write-set; G0 reads the contract only at its adding commit 6eb56b29, so TASK-076's contract, with TASK-075's content and the wider write-set, superseded TASK-075 before any code commit.
- **2026-10-31 (../History/2026-10/2026-10-31-1018-m8-stage-8-task-107-the-shared-resolution-of-a-task-contract-s-path.md, D-4036, D-4037).** A contract revision (v2 of TASK-105 with the fifteenth path) could not widen the write set, because G0 reads only the commit that added the contract; the task restarted under a new id, TASK-107, and TASK-105's contract stays on main, never run.

Two in session 2026-11-29 (../History/2026-11/2026-11-29-0620-m8-stage-8-task-181-b2-1-accepted-and-landed-three-items-closed-228f426b.md), where a contract that had to name other paths was met by a new contract:
- **2026-11-29 (D-7981, D-7982).** TASK-179 needed tests/unit/test_adapter.py in its write set; a contract revision was first ruled, which G0 cannot read; TASK-180 superseded TASK-179 before any task commit.
- **2026-11-29 (D-7993).** TASK-180's AC6 put its test in a new module whose import of tempfile the CI's deterministic_rule step refuses, found only by its task CI; TASK-181 superseded it with the test in an allowed module.

One more in session 2026-11-29 (../History/2026-11/2026-11-29-0940-m8-stage-8-task-183-b2-2-accepted-and-landed-def-0041-closed-228f426b.md):
- **2026-11-29 (D-8015).** TASK-182's criterion changed a sentence of writer.py that a test outside its write set pins; found before any task work, after the contract was on main; TASK-183 superseded it with that test file in the write set. A run of the whole suite on a trial copy, before drafting, would have shown it.
- 2026-12-03 (session 3f15befe; TASK-198; D-8508; mine): my search of the tests before a change of records.py looked only for the record-key names; two tests pin the module's import list, and a new local import broke them in the trial. Search the tests also for the module's import and source pins, and run the whole suite on a copy before a contract names the change.
- 2026-12-03 (session 3f15befe; TASK-199; D-8522; mine): a new module's docstring named another module (the derived-channel check) by its file name, and a test that forbids any other source module to name it failed in the first trial. Search the tests also for pins that forbid a name to appear, before a new module's text is written.
- 2026-12-05 (session 3f15befe; TASK-216; D-8925; mine): my search for copied test helpers did not search for all the names (the Capability Boundaries ones), so the analysis listed four modules where seven carry copies; the new drift test failed on its first run and showed it. Search for every name the change covers, over all test folders.
- 2026-12-21 (session a8e50aac; TASK-319 and TASK-320; D-11151, D-11177 and D-11180): TASK-319's design D9 named the pins of two export tests only. Its code stage found that tests/unit/test_export_governor.py :48 also pins FULL_REFERENCE_SHA256 and ties it to test_export_reference's, and that file lay outside TASK-319's write set. A version 2 of the contract could not widen the write set, because G0 reads only the commit that adds the contract (D-11151), so the contract TASK-320 superseded TASK-319 before any task commit; TASK-319.yaml stays on main, superseded and never run. Before a contract moves a pinned value, Grep every test file for that value, not only for the names of the files that hold it.

## Why it happens
An erratum is a recorded reading of a contract; the CI's G0 step reads the contract's bytes at the commit that added them, and no erratum reaches it.

## Prevention and detection
- Before an erratum, check whether it changes what G0 reads (the write-set, the forbidden list, the base); if it does, a new contract is needed.
- Run G0's own parse and scope logic locally over the contract and the planned paths (tools/g0_local39.py in session d8eb2eb5) before the first push.
- 2026-12-03 (../History/2026-12/2026-12-03-0800-m8-stage-8-task-195-the-ci-run-producer-landed-def-0051-task-2-step-one-done-bd47a24b.md, session bd47a24b; TASK-194 and TASK-195, D-8391 and D-8392; mine): a contract whose write set missed a test file: I searched the tests for the NAMES of the changed files and not for the STRING that the change adds (ci_run), so the TASK-194 contract missed tests/unit/test_records_session_claims.py, whose three tests pin the absence of ci_run; the run of all unit tests on a scratch clone with the change made found it before any task commit, and, an erratum being unable to widen a write set, the contract TASK-195 superseded it (D-8391, D-8392). Before drafting a contract for a change that adds or removes a key, grep every test file for the key and run the whole unit, integration and property suites on a trial copy.
- 2026-12-04 (../History/2026-12/2026-12-04-0705-m8-stage-8-task-203-held-decisions-resolved-by-the-evaluation-landed-3f15befe.md, session 3f15befe; D-8609 and D-8610; mine): TASK-203 changed the form of a fact (held_decisions from texts to mappings); I asked for base tests with no failure without running the base tests against the draft, so nine failed and the chain stopped; when a form changes, run the base tests on the trial tree and pin the predicted failures.
- 2026-12-04 (../History/2026-12/2026-12-04-1115-m8-stage-8-task-204-the-command-decision-record-landed-3f15befe.md, session 3f15befe; the TASK-204 trials; mine): I piped the search for test pins to head and missed pinned import and command lists, so a trial failed four tests; read the whole result of a search for pins.
- 2026-12-27 (session a8e50aac; TASK-362 and TASK-363; D-11764; mine): TASK-362's write set missed the two test files that pin lines of the collect step, which the task changes, and one of its criteria asked for a test that the CI's rule step refuses under tests; a later version cannot widen a write set, so TASK-363 superseded TASK-362 before any task commit. Before a contract names a change to a workflow step, search every test file for the lines of that step.
