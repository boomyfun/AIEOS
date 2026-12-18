# DEF-0226: the contract check accepts a contract whose budgets the Resume Check refuses

- Status: done
- Opened: 2026-12-14 (docs/runs/TASK-294-acceptance.md; review finding F4 (d); verified by run, D-10548; D-10541, D-10542)
- Deferred by: decision agent (A41, A51), D-10542 and the decision that approves the records commit (D-10549)
- Decision group: A (src/aieos_bootstrap/task_contract.py and its tests, class high)
- Blocks v0.1: no (such a contract gives a record with decision null and error, and no lease, at its first Resume Check, so it fails closed; only the place of the refusal is late)
- Scheduled in: v0.2 or later (concept section 16), or the next task contract that changes src/aieos_bootstrap/task_contract.py, whichever comes first

## What
src/aieos_bootstrap/task_contract.py does not read the budgets of a contract's autonomy: parse_contract reads task, input_state.base_commit, write_set and forbidden, and skips every other top-level key (D-10548). Since TASK-294 the Resume Check gives a record with decision null and error for a budget name other than tokens, wall_time, retries and human_attention, or for a limit that cannot be parsed. A run in a scratch clone at 86b97ef5c0105b348464f41058d76cbc505a93f9 (n2t294/n2_verify_294.py, pinned in docs/runs/TASK-294-acceptance.md) gave result read and findings [] for docs/tasks/TASK-294.yaml with its budgets line as committed, with a fifth budget name (cost: 5), with the tokens limit 'lots' and with the retries limit 'three' (n2t294/n2_out_294.txt). So such a contract can be approved, and it fails only at its first Resume Check. The governor's reader of retries (src/aieos_bootstrap/eval_inputs.py) is a third reading of the same field (DEF-0100's Log line of 2026-12-14).

## Why deferred
Found by review (F4 (d), D-10541) and verified by run before opening (rule 19 B5a; D-10542, D-10548): it fails closed, and task_contract.py is forbidden to TASK-294 (docs/tasks/TASK-294.yaml :148); rule 18 B1. Under master plan section 6 point (6) (f) it is scheduled "v0.2 or later (concept section 16)": the refusal exists, only later; this is the recorded why-not of point (2).

## Resume when
At the next task contract that changes src/aieos_bootstrap/task_contract.py, or when a contract is found approved whose budgets the Resume Check refuses.

## Depends on
TASK-294 accepted (done, D-10542). Related: DEF-0225; DEF-0100.

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_294.py before these records were written, line by line, ignoring case, with the pattern `task_contract\.py|parse_contract|contract approval|budgets check|fifth budget`: DEF-0091 :6, DEF-0091 :12, DEF-0091 :15, DEF-0091 :18, DEF-0091 :24, DEF-0091 :34, DEF-0091 :39, DEF-0091 :40, DEF-0097 :12, DEF-0117 :11, DEF-0117 :28, DEF-0152 :31, DEF-0152 :53, DEF-0190 :14, DEF-0190 :31, DEF-0193 :14. DEF-0091, DEF-0097 and DEF-0193 are closed items. DEF-0117 :11 and :28, DEF-0152 :31 and :53 and DEF-0190 :14 and :31 (open) name task_contract.py or the contract approval record for other conditions; none names a budget. The pattern narrows D-10542's bare task_contract, which also matches a contract field name in many items, to the module's file name and its function. No open item names this item's condition, so none goes under rule 19 B5a (a) (D-10549).

## Log
- 2026-12-14: opened (docs/runs/TASK-294-acceptance.md, D-10541, D-10542, D-10548, D-10549).
- 2026-12-18 (session a8e50aac; TASK-307 accepted as built, D-10850; landed D-10851; decided by: decision agent (A41, A51), D-10850): done. parse_contract now reads the budgets of a contract's autonomy section in both committed forms and refuses a budgets line out of form, a repeated budget name, a name other than the four and a limit the Resume Check cannot read, by a reading mirrored from resume_check and held equal to it by a unit test (src +52 -3, tests +67 -1); 288 contracts read identically before and after (TASK-297 refused by both); in the CI run of task/TASK-307 (fetch_out_t307_1.txt, pinned in docs/runs/TASK-307-acceptance.md) unit 4494, integration 302 and property 249 passed with 0 failing, and GOV-003 base tests 5041 run, 0 failed, CI of main deb0f77e success. The points left, among them the unusual forms of budgets that the line reader does not see, are DEF-0242.
