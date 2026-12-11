# DEF-0213: a hand-edited, form-valid task.submitted line of the event log suppresses the unfenced-write observation of its commit

- Status: open
- Opened: 2026-12-12 (rule 19 B5a; decisions D-10250 and D-10254)
- Deferred by: decision agent (A41, A51), D-10254 (class (c))
- Decision group: A (a change of src/aieos_bootstrap/recovery.py or records.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c): the event log and its reconciliation are checks of the product; a wrong reconcile result lets an unfenced write pass unrecorded)
- Scheduled in: after the next task contract's order is set in the planning request of rule 18 B3 (one of four (c) defects); rule 19 B5a (c)

## What
- Verified by run (t286b/repro_F1.py): REPRO F1: WRONG check_log finds nothing in the edited line (commit now cccccccccccccccccccccccccccccccccccccccc); reconcile on it gives 0 events and findings [], while the same commit on an empty log gives 1 event(s).
- The log is a file that nothing shows to be append-only (eventlog.py :19-21); records.check_log checks the form only (no hash chain, no event-id-to-content check); recovery._submissions trusts every first task.submitted line (recovery.py :208-215) and reconcile skips a commit that such a line names (:269-270), so a line edited to name another commit suppresses that commit's observation. The truncation trigger of the claim (a log cut at a line boundary is a valid shorter log) is not scripted.
- The trigger needs a hand edit of .aieos/events.jsonl, which is committable (.gitignore :2 ignores only .aieos/local/).

## Why deferred
Found by a read-only review and verified by run after TASK-286; it is not TASK-286's.

## Resume when
At a task contract that makes the log tamper-evident or makes recovery check a submission against Git (rule 19 B5a (c)).

## Depends on
Nothing.

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (tamper|append-only|hand edit|by hand|task\.submitted|unfenced; case-insensitive; count mode): 30 occurrences in 24 files (DEF-0003, 0030, 0032, 0039, 0040, 0041, 0044, 0051, 0059, 0062, 0063, 0095, 0097, 0113, 0115, 0135, 0147, 0149, 0151, 0157, 0175, 0176, 0179, 0181). Read: DEF-0157 (half-written multi-append: a different condition), DEF-0051 (done), DEF-0030, DEF-0149. None names a hand-edited task.submitted line as a condition; the others were not read whole and are listed as candidates.

## Log
- 2026-12-12: opened (rule 19 B5a (c); D-10254).
