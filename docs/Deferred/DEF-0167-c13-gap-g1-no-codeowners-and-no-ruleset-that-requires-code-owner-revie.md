# DEF-0167: C13 gap G1: no CODEOWNERS and no ruleset that requires code-owner review for the evaluator inputs

- Status: open
- Opened: 2026-12-03 (../History/2026-12/2026-12-03-0100-m8-stage-8-the-c13-control-design-draft-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8315, D-8316
- Decision group: A for a CODEOWNERS file as a change under `.github/` (the decision agent's own decision on the exact diff, DM A66); B for any GitHub setting or token scope that makes it bind (the owner's: tokens stay the owner's under A51 and A73, and P-GH is not run under A46; DM A73 and measurement-protocol section 6 step 3 differ on who configures the rulesets, and the design file decides neither)
- Blocks v0.1: no (B17 is "proposed only" and A31 keeps the effect of approvals advisory in this environment)
- Scheduled in: v0.2 or later (concept section 16): a CODEOWNERS file alone binds nothing, and C13 is no condition of L2 (A99); a token or account right stays the owner's

## What
Control (2) of DM B17 (CODEOWNERS and owner review for evaluator, fixture, scenario, dependency and CI-support files) has no carrier in the repository: there is no `.github/CODEOWNERS` file (`.github` holds only the three workflows), and whether and how GitHub would enforce a code-owner review on this repository is not sourced in the repository (DM A2 "TBD -> P-GH"; A46: P-GH not run now). See `docs/plan/c13-control-design.md` section 2 row 2 and section 4.

If this is not done: C13 control (2) stays unmet by design; nothing changes in behaviour.

## Why deferred
The design file only records the gap. A CODEOWNERS file does not bind a push by itself; the binding part is a GitHub setting that is not measured (A46).

## Resume when
When the owner decides to run P-GH, or when the decision agent takes a CODEOWNERS file as its own decision under A66 together with a ruleset that someone with the right to configure it has set.

## Depends on
DM B17; DM A46, A66, A73; DEF-0004 (the trust-boundary measurements); measurement-protocol section 6.

## Log
- 2026-12-03: opened, in the records commit of the C13 design file.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9596, D-9597 and D-9607): line 6 of this item ("DM A73 and measurement-protocol section 6 step 3 differ on who configures the rulesets") is out of date: DM A89 reading (2) settled it for these runs (the decision agent sets rulesets, each its own decision), and A97 records the owner's confirmation. A token or account right for it stays the owner's (one question if a run shows a right is missing). Status, Blocks and Resume-when are unchanged.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no condition of L2 since A99 (the owner's word); the work of this item is no longer on the path to L2 and is kept as optional protection. Status, Blocks and Resume-when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none; with the owner's decision on P-GH (DEF-0004) or when a task adds a CODEOWNERS file"). Status, Blocks v0.1 and Resume when are unchanged.
