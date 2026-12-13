# DEF-0227: the native Resume Check shadow keeps the old reading of a budget form that cannot be parsed

- Status: open
- Opened: 2026-12-14 (docs/runs/TASK-294-acceptance.md; KNOWN LIMIT (4) of docs/tasks/TASK-294.yaml :16; D-10499, D-10542)
- Deferred by: decision agent (A41, A51), D-10542 and the decision that approves the records commit (D-10549)
- Decision group: A (native/go/resume and its tests, class high)
- Blocks v0.1: no (the native Resume Check is a shadow in v0.1, run beside the bootstrap and deciding nothing (docs/plan/master-plan.md :86); the frozen fixtures hold no such form, so conformance does not differ)
- Scheduled in: before the native shadow is compared with the Python Resume Check beyond the frozen fixtures, or before a native takeover of the Resume Check, whichever comes first

## What
TASK-294 changed only the Python Resume Check; its contract puts the native Go shadow out of scope (docs/tasks/TASK-294.yaml :8) and forbids native/** (:71). native/go/resume/resume.go :1140 still appends the uncovered line "budget <name>: a form that cannot be parsed" and goes on, and its test row 45 (native/go/resume/resume_test.go :12198-12339, read by D-10542) encodes that old result. So the shadow does not read a retries text limit, and does not refuse a fifth budget name, a limit or a reported use that cannot be parsed, as the Python Resume Check does since TASK-294 (design D1 to D4 of D-10499). Line numbers are at the TASK-294 tip 86b97ef5c0105b348464f41058d76cbc505a93f9.

## Why deferred
AC9 of TASK-294 asks for a state or an item under rule 19 B5c; the search found no item on the native Resume Check. The shadow is advisory, native/** is forbidden to TASK-294, and its outputs on the frozen fixtures do not change.

## Resume when
Before the native shadow is compared with the Python Resume Check beyond the frozen fixtures, or before a native takeover of the Resume Check.

## Depends on
TASK-294 accepted (done, D-10542). Related: DEF-0100.

## Search before opening (rule 19 B5c)
Run read-only on docs/Deferred by the records script make_records_294.py before these records were written, line by line, ignoring case, with the pattern `native/go/resume|resume\.go|shadow.*Resume Check|native Resume Check`: no line. No item names the native Resume Check, so none goes under rule 19 B5a (a) (D-10549).

## Log
- 2026-12-14: opened (docs/runs/TASK-294-acceptance.md, D-10542, D-10549).
