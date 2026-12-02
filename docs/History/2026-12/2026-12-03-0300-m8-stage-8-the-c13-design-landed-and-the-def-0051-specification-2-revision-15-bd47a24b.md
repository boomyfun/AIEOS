# Session 2026-12-03, stretch D-8318 to D-8322 (UTC+7): M8, the C13 design landed on main; specification 2 revision 15 (DEF-0051, section 10 point 11 settled as a design) drafted and recorded

> - **Status:** working record, non-authoritative; written by Claude from the checkpoint file and the decision files, before the records commit that carries it; a claim, not evidence. Owner decisions are in `docs/pre-genesis/decision-matrix.md` (DM). Every D- decision below is decided by: decision agent (A41, A51), delegated, not an owner decision.
> - **Session and transcript:** session `bd47a24b-7851-480c-b930-298c666391f9`; the worker's checkpoints are in `AIEOS-REG0-lite/checkpoints` (the file named by the session id), entries 685 to 694 for this stretch.
> - **Models:** the main session `claude-sonnet-5-5`; the decision-agent instances `claude-opus-5-5` (definition revision 15, sha256 5b9735dde7a1065af17116c64eefa9caf77bca00d9a349224d8e557154ad305d); one review run `claude-haiku-5-5` in its own session with read-only tools (D-6206: never Fable).
> - **Repository:** main 924e20bd8ec755212ef3bf0be863bb4fbc7c339a (the C13 records commit) at the start of this record; this records commit follows.

## Summary

- **The C13 design landed** (D-8318 to D-8321): the local chain of the C13 records commit (real commit 924e20bd, tree b63980c6), its branch push and branch CI read (aieos-checks 46933760862, as pre-registered), its landing on main and the main CI read (aieos-native 46933935924 and aieos-checks 46933935885, as pre-registered Part B); D-8321 ruled the item landed.
- **Specification 2 revision 15** (D-8321, D-8322): DEF-0051 is the one v0.1 blocker that is a design of the derived channel; D-8321 scoped the work as Option A (a design text only, in revision 15 of specification 2, with the check left to the later task of DEF-0051) with rules: every rule may only withhold standing; one draft and one review round (rule 8 of the rules book stays the owner's); the work stops if it grows. The draft was reviewed once by a Haiku 5.5 run (16 findings: 2 blocking, 7 wrong, 4 unsupported, 3 nits). Both blocking findings were gains of standing in my text (rules (C) and (F) let a check "count at a higher class"; rule (E) mapped a CI result onto `outcome`); draft 2 removed them and narrowed the other sentences to what the sources show; D-8322 read the fixes itself (same lineage, not reviewed again), required one wording change (draft 3: the findings that are not taken up are named by id) and ruled that no second round is needed and that rule 8's growth question is not triggered.
- **What the revision says**: section 10 point 11 is "settled by revision 15 as a design (proposed); the check is the later task of DEF-0051": for each requirement (A) strings the writer supplies, (B) the task's commits and leases from the core's own records, (C) origin and not only transport, (D) the `models` comparison and the trailer `AIEOS-Implementer`, (E) a CI re-fetch bound to the gate's step, (F) re-derivation from Git by a pinned check, a record whose support does not resolve counts as `agent_declared`; no check applies it yet, no record counts differently, and no key, payload, event or decision value changes; it sets no status.

## Disclosures

- D-8320 C6: the shape file `expected_shape_c13.txt` of the C13 records commit carries the date "2026-12-02" on its first line (from the template; the file is pinned by its hash and the date is wording only); the script `records_c13_commit.sh` held an invalid `git diff --cached --name-only $B $N` in its per-deferred-item loop, which printed git's usage text three times and gave the right answer through its fallback line (D-8318 C8: repaired in the next script made from it).
- D-8318: in checkpoint entry 685 and in the request I labelled the hashes of `records_c13_commit.sh` (a290305a...) and of `c13_msg.txt` (db593c02...) the wrong way round; the files were those of the dry run and the script binds the message by `c13_msg.sha`, so the chain checked the right bytes (found by a fresh `sha256sum`, disclosed at D-8319).
- D-8321 C2 was carried out in part and amended by D-8322: not read for the revision were D-563 in full, the working record DEF-0030, `ci_evidence.py` and `gate_records.py` in full, `intent_map.py` :1-120 and the rest of specification 2; they are required reads of the check task's contract. My sentences on the five findings the revision takes up rest on DEF-0051's one-line descriptions.
- Rule (D) and fail-closed in general lower records wherever a fact that the core records is missing, until the check task or a revision supplies it: rule (D) lowers every model comparison until the core or a pinned check records which model made a commit (specification 4 section 12 point 8 stays open on that source).
- The stale sentence at `src/aieos_bootstrap/verification_records.py` :37 is not touched.

## Counts (master plan section 6 point (6) (c) and (d)), computed by script from the deferred items

170 deferred files, 74 open and 14 with "Blocks v0.1: yes" at each commit of this stretch, unchanged by this records commit (DEF-0051 gets a Log line only).

## Lessons

None new in this records commit.

## What is next

The derived-channel check task of DEF-0051 (a contract; it reads `ci_evidence.py`, `gate_records.py`, `intent_map.py` and the working record DEF-0030 first); DEF-0132 step 3 waits on the owner question Q1, which stays drafted only (D-8316); the recount of D-8242 C5 on or after 2026-12-20. Not changed by this stretch: the owner-kept items (L3/L4, levels above L1, the auto-accept rule, emptying AIEOS_PINNED_GOVERNOR, A81 point 3, hardening or waiving P-CRED/C13, any deletion, any bound-document edit, the measurement protocol, the advisory effect, any "PASS" status, a Genesis version, the P-GH-7 run and its owner acts); the fork's question on the wording of the P-CRED check stays with the side session.
