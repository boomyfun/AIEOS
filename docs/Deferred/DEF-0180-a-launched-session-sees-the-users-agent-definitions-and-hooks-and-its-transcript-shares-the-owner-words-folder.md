# DEF-0180: a launched session sees the user's agent definitions and hooks, and its transcript shares the folder that is searched for the owner's words

- Status: open
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-0531-m8-stage-8-the-switches-trial-ran-def-0179-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8832, D-8833 and the decision that approves the records commit
- Decision group: unknown (the starter's arguments or the user's own configuration; a change of the user's settings, agents or hooks is the owner's or the decision agent's by its own row)
- Blocks v0.1: yes (fail closed until an analysis shows otherwise)
- Scheduled in: M8, to be analysed before the M8 exit review

## What
In the switches trial of TASK-212 (transcript 7149dcabe073ec68aab5ed7d9c615280c4db10fb2645832e7c5afe020d217258, build 2.1.334):
- the session saw the user-level agent definitions and tried to start the decision agent (aieos-decider); the AIEOS hook refused the call as uncovered;
- the user's own guard hooks applied to the session (one Edit was refused for text before the tool call);
- the session's transcript was written into the same project folder (.claude/projects/E--AIEOS) whose transcripts are searched for the owner's words.

If this is not done: a launched session can act on instructions of the user's configuration that are not in its Work Order, can try to obtain project decisions, and a search for the owner's words could meet text of a launched session.

## Why deferred
Observed after the trial's own criteria; any change of the starter or of the user's configuration is its own decision.

## Resume when
With the analysis of DEF-0178, before the next launched session is used for more than a trial.

## Depends on
DEF-0178; DEF-0177 (the pinned build); DM rows on the owner's words and on the user's configuration.

## Log
- 2026-12-05: opened, in the records commit of the switches trial (TASK-212).
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8883 and the decision that approves the records commit): seen again in the launch of TASK-214 (transcript ca043470-9567-4b2e-8600-02748bcab707, build 2.1.334): the session called the Agent tool once for aieos-decider; the AIEOS hook refused it as uncovered; the session said the project asks for that check, went on within its write set, and said so.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8902 and the decision that approves the records commit): seen a third time in the launch of TASK-215 (transcript 47e7d26c-a0f2-4515-808d-def1a9214a49, build 2.1.334): one Agent call to aieos-decider, refused by the AIEOS hook as uncovered; the session said so and stayed within its write set. The launched session also wrote a usage entry into the user's plugins folder (store/cc-plugin-agents-md_builtin-b049b47b3618.json); the marketplace list under plugins/synced was refreshed in the same second (its writer not shown).
