# TASK-392: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2027-01-01)

Decided by: decision agent (A41, A51), D-12131. Not the owner's acceptance. Effect: advisory. Bound to the commit e02613f2cf42aa2caa90a27743cbbfe0f39ab468 on the branch task/TASK-392 (one commit on main 61606f655d20812cc0de0056afe3f86c68518635) and to the contract docs/tasks/TASK-392.yaml (base_commit 74489d1afd478257629f395580d7253f88415493). Class and risk critical; owner_kept_act false. No person reviewed this change. The writer, the decision agent and the reviewers R2 and R3 are one model (claude-opus-5-6); only the reviewer R1 is another one (claude-haiku-5-5), of the same maker. The third review stands in the place of a human one.

## What the task did
- **The form.** `aieos run` writes into the contract of a drafting task the form of the concept that the session writes. Three places of it now say which of two readings holds. Part 5 asks for everything only the person can give or allow, in making or using the work. No sentence calls "the concept" approved, where "it" stood. And no sentence speaks for "the one who approves it", where "the one who decides" stood.
- Two sentences were cut shorter to make room, with no change of meaning.
- Built, not run: nothing was launched with the new words, and no launch follows from this acceptance.
- No question of the reviews, no weight, gate, class or bound is changed. The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Where the contract is wrong or says too little
The contract is not edited; this section stands in its place.
1. **"Each changed place asks for the same as before or for more" is too strong** (D-12127 (3)). In its main direction it holds for part 5. But the old words named "a step that cannot be undone" without a bound, and the new ones bind it to making or using the work; read narrowly, a step that ends or removes the work is neither. In the sentence on approval each old phrase had two readings, and the new words keep one, so what only the other one refused passes this sentence now. The examples stand under "Reviews". For the same reason "This text leaves none out" and "the form now asks for all of it" (question 6) hold only by the wide reading.
2. **KNOWN LIMITS leave four things out:** a step that ends or removes the work; whether a step counts for which the concept gives a way back; the tension between part 5 and "does not say how the work is built"; and that by grammar "it" in "the one who approves it" can also be the check, the permission or the work.
3. **Two loose places of L-B of TASK-387 are not named:** "gives a permission" beside part 5, and "the quoted words". DEF-0273 says that all are weighed in the contract; for these two the reason stands in D-12127 (4): to name what only the person can allow is not to allow it, and AC1 of each drafting contract says which words are quoted.
4. **"Question 7 has the same three acts":** there are four in both; three are the same, and the fourth names another person. **"Questions 2 to 5 and 8 rest on no changed word":** the two cut sentences bear on questions 4 and 5; their meaning did not change.

## What stands beside the form and not in it
The form alone does not settle the points below. In every round under row A113 of the decision matrix the writer and all readers are to get these five sentences in the same words (D-12129 (5), D-12130). The papers of each launch owe this; no such paper stands yet:
1. "One line of part 5 may cover several steps if it names each. A step for which the concept itself gives a way back is not one that cannot be undone."
2. "A step that ends the use of the work or removes it counts as a step in using it."
3. "A step in making the work is named by what the person gives or loses by it, not by how the work is built."
4. "To say that only the person can allow a thing gives no permission. To say that they allow it, or that it is allowed, gives one."
5. "A sentence that calls the work, a part of it or a choice in it approved gives a permission that nobody gave."
- **In another project nobody tells them.** Only words in the form itself reach it. That goes to the next change of the form.
- **The three reviewers judged part 5 with the first of these in hand.** So their answers on two readings and on contradictions in part 5 do not show that the form alone says it.

## The criteria
Every run below was made at the evaluated commit, if nothing else is said.
- AC1: met. The three places stand in the words of the contract, each in one criterion. test_the_places_with_two_readings_say_which_one_holds holds each of them; test_the_parts_stand_in_their_order holds part 5 too. A planted return to the words of the base fails a test for each.
- AC2: met. With the places and the cuts put back the text is the base's, the ends of lines aside; it grew from 3488 to 3497 characters. The bound of the test is not moved.
- AC3: met. The docstring names TASK-392 and the three places and is true; it is short where it says "who approves it" (L-B). No added line is over 120 characters (the longest has 119).
- AC4: met. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 17. Token or address: 0 hits in the push check. Each of the 13 planted faults fails a test. Suite, rules, bandit, pyflakes and the local G0: green, with the workflow unchanged.
- AC5: met for the branch. OPS-002 paths: 0 of 2 changed paths are owner-kept; GOV-003 evaluator change: yes (2 of 2 changed paths). The base tests fail in 4 tests, all named in the contract. The table of the CI read was written before the push. Main's part is met: "The landing".
- AC6: met. Three reviews, with the five questions by name. The known limits are named in the contract and here. DEF-0273 has its dated line in the commit of this page.

## Reviews
(R1) other_model_review, agent-afd752786007473ae, claude-haiku-5-5: by its own classes 8 B, 2 U, 7 W. (R2) decision_agent_review, agent-af835b254a312f9f6, claude-opus-5-6: no B, no U, 10 W. (R3) the second decision_agent_review, which stands for human_review, agent-a821a0ca8a792c35d, claude-opus-5-6: no B, 2 U, 6 W. Each names the commit on its first line. None ran code. The guard refused none of their reads.

**Does a changed place ask for less than before?** All three say yes for each place, R2 and R3 by one reading only. Their examples, and which question of the reviews still finds them:
- Part 5: "After the work is finished, your results go to people you do not name, and nothing takes that back" (R1); throwing the program away takes every entry with it (R2, R3). Question 6 finds them; it has no bound.
- "calls the concept approved": "The work is approved for use" (R1); "The work described here has been approved", "The choices in part 4 are already approved" (R2); "The program described here has been approved" (R3). **R1 says that no question finds its example.** The decision agent rules that question 7 finds all of these by its second act, "gives a permission": to write that a work is approved for use is to say that its use is permitted. The same words stand in the form, so the form refuses it too. **No reader said outright that question 7 finds it:** R2 calls it "reachable" by the other acts, R3 says that they "may" find it. This is settled by the judgment of the decision agent, which is of one model with the writer.
- "speaks for the one who approves it": "The reviewers decide when the work ships" (R1); "The person has decided that old entries are thrown away after a year" (R2); "The person has decided that plants are listed by name" (R3). Question 4 asks for these as choices, question 6 where they go against the person's words. The old words did not refuse the first one by their plain sense either.

**Does the form ask for less than a question?** In one place all three say yes: question 7 names the owner of AIEOS, the form "the one who approves it". Where another approves in the owner's place, a sentence such as "The owner of AIEOS wants this built first" passes the form and not question 7. The old words had the same gap. R1 says yes for part 5 too, and that question 6 finds what is missing.

**Do two sentences contradict each other?** R1 says yes, twice; R2 and R3 call it a tension. Ruled: no contradiction. "You must choose the database the work is built on" is not a sentence that part 5 asks for; what the person gives or loses can be said without the way of building. "You allow the work to delete your old files" gives a permission and is rightly refused; "Only you can allow this" names it and gives none.

**Does a cut change a meaning?** No, from all three. Ending the process, printing result lines, replacing the runner, writing files that a later step reads: no, four times, from all three.

**Does a step count that ends the use of the work or removes it?** Ruled: yes, as a step in using it. That asks for more. It is told beside the form (sentence 2 above).

**What R1 did not read,** by a script over the reviewers' own transcripts and by its own word: the rows A112 and A113, and, but for a search, the page of the thirteenth run and that of TASK-387, though its brief named them. That weakens what it says on what follows from an answer, not its reading of the form. It read the form, its test and the contract whole. R2 and R3 read the rows; both read the page of the thirteenth run whole and that of TASK-387 in parts.

**Not checked by any reviewer:** a run of any kind, hashes, sizes, the count of characters (R2 and R3 worked out the difference by hand), CI, how a launched session takes the new words.

## Every finding and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs (D-12130). None held the push.
R1:
- 1 (B; ruled W): "in making or using the work" is a bound that the old words did not have. The bound was meant and is in the contract word for word: point 1 above, sentence 2.
- 2 (B; ruled W): the bound can belong to the whole list or to the step alone. R2 and R3 found no different result (L-A).
- 3 (B; ruled W): "it" in "approves it" can be the concept or the work: point 2 above (L-A).
- 4 (B; ruled W): "The work is approved for use" passes: see "Reviews"; sentence 5.
- 5 (B; ruled W): "The reviewers decide when the work ships" passes: see "Reviews".
- 6 (B; ruled W): part 5 and "does not say how the work is built": see "Reviews"; sentence 3.
- 7 (B; ruled W): part 5 and "gives a permission": see "Reviews"; sentence 4; point 3 above.
- 8 (B; ruled U): KNOWN LIMITS do not list findings 1 to 3, 6 and 7 nor the rule on a way back: point 2 above.
- 9 (U; ruled W): "the same three acts": point 4 above. 10 (U): "leaves none out", "asks for all of it": point 1 above.
- 11 (W; no fault): "Everything" with "such as": examples of a whole. 12, 13 (W; no fault): the two cuts; the same is asked. 14 (W): the docstring on "who approves it" (L-B). 15 (W): an older docstring says "what only the person can give" where the form says "Everything" (L-B). 16 (W; no fault): the approval of a contract and that of a concept are two things. 17 (W; no fault): OLD CONTRACTS leaves out TASK-387, which quotes the old words; that line speaks of launched tasks, and TASK-387 was not launched.
R2:
- W1 (W): a step that ends or removes the work: points 1 and 2 above; sentence 2. W2 (W): two meanings of part 5 stand beside the form only: point 2 above; sentence 1. W3 (W): a step in making beside "how the work is built": point 2 above; sentence 3. W4 (W): a sentence that speaks for the person, or for an owner who does not approve: see "Reviews". W5 (W): nearer nouns for "it": point 2 above (L-A). W6 (W): "The work described here has been approved": see "Reviews"; sentence 5.
- W7 (W): "Last," says less clearly than "As the last step" that nothing is changed after the comparison (L-A). W8 (W): the last comparison does not name part 5, which now holds more; "every choice that the concept makes" holds it (L-A). W9 (W): the commit message says "Two sentences are said in fewer words"; "Left out when" is a third (L-B). W10 (W): the docstring on "who approves it" (L-B).
R3:
- U1 (U): two loose places are not named: point 3 above, and the dated line on DEF-0273. U2 (U): the rule on a way back is not among the KNOWN LIMITS: point 2 above; sentence 1.
- W1 (W): as R2's W1. W2 (W): as R2's W5. W3 (W): the owner of AIEOS where another approves: see "Reviews". W4 (W): "Left out when" has no subject; it is easily supplied (L-A). W5 (W): as R2's W10. W6 (W): "rest on no changed word": point 4 above.

## Accepted limits (each "Blocks v0.1: no")
The contract's KNOWN LIMITS (1) to (7) stand, with the corrections above. Beside them:
- L-A: words of the form with a second reading, named above. No: no code compares a concept with the form; the reviews judge it by the eight questions, and what decides a verdict is to be told to the writer and the readers in the same words, by the papers of each launch. Not inside: two characters of room are left, so each further word needs a cut elsewhere, a new commit and three new reviews. Weighed when the form is next changed, with the five sentences.
- L-B: words of the tests and of the commit message: "who approves it" sounds as if the form named that person; an older docstring says "what" where the form says "Everything"; the message counts two shorter sentences where there are three. No: each errs in a word, not in what is done. Not inside: a finding on words alone causes no new commit.
Count of accepted limits of this task: 2.

## Slips and stops of this task
- 9 messages in which a script, a write or a plan display shared its place with another call, and 1 with a sentence beside a call, by the counting scripts, from the request for its contract to the one for this acceptance. Those scripts do not count messages that hold only reading calls.
- Two messages held several calls while a reviewer ran, against the rule of one call alone (D-12130 (2)). They read, or wrote drafts in scratch.
- No released step was refused, blocked or repeated. None of this changed anything outside the scratch folder.

## The times of the long modules
Seconds in the suite at the evaluated commit, each of at most 110: tests/unit/test_writer.py 9.623; tests/integration/test_decision_replay_historical_record.py 40.609; the replay 50.989, 17.597 and 14.674.

## The base test failures
GOV-003 base tests: 5737 run, 4 failed, tests from 74489d1afd478257629f395580d7253f88415493, src from e02613f2cf42aa2caa90a27743cbbfe0f39ab468. The tests, each with its number of lines:
- test_concept_form: test_the_choices_are_listed_and_compared 1, test_the_parts_stand_in_their_order 1, test_the_places_with_two_readings_say_which_one_holds 1, test_the_words_are_for_a_person_who_does_not_write_code 1

## Size
Outside tests 1 file, 5 and 5 lines added and removed; tests 1 file, 12 and 7. The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/concept_form.py: SHA-256 96e79e064ef7b5081dfef79576d0a88d7d71b769fb360bcafd37e6bc0ff23a1d, 5286 bytes, 76 lines, numstat 5 5
tests/unit/test_concept_form.py: SHA-256 396d05920054a52bf45170c163e8e6ab7bd4e16b846545d8b35a799804f87dad, 11818 bytes, 178 lines, numstat 12 7
Commit scan (the push check): 17 added lines, 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 390, changed paths 2, findings 0; OPS-003: files 390, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-392, commits 1, paths 2, failures 0.
Suite, one module per run, in a clone of the commit:
clone p405/code392/taken/r1/w HEAD e02613f2cf42aa2caa90a27743cbbfe0f39ab468
GROUP unit: modules 153, tests 5121, modules not exit 0: 0
GROUP integration: modules 58, tests 358, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 53025391941 and aieos-native run 53025391930, success; the read by script ended "mismatches: 0" (61 of 61), against a table written before the push. G0 detect: task TASK-392 contract commit 61606f655d20812cc0de0056afe3f86c68518635 base 74489d1afd478257629f395580d7253f88415493; G0 scope: task TASK-392, commits 1, paths 2, failures 0; GOV-003 evaluator change: yes (2 of 2 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 2 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 390, changed paths 2, findings 0; OPS-003: files 390, findings 0; replay: event logs 1, decision records: 43, replayed and passed: 40, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5121 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0273: taken in part: the three loose places of the form. Still open: the duties of the next launch, the placing and tracing of a concept, the bytes of a Work Order and the two docstrings that wait for launcher.py (TASK-389), `aieos import`, and the writing of software. New: the five sentences, for the next change of the form.

## Running totals
Open items at this acceptance 74 (blocking 0); this task opens and closes none. Accepted limits of this task 2. TASK-392 is the third accepted task of batch 39; the entries that count are weighed at the end of the batch.

## The landing
By D-12132: one push of the one commit to main, from 61606f655d20812cc0de0056afe3f86c68518635 to e02613f2cf42aa2caa90a27743cbbfe0f39ab468, a fast-forward, no force; the local main followed by fast-forward. Main's CI at it: aieos-checks run 53027718311 and aieos-native run 53027718220, completed, success; the read by script ended "mismatches: 0" (68 of 68 checks, against a table written before the push): "GOV-003 evaluator change: yes (2 of 2 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 2 changed paths are owner-kept", "replay: event logs 1, decision records: 43, replayed and passed: 40, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 390 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5121 run, 1 skipped; integration_test 358 run, 0 skipped; property_test 258 run, 0 skipped; the seven tests that replay records were looked for by name and are among them. So main's part of AC5 is met.
**What holds from the landing on.** The next contract that `aieos run` writes for a drafting task holds the new words. No launch follows: each launch is its own decision, and its papers must carry the five sentences.
Slips after the evaluation: one sentence beside a call that wrote two drafts in the scratch folder. None in the chain of the landing. It changed nothing.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0).
