# DEF-0198: assurance-model.md :97 says that CI records that rest on agent-modified code may satisfy entries used for auto-accept, while :120 says that how such a record may count is not settled

- Status: open
- Opened: 2026-12-08 (decision D-9644 (c)3 and D-9650)
- Deferred by: decision agent (A41, A51), D-9644 and D-9650
- Decision group: B (the detailed auto-accept rule is kept with the owner by A54 point 2 and A100 (2), apart from the allow-list)
- Blocks v0.1: no (proposed by the decision that approves this item: the words are version 6's draft text, ratified by A102; the function as built allows only record-only tasks, so the point has no effect now)
- Scheduled in: v0.2 or later (concept section 16), with DEF-0194: no effect while only record-only tasks can be accepted by the machine; the matter itself stays the owner's (A54 point 2)

## What
assurance-model.md :97 says that "CI records that rest on agent-modified code (section 9) may satisfy entries used for auto_accept; their effect stays advisory (section 9)". assurance-model.md :120 says that how a record that rests on such inputs may count is C13 design, with the candidate controls B17 proposed and not settled here. The two sentences read against each other. The second review of the Genesis amendment version 7 found it (agent a39d251b406d5f9b2, finding (c)3); the decision agent kept it as an open point, not changed by version 7, because reconciling them changes meaning and belongs to the detailed auto-accept rule that A54 point 2 keeps with the owner.

If this is not done: a reader may take :97 as a permission that :120 says is unsettled.

## Why deferred
It changes meaning, not wording; it is part of the owner's auto-accept policy, and the words were ratified as they stand (A102).

## Resume when
When the auto-accept policy for any class that would use CI records is designed (DEF-0132 step 3), or when the owner is asked about it.

## Depends on
A54 point 2; A100 (2); A102; DEF-0132.

## Log
- 2026-12-08: opened, in the records commit of the ratification (A102).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none"). Status, Blocks v0.1 and Resume when are unchanged.
