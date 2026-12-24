# DEF-0257: aieos run writes the contract and the claim before it finds the store unusable

- Status: done
- Opened: 2026-12-22 (session a8e50aac; the first rehearsal stop of the fifth real run; D-11274)
- Deferred by: decision agent (A41, A51), D-11307
- Decision group: A (src/aieos_bootstrap/launcher.py, class high)
- Blocks v0.1: no (the run fails closed and says why; the effect is a spent task id and a contract file left without a task.drafted, no wrong acceptance)
- Scheduled in: v0.2 or later (concept section 16), proposed

## What
`aieos run` writes the contract file and the intent's claim before the append of task.drafted finds that the local store is
not usable (launcher.py :2468-:2480). writer.append_event checks the store's table list only for events that name a task
(writer.py :427-:428, :480-:483), so the earlier append of record.added succeeds. The task id is then spent: the contract
file is on disk, the claim is in the log, no task.drafted exists. Seen in the first rehearsal: "finding: append: the
contract .aieos/tasks/TASK-9331.yaml (...) is written, the task.drafted is not", rc 1. The cause there was a five-table
store without log_watermark (TASK-300).

## Why deferred
The run fails closed and names the fault. A check of the store's form before step 6 of run is a design of its own (which
checks, and whether launch needs the same). The next real run avoids it: its store is updated (D-11276).

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/launcher.py.

## Depends on
TASK-300 (the sixth table). Related: DEF-0087 (limits carried from the reads table: the migration's own cases); DEF-0105 :14
(a refusal after the template's write, another cause).

## Search before opening (rule 19 B5c)
Read-only Grep over docs/Deferred for `store.{0,40}(unusable|refused|six|form)|spent|half.?made|claim.{0,30}written`
(ignoring case) matched DEF-0084, DEF-0092, DEF-0104, DEF-0142, DEF-0143, DEF-0214, DEF-0234; and for
`aieos run.{0,200}(spent|before|claim|store)`: DEF-0095 :35, DEF-0105 :14, DEF-0116 :27, DEF-0118 :33, DEF-0192 :29. The
matched lines of the second search were read; none names this condition. The nearest is DEF-0105 :14. Of the first
search only the file names were read again today.

## Log
- 2026-12-22: opened (D-11307).
- 2026-12-24 (session a8e50aac; docs/runs/TASK-339-acceptance.md; decided by: decision agent (A41, A51), D-11459, landed by D-11460, recorded under D-11463): done (AC1, AC2). `aieos run` and `aieos import` read the local store before they write the contract and refuse "log" on a store that takes no task event. TASK-339 is on main at a2567e4aa668c94fa5fcb19f7419dd66e7926d51, and main's CI read of that commit ended mismatches 0 (aieos-checks run 51567001654, aieos-native run 51567001460). No run has used the new code. What the check cannot see is in the contract's KNOWN LIMITS (1) and (2).
