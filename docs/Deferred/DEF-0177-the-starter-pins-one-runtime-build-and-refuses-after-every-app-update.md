# DEF-0177: the starter pins one runtime build and refuses after every app update

- Status: done
- Opened: 2026-12-04 (../History/2026-12/2026-12-04-1230-m8-stage-8-specification-revision-21-the-commit-model-design-def-0177-opened-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8645 and D-8647
- Decision group: A (the pin, its CI rule, and any change of how the pin is kept)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise: no launch runs, so the commit-model fact of DEF-0175 cannot be made)
- Scheduled in: M8, with the tasks of DEF-0175

## What
src/aieos_runtime/claude_starter.py pins one build of the runtime by path and SHA-256 (2.1.326), and the CI's starter rule checks that form. The desktop app updates itself and removes the pinned build (on 2026-12-04 only 2.1.330 and 2.1.334 were installed), so `aieos launch` refuses until a new pin is decided. No pin that follows the app's updates is designed without a decision, since it would weaken a check.

If this is not done: no session can be launched, and every check that needs a launch waits.

## Why deferred
Found while designing DEF-0175; a new pin and any change of the rule are their own decisions.

## Resume when
With step 3 of the DEF-0175 task outline.

## Depends on
DEF-0175; specification 7 section 3 (`aieos launch`).

## Log
- 2026-12-04: opened, in the records commit of specification revision 21.
- 2026-12-04 (session 3f15befe; decided by: decision agent (A41, A51), D-8716, D-8718 and the decision that approves the records commit): TASK-206 (main b06e89a1) pins build 2.1.334. The CI does not pin EXE_SHA256 (its EXE_RE accepts any version folder), so only the unit test and the run-time hash check guard the hash; a new app version removes the build again. The item stays open.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8841, D-8842, D-8846 to D-8848 and the decision that approves the records commit): step 1 of five landed. The design: the starter pins a copy of the build, bytes unchanged (the same SHA-256, 2d475c75...), kept in C:\Users\Admin\AIEOS-runtime\builds\<version>\, out of reach of the app's updates; measured once in the scratchpad (the copy alone ran --version and --help, the help byte-identical to the pinned build's, with no change to the app's folders or the user's config listings). The five steps: (1) CI revision 41 widens the starter rule to both folder forms (main 8ce2557d; its refusal text now names revision 41); (2) the copy of build 2.1.334 is made (done, builds\2.1.334\claude.exe, hash checked); (3) a task changes EXE_PATH, the docstring limit and the tests, and adds DISABLE_AUTOUPDATER=1 to ENV_FIXED; (4) the CI rule narrows to the new form; (5) one real launch with listings before and after shows no update or reinstall. The item stays open until step 4 is on main and step 5 is seen. The "What" section above names build 2.1.326, the state when opened.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51, A92), D-8863, D-8864 and the decision that approves the records commit): step 3 of five landed: TASK-213 (commit 61517cea, acceptance docs/runs/TASK-213-acceptance.md) pins the copy builds\2.1.334\claude.exe with the unchanged SHA-256 and adds DISABLE_AUTOUPDATER=1; its effect is not measured. Steps 4 (narrow the CI rule) and 5 (the launch check) remain; the item stays open.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8867 to D-8871 and the decision that approves the records commit): step 4 of five landed: CI revision 42 (main 91836b1e) accepts EXE_PATH only in the form C:\Users\Admin\AIEOS-runtime\builds\<version>\claude.exe; its refusal text names revision 42. Only step 5 remains (one real launch with listings before and after showing no update or reinstall of the build); the item stays open until it is seen.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8882, D-8883 and the decision that approves the records commit): step 5 ran once (TASK-214, acceptance docs/runs/TASK-214-acceptance.md). launch check: NOT PASS (item 3, plugins time changed; writer unknown); items 1-2 hold; build, app, .local and the pinned hash unchanged. The item stays open. A second check, with a predicate fixed and decided before its launch, is wanted before 2026-12-11 (D-8883 C5).
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8901, D-8902, D-8904 and the decision that approves the records commit): second launch check (TASK-215): no FAIL; two BRING items judged by the decision agent (D-8902): item 2, one Agent call (aieos-decider) refused by the hook as uncovered (DEF-0180); item 3, the three allowed plugin files rewritten at the launched session's start (a usage entry naming the launched session, the marketplace list, a round id), no installation content; build, app, .local and the pinned hash unchanged; result: PASS within the limits of the predicate (one run; it does not show that DISABLE_AUTOUPDATER prevented anything). The first check's NOT PASS (TASK-214) stands. Closed as done (docs/runs/TASK-215-acceptance.md). To adopt a newer build later: copy it into C:\Users\Admin\AIEOS-runtime\builds\<version>\ and check its hash (as D-8842), then a task that changes EXE_PATH, EXE_SHA256 and the tests under the CI rule of revision 42. Limits that remain: the CI rule does not pin EXE_SHA256 (the unit tests and the run-time hash check guard it), and the kept copy ages until such an update.
