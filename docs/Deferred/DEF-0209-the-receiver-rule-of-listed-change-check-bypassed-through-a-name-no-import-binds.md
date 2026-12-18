# DEF-0209: The receiver rule of listed_change_check bypassed through a name no import binds (TASK-280)

- Status: done
- Opened: 2026-12-11 (decision D-10043, the acceptance of TASK-280; the two reviews of TASK-280's code, D-10042)
- Deferred by: decision agent (A41, A51), D-10043
- Decision group: A
- Blocks v0.1: no (latent: the one value pair is a tuple of str and nothing calls the module)
- Scheduled in: a task before the governor version T-A of plan A step 3 relies on the check (or in T-A's own change); not test-only, because closing it changes the module

## What
The reviews of TASK-280 and the decision agent's reading at its acceptance (D-10043) found that the receiver rule of src/aieos_bootstrap/listed_change_check.py (_Judge.receiver_ok, the receiver clause of reading R2 of the module) is syntactic: it judges only the names in a receiver that an import binds, and the no-alias rule runs for Assign and AugAssign only (:349-359), not for a For target (:309-313), a comprehension target (:261-268) or a call. So a value pair can reach the receiver of a whitelisted method through a name that no import binds. By reading, over a base that imports metrics_report, each of these is accepted:
- a For target: inside a def, for y in (metrics_report.METRIC_NAMES,): y.append(1), and for y in metrics_report.METRIC_NAMES: return y.startswith("a") (the decision-agent review of TASK-280, F2);
- a comprehension target, by the same reading (F2);
- a parameter of a nested def: inside a def, def g(y): y.append(1), then g(metrics_report.METRIC_NAMES) (F2);
- an unbound builtin method that takes the value pair as its first argument: def f(): list.append(metrics_report.METRIC_NAMES, 1) (the decision agent's reading at D-10043, of :136-138, :170-174 and :190-209);
- a candidate, not verified: module is in _ATTRS (:52) and unittest.main is a seeded pair (:41), so def f(): return unittest.main(exit=False).module is accepted by reading; if the standard library's TestProgram.module holds a module object, the claim of reading R2 (:21-22) that an attribute chain cannot reach a module through an object is false for this chain (the other-model review of TASK-280, finding 5; not introduced by TASK-280).
If this is not done: if a value pair were mutable, a changed body could change it in place and the check would accept the change.

## Why deferred
The gap is latent: the one value pair, metrics_report.METRIC_NAMES, is a tuple of str (src/aieos_bootstrap/metrics_report.py :47), and nothing calls the module (D-9693 C3). Closing it needs a design (a data-flow rule or an invariant on the value pairs), not a one-line change, and a new contract (D-10043).

## Resume when
Before T-A (the governor version) relies on the check for a listed path, or in the same change as any change of the module.

## Depends on
TASK-280 (accepted); DEF-0200 (closed); D-10043.

## Log
- 2026-12-11: opened, in the records commit of TASK-280.
- 2026-12-18 (session a8e50aac; TASK-305 accepted as built, D-10819; landed D-10820; decided by: decision agent (A41, A51), D-10819): done. Points 1 to 4: every value pair is immutable at the base, shown by a test over every value pair, and the check refuses a changed statement that rebinds a value pair's name to anything but a tuple of constants; point 5: unittest.main is no longer a pair, shown by a test (docs/runs/TASK-305-acceptance.md). The points left are DEF-0240.
