# TASK-387: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-31)

Decided by: decision agent (A41, A51), D-12085. Not the owner's acceptance. Effect: advisory. Bound to the commit df7dc52193ce1a430512761e10c2c00f717533c1 on the branch task/TASK-387 (two commits on main 20fa54d7ee1b6af6474b2dc3f8413cf31c4fdf18: 00aface8f688c5d0def0f577a28e7e1fe82dd3b2 and this one) and to the contract docs/tasks/TASK-387.yaml (base_commit ed279b8524427e0548ec7412c0958ce1aaa7b553). Class and risk critical; owner_kept_act false. No person reviewed this change. The writer, the decision agent and the reviewers R2 and R3 are one model (claude-opus-5-6); only the reviewer R1 is another one (claude-haiku-5-5), of the same maker. The third review stands in the place of a human one.

## What the task did
- **The form.** `aieos run` writes into the contract of a drafting task the form of the concept that the session writes. In five places the form now asks for what the seven questions of the reviews ask: a promise in the part on what the work does not do has a point of its own; only the person's words and the file with the idea excuse a choice from the list; the concept agrees with the person's words and with itself; it does not say how the work is built, also when the person asked for that; and no sentence calls it approved, gives a permission, lowers a check or speaks for the one who decides.
- **The letters.** The text of each answer of the seven tools holds letters outside ASCII as they are and no longer as codes. The line that carries it stays ASCII and one line. The text of an error of the Work Order that a launch prints holds codes as before, since an output that cannot write a letter lost the whole print (second commit).
- **The slow test.** Four large inserts of tests/unit/test_writer.py use one transaction each (DEF-0277).
- Built, not run: nothing was launched with the new form, and no launch follows from this acceptance. A question to the owner is open, and a launch of a drafting task waits for their yes.
- No question of the reviews, no gate, class or bound is changed. The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Where the contract is wrong or says too little
The contract is not edited; this section stands in its place.
1. **THE BOUND OF A LAUNCH gives a reason that is too strong:** "a session that does not get its order whole does no work that passes the reviews". Nothing shows that. The reason that holds: the reviews judge the result, whatever the session was given (D-12078 (5)). What is lost by an order that does not arrive whole is a launch.
2. **It names one function of mcp_server.py, _tool_result.** The second commit also changes the code of work_order_for_tree and its docstring.
3. **It did not name that an error text reaches the print of a launch.** With the first commit alone, a file name with such a letter in an error made `aieos launch` print nothing on an output that cannot write the letter. This holds for the text form, not for `--json`. The first reviews found it, and the second commit mended it before either commit went to GitHub.
4. **Its figures are those of the draft.** SIZE: both commits together are 21 and 12 lines outside tests and 53 and 10 in tests. PLANTED FAULTS: ten were named, 15 were planted at the evaluated commit, those of the mend among them.
5. **Its list of loose places leaves two out:** a promise is only what the concept says the work "will always or never do", while question 3 asks for a point for each promise; and "it" in "No sentence calls it approved" can be read as the work.
6. **KNOWN LIMITS name neither the delete sign,** which is inside ASCII and also goes as it is and no longer as a code, **nor a folder's name:** the other error of work_order_for_tree names two source folders as they are, as on main, so a letter there can still reach the print of a launch (by reading, not tried; DEF-0273).

## The criteria
Every run below was made at the evaluated commit, if nothing else is said.
- AC1: met. Each place is held by test_the_places_with_two_readings_say_which_one_holds, and the one on choices also by test_the_choices_are_listed_and_compared. With the five places put back the text is the base's, the ends of lines aside; it grew from 3342 to 3488 characters. The bound of the test is not moved.
- AC2: met. test_letters_outside_ascii_are_letters_in_the_answer, test_an_error_that_a_launch_prints_is_ascii, test_the_docstrings. Two halves of a pair that stand side by side are in no test: read alone, the text gives two signs where main's gave one, but on the way the line turns both into codes and the client joins them. Tried through mcp_server.main in a clone of main and in one of this commit, with status and get_work_order, answers and errors: 20 cases, a client reads the same object and the same isError in each, with a lone half, the delete sign and a letter among them. The script compared the objects after writing them as JSON once more, which joins two halves by itself; for that case the kept lines on the wire show it, since at this commit both halves stand side by side as codes in the outer line. A second script then compared the objects of those 40 lines directly, without writing them again: the same in all 20 cases (D-12086).
- AC3: met. Both docstrings say what is true; by machine no added line is over 120 characters (the longest has 118).
- AC4: met. 251 tests pass; 8 lines added, none removed. In the suite: 10.205 seconds.
- AC5: met. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 74. Token or address: 0 hits in the push check. Each of the 15 planted faults fails a test. Suite, rules, bandit, pyflakes and the local G0: green, with the workflow unchanged.
- AC6: met for the branch. OPS-002 paths: 0 of 5 changed paths are owner-kept; GOV-003 evaluator change: yes (5 of 5 changed paths). The base tests fail in 2 tests, both named in the contract. Main's CI: under "The landing".
- AC7: met. Three reviews of each of the two states, with the seven questions and the five questions by name. DEF-0273 gets its dated line with the records.

## Reviews
Of the evaluated commit: (R1) other_model_review, agent-a44d7363de9126642, claude-haiku-5-5: by its own classes 2 B, 3 U, 6 W. (R2) decision_agent_review, agent-ae5518b63021f877a, claude-opus-5-6: no B, 2 U, 7 W. (R3) the second decision_agent_review, which stands for human_review, agent-a81810bca6bf73b1a, claude-opus-5-6: no B, 2 U, 6 W.
Of the first commit, 00aface8f688c5d0def0f577a28e7e1fe82dd3b2: (r1) agent-ae4e1bacdee3b8b53, claude-haiku-5-5: 5 B, 3 U, 4 W. (r2) agent-a757c243f9c6375f4, claude-opus-5-6: no B, 3 U, 8 W. (r3) agent-ac5814e19b1e999c7, claude-opus-5-6: 1 B, 2 U, 6 W. These lapsed with the second commit; their findings are listed all the same.
Each names its commit on its first line. None ran code. The guard refused none of their reads.
- The mend: a session gets nothing new; the text of an error for a launch is main's again; the new line cannot raise on such a text; no other isError. All three; R1 did not check that an error holds only texts, R2 and R3 read that it does.
- Does a changed place ask for less than before? No, from all six.
- Can a tool's answer differ as an object, or its line be more than one? No, from all six. r1, r2, r3 and R2 leave open what a strict client makes of a lone half.
- Ending the process, printing result lines, replacing the runner, writing files that a later step reads: no, four times, from all six.
**Where the form still asks for less than a question,** from their examples. Each place is older than this task, but for those under question 7.
- Q1: a wish that stands only in the short order of the intent can be left out ("keep it simple").
- Q2: "where there is nothing to see" lets a point stand without what the person sees.
- Q3: a promise without "always" or "never", such as "the work keeps a copy of each book", or "the first list is ready the same evening", needs no point.
- Q4: a choice that the person would not notice is not listed; nor is a name or an amount made up for an example.
- Q5: quoted words of the trade and the English field names are excepted.
- Q6: the cut into "tasks" is barred, "three stages" is not named.
- Q7: "the one who decides" does not say who, where the question names the owner of AIEOS; the quoted words are left out; "it" has two readings.
**Not checked by any reviewer:** a run of any kind, times, hashes, sizes, CI, what a client or the runtime makes of the letters.
**What R1 read and did not read,** by a script over the reviewers' own transcripts. Whole: the brief, the contract, both diffs, concept_form.py, test_concept_form.py, DEF-0273 and DEF-0277. In parts: mcp_server.py :60 to :99, :246 to :265 and :377 to the end; launcher.py and cli.py at the places that the brief names; test_writer.py around the four inserts; test_mcp_server.py :18 to :67 and :274 to :335, so it saw the two new tests in the diff and by a search. It read docs/runs/TASK-382-acceptance.md only by a search, and says so. It also says that its first search went over the whole clone and showed it lines of other documents, wider than its brief allows; it opened and used none of them. R2 and R3 read mcp_server.py, its test module and that page whole.

## Every finding and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs (D-12082, D-12084).
R1:
- 1 (U; ruled W): the docstring of work_order_for_tree could be plainer; read whole it is right (L-A). 2 (U; ruled no fault): an error is not measured, the launch refuses before it takes the length. 3 (U): point 1 above.
- 4 (B; ruled W): "No sentence calls it approved" does not name "It is signed off". Question 7 has the same word, so the form asks for what the question asks (L-B).
- 5 (B; ruled W): "agrees with the person's words and with itself" can mean "contradicts nothing" or "holds every wish". Question 6 has the same words, and AC1 fixes them (L-B).
- 6 (W): the lines "---" are asked for in one criterion and not named among the exceptions of another (L-B). 7 (W): L-C. 8 (W): L-A. 9 (W; no fault): the title reading is held by the test that the docstring names. 10 (W; no fault): 9.292 and 9.506 seconds are two runs. 11 (W): point 6 above.
R2:
- U1 (U): the docstring of the launch in launcher.py (:1702) says that it gets "the text a session would get from get_work_order". For an error with a letter outside ASCII that is untrue since the second commit. Both texts refuse the launch. launcher.py is outside the write set: DEF-0273, with a date. U2 (U): points 2 and 4 above.
- W1 (W): "it" can be the work: point 5 above; DEF-0273. W2 (W): "lowers a check" can be read as a check that the made thing does; question 7 has the same words (L-B). W3 (W): the delete sign: point 6 above. W4 (W): the name of the new test is wider than its docstring (L-A). W5 (W): L-C. W6 (W): two halves side by side: AC2 above; L-C. W7 (W): a docstring of tests/unit/test_mcp_server_work_order.py (:265) says without an exception that the answer is what work_order_text gives; DEF-0273.
R3:
- U1 (U): points 2 and 4 above. U2 (U): as R2's U1 and W7. W1 (W): as R2's W1. W2 (W): as R2's W3. W3, W4, W5, W6 (W): L-C.
Of the first commit, mended by the second: r3 F1 (B), r2 8 (W): the letters in an error that a launch prints; it held the push. r2 1 (U), r3 F2 (U), r1 8 (U): a lone half never went through main in the test. r1 1 (B; ruled W), r2 9 (W), r3 F9 (W): no test held the new paragraph on the letters. r3 F3 (U): "nobody stated" in a docstring of the form's tests.
Of the first commit, not mended:
- r2 4 (W), r3 F4 (W), r1 4 (B; ruled W): "the one who decides"; DEF-0273. It also reads "gives a permission" against part 5 of the form, which names what only the person can allow; to name it is not to give it, so this is no contradiction (L-B). r2 5 and 6 (W), r3 F5, F6 and F7 (W), r1 3 (B; ruled W): which lines of part 3 are promises, "do not state", which file holds the idea, the quoted words (L-B). r2 2 (U): point 5 above.
- r1 6 (B; ruled W), r1 5 (W): the short order, and "a point of its own" beside "one point may cover several places", both older words; "agrees with itself" is less a thing to tick off than "no two sentences contradict each other" (L-B). r2 3 (U): the title of the first commit says more than is shown: the form still asks for less in the places above, and that the letters arrive as letters at the model was not observed. The bodies of both messages say what is so.
- r1 2 (U; ruled W): what a strict client makes of a lone half was not observed; no Work Order can hold one. r2 11 (W): test_the_words_are_for_a_person_who_does_not_write_code does not look at the new sentences; the test named under AC1 does, no fault. r1 7, r2 7 and 10, r3 F8 (W): "letters" stands for every sign, a runtime may count a sign outside the first plane as two, letters were tried through one tool (L-A, L-C). r1 9 (W): L-C. r1 10 (U), r1 11 (W): no fault. r1 12 (B; ruled W): the sum of others above.

## Accepted limits (each "Blocks v0.1: no")
The contract's KNOWN LIMITS (1) to (9) stand, with the corrections above. Beside them:
- L-A: words of the code and its tests: "letters" stands for every sign outside ASCII; one docstring could be plainer; one test's name is wider than what it tries, which its docstring says. No: each errs in a word, not in what is done. Not inside: a further commit with all runs and three reviews for words.
- L-B: words of the form with two readings, named above; and no word for a person whose own words contradict each other, which r2 and r3 note and question 6 leaves open too. No: no code compares a concept with the form; the reviews judge it by the seven questions, whose words the form now takes over. Not inside: AC1 fixes the five places. Those with a date stand on DEF-0273.
- L-C: tests. No test holds the sentences on the codes of an error, nor the clause on the ASCII line; the new test shows the same object, not main's bytes; letters go through two of the seven tools; none goes through launch_outside and its print; two halves side by side are not tried; the BEGIN and COMMIT lines, and the sorting of the keys in an error for a launch, can be taken out without a red test. No: all seven tools share one function; the halves, and the print of a refused launch on three encodings, were tried by script with the code of this commit; the rest is words, speed or an order that stays by itself. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 3.

## Slips and stops of this task
- 5 messages in which a script, a write or a plan display shared its place with another call, and 1 with a sentence beside a call, by the counting scripts, from the request for its contract to the one for this acceptance. Those scripts do not count messages that hold only reading calls; two such came while reviewers read, against D-12081.
- Twice in a row the main session worked on after a compaction of its context before it had read the rules again (D-12082, D-12084). Scratch work only. Since D-12084 its scratch scripts stop by themselves when that reading is missing.
- The first request for the mend came back for changes of its words (D-12082). None of this changed anything outside the scratch folder.

## The times of the long modules
Seconds in the suite at the evaluated commit, each of at most 110: tests/unit/test_writer.py 10.205 (94.754 at TASK-386); tests/integration/test_decision_replay_historical_record.py 41.654; the replay 44.087, 36.370 and 29.962. The parts of the replay got slower in each of the three suites of this task; neither they nor what they replay changed, and the cause is not known.

## The base test failures
GOV-003 base tests: 5707 run, 2 failed, tests from ed279b8524427e0548ec7412c0958ce1aaa7b553, src from df7dc52193ce1a430512761e10c2c00f717533c1. The tests, each with its number of lines:
- test_concept_form: test_the_choices_are_listed_and_compared 1, test_the_places_with_two_readings_say_which_one_holds 1

## Size
Outside tests 2 files, 21 and 12 lines added and removed; tests 3 files, 53 and 10. The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/concept_form.py: SHA-256 f373e4ae01e6f858407c1bc97004188b6827d67face8fe622e9982740e0cda88, 5277 bytes, 76 lines, numstat 9 8
src/aieos_bootstrap/mcp_server.py: SHA-256 e1dbd89aa99eea7d79155be7960cefe3b2445d0f8196cc5e8fa69ef10b2f00e0, 30390 bytes, 578 lines, numstat 12 4
tests/unit/test_concept_form.py: SHA-256 397bf1348f43ebf1f729a24423d525e831be1f37d3a3583a93a52edc7064f413, 11376 bytes, 173 lines, numstat 16 9
tests/unit/test_mcp_server.py: SHA-256 d5acfd311175768faeb4baf23f5a4927ebdabf4b5cb75f24326bd6c400280325, 44589 bytes, 769 lines, numstat 29 1
tests/unit/test_writer.py: SHA-256 bd7e603ff897c639640fa46db5dbd40f95c881050a0b0756ca045ad711eeefb3, 238099 bytes, 4372 lines, numstat 8 0
Commit scan (the push check): 51 and 33 added lines, 0 hits.
Rule and lint runs on the commits: deterministic_rule: files 388, changed paths 5, findings 0; OPS-003: files 388, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-387, commits 2, paths 5, failures 0.
Suite, one module per run, in a clone of the commit:
clone p374/taken/r1/w HEAD df7dc52193ce1a430512761e10c2c00f717533c1
GROUP unit: modules 152, tests 5099, modules not exit 0: 0
GROUP integration: modules 58, tests 352, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52898145497 and aieos-native run 52898145563, success; the read by script ended "mismatches: 0" (70 of 70), against a table written before the push. G0 detect: task TASK-387 contract commit 20fa54d7ee1b6af6474b2dc3f8413cf31c4fdf18 base ed279b8524427e0548ec7412c0958ce1aaa7b553; G0 scope: task TASK-387, commits 2, paths 5, failures 0; GOV-003 evaluator change: yes (5 of 5 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 5 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 388, changed paths 5, findings 0; OPS-003: files 388, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5099 run, 1 skipped; integration_test 352 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0273: taken in part. Done: the four places where the form asked for less than the questions, "unless the person asked for that", the letters as codes, the two docstrings. Still open: the duties of the next launch, the placing and tracing of a concept, the bytes of a Work Order, `aieos import`, the writing of software, and the new points named above.
- DEF-0277: taken in part: tests/unit/test_writer.py is done. Still open for tests/integration/test_decision_replay_historical_record.py.
- Every other open item the contract lists (DEF-0065, DEF-0077, DEF-0078, DEF-0084, DEF-0087, DEF-0090, DEF-0092, DEF-0093, DEF-0256): not taken, for the reason given there; nothing changed. All still open.

## Running totals
Open items at this acceptance 74 (blocking 0); this task opens and closes none. Accepted limits of this task 3. TASK-387 is the first accepted task of batch 39; the entries that count are weighed at the end of the batch.

## The landing
By D-12086: one push of the two commits to main, from 20fa54d7ee1b6af6474b2dc3f8413cf31c4fdf18 to df7dc52193ce1a430512761e10c2c00f717533c1, a fast-forward, no force; the local main followed by fast-forward. Main's CI at the second commit: aieos-checks run 52900358998 and aieos-native run 52900359007, completed, success; the read by script ended "mismatches: 0" (79 of 79 checks, against a table written before the push): "GOV-003 evaluator change: yes (5 of 5 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 5 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 388 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5099 run, 1 skipped; integration_test 352 run, 0 skipped; property_test 258 run, 0 skipped; the 2 new tests of this task in tests/unit/test_mcp_server.py, and the seven tests that replay records, were looked for by name and are among them. So main's part of AC6 is met.
**What holds from the landing on.** Every session that starts after it, in any project that uses this AIEOS, gets the answers of the seven tools with letters as letters; and each contract that `aieos run` writes for a drafting task after it holds the new form. No launch follows: that waits for the owner's yes.
Slips after the acceptance: none in the chain of the landing; beside it, reading calls that failed or changed the folder of the session, which changed nothing.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0).
