# Session 2026-12-08, stretch D-9520 to D-9541 (UTC+7): M8, the file-mode check reads trees raw

> - **Status:** working record, non-authoritative; written by Claude from the decision files and its own session, before the records commit that carries it; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.

- Conformance files revision 16 (DM F140) and revision 17 (DM F141): the runner's read stand-in answers a tree raw, and also its type.
- TASK-249, DEF-0166's first task, was built and pushed to its branch, then not accepted (D-9531): a review found that "cat-file tree" follows a commit or tag id, so an id that was refused before would have been read as a tree. It was never landed; its contract and branch stay.
- TASK-250 supersedes it: each id's type is read before the id is read as a tree. Tried, contracted, built, reviewed three times, accepted and landed on main with its CI clean (D-9533 to D-9541). Full account: `docs/runs/TASK-250-acceptance.md`.
- DEF-0193 opened: three other readers still read a git tree as text.
- Departures: a released CI fetch run with a redirect and added commands (D-9530, lesson L-0030); the first trial's edit script refused on lines over 120 characters, nothing written (D-9534); a clone's diff written to a scratch file where a read-only diff was allowed (D-9536); a limit sentence copied into two contracts without a search for an existing real-git test (D-9540, lesson L-0004); the landing request did not quote the contract's success clause (lesson L-0059).
- Next: DEF-0166's second task (a CI step on a real git repository, its own decision under A66), then `aieos defer`. A fifth real run is its own request, not before 2026-12-11 (D-9357); the sign-in of launched sessions ends between 2026-12-11 and 2026-12-14 and its renewal is the owner's act.
