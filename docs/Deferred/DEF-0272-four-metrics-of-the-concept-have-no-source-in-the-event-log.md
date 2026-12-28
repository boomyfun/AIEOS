# DEF-0272: four metrics of concept section 12 have no source in the event log

- Status: open
- Opened: 2026-12-29 (D-11900 (3); found while the M8 exit review was prepared)
- Deferred by: decision agent (A41, A51), D-11900 (3)
- Decision group: A (self-build)
- Blocks v0.1: no (master plan section 7 sets no figure, and the concept lists "metrics" under v0.2 at line 954; what is not measured is told to the owner at the M8 exit review)
- Scheduled in: v0.2 or later (concept section 16), a candidate for the first work of v0.2: by concept line 626 a level is raised only when metrics show it

## What
`metrics_report.py` gives "no_source" for four of the eight metrics:
- the drift false positive rate (concept line 816): no record says whether a warning was right;
- escaped defects (817): no event says that a defect was found after DONE;
- human time per task (818): the log holds no human time;
- the rework rate (821): no event reopens a DONE task, and a revert is not an event.

The cost per accepted task (820) has no token count.

If nothing is done, the goal's "low human time" and "catches wrong changes" stay unmeasured, and by concept line 626 a level is raised only when metrics show it.

## Why deferred
Each needs a new event or record kind, a specification revision and a way for the user to give the fact without effort.

## Resume when
The plan of v0.2 is drawn up.

## Depends on
Nothing.

## Log
- 2026-12-29: opened (session 4f6b121c; decided by: decision agent (A41, A51), D-11900 (3) and D-11901).
