# L-0004: Check drafts, counts and preconditions first

Rule: Before showing a draft, a count or a plan for approval, check it against the exact source lines and current files, compute every count from the artifact itself, and check the preconditions of an action before running it.

- Status: active
- Category: accuracy
- Binding: working rule 6 in the rules book (recorded on 2026-10-05 by Claude under the owner's delegation, transcript :3802).

## Pattern
Claude finds its own errors late. Reviewers or the owner find them, round after round, in text Claude had just read.

## Occurrences
At least ten in session 2026-10-04-1817 (../History/2026-10/2026-10-04-1817-idea-to-cs3v2.md):
- **2026-10-04.** Two misses on the first day:
  - A file-name case slip left the idea notes out of the first commit (:48, :108).
  - A push was rejected because GitHub had a newer commit (:146 to :164).
- **2026-10-05 (:1012 to :1212).** Defects surfaced across plan updates 1 to 7, and the owner asked why (:1391).
- **2026-10-05 (:1544, :1569).** A workflow ran with a placeholder instead of the real data.
- **2026-10-05 (:1987, :1995, :2103, :2174).** DS4 v1 had mapping and count errors. DS4 v2 then claimed 72 notes were fixed, but they were never written.
- **2026-10-05 (REG-0-lite closure record, lesson 4).** Claude's extraction labelled commitments EXPLICIT more often than the blind pass did: the blind reader labelled about 93 pairs weaker.
- **2026-10-05 (:2544).** The plan document given to the owner for approval was stale.
- **2026-10-05 (:3649, :3716).** The P-CRED baseline v1 had 3 blocking defects. Claude's statement that the MP was silent on scope was false.
- **2026-10-05 (:4137, :4237).** CS-3 v1 drew 23 review findings.
- **2026-10-05 (:4404, :4439).** The decision-agent draft drew 28 findings, 14 of them blocking.
- **Minor (:220).** The v0.4 report said there were three kinds of STOP but listed four.

One incident in session 2026-10-06-0306 (../History/2026-10/2026-10-06-0306-real-decider-rechecks-and-push.md):
- **2026-10-06 (:985 to :989; D-016).** Claude ran the approved push without having read the decision's conditions: the notification was cut short, and it applied the conditions of an earlier decision instead. Two pre-checks were missing: the repository-root check, and a fresh read of the allow rule. The push itself matched the decision.

Three incidents in session 2026-10-06-0602 (../History/2026-10/2026-10-06-0602-rules-book-definition-and-log-split.md):
- **2026-10-06 (D-024).** The request said "REVIEWS: None", but a same-model audit finding on the subject existed (D2, 0302fdd2 :4263). The decision agent found it.
- **2026-10-06 (before D-025).** The drafted order missed a precondition: the executor's clean-tree check fails after the D-022 write. Claude found it before sending, and the tests in the draft, run before that write, were re-run under D-025 K5.
- **2026-10-06 (before D-025).** A hand-shortened SHA-256 in the draft had a wrong ending. Claude found it before sending and replaced the list with machine output.

One incident in session 2026-10-06-1635 (../History/2026-10/2026-10-06-1635-gitattributes-closure-and-wording-delegation.md):
- **2026-10-06 (:89; D-029).** Claude offered the owner, as a delegable fix, the decision agent's remark that the A41 marker describes only three of "four corrections", without checking it and without checking who may change row A41. The marker describes all four (decision log :4499), and A41 is the owner's. The part was withdrawn and the owner told.

Three incidents in session 2026-10-07-0100 (../History/2026-10/2026-10-07-0100-a14-steps-1-5-audit.md):
- **2026-10-07 (D-055).** The audit table shown to the owner listed, as item 14, a missing pointer in decision file D-051 that already existed (D-051:116). Claude had not re-read the file before showing the table. The decision agent found it, and the item was dropped.
- **2026-10-07 (D-058 log).** In chat, Claude gave the SHA-256 of the D-058 executor log from memory, wrongly, and corrected it in the next message from the machine output.
- **2026-10-07 (D-061 log).** Again: before writing the D-061 log, Claude gave its request hash in chat without reading the machine output, and it was wrong; it was corrected in the next message, before writing. Since then every hash in chat is pasted from machine output.

Two incidents in session 2026-10-08-1702 (../History/2026-10/2026-10-08-1702-spec-1-approved-spec-2-drafted.md):
- **2026-10-08 (D-148 request).** Two abbreviated hashes were typed from memory and wrong. Claude found them before sending, fixed them from machine output and checked every hash of the request by script.
- **2026-10-08 (D-148).** The request said that four embedded logs had no CR bytes; two had 9 and 13. The own check had compared only the logs without them. The decision agent found it, and the resubmission corrected it.

Four kinds of incident in session 2026-10-08-1825 (../History/2026-10/2026-10-08-1825-m1-done-spec-2-and-risk-rules.md):
- **2026-10-08 (D-156 request).** Two abbreviated hashes were typed with wrong endings; the script check found them before sending.
- **2026-10-08 (D-157, D-158, D-164, D-165 requests).** Four times, the first text of a request gave transcript line numbers from memory, all wrong; each was corrected from the steps tool's output before sending. The fourth came right after the third request had said that line numbers would be pasted from the tool only: the tool was run after the request was written. Rule since D-166: the steps tool runs first, and a request is written only from its output.

Two incidents in session 2026-10-08-2113 (../History/2026-10/2026-10-08-2113-genesis-instance-2-ratified.md):
- **2026-10-08 (D-168 request).** Two file sizes and one transcript line were typed from memory, all wrong; the sizes were replaced by the machine output with a script, and the line by the steps tool's, before sending.
- **2026-10-08 (decision-file generator).** An abbreviated hash had a wrong ending typed from memory; it was corrected before the first build.

Three incidents in session 2026-10-08-2307 (../History/2026-10/2026-10-08-2307-follow-on-texts-and-first-contract-draft.md):
- **2026-10-08 (D-174 request).** The ending of an abbreviated hash and the count of a script's Edits were typed from memory; the hash check script and the steps tool caught them before sending.
- **2026-10-08 (D-176 request).** The ending of an abbreviated hash was typed from memory; I saw it on reading the text back, before any check ran, and corrected it.
- **2026-10-08 (D-178 request).** The request's date was typed as the next day; corrected before sending.

Three incidents in session 2026-10-09-0024 (../History/2026-10/2026-10-09-0024-ci-revision-and-task-branches.md):
- **2026-10-09 (D-180 request).** The write scan's command count was given as 60 where the machine output said 67; the decision agent found it (D-180).
- **2026-10-09 (D-180 request).** A script's Edit count was first written from memory as seven; the steps tool showed eight before sending.
- **2026-10-09 (D-184 request).** Ten transcript line numbers were first typed from memory; the steps tool showed them wrong, and each was corrected before sending.

Two incidents in session 2026-10-09-0153 (../History/2026-10/2026-10-09-0153-task-001-landed.md):
- **2026-10-09 (D-186 request).** The contract's intent-hash lines were first typed from memory as 42 to 47; `grep -n` showed 43 to 48 before sending.
- **2026-10-09 (D-187 request).** The unit-test count was first typed from memory as 34; the machine count, 32, replaced it before sending.

One incident found in session 2026-10-09-0352 (../History/2026-10/2026-10-09-0352-m2-plan-and-conformance-files.md), from session 7a8f6d22:
- **2026-10-09 (7a8f6d22 :1931).** A handback was saved by taking the last one in the agent transcript without checking which it was; it was the addendum, not the decision. It was renamed and both were saved under their own names (:1945 there).

Four incidents in session 2026-10-09-0514 (../History/2026-10/2026-10-09-0514-fixture-file-kind-and-fixture-drafts.md):
- **2026-10-09 (the D-198, D-199, D-200 and D-201 requests).** Each request's first text gave transcript line numbers typed from memory; each time the steps tool gave the right numbers and they were replaced before sending, and the D-201 text also said wrongly that they came from the tool. The fix: run the steps tool before writing a request and paste its numbers.

One incident in session 2026-10-09-0637 (../History/2026-10/2026-10-09-0637-fixtures-accepted-and-landed.md):
- **2026-10-09 (D-204, D-205).** TASK-002's AC7, a coverage criterion ("each rule of AC1 to AC4 with a passing and a failing case"), was not checked rule by rule before the first review round, neither by the worker nor by the decision agent; two AC4 rules and then one AC1 rule were found without a failing case only in review rounds 1 and 2, which cost two fix commits and two more rounds. The fix: check a coverage criterion rule by rule before the first review round.

One incident in session 2026-10-09-0856 (../History/2026-10/2026-10-09-0856-runner-contract-and-drafts.md), found by Claude at that session's start and confirmed by the decision agent (D-208):
- **2026-10-09 (D-208 (c)).** Three items that decisions D-203 C8 and D-204 (e) sent to the last History were not in it, and neither the worker nor the decision agent (D-207 (a)) matched the decisions' "the History records" items against the History before the session-end request. The fix: before the session-end request, match every such item of the session's decisions line by line to the History, the worker and the decision agent both, and carry the match as a table in the request.

Two incidents in session 2026-10-09-1056 (../History/2026-10/2026-10-09-1056-runner-accepted-and-landed.md):
- **2026-10-09 (D-211 (c)).** A contract sentence about what a CI step covers was drafted and approved twice without reading the step's list; the decision agent found it false before the contract was committed. The fix: check every statement a contract makes about a tool against the tool's own source before it is approved.
- **2026-10-09 (D-212 (a)).** After a contract amendment added a condition, the rule-to-test table was not checked again; the condition had no test, and a review round blocked on it. The fix: after any amendment of a contract, check the rule-to-test table against it rule by rule again before the first review round.

Two incidents in session 2026-10-09-1248 (../History/2026-10/2026-10-09-1248-ci-revision-3-and-governor-contract.md):
- **2026-10-09 (D-218 request).** Three short hashes were typed by hand with wrong tails; the abbreviation check found them before the request was sent, and a script replaced them with values computed from the files.
- **2026-10-09 (D-221 E1).** A drafted contract gave the governor's decision record null keys that the records checker requires; every scenario would have been NOT_RUN. The decision agent found it by reading the checker. The fix: check a contract's output forms against the checker that will read them before the contract is brought.

One incident in session 2026-10-09-1918 (../History/2026-10/2026-10-09-1918-governor-accepted-and-landed.md):
- **2026-10-09 (TB-1).** The archived task-branch executor template still carried two counts of the task it was copied from (5 manifest lines, 1 non-added path); found while preparing the push, before any run, and corrected under a decision. A copied template's every count is checked against the new task's write set.

Occurrences in session 2026-10-09-2339 (../History/2026-10/2026-10-09-2339-spec-3-approved-and-on-main.md):
- **2026-10-09 (D-243 request).** A hash ending typed by hand ("…2a52" for "…7a52"); the abbreviation check found it before sending.
- **2026-10-10 (D-244 request).** Seven transcript line numbers typed from memory; the steps tool's listing replaced them before sending.
- **2026-10-10 (D-246 request).** Two hash endings typed by hand ("…1b71", "…cf9"); the abbreviation check found them before sending.

Occurrences in session 2026-10-10-0043 (../History/2026-10/2026-10-10-0043-bootstrap-scope-and-m3-documents.md):
- **2026-10-10 (D-252 and D-255 requests).** Three hash endings typed by hand ("…4c3a"; "…e4c9", then "…c1c9"); the abbreviation check found each before sending.
- **2026-10-10 (D-258).** Two defects in the conformance files draft that the reviewer could not see, because it did not read specification 2: the contract's fields given at the top level, against specification 2 §5.1's nesting, and a placeholder list missing check 4. A form cited from another specification is to be checked against that specification's lines before review.

Occurrences in session 2026-10-10-0138 (../History/2026-10/2026-10-10-0138-conformance-files-r4-and-task-005-contract.md):
- **2026-10-10 (TASK-005's contract, D-267 and D-269).** A list of acceptance values typed from memory into AC8 named a value no source defines and left one out; neither my rule-to-contract check, which did not cover enumerated lists, nor the decision agent's reading caught it before commit C. Every enumerated list in a contract or specification is to be checked against its source line by script before it is shown.
- **2026-10-10 (D-265 request).** One hash ending typed by hand; the abbreviation check found it before sending.

Occurrences in session 2026-10-10-0235 (../History/2026-10/2026-10-10-0235-resume-check-fixtures-accepted.md):
- **2026-10-10 (D-277).** The per-brief review prompts named SP only through the common brief, which a reviewer could not find without SP's absolute path; my coverage check did not test that each prompt is self-sufficient. All five reviewers stopped without reviewing.
- **2026-10-10 (D-274).** A dry run built from TASK-004's first dry-run script, not its second, repeated D-229's known stop.
- **2026-10-10 (D-282).** A new file name held "sk-" followed by 21 name characters, which the records executor's unanchored secret pattern reads as a key; my pre-scan used the CI's anchored pattern over contents only. The executor stopped before the push.
- **2026-10-10 (D-279, D-280).** The decision agent's own record lines: one non-ASCII character, then a dropped key; check_record found the second before any commit.
- **2026-10-10 (several requests).** Typed hash endings, each caught by the abbreviation check before sending.

Occurrences in session 2026-10-10-0348 (../History/2026-10/2026-10-10-0348-runner-entry-contract-and-reader-test-split.md):
- **2026-10-10 (D-287).** My contract check for TASK-006 listed which files name the Resume Check fixture folder, but not which tests assert that list; the decision agent's reading at D-285 did not ask either. TASK-005's test forbids any other module to name the folder, and the draft runner's local run failed on it.
- **2026-10-10 (:1430).** A count to the owner was wrong: "three contracts" for two, in a status line that named the two; corrected in the next replies.
- **2026-10-10 (several requests).** Typed hash endings, each caught by the abbreviation check before sending.

Occurrences in session 2026-10-10-0451 (../History/2026-10/2026-10-10-0451-decision-files-d284-d292-and-task-010-landed.md):
- **2026-10-10 (the requests for D-295 and D-298).** Hash endings typed by hand were wrong or left as placeholders; each was caught by the abbreviation check or by reading before sending.

Occurrences in session 2026-10-10-0626 (../History/2026-10/2026-10-10-0626-decision-files-d293-d302-and-task-006-landed.md):
- **2026-10-10 (the requests D-303 and D-304).** Transcript line numbers written from memory were wrong in eight places, and the start time was given as 06:24 for 06:26; the line numbers were corrected by a steps listing before sending, the time only afterwards.
- **2026-10-10 (D-304).** A decision file's execution record said the owner had been told of the model when the telling had not yet happened; the decision agent required the line to be corrected before the write.

Occurrences in session 2026-10-10-0735 (../History/2026-10/2026-10-10-0735-decision-files-d303-d310-ci-revision-5-and-task-007-contract.md):
- **2026-10-10 (D-312).** The last session's turn-final replies never carried the decision agent's texts for the owner of D-305, D-306 and D-307: relays had been batched to the session end, and the session-end check compared only the last decision's text. Found by a script over every handback of that session while writing its decision files, and relayed late in this session (D-312). From now on the session-end check runs over every handback of the session, not only the last one.
- **2026-10-10 (D-311).** The session-start request gave the start as about 07:25; the first record's timestamp gives 07:35.

In session 2026-10-10-2044 (../History/2026-10/2026-10-10-2044-decision-files-d345-d355-task-008-landed.md):
- **2026-10-10 (decision D-358).** The decision agent chose a contract revision of TASK-008 without checking that the CI's G0 reads a contract only at the commit that adds it (its own precedent, D-287); the worker brought the workflow's lines, and D-359 withdrew the choice.
- **2026-10-10 (decision D-364).** The worker listed the tests that pin the present set file from a search, not from a run; a scratch run of the whole suite in the changed state found 73 failures in ten modules, not six tests in three (decision D-365).
- **2026-10-10 (session 2c78123d, decision D-354).** A records file name holding "sk-" followed by more than 20 such characters stopped the push at its secret scan; neither the worker nor the decision agent had checked the name against the executor's pattern.

In session 2026-10-10-2141 (../History/2026-10/2026-10-10-2141-decision-files-d356-d366-task-013-landed.md):
- **2026-10-10 (decision D-372).** The decision agent accepted a helper redirection as keeping an unnamed test's point without reading that test's digest line; all five first-round reviewers found the test vacuous in the present state (decision D-373).
- **2026-10-10 (TASK-013).** The worker's line and loosening check compared text and counts only, so an unchanged line that received different inputs passed it; the first commit message said that only the named tests were redirected.

Occurrence in session 2026-10-10-2252 (../History/2026-10/2026-10-10-2252-decision-files-d367-d376-task-014-landed.md):
- **2026-10-10.** My first build of decision file D-376 said that this session's History already recorded a correction it had not yet written, and that D-376's own file carried another decision's label; the decision agent found it before the write (D-378), and the one line was rebuilt (D-379). A record that can never be edited must state only what is already true.

Two in session 2026-10-11-0013 (../History/2026-10/2026-10-11-0013-decision-files-d377-d387-recovery-and-the-pin.md), caught by the decision agent before any write:
- **2026-10-11 (D-395).** An acceptance text said the base run gave "every Verification and Resume Check scenario PASS", while RISK-01 and ADV-02 were NOT_RUN.
- **2026-10-11 (D-396).** A workflow comment and a commit message said that changing any pin was the decision agent's, wider than A66 gives (emptying the governor pin, set on the owner's yes A65, stays the owner's).

Occurrences in session 2026-10-11-2233 (../History/2026-10/2026-10-11-2233-stale-evidence-computation-accepted-and-on-main.md):
- **2026-10-11 (D-550, D-551).** The review briefs stated "Ran 683 tests" after the fix had made it 684; found before launch by checking the common text against its input file, corrected and rebuilt. My own naming check for TASK-023's tests required one qualified criterion per docstring, while TASK-022's listing counts only qualified ones; a reviewer's question led me to run the listing itself, which found a criterion named by no test. A check written for a rule must use the rule's own implementation where one exists.

Occurrences in session 2026-10-14-2219 (../History/2026-10/2026-10-14-2219-the-reconciliation-caller-accepted-and-on-main.md):
- **2026-10-14 (D-676, D-677).** Four transcript line numbers written in requests to the decision agent without a grep: :175 for :195, and :595, :354 and :621 for :466, :367 and :642; each corrected by a grep before the decision used it (decisions D-676 and D-677).
- **2026-10-14 (:857 to :861).** The five reviewer prompts were pasted from the roles file, so each carried the role label "R<n>|" (3 characters) that the built briefs do not; found by prompts_vs_briefs after the launch; the reviews kept and the difference recorded, and from then on a prompt is pasted only from its built brief and every launch shows "exact True" (decision D-679).

Occurrences in session 2026-10-14-2320 (../History/2026-10/2026-10-14-2320-the-execution-path-accepted-and-on-main.md):
- **2026-10-14 to 2026-10-15 (D-687, D-690, D-691).** Four transcript line numbers written in requests to the decision agent without a grep: :599 for :607 (D-687), :911-:912 for :928 and :1113 for :1109 (D-690), :1203 for :1207 (D-691), and the clone's line left unnamed (D-690, then :974); each corrected by a grep in a short message before the decision used it.

Occurrences in session 2026-10-15-0028 (../History/2026-10/2026-10-15-0028-the-policy-list-and-scope-drift-accepted-and-on-main.md):
- **2026-10-15 (D-698, D-700).** Two transcript line numbers written in requests to the decision agent without a grep: ":445" for :403 (D-698) and ":778" for :779 (D-700); each corrected by a short message before the decision used it.
- **2026-10-15 (D-704).** Commit C's first message said "No governor call", against the contract's AC3, AC4 and AC9 (the module calls governor.matches); the decision agent caught it before the push, and the message was corrected with a second executor naming the corrected file.

Occurrences in session 2026-10-15-0229 (../History/2026-10/2026-10-15-0229-the-scope-drift-caller-accepted-and-on-main.md):
- **2026-10-15 (D-716).** The first push request showed an executor diff made from an earlier build (manifest b47748b0...) while the dry run had bound a later build (eb5cfb8c...); the decision agent asked for the account, and the final executor and manifest were bound and shown before the push.
- **2026-10-15 (D-716 addendum).** A new naming test read its own test file, against AC14 (the tests open only the package's own sources); found while building the review briefs and fixed before the push.

Occurrences in session 2026-10-15-0422 (../History/2026-10/2026-10-15-0422-the-scope-drift-callers-hardening-accepted-and-on-main.md):
- **2026-10-15 (D-725).** A request named the gated run as ":427" before the number was checked; by grep it was :431 (the other record holding the command text was the request itself, :410); corrected before the decision.
- **2026-10-15 (D-729).** The gate check's output "owner records (plain-text search): 3" was read as a count, so a request proposed that gated commands expect "4" after the owner's second message; the tool prints the records' line numbers (its line 62), so the exact form is "3 759". Found while building the first push and corrected before any run; the first build was never run.
- **2026-10-15 (D-731).** A scratch clone was made from another scratch clone that lacked the task head, so its checkout failed; cloned again from the repository. No effect.
- **2026-10-15 (found at this session's start; D-722's confirmations, D-723 C2, D-724).** In session 9a3d9254: the executor diff shown at D-722 was stale (a second occurrence after D-716's); the memory texts were shown at 9a3d :1881 before the confirmation that the order named (accepted); the line number ":1882" was written unchecked; and the owner text of D-722's first confirmation is in no turn-final reply verbatim: the session-end relay check (D-312) covered handbacks, not confirmations. The relay check now runs over every handback and confirmation (D-724 C2).

Occurrences in session 2026-10-15-0531 (../History/2026-10/2026-10-15-0531-the-autonomy-levels-feature-accepted-and-on-main.md):
- **2026-10-15 (D-737).** The decision-file builder quoted the first-push request of 043a without its first word "no", so the quote in D-726's file said the opposite of its source; the decision agent caught it before the write, and the builder now asserts that a quoted fragment begins at the clause start of its source.
- **2026-10-15 (D-738).** A request named the gated run as ":437" before the number was checked; by grep it was :439; corrected inline before the decision (a repeat of 043a's ":427").
- **2026-10-15 (D-742).** The first-push request named four lines (:704, :713, :759, :890) from memory; checked against the steps listing and corrected before it was sent. The gh failure of :119 was named ":120", its result record, in D-736 and D-737.

Occurrences in session 2026-10-15-0659 (../History/2026-10/2026-10-15-0659-m4-exited-specification-5-and-the-benchmark-workflow-contract.md):
- **2026-10-15 (D-753, D-757).** Two requests named line numbers before they were checked (:561 for :545 and :588 for :591 in D-753's; :1012 for :960 and :1083 for :1085 in D-757's); each corrected inline before the decision.

Occurrences in session 2026-10-15-0830 (../History/2026-10/2026-10-15-0830-the-benchmark-workflow-accepted-and-on-main.md):
- **2026-10-15 (D-772, D-773, D-777).** Five line-number corrections: :283 for :284 and ":330 and :338" for :338 and :342 (D-772); :412 for :427 (D-773); a placeholder ":?" and :834 misplaced (D-777); :1000 for :1014 (the D-777 conflict message); each corrected inline before the decision. From D-777 C4 a script (tools/linecheck.py) lists every cited line before a request is sent.

Occurrences in session 2026-10-17-1820 (../History/2026-10/2026-10-17-1820-the-t0-adapter-accepted-and-the-hook-fix-replayed.md):
- **2026-10-17 (D-1191 to D-1193).** Four times a script was run before it was written (exit 127 or 2, no effect), and review_models4.py was once called without its arguments; the fix: the Write of a script and its run in the same message, the Write first.

Occurrences in session ce14b08a, after the final reply of D-5292 (2026-11-06; ../History/2026-11/2026-11-06-2304-m8-stage-8-the-deferral-controls-and-plan-revision-9-ce14b08a.md; the evidence lines are decision-file lines and checkpoint lines named in each item; the worker's own claim until checked):
- **D-5288 (decision file lines 77 and 108; checkpoint line 1674, cp494).** The request said that the checkpoint entry cp494 existed when its first append had been refused by the call-form guard (the entry held the word for the interpreter), and its DENIALS part did not name the refusal; the entry was written later in a form without the word. A precondition stated without being checked against the file. The decision agent found it and accepted the rewritten entry under DM A71.
- **The owner's question about DEF-0059 (checkpoint cp512; DEF-0059:29, decision D-5265).** I told the owner that I had not checked whether the triage handled DEF-0059; the triage had read it and recorded that its Resume-when event occurred (adapter.py:156). I should have grepped the Log before answering; found when the read-only list t144/def_resume_event_list.md was made.

Occurrences in sessions ce14b08a (part 3) and d01f63a5 (2026-11-07; the worker's own claim until checked):
- **D-5300 (checkpoint a0a0bdef line 1715; D-5300 file line 51).** The memory section and the next prompt of the first final reply said that the first real run needs the owner's launch; under DM A73 (revision 14) launching real tools is the decision agent's to decide, so the statement was wrong; corrected in the second memory section.
- **D-5373 (checkpoint line 1867, cp687).** The request for D-5373 misstated D-5372 C4 (it said R16 first; C4 said the writer batch first) and said there was no new departure; D-5373 amended C4 and the misstatement was named a departure.
- 2026-11-20 (session dc7cf6ca, D-6737, D-6739, D-6740; the worker's own claim until checked): three items where a request, a draft or an expected figure was brought before it was checked against the source. (1) The request to release the drafting of the TASK-148 contract v3 named a base that left out D-6633, the MODIFY on the same contract whose M1 to M16 were still owed; the decision agent caught it and noted that its own D-6736 C4 had the same gap (D-6737: drift caught). (2) The v3 draft kept a restore after a refused submission, against D-6608 Q4 and D-6609 C3 (b); D-6739 ruled it out and named a phrase of its own D-6633 M12 as the source. (3) The worker's expected number of forbidden-list entries was 63; the decision agent counted 67 and held the script to print 67 (D-6740). The practice that worked: the decision agent read every cited decision itself; the worker takes every count from a script and every expected CI line from the workflow text.
- **2026-12-02 (session bd47a24b; TASK-188, D-8160, D-8165; mine).** A contract draft was shown for a decision with a line over 120 characters, which the draft check then refused; and two trials of the change measured no line length, so two added test lines of 121 characters first stopped the candidate run. The 120-character rule of the criteria had not been checked on either before they were shown.
- **2026-12-02 (session bd47a24b; TASK-189, D-8192, D-8194, D-8200; mine).** Texts were shown or run before the 120-character rule was checked on them: lines of the contract v2 wording that the draft check refused, and two docstring lines of the new tests that an awk check found before the trial. The rule had not been checked on them before they were shown.
- 2026-12-02 (../History/2026-12/2026-12-02-1400-m8-stage-8-task-190-genesis-v5-and-the-governor-landed-def-0132-step-2-done-bd47a24b.md, session bd47a24b; TASK-190, D-8240; mine): a record-number pattern in the push script did not accept 8239 (D-8240 :25). The script refused before any git command ran; a corrected copy was made and its patterns were tested against numbers that must be accepted and refused.
- 2026-12-03 (../History/2026-12/2026-12-03-0600-m8-stage-8-task-193-the-derived-channel-check-landed-def-0051-task-1-done-bd47a24b.md, session bd47a24b; the contract push of TASK-193, D-8345 and D-8346; mine): the after-assertion of the first route script compared the output of `git ls-remote` with the expected lines in the order in which I had asked for the refs; ls-remote lists refs by refname in byte order (contract/TASK-193 sorts before main), so the assertion failed after a push that had been correct; the repair was an ordering of the expected lines by refname (exp2 in records_route_ctr2.sh) in every later route and landing script. Check an after-state assertion against the order the tool really prints, with a case that holds the edge, before the push.
- 2026-12-03 (session 3f15befe; TASK-197; D-8484, D-8492, D-8493; mine and the decision agent's): the route to a version 2 of the TASK-197 contract, and the first shape maker for it, assumed that the CI's G0 reads a contract version that modifies the file. G0 reads only the commit that adds the file (the mechanism that L-0019 names; D-359, D-4037). The local run printed version 1's G0 lines, the shape maker refused, and nothing had been pushed.

## Why it happens
- The same model writes, chooses the evidence and reviews.
- Counts are typed from memory instead of computed.
- Speed: checks run after the action instead of before it.

## Prevention and detection
- Generate approval documents from the source data, never by hand (done since :2594).
- Compute counts by script from the final artifact.
- Run a preflight before acting: list the files, fetch and compare refs, and re-read the full target text.
- Report the defect count of each review round, and any gap in what reviewers could see (rule 6).
- Write a request only after the steps tool has run; paste every transcript line number from its output, never from memory (decision D-165 C4).
- Put machine output into a request by a script that copies the bytes (`paste_block.py`), never by retyping it.
- Write no abbreviated hash by hand: take it from a script's output (the decision-file generator's `ab` function), or paste the whole value from machine output.
- 2026-12-02 (../History/2026-12/2026-12-02-1700-m8-stage-8-task-191-conformance-files-revision-13-and-the-autonomy-docstring-landed-bd47a24b.md, session bd47a24b; TASK-191 records, D-8283 F1, F2 and F3; mine): three slips in a request that I described and did not recount: my description of the records commit script left out seven of its differences from the model, among them the removed message scan (F1); "16 changed lines" where the diff has 11 (F2); and a records shape whose header said "made by machine" for lines that I had typed (F3). The decision agent found each before any act.
- 2026-12-02 (../History/2026-12/2026-12-02-2300-m8-stage-8-the-p-cred-documents-update-master-plan-revision-15-and-dm-a88-landed-bd47a24b.md, session bd47a24b; the TASK-192 records landing, D-8298 and D-8299, and the P-CRED documents update, D-8302, D-8303 and D-8307; mine): three slips that I did not check before showing: I kept the `checks` mode after the branch push in a route script that I copied, although its case clause needs the remote state before that push, so the script refused the first step of the landing chain at D-8298 and the chain ended (D-8299 dropped it); I labelled the hash of the commit message in a request with the hash of the raw-diff file (D-8302), which I disclosed after the real run and D-8303 accepted, the script having bound the real message hash; and my regenerated DM text lost two spaces that the approved replacement texts did not remove, so the approval lapsed, which the decision agent found before the real run (D-8307).
- 2026-12-03 (../History/2026-12/2026-12-03-0400-m8-stage-8-specification-2-revision-15-landed-the-owner-s-l2-answers-a89-a90-landed-bd47a24b.md, session bd47a24b; the A89 and A90 records chain, D-8332 and D-8333; mine): a slip that I did not check before showing: the changed-line check of the records commit script counted removed lines with the pattern `grep -c '^-[^-]'`, which skips a removed line that is a markdown bullet (it shows in a diff as `-- `); I had copied the pattern from the script of the previous chain, whose data never held such a line, so the check was never exercised on that edge; the first dry run refused itself (+10 -7 instead of +10 -8) and the chain stopped; the counts are right with `git diff --numstat`. From now on a request that pins a count check names its counting method (numstat) and the check is tried against a case that holds the edge, a removed line that begins with "-" (D-8333 C6).
- 2026-12-04 (../History/2026-12/2026-12-04-1115-m8-stage-8-task-204-the-command-decision-record-landed-3f15befe.md, session 3f15befe; D-8630; mine): I built the TASK-204 version 2 chain and its shape maker as if the CI's G0 read the modifying version, which D-8493 had already shown for TASK-197 (G0 reads only the commit that adds the contract file); the shape maker refused and the chain stopped; before a chain over a contract version above 1, write down the G0 lines of version 1 first.
- 2026-12-04 (../History/2026-12/2026-12-04-1115-m8-stage-8-task-204-the-command-decision-record-landed-3f15befe.md, session 3f15befe; D-8634; mine): I ran the checks mode of a route script after the branch push, where it must refuse (the same slip as at D-8299); read a route's preconditions before choosing the mode.
- 2026-12-04 (../History/2026-12/2026-12-04-1530-m8-stage-8-task-205-commit-model-facts-landed-3f15befe.md, session 3f15befe; D-8665, D-8669; mine): I told a decision that the capture step catches a raising str subclass before the capture, from memory of the code; for the != case it captures first; a reviewer found it. Read the lines before stating what a path does.
- 2026-12-04 (session 3f15befe, D-8693, D-8701, D-8704, D-8702): contract text of mine was false (the RISK clause of TASK-206 version 1) and two expected results of mine were wrong (a new-branch push checks only the last commit's paths; a rule step that the CI skips on that push was forced to run). Read the workflow lines that make an output before writing it as expected.
- 2026-12-08 (session 3f15befe; D-9540; mine): the sentence "no test that the CI runs reads real git tree output" of DEF-0166 was copied into two contracts (TASK-249, TASK-250) and into requests without a search of the tests; one integration test does read real git output, for regular files and folders. A reviewer found it. A limit copied from an older record is checked against the repository before it is stated again.
