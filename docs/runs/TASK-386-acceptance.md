# TASK-386: acceptance (session 4f6b121c-74b3-41a8-80fd-c8ae352bd627; recorded 2026-12-31)

Decided by: decision agent (A41, A51), D-12076. Not the owner's acceptance. Effect: advisory. Bound to the commit a7ca297ea89bf97943affb30559c643b9233765a on the branch task/TASK-386 (one commit on main fa0d04279b9eebce8646a8a3464f353f277ed504) and to the contract docs/tasks/TASK-386.yaml (base_commit a117b48bc0e57417c016a34ce6cd31bb2b92be94). Risk high; owner_kept_act false. No person reviewed this change. The writer, the decision agent and the reviewer R2 are the same model (claude-opus-5-6); only the reviewer R1 is another one (claude-haiku-5-5), of the same maker.

## What the task did
- At each start of a session AIEOS walks the whole Git history of the project. Until now it started Git once for each commit; by a script on this repository that took about a minute.
- **One read before the walk.** gitread.py takes one more fixed form, "rev-list --header" with a limit and a full id, and parse_listed gives the bytes of a commit from it only when they hash to the commit's own id. The walk of startup.py takes a commit from there and reads each other one alone, as before. The walk still decides, from the parents that each commit names, which commits belong. When the one read fails, all are read alone.
- **The replay in three parts.** Every real decision record is replayed by one of three test modules in place of two; the second one says at which time a fourth is made.
- **The words of a re-adoption.** A finding after its append says that the re-adoption did not set the watermark, or that it may be set, and no longer that it is unchanged. Limits (9) and (11) of startup.py were rewritten.
- No check, gate, class or bound is loosened. The change touches the evaluator (GOV-003, INV-011): no automatic acceptance.

## Where the contract is wrong or says too little
The contract is not edited; this section stands in its place.
1. **Its line BASE TESTS expects eight tests of the base to fail; six do.** test_the_parts_together_are_every_record of the first and of the second replay module passes: the workflow's step takes tests/ away wholly and lays the base's tests in its place, so the third module is not there. The line expected too much and hid nothing: no test outside it failed (D-12073 (4)).
2. **KNOWN LIMITS (9) names only "another append". The re-adoption's own append can move the watermark too** (R2-F1). The writer sets the watermark with an append when the old one covers the log and every task.submitted line past it has its row. Read, not run: another process writes a missing row between the look of the re-adoption and its append; or two re-adoptions run at once, and the second one reads the old watermark after the append of the first. When the log then changes before the second read, or that read raises, the finding says that the re-adoption did not set the watermark, though its append did. The answer is a refusal each time, and the text tells less than was done.
3. **"The record stands" can be untrue** when the second read fails because the log was put back, for example by Git (R2-F2). The finding said so before this task; the sentence of limit (11) is new.
4. When a commit taken from the one read is out of form, the finding of the start begins "git: cat-file -p" with its id, though that command did not run. The bytes are proved by the id, so what it says of the commit is right, and it is the text that a start gave before.
5. The proof by the id is as strong as the id: for the ids of 40 letters that is SHA-1, on which Git's own ids rest.
6. Two things were tried in scratch with the real Git and stand in no test of the repository: commits that Git prints otherwise than it stores them, and a history with merges. This repository holds no merge. The made-up one had 22 commits, 5 merges and up to 3 parents: one start of Git, no commit read alone, the walk equal to that with the one read made to fail, the same commits as Git names, and parents before children.
7. The docstring of _walk in startup.py still says "read once"; a commit that is not proved is read twice.

## The criteria
Every run below was made at the evaluated commit.
- AC1: met. test_every_other_form_is_refused_before_any_process, test_the_bytes_of_each_commit_are_given_under_its_id, test_a_record_that_is_not_proved_by_its_id_is_left_out.
- AC2: met. test_the_one_read_gives_the_commits_and_the_walk_decides, test_given_head_skips_rev_parse, test_line_of_history, test_the_walk_over_this_repository, test_parents_before_children_and_each_commit_once.
- AC3: met. test_the_entry_replays_this_part_of_the_records, test_the_parts_are_counted_and_share_one_text, test_the_parts_hold_the_two_named_records. That the docstring of the second module names the figure was read, not tested.
- AC4: met as written; its purpose is reached in part. The findings say the words that it asks for, and results and reasons are the same: test_readopt_says_whether_the_record_stands, test_readopt_refuses_a_line_written_between_its_append_and_its_read. Points 2 and 3 above are the cases in which those words are not true; so point (1) of the entry of 2026-12-28 on DEF-0265 is done in part only.
- AC5: met. Bytes under Evidence. Added lines with CR, tab or a character outside ASCII: 0 of 366. Token or address: 0 hits in the push check. Each of the 19 planted faults fails a test. Suite, rules, bandit, pyflakes and the local G0: green, with the workflow unchanged. The walk on this repository, 1912 commits: 0.16 and 0.07 seconds with one start of Git and none read alone; with that read made to fail 47.05 seconds, and the result was equal.
- AC6: met for the branch. OPS-002 paths: 0 of 9 changed paths are owner-kept; GOV-003 evaluator change: yes (9 of 9 changed paths). The base tests fail in 6 tests, all named in the contract. Main's CI: under "The landing".
- AC7: met as to the briefs and the pair; the reviewer of the other model did not read whole all that its brief asked it to (below). The reviews and the limits stand below. The brief gave the whole diff, asked for both module docstrings to be read whole against the code, and asked the five questions by name.

## Reviews
Of the evaluated commit: (R1) other_model_review, agent-a773ec45911357b2b, claude-haiku-5-5: by its own classes no B, 2 U, 4 W. (R2) decision_agent_review, agent-a7e7d05c5226df59a, claude-opus-5-6: no B, 3 U, 11 W. Each names the commit on its first line. None ran code.
- Can bytes that are not a commit's own enter through the one read? Can a commit be left out, or one that HEAD does not reach be taken? Does a text say more than the proof gives? Can a record be replayed by no part? Both: no, four times; R2 adds "short of a collision of the hash" to the first and "short of a deliberate edit" to the last.
- Is a sentence of the re-adoption or of limits (9) and (11) untrue in some order of events? Both: yes, for different sentences; see the findings.
- Both answer no to the four on ending the process, printing result lines, replacing the runner and writing files that a later step reads.
**Not checked by any reviewer:** a run of any kind, times, hashes, CI, what the real Git prints for odd commits.
**What R1 read and did not read,** by a script over the reviewers' own transcripts. It read the contract and the diff whole; gitread.py :1 to :102, :124 to :163 and :230 to :269; startup.py :1 to :135, :186 to :275 and :296 to :413. So it saw form_error, _is_commit and parse_listed only as far as the diff and its searches show them, and did not read the bodies of parse_commit and recover whole, nor the three test modules that the brief names whole. It says most of this itself. R2 read both modules and those test modules whole.
**A start of R2 without an answer:** agent-a273c6e8cf94ed80d was started first and ended "NOT EVALUATED". The text guard of this machine refused its reads of the code four times, since the main session had put a sentence beside a call of its own. It does not count; the second start had the same text (D-12074).

## Every finding and its place
The class in brackets is the reviewer's own; "ruled" is the decision agent's where it differs (D-12075).
R1:
- 1 (U): the docstring of test_startup_repo.py says that gitread.run gives every commit; it gives bytes, and the walk decides. DEF-0265.
- 2 (U; ruled not true): limit (9), that the re-adoption then refuses. Its append carries the hash of the log that it read, and the writer refuses any other log. R2 found the same.
- 3 (W): "when that one read fails all are" is short (L-A). 4 (W): a sentence on the lines of the log in the first replay module is vague (L-A).
- 5 (W): the line on the module name fails no test of the repository when it is taken out; a planted fault showed it (L-B). 6 (W): the test of the two named records asks for one of all the parts and no longer for the first; AC3 asks for that (L-B).
R2:
- F1 (U), F2 (U): points 2 and 3 above. F3 (U): point 7 above. All three: DEF-0265.
- W1 (W): test_startup_repo.py now looks for a commit with no parent in the answer of the one read and not in what the walk took. W2 (W): no test gives the one read a history with a merge. W3 (W): none gives it a commit that is proved and then out of form. All three: DEF-0237.
- W4 (W): point 4 above; DEF-0265. W10 (W): point 5 above.
- W7 (W): cutting four characters without the look at the four spaces fails no unit test (L-B). Its answer (h) adds that test_the_three_modules_name_their_criteria now takes the criteria of TASK-386 too, which the contract does not name (ruled W): the test has to know the task whose tests were added.
- W5, W6, W8, W9, W11 (W): words (L-A).

## Accepted limits (each "Blocks v0.1: no")
- L-A: words. "When that one read fails all are" means that all commits are then read alone; "{} when that read fails in any way" does not hold for a lack of memory inside the parser, which refuses the start; "the parsers check form" is said of parse_listed too, which checks a hash and the form of an id; "the watermark is then that of the log it read" holds until the next append; the title of the commit says "one start of Git" and leaves out the commits read alone; the first replay module says of the other parts' records that their lines are read by the checks of the log. No: each is true as far as it goes, or errs on the strict side. Not inside: a further commit with all runs and two reviews for words.
- L-B: tests. The look at the four spaces and the line on the module name can be taken out without a red test in the repository; the test of the two named records asks for one of all the parts. No: the proof by the id stands behind the first, a planted fault was tried on the second, and the third is what AC3 asks for. Not inside: a gap in the tests alone causes no new commit.
Count of accepted limits of this task: 2. The contract's KNOWN LIMITS (1) to (10) stand beside them, with the corrections above.

## Slips and stops of this task
- 7 messages in which a script, a write or a plan display shared its place with another call, and 4 with a sentence beside a call, by the counting scripts, from the request for its contract to the one for this acceptance. One of the sentences made the guard refuse the reads of the first R2, so that a review had to be started again (D-12074). While the second R2 read, two messages held more than one call, against that decision; nothing was refused.
- The main session once told the decision agent that a review had ended while it was still running (D-12074).
- The first request for the contract came back for changes (D-12070). One command of the main session was refused by the command guard before it ran (D-12073). None of this changed anything outside the scratch folder.

## The times of the long modules
Seconds in the suite at the evaluated commit, each of at most 110: the replay 30.328, 18.735 and 14.146; tests/integration/test_startup_repo.py 17.685; tests/unit/test_writer.py 94.754; tests/integration/test_decision_replay_historical_record.py 90.328. The last two are not touched by this task and come near the cap (DEF-0277, which also names where most of the time of the first of them goes).

## The base test failures
GOV-003 base tests: 5702 run, 6 failed, tests from a117b48bc0e57417c016a34ce6cd31bb2b92be94, src from a7ca297ea89bf97943affb30559c643b9233765a. The tests, each with its number of lines:
- test_gitread: test_imports_and_calls 1
- test_startup: test_given_head_skips_rev_parse 1, test_line_of_history 1, test_no_process_file_clock_environment_or_store_change 1
- test_startup_properties: test_parents_before_children_and_each_commit_once 1
- test_startup_repo: test_the_walk_over_this_repository 1

## Size
Outside tests 2 files, 83 and 24 lines added and removed; tests 7 files, 283 and 49: as the contract says. The limits of 8 files and 500 lines hold.

## Evidence
src/aieos_bootstrap/gitread.py: SHA-256 dadb53e47337c4cac971940d07228cd0eea11e4781d0b223d1a9eb975302f674, 20595 bytes, 350 lines, numstat 41 4
src/aieos_bootstrap/startup.py: SHA-256 e37325eb98d25215b7243f4fbf0ffe1b3fed0cc5175ff8de644e4c3d16d83a00, 34003 bytes, 567 lines, numstat 42 20
tests/integration/test_decision_replay_real_record.py: SHA-256 5380269e7681d02c0866c7daff357b253b4962ddf786aaad0454801a6268a2bf, 11913 bytes, 196 lines, numstat 20 16
tests/integration/test_decision_replay_real_record_2.py: SHA-256 ebb42d07c6ad6ca47ffee9f92f4e803dfb2cbd6ba474c13d7d16d2a72544e1e5, 7192 bytes, 135 lines, numstat 14 12
tests/integration/test_decision_replay_real_record_3.py: SHA-256 9bbf6026c6b0d9324634ce95924784c78a91e00ff4800490ede4b60da67f5093, 6424 bytes, 127 lines, numstat 127 0
tests/integration/test_startup_repo.py: SHA-256 8406c8081cb2e8b5d9f7ca1a1e50c455447bb5fd1175a45980f45557c17b5be5, 4383 bytes, 93 lines, numstat 8 3
tests/property/test_startup_properties.py: SHA-256 faf37e0b441aa31d7c4aec4c5fb7a13942a2b6d4ff1ae2ce2f804611b000b2e8, 5510 bytes, 141 lines, numstat 2 0
tests/unit/test_gitread.py: SHA-256 3ce179a2d521627ccfd590b4fe0a4d6fea4df4fd38a204e104cc508946380320, 45087 bytes, 735 lines, numstat 55 8
tests/unit/test_startup.py: SHA-256 1df264bd84becb7a2fcef36430452258170271f8a25e0c7b514c3bdad874093d, 72070 bytes, 1367 lines, numstat 57 10
Commit scan (the push check): 366 added lines, 0 hits.
Rule and lint runs on the commit: deterministic_rule: files 388, changed paths 9, findings 0; OPS-003: files 388, findings 0; bandit and pyflakes: no issue; local G0: G0 scope: task TASK-386, commits 1, paths 9, failures 0.
Suite, one module per run, in a clone of the commit:
clone p359/taken/r1/w HEAD a7ca297ea89bf97943affb30559c643b9233765a
GROUP unit: modules 152, tests 5097, modules not exit 0: 0
GROUP integration: modules 58, tests 352, modules not exit 0: 0
GROUP property: modules 54, tests 258, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52872448754 and aieos-native run 52872448890, success; the read by script ended "mismatches: 0" (85 of 85), against a table written before the push. G0 detect: task TASK-386 contract commit fa0d04279b9eebce8646a8a3464f353f277ed504 base a117b48bc0e57417c016a34ce6cd31bb2b92be94; G0 scope: task TASK-386, commits 1, paths 9, failures 0; GOV-003 evaluator change: yes (9 of 9 changed paths); GOV-003 evaluator lists: 2 found, equal, 45 entries; OPS-002 paths: 0 of 9 changed paths are owner-kept; INV-001 verdict: pass; INV-002 verdict: pass; INV-004 verdict: pass; deterministic_rule: files 388, changed paths 9, findings 0; OPS-003: files 388, findings 0; replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3; tests run and skipped: unit_test 5097 run, 1 skipped; integration_test 352 run, 0 skipped; property_test 258 run, 0 skipped.

## Open items
- DEF-0276: taken, done with the landing: a third part, and the figure for a fourth.
- DEF-0137: its point of the entry on TASK-381 is taken and done. Still open for the rest.
- DEF-0233: taken in part: the walk starts Git once. Still open: the bound of 10000 commits and the note at LAUNCH_LEASE.
- DEF-0265: taken in part: the citation in tests/unit/test_startup.py is done; the findings of the re-adoption are done in part; new sentences are added. Still open.
- DEF-0105: its point on refs/replace was due and is not taken, by D-12070 (2). New date: the next task that changes gitread.py or base_files.py, at the latest before the first program (step 10 of the order). Still open.
- DEF-0030: not taken; its citation of startup.py is brought up to date by the records.
- Every other item the contract lists (DEF-0087, DEF-0101, DEF-0213): not taken, for the reason given there; nothing changed. All still open.
- Not in the contract's list: DEF-0237 gets three points on tests; DEF-0245 one line on the guard; DEF-0277 is new, on the two modules named under "The times of the long modules".

## Running totals
Items opened 1 (DEF-0277) and closed 1 (DEF-0276), both with the records of this task; dropped 0. Open items before the records 74, 0 of them blocking v0.1, and 74 with them. Accepted limits of this task 2. TASK-386 is the fifth accepted task of batch 38; the count of the batch is added at the end of this page with the records.

## The landing
By D-12077: one push of the one commit to main, from fa0d04279b9eebce8646a8a3464f353f277ed504 to a7ca297ea89bf97943affb30559c643b9233765a, a fast-forward, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52875549100 and aieos-native run 52875549092, completed, success; the read by script ended "mismatches: 0" (90 of 90 checks, against a table written before the push): "GOV-003 evaluator change: yes (9 of 9 changed paths)", "GOV-003 evaluator lists: 2 found, equal, 45 entries", "OPS-002 paths: 0 of 9 changed paths are owner-kept", "replay: event logs 1, decision records: 39, replayed and passed: 36, failed: 0, not replayed (violation path): 3", no change under .github/, rules over 388 files with 0 findings. The 27 named steps ran in the order of the workflow, none without success, start times never backwards. The base-tests step says "no task" on a push to main. Tests run and skipped: unit_test 5097 run, 1 skipped; integration_test 352 run, 0 skipped; property_test 258 run, 0 skipped; 8 of this task's tests, and the seven tests that replay records, were looked for by name and are among them. So main's part of AC6 is met.
**What holds from the landing on.** Every start of a session makes the one read before its walk, in this project and in any other, since the walk is given the repository. A commit that is not proved by its id is read alone. No launch follows.
Slips after the acceptance: one message in which writes of scratch files for the next task shared their place with a reading call.
With the records of this task: open items 74 (before 74); items that block v0.1: 0 (before 0).

## The count of batch 38 (master plan section 6 point (6) (c) with revision 24)
Batch 38 is TASK-382 to TASK-386. The script is C:/Users/Admin/AIEOS-REG0-lite/records-route/count_batches_2.py: the kept count_batches.py with the right end of batch 36, beside it; the old one stays as it is (D-12076 (6)). The end is the commit that holds this page, so the count was made in a scratch clone on a commit with the same item files; only the end id in the print is that clone's:

```
batch 38 (ended): tasks TASK-382 TASK-383 TASK-384 TASK-385 TASK-386
  start 655ba6f3dc02 end 2f1292dc39a4
  count at start 74; count at end 107 (open 74 + entries 33 + dropped 0); rise 33; rise without entries 0
    new: DEF-0276-one (done)
    new: DEF-0277-two (open)
    no longer open: DEF-0270-the (done)
    entry: DEF-0030-eve: - 2026-12-31 (session 4f6b121c; TASK-385, docs/runs/TASK-385-acceptance.md; decided by: decision age
    entry: DEF-0030-eve: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0105-the: - 2026-12-30 (session 4f6b121c; TASK-383, docs/runs/TASK-383-acceptance.md; decided by: decision age
    entry: DEF-0105-the: - 2026-12-31 (session 4f6b121c; TASK-385; decided by: decision agent (A41, A51), D-12052 and D-12059
    entry: DEF-0105-the: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12070 (2) and D-12071): the
    entry: DEF-0131-the: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12049 (3), D-12067, D-12069
    entry: DEF-0137-the: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0233-the: - 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision age
    entry: DEF-0233-the: - 2026-12-31 (session 4f6b121c; TASK-385, docs/runs/TASK-385-acceptance.md; decided by: decision age
    entry: DEF-0233-the: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12067 (3) and (5) and D-120
    entry: DEF-0233-the: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0237-tes: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0245-the: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0254-a-f: - 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12036): a new finding, made
    entry: DEF-0254-a-f: - 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision age
    entry: DEF-0254-a-f: - 2026-12-31 (session 4f6b121c; TASK-385, docs/runs/TASK-385-acceptance.md; decided by: decision age
    entry: DEF-0256-fou: - 2026-12-31 (session 4f6b121c; TASK-385; decided by: decision agent (A41, A51), D-12052 and D-12059
    entry: DEF-0265-fiv: - 2026-12-30 (session 4f6b121c; TASK-383, docs/runs/TASK-383-acceptance.md; decided by: decision age
    entry: DEF-0265-fiv: - 2026-12-31 (session 4f6b121c; TASK-386, docs/runs/TASK-386-acceptance.md; decided by: decision age
    entry: DEF-0270-the: - 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12034): the question is ans
    entry: DEF-0270-the: - 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-30 (session 4f6b121c; TASK-383, docs/runs/TASK-383-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12029 (5) and D-12030 (5)):
    entry: DEF-0271-aie: - 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12034): the floor under a p
    entry: DEF-0271-aie: - 2026-12-30 (session 4f6b121c; decided by: decision agent (A41, A51), D-12036): one more stop on th
    entry: DEF-0271-aie: - 2026-12-30 (session 4f6b121c; TASK-384, docs/runs/TASK-384-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12047 (6) and D-12051): two
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; TASK-385, docs/runs/TASK-385-acceptance.md; decided by: decision age
    entry: DEF-0271-aie: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12061 (5) and D-12063): wit
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; TASK-382, docs/runs/TASK-382-acceptance.md; decided by: decision age
    entry: DEF-0273-a-l: - 2026-12-30 (session 4f6b121c; the trial of the bar, docs/runs/trial-of-the-bar-result.md; decided 
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12049 (3) and D-12051): dat
    entry: DEF-0273-a-l: - 2026-12-31 (session 4f6b121c; decided by: decision agent (A41, A51), D-12066, D-12067 and D-12071)
DONE count
```

By revision 24 an entry counts only if it records a new finding, and in doubt it counts. Of the 33 entries 16 count, as ruled (D-12076 (6)): DEF-0233 two (TASK-384, TASK-385); DEF-0237 one (this task); DEF-0254 three (D-12036, TASK-384, TASK-385); DEF-0265 one (this task); DEF-0271 seven (TASK-383, D-12029, D-12036, TASK-384, D-12047, TASK-385, D-12061); DEF-0273 two (TASK-382, the trial of the bar). The other 17 close an item, move a date, give a status or report progress.
So the rise is 16 (74 open at the start; 74 open plus 16 entries at the end; dropped 0). The rise that the script prints counts all entries. The accepted limits of the five tasks are left out (revision 14). DEF-0276 and DEF-0277 were opened in the batch, DEF-0270 and DEF-0276 closed as done in it. DEF-0270 was open at the end of batch 37, so by revision 22 its closing pays one closing owed; DEF-0276 pays none. Owed in all: 185 less 1 plus 16 is 200, against 74 open. Because more is owed than items are open, no clean-up task has to come first (revision 24); the order of the work is that of docs/plan/v0.2-plan.md.
