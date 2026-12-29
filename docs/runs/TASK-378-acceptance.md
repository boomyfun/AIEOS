# TASK-378: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-30)

Decided by: decision agent (A41, A51), D-11969. Not the owner's acceptance. Effect: advisory. Bound to the commit 888e5c9d60f98c5064c174ad6c3b4d7c36878045 on the branch task/TASK-378 (one commit on main 346221eb8579dee6bcccfc967083df20626e448c) and to the contract docs/tasks/TASK-378.yaml (base_commit 6885e67c639ca3dde325b45bcfc4fe7c7803b41f). Risk critical; owner_kept_act false. No human reviewed this change. The writer, the decision agent and both decision agent reviews are the same model (claude-opus-5-6), so those reviews are not independent; the review by claude-haiku-5-5 is the only one by another model, and it is of the same maker.

## What the task did
- `aieos run` asks an AI that drafts from an idea for one file, docs/proposals/INT-n-concept.md, where it asked for three (a requirement, specifications, tasks). The form of that file stands whole in the contract of the task (concept_form.py), so a project that holds none of AIEOS's documents gets it too.
- The granted reading, which alone lets such a task be leased above the class low, takes exactly that one name (adapter_declaration.py).
- Four sentences that DEF-0120 owed stand in writer.py and adapter_declaration.py, and one more on write_policy.
- In plain words: from an idea an AI is asked to write one text that the person can read and correct, with their own words quoted, an example for each point, and a list of what the AI chose for them.
- **Built, not run.** No drafting task has been launched with this form.
- **What a green CI does not say.** It says nothing about whether a concept is good, or whether a person who does not write code understands it. Only the reviews judge that, and at the end the person.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## One word of the contract is too strong
The contract says "WHAT IT LOOSENS: nothing". That is too strong (R1 1, D-11968 (1)). One lease was exchanged for another: the three old names lost the granted reading, and the one new name gained it. A drafting contract with the new name read low before; with the grant in the policy file, which has stood there since D-11948, it reads critical now. Class, grant, gates and evidence stay as they were. The contract names this lease under WHAT CHANGES and in AC4 as the thing to build, so the commit does what was approved. R2 and R3 call WHAT IT LOOSENS complete; on this point R1, the other model, saw more.

## A file of the evidence rules is changed
writer.py is on the evidence-defining list (evaluation_policy.EVIDENCE_DEFINING_PATHS). The core's own comparison calls every commit that changes such a file one that may weaken evidence, by its path alone (evaluation_derive.py :117 to :123). The contract does not name this. The proof that no code changes, by machine:
    commit 888e5c9d60f98c5064c174ad6c3b4d7c36878045
    parent 346221eb8579dee6bcccfc967083df20626e448c ; it is the only parent: True
    changed paths 9 ; of them on the evidence-defining list: ['src/aieos_bootstrap/writer.py']
    src/aieos_bootstrap/writer.py: equal without docstrings and comments: True; lines 2001 and 2002
    src/aieos_bootstrap/launcher.py: equal without docstrings and comments: False; lines 2676 and 2676
    src/aieos_bootstrap/adapter_declaration.py: equal without docstrings and comments: False; lines 325 and 322
    the evidence-defining list is equal: True ; the check map is equal: True
    the contracts of a single task are equal, eight cases: True 8
    the contract of aieos import is equal: True
    drafting contract: keys whose value differs: ['objective', 'write_set', 'acceptance_criteria', 'exit_conditions'] ; same keys: True
      risk critical, owner_kept_act false, write set {'paths': ['docs/proposals/INT-007-concept.md']}
    COMPARE378-END
R2 and R3 read the change of writer.py and found docstrings only.

## What the runner showed
Task branch: aieos-checks run 52569996455 and aieos-native run 52569996735, success; the read by script ended "mismatches: 0" (79 of 79), against a table written before the push.

## How the commit came about
- D-11964 released the contract and asked for three places of the form to be made clear: that --- is the first line and each field starts its line (F1), that the rules on words leave out the person's quoted words (F2), and which made-up values are no choices (F3).
- A first commit (c40453c0cb4e886d0bba141697dd7554059f446b, never in this repository) had one docstring sentence that was not true: how lines are joined. It was mended with one more sentence before any review, and every run was made again on this commit (D-11967 (2)).
- D-11967 took this commit and released three reviews. D-11968 ruled on their findings and released the push.

## Slips and stops of this task
- The check step of D-11965 did not run, because a command file was named with the hash of another file; the decision was corrected and the step ran right (D-11966). Nothing was changed by it.
- Two messages held a short sentence beside a tool call that only read or wrote scratch files. No released step was refused.
- While main's CI was being read, one free reading call listed the file names in the folder of that read, before the read had ended. D-11970 did not allow that. It opened no file and changed nothing.
- After the landing, one more message held a short sentence beside a tool call: the scratch trial of these records.

## The criteria
- AC1: met. launcher.py :2308 and :2558; test_concept_form.py :42 (the front matter is read by intent_files.parse), :59 (the parts in their order), :102 (no other document is named).
- AC2: met. concept_form.py :44 to :52; test_concept_form.py :76.
- AC3: met, read as D-11964 (7) says: no file, function or part that only a builder would see, outside the quoted words. concept_form.py :56 to :62; test_concept_form.py :90.
- AC4: met. adapter_declaration.py :272 to :281; test_granted_reading.py :91 (the one name), :98 (the three names of before), :106 (every other set).
- AC5: met. test_concept_form.py :112, :126 and :136. The contracts of a single task, in eight cases, and of `aieos import` are equal to the base's, by the machine comparison above. launcher.py keeps 2676 lines.
- AC6: met. Each changed sentence with the line that bears it out:
  - concept_form.py :8, who fills the two placeholders: launcher.py :2559 and :2560.
  - concept_form.py :9 to :11, how lines are joined: base_inputs.py :141 and :145.
  - concept_form.py :11 to :13, the key owner_kept_act: evaluation.py :914; test_concept_form.py :132.
  - concept_form.py :15, a requirement for the core: intent_files.py :39 and :169.
  - concept_form.py :5, names no document that another project does not hold: test_concept_form.py :106.
  - concept_form.py :18, no code compares the file with the form, and :19, nothing puts a concept into its folder: a search of src, no test.
  - launcher.py :2297 to :2302, the comment above the criteria: :2303, :2305 and :2056.
  - launcher.py :2308 and :2555: :2558 and adapter_declaration.py :124.
  - adapter_declaration.py :57, exactly the one name: :278 and :280. "Three other names until task TASK-378": test_granted_reading.py :98.
  - DEF-0120's four sentences stand word for word, each once: writer.py :99 to :101 (borne out by :1814 to :1822), :1788 (:1826 to :1830), :1793 (:1821 and :1830); adapter_declaration.py :72 (:265).
  - write_policy, writer.py :1748: :1751.
- AC7: met, read at the tip. Bytes under Evidence. Added lines with CR or tab: 0 of 298. Token or address: 0 hits in the push check. The suite passes; rules, bandit and pyflakes are clean; the local G0 names TASK-378.
- AC8: met for the branch. G0 names TASK-378; "OPS-002 paths: 0 of 9 changed paths are owner-kept"; seven failing base tests, the seven that the contract names and no other. Main's CI: under "The landing".
- AC9: met. The three reviews and the limits stand below. DEF-0120, DEF-0265, DEF-0269 and DEF-0273 get their dated lines with the records.
- Beyond the criteria: 28 planted changes of the form, one at a time; every one is noticed by a test. The Work Order of a drafting task, measured with a stand-in for the AI, has 28233 characters of the 49000 allowed.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a72c4d53f8d330f3e, claude-haiku-5-5: 6 B, 4 U, 3 W by its own classes, and one point without a class. (R2) decision_agent_review, agent-a91ea5a2209e1904b, claude-opus-5-6: no B, 1 U, 16 W. (R3) the second decision_agent_review, which stands for human_review, agent-ab101385b047b4e6f, claude-opus-5-6: no B, 1 U, 15 W. Each names the commit on its first line. None ran code. R2 and R3 looked for a lease that should not be, with another set of paths, another task type or no grant, and found none. All three answer no to the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads. R2 also listed the file names of a folder outside its brief; it opened nothing there but its brief.

## One state for each finding
None holds the push (D-11968 (1) to (3)) or the acceptance (D-11969). R1 classed six findings B: one is true and U (1), one was ruled on before (2), two are W (5, 8) and two are not true (6, 10).
- R1 1: "nothing" is too strong. True (U); the section above, and a dated line on DEF-0273.
- R1 2: the contract does not name the evidence-defining list. True (U); the section above.
- R1 9, R2 U1, R3 U1: cli.py :217 says "drafting the proposal set". True (U), outside the write set; DEF-0265. test_cli_run.py :1253 to :1255 holds the sentence, so both change together.
- R1 9 (the rest), R2 W12, R3 W11: "proposals" in eval_inputs.py :63 and gate_records.py :61, "a task list" in adapter_declaration.py :261. Older words, true as far as they go (W); DEF-0265.
- R1 5, R2 W7, R3 W5: the session is not told that words between < and > are to be replaced. True (W); L-A.
- R1 7, R2 W1 to W6, R3 W1, W2, W6 and W7: sentences of the form that can be read in two ways. True (W); L-A.
- R1 8: may the concept use the words "intent", "traced file" or "AC2"? They speak to the one who drafts; AC3 forbids words of the trade in the file (W).
- R1 6: "line 2 could be the closing ---". Not true: the same sentence says that the three fields stand between the two.
- R1 10: "9 paths against a limit of 8". Not true: the limit counts files outside tests, and there are 4.
- R1 3: "until task TASK-378" in adapter_declaration.py :58. True as written: until is the past (W).
- R1 4, R3 W12: the contract does not name the new constant, the import line and two docstring places. True of the contract (W); it is not edited.
- R1 13: no finding. R1 14 and the answers (d) of R2 and R3: texts of the specifications owed to the records, named below.
- R2 W8, R3 W3 and W4: the form does not warn of a blank line between the fields, a space after the title or a comma after ---. True (W); L-B.
- R2 W9, R3 W8: the id and the version at the top of the file are not explained to the person. True (W); L-C.
- R2 W10, R3 W9 and W10: two sentences of writer.py leave out a case. True as written (W); DEF-0265.
- R2 W11: other docstrings of writer.py still say "No exception escapes", in eleven places by a count (the review names five). Loose, older than this task (W); DEF-0265.
- R2 W13: the contract's KNOWN LIMITS (5) holds for a drafting contract only; see below. True (W).
- R2 W16: a further key inside write_set is not judged by the granted reading. No fault: task_contract.py :277 refuses such a contract, and it was so before.
- R1 11 and 12, R2 W14 and W15, R3 W13, W14 and W15: the strength of the tests. True (W); L-D.

## Accepted limits (each "Blocks v0.1: no")
- L-A: seven places of the form can be read in two ways, or leave something unsaid. How they are read was fixed before any concept exists (G1 to G5 by D-11968 (2), the other two by D-11969 (5)). G1, what is quoted when a short intent points to a file with the idea: the idea whole; the short order may be quoted or left out. G2, "unless the person asked for that": no cut into tasks; the exception is not used in the second launch. G3, the list of choices: it covers what the concept leaves out too, although the last comparison names points and examples only. G4, a point where there is nothing to see: an example of how the person could tell that it holds is enough. G5: one point may cover several places if it names them, and a "promise" is what the concept says the work will always or never do. And <one line> stands for a title that the drafter writes. "Names no file" (R2 W6) means a file that only a builder would see: a file that the person themselves gives or gets may be named. No: no check passes wrongly, and the reviews judge the file. Not inside: a finding on wording alone causes no new commit, and what a session does with the form only a launch can show. **The price:** the session that drafts does not see these readings, only its reviewers do, so the second launch keeps a known risk. G3 is nearest to what the first run was refused for. The request for that launch argues once more whether the form is mended first.
- L-B: a blank line between the fields, a space after the title or a comma after --- makes the core's reader refuse the file, and the form does not warn of it. No: the refusal is loud, never a wrong pass. Not inside: as L-A.
- L-C: a person who opens the concept first sees "id: REQ-007" and "version: v1", which nothing explains. No: these lines are for the core, and no check depends on the person reading them. Not inside: as L-A.
- L-D: the tests of the form look for fixed phrases, so an added sentence that contradicts one of them would pass; one test names the fields of the contract that it compares and leaves some out, which test_cli_run.py compares whole; the bound on the length counts one copy of a text that a Work Order holds twice; no test holds the count of lines of launcher.py. No: the launch itself refuses a Work Order that is too long, and three reviews read the whole form. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 4. The contract's own KNOWN LIMITS (1) to (7) stand beside them:
- (1) a form does not prove that an AI follows it; (2) no code compares the concept with the form, and the reviews that judge it are by models of one maker with the worker; (3) that one concept leads to better tasks than three files is not tried; (4) the form is in English, the concept in the person's language; (5) a drafting contract written before this change is no longer leased, while an older contract of a single low task still is; (6) the sentences in writer.py are borne out by reading and one scratch trial, by no test; (7) the scratch runs are no tests of the repository.

## The base test failures
GOV-003 base tests: 5628 run, 7 failed, tests from 6885e67c639ca3dde325b45bcfc4fe7c7803b41f, src from 888e5c9d60f98c5064c174ad6c3b4d7c36878045. The seven, all named in the contract, since the base's files hold the three names, the old text or the old list:
- test_the_drafting_kinds (test_cli_run.TASK098AC1Runs.test_the_drafting_kinds)
- test_the_texts_are_the_templates (test_cli_run.TASK098AC1Runs.test_the_texts_are_the_templates)
- test_the_class_fails_closed (test_cli_run.TASK098AC2Refusals.test_the_class_fails_closed)
- test_both_kinds_with_a_trace (test_cli_run.TASK163Trace.test_both_kinds_with_a_trace)
- test_a_policy_file_that_cannot_be_read_is_no_grant (test_granted_reading.Pure.test_a_policy_file_that_cannot_be_read_is_no_grant)
- test_the_contract_of_aieos_run_is_the_one_read (test_granted_reading.Pure.test_the_contract_of_aieos_run_is_the_one_read)
- test_the_import_sets (test_launcher.TASK086AC10Modules.test_the_import_sets)

## Size
Outside tests 4 files, 116 added and 48 removed lines; the contract says 112 and 48. Tests: 5 files, 182 added and 40 removed lines; the contract says 173 and 40. The difference is (F1) to (F3) with their assertions; D-11964 (7) allowed up to 10 more lines outside tests and 20 in tests.

## Evidence
src/aieos_bootstrap/adapter_declaration.py: SHA-256 bcf0b5d1c4c846fa1c0e0e9abf0dd8d4de676036a44d60a66186bae5b2e5cf40, 18947 bytes, 322 lines, numstat 9 12
src/aieos_bootstrap/concept_form.py: SHA-256 10876078fc04df963ccff9facc16523c4d3a1057a7580a7a3bde54e8549c62e2, 4595 bytes, 70 lines, numstat 70 0
src/aieos_bootstrap/launcher.py: SHA-256 f2e465d90712ae86f0e2f341e9014e174b18a4b0c93a43f1c142115d0d8e1a20, 172753 bytes, 2676 lines, numstat 16 16
src/aieos_bootstrap/writer.py: SHA-256 50985478ce6d1ad0b92ff2d2c71bcbd892cb52a4e705197868de9b1ef1e0084b, 109577 bytes, 2002 lines, numstat 21 20
tests/unit/test_cli_run.py: SHA-256 e7060895d7ab1a499bf233577ffd36f8ca2efcad7f59add73384ad2e835a56da, 103754 bytes, 1725 lines, numstat 11 22
tests/unit/test_concept_form.py: SHA-256 6ea63714d4adddcd246c19e76bfb16caa05ff125444ac066cf989960f015df8b, 8956 bytes, 145 lines, numstat 145 0
tests/unit/test_eval_inputs.py: SHA-256 90c13ec4a817411bfd369811c931378a5dcced8b6250e1a09197da4dd1390758, 56928 bytes, 932 lines, numstat 1 1
tests/unit/test_granted_reading.py: SHA-256 570da0df5c2632840d421471dfca6514c9cc1e2e3a2c32be44623888d3366ac0, 9543 bytes, 148 lines, numstat 22 14
tests/unit/test_launcher.py: SHA-256 72349576537dac0713e792ef451cf37bcb8393307a06f7dcae197c336c7e3eb4, 108046 bytes, 1812 lines, numstat 3 3
Commit scan (the push check): 298 added lines, the message and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 381, changed paths 9, findings 0; OPS-003: files 381, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-378, commits 1, paths 9, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD 888e5c9d60f98c5064c174ad6c3b4d7c36878045
GROUP unit: modules 149, tests 5037, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-378 contract commit 346221eb8579dee6bcccfc967083df20626e448c base 6885e67c639ca3dde325b45bcfc4fe7c7803b41f; G0 scope: task TASK-378, commits 1, paths 9, failures 0; GOV-003 evaluator change: yes (9 of 9 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 9 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 381, changed paths 9, findings 0; OPS-003: files 381, findings 0; replay: event logs 1, decision records: 35, replayed and passed: 32, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5628 run, 7 failed, tests from 6885e67c639ca3dde325b45bcfc4fe7c7803b41f, src from 888e5c9d60f98c5064c174ad6c3b4d7c36878045; tests run and skipped: unit_test 5037 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0120: taken, condition (A); one dated line. Still open: condition (B) stands for every later call, and its question "Blocks v0.1" is asked again at the end of piece A.
- DEF-0265: taken in part, point (3) of its entry on TASK-374; one dated line with new points. Still open.
- DEF-0269: its event came, not taken; one dated line. Still open, for the start of piece C.
- DEF-0273: taken in part, the finding of the ninth real run on the forms; one dated line. Still open.
- Every other item the contract lists (DEF-0011, DEF-0020, DEF-0030, DEF-0031, DEF-0059, DEF-0087, DEF-0092, DEF-0093, DEF-0101, DEF-0105, DEF-0131, DEF-0213, DEF-0233, DEF-0237, DEF-0245, DEF-0248, DEF-0256, DEF-0271): not taken, for the reason given there; nothing changed. All still open.
- Owed to the records: specification 2 section 7.1 (the one name is built); specification 7 section 3 and the lines that speak of a proposal set; specification 4 section 6, read again; the plan of v0.2, steps 4 and 7; the citations of writer.py and adapter_declaration.py in the specifications whose lines moved.

## Running totals
Items opened 0, closed 0, dropped 0. Closings owed in all before this task: 169, against 74 open items, 0 of them blocking v0.1. Accepted limits of this task 4 (L-A to L-D). TASK-378 is the fourth accepted task of batch 37. Its records add four dated entries to existing items; those on DEF-0265 and DEF-0273 record new findings and count for the batch, those on DEF-0120 and DEF-0269 record none. Batch 37 so far: one opening, thirteen entries that count, one item closed as done.

## The landing
By D-11970: one push of the one commit to main, from 346221eb8579dee6bcccfc967083df20626e448c to 888e5c9d60f98c5064c174ad6c3b4d7c36878045, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52573963852 and aieos-native run 52573963916, completed, success; the read by script ended "mismatches: 0" (83 of 83 checks, against a table written before the push): "GOV-003 evaluator change: yes (9 of 9 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 9 changed paths are owner-kept", "replay: event logs 1, decision records: 35, replayed and passed: 32, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 381 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5037 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped. So main's part of AC8 is met.
**What the landing switches on.** The policy file at main holds the line "granted_work: [drafting]". From the landing on, a drafting contract with the one new name can be leased at the class critical, and one with the three old names no longer. Nothing starts by itself: each launch is its own decision, and none has been made with this form.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0); closings owed in all 169 (before 169: this task closes no item, and batch 37 is not at its end).
