# DEF-0175: no supplier of commit_models: every other_model_review counts as agent_declared

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-1130-m8-stage-8-the-def-0171-review-def-0175-and-def-0176-opened-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8639 and the decision that approves the records commit
- Decision group: A (a design, then the tasks that build it)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, before the exit review

## What
Rule (D) of the derived-channel check (specification 2 section 10 point 11) keeps a record that carries `models` only if a commit_models fact names one model for the record's commit and it equals models.implementer. The record checker requires `models` on every other_model_review, and src/aieos_bootstrap/derived_facts.py supplies no commit_models. So every other_model_review is lowered, and the ai_review entry and the ai_review (cross-model) entry cannot be marked met through aieos evaluate (trial in the History page). The commit trailer AIEOS-Implementer is never read (specification 2); the supplier must not let the implementer name its own model.

If this is not done: tasks whose profile needs an AI review, gov-AIEOS's high and critical ones among them, are accepted only outside the core.

## Why deferred
Found by the review of DEF-0171; it needs its own design so that the fact cannot be set by the implementer.

## Resume when
After the records commit that opens it.

## Depends on
Specification 2 section 10 point 11 (D); DEF-0171; DEF-0051.

## Log
- 2026-12-04: opened, in the records commit of the DEF-0171 review.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8665, D-8673, D-8675, D-8677 and the decision that approves the records commit): TASK-205 (task 1, main 98a2991a) added requested_model and commit_models; nothing passes the key yet. Carried: no test of two commits of one task, one with a model and one without (add with task 2); a str subclass whose != or truth test raises is not refused as AC4 says (fix at the next change of submit.py); the docstring of submit.submit says only the launcher's capture step gives the key, while any caller can; step 1 of the docstring of capture_submit.py does not name the requested_model check; a whitespace-only model is accepted, and the sentences of specifications 1 and 2 revision 21 saying this part is not built and the checker refuses the key are now stale (both for the next specification revision); already false before: submit.py's docstring says no test makes a commit with an AIEOS-Fence trailer; line 1 of the contract still says "the next free id".
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8681, D-8709, D-8718, D-8719 and the decision that approves the records commit): TASK-206 (task 2, main b06e89a1) passes the model: the starter asks for claude-sonnet-5-5 with --model and the command gives the same constant to the launcher, which records it with capture and restore. No launch has run yet; the launched trial is next (A73, A93). Carried: the sentence "records it when capture and restore are given" in claude_starter.py, cli.py and launcher.py overstates (nothing is recorded when no path changed); the reason texts of check (D) in derived_channel.py say "the model that made the commit" while the fact is the model asked for; two property-test stand-ins are not in the full shape of the real answers and the property file checks only the TASK-134 classes' docstrings; a resubmission of one commit with another model is refused as conflict and the first value stays (eventlog.py); the comment at aieos-checks.yml 220-221 says only deterministic_rule applies the starter rule while static_security_analysis also reads claude_starter.py (a change there needs its own A66 decision); the "not built" sentences of specifications 1, 2 and 7 are stale (next specification revision).
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8723 to D-8736 and the decision that approves the records commit): the launched trial (TASK-207, one launch, D-8735) observed nothing. The Work Order did not compile (DEF-0142), so the session made no commit, no task.submitted was written, and the log holds no requested_model and no commit_models of it. TASK-207 stays READY, unaccepted and named a trial; its approval and the two launch events (decision.execution, observed_read_set) stay in the log. No command closes it: `aieos reject` and `aieos approve` act only on a task in DRAFT (read in launcher.py), so TASK-207 is a carried item here. A new trial needs a new task id, after DEF-0142's fix. See also DEF-0178: what a launched session is given besides the Work Order bears on what a trial can show.
