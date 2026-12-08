# DEF-0184: the set-hash step's text tests and its own reading of the set file leave forms unseen

- Status: done
- Opened: 2026-12-06 (session 3f15befe; TASK-222; the first decision-agent review of TASK-222, D-9046)
- Deferred by: decision agent (A41, A51), D-9046 and the decision that accepts TASK-222
- Decision group: A (the CI workflow and its integration test within the self-build; a change of the step is under A66)
- Blocks v0.1: no (no wrong result today: the set file passes the runner's parser in the property and conformance steps of every task push; a gap needs a later change of the step, itself an A66 decision with a trial, or a malformed set file pushed with no task, which the runner refuses at the next task push)
- Scheduled in: v0.2 or later (concept section 16): no wrong result exists today

## What
The step "conformance set hash (every push)" of .github/workflows/aieos-checks.yml (revision 45) and tests/integration/test_ci_set_hash_step.py:
- the tests do not pin the head read (`git rev-parse HEAD`), the bound-key extraction, the hex pattern, the wrapper condition or the JSON decoding line, and code_lines() does not check nesting, so a later change that breaks one of these passes the tests;
- the step reads the set file with its own few lines, weaker than the runner's parser (conformance.py :218-236 and :245-255): duplicate keys, ''' inside the data, a byte-order mark, a carriage return, a non-canonical form, floats and the constants NaN, Infinity and -Infinity are not refused, so on a push where the runner does not run the step can print "equal" for a set file the runner calls malformed.

If this is not done: a change that breaks one of these lines passes the text tests, and a malformed set file can pass this step on a push without a task.

## Why deferred
D-9046 (master plan section 6 point (6) (a)): the step as it stands is correct; a fix needs a new contract, task commit, A66 decision and CI round for no present wrong result.

## Resume when
At the next change of the step "conformance set hash (every push)" or of tests/integration/test_ci_set_hash_step.py. That change's task pins these lines or tests the behaviour, and refuses what the runner refuses.

## Depends on
TASK-222; DEF-0169.

## Log
- 2026-12-06: opened (session 3f15befe; D-9046), in the records commit of TASK-222.
- 2026-12-08 (session 3f15befe; TASK-247, commit 78d3031d3376cace9db953ff6ffacdf8f16fb6cb, docs/runs/TASK-247-acceptance.md; decided by: decision agent (A41, A51, A66), D-9504 and D-9507): closed, done. The step "conformance set hash (every push)" (revision 47) refuses what the runner's parser refuses: ''' inside the data, a byte-order mark, a CR byte, a duplicate key, a number with a fraction or an exponent, NaN, Infinity, -Infinity and a non-canonical form; its test compares every code line of the step, with its nesting. Its limits are in the acceptance. Counts 1 of 6 toward batch 13's rise (master plan revision 18).
