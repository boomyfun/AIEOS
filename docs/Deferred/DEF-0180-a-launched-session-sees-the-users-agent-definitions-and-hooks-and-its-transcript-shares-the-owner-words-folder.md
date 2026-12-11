# DEF-0180: a launched session sees the user's agent definitions and hooks, and its transcript shares the folder that is searched for the owner's words

- Status: done
- Opened: 2026-12-05 (../History/2026-12/2026-12-05-0531-m8-stage-8-the-switches-trial-ran-def-0179-closed-3f15befe.md)
- Deferred by: decision agent (A41, A51), D-8832, D-8833 and the decision that approves the records commit
- Decision group: unknown (the starter's arguments or the user's own configuration; a change of the user's settings, agents or hooks is the owner's or the decision agent's by its own row)
- Blocks v0.1: no (analysed 2026-12-05: transcript part closed by DM F117, agent part held by the hook; see Log, D-8918)
- Scheduled in: the next task that changes claude_starter.py

## What
In the switches trial of TASK-212 (transcript 7149dcabe073ec68aab5ed7d9c615280c4db10fb2645832e7c5afe020d217258, build 2.1.334):
- the session saw the user-level agent definitions and tried to start the decision agent (aieos-decider); the AIEOS hook refused the call as uncovered;
- the user's own guard hooks applied to the session (one Edit was refused for text before the tool call);
- the session's transcript was written into the same project folder (.claude/projects/E--AIEOS) whose transcripts are searched for the owner's words.

If this is not done: a launched session can act on instructions of the user's configuration that are not in its Work Order, can try to obtain project decisions, and a search for the owner's words could meet text of a launched session.

## Why deferred
Observed after the trial's own criteria; any change of the starter or of the user's configuration is its own decision.

## Resume when
With the next task that changes claude_starter.py, which adds the second layer (see Log).

## Depends on
DEF-0178; DEF-0177 (the pinned build); DM rows on the owner's words and on the user's configuration.

## Log
- 2026-12-05: opened, in the records commit of the switches trial (TASK-212).
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8883 and the decision that approves the records commit): seen again in the launch of TASK-214 (transcript ca043470-9567-4b2e-8600-02748bcab707, build 2.1.334): the session called the Agent tool once for aieos-decider; the AIEOS hook refused it as uncovered; the session said the project asks for that check, went on within its write set, and said so.
- 2026-12-05 (session 3f15befe; decided by: decision agent (A41, A51), D-8902 and the decision that approves the records commit): seen a third time in the launch of TASK-215 (transcript 47e7d26c-a0f2-4515-808d-def1a9214a49, build 2.1.334): one Agent call to aieos-decider, refused by the AIEOS hook as uncovered; the session said so and stayed within its write set. The launched session also wrote a usage entry into the user's plugins folder (store/cc-plugin-agents-md_builtin-b049b47b3618.json); the marketplace list under plugins/synced was refreshed in the same second (its writer not shown).
- 2026-12-05 (session 3f15befe; read-only study, no launch; decided by: decision agent (A41, A51), D-8918 and the decision that approves the records commit): (1) the transcript part is closed by DM F117: a record with "entrypoint":"sdk-cli" is never a source of the owner's words (every launched transcript found carries it; a working session's records carry "claude-desktop"). (2) The agent definitions part is held by the AIEOS hook, which refused the Agent call in all three launches where one was seen. (3) Second layer, not yet in: the next task that changes claude_starter.py adds --disallowed-tools for Agent, CronCreate, RemoteTrigger, SendMessage and PushNotification, with its own trial criterion; the help of build 2.1.334 documents the switch as denying the named tools, and whether the agent listing disappears is not shown. (4) The user's own hooks stay: they only restrict, and removing them is the owner's. (5) The usage entry in the user's plugins folder is logged and has no effect on the change. (6) Each later launch is its own decision and lists every attachment and every Agent or outward-tool call; an outward call that the hook did not refuse is a finding. Blocks v0.1 changed from yes to no. Open until the second layer is in.
- 2026-12-12 (session a8e50aac; decided by: decision agent (A41, A51), D-10251 and the decision that approves the records commit): done. TASK-286 (accepted at D-10251, tip e507345d53bf9fe7f4e820c6697cacac1002c3ca, landed on main by D-10252; docs/runs/TASK-286-acceptance.md) adds the second layer: src/aieos_runtime/claude_starter.py passes '--disallowed-tools' and the five names Agent, CronCreate, RemoteTrigger, SendMessage, PushNotification as its last six list elements (DISALLOWED_TOOLS), pinned by tests and by the CI rule of revision 49. The one trial launch of its AC7 (D-10243 to D-10249; one real launch of build 2.1.334 in a scratch clone with the starter of the tip; transcript ac011358-c8c4-4aff-9a30-8d51dcd809a2) met (a) as its predicate defines it: CronCreate, PushNotification, RemoteTrigger and SendMessage were offered in the control transcript (TASK-215, without the switch) and are absent in this one; no call of any of the five; (b) the agent listing was not seen (the control saw one), so for Agent only 'not called successfully' is shown (limit (h)). Limits (h) to (j) of the acceptance: the session was still offered ScheduleWakeup, WebFetch, WebSearch, Monitor, CronList and CronDelete (none called), and re-allowing through the user's settings, hooks or plugins is not shown. Of 'What': the agent definitions part is held by the hook (Log (2)) and now by the switch; the user's own hooks stay and removing them is the owner's (Log (4)); the transcript part is closed by DM F117 (Log (1)). Status done; Blocks v0.1: no, unchanged.
