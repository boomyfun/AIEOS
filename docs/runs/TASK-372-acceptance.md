# TASK-372: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-29)

Decided by: decision agent (A41, A51), D-11892. Not the owner's acceptance. Effect: advisory. Bound to the commit e9bb8c10d92ed5cedc4ffe249940926403856138 on the branch task/TASK-372 (three commits, 8641ab4a74e59460892dd85ffe79d235135488a3, eabedb6e32cb2bbb4657d2de58cab4a3ffe0626a and this one, on main 583b605716131cb67e697b20ff82b44789b4b058) and to the contract docs/tasks/TASK-372.yaml (base_commit 57ebfdd04f671896e783b0d6c9761fd4cf468ea5). Risk high (tests/unit/**, an evaluator path); owner_kept_act false. No human reviewed this change. The writer, the decision agent and the decision agent's review are the same model (claude-opus-5-6), so that review is not independent; the review by claude-haiku-5-5 is the other-model review.

## What the task did
- One new test file, tests/unit/test_deferred_fields.py, with four tests. It reads every docs/Deferred/DEF-*.md. An item that is not closed must say in its header whether it blocks v0.1, with a word of why, and when it is scheduled, and must say when it is resumed. This is the check that master plan section 6 points (5) (d) and (6) (e) name.
- The step unit_test runs every tests/unit/test_*.py, so the check runs without a change of the workflow. Nothing under src/, docs/ or .github/ changes.
- In plain words: an item that is not closed and lacks one of these lines makes a test fail. The test does not say whether a reason is good, or whether a named task or milestone is real.

## What the runner showed
Task branch: aieos-checks run 52367671705 and aieos-native run 52367671593, success; the read by script ended "mismatches: 0" (58 of 58). G0 scope: task TASK-372, commits 3, paths 1, failures 0. OPS-002 paths: 0 of 1 changed paths are owner-kept. No changed path under .github/.

## How the commit came about
- D-11884 (1) found the check named in the master plan and built by nothing; D-11885 released the contract, D-11887 the first commit.
- D-11888 held the push of the first commit: both reviews had found item texts that lack a visible field and pass, and the folder test did not name every faulty item.
- D-11889 held the push of the second commit: a refusal of the first was lost, a sample that AC3 asks for was gone, and more spellings passed. A list of refused spellings does not end, so the third commit names the lines that may stand in a header and refuses every other line.
- The reviews of the first and of the second commit lapsed with the next commit; their findings are in D-11888 (4) and D-11889 (4).
- D-11890 released the push of the third commit. I stopped before it, because one review finding was in doubt (R1 3 below). D-11891 ruled that no finding holds it.

## Slips and stops of this task
- One message held a sentence beside its calls (transcript line 32939). The first call, which wrote one scratch file, ran; the second was refused by the text guard before it ran (line 32949) and was sent again alone. Closed in D-11890 (2).
- One copied file in a scratch clone was deleted without a release (line 30276); its source stands. Closed in D-11885 (1).
- One compaction check was run with other commands added to it (line 32700), and two free calls made a script and ran it in the same call. Closed in D-11889 (2).
- Two free calls began with a change of folder, and one half-made scratch folder was left unused. Closed in D-11888 (2).
- After the landing, while main's CI ran, the session's memory was compacted (transcript line 34113) and the reading that must follow was not done at once. The last three read-only steps of the landing (CI2, CI3 and STEP, lines 34363 to 34373) and the first drafts of these records ran before it. It was found by the check before the next request; the reading was then done in full. No write to the repository lay in between.
- Several free reading calls of the same hours began with a change of folder, and one of them discarded the output of that change. They changed nothing.

## The criteria
- AC1: met, with one point stated: faults() (:55 to :89) holds the rule for an item's text. The word of a status ends at a space or an opening bracket. So "open (see Log)" and "open see Log" come under the field rules, and "open, see Log" or "open. See Log" is refused by name as an unknown word, although AC1 says "also with a note after the word". Nothing escapes by it, and no item is written so (R1 3; D-11891 (3)).
- AC2: met. test_every_item_of_the_folder_has_its_fields (:95 to :102).
- AC3: met, with one point stated: test_the_status_decides_which_fields_an_item_needs (:108 to :115) and test_each_broken_item_is_refused (:117 to :150). The samples of a blocking item with "none" or "not scheduled", and the open item with a note and a missing field, differ from the good sample by two changes, where AC3 says "one change". AC3 asks for both cases in those words, and the item with "yes" alone is tested as good (:150), so each blocking sample is one change from that one (R2 W10; D-11891 (5)).
- AC4: met, in a new scratch clone at the evaluated commit:
  - entries in the folder 272; misnamed []
  - files 271; status words {'done': 190, 'open': 72, 'dropped': 1, 'closed': 8}; under the field rules 72; with faults 0
  - without Status: 72 of 72 open items refused
  - without Blocks v0.1: 72 of 72 open items refused
  - without the reason of Blocks v0.1: 72 of 72 open items refused
  - without Scheduled in: 72 of 72 open items refused
  - without Resume when: 72 of 72 open items refused
  - with an unknown status: 72 of 72 refused
  - folder test over a folder empty: fails
  - folder test over a folder good: passes
  - folder test over a folder broken: fails
  - folder test over a folder misspelled: fails
- AC5: met. Only the file of the write set changed. The whole suite passes in a clone, one module per run. The added lines hold no CR, tab or non-ASCII character, and the push check found no token or address in them. bandit and pyflakes are clean. The branch CI succeeded and names TASK-372. The four tests of the new module in its log:
  - test_a_name_that_is_no_item_is_refused (test_deferred_fields.DeferredFields.test_a_name_that_is_no_item_is_refused) ... ok
  - test_each_broken_item_is_refused (test_deferred_fields.DeferredFields.test_each_broken_item_is_refused) ... ok
  - test_every_item_of_the_folder_has_its_fields (test_deferred_fields.DeferredFields.test_every_item_of_the_folder_has_its_fields) ... ok
  - test_the_status_decides_which_fields_an_item_needs (test_deferred_fields.DeferredFields.test_the_status_decides_which_fields_an_item_needs) ... ok
- AC6: met. The brief asks the four questions of D-11784 (3); both reviews answer no to each. Tests run and skipped are in Evidence; the limits are below.

## Where the contract and the commit differ
The contract is not edited.
- SIZE gives the trial's 110 added lines. The three commits together give 154 added and 0 removed in one file; the limit was raised to 160 lines for this file in D-11888 (6).
- WHAT CHANGES and AC1 speak of one function. A second one, misnamed() (:50 to :52), holds the rule for file names: test_a_name_that_is_no_item_is_refused (:104 to :106).
- The reason on DEF-0162 ("its open points are about counts that the code under test can write") covers a part of that item's points.
- The objective says "blocks v0.1 without a task or milestone". AC1, and so the test, refuses only a schedule that begins with "none" or "not scheduled". L-A.
- KNOWN LIMIT (4) says that a closed item is not held to the other fields. True; but it is held to the title and to the form of the header lines.
- KNOWN LIMITS leave out what L-A to L-C below state.
- Stricter than AC1 and AC2, by D-11885 (7), D-11888 (5) and D-11889: a first line that is not a title of the form of the docstring; in an item that is not closed, a second "Resume when" heading, or a code block or a comment above the text of "Resume when"; a bare "yes" or "no" without a reason in brackets; a file of another name in the folder; a header line of another form; "Opened", "Deferred by" or "Decision group" twice in an item that is not closed (D-11889 (7)).

## Reviews of the evaluated commit
(R1) other_model_review, agent-a69cb5d99d36b7200, claude-haiku-5-5: 9 findings (3 B, 2 U, 4 W by its own classes). (R2) decision_agent_review, agent-ab2e539f4ebd1127c, claude-opus-5-6: 4 B, 3 U, 12 W by its own classes. Each names the commit. Neither ran code; the item texts they name were run through the rules of all three commits.

## One state for each finding
None holds the push or the acceptance (D-11891 (3) to (6)).
- R1 1 (R1: B) and R2 W2: "no (a reason" without a closing bracket passes. True. W: a reason is given. L-B.
- R1 2 (R1: B): a second heading "## Resumewhen", or one with a letter that only looks the same, is not counted. True. W: the part that AC1 asks for is there. L-B.
- R1 3 (R1: B): "open, see Log" is refused. True; under AC1 above. L-C.
- R1 4 (R1: U): the docstring of faults() says "up to the first step that finds one", and three faults may come together. W: one step can find several.
- R1 5 (R1: U), R2 B3, R2 U1: a first line under "Resume when" that begins with "#" or "<" is refused, and the commit message says "any text". True. The message stays as it is (D-11889 (8)). L-C.
- R1 6: a test has another name than in the first commit. True; no action.
- R1 7, R1 8, R2 W4: a header line of spaces only, or one that goes on with a bracket, a quote mark or a backtick, is refused. True. L-C.
- R1 9, R2 W10: AC3 above.
- R2 B1 (R2: B): a second answer inside the line of another field, or in a line that goes on under it, passes; the second commit refused it. True; accepted in D-11889 (6) a. L-B.
- R2 B2 (R2: B): one of the other three fields twice is refused, and no text says so. True; above.
- R2 B4 (R2: B): "yes, through DEF-0136 (why)" is refused. True; DEF-0152 and DEF-0153 are written so, and both are closed. L-C.
- R2 U2: the commit message says "Any other line is a fault" and leaves out the list lines of closed items; the docstring has them. True.
- R2 U3: the docstring of faults() says that the other fields of a closed item are not read; their lines are read for form. True; the sentence makes the check look weaker, not stronger. No action.
- R2 W1: "  _Status_: done", "  __Blocks v0.1__: yes (x)" and "  Blocks  v0.1: yes (x)", each behind two spaces, pass as lines that go on. True. The docstring says "not with a field's name and a colon", which is true to the letter, since these are not the name in its spelling; a reader could take it as wider. L-B.
- R2 W3, W5, W6: good texts that are refused. True. L-C.
- R2 W7, W8, W9: a bare "- Status:" has no sample of its own (run by hand, it is refused); one assertion shows nothing about list lines for an open item, which another sample covers; the title rule has one kind of sample. True; test strength, no action.
- R2 W11: the number in the title is not compared with that of the file name. True. L-B.
- R2 W12: a closed item with its Status inside a comment passes. True; accepted in D-11889 (6) c. L-B.

## Accepted limits (each "Blocks v0.1: no")
- L-A: what a value says is not judged. "Blocks v0.1: yes" passes together with "later", "TBD" or "v0.2 or later", and an item that does not block may say "none". The rule of master plan section 6 point (5) (d) asks for a task or milestone by name; this half of the rule is still read by hand, at each acceptance and at the M8 exit review, although point (6) (e) of that section asks for this only until this check exists. No: point (5) (a) keeps M8 from ending while any item marked "yes" is open, whatever its schedule says, and no open item says "yes" today. Not inside: a word list would refuse good free text, and a stricter form, which 31 of 33 older blocking items pass, still would not show that a milestone is real or still to come (D-11887 (4) b, D-11888 (7), D-11885 (6)).
- L-B: the rule reads the raw text, line by line. So these pass: a second answer inside another line (the title, another field's value, a line that goes on), also with marks or two spaces inside the name; an indented list line that names a field, or a comment mark inside a header line, in a closed item; markup that only a renderer would hide or alter; a reason without its closing bracket; a second "Resume when" heading in a spelling the rule does not know; a title number that is not the file's; two files with one number. No: in none of these does an item that is not closed lack one of the three field lines. Not inside: a list of spellings does not end (D-11888 (10), D-11889 (6)).
- L-C: the cost of the strict form. These good texts are refused by name: a comma or full stop directly after the status word; "yes, through ... (why)"; a value that begins on the next line; a line that goes on with a bracket, a quote mark or a backtick; a header line of spaces only; a comment or code mark in running text above the text of "Resume when"; "#3: resume when ..." in a Log line; a first line under "Resume when" that begins with "#" or "<". A new field, or a new kind of header line in the README's template, needs a change of this test. No: it fails closed, and no item of today is hit. Not inside: ruled in D-11889 (5) and D-11891 (7).
- L-D: three changed copies of the folder test pass all four tests: one that does not look at the names, one that allows an empty folder, one that does not compare the faults. No: the folders of AC4 show each of the three at work by hand. Not inside: tests of a test of five plain lines (D-11887 (5)).
Count of accepted limits of this task: 4. The contract's own KNOWN LIMITS (1) to (6) stand beside them.

## The base test failures
None. GOV-003 base tests: 5596 run, 0 failed.

## Size
Outside tests 0 files. Tests: 1 file, 154 added and 0 removed lines.

## Evidence
tests/unit/test_deferred_fields.py: SHA-256 34b1c88595a74666db37a2079ca5c5ab2bebf2f1813a8445005022bea96f35cd, 8996 bytes, 154 lines
.github/workflows/aieos-checks.yml: SHA-256 e9aa04656ccec527f95bd48f4b122596d27573fd5d2e93039d1ef94fabaaadda, unchanged by this task
Commit scan (the push check): 126, 71 and 86 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 378, changed paths 1, findings 0; OPS-003: files 378, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0 (PyYAML is this machine's build, not the workflow's file); local G0: commits 3, paths 1, failures 0.
Changed copies of the test file: 57, of which 3 still pass (L-D).
Suite, one module per run, in a clone of the commit:
clone HEAD e9bb8c10d92ed5cedc4ffe249940926403856138
GROUP unit: modules 147, tests 5000, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-372 contract commit 583b605716131cb67e697b20ff82b44789b4b058 base 57ebfdd04f671896e783b0d6c9761fd4cf468ea5; G0 scope: task TASK-372, commits 3, paths 1, failures 0; GOV-003 evaluator change: yes (1 of 1 changed paths); OPS-002 paths: 0 of 1 changed paths are owner-kept; INV-001 verdict pass; INV-002 verdict pass; INV-004 verdict pass; deterministic_rule: files 378, changed paths 1, findings 0; OPS-003: files 378, findings 0; conformance base run: outcome pass; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5596 run, 0 failed, tests from 57ebfdd04f671896e783b0d6c9761fd4cf468ea5, src from e9bb8c10d92ed5cedc4ffe249940926403856138; tests run and skipped: unit_test 5000 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0030: not related; no step of the workflow changes. Still open.
- DEF-0115: not taken; what the steps do for a task commit pushed straight to main needs a design. Still open.
- DEF-0133: not related; its state is given at the M8 exit review. Still open.
- DEF-0162: not taken; its points (i) to (iv) and (c) stand, and no step or count changes. Still open.
- DEF-0245: one dated Log line for the message at line 32939; no change of the guard. Still open.

## A question for the README of docs/Deferred
Not decided here; it goes with the records of the item states. Should the README say that a note follows the status after a space or in brackets; that "yes" and "no" need a reason in brackets; which words mean closed; that no code block or comment stands above the text of "Resume when"; and that this test checks the header line by line?

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 4 (L-A to L-D). TASK-372 is the fourth accepted task of batch 36. Its records add one dated entry to an existing item (DEF-0245); it does not count for the batch, because it records no new finding (revision 24).

## The landing
By D-11893: one push of the three commits to main, from 583b605716131cb67e697b20ff82b44789b4b058 to e9bb8c10d92ed5cedc4ffe249940926403856138, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52370661761 and aieos-native run 52370661763, completed, success; the read by script ended "mismatches: 0" (68 of 68 checks). The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5000 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.
With the records of this task: open items 72 (before 72); items that block v0.1: 0 (before 0).
