TASK-335 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-23, recorded 2026-12-23). Decided by: decision agent (A41, A51), D-11394; landed by D-11396; these records D-11398. Not the owner's acceptance and not a governor result. Bound to the commit 405fd88843b7130b8cdc652326cc110ae6f3773f on the branch task/TASK-335 and to the contract docs/tasks/TASK-335.yaml (sha256 def5c39decfba0bb103f13a7919d02a0a04694921a6e63b34e48424b9545977f, on main at f866741b2fa7d4bf8ea1257281c152c54189fb4e). Risk critical; 0 of the 2 changed paths are owner-kept. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0255 is closed as done; one item is opened (DEF-0262). The owner's audit of the open items was read in this stretch; no item changed because of it (D-11397).

## The change
The previous-version value of the Resume Check pin (AIEOS_PINNED_RESUME_CHECK_PREVIOUS in .github/workflows/aieos-checks.yml) is empty again, so the conformance base run accepts no older Resume Check file and the INV-010 replay step takes one accepted engine pin. It is a DM A66 change under its own decision (D-11391). Files: .github/workflows/aieos-checks.yml (:331-:332) and tests/integration/test_ci_resume_pin_logic.py (ENV_PREVIOUS_LINE and two docstrings, eight lines, no assertion changed). Two commits on main: 6ce2b84cb6c8439136c56ab0011b782ff145fe30 and 405fd88843b7130b8cdc652326cc110ae6f3773f. The change tightens a check and grants nothing.

## The acceptance criteria (D-11394 ruling (5))
- AC1: met (both diffs read whole by the decision agent).
- AC2: met (mutants M0: 0 failures; M1 and V0: 2 failures each, the two named tests).
- AC3: met.
- AC4: met, with the reading that the suite's clone differs from the contract's base commit by the contract file only.
- AC5: met: the CI of the task branch, mismatches 0, both workflows succeed; 4641 unit, 312 integration and 251 property tests; exactly the two named base tests fail; one accepted engine pin; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); 0 owner-kept paths; the conformance base run passes with the base's Resume Check file equal to the pinned version.
- AC6: met (reviews and evidence profile below).
- AC7: met by these records.

## Reviews and evidence
- Three reviews, all naming the tip: R1 (claude-haiku-5-5, agent a455014456ba07b6a) is the other_model_review; R2 (claude-opus-5-6, agent a9ab97ca849930dd5) is the decision_agent_review of the cross-model pair; R3 (claude-opus-5-6, agent a44ef26a0098fb43d) stands for human_review. R2 and R3 are same-lineage evidence, not independent. No finding is B.
- The evidence profile of critical is complete: the CI's tool entries, the pair R1 with R2, R3 for human_review, and the property_test entry.
- The property_test entry, plainly: the CI's property tests cover the related invariants only in part. None covers the INV-010 replay entry or the accepted-version rule, so the entry is met by type and is not coverage of this change.

## The CI of main at the landed commit
aieos-checks run 51344729610 and aieos-native run 51344729687: both succeed, "mismatches: 0". The task steps print "no task", since no commit is outside main. The conformance base run has outcome pass with the base's Resume Check file equal to the pinned version; 1 accepted engine pin; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path); OPS-002 0 of 2; SEC-001 and SEC-002 0; SEC-003 one changed path under .github/.

## Limits
- The contract's KNOWN LIMITS (1) to (6), 'Blocks v0.1: no' for each: (1) the tests compare the workflow's text and a model of the rule; they do not run the workflow; (2) that nothing else in the workflow changed is checked by reading the exact diff, not by the tests; (3) OLD_PIN and its assertions stay although no workflow line holds that value as the previous version; (4) a later task that upgrades resume_check.py must set the previous value again in its own A66 step; (5) both decision-agent reviews are of the worker's model family; (6) nine earlier contracts with a path under .github/ declare risk high; DEF-0262 holds it.
- Seven accepted limits of the reviews, 'Blocks v0.1: no' for each (no wrong answer can follow; none is fixed inside the task, because AC1 fixes the exact lines and a second push would cost a full round for wording): L1 a doubled assertion in test_the_landing_passes; L2 test_no_added_line_holds_a_forbidden_word compares only constants, tied to the workflow by test_each_new_line_is_in_each_step_exactly_once; L3 the docstring's "no accepted engine" half is held by two other tests, and its line break; L4 two wording points, true as written; L5 no test reads the wording of :331 (KNOWN LIMITS (1), (2)); L6 loose wording of contract T1, the contract is not edited; L7 the property tests cover the related invariants only in part (above).
- One point is not a limit: a comment at aieos-checks.yml :344-:345 is no longer true (the pinned version did write later records). It is one dated entry on DEF-0024 for the next revision of the workflow.

## Departures and slips
- The landing chain stopped once before the push (two messages held two calls each) and was released again (D-11396); nothing was pushed by the stopped release.
- Slips of the chains of D-11388 to D-11396, as the decisions that follow each chain name them: a SAY call between reviews, one call that shared a message with a Write, late compaction steps, one Read of a wrong lesson path and one unreleased read-only Glob. None changed a project file or a ref.

## Items
- Done: DEF-0255.
- Opened: DEF-0262.
- A dated entry: DEF-0024 (stays open).
- Stay open for the contract's reasons (rule 23 list, contract :10): DEF-0030, 0031, 0101, 0115, 0121, 0137, 0139, 0148, 0152, 0155, 0162, 0168, 0211 and 0213. DEF-0213 is not related under B5b.

## Numbers
- Items opened 1, closed as done 1, dropped 0; dated entries on other open items 1 (DEF-0024); accepted limits 13 (6 of the contract, 7 of the reviews). Open items 78 before and 78 after; with 'Blocks v0.1: yes' 12 before and 13 after.
- Master plan section 6 point (6) (c): DEF-0255 was opened in batch 28 and was open at that batch's end, so its closing counts toward batch 28: that batch's remaining figure falls from 14 to 13, and owed in all falls from 94 (docs/runs/TASK-334-acceptance.md, its Numbers) to 93. TASK-335 closed an item as done, so it is a clean-up task, the fourth accepted task of batch 29.
- Running totals (the values before are those of docs/runs/TASK-334-acceptance.md): first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 4; batch 25 0; batch 26 18; these make 56. Batch 27 24. Batch 28 13. Together 93. The batch count at main is read after the records commit by count_batches.py.
