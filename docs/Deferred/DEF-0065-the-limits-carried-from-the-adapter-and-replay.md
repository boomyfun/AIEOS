# DEF-0065: the limits carried from TASK-051 (the adapter–core interface and the replay adapter)

- Status: open
- Opened: 2026-10-16 (decision D-997)
- Deferred by: decision agent (A41), D-997 (TASK-051's acceptance), with D-996's findings F1 to F3.
- Decision group: A (limits of an accepted task, carried for later tasks).
- Blocks v0.1: no (a non-blocking review finding or limit of an accepted task)
- Scheduled in: v0.2 or later (concept section 16)

## What
- **F-a** (D-988): the repository has no project-state directory yet, so the replay's empty-log rule cannot tell a fresh scratch root from the self-build's own root before its first event; replay has no caller, and a caller must give a fresh root.
- **D2 with F1** (D-991, D-996): a start refused by the core leaves its session row open; when the grant itself raised, whether a lease was granted is unknown, so a lease may stay held until it expires (the lease's expiry is the fallback, specification 5 §11 point 10).
- **F2** (D-996): the adapter's fencing_token check is stricter than AC1's "a mapping or None" (exactly {epoch: a non-empty text, counter: an int at least 0}), a reading.
- **F3** (D-996): the AST-only "no token compared" test (D11) has a limited reach.
- No observed read-set call (specification 5 §7; the record keys are for specification 2's next revision, §11 points 3 and 4); the violation call is TASK-052's.
- Abnormal ends beyond the lease's expiry not handled (§11 point 10); the lease's write-set neither passed nor enforced; the token taken from the grant, not the document (M2 of D-983); a run against the real writer's files not tested; `__all__` does not name adapter or replay.

## Resume when
- A task that gives replay a caller (F-a); specification 2's next revision (the observation call); or a task on abnormal session ends.

## Log
- 2026-10-16: opened (D-997).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass A batch 2, decision D-5265): read in full; the event 'specification 2's next revision (the observation call)' occurred: `git show 6df1100` (specification 2 revision 6, 2026-10-18) says it answers specification 5 section 11 points 3 and 4 and adds the observed read-set record, two days after the item was opened; whether any code makes the observation call is not shown by that commit; replay.py and adapter.py are unchanged since TASK-102; all What points remain open except the record keys of the fifth bullet. State: open; Blocks v0.1: no (a non-blocking review finding or limit of an accepted task); Scheduled in: M8, the adapter, violation-path and Claude Code hook fix task (adapter, replay, violation, claude_code, claude_code_channel, claude_code_reads, claude_code_shell_allow, claude_code_read_hook, claude_code_store, claude_code_pretool_hook, task_contract, session_violation, mcp_server), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485, D-7487): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a). Status and Resume when unchanged.
- 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision agent (A41, A51), D-12088 and D-12098): two of its three events have come. Specification 2 states the observed read-set since its revision 6, and the reads are gathered by the read hook through the writer (claude_code_read_hook.py :176), not by a call of the adapter; so that bullet is answered in another way. replay.py has one caller in src, conformance.py (:1217), which runs made-up cases on a store in memory; no caller gives it the root of a project, so F-a has not come. Left: F-a; D2 with F1, a session row that stays open when a start is refused or its grant raises, with the lease held until it expires; F2 and F3, two readings that harm nothing; and the ends of a session that nobody ends. This last one is answered in part already: the next start writes the records of a gone session (launcher.py, step 1a, TASK-090), and `aieos end` closes one; what is left is the row that stays open and the lease held until it expires. Real events in the place of "the next revision": F-a with task 8 of piece B, the replay of another project's records, if it uses replay.py; D2 with F1 and the unended sessions with the first contract of piece C that launches a session, which takes them or says why not; F2 and F3 with the next change of adapter.py. Status and Blocks v0.1 are unchanged.
