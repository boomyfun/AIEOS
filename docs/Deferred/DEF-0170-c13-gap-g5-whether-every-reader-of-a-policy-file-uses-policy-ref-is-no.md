# DEF-0170: C13 gap G5: whether every reader of a policy file uses policy_ref is not read

- Status: done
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
- 2026-12-05 (session 3f15befe; a read at 75d08a750e5b828a0bf4c9bd3dece6f588e34d30; decided by: decision agent (A41, A51), D-8989 and the decision that approves this records commit): closed, done: the read is made. Answer: not every reader of a policy file uses policy_ref; none was found that takes a policy file from the commit being judged or from the working tree. The evaluation reads the evaluation policy, the risk rules and governor.py at policy_ref (evaluation_sources.py :144-150, :236-238; callers evaluate_command.py :358-361 and decision_replay.py :663-664); policy_ref is the base_commit of the contract, whose bytes must hash to the approved contract_hash (evaluate_command.py :157-158); in the CI the contract commit must be an ancestor of origin/main and base_commit its parent (aieos-checks.yml :436, :446-447). eval_inputs.py (:84-86, :240) refuses an evaluation whose changed paths hold one of the five policy sources. Other readers: scope_reconcile reads the risk rules and the workflow at the judged commit's first parent (:245, :403); launcher reads the risk rules and project.yaml at the launch head (:2070, :516, :538); resume_log_inputs reads the risk rules and the constitution at the commit it is given (:221-224; decision_replay.py :298 gives the record's head_commit); claude_code_pretool_hook reads project.yaml at AIEOS_BASE (:318, :232; the launcher sets it to the head, launcher.py :707); base_inputs.py :529 reads the constitution at the work-order base commit given by mcp_server.py :375. Method: Grep over src for the file names risk-rules-gov-aieos and evaluation-policy-gov-aieos, the constants POLICY_PATH, RISK_PATH, CONSTITUTION_PATH and POLICY_FILE and the calls of read_base, read_policy_text, rules_from_policy and base_inputs; src/aieos_runtime and native/ were covered only by a Grep of the file names and constants, not read module by module. Limits that stay: the local command takes the contract's base_commit with no check that it is trusted (spec-07 :46; DEF-0152); scope_reconcile's first parent may be an earlier commit of the same push (reading B1 and limit L2 of its docstring), which concerns scope-drift classification, not the acceptance decision.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no condition of L2 since A99 (the owner's word); this item is done; its finding stays on record and is no longer on the path to L2. Status, Blocks and Resume-when are unchanged.
