# DEF-0177: the starter pins one runtime build and refuses after every app update

- Status: open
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
