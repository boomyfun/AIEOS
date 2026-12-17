# DEF-0234: docstring points of recovery at start in launcher.py and test_launcher_repo.py

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-302-acceptance.md; the reviews of TASK-302's fix commit; D-10749)
- Deferred by: decision agent (A41, A51), D-10749 and D-10750
- Decision group: A (docstrings of src/aieos_bootstrap/launcher.py and tests/integration/test_launcher_repo.py, class high)
- Blocks v0.1: no (wording; no behaviour is wrong)
- Scheduled in: v0.2 or later (concept section 16): text only

## What
- launcher.py's step 3b2 says one "recover: " line each for appended, released, expired and left_out; a line is written only for a non-empty list.
- It does not name the raise case ("recover: a step raised <type>").
- "A second run appends none" is a worker-measured claim written as fact; two layout breaks (no action).
- test_launcher_repo.py's module docstring says the log holds TASK-088's task.approved, false for TASK302RealRecovery, and does not name the other real writer defaults there (read_sessions, session_leases, stored_reads, remove_reads, observe_gone).

## Why deferred
Found by the second reviews; a fix needs a commit, CI and two re-reviews for text that changes no behaviour (D-10749).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/launcher.py or tests/integration/test_launcher_repo.py.

## Depends on
TASK-302 (done).

## Search before opening (rule 19 B5c)
Run as in DEF-0233, with the pattern `_recover_lines|step 3b2|TASK302RealRecovery|one line each`:
```
no hit
```

## Log
- 2026-12-18: opened (D-10749, D-10750).
- 2026-12-18 (session a8e50aac; TASK-303 accepted as built, D-10778; landed D-10779; decided by: decision agent (A41, A51), D-10778): done: the step 3b2 lines, the raise line, the measured claim dropped, the module docstring of test_launcher_repo.py; its new wording of observe_gone is DEF-0238 (1). docs/runs/TASK-303-acceptance.md.
