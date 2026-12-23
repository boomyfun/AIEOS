# DEF-0261: a launched session can edit only the files that a settings rule names, and that file changes only at the owner's prompt

- Status: open
- Opened: 2026-12-23 (session a8e50aac; docs/runs/TASK-334-acceptance.md)
- Deferred by: decision agent (A41, A51), D-11376 (5) and D-11386
- Decision group: A for the code (the pre-tool hook's answer or the starter, class high); a change of the live settings file waits for the owner's permission at the prompt (master-plan.md :117, DM A73)
- Blocks v0.1: yes (concept lines 936 and 940: low human time over about 100 tasks, and the zero-friction path; as built, a launched task whose write set holds another file than the two that the settings file names cannot make its change until the owner has permitted a settings change)
- Scheduled in: M8, a task on the hook's answer for an Edit inside the write set, or a decision that another form replaces it, before the M8 exit review

## What
Carried from DEF-0149 at its closing (its Log, the entries of 2026-11-27 (1) and 2026-11-28), first from DEF-0146:
1. The starter runs the session with `--permission-prompts none`, so an Edit that no rule allows is denied. The AIEOS pre-tool hook
   allows an Edit inside the write set by exit code 0 with no decision output, which does not approve the prompt (DEF-0146, The causes
   point 1). So an Edit works only for a file that an Edit rule of the live settings file names. Today these are the DEF-0030 and
   DEF-0058 files, the write set of the real runs. DEF-0146's option (d), the hook writes an explicit allow for an Edit inside the write
   set, is the general fix and is not done.
2. The two Edit rules were to be removed after the run they were made for, on the owner's typed word (step 5e). They still stand. While
   they stand, a launched session may edit those two files without a prompt; the hook still keeps it to its write set.

What goes wrong if it is not done: each launched task on other files ends with no change, or needs the owner first.

## Why deferred
Option (d) loosens a control of the runtime and needs its own design: whether the pinned build honours a hook's allow is not measured
(DEF-0146, Limits). It was no part of TASK-334.

## Resume when
A run or a launch is planned whose write set holds a file that no settings rule names, or the M8 tasks after DEF-0255 are planned,
whichever is first.

## Depends on
Related: DEF-0146 and DEF-0149 (done, the sources), DEF-0187 (a denied prompt is not detected).

## Search before opening (rule 19 B5c)
Grep over docs/Deferred, pattern `permissionDecision|hook allow|hook approves|option \(d\)|SETTINGS_SHA256|permission rule`. Files hit:
DEF-0140, DEF-0141 and DEF-0146 (done), DEF-0149 (closed by the same records commit) and DEF-0178 (open: what a session is given besides
its Work Order, another condition). DEF-0101, DEF-0105 and DEF-0187 were read whole and do not name it. No open item names this condition.

## Log
- 2026-12-23: opened (D-11376 (5), D-11386).
