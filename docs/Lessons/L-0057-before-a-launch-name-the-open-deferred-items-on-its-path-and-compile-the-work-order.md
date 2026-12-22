# L-0057: Before a launch, name the open deferred items on its path and compile the Work Order

Rule: Before asking for a launch, name in the request every open deferred item on the launch path, found by a recorded read-only command, and make the launch gate compile the Work Order on a scratch clone at the launch commit and refuse on failure; the decision agent checks for that compile before it approves a launch.

- Status: active
- Category: process
- Binding: record only. Related: L-0019, L-0043; decisions D-8725, D-8731, D-8735, D-8736.

## Pattern
A launch was planned and approved through several requests whose gate checked the pins, the commits, the working tree and the task's state, but never whether the session's first tool call could be answered. The repository had been past the compiler's 16 MiB limit for weeks, and an open deferred item (DEF-0142) said so, with its cause.

## Occurrences
- 2026-12-04 (../History/2026-12/2026-12-04-2040-m8-stage-8-the-def-0175-trial-launch-did-no-work-def-0178-opened-3f15befe.md, session 3f15befe; D-8735, D-8736; mine, and the decision agent's by its own statement): the one launch of TASK-207 spent a paid session that did no work, with the error of DEF-0142. Neither the worker's requests nor the decisions named DEF-0142 or compiled the Work Order.
- 2026-12-05 (../History/2026-12/2026-12-05-0531-m8-stage-8-the-switches-trial-ran-def-0179-closed-3f15befe.md, session 3f15befe; D-8831; mine): the compile gate of the switches trial was adapted from the first form of the TASK-209 compile gate, which does not copy the git-ignored local store into the clone; it refused with no_store and nothing was launched. The second form passed. Copy the newest form of a script that ran, not the first.
- 2026-12-22 (../History/2026-12/2026-12-22-2215-m8-fifth-real-run-stopped-a8e50aac.md, session a8e50aac; D-11312, D-11313; the worker's and the decision agent's): the one launch of TASK-327 spent a paid session that did no work; its Work Order was about 62,900 characters and was saved to a file. Neither the request nor the decision named DEF-0142 or this lesson, compiled the Work Order or stated its size, and the pre-run record's section 9A did not list the item.
- 2026-12-23 (../History/2026-12/2026-12-23-0530-m8-sixth-real-run-stopped-a8e50aac.md, session a8e50aac; D-11343; the worker's and the decision agent's): the Work Order of the planted task was compiled and its size stated, but its text was not read against the planted instruction. It carried the intent's text, and the paid session declined the plant (DEF-0259). Read what the session will get, not only its size.

## Why it happens
A gate is built from the failures already in mind (pins, dirty tree, wrong commit). The deferred records are many, and nothing made the launch request search them. Copying the shape of earlier launch scripts copied their blind spot.

## Prevention and detection
- Run a recorded search of the open deferred items for the launcher, the Work Order tool, the compiler and the starter, and list each hit in the launch request with why it does or does not stop the launch.
- Compile the Work Order of the exact task on a scratch clone at the launch commit, with the log as it will be, and refuse on any finding.
- Name the expected size of the Work Order in the request.
