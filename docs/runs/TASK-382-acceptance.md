# TASK-382: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-30)

Decided by: decision agent (A41, A51), D-12011. Not the owner's acceptance. Effect: advisory. Bound to the commit 5743e66b3d626df95e649d404e0ffbf61f83f670 on the branch task/TASK-382 (one commit on main bed32c332b93a050a421a6d75ca2391ecd73617c) and to the contract docs/tasks/TASK-382.yaml (base_commit 655ba6f3dc02a05c53a13d16f7714bd53dd750fc). Risk critical; owner_kept_act false. No human reviewed this change. The writer, the decision agent and both decision agent reviews are the same model (claude-opus-5-6), so those reviews are not independent; the review by claude-haiku-5-5 is the only one by another model, and it is of the same maker.

## What the task did
- `aieos run` gives an AI that drafts from an idea the form of one text, the concept. Seven places of that form could be read in two ways, and nothing said when a choice made for the person counts (limit L-A of docs/runs/TASK-378-acceptance.md; T6 of docs/runs/tenth-real-run-pre-run-record.md). The form now says it itself (concept_form.py).
- In plain words: the one who writes and the ones who judge now read the same rules. Before, how the unclear places are meant stood only in the acceptance page of TASK-378 and in the papers of single runs, their idea files and the briefs of their reviews; a person of another project would not have had it.
- Only words of the form changed, with their tests. No other code changed.
- **Built, not run.** Nothing was launched with the new words. This page shows nothing about whether an AI can meet the form; only a launch can.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Two corrections to the contract
The contract's line "WHAT IT DOES TO THE BAR" is too weak in two places. The contract is not edited.
1. It says that the sentence on a choice only says what was left unsaid. The old form asked for "every choice"; the new sentence sets a bound where there was none: what the person would notice (D-12007 (5)).
2. It says the same of the first half of G5. The old form asked for a point for "each promise"; the new one bounds a promise to what the concept says the work will always or never do. R2 and R3 found this (D-12010 (4)); D-12007 (5) had named one place of two.

## What the new form allows and the bare old one did not
Six places: G1 (the short order of the intent may be left out), G4 (a point with nothing to see), both halves of G5 (what a promise is; one point for several places), "file" (a file that the person gives or gets may be named) and the sentence on a choice. All six are readings that were fixed before any concept was written, and both refused runs (TASK-379, TASK-380) were judged with them. The seven questions of the reviews are untouched. So the bar in use does not move, and no question became milder (D-12010 (5)).
For four of the six the reviews found a concept that keeps to the form and that the bare letter of a question refuses:
- G1, question 1: the intent says "make a book list, keep it simple", and the concept leaves that line out;
- G4, question 2: a point that shows only how the person could tell that it holds;
- G5, question 3: "the work keeps a copy of each book", with no "always" and no point of its own;
- the sentence, question 4: anyone who uses the computer can open the list, and the concept does not say so.
For the other two they found none.

## One reviewer says that AC4 is not fully met
The only reviewer of another model, R1, wrote: "AC4: not fully met, because of findings 2, 3 and 7." R2, R3 and the decision agent hold otherwise, and all three are the model of the writer. The three points, and why they do not carry (D-12010 (2), (3)):
- **2, the fee of 5 euro in an example:** an amount that the work really charges is not made up for an example, and the same sentence goes on that what the example shows is a choice. A hasty reader can still misread it (L-B).
- **3, "all of them" against "may be left out":** the form states the second case as its own rule and says there that the short order may be left out. No contradiction. That a wish can stand in that order is a gap (L-B).
- **7, "nothing to see" is not defined:** a loose term, and neither a contradiction nor an excuse for a choice.

## What the runner showed
Task branch: aieos-checks run 52677718090 and aieos-native run 52677718086, success; the read by script ended "mismatches: 0" (61 of 61), against a table written before the push.

## Slips and stops of this task
- Three times a display of the plan shared a message with another call that only read. The trial of the landing's push check shared its message with a reading call. One reading call held a needless word. While main's CI was being read, one message of two reading calls began with a sentence of text; the guard refused the second call, and the first had run. The first trial of these records had such a sentence beside it too, and the guard let it through; the trial was made again. None changed anything outside the scratch folder. No released step stopped or was refused.

## The criteria
Lines are those at the tip; CF is src/aieos_bootstrap/concept_form.py, TF is tests/unit/test_concept_form.py.
- AC1: met. "Each in one place" is read as: each phrase stands once; G3 and G5 have two phrases each (D-12007 (7)). The places: title CF :30, G1 :33, G4 :37, G5 :38 and :39, G3 :49 and :57, the sentence on a choice :50, file :64, G2 :66. The tests: TF :91; the title :48; the last comparison :87. Each place put back alone to the old words fails one test:
  - title (owed by D-11969 (5)): test_a_concept_in_the_form_is_a_requirement_the_core_reads
  - G1 (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
  - G4 (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
  - G5 promise (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
  - G5 places (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
  - G3 list (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
  - choice (owed by D-11974 T6): test_the_places_with_two_readings_say_which_one_holds
  - G3 comparison (owed by D-11968 (2)): test_the_choices_are_listed_and_compared
  - file (owed by D-11969 (5)): test_the_places_with_two_readings_say_which_one_holds
  - G2 (owed by D-11968 (2)): test_the_places_with_two_readings_say_which_one_holds
- AC2: met. TF :162; a text over the bound fails the test. The text has 3342 characters, before 2806; 157 more would fit. The placeholders are the two of the base.
- AC3: met. With the ten places put back the text is the base's, the ends of lines aside (by script). Each test of the base that the contract does not name passes unchanged.
- AC4: met, by reading; the section above on R1, and L-A to L-C. All three reviews find the docstring of concept_form.py true of the text, R1 and R3 as far as they could check. One older sentence needs a word: the list leaves out a choice that a traced file states, also when that file is an earlier draft and not the person's words (R3 W8). By the bare letter this can excuse a choice that shows. AC4 is read as about the sentence on a choice, as DEF-0273 and D-12007 (5) have it, and AC3 forbids a change of any other sentence; the gap stands in L-C and on DEF-0273 (D-12011 (3)).
- AC5: met, read at the tip. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 41. Token or address: 0 hits in the push check. The suite passes; rules, bandit and pyflakes are clean; the local G0 names TASK-382.
- AC6: met for the branch. G0 names TASK-382; "OPS-002 paths: 0 of 2 changed paths are owner-kept"; "GOV-003 evaluator change: yes (2 of 2 changed paths)"; three failing base tests, the three that the contract names and no other. Main's CI: under "The landing".
- AC7: met. The three reviews and the limits stand below. One brief served all three. It gave the diff, the whole form and the readings, and asked by name whether a reading is missing, narrowed or widened, whether a sentence can still be read in two ways, and whether the form asks for less than the seven questions. DEF-0273 gets its dated line with the records.

## Reviews of the evaluated commit
(R1) other_model_review, agent-af7c8ab09d9d191ec, claude-haiku-5-5: by its own classes 9 B, 1 U, 1 between U and W, 4 W. (R2) decision_agent_review, agent-a5c44081c93d6d63d, claude-opus-5-6: no B, 2 U, 11 W. (R3) the second decision_agent_review, which stands for human_review, agent-ac010c1016842988e, claude-opus-5-6: no B, 1 U, 11 W. Each names the commit on its first line. None ran code. All three find the seven readings and the sentence in the form, and answer no to the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads.

## One state for each finding
None holds the push (D-12010 (1), (7)) or the acceptance. The nine B of R1 are true observations or misread places; none is a change beyond the contract.
- R2 U1, R3 W10: the docstring of the new test. R1 calls it true. True (U); F1 below.
- R2 U2, R3 U1, R1 6: the first half of G5. True (U), on the contract; the second correction above.
- R1 1, R2 W1, R3 W4: "in what the concept leaves out" can be read more widely than part 3. True (W); L-A.
- R1 2, R3 W9: an amount made up for an example. Settled by the sentence itself; L-B.
- R1 3, R2 W2, R3 W2: the short order can hold a wish. True (W); L-B.
- R1 4: "unless" could be read over the cut into tasks. The comma ties it to how the work is built (W); L-B.
- R1 5, R2 W9, R3 W7: the form does not forbid that the concept calls itself approved. True, older (W); L-C.
- R2 W8, R3 W6: the form does not ask for agreement with the person's words. True, older (W); L-C.
- R3 W8: a choice that another traced file states. True, older (W); L-C.
- R1 8: how the work is built when the person asked for it. True, older (W); L-C.
- R1 7, R2 W5: "nothing to see", and whether an example is still wanted there. True (W); L-B.
- R1 9: words that the contract's KNOWN LIMITS do not name. True (W); L-A, L-B and L-D name them.
- R1 10: the text grew by 536 characters, and the longest Work Order by 1050, not by 1072. No fault. The Work Order holds the text twice, once as written and once folded. The folded copy loses the indents of the five added lines and the raw copy gains a mark for each line end: 1072 less 27 and plus 5 (D-12010 (2)).
- R1 11: rests on R1 2.
- R1 14: that "file" was widened to "gets". Not so: "gives or gets" is the reading as fixed. What a file that the person gets is, stays loose, as R2 W6 says (W); L-B.
- R2 W3, R3 W3: one example or several for a point that covers several places, and whether two promises may share one. True (W); L-B.
- R2 W4, R3 W1: a line of part 3 can be taken for a promise that needs a point. True (W); L-B.
- R2 W7: no word for who else sees the person's things, or for what it costs. True (W); L-B.
- R3 W5: a choice that shows only in part 5 or in the title is held by "every choice" alone. True (W); L-B.
- R1 12 and 13, R2 W10, R3 W11: the strength of the tests. True (W); L-D.
- R1 15: a comma in G2; part of that reading. R2 W11: an unchanged docstring says "no file or function name", which is shorter than the form (W); mended with F1.

## Accepted limits (each "Blocks v0.1: no")
- F1: the docstring of the new test, TF :93, says of the readings "Each now says it, each in one place of the form", and names only the title as held by another test. The second half of G3 (CF :57) is also held by another, TF :87. No: both halves are held, and each fails a test when it is put back. Not inside: all runs and three new reviews for one sentence on which no result depends (D-12010 (1)). It is put right when the file is next changed.
- L-A: "in what the concept leaves out" is meant for part 3 (D-12007 (4)). It can be read as everything that the concept is silent about. "Every choice that the concept makes" and the last comparison with part 3 lean to the narrow reading and do not settle it. No: the wide reading asks for more, never for less. Not inside: these are the words of the reading as fixed.
- L-B: loose places that stay. A short order can hold a wish of the person that is then left out; "nothing to see", "made up for an example", "gets" and "several places" are not defined; a line of part 3 can be taken for a promise; "unless" can be read more widely by a hasty reader; the sentence on a choice has no word for who else sees the person's things or for cost; part 5 and the title are not named among the places of a choice. No: no code compares a concept with the form, and three reviews judge it by the seven questions. Not inside: the task was allowed the eight fixed places only (D-11995 (7)), and 157 characters of room are left.
- L-C: four older gaps between the form and the questions. The form does not say that the concept agrees with the person's words (question 6), nor that it must not call itself approved, give a permission or lower a check (question 7). It excuses a choice that any traced file states, which question 4 does not. It allows the concept to say how the work is built when the person asked for it, which question 6 does not. No: the reviews ask the questions whatever the form says. Not inside: as L-B. Due at the start of piece C (DEF-0273).
- L-D: the tests hold phrases. A contrary sentence added elsewhere would pass; some unchanged sentences of the form are held by no test, so dropping one of them would fail none (R3's example: "No two sentences contradict each other"); the bound counts one copy of a text that a Work Order holds twice. No: the launch measures the whole Work Order, and the reviews read the whole form. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 5. The contract's own KNOWN LIMITS (1) to (6) stand beside them:
- (1) a clearer form shows nothing about whether a launched session can meet it; (2) no code compares a concept with the form, and the reviews that judge it are by models of one maker with the worker; (3) the tests look for fixed phrases; (4) "would notice" is judged by a reader, and two readers can differ; (5) an idea file that repeats the readings says them twice; (6) the longest Work Order with the new text is calculated and not measured in a launch.
**Until the form says more:** the request for a next launch shows the text of the intent, and that it holds no wish that is missing in the idea file (D-12010 (6)); and, for each traced file that is not the person's own words, that the idea file says that a choice in it is still listed (D-12011 (3)).

## The base test failures
GOV-003 base tests: 5641 run, 3 failed, tests from 655ba6f3dc02a05c53a13d16f7714bd53dd750fc, src from 5743e66b3d626df95e649d404e0ffbf61f83f670. The three, all named in the contract, since the base's file holds the old words and the old bound:
- test_a_concept_in_the_form_is_a_requirement_the_core_reads (test_concept_form.TheForm.test_a_concept_in_the_form_is_a_requirement_the_core_reads)
- test_the_choices_are_listed_and_compared (test_concept_form.TheForm.test_the_choices_are_listed_and_compared)
- test_the_text_is_filled_and_bounded (test_concept_form.TheContractAroundIt.test_the_text_is_filled_and_bounded)

## Size
Outside tests 1 file, 15 and 10 lines added and removed; tests 1 file, 26 and 5. These are the contract's figures. What is loosened: one bound in a test, on the length of the text, from a sixteenth to a fourteenth of the longest Work Order; the launch still refuses a Work Order over 49000 characters.

## Evidence
src/aieos_bootstrap/concept_form.py: SHA-256 72946893975604fb0f0c20fc117975323a804d657739be0bc11d15651608df51, 5131 bytes, 75 lines, numstat 15 10
tests/unit/test_concept_form.py: SHA-256 3635c04a7a4b9b2aa7f355bdbf3031f4d492155d298bd76f643b744333cd8685, 10648 bytes, 166 lines, numstat 26 5
Commit scan (the push check): 41 added lines, the message and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 382, changed paths 2, findings 0; OPS-003: files 382, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-382, commits 1, paths 2, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD 5743e66b3d626df95e649d404e0ffbf61f83f670
GROUP unit: modules 149, tests 5038, modules not exit 0: 0
GROUP integration: modules 57, tests 346, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-382 contract commit bed32c332b93a050a421a6d75ca2391ecd73617c base 655ba6f3dc02a05c53a13d16f7714bd53dd750fc; G0 scope: task TASK-382, commits 1, paths 2, failures 0; GOV-003 evaluator change: yes (2 of 2 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 2 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 382, changed paths 2, findings 0; OPS-003: files 382, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5641 run, 3 failed, tests from 655ba6f3dc02a05c53a13d16f7714bd53dd750fc, src from 5743e66b3d626df95e649d404e0ffbf61f83f670; tests run and skipped: unit_test 5038 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0273: taken in part, the seven readings and the sentence on a choice; one dated line with the older gaps. Still open.
- Every other item the contract lists (DEF-0011, DEF-0020, DEF-0093, DEF-0120, DEF-0131, DEF-0237, DEF-0245, DEF-0256, DEF-0265, DEF-0269, DEF-0271): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 0, dropped 0. Open items before the records of this task: 74, 0 of them blocking v0.1. Accepted limits of this task 5. TASK-382 is the first accepted task of batch 38. Its entry on DEF-0273 records new findings and counts for the batch.

## The landing
By D-12012: one push of the one commit to main, from bed32c332b93a050a421a6d75ca2391ecd73617c to 5743e66b3d626df95e649d404e0ffbf61f83f670, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52680207814 and aieos-native run 52680207660, completed, success; the read by script ended "mismatches: 0" (69 of 69 checks, against a table written before the push): "GOV-003 evaluator change: yes (2 of 2 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 2 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 382 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5038 run, 1 skipped; integration_test 346 run, 0 skipped; property_test 258 run, 0 skipped; the new test is among them. So main's part of AC6 is met.
**What holds from the landing on.** Every drafting contract that `aieos run` makes holds the new words of the form. No launch follows from it.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0); closings owed in all 185, as before (batch 38 has begun with this task and is counted at its end).
