# DEF-0166: the points left after TASK-192 (two review nits, and no CI test reads real git tree output)

- Status: done
- Opened: 2026-12-02 (../History/2026-12/2026-12-02-2200-m8-stage-8-task-192-the-changed-path-list-fails-closed-def-0164-landed-bd47a24b.md)
- Deferred by: decision agent (A41, A51), D-8287, D-8288 (departure from D-8286 C4, accepted), D-8292 C6 and D-8294
- Decision group: A
- Blocks v0.1: no (the check refuses closed; nothing depends on the points below)
- Scheduled in: none; with the next change of evaluation._changed_paths or of the CI rule that forbids a test to build a repository

## What
TASK-192 made evaluation._changed_paths check the file mode of every changed path through reads of git trees. Points left (none is a defect of the landed code):
1. Review nit 9: the tree line pattern (evaluation.py _TREE_LINE) does not cross-check the mode against the type word; only a hand-made listing such as "100644 tree <id><TAB>src" would be taken for a folder. Real git output is consistent.
2. Review nit 10: the boundary at the real cap of 512 object reads is not exercised; the tests patch MAX_OBJECT_READS to 4 and 3 and check the constant is 512 (the logic is the same at any value).
3. The gap: no test that the CI runs reads real git tree output. The CI's deterministic_rule (INV-001, INV-002) forbids a test module to import subprocess or tempfile, to write a file or to import a module that is not the standard library or the own package, so the check against a real repository (a symlink, a gitlink, a non-ASCII name) is a recorded scratch trial: trial_real_repo_192_test.py, run_trial_real_192.py and trial_real_192e_out.txt, copies in AIEOS-REG0-lite/CS/records (sha256 e8e9982c496a3cc95420c24afedc206cd2f50d9acd01cb7eded82247506e08da, c1e9bc77425bbc3360a62071590a0caee6ef72630bb9f4b94e6b800ccad00bb7, 682d3cd32422567f97d0159f5be45289f431935395872e6de9e9adae7087c40c; 5 tests OK). A later change to the tree parser is checked against stand-ins only until a CI-side route exists (a change under .github, which is its own decision under A66).
4. A named limit: a tree that holds a name that git quotes (a non-ASCII name, a tab, a quote, a backslash) refuses the task, whether or not the task changes that name.

If this is not done: the parser could change in a way that only a real repository shows; nothing today relies on that.

## Why deferred
Points 1 and 2 are nits (D-8285 M3: no fix commit for a wording or a nit). Point 3 needs a CI change that D-8286 C1 excluded from TASK-192.

## Resume when
With the next change of src/aieos_bootstrap/evaluation.py (_Objects, _mode_at, _check_modes) or when a CI-side way to test against a real repository is planned.

## Depends on
TASK-192; DEF-0164 (closed); the CI revision rule for tests (A66).

## Log
- 2026-12-02: opened, in the records commit of TASK-192.
- 2026-12-08 (D-9531): TASK-249 was not accepted and not landed: "cat-file tree" follows a commit or tag id to its tree, so an entry that the earlier text read refused would have been read as a tree. TASK-250 supersedes it and reads each id's type first. Points 1, 2 and 4 stay open until TASK-250 lands; point 3 needs the second task, whose real-git step also holds a folder entry that names a commit.
- 2026-12-08 (session 3f15befe; TASK-250, commit 5c433ac7779b34a961c816693689850d60b6ccf3, docs/runs/TASK-250-acceptance.md; decided by: decision agent (A41, A51), D-9540): points 1, 2 and 4 resolved: the file-mode check reads a tree as its raw bytes after "cat-file -t" answered "tree", the type of an entry is its mode's, and the real cap of 512 objects is tested. Point 3 stays open, and its wording above was too wide: one CI test (tests/integration/test_evaluation_repo.py) reads real git output through "cat-file -t" and "cat-file tree", for the regular files and folders of TASK-026's commits only. The gap left, the second task's target: no CI test reads real git output holding a symlink, a gitlink, a name git would quote, or a folder entry naming a commit or tag; that git follows a commit or tag id is shown with stand-ins only. The second task's real-git step holds a folder entry that names a commit; it may take the stale docstring at tests/unit/test_runner_cb.py:339 if it touches that file. The too-wide sentence was copied into the contracts of TASK-249 and TASK-250 without a search for an existing real-git test.
- 2026-12-08 (session 3f15befe; TASK-251, commit 19bc458716ad31808e7908b6cdecffdb4773ac77, docs/runs/TASK-251-acceptance.md; decided by: decision agent (A41, A51), D-9553): closed, done. Point 3: every push runs the file-mode check over a repository that git holds (CI revision 48), with names git would quote, a symlink, a gitlink and folder entries naming a commit and a tag; on the branch the runner printed "real git file modes: 5 cases as expected". Points 1, 2 and 4 were resolved by TASK-250. That git follows a commit id to its tree is shown on real git; for a tag id it is not shown. Left and tracked nowhere else: the stale docstring at tests/unit/test_runner_cb.py:339, with no unit test of the conformance runner's two tree answers.
