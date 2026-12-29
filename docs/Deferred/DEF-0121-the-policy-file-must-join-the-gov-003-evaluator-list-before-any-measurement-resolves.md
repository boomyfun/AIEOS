# DEF-0121: .aieos/project.yaml must join the GOV-003 evaluator list before any measurement of the runtime resolves through the core (found at TASK-117, K3)

- Status: done
- Opened: 2026-11-05 (session a0a0bdef-5258-47a7-94c1-6ba559edca43; TASK-117)
- Deferred by: decision agent (A41, A51), D-4776
- Decision group: A (self-build); the change itself is under DM A66
- Blocks v0.1: no (no reading above low is allowed and no measurement resolves through the core)
- Scheduled in: v0.2 or later (concept section 16): no reading above low is allowed and no measurement resolves through the core; the change needs the owner's reversal of A82, and the matter itself stays the owner's

## What
After TASK-117 the Resume Check's runtime.max_risk comes from the declaration in .aieos/project.yaml at the base. The file is not on the pinned EVALUATOR list of the workflow (aieos-checks.yml:481-491). The contract settled K3 for this task: the file does NOT join the list now, because INV-004's path rule refuses any task commit that touches .aieos/ (aieos-checks.yml:1744-1747) and, while spec-02 section 10 point 12 is open, no reading exceeds low (spec-02:247 and :248 at X3), so an unnoticed change of the file cannot raise a tier above low. Before any measurement resolves through the core, a change to the file must be reported like any other evaluator change.

## Resume when
Before any `measurement` value is made to resolve through the core, or before any reading above low is allowed.

## Follow-ups owed
- A change to the workflow's evaluator list (a change under .github/, critical, its own decision under DM A66 with an exact diff, pins and the pair of reviews). Not part of TASK-117's acceptance.

## Depends on
TASK-117 (AC7, K3); spec-02 section 10 point 12 (the owner's); DEF-0101.

## Log
- 2026-11-05: opened at the acceptance of TASK-117.
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass E decision D-5258): read in full; the Resume-when event (before any measurement value resolves through the core, or any reading above low is allowed) is not met; the change would be under .github/ and its own A66 decision. State: open; Blocks v0.1: no (no reading above low is allowed and no measurement resolves through the core); Scheduled in: none.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): a correction of a line citation, read at 96f2a658: the EVALUATOR lists of .github/workflows/aieos-checks.yml now begin at :529 and :601 (the item cites :481-491). Status and schedule unchanged by this line.
- 2026-12-18 (session a8e50aac; D-10823, decided by: decision agent (A41, A51), D-10823; recorded by D-10835): not done. TASK-306 was first written for this item and stopped before any commit, because DM A82 (owner, 2026-11-25) keeps .aieos/project.yaml and src/aieos_runtime/** out of the EVALUATOR lists; the owed change needs the owner's reversal of A82 first. Under master plan revision 21 it is no longer a planned clean-up item: D-10823 records why it cannot be closed as done, and closes, drops or moves nothing. Status, Blocks and Resume-when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "none"). The matter is the owner's: the change needs the reversal of A82 (Log of 2026-12-18). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11912 (3)): the reversal of row A82 that this item waited for is given, for `.aieos/project.yaml` only: decision matrix row A106, reading (6). `src/aieos_runtime/**` stays outside the lists. The file joins both lists of the workflow before any reading above low is allowed; that change is its own decision (row A66). No new finding. The item stays open until the lists are changed. Status and Blocks v0.1 are unchanged.
- 2026-12-29 (session 4f6b121c; TASK-373, docs/runs/TASK-373-acceptance.md; decided by: decision agent (A41, A51), D-11921; landed at D-11922): done. `.aieos/project.yaml` stands in both EVALUATOR lists of aieos-checks.yml (revision 57); row A106, reading (6), reverses row A82 for this file only, and `src/aieos_runtime/**` stays outside the lists. Three commits, 16 added lines outside tests; the third commit came after the first reviews. A correction of the section "What": the INV-004 path rule refuses a task commit that touches .aieos/ on a task branch only, not every such commit; on main it judges no changed path, unless main was moved back. Limits: a report is no refusal; and a push of main can change the file with no report by three routes: main's previous tip is reached only through a later parent of a merge; the new tip does not descend from the previous one; main is moved back before the run of a push fetches it, while a commit left out of main names a task. In the second, and at the move back in the third, the run is red all the same, for the conformance base run refuses such a previous tip (by reading, not tried). The first two stand in the paragraph of revision 57, the third does not yet. All three are carried in DEF-0030.
