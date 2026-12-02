# DEF-0170: C13 gap G5: whether every reader of a policy file uses policy_ref is not read

- Status: open
- Opened: 2026-12-03 (../History/2026-12/2026-12-03-0100-m8-stage-8-the-c13-control-design-draft-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8315, D-8316
- Decision group: A
- Blocks v0.1: no (a read; nothing depends on it)
- Scheduled in: none; with the next change of a reader of `docs/specs/risk-rules-gov-aieos.md` or `docs/specs/evaluation-policy-gov-aieos.md`

## What
For the local `aieos evaluate` command the policy files are read at `policy_ref`, which is the contract's `input_state.base_commit` (spec-07 :41); in the CI the base comes from the contract commit on main (G0 check, aieos-checks.yml :401-415). spec-07 :46 says that nothing checks that `base_commit` is a commit that the owner or the decision agent trusts (the drafter chooses it); only its form and that it differs from the evaluated commit are checked. Whether every reader of a policy file in `src/aieos_bootstrap` uses `policy_ref` was not traced in the C13 design draft (variant 5 of P-GH-7: configuration read from the change). See `docs/plan/c13-control-design.md` section 3 row 5.

If this is not done: a reader that takes a policy file from the change under evaluation would be a path for variant 5; none is known.

## Why deferred
A read first; the design file records the gap.

## Resume when
When a reader of a policy file changes, or when the C13 controls are planned as tasks.

## Depends on
DM B17 control (1); spec-07 :41 and :46.

## Log
- 2026-12-03: opened, in the records commit of the C13 design file.
