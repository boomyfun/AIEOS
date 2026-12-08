# DEF-0169: C13 gap G3: the frozen-set hash is not compared on a push that has no task or on a main push of a commit without exactly one trailer line

- Status: done
- Opened: 2026-12-03 (../History/2026-12/2026-12-03-0100-m8-stage-8-the-c13-control-design-draft-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8315, D-8316
- Decision group: A
- Blocks v0.1: no (the hash is compared for a task push and by three test modules; nothing depends on a main push)
- Scheduled in: none; with the next change of the conformance steps of the workflow or of `conformance.cb_*`

## What
`scenario_set_file_hash` in `tests/conformance/set.py` is compared with the bound scenario file at conformance.py :1591-1592 and in three test modules. The conformance step prints "no task" and returns 0 before any comparison on a push that has no task (aieos-checks.yml :1178-1181) and on a main push whose head commit does not have exactly one trailer line (:1173-1175; every records commit to main takes this path). Whether any other CI step compares the hash on such a push was not read (the workflows aieos-bench.yml and aieos-native.yml were not read). See `docs/plan/c13-control-design.md` section 2 row 3 and section 3 row 3.

If this is not done: a change to the frozen set or to the scenario file on a push without a task is not checked by this step.

## Why deferred
A read first, and a CI change that would be its own decision under A66.

## Resume when
When a task changes the conformance steps, or when the C13 controls are planned as tasks.

## Depends on
conformance-files.md section 3; DM B17 control (3); DEF-0168.

## Log
- 2026-12-03: opened, in the records commit of the C13 design file.
- 2026-12-06 (session 3f15befe; TASK-222, commit fa8489d074f67edf352873297216d54b777ed3c6, docs/runs/TASK-222-acceptance.md; decided by: decision agent (A41, A51, A66), D-9038 and D-9048): closed, done. The read: aieos-bench.yml and aieos-native.yml make no comparison with the scenario file. Fixed: the step "conformance set hash (every push)" of aieos-checks.yml (revision 45) compares scenario_set_file_hash with the scenario file's SHA-256 on every push, with or without a task. Its limits are in the acceptance; the text-test and parser gaps are DEF-0184. DEF-0168 stays open.
- 2026-12-08 (session 3f15befe; decided by: decision agent (A41, A51), D-9603 and D-9607): C13 is no condition of L2 since A99 (the owner's word); this item is done; its finding stays on record and is no longer on the path to L2. Status, Blocks and Resume-when are unchanged.
