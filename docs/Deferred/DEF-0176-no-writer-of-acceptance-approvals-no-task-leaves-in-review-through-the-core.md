# DEF-0176: no writer of acceptance approvals: no task leaves IN_REVIEW through the core

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-1130-m8-stage-8-the-def-0171-review-def-0175-and-def-0176-opened-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8639 and the decision that approves the records commit
- Decision group: A (a design; a writer of acceptance-kind approvals also falls under the D-8380 owner trigger)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, before the exit review

## What
The governor lets a task leave IN_REVIEW only by an approval whose approval_binding is of kind acceptance and names the task's content hash. Rule (A) of the derived-channel check looks for that hash among the recorded acceptances, which nothing supplies, so such a record is lowered whoever wrote it, and no module of src writes one (found by search on 2026-12-04).

If this is not done: a task that needs the approval is accepted only outside the core.

## Why deferred
D-8583 left acceptance bindings out of the v0.1 answer of DEF-0171; whether v0.1 needs this path is this item's analysis.

## Resume when
After the records commit that opens it.

## Depends on
Specification 2 section 10 point 11 (A); governor specification section 5; D-8380, D-8583; DEF-0171.

## Log
- 2026-12-04: opened, in the records commit of the DEF-0171 review.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8983, D-8985 and the decision that approves this records commit): DEF-0171 is closed; acceptance-kind approvals, which its text also named, are held here (derived_facts.py supplies no acceptances).
- 2026-12-07 (session 3f15befe; decided by: decision agent (A41, A51), D-9385 to D-9389 and the decision that approves this records commit): v0.1 needs this path. Specification 2 revision 23 and specification 7 revision 24 (rows F131, F132; main 9f193261) design `aieos accept`, which records a delegated acceptance of the decision agent that rests on a held decision, with the key `held_acceptance`; not built. Order of the build: the record checker accepts the key first, then the supplier of acceptances and the command. A person's acceptance recorded on the caller's word is the owner's open question, asked on 2026-12-07 and not yet answered; until the owner says yes there is no such class, and an attestation outside the machine stays a later owner question. Notes of the design reviews: the only writer of approval_binding in src is launcher.py's _approval_record (:1623), which approval_act calls; specification 1 needs no change (the record is a record.added, specification 1 line 93).
- 2026-12-07 (TASK-240, acceptance D-9400; docs/runs/TASK-240-acceptance.md): step 1 is built: the record checker accepts the key `held_acceptance`; nothing writes or reads it. Status stays open. Left for the next steps: (a) the task that adds the supplier of acceptances must drop `held_acceptance` from the copy the evaluation lowers, or that copy fails its own form; (b) before the supplier of acceptances or a command lets such a record count or writes one, the next revision of specification 2 section 6.2 removes "The bootstrap's record checker does not accept the key at this revision" and settles the recorder: the row says `recorder` names the core and that a record breaking the form is refused, and the checker does not check the recorder.
- 2026-12-07 (TASK-241, acceptance D-9418; docs/runs/TASK-241-acceptance.md): (a) and (b) of the line above are done (specification 2 revision 24, TASK-241). Step 2 is built: the supplier of acceptances; a recorded delegated acceptance can now count in an evaluation. Status stays open. Left for step 3, the command `aieos accept` (specification 7 section 3): its design says how the decision it names is tied to accepting that task, or that the machine cannot know it, since any held decision of the task resolves the record; a test runs a recorded acceptance through the governor; the next revision of specification 2 removes "not built at this revision" for the supplier.
- 2026-12-07 (TASK-242, acceptance D-9433; docs/runs/TASK-242-acceptance.md): step 3 is built: the command `aieos accept`; a test runs a recorded acceptance through the governor to ACCEPTED. Status stays open, for: (a) the specification revisions that record the build: specification 7 section 3 and specification 2 remove "not built at this revision", and say that the machine cannot know what the named decision decided and that the command reads the state at least as strictly as the evaluation; (b) three tests owed: a violation.detected event after the decision; a malformed task_content_hash or commit in the recorded decision; the evaluation run over a log holding the recorded acceptance, showing the content hash equal. The owner's question on a person's acceptance recorded on the caller's word is still unanswered; if it is still open when this item closes, it goes to its own item first.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41), D-9464): the owner withdrew "2 có" on 2026-12-07 (DM A96; transcript :134016, "Có, bỏ phần đó"): the core gets no class of acceptance for a person, and only the decision agent's acceptance is recorded. The drafts of specification revision 25 that hold a person's acceptance (D-9459 to D-9463) are not written; the next revisions of specification 2 and specification 7 replace "the owner's open question (D-9385)" with this withdrawal. Status stays open; this item no longer waits on that question.
- 2026-12-08 (TASK-244, acceptance D-9448; docs/runs/TASK-244-acceptance.md): the three tests owed from TASK-242 are added. The sentence of TASK-242's finding F3 ("at least as strict" as the evaluation) was false for the recorder as TASK-242 built it: it looked at task events only after the last decision; TASK-244 makes it refuse any task.* event other than task.submitted after the last approval. The owner answered "có" to a person's acceptance recorded on the caller's word (DM A94) and withdrew it the same day (DM A96): there is no such class. Status stays open for one thing: the revisions of specification 2 and specification 7 that record the build and the withdrawal.
