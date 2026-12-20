# DEF-0242: text and test points left after TASK-307

- Status: open
- Opened: 2026-12-18 (docs/runs/TASK-307-acceptance.md; the reviews of TASK-307's push 2; D-10850)
- Deferred by: decision agent (A41, A51), D-10850 and D-10853
- Decision group: A (src/aieos_bootstrap/task_contract.py and tests/unit/test_task_contract.py, class high)
- Blocks v0.1: no (every point fails closed, keeps the base's reading, or is text or test strength; the Resume Check refuses a contract with bad budgets later)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result for a committed contract, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) Over-refusal: valid flow forms are refused as "parse: budgets line out of form": a trailing comment after the mapping, spaces around commas, "{ }", a trailing comma, another indent of the whole block, reordered or extra keys in the one-line form, and any top-level autonomy line whose text holds "budgets" (a key such as budgets_note, or a comment). The base read them; no committed contract is affected (288 contracts, 287 read in both).
- (ii) Upper-case or spaced names and units ({Tokens: 1k}, {tokens: 600K}, {tokens: 1 k}) get "budgets line out of form" instead of the name or limit finding, because the shape check runs first. They are refused all the same.
- (iii) Budgets that the line reader cannot see still read here, and the Resume Check refuses them later: a quoted key, "budgets :", a complex key, a merge key.
- (iv) budgets_seen is set only by the indented form: a one-line form followed by an indented budgets line is not refused as a repeat.
- (v) Docstring wording: "in this order (the Resume Check's reading)" (the Resume Check checks per key, name then limit), "by the reading of resume_check._parsed" (only the limit step mirrors it), "a YAML loader" (src has none).
- (vi) Test strength: the equality test compares the constants and 17 sample texts, not the shape regexes; it has no int forms; a mutant that also accepts the unit "s" for tokens survives; no case separates a repeated name from an unknown name; no mutants exist for _BUDGETS_LINE or budgets_seen, _LIMIT, the order of the findings or the trigger on "budgets".

## Why deferred
Found by the two reviews of TASK-307's push 2 after the bytes were pinned, and ruled by D-10850: none is a path that fails open for a committed contract; a push 2b would cost a full cycle for text and test strength. Rule 18 B1 puts such a finding into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/task_contract.py or tests/unit/test_task_contract.py.

## Depends on
TASK-307 accepted (done, D-10850). Related: DEF-0226 (done by TASK-307), DEF-0225, DEF-0100, DEF-0227.

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred, ignoring case, with the pattern `_limit_ok|_budgets|budgets_seen|_ONE_LINE|_BUDGETS_LINE|budgets line|budget name|budget limit|autonomy budgets|parse_contract|task_contract[.]py`; the whole output (24 hits) is t307/rec/b5c_t307.txt, pinned in docs/runs/TASK-307-acceptance.md. In items that are done: DEF-0091 :6, :12, :15, :18, :24, :34, :39, :40; DEF-0097 :12; DEF-0193 :14; and DEF-0226 :6, :8, :11, :14, :17, :23, closed as done by these records. In open items: DEF-0100 :60 (TASK-294's Log line: the retries and check 8 points done, and the governor's reading of retries, limit (4) of the acceptance), DEF-0117 :11 and :28 (the conversion gap of owner_kept_act) and DEF-0152 :31, :32 and :53 (:31 and :53 the observation that parse_contract reads no risk and no verification_plan, with its own Log line from these records; :32 TASK-152's Log line on eval_inputs, whose reading of the retries budget is limit (4) of the acceptance) name no point of this item; DEF-0225 :16 (a wording point of the budget forms of the Resume Check) and DEF-0227 :11 (the native shadow) are related, listed above, and are other texts. Ruling (D-10853): no open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10850, D-10853).
- 2026-12-20 (session a8e50aac; TASK-316 accepted as built, D-11087; landed D-11088; docs/runs/TASK-316-acceptance.md; decided by: decision agent (A41, A51), D-11090): not done. The planning of the clean-up series named it (D-11064 (3)); it left TASK-316, reason (3): its points need behaviour changes, as point (i) widens what is accepted, point (ii) changes the order of the findings, and points (iii) and (iv) tighten (D-11065 (3) (a)); TASK-316 changed none of the files it names. Status, Blocks and Scheduled in are unchanged.
