# DEF-0158: the product's controls against deferred-work growth

- Status: open
- Opened: 2026-11-27 (session 228f426b; D-7444)
- Deferred by: decision agent D-7444 (the order: after TASK-164 and the second real run); the requirement is the owner's (DM A83), quoted: "Không, vào bản đầu" (session 228f426b, transcript :37288)
- Decision group: A for the content and design under A51 and the specifications (docs/specs is risk rule R6); B for a concept erratum
- Blocks v0.1: yes (the owner's answer puts it in the first release, DM A83)
- Scheduled in: M8, the deferred-work controls task, its specification revision first, after TASK-164 and the second real run

## What

The owner's requirement and answer (DM A83): the product must have controls against deferred-work growth, and they are part of v0.1. At main 8fc9c16f a search of AIEOS-concept.md for deferred, backlog, technical debt and the Vietnamese word for put off found only line 999 (a feature put off); the hits in docs/specs are the records folder docs/Deferred and single deferred features. Other wordings are not excluded. No concept erratum is made; whether a concept erratum lists this item is the owner's, asked at the M8 exit review at the latest (DM A83).

## Options (Claude's proposal, not a design)

1. A deferred item is a record of the core in the event log: what, the event that makes it due, the task or milestone that resolves it, whether it blocks the release, state.
2. Intake: an item is accepted only with those fields; a finding may instead be recorded as an accepted limit of its task, counted and listed.
3. Touch: when a task's write set meets a path an open item names, the core puts the item into the Work Order and asks for its state at acceptance.
4. Closing needs evidence bound to a commit; an agent's claim does not close an item.
5. Flow limit: a configurable limit on the rise of open items over a batch of accepted tasks, with a default.
6. Release gate: no release is reported done while a blocking item is open.
7. `aieos status` shows opened, closed, open and blocking.

## Why deferred

The specification does not exist, and TASK-164 and the second real run, which are on the path of the v0.1 exit criterion, come first; the self-build uses the rule of master plan section 6 point (6) before the design is fixed.

## Resume when

The second real run is closed.

## Depends on

DM A83; master plan section 6 point (6) (revision 10); TASK-164.

## Log

- 2026-11-27: opened (session 228f426b; D-7443, D-7444).
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9471 to D-9475): taken up (its Resume when had passed). Specification 2 and specification 7 revision 26 (DM F136, F137) describe step 1: the record key `deferred_item`, the command `aieos defer` and the numbers in `aieos status`; nothing is built. Next: the record checker's task. The entry into a Work Order and the limit on the rise of open items stay to be specified. Status unchanged.
- 2026-12-08 (session 3f15befe; TASK-245, accepted by D-9481; decided by: decision agent (A41, A51)): the record checker accepts the key `deferred_item` and refuses a record carrying it whose own form is not that of specification 2 section 6.2; the envelope (a fencing token, the event type) is not looked at. No command writes the key and nothing reads an item's state yet. Owed to the next steps: the item reader ignores a record whose envelope has a fencing token; specification 2's row says so and drops "not built" for the checker at its next revision. Status unchanged.
- 2026-12-08 (session 3f15befe; TASK-246, accepted by D-9492; decided by: decision agent (A41, A51)): a pure function reads the deferred items of a log, their states, numbers and findings; no command calls it. Open for specification 2's next revision, to be settled before any command calls the function: whether the evidence that closes an item must come from a record without a fencing token and without checker findings. Owed at the module's next change: guards for ids that are not strings, a test of the event-type filter on evidence, and the docstring. Status unchanged.
- 2026-12-08 (session 3f15befe; TASK-248, commit 3d333c1921eb1061375a3a236c03a3ebc13dc38c, docs/runs/TASK-248-acceptance.md; decided by: decision agent (A41, A51), D-9518): built: the reader closes an item only on a checked record added by record.added (specification 2 revision 28, DM F139) and raises nothing on ids and types that are not strings. Not built: the aieos defer commands, the status lines, the Work Order touch and the flow limit. Owed at the module's next change: a test with an unhashable record_id.
- 2026-12-08 (session 3f15befe; TASK-252, commit c8f0fcdf61faebdda2432d5c0b3b3695a25454c4, docs/runs/TASK-252-acceptance.md; decided by: decision agent (A41, A51), D-9561): built: the recorder of deferred items appends an opening, an accepted limit, a drop or a closing after checking the log, the record's form, that its record_id is new and the state as the reader gives it. Not built: the aieos defer command line and list, the status lines, the Work Order touch and the flow limit. A record written to the log outside the recorder that takes an item's record_id can leave an item that the recorder can no longer open, drop or close; specification 7 section 3's next revision is to say how such an item is ended. Owed at deferred_items' next change: a test with an unhashable record_id.
- 2026-12-08 (session 3f15befe; TASK-255, commit 1ba6dd9ac1de28bbe44d7d748552e820fb85f80c, docs/runs/TASK-255-acceptance.md; decided by: decision agent (A41, A51), D-9593): built: the writing commands of `aieos defer` (open, limit, drop, close) as one module, defer_command.run, from a command line to an exit code and its text, over the recorder; refused inside a runtime; no entry and no change to cli.py. Not built: the entry of the CLI (adding "defer" to COMMANDS changes tests that the base pins), `aieos defer list`, the status numbers, the Work Order touch, the flow limit, and the specification 7 revision that says how an item whose record_id was taken outside the recorder is ended. Limits (8) to (15) of the acceptance: --commit is refused by the recorder as exit 1, not at the parse as exit 2. Owed at deferred_items' next change: a test with an unhashable record_id.
- 2026-12-09 (session a8e50aac; TASK-262, task commit 7032542d772484c0089680b53553d17fb0d07733, accepted at D-9776 after the review D-9775, docs/runs/TASK-262-acceptance.md, the CI runs of the task branch and of main in that record; decided by: decision agent (A41, A51), D-9776): built: `aieos defer list` as `list --root <path> [--json]` in defer_command.run: it writes nothing, reads no clock and is not refused inside a runtime; it checks the log with records.check_log, reads the items with deferred_items.read_items and prints the open items (id, title, resume_when, resolve_in, blocking or not), the accepted limits (id, title, task) and the dropped items (id, title, blocking or not), one per line in the log's order of the openings, with --json as one line; closed items are not listed. Not built: the entry of the CLI (adding "defer" to COMMANDS in cli.py changes tests that the base pins), the status numbers, the Work Order touch, the flow limit, and the specification 7 revision that says how an item whose record_id was taken outside the recorder is ended. Limits (a) to (i) of the acceptance record: closed items are not listed; in the text form U+0085, U+2028 and U+2029 stay raw so that str.splitlines() splits an item (candidate follow-up: escape only those code points, not ensure_ascii=True); whole-text findings print as "line 0"; the order is the reader's dict order and is pinned only for open items; coverage gaps for the next change of the module. Status unchanged.
