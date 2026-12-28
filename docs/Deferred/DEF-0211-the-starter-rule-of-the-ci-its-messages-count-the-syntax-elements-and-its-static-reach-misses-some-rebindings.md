# DEF-0211: the starter rule of the CI: its messages count the syntax elements, and its static reach does not see a rebinding by globals, setattr or vars or a star import other than from os

- Status: open
- Opened: 2026-12-12 (docs/runs/TASK-286-acceptance.md; reviews R1 3 and 7, R2 Q3; contract limits (b) and (c))
- Deferred by: decision agent (A41, A51), D-10251 and the decision that approves the records commit
- Decision group: A (a change of the CI workflow's starter rule is its own A66 decision)
- Blocks v0.1: no (the rule only adds to the unit tests and the review; a runtime rebinding needs code in src, which the review and the CI gate G0 see; none can make a check give a wrong result today)
- Scheduled in: v0.2 or later (concept section 16), with the next CI revision that changes the starter rule (.github/workflows/aieos-checks.yml, check_starter): messages and static reach only

## What
- The starter rule of revision 49 reports 'must take one list of exactly 14 elements (revision 20)': 14 is the count of syntax elements (the starred DISALLOWED_TOOLS counts once), while the runtime list has 18; its label says revision 20 on a count that revision 49 changed; and the element-mismatch message ends '(revision 20)' for every kind, the starred one included (aieos-checks.yml :2094, :2104-2105).
- The rule is static: a star import other than from os, or a runtime rebinding through globals, setattr or vars, is not refused by it (its import checks refuse only 'from subprocess import' and 'import subprocess as', :2065-2068; a second module-level binding of DISALLOWED_TOOLS is refused, :2143-2144).

## Why deferred
Found at the acceptance of TASK-286 as wording and static reach, none of which can make a check give a wrong result today; the rule is pinned by an A66 commit and needs its own decision.

## Resume when
With the next CI revision that changes the starter rule, or when the starter's list changes again.

## Depends on
TASK-286 accepted (done, D-10251).

## Search before opening (rule 19 B5c)
Grep of docs/Deferred (check_starter, STARTER_ARGS, starter rule, revision 20, 14 elements, element-mismatch, setattr, star import; case-insensitive): DEF-0140 :21, DEF-0146 :20, DEF-0151 :17 and DEF-0177 :11, :27 name the rule that pins the starter's list, not its messages or its static reach; DEF-0188 :11, :16, DEF-0205 :14, DEF-0207 :17 and DEF-0182 :28 name static-reading limits of OTHER checks (setattr, globals(), star import): none is the same condition, so this is a new item.

## Log
- 2026-12-12: opened (docs/runs/TASK-286-acceptance.md, D-10251).
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "the next CI revision that changes the starter rule (.github/workflows/aieos-checks.yml, check_starter)"). Status, Blocks v0.1 and Resume when are unchanged.
