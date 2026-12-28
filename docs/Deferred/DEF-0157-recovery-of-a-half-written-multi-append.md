# DEF-0157: recovery of a half-written multi-append (X1, X2, run_task and import_task)

- Status: open
- Opened: 2026-11-26 (session 228f426b; the records of TASK-161; D-7217, D-7218; docs/tasks/TASK-161.yaml AC9 (8))
- Deferred by: decision agent (A41, A51), D-7218
- Decision group: A (scheduling); the group of the recovery work itself is set at its contract
- Blocks v0.1: no (decision agent, D-7262: the same half states already follow any append failure; the lock of TASK-161 adds only a trigger, a holder stuck longer than the timeout; X2 fails closed; the v0.1 exit review rechecks it)
- Scheduled in: v0.2 or later (concept section 16): recovery of a half-written append needs its own design; the exit review's recheck is in the Log of 2026-12-29

## What
"recovery of a half-written multi-append (X1, X2, run_task and import_task): a follow-up candidate, not part of TASK-161; one lock across both appends would remove only the lock as a trigger" (docs/tasks/TASK-161.yaml, AC9 (8)).

The cases (TASK-161 AC9 (7)): X1 execution.execute (also reached by adapter.start): the decision record may stand without its full state effect and the lease may already be released; a rerun is refused (D-687 M2). X2 the hook paths (claude_code_pretool_hook through session_violation, and claude_code_channel.deliver): violation.detected may stand without its STOP decision and the lease stays held until it expires; the observation still blocks the task (fail closed); that a rerun needs the same tool call is an assumption, not checked. launcher run_task and import_task: the contract file stays, a rerun is refused at write, and the file must be removed by hand.

## Why deferred
Not part of the guarded append (TASK-161); the states are older than it.

## Resume when
A task changes one of those callers, a real run meets one of these states, or the v0.1 exit review asks.

## Depends on
Nothing.

## Log
- 2026-11-26: opened (D-7217, D-7218; TASK-161 acceptance D-7255; group and v0.1 status D-7262).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none; a follow-up candidate"). The recheck of the exit review, by reading at main e9bb8c10d92ed5cedc4ffe249940926403856138: the four half states still stand. X1: execution.execute appends the record, then each event of its state effect (:433 to :451). X2: the hook goes through session_violation to violation.record, which appends violation.detected, then the STOP decision, then releases the lease. run_task and import_task write the contract first; when an append fails, a finding names the file that is left, and a rerun is refused at "exists". Narrower than before: since TASK-339 an unusable local store stops run_task and import_task before the contract is written. No sign of one in the real runs: the 735 lines of the log hold 27 Resume Check decisions, none short of its state effect (all 27 effects are empty, so this says little of X1), 3 violation.detected, each with its decision, and 23 contract files with 23 tasks drafted; a file removed by hand would not show. Status, Blocks v0.1 and Resume when are unchanged.
