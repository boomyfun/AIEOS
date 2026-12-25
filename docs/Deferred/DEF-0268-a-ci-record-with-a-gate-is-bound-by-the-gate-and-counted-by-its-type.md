# DEF-0268: a CI record with a gate key is bound by the gate's step and counted by its evidence type, so one step can meet the entry of another type

- Status: done
- Opened: 2026-12-25 (session a8e50aac; at the acceptance of TASK-342, D-11497)
- Deferred by: decision agent (A41, A51), D-11496 (3) and D-11497 (3), on AC10 of docs/tasks/TASK-342.yaml
- Decision group: A (code in src; a change of specification 2 rule (E) is its own revision)
- Blocks v0.1: yes (rules-book rule 19 B5a (b) and (c): a check lets a pass record count for a type whose own step failed or did not run)
- Scheduled in: M8, the next task contract after the landing of TASK-342, before DEF-0162 (D-11497 (4))

## What
src/aieos_bootstrap/derived_channel.py _ci_binding returns the gate whenever the record has the key "gate" and never reads evidence_type; governor.py :316 then counts the record by evidence_type and ignores the gate. So a hand-written record {gate: 'G1', evidence_type: 'unit_test', ...} that names the "G1 build" step keeps its class and meets the unit_test entry although the unit_test step failed or was skipped. records.py does not refuse the two keys together. No code path of the five types makes such a record.

Verified by a run at 8a5798b7ace1754d7c486f5f72a3494e78f12fbc (probe of D-11496): a record with gate G1 and type unit_test on the build step, and one with gate G1 and type lint on the build step, keep the class deterministic_tool_external_ci and meet the entry; the same records without a gate are agent_declared and meet none.

Older records: 129 files under docs/records hold records that carry both keys, and the event log holds none (D-11497 (3)). A refusal by form in records.py would also refuse those records. Design (D-11500): rule (E) lowers a record of the external CI class that has both keys, whatever their values (derived_channel.py _ci_binding, with a reason of its own); records.py, governor.py and the governor pin do not change. For the older records nothing changes: none carries a ci_run, so rule (E) lowers them already.

Also: derived_channel.py's sentence "A record of a test type says only that the step of that type ended with that result" is true only of a record without a gate; the task that closes this item rewrites it. The sentence "No fact shows that its step ran its check" (derived_channel.py, derived_facts.py) has "its" with no clear referent; the same task takes it.

What goes wrong if it is not done: a record written by hand into the log can satisfy a type entry from the step of another type (the trust in the log's writer on which every CI record rests).

## Why deferred
It needs a change of what specification 2 rule (E) says (a revision and a criterion of its own); TASK-342's contract does not cover it, and tests/unit/test_derived_channel.py :434 holds the present behaviour.

## Resume when
The landing of TASK-342 is recorded: it is the next task contract, before DEF-0162 (D-11497 (4)).

## Depends on
Related: DEF-0115 (open, another condition), DEF-0267 (done at TASK-342, its source).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `_ci_binding|gate key|rule \(E\)|binds by the gate`: 3 files: DEF-0051 (done), DEF-0173 (open; residuals of DEF-0051, no line names this condition), DEF-0267 (closing; no line names this condition). No open item names this condition.

## Log
- 2026-12-25: opened (D-11497).
- 2026-12-25 (session a8e50aac; TASK-343, docs/runs/TASK-343-acceptance.md; decided by: decision agent (A41, A51), D-11511, D-11512 and D-11513): done. Rule (E) lowers a record of the external CI class that has both a gate key and an evidence_type key (design (a) of D-11500). Landed at 65af8ff65b2917c9d23a5ae265484d77aa3e4d0d; main's CI run 51710277180 passed.
