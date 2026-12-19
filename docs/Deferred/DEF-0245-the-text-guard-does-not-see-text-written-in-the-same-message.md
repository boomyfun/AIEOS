# DEF-0245: the text guard does not see text written in the same message after it runs

- Status: open
- Opened: 2026-12-18 (D-10895 (3); docs/runs/TASK-309-acceptance.md, section "Correction (D-10895)")
- Deferred by: decision agent (A41, A51), D-10895 and D-10898
- Decision group: A (the self-build's own text guard, a Claude Code hook outside the repository; any change to it or to the settings that run it is its own decision under DM A73, and an act at a permission prompt is the owner's)
- Blocks v0.1: no (a guard of the self-build's working discipline, not part of the product; it fails open, and the decision agent's scan at each request covers what it misses)
- Scheduled in: v0.2 or later (concept section 16): not a contract breach, not a check or governor result, no lost record, no secret and no owner matter (master plan section 6 point (6) (g)); the redesign is a detour from the roadmap now (D-10895 (3))

## What
- The guard (aieos_textblock_guard.py, installed on 2026-10-17 with the owner's permission, DEF-0073) runs before each tool call and refuses the call when the message that holds it also holds text. Its judge() allows the call when the last assistant or user record of the transcript is a user record (a tool result), because the pending message has no record yet (its own header comment, lines 12 to 16). So text streamed in the same message is seen only when its record happens to be written before the hook runs.
- The effect, counted by machine (D-10895 (1)): after :286105 through :297685 of the main transcript of session a8e50aac-87a1-4948-a7ea-3f7e99a12969, 31 messages held text beside a call; the guard refused 4 and 27 ran.
- No change to a hook that runs before the call can see text that is not yet written. A possible design refuses the next call when the previous call's message held text (one call late); it is a design task, not made now (D-10895 (3)).
- Stale text: the guard's header still says "Not installed; any install needs the owner's own word (DEF-0073)." (line 17), though it is installed (DEF-0073, Log of 2026-10-17). It is noted here and not changed.

## Why deferred
The decision agent ruled the redesign a detour from the roadmap now and replaced the missing cover by its own scan of the transcript at each request (D-10895 (3) and (4)). Any change to the guard is its own decision under DM A73.

## Resume when
When a decision of the decision agent takes up the redesign of the guard (DM A73), or the owner asks.

## Depends on
Nothing. Related: DEF-0073 (done: the guard's earlier fix and install) and DEF-0076 (open: what the product adapter's hooks must expect).

## Search before opening (rule 19 B5c)
Run read-only at main over docs/Deferred, ignoring case, with the pattern `textblock|text guard|text-block|PreToolUse|transcript_path|not yet in the transcript|record not yet written`; the whole output has 15 lines: DEF-0073 :1, :11, :13, :25, :26, :27; DEF-0076 :11, :14; DEF-0084 :30; DEF-0092 :11; DEF-0140 :13; DEF-0143 :11; DEF-0146 :14, :22, :23. Done items: DEF-0073 (this guard's earlier fix; its Log names "the record not yet written" as one possible cause of a missed refusal, left unknown then), DEF-0140, DEF-0143 and DEF-0146 (the runtime's hooks in the real runs). Open items: DEF-0076 :11 and :14 (the product adapter's hooks: a hook may not fire, or not refuse, for every tool; an input to the adapter, not this guard), DEF-0084 :30 and DEF-0092 :11 (the product adapter's PreToolUse program). Ruling (D-10898): no open item names this condition of this guard, so it is a new item, not an entry under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10895, D-10898).
- 2026-12-19: the guard's timeout (decided by: decision agent (A41, A51), D-10916, D-10924): by D-10916's Grep of the main transcript of session a8e50aac-87a1-4948-a7ea-3f7e99a12969, the guard's hook was cancelled at its timeout of 10000 ms in 661 records (hook_cancelled, timedOut true, timeoutMs 10000; no other hook was cancelled), and a cancelled hook lets the call through, so the guard fails open far more often than the What section states. In :303206 to :304304 the pattern of D-10895 (1) (docs/runs/TASK-309-acceptance.md :92) matched 9 records: the guard refused 4 (refusal records :303345, :303675, :303859, :303959) and 5 calls ran, 2 of them writes; the chain went on past the refusals, a deviation ruled in D-10916. From :306299 the same pattern matched 2 more records (:306496, :306784), neither refused nor cancelled, both scratch writes that ran, ruled in D-10924. No change to the guard, its timeout or the settings is made; the decision agent's scan with that pattern at each request stays the cover. The item stays open.
- 2026-12-19 (decided by: decision agent (A41, A51), D-10957 and D-10958): over the main transcript of session a8e50aac-87a1-4948-a7ea-3f7e99a12969, the guard's hook was cancelled at its timeout of 10000 ms in 1013 records through :316684 and in 334 of :305099 to :316684 (TASK-312's stretch), against 661 at D-10916 (counts by script, t312/rec/guard_to312.txt and guard_to312_t.txt, pinned in docs/runs/TASK-312-acceptance.md); a cancelled hook lets the call through, so the guard now almost never decides; in that stretch the pattern of D-10895 (1) matched 24 records, each ruled where it arose, one beside the push 2 call (:309393, D-10932); the decision agent's scan at each request stays the cover. No change to the guard. The item stays open.
