# DEF-0173: the residuals of DEF-0051: specification 4's wording "recorder", eight non-blocking findings and a stale sentence in verification_records

- Status: open
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-1100-m8-stage-8-specification-revision-19-landed-and-def-0051-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8579
- Decision group: A (specification and module text changes within the self-build)
- Blocks v0.1: no (the eight findings were marked non-blocking by the way-2 round itself, DEF-0051 line 19; the rules they attach to only withhold standing, specification 2 section 10 point 11; the missing supplier of recorded decisions is carried by DEF-0171, which blocks v0.1)
- Scheduled in: v0.2 or later (concept section 16), each point with the next change of its text: wording and non-blocking findings

## What
Carried from DEF-0051 at its closing (specification 2 line 293: the non-blocking findings not taken up "stay with the check task or with the revisions that DEF-0051 names"; DEF-0051 line 19):
- Y2-7: specification 4 section 5 item 3 says "recorder" and is left to be revised (specification 2 line 293).
- Y1-6 and Y3-6, with rule (E).
- Y1-9 and Y3-9, with rule (F).
- Y2-5 and Y3-8, with rule (A).
- Y2-8 and Y3-4, with rule (D).
- src/aieos_bootstrap/verification_records.py line 39 says "records.py does not gain the keys session, ci_run and acs of specification 2 revision 3 (DEF-0051, line 24)", which is stale; it changes with that module's next text change.

A finding taken up later may not loosen a rule of point 11 that fails closed.

If this is not done: the texts keep a few unclear or stale words; no record gains standing from them.

## Why deferred
None changes what the check lowers; DEF-0051's requirements are settled and applied.

## Resume when
When specification 4, point 11 or verification_records.py is next changed.

## Depends on
Specification 2 section 10 point 11; DEF-0051 (done); DEF-0171.

## Log
- 2026-12-04: opened, in the records commit that closes DEF-0051.
- 2026-12-05 (session 3f15befe; commit 80cd1e32dd36d9108fc52ee9bddba8a28d6d07e8; decided by: decision agent (A41, A51), D-8940, D-8942 and the decision that approves the records commit): Y2-7 settled: specification 4 revision 5 section 5 item 3 follows point 11 (C) (DM F120). Left: Y1-6, Y3-6, Y1-9, Y3-9, Y2-5, Y3-8, Y2-8, Y3-4 (their full texts are not in the repository; DEF-0051 line 19 gives labels and short glosses only) and verification_records.py line 39. Status stays open.
- 2026-12-25 (session a8e50aac; decided by: decision agent (A41, A51), D-11489): revision 38 of specification 2 changed section 10 point 11, so this item's Resume when is met; nothing of it was taken. The full texts of Y1-6, Y3-6, Y1-9, Y3-9, Y2-5, Y3-8, Y2-8 and Y3-4 are not in the repository, so what a change would settle cannot be read, and verification_records.py was in no write set. Status stays open.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none; each point with the next change of its text"). Status, Blocks v0.1 and Resume when are unchanged.
