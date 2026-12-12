# DEF-0213: a hand-edited, form-valid task.submitted line of the event log suppresses the unfenced-write observation of its commit

- Status: open
- Opened: 2026-12-12 (rule 19 B5a; decisions D-10250 and D-10254)
- Deferred by: decision agent (A41, A51), D-10254 (class (c))
- Decision group: A (a change of src/aieos_bootstrap/recovery.py or records.py, class high)
- Blocks v0.1: yes (rule 19 B5a (c): the event log and its reconciliation are checks of the product; a wrong reconcile result lets an unfenced write pass unrecorded)
- Scheduled in: after the next task contract's order is set in the planning request of rule 18 B3 (one of four (c) defects); rule 19 B5a (c)

## What
- Verified by run (t286b/repro_F1.py): REPRO F1: WRONG check_log finds nothing in the edited line (commit now cccccccccccccccccccccccccccccccccccccccc); reconcile on it gives 0 events and findings [], while the same commit on an empty log gives 1 event(s).
- The log is a file that nothing shows to be append-only (eventlog.py :19-21); records.check_log checks the form only (no hash chain, no event-id-to-content check); recovery._submissions trusts every first task.submitted line (recovery.py :208-215) and reconcile skips a commit that such a line names (:269-270), so a line edited to name another commit suppresses that commit's observation. The truncation trigger of the claim (a log cut at a line boundary is a valid shorter log) is not scripted.
- The trigger needs a hand edit of .aieos/events.jsonl, which is committable (.gitignore :2 ignores only .aieos/local/).

## Why deferred
Found by a read-only review and verified by run after TASK-286; it is not TASK-286's.

## Resume when
A task contract that makes the log tamper-evident (specification 1 section 10 point 3) or that ties a submission to its lease by a core record, with DEF-0214's specification revision.

## Depends on
Nothing.

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (tamper|append-only|hand edit|by hand|task\.submitted|unfenced; case-insensitive; count mode): 30 occurrences in 24 files (DEF-0003, 0030, 0032, 0039, 0040, 0041, 0044, 0051, 0059, 0062, 0063, 0095, 0097, 0113, 0115, 0135, 0147, 0149, 0151, 0157, 0175, 0176, 0179, 0181). Read: DEF-0157 (half-written multi-append: a different condition), DEF-0051 (done), DEF-0030, DEF-0149. None names a hand-edited task.submitted line as a condition; the others were not read whole and are listed as candidates.

## Log
- 2026-12-12: opened (rule 19 B5a (c); D-10254).
- 2026-12-12 (session a8e50aac; TASK-289 accepted as built, D-10391; landed D-10393): partly done; stays open with 'Blocks v0.1: yes' (rule 18 B1: an open item is never turned into an accepted limit; lowering 'Blocks v0.1' needs its own decision). Done by TASK-289 (recovery.reconcile, src/aieos_bootstrap/recovery.py :251-270 at the task commit): a first task.submitted line that names a given commit whose trailer gives no fence, another task, another token or a trailer finding is reported by one step 2 finding and names nothing, so the commit is judged by step 1 (M1 to M4 and M6 killed; test_an_event_naming_a_commit_without_a_fence_is_reported has the shape of REPRO F1). Remaining: a form-valid line, edited or added, whose task and token copy the named commit's own trailer still names it, so a fenced commit under an expired or lost lease loses its observation with no finding (TASK-289 R2 F1; the repro run of D-10390, cases B and F, gave no event and no finding where cases A and E gave one record.added); a cut log gives a compensating task.submitted when a held, unexpired lease of that task and token exists (R1 F1; case C); startup._submissions releases every held lease whose (task, token) any logged task.submitted carries, including a line that recovery reports as disagreeing (startup.py :230-239, :335-350; R1 F2). A pusher can write both the log and the trailer, so no change inside reconcile can tell an added line from a genuine one. 'Resume when' is changed by this commit (D-10391 C-B R2); the docstring's statement of these limits is in DEF-0219 (docs/runs/TASK-289-acceptance.md).
