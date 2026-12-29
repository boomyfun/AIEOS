# TASK-375: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-29)

Decided by: decision agent (A41, A51), D-11942. Not the owner's acceptance. Effect: advisory. Bound to the commit 25dae13db491b00419dd80d4678679b43e3ddcc3 on the branch task/TASK-375 (one commit on main 56d7d996e4bd067f2851cc3a3136a062daed402a) and to the contract docs/tasks/TASK-375.yaml (base_commit 3fd6261c618f070cf02491e08d207a6c2c60531f). Risk critical; owner_kept_act false: the owner allowed this change (decision matrix row A108). No human reviewed this change. The writer, the decision agent and both decision agent reviews are the same model (claude-opus-5-6), so those reviews are not independent; the review by claude-haiku-5-5 is the only one by another model, and it is of the same maker.

## What the task did
- The contract that `aieos run` writes for a drafting task, and the one that `aieos import` writes, now name the check "constitution" in the G3 line where they named "review". No CI step is a review, so a drafting task could never be accepted (finding F5 of docs/plan/v0.2-plan.md).
- Docstrings of eval_inputs.py and gate_records.py say what the seven steps of that check do not judge. Three test files follow.
- In plain words: a right draft made by an AI can now be accepted, when the machine's rule checks pass and the reviews are there.
- **What a passed G3 does not say.** It says nothing about the quality of a proposal, and nothing about whether all three proposal files are there. Only the reviews judge that.
- **Built, not run:** no drafting task has been launched. The policy file holds no grant, so none can be leased. The trial of step 6 of piece A runs again on the landed code.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## The comparison with the base (D-11936 (4))
The product's path rule would call this task a weakening of evidence, because two changed files, `src/aieos_bootstrap/eval_inputs.py` and `src/aieos_bootstrap/gate_records.py`, stand on the evidence-defining list. That rule is a stated over-approximation, and the comparison with the base decides (governor specification, line 44). The comparison was made by machine, between the commit and its one parent:

- In those two files only docstrings change: without docstrings and comments the syntax trees are equal.
- The evidence-defining list, the check map and the steps of the evidence types are equal on both sides.
- The contract that `aieos run` writes for a drafting task differs in one line, its G3 line; read as data, only `verification_plan` differs. Its class stays critical.
- The contract that `aieos import` writes differs in the same one line; its class stays critical and `owner_kept_act` stays true.
- The contract of a small task is the same text.
- No evidence entry, scope, type, class or risk changes. The one thing that is loosened is what row A108 names: the seven rule steps of the check "constitution" stand in the plan of a drafting task where the check "review" stood, which no CI step could ever cover. The reviews stay evidence entries, and without them the answer stays "insufficient evidence".
The machine's print for this commit:
    commit 25dae13db491b00419dd80d4678679b43e3ddcc3
    parent 56d7d996e4bd067f2851cc3a3136a062daed402a ; all parents: True
    base_commit of the contract 3fd6261c618f070cf02491e08d207a6c2c60531f
    what differs between base_commit and the parent: ['A\tdocs/tasks/TASK-375.yaml']
    changed paths ['src/aieos_bootstrap/eval_inputs.py', 'src/aieos_bootstrap/gate_records.py', 'src/aieos_bootstrap/launcher.py', 'tests/unit/test_cli_import.py', 'tests/unit/test_cli_run.py', 'tests/unit/test_eval_inputs.py']
    of them on the evidence-defining list: ['src/aieos_bootstrap/eval_inputs.py', 'src/aieos_bootstrap/gate_records.py']
    src/aieos_bootstrap/eval_inputs.py: equal without docstrings and comments: True
    src/aieos_bootstrap/gate_records.py: equal without docstrings and comments: True
    src/aieos_bootstrap/launcher.py: equal without docstrings and comments: False
    the evidence-defining list is equal: True
    DEFAULT_CHECK_MAP is equal: True ; the steps of the types are equal: True
    steps of "constitution": 7 ; the map has "review": False
    the contract of a small task is equal: True
    run: lines 56 and 56, changed lines 1
      old   - {gate: G3, check: review, args: [AC1, AC2, AC3, AC4]}
      new   - {gate: G3, check: constitution, args: [AC1, AC2, AC3, AC4]}
      keys of the contract whose value differs: ['verification_plan'] ; same keys: True
      risk critical, owner_kept_act false
    import: lines 49 and 49, changed lines 1
      old   - {gate: G3, check: review, args: [AC1, AC2, AC3]}
      new   - {gate: G3, check: constitution, args: [AC1, AC2, AC3]}
      keys of the contract whose value differs: ['verification_plan'] ; same keys: True
      risk critical, owner_kept_act true
    COMPARE375-END

## What the runner showed
Task branch: aieos-checks run 52483699061 and aieos-native run 52483698991, success; the read by script ended "mismatches: 0" (74 of 74), against a table written before the push.

## How the commit came about
- D-11936 released the contract. D-11939 sent the first commit (88e8b28ea4bf917ac0dc3c700cf3b86143c64a10, never in this repository) back for one half sentence in gate_records.py, which made a check look stronger than it is: "ci_evidence refuses an early end and a run that skips every test". It now says "ci_evidence refuses a log that does not show that tests ran". That one line is the whole difference between the two commits.
- D-11940 took this commit and released three reviews. D-11941 ruled on their findings and released the push.

## Slips and stops of this task
- No released step stopped and nothing was refused. One reading call named a wrong folder and one had a sentence beside it (D-11941 (8), D-11942); neither changed anything. The first run of the 16 copies lacked a file that two tests read and counts for nothing; the second run holds.

## The criteria
- AC1: met. launcher.py :2075 and :2305. The expected texts of test_cli_run.py (:126) and test_cli_import.py (:87) hold the templates byte for byte; test_the_texts_parse (test_cli_run.py :367) asks ac_coverage.check for the drafting contract. The comparison above: one changed line in each contract.
- AC2: met, by the diff and by the comparison of the syntax trees without docstrings: equal but for the two gate lines of launcher.py. No src file has another number of lines.
- AC3: met. test_eval_inputs.py, class TASK375TheDraftingPlan: test_the_gates_pass_and_only_the_reviews_are_missing and test_with_the_reviews_it_reaches_needs_review. The contract is made with the statement "owner_kept_act false"; without it see L-B.
- AC4: met. test_a_rule_step_that_fails_or_is_absent_holds_the_task, all seven steps, each failed and each absent.
- AC5: met. test_the_task_of_an_import_still_wants_a_person.
- AC6: met. Each changed sentence with the line that bears it out (Y is .github/workflows/aieos-checks.yml):
  - "nor the forms of a drafting task's proposals" and "no step checks its proposals' forms" (gate_records.py :61, eval_inputs.py :63): the seven steps at Y :753, :896, :1027, :1747, :2392, :2449 and :2498; none parses a proposal.
  - "Of a drafting task's proposals INV-010, OPS-003 and bandit read nothing" (gate_records.py :65): Y :2425 and :2477 to :2481 name src and tests only; the replay reads the event log. It also asks Git whether the tree is clean, for which Git may look at every file; it reads no text of a proposal.
  - "still answers INSUFFICIENT_EVIDENCE for it" (gate_records.py :68): the first test of AC3.
  - "code of the head can make the step succeed and write its log ... a log that does not show that tests ran" (gate_records.py :84): ci_evidence.py :257 to :294. eval_inputs.py :45 has the shorter form.
  - "the G3 gate is constitution and CI steps can cover it ... For a drafting contract too" (eval_inputs.py :60 to :63): launcher.py :2075, :2290 and :2305 and gate_records.DEFAULT_CHECK_MAP.
  - "AC1 is judged by the decision agent's review in IN_REVIEW, row A82" (eval_inputs.py :62): the older sentence, shortened; row A82 says that the real review comes after the governor's judgment.
  One sentence can mislead by its new place; see R2 W3 below.
- AC7: met, read at the tip. Bytes under Evidence. Added lines with CR or tab: 0 of 118. Token or address: 0 hits in the push check. The suite passes; rules, bandit and pyflakes are clean; the local G0 names TASK-375.
- AC8: met for the branch. G0 names TASK-375; "OPS-002 paths: 0 of 6 changed paths are owner-kept"; eight failing base tests, the eight that the contract names and no other. Main's CI: under "The landing".
- AC9: met. The three reviews and the limits stand below. DEF-0162 and DEF-0273 get their dated lines with the records.
- Beyond the criteria: 16 copies of the code, each with one rule changed or taken out, were run against the three changed test modules (192 tests) on the first commit, whose code and tests are the same but for docstrings. All 16 are noticed.

## Where the contract and the commit differ
The contract is not edited.
- WHO JUDGES THE CRITERIA says without a condition that a second decision_agent_review meets human_review, and KNOWN LIMITS (2) names only `--trace` as what a drafting task of `aieos run` needs. It needs `--owner-kept-act false` too: L-B.
- KNOWN LIMITS (1) names quality and form. A proposal file that is absent is no failure of any step either: L-A.
- The size is the contract's.

## Reviews of the evaluated commit
(R1) other_model_review, agent-ac79e5304dc94f11e, claude-haiku-5-5: 2 B ("for the decision agent to weigh" and "to confirm"), 1 U, 3 W by its own classes. (R2) decision_agent_review, agent-acd2b41507c73b01f, claude-opus-5-6: no B, no U, 9 W. (R3) the second decision_agent_review, which stands for human_review, agent-adbe66be15fa0098d, claude-opus-5-6: no B, 1 U, 9 W. Each names the commit on its first line. None ran code. None found a task that the governor passes and should not. All three answer no to the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads.

## One state for each finding
None holds the push (D-11941 (1) to (4)) or the acceptance (D-11942).
- R1 2, R2 W2, R3 U1: a drafting task made without `--owner-kept-act false` can never get its human_review entry, and the contract does not say so. True (U); L-B. The docstring of the new test class says "can get", which is true with that statement.
- R1 1: three of the seven steps read nothing of a proposal; is this the naming that row A82 (2) forbids? No fault (W). All seven steps run and each performs its own check; row A108 carries the same replacement to drafting tasks. This is the decision agent's reading of the owner's rows, not the owner's words.
- R2 W1, R3 W6: no step fails when a proposal file is absent. True (W); L-A.
- R2 W3, R3 W1: "The run-made AC1 is judged ... while the task is in review" (gate_records.py :66) now follows a sentence on drafting tasks and holds only for the low contract. True (U), and it makes no check look stronger. Corrected words in DEF-0265.
- R1 3: row A82 does not hold the word IN_REVIEW. True (W); the row says when the review comes.
- R1 4, R3 W3: the bracket on ci_evidence does not say that a log written by the code itself still passes. True (W); the words before it say that the code can write its log.
- R2 W4: gate_records.py does not say that OPS-002 and deterministic_rule read only the names of the proposals. True (W); DEF-0265.
- R2 W5, R3 W4: eval_inputs.py :45 no longer says that the code can make the step succeed. True (W); gate_records.py :84 has both halves; DEF-0265.
- R2 W9, R3 W2: "the reviews judge them" is a duty; nothing checks that a review read the proposals. True (W); L-A.
- R3 W5: a user's project has no such steps. True (W); no limit of this task: `aieos evaluate` cannot be run for another project at all, which DEF-0271 records, and pieces B and C of the plan take it, with row A109 (D-11942 (4)).
- R3 W9: ci_evidence.py does not mention drafting contracts. True (W), outside the write set; DEF-0265.
- R1 5, R1 6, R2 W6, R2 W7, R2 W8, R3 W7, R3 W8: the strength and the fixture values of the tests. True (W); L-C.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the reviews alone carry whether the three proposals are there, are well-formed and are good, and nothing checks that a review looked. No: without every review entry the governor answers INSUFFICIENT_EVIDENCE, and no drafting task has run. Not inside: a reader of proposals belongs to piece D of the plan, which must parse approved proposals anyway (D-11936). Condition D of D-11941: before any review of the first real drafting task starts, a command shows that all three files stand at the evaluated commit and are not empty, and each review brief asks for each of the three by name.
- L-B: a drafting task of `aieos run` made without `--owner-kept-act false` is held for good, since no command writes a person's record. No: it is held, not let through. Not inside: the default is on purpose, and the contract cannot be changed on this branch. Condition C of D-11941: the request of step 7 shows the exact run command with `--owner-kept-act false` and `--trace`, and before the launch the contract that was made reads "owner_kept_act: false" and has a filled traces_to.
- L-C: the tests use fixture values: two of the articles that apply to docs/proposals, no build and lint entry, one intent id, one trace in a form that `aieos run` would refuse, always the statement 'false'; the reviews are tried all present or all absent; the first assertion on the task of an import checks the reason only. No: the trial with the real policy files (scratch) had every article and took one half of the cross-model pair out. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 3. The contract's own KNOWN LIMITS stand beside them, (1) and (2) as widened by L-A and L-B.

## The base test failures
GOV-003 base tests: 5624 run, 8 failed, tests from 3fd6261c618f070cf02491e08d207a6c2c60531f, src from 25dae13db491b00419dd80d4678679b43e3ddcc3. The eight, all named in the contract, since the base's files hold the old texts:
- test_the_done_path (test_cli_import.TASK097AC1Writes.test_the_done_path)
- test_the_log_passes_check_log (test_cli_import.TASK097AC1Writes.test_the_log_passes_check_log)
- test_the_text_is_the_template (test_cli_import.TASK097AC1Writes.test_the_text_is_the_template)
- test_the_append_refusals (test_cli_import.TASK097AC2Refusals.test_the_append_refusals)
- test_the_drafting_kinds (test_cli_run.TASK098AC1Runs.test_the_drafting_kinds)
- test_the_texts_are_the_templates (test_cli_run.TASK098AC1Runs.test_the_texts_are_the_templates)
- test_the_class_fails_closed (test_cli_run.TASK098AC2Refusals.test_the_class_fails_closed)
- test_both_kinds_with_a_trace (test_cli_run.TASK163Trace.test_both_kinds_with_a_trace)

## Size
Outside tests 3 files, 18 added and 18 removed lines. Tests: 3 files, 100 added and 8 removed lines. Equal to the contract's figures.

## Evidence
src/aieos_bootstrap/eval_inputs.py: SHA-256 6b90759ef70a613b3b0754cc3ecea4cdb03e0ab1bf656c3ab9c1c53b91f4aef1, 23194 bytes, 368 lines, numstat 6 6
src/aieos_bootstrap/gate_records.py: SHA-256 bf0367de616bf372767bdafa62887002b8dc9fb3a08400f8ed5a33847dbbc9e8, 23034 bytes, 365 lines, numstat 10 10
src/aieos_bootstrap/launcher.py: SHA-256 16083ea5312d3b081e5aacaf42d3ac91e9ba167a09b5dfbadbdae8d6588e5aff, 172644 bytes, 2676 lines, numstat 2 2
tests/unit/test_cli_import.py: SHA-256 5b19febc48529867869813343281fdca6931c1d12faea405ee017092962948a3, 36015 bytes, 687 lines, numstat 1 1
tests/unit/test_cli_run.py: SHA-256 78c7ee4569e438d22401ea25cadd70f96e2288171ba44bc0f13ca84f9c0323fe, 104196 bytes, 1736 lines, numstat 9 7
tests/unit/test_eval_inputs.py: SHA-256 0a12454ecffbeb5d4f2ffa37c3a044a0adccd99c7ff27c80fd814eb5212d8834, 56985 bytes, 932 lines, numstat 90 0
Commit scan (the push check): 118 added lines, the message and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 379, changed paths 6, findings 0; OPS-003: files 379, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-375, commits 1, paths 6, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD 25dae13db491b00419dd80d4678679b43e3ddcc3
GROUP unit: modules 148, tests 5028, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-375 contract commit 56d7d996e4bd067f2851cc3a3136a062daed402a base 3fd6261c618f070cf02491e08d207a6c2c60531f; G0 scope: task TASK-375, commits 1, paths 6, failures 0; GOV-003 evaluator change: yes (6 of 6 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 6 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 379, changed paths 6, findings 0; OPS-003: files 379, findings 0; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5624 run, 8 failed, tests from 3fd6261c618f070cf02491e08d207a6c2c60531f, src from 25dae13db491b00419dd80d4678679b43e3ddcc3; tests run and skipped: unit_test 5028 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0162: taken in part, its two sentences; one dated line. Still open.
- DEF-0273: taken in part, finding F5; one dated line with L-A and L-B. Still open.
- DEF-0265: not taken; one dated line with four new points. Still open.
- Every other item the contract lists (DEF-0011, DEF-0020, DEF-0030, DEF-0042, DEF-0093, DEF-0100, DEF-0101, DEF-0105, DEF-0115, DEF-0131, DEF-0137, DEF-0168, DEF-0213, DEF-0233, DEF-0237, DEF-0242, DEF-0245, DEF-0256, DEF-0269, DEF-0271): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 0, dropped 0. Closings owed in all before this task: 169, against 74 open items, 0 of them blocking v0.1 (docs/plan/v0.1-roadmap.md); the counts with these records are given under The landing. Accepted limits of this task 3 (L-A to L-C). TASK-375 is the third accepted task of batch 37. Its records add three dated entries to existing items; those on DEF-0273 and DEF-0265 record new findings and count for the batch, the one on DEF-0162 records none. Batch 37 so far: one opening, seven entries that count, one item closed as done.

## The landing
By D-11943: one push of the one commit to main, from 56d7d996e4bd067f2851cc3a3136a062daed402a to 25dae13db491b00419dd80d4678679b43e3ddcc3, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52486482604 and aieos-native run 52486482544, completed, success; the read by script ended "mismatches: 0" (77 of 77 checks, against a table written before the push): "GOV-003 evaluator change: yes (6 of 6 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 6 changed paths are owner-kept", no change under .github/, rules over 379 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5028 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped. So main's part of AC8 is met.
The policy file at main holds no grant, so no drafting task can be leased. No drafting task has been launched or accepted with the new line.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0); closings owed in all 169 (before 169: this task closes no item, and batch 37 is not at its end).
