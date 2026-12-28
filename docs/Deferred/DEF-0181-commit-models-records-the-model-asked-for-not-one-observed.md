# DEF-0181: commit_models records the model the launcher asked for, not one that was observed

- Status: open
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-1200-m8-stage-8-def-0175-closed-the-commit-model-check-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8913 and the decision that approves the records commit
- Decision group: A (a design of an observed fact, if any; the notes carried below)
- Blocks v0.1: no (the standing of a review that rests on it stays advisory, D-8644 M3 and A31)
- Scheduled in: v0.2 or later (concept section 16): it needs a fact of the serving model that the runtime does not give

## What
commit_models (derived_facts.py) names, for a commit of a launched session, the model the launcher asked the runtime for (task.submitted requested_model, D-8644). Nothing observes which model did the work. Rule (D) of the derived-channel check compares an other_model_review's models.implementer with that name, so a review is kept on the requested model, not an observed one.

Also carried from DEF-0175's Log (not fixed): the points of the entries of 2026-12-04 for TASK-205, TASK-206 and TASK-207 (among them: sentences of specifications 1, 2 and 7 that say the part is not built; the reason texts of check (D) saying "the model that made the commit"; test gaps named there; TASK-207 stays READY with no command to close it), and the D-8770 C6 scratch note of the TASK-209 entry.

If this is not done: a runtime that served another model than asked would leave a review judged against a wrong implementer, and the stale specification sentences stay.

## Why deferred
Observing the serving model needs its own design; the carried points are wording and test gaps for the next specification revision or a later change of those files.

## Resume when
At the next specification revision (the carried sentences), or when a runtime fact of the serving model can be read.

## Depends on
DEF-0175 (closed); D-8644; specification 2 section 10 point 11 (D).

## Log
- 2026-12-05: opened, in the records commit that closes DEF-0175.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "M8 or later, to be reviewed at the M8 exit review"). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11896): the carried sentences that called `requested_model` not built are done: specification 1 revision 13 (section 5.1, section 10 point 13) and specification 2 revision 54 (section 6.3, section 10 point 11 (D), and the list in point 11 of the facts that nothing supplies); specification 7 says "built" since its revision 38. Left, among others (the Log entries of 2026-12-04 in DEF-0175 hold the whole list): the reason texts of check (D) (derived_channel.py :288, :290); the test gaps named in the Log of DEF-0175, except the one of two commits in one task (tests/unit/test_commit_models.py :61); TASK-207, which stays READY; the D-8770 C6 scratch note. The docstring notes of the same Log entries were not read again. Specification 4 :61 cites specification 2 :293 for rule (D), which stands at :294; that was so before this change and waits for the next revision of specification 4. And the item itself: no fact names the model that served. Status, Blocks v0.1, Scheduled in and Resume when are unchanged.
