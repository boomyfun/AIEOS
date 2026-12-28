# Deferred

Work that was put off, one file per item (`Deferred/DEF-NNNN-<slug>.md`). Each file records why the item was deferred, who deferred it, and when it should resume. The general rules are in [`../WORKING-RECORDS.md`](../WORKING-RECORDS.md).

- **Status values:**
  - `open`: waiting for its condition;
  - `waiting-owner`: needs the owner's answer;
  - `resumed`: being worked on;
  - `done`: finished;
  - `dropped`: no longer wanted, with the reason.
- **Fields:** in an item that is not closed, every line above the first `## ` is the title, empty, a field of the template in its spelling, each field once, or the next line of a long value, which begins with two spaces. A note on the status follows it after a space or in brackets. `Blocks v0.1` says `yes` or `no`, each with its reason in brackets. No code block or comment stands above the text of "Resume when". The words `done`, `dropped` and `closed` (in older files) mean that the item is closed. `tests/unit/test_deferred_fields.py` checks this; it does not judge what a value says.
- **Changes:** the status changes in place, with a dated line under "Log". Files are never deleted or renumbered.
- **List of open items:** `grep -lE "^- Status: (open|waiting-owner|resumed)" docs/Deferred/DEF-*.md`.
- **Who decided to defer:** always recorded. An owner deferral quotes the owner. A decision-agent deferral cites its decision ID. A Claude proposal is labelled as a proposal, not a decision.
- **Decision group:** group B items are decided only by the owner, as in decision-matrix A41.
- **Deferral rule:** `docs/plan/master-plan.md` section 6 (revision 7) sets when an item is opened, unblocked and listed at an exit review.

## Template

```markdown
# DEF-NNNN: <title>

- Status: open
- Opened: YYYY-MM-DD (../History/YYYY-MM/<file>.md)
- Deferred by: <owner: "quote" (transcript :N) | decision agent D-NNN | Claude (proposal, not a decision)>
- Decision group: <A | B | unknown>
- Blocks v0.1: <yes (why) | no (why)>
- Scheduled in: <task or milestone | v0.2 or later (concept section 16): why>

## What
## Why deferred
## Resume when
## Depends on
## Log
- YYYY-MM-DD: opened.
```
