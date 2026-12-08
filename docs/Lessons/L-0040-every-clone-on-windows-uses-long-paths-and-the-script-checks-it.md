# L-0040: Every clone of this repository on Windows is made with core.longpaths stored in the clone, and the script checks it

Rule: Make every scratch clone of the repository with `git clone -c core.longpaths=true` (the option after the subcommand, so it is stored in the clone's own config), check `git config --local --get core.longpaths` in the clone before any other command there, and run no git command in a clone made without it.

- Status: active
- Category: technical
- Binding: record only. Related: D-1635, D-1577, D-3633, D-3896.

## Pattern
docs/History holds file names that are longer than the Windows path limit; a plain clone stops at the checkout ("Filename too long", "unable to checkout working tree"). `git -c core.longpaths=true clone` applies the setting to the clone process only and does not store it in the new clone, so the later commands in the clone would fail again.

## Occurrences
- **2026-10-30 (session 578ea88b, D-3895, D-3896, D-3897).** The first clone script (no long paths) stopped with seven "Filename too long" errors; the decision agent corrected the form (`git clone -c core.longpaths=true`, a check after `cd`); the retry cloned clone104r2 and the failed folder was kept.
- **2026-11-21 (session dc7cf6ca, TASK-154 route, D-6928 C4).** The first clone made for the full-suite slices failed at checkout (the long path under the scratch folder, "Filename too long"); it was made again in a short path with core.longpaths (and again for TASK-155 under the scratchpad and Temp with core.longpaths) (the worker's own claim until checked).
- 2026-12-05 (session 3f15befe, D-8844 and D-8845; the worker's own claim until checked): the rehearsal script of CI revision 41 made its clones without core.longpaths and stopped with "Filename too long"; the failed clone was kept and the next script stored the setting in each clone (git clone -c core.longpaths=true).
- 2026-12-05 (session 3f15befe, D-8852; the worker's own claim until checked): for the TASK-213 scratch copy the worker added core.longpaths to a released clone command without bringing the change first, and ran the checkout in the same call before checking the setting; the copy was kept after the check.
- 2026-12-08 (session 3f15befe, D-9620; the worker's own claim until checked): the first scratch clone for TASK-256 was made without core.longpaths and stopped with "Filename too long"; the worker then deleted the failed folder with rm -rf, against the owner's standing rule on deletions, and made the next clone under a new name with `git clone -c core.longpaths=true` and the setting checked; the breach was ruled at D-9620.

## Why it happens
The earlier sessions' scripts carried the setting in their briefs and notes, not in the clone script, and the decision agent approved the script without the setting.

## Prevention and detection
- Copy the clone script from a script that has the setting and its check; read the script's clone line before the dry run.
