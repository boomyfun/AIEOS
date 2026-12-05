TASK-222 acceptance (session 3f15befe-7f30-47aa-ba55-0ddcddbd8ac0; 2026-12-06). Decided by: decision agent (A41, A51, A66), the decision that approves this text. Bound to the commit fa8489d074f67edf352873297216d54b777ed3c6 and to the contract docs/tasks/TASK-222.yaml (sha256 dba7aafc99faabe43baae7813e5b229948c6ff963d91bff2e1f37301fa9f4a4c, on main at 206926b8f5492608f83e7768d2b37a2f05c6d8aa, base f20bfa9623cf11f21816ec56971a407f49d761b9). Risk critical, autonomy L1. No human reviewed this change. The reviews are not independent (all Claude, the same vendor) and the standing is advisory (A31).

## The change
One task commit whose one parent is main 206926b8f5492608f83e7768d2b37a2f05c6d8aa, with one AIEOS-Task: TASK-222 trailer: fa8489d074f67edf352873297216d54b777ed3c6 (tree 84e80d39a0985c85a12327bae26034c048172bc7), two paths, diff sha256 6d36ea6671dfdf9c0b46fc58f015f4c3a3880e174a1c6eddbf3111c0f2b2993e: .github/workflows/aieos-checks.yml (CI revision 45; approved under DM A66 in D-9044; sha256 c344d4e3486f0cad0ae0cdcf3043c7a59357579eaab3d397787fa064681cdfcf) and tests/integration/test_ci_set_hash_step.py (new, 97 lines, sha256 d23c2f2b66a2ca3609fa1e1267284437aa6565fd7a1e4deea889738a5f1bfe83). A clean-up task for DEF-0169 (master plan section 6 point (6) (c); D-9038).

## The acceptance criteria
- AC0 scope and bytes: the two write-set paths; the committed blobs equal the contract's hashes. Met.
- AC1 the step: it stands once, after the owner-kept step and before the replay step, with the keys working-directory, shell and run only, and refuses as the criterion says. Met.
- AC2 independence: standard library only, no action, network, secret, token or env value but GITHUB_SHA. Met.
- AC3 behaviour: the trial of twelve cases (trial_set223b_out.txt, sha256 0d987a9eeef55724e044210ac3142a6cc16fb33485e2e78dc263db2877e71bc7). Met.
- AC4 nothing loosened; revision 45 states it and its limits. Met.
- AC5 CI and whole-repo rules: deterministic_rule 312 files, changed paths 2, 0 findings; OPS-003 0; bandit "No issues identified." in every block; the static_security_analysis and lint steps succeeded; unit 3850, integration 279, property 239 passed; conformance base run outcome pass (no governor file changed); replay 13 passed, 0 failed; the step printed "conformance set hash: equal, 6b5c0666a1f364f5ecec9ad516c9a749969a1963f4e5dbef566adcbc8c80e24d"; aieos-checks 27 "conclusion" success and 25 "##[group]Run"; GOV-003 base tests 4363 run, 0 failed. Met.
- AC6 pre-registered CI: branch aieos-checks 47548534915 and aieos-native 47548534920 (19 success), the lines of expected_shape_task_222.txt (sha256 88c67484374b54f52a6c46430d6192dd6cd6a1a6b369c32486a53f6d859a5110), written before the push. Met on the branch; the part on main is shown after landing, against the landing push's own shape, and a departure there is brought back.
- Evidence profile for critical (assurance-model.md section 5): other_model_review by claude-haiku-5-5 (review222t_out.md, sha256 ac804a31745f55135f4e775a1b0ef17bd733f386487c41bf60b4d29576af7d9a; the implementer claude-sonnet-5-5) and decision_agent_review D-9046 (claude-opus-5-5) as the cross-model pair; a second decision_agent_review D-9047 (a separate instance) standing for human_review, which checked that the CI property_test covers the related invariants as far as property tests can (the binding at tests/property/test_conformance_properties.py; 239 tests OK in run 47548534915; the new step itself is not covered by property tests). The engine pin and the governor pin are unchanged.
- The contract draft review by claude-haiku-5-5 was of an earlier version; its findings were disposed of and the decision agent read the later changes before the contract commit (D-9040, D-9041).

## Review findings and limits
- Opened as DEF-0184 (D-9046, D-9047; point (6) (a)): the text tests leave some lines unpinned and do not check nesting, and the step reads the set file more weakly than the runner's parser.
- Limits, each Blocks v0.1: no:
  - (1, AC7 (1)) Only scenario_set_file_hash is compared: no row hash and no fixture hash. Blocks v0.1: no (DEF-0169 names that hash; the runner and the freeze approval cover the others). No fix in the task: a different check, outside the item.
  - (2, AC7 (2)) The step has no `if`, so the failure of an earlier step skips it and it is reported as skipped. Blocks v0.1: no (the job has then failed already). No fix in the task: D-9038 settled no condition.
  - (3, AC7 (3)) The step reads the set file with its own lines, not the runner's parser: duplicate keys, ''' inside the data, a byte-order mark, a carriage return, a non-canonical form, floats and the constants NaN, Infinity and -Infinity are not refused. Blocks v0.1: no (the runner refuses them in the task push's steps). No fix in the task: carried by DEF-0184.
  - (4, AC7 (4)) The text tests compare text only; the behaviour is shown by the trial and by CI. Blocks v0.1: no. No fix in the task: a behaviour test of a workflow step needs a runner outside this write set; the unpinned lines are in DEF-0184.
  - (5, AC7 (5)) The trial ran on Windows (Git Bash); Linux rests on CI. Blocks v0.1: no (CI ran on Linux). No fix in the task: the worker's machine is Windows.
  - (6, AC7 (6)) A coordinated change of the scenario file and of its bound hash passes the step, and also the runner's own comparison; the frozen set's identity rests on its freeze approval (conformance-files.md section 7), and GOV-003 reports both paths. Blocks v0.1: no. No fix in the task: it would be a different check against a base.
  - (7, D-9047 C3) Only the pushed tip is compared; earlier commits of a push of several commits are published without this comparison. Each task commit is the tip of its own push, and a run reads the set at its own commit. Blocks v0.1: no. No fix in the task: comparing every commit of a push is outside DEF-0169's step.
  - (8) The cross-model pair is two models of one vendor, so it is not independent evidence. Blocks v0.1: no (the standing is advisory, A31). No fix in the task: no other vendor's model is available to the self-build.

## Departures
- E1: the task commit was made on a local branch directly in E:/AIEOS, from files tried in a scratch clone (D-9044).
- E2: the contract was changed after the draft review and not reviewed again by the other model before its commit; the decision agent checked the change (D-9040, D-9041).
- E3: the draft review's output was saved with the wrong prompt argument, so the saver's prompt-equality line meant nothing; no gate rested on it (D-9040).

## The touch rule (point (6) (b))
DEF-0169: closed as done by this task (the records commit). The other open items that name the workflow or the test are listed in the contract's header with why they are not addressed; of those, the Resume when of DEF-0031, DEF-0024, DEF-0092, DEF-0062 and DEF-0162 is met or may be met by this task and not taken.

## The clean-up and the batches (point (6) (c); D-8787, D-8789)
Rises owed for batches 5 to 8: 25. Before this task 15 of 25 were done; this task closes 1 (DEF-0169): 16 of 25, 9 remaining, then the rise of 1 of batch 9. A closed item counts toward one rise only, so the first batch's running total stays 25 of 36. By the strict count of five (D-8787), TASK-222 is the third accepted task of batch 11, start 75. Entries added to existing items under point (6) (a) in batch 11 so far: one (D-8989, on DEF-0128). Accepted limits in this task: 8; batch 11's running total: 22.

## Counts (point (6) (d))
After the records commit: 184 deferred files, 71 open (71 before), 14 of them "Blocks v0.1: yes"; opened 1 (DEF-0184), closed as done 1 (DEF-0169), dropped 0, accepted limits 8. The records commit checks these counts by command.
