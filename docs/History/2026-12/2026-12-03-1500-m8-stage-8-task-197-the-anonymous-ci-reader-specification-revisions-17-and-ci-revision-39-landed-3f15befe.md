# Session 2026-12-03, stretch D-8455 to the records of TASK-197 (UTC+7): M8, the ci_runs supply, specification 2 revision 17 and specification 7 revision 17, workflow revision 39 and TASK-197 (the anonymous reader of one CI run, not wired) to main

> - **Status:** working record, non-authoritative; written by Claude from the checkpoint file and the decision files, before the records commit that carries it; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM); this stretch makes none and claims none. Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.
> - **Session and transcript:** session `3f15befe-7f30-47aa-ba55-0ddcddbd8ac0`; the worker's checkpoints are in `AIEOS-REG0-lite/checkpoints` (the file named by the session id), entries 843 onwards for this record.
> - **Models:** the main session `claude-sonnet-5-5` (the worker); the decision-agent instances `claude-opus-5-5` (definition revision 15, sha256 5b9735dde7a1065af17116c64eefa9caf77bca00d9a349224d8e557154ad305d); review runs `claude-haiku-5-5` in their own sessions with read-only tools (the specification drafts, D-8465; TASK-197, D-8484 and D-8487). The reviews are same-vendor, not independent.
> - **Repository:** main 394c7de274f007321b72e71669f28ae62ae394fc at the start; the TASK-196 records at b4759057f355f01b8a860efa81ab9037b40be66f (D-8455 to D-8457); specification 2 revision 17 and specification 7 revision 17 with DM rows F101 and F102 at ca1ad471ba3b78c8094f6206581ded43088557af (D-8467 to D-8469); workflow revision 39 at 8f1f166c9d3a4e02c629e65b7116a8c2785c8cc4 (D-8471 to D-8474, DM A66); the contract of TASK-197 version 1 at e396995bc92726216d322f7bd33dc0873525213c and version 2 at 202b8f4a5e889accf92c10fa190c23f2251db9ef; the task commit 97a5219be76f4075b91b5cc4ba33ac8d9367c681 (D-8496).

## Summary

- **The ci_runs supply** (D-8459 to D-8461): a measured probe showed that one CI run and its jobs can be read without a sign-in, and its logs cannot; so no owner question arose. The design: one small network reader in the core, pinned to this repository, without a sign-in, failing closed, listed as an evidence-defining path (D-8461, D-8462: http.client, an injected connection, a socket guard in the local tests).
- **Specifications** (D-8465 to D-8469): specification 2 revision 17 (the re-fetch of rule (E), the ci_fetch record form, the logged answers) and specification 7 revision 17, rows F101 and F102.
- **Workflow revision 39** (D-8471 to D-8474): deterministic_rule lets src/aieos_bootstrap/ci_read.py import http, and nothing else.
- **TASK-197** (D-8475 to D-8496): contract version 1, a first task commit and a Haiku review whose findings (a job run id of another type, text that UTF-8 cannot encode, NaN, a repeated step number, test gaps) were fixed under contract version 2; the CI reads version 1 only (D-8493); a second Haiku review with no blocking finding; the suite 3745/269/232; base tests 4223 run, 3 failed (the three pins); branch CI as pre-registered; accepted (D-8495); landed (D-8496); the main CI read: matched its pre-registration (aieos-checks 47101415141, 26 success; aieos-native 47101414954, 19 success).
- **DEF-0051 stays open** and keeps "Blocks v0.1: yes": the wiring remains.

## Departures

- D-8463: the first guarded suite run failed on a relative tree path; rerun with an absolute path.
- D-8465, D-8466: a condition quoted the draft text wrongly; stopped and corrected.
- D-8473: a route's check of the remote refs after a push expected the wrong order; the push was the released one.
- D-8476, D-8486, D-8491: the owner's guard refused three commands of the worker before they ran; one also held an addition no decision had released.
- D-8478, D-8479, D-8488: scripts that make push routes failed their own checks before any use.
- D-8493: the route to version 2 assumed the CI would read it; the local run refused before any push.

## Counts (master plan section 6 point (6) (c) and (d))

170 deferred files, 74 open and 14 with "Blocks v0.1: yes" at this records commit, as its commit script checks; DEF-0051 gets a Log line only (no status and no "Blocks v0.1" line changes).

## What is next

The wiring task of DEF-0051; then DEF-0132 step 3; the P-GH and P-LOC plan; the recount of the D-8242 C5 item on or after 2026-12-20.
