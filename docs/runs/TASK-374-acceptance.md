# TASK-374: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-29)

Decided by: decision agent (A41, A51), D-11933. Not the owner's acceptance. Effect: advisory. Bound to the commit 7072a2b77c0ca476127ceef7aed7f07f5b6636a2 on the branch task/TASK-374 (two commits, 031ce899f6a11de3f8a0fc2e35d8662193d2781c and this one, on main b7f9223ca95d79810095bad2324d82bab16fdd79) and to the contract docs/tasks/TASK-374.yaml (base_commit 8f14318ca689ca9f82fc969029db1d1fd91366db). Risk critical; owner_kept_act false: the owner allowed this kind of work (decision matrix row A106). No human reviewed this change. The writer, the decision agent and both decision agent reviews are the same model (claude-opus-5-6), so those reviews are not independent; the review by claude-haiku-5-5 is the only one by another model.

## What the task did
- **The granted reading** (specification 2 section 7.1): `launcher.start`, step 6a, reads critical in place of low for one kind of task, the drafting task in the form that `aieos run` writes, whatever risk class its contract names, so that it can get a lease; it does so only when four conditions hold at the base: a well-formed declaration of the runtime; task_type drafting; a write set of exactly the three proposal names of one intent id; and the line `granted_work: [drafting]` in the policy file, once and in this one form.
- **The replacing writer** (DEF-0120): `writer.replace_policy` replaces the bytes of the policy file when they have the SHA-256 given. **Built, not called:** no line of src or of a workflow calls it.
- In plain words: the lock can now be opened for one kind of work, turning an idea into a task list, and it is still closed. The policy file holds no grant, so nothing can be leased after the landing that cannot be leased today.
- The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## What the runner showed
Task branch: aieos-checks run 52468944156 and aieos-native run 52468944168, success; the read by script ended "mismatches: 0" (73 of 73), against a table written before the push.

## How the commits came about
- D-11927 released the contract. D-11928 looked at a first scratch commit; two sample lines were added to one test after it, since copies of the code with one rule taken out had shown two gaps. D-11930 approved the commit so made and released three reviews of it.
- Those reviews (R1 agent-a262bbe0ca0a39446, claude-haiku-5-5; R2 agent-af4e3771af3f81532 and R3 agent-a46be609e5167646a, claude-opus-5-6) found no lease against the four conditions as the specification words them. They found sentences that made a bound look stronger than it is ("a declaration reads low at most"; "it can write the three proposal files only"; the comfort about a first part of the text), a loss of bytes with the answer "done" that no text stated, and that the grant line counts between two brackets or after a line "---". That held the push. D-11931 approved one mend, the second commit: sentences, the text of one refused finding, and stronger tests; no condition and no step. The first three reviews lapsed with it.
- D-11932 released the push of the two commits.

## Slips and stops of this task
- One message held a sentence beside two calls of free scratch work (D-11931 (9)). The first scratch run of the mend was red: the rule step refused three calls in new tests; the tests were written again and no check was touched. No released step stopped and nothing was refused.

## The criteria
- AC1: met. test_granted_reading.py: 5 texts with the grant, 25 without it, 4 values that are no text, the empty text; each of the 25 still reads low (asserted since the second commit). test_a_line_inside_an_item_breaks_the_declaration.
- AC2: met. test_another_contract_reads_nothing, test_a_policy_file_that_cannot_be_read_is_no_grant, and one read at the given commit.
- AC3: met. Class TASK374GrantedReading in test_launcher.py, over commits in memory with the real declaration read: a granted task is leased and its record shows max_risk critical; no lease without the grant, with a broken one, for another type, for the task of aieos import, with no declaration or a malformed one; the first two say why. The base's tests on the declaration and the launcher pass (the base tests step).
- AC4: met, with limits L-A and L-C below. Class TASK374ReplacePolicy in test_writer.py. The tests of write_policy are unchanged.
- AC5: met, read at the tip. Bytes under Evidence. Added lines with CR or tab: 0 of 577. Token or address: 0 hits in the push check. The suite passes; rules, bandit and pyflakes are clean; the local G0 names TASK-374.
- AC6: met for the branch. G0 names TASK-374; "OPS-002 paths: 0 of 6 changed paths are owner-kept"; one failing base test, the one the contract names. Main's CI: under "The landing".
- AC7: met. The three reviews and the limits stand below. DEF-0120, DEF-0265 and DEF-0273 get their dated lines with the records.
- Beyond the criteria: 46 copies of the code, each with one rule taken out, were run against the new tests. 41 are noticed. Copies 16, 17 and 19 are equal to the code for every contract; copy 20 changes only the words of one line; copy 41 (no flush before the sync) stands in L-C.

## Where the contract and the commits differ
The contract is not edited.
- SIZE gives 163 added and 12 removed lines outside tests; there are 181 and 15. For the tests it gives 382 and 2; the first commit has 384 and 2, and both commits together have 396 and 2 (accepted by name in D-11931 (4)). The excess is sentences on limits, and samples.
- It speaks of one code commit; there are two.
- Point (b) of its comment lines says that a drafting task without the grant gets a line. Only one in the form of `aieos run` does; the task of `aieos import` gets none.
- Point (c) says that the contract can write three proposal files only. The write set says so; its capabilities, its read set and its risk class are not judged by the granted reading.
- THE REPLACING WRITER says "no other". See L-A. KNOWN LIMITS (5) and (6) are narrower than what is known now: L-B, L-A and L-C.

## Reviews of the evaluated commit
(R1) other_model_review, agent-a436448d2342c9605, claude-haiku-5-5: 1 B, 2 U, 6 W by its own classes. (R2) decision_agent_review, agent-a35f65af309cd54d9, claude-opus-5-6: no B, 3 U, 9 W. (R3) the second decision_agent_review, which stands for human_review, agent-af2f3537cd1ab5477, claude-opus-5-6: no B, 4 U, 5 W. Each names the commit on its first line. None ran code. All three say that the second commit changes no behaviour but the text of the one finding, and answer no to the four questions on ending the process, printing result lines, replacing the runner and writing files that a later step reads.

## One state for each finding
None holds the push (D-11932 (1) to (3)) or the acceptance (D-11933).
- R2 1, R3 U3: replace_policy can empty another file. True, tried; L-A. R1 found no other file written.
- R1 1 (R1: B): the grant counts before any top-level line, not only directly before "adapters:". Ruled W, no deviation: specification 2 says "before the line", not "directly before", and a grant inside the list is refused; L-D.
- R1 2, R2 3, R3 U1: "a letter outside ASCII is no mention" is untrue for a letter whose lower case is ASCII (the Kelvin sign) and for a letter that is added. True (U); the code is stricter than the sentence. Corrected text in DEF-0120.
- R2 2, R3 U2: the list of what the file may hold after "unwritable" is not complete. True (U); the refusal is right. Corrected text in DEF-0120.
- R1 3, R2 5, R3 U4: "No exception escapes" and a KeyboardInterrupt. True (U). Corrected text in DEF-0120; the same sentence at write_policy in DEF-0265.
- R2 4, R3 W1: a second key behind an escape is not named in the docstring. True; KNOWN LIMITS (5) names it; L-B.
- R1 7, R2 9, R3 W3: the test on emptying counts "truncate" only. True; L-E.
- R2 7, R2 8, R3 W2: no test with the name inside a measurement value (tried: no grant, as written), and none of a deleted file (L-C).
- R1 4, R1 5, R1 6, R1 8, R1 9, R2 6, R2 10, R2 11, R2 12, R3 W4, R3 W5: true as written, or looser than the code or the test in the way they say. No change.
Of the first round, not mended: two sentences outside the write set, in decision_replay.py and claude_code_shell_allow.py (DEF-0265); names that begin "_POLICY" (L-E); an id such as INT-7 is accepted, as "INT-<digits>" says.

## Accepted limits (each "Blocks v0.1: no")
- L-A: the race in replace_policy. When a second program puts a link in the place of `.aieos` between two opens of one call, another file of the same size is emptied and written and the answer is "done"; the policy file stays as it was (tried in scratch). The words "and of no other file" of the module paragraph are not true under it. No: nothing calls the function, and whoever can change the folder can empty the other file directly. Not inside: a check in the function would narrow the window and not close it, and a third commit for four sentences would have cost all runs and reviews again. It is an open point too: by D-11932 (1), condition A, DEF-0120 holds the corrected sentences and is not closed before they stand in the code or are moved by a decision; by condition B the request of step 7 shows that nothing else runs on the folder during the call, that before and after it the root, `.aieos` and the policy file are no links and resolve to their own place, that the file then has the SHA-256 of the approved text, and that the repository shows exactly that one path changed.
- L-B: the grant is read by lines and not as YAML, so the exact line counts where a YAML reader may see no top-level key (after a line "---", between two brackets), a line led by any blank and then "#" is a comment, and a second key that an escape, an anchor or a letter outside ASCII hides is not seen. No: the policy file is written by the core's writer under a decision that reads its whole text. Not inside: a test for open brackets is the start of a YAML reader, which the module avoids on purpose (D-11931 (3)); the request of step 7 shows that the text holds no line "---" and no bracket left open.
- L-C: what another writer or a stop during replace_policy can do, stated in the docstrings except where DEF-0120 says otherwise: a change that keeps the size is not seen; bytes added after the size was read are lost; a deleted file is made again, empty; a second name of the file (a hard link) shows the new bytes; a cut leaves a first part, which can read as more than the whole text. No test for these but the empty file, and none for the flush before the sync (copy 41). No: each needs a second program or a stop during the call, and nothing counts until a file is committed under a decision. Not inside: the rule step allows no delete call in a test, and no test here can show a loss of power; for the other points a test could be written, but a gap in the tests alone causes no new commit (D-11931 (6)).
- L-D: the granted reading judges the task's type and its three names, nothing else of the contract; the grant names no adapter; whether the log holds the intent is not asked; a grant with another top-level key between it and "adapters:" has no test. No: the contract is approved by its hash, and the write set is checked by the hook and after the run. Not inside: the specification asks no more.
- L-E: the test on new names of writer.py lets names through that begin with "_POLICY", and the test on emptying counts "truncate" only. No: every new name is seen in the diff by the reviews, and the rule step allows an open in writer.py to read or to append only. Not inside: a W finding alone causes no new commit.
Count of accepted limits of this task: 5. The contract's own KNOWN LIMITS (1), (2), (3), (4) and (7) stand beside them.

## The base test failures
GOV-003 base tests: 5601 run, 1 failed, tests from 8f14318ca689ca9f82fc969029db1d1fd91366db, src from 7072a2b77c0ca476127ceef7aed7f07f5b6636a2. The one: test_only_the_new_function_and_its_helpers_are_added (test_writer.R23TheNamesAtTheBase.test_only_the_new_function_and_its_helpers_are_added). The base's file holds the old list of names; the contract names it.

## Size
Outside tests 3 files, 181 added and 15 removed lines. Tests: 3 files, 396 added and 2 removed lines.

## Evidence
src/aieos_bootstrap/adapter_declaration.py: SHA-256 a1d872b5e318b4978019053dac182433d9c874e6140386f6c0046cec79fb4f7e, 19143 bytes, 325 lines, numstat 73 1
src/aieos_bootstrap/launcher.py: SHA-256 33a5033a86940fa25a63351fbcad4fa74a8744f7694a3636d842700d55dc0548, 172602 bytes, 2676 lines, numstat 28 7
src/aieos_bootstrap/writer.py: SHA-256 c0b046fb60855b2b9e0a2a5e9178a6b2d8732714ae3e120ad5d28993e1402a10, 109379 bytes, 2001 lines, numstat 80 7
tests/unit/test_granted_reading.py: SHA-256 483f0ab084d8480f49b90d65b76a83efab9f5c19413324e3f0a560423ce2cfeb, 8967 bytes, 140 lines, numstat 140 0
tests/unit/test_launcher.py: SHA-256 4006cf697a3acf4749cbbed25b8fde0859d113c1ee667f5aa59598fd204bce2b, 107991 bytes, 1812 lines, numstat 91 0
tests/unit/test_writer.py: SHA-256 b01a1596b331500025bf14ae68aa85c61e2c9fbadbbf650ba6d6174192d41dd7, 237831 bytes, 4364 lines, numstat 165 2
Commit scan (the push check): 547 and 51 added lines, the messages and the names: 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 379, changed paths 6, findings 0; OPS-003: files 379, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-374, commits 2, paths 6, failures 0.
Suite, one module per run, in a clone of the commit:
clone r1out/s_code HEAD 7072a2b77c0ca476127ceef7aed7f07f5b6636a2
GROUP unit: modules 148, tests 5024, modules not exit 0: 0
GROUP integration: modules 56, tests 342, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: G0 detect: task TASK-374 contract commit b7f9223ca95d79810095bad2324d82bab16fdd79 base 8f14318ca689ca9f82fc969029db1d1fd91366db; G0 scope: task TASK-374, commits 2, paths 6, failures 0; GOV-003 evaluator change: yes (6 of 6 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 6 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 379, changed paths 6, findings 0; OPS-003: files 379, findings 0; replay: event logs 1, decision records: 33, replayed and passed: 30, failed: 0, not replayed (violation path): 3; GOV-003 base tests: 5601 run, 1 failed, tests from 8f14318ca689ca9f82fc969029db1d1fd91366db, src from 7072a2b77c0ca476127ceef7aed7f07f5b6636a2; tests run and skipped: unit_test 5024 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0120: taken; the writer is built and not called; one dated line with a new finding. Still open.
- DEF-0265: taken in part, its sentence of launcher.py; one dated line with new points. Still open.
- DEF-0273: taken in part, the code for the task of `aieos run`; one dated line. Still open.
- Every other item the contract lists (DEF-0030, DEF-0059, DEF-0087, DEF-0092, DEF-0101, DEF-0105, DEF-0131, DEF-0139, DEF-0213, DEF-0233, DEF-0237, DEF-0248, DEF-0256, DEF-0269, DEF-0271): not taken or not related, for the reason given there; nothing changed. All still open.

## Running totals
Items opened 0, closed 0, dropped 0. Closings owed in all before this task: 169, against 74 open items, 0 of them blocking v0.1 (docs/plan/v0.1-roadmap.md); the counts with these records are given under The landing. Accepted limits of this task 5 (L-A to L-E). TASK-374 is the second accepted task of batch 37. Its records add three dated entries to existing items; those on DEF-0120 and DEF-0265 record new findings and count for the batch, the one on DEF-0273 records none. Batch 37 so far: one opening, five entries that count, one item closed as done. Batch 26, the older rise that closings count toward, is at 14: DEF-0235 (closed by TASK-369) and DEF-0121 (closed by TASK-373) both counted toward it (D-11923).

## The landing
By D-11934: one push of the two commits to main, from b7f9223ca95d79810095bad2324d82bab16fdd79 to 7072a2b77c0ca476127ceef7aed7f07f5b6636a2, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52471390511 and aieos-native run 52471390661, completed, success; the read by script ended "mismatches: 0" (83 of 83 checks, against a table written before the push): "GOV-003 evaluator change: yes (6 of 6 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 6 changed paths are owner-kept", no change under .github/, rules over 379 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5024 run, 1 skipped; integration_test 342 run, 0 skipped; property_test 258 run, 0 skipped.
The policy file at main holds no grant, so nothing can be leased that could not be leased before; a launch of a drafting task says so in one line more of its answer.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0); closings owed in all 169 (before 169: this task closes no item, and batch 37 is not at its end).
