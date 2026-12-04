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
