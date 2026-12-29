# DEF-0274: semantic drift and the rest of the Change Impact Engine are in no plan

- Status: open
- Opened: 2026-12-29 (D-11913, change M9; found while the plan of v0.2 was judged)
- Deferred by: decision agent (A41, A51), D-11913
- Decision group: A (a question of scheduling); dropping either as an idea is the owner's, since the concept names both
- Blocks v0.1: no (concept line 954 lists both under v0.2)
- Scheduled in: v0.2 or later (concept section 16): left out of the plan of v0.2, because neither serves one of the aims the owner set for it yet

## What
Concept line 954 names five things for v0.2. Three are in `docs/plan/v0.2-plan.md`: the review by another model, the
profiles for high and critical, and the metrics. Two are not, or only in part:
1. **Drift found by an AI, with a confidence** (lines 748 and 954; line 999 puts it after the deterministic
   reconciliation is stable). Specification 4 (:87) says that architecture, semantic and orphan drift are not v0.1's.
2. **The Change Impact Engine** (section 10.2, line 758): a report of everything that a changed decision or requirement
   makes invalid, with a plan to check it again. Built today: stale evidence and what is due for re-verification
   (`stale.py`, `stale_trigger.py`, `reverify.py`). Piece D of the plan adds only what a changed requirement makes stale.

If nothing is done, a change that breaks an unwritten expectation of an accepted task is seen only by a review, and
nobody gets one list of what a changed decision touches.

## Why deferred
The owner's aims for v0.2 are another project, software from an idea and ease of use. An AI's opinion on drift needs
figures on how often it is wrong first, and that figure has no source yet (DEF-0272).

## Resume when
The review of the plan after piece C (`docs/plan/v0.2-plan.md` section 3).

## Depends on
Related: DEF-0272 (the drift false positive rate has no source), DEF-0133 (the evidence graph).

## Log
- 2026-12-29: opened (D-11913). Search of `docs/Deferred` before it, ignoring case, for `change impact`, `impact engine`, `semantic drift`, `drift semantic`, `semantic`, `confidence`, `:954`, `line 954`: DEF-0009 (the semantics of acceptance, another subject), DEF-0272 (the metrics, another subject). No open item names this subject.
