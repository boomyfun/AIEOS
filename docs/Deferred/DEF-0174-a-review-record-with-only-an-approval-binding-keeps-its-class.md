# DEF-0174: a same_lineage_review record whose approval_binding resolves and which has no decision_ref keeps its class

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-0705-m8-stage-8-task-203-held-decisions-resolved-by-the-evaluation-landed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8606
- Decision group: A (the check's module and, if needed, the wording of specification 2 section 10 point 11)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise: the gap lets a record keep a class against the specification's wording)
- Scheduled in: M8, before the exit review

## What
Rule (A) of specification 2 section 10 point 11 keeps a review record's class when the decision it names is found among what the core holds. The module derived_channel (since TASK-193) judges a record of class same_lineage_review by its approval_binding and its decision_ref, each only if present; a record with a resolving approval_binding (for example the contract hash of the task's approval, which is public) and no decision_ref keeps its class. A decision_agent record and an other_model_review need a decision_ref by the record checker, so the gap is a same_lineage_review record of another evidence type.

If this is not done: a writer could give such a record the same_lineage_review class by naming the approved contract's hash; whether any profile entry is satisfied by such a record is part of the analysis.

## Why deferred
Outside the write set's purpose of TASK-203; it predates it.

## Resume when
After the command task of DEF-0171.

## Depends on
Specification 2 section 10 point 11; records.py section 6.2; DEF-0171.

## Log
- 2026-12-04: opened, in the records commit of TASK-203.
