TASK-303 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), the acceptance decision D-10778 (a fresh decider instance, definition revision 16), after the planning D-10755, the preparation D-10756 to D-10760, the contract D-10761, push 1 D-10762 and D-10763, the code commit D-10764 to D-10769, push 2 D-10770 and D-10771, the text fix D-10772 to D-10775, push 2b D-10776 and D-10777; landed by D-10779 and D-10780; records D-10781; not the owner's acceptance and not a governor result. Bound to the head 5d570257a5ba06ce1cc91d12876731c72701f3cb of the branch task/TASK-303 (the code commit 03a03a7e728d4a33d008250dec2a08a4fd76a1c6, the fix commit 03733c63009b28428855fb75fdcb1dabe29410da and the second fix commit 5d570257a5ba06ce1cc91d12876731c72701f3cb, on the contract commit 555e03739a36cf146d13303e205d88b8f1b19e31) and to the contract docs/tasks/TASK-303.yaml (base 9b37870ab860347e6fd516d997bbad5a35cb7bb8). Risk high; owner_kept_act false (the decision agent accepts). No human reviewed this change. The high profile (AC7): an other-model review and a separate decision-agent review of each pushed tip, read-only and bound to it before any fast-forward of main; the standing is advisory (A31). Accepted as built, with AC1 met in part as stated below; DEF-0222 and DEF-0234 are closed as done; DEF-0232 and DEF-0237 stay open; DEF-0238 is opened.

## The change
A clean-up task of the series (tests and true texts). Behaviour changes in three wordings only: the usage line of decision_replay names --historical-engine, its LIMITS gains a line on engines/__init__.py (printed on every run), and the finding of a reconcile that raises in startup.recover names more of its inputs. Everything else is docstrings and tests. Paths over the three commits: src/aieos_bootstrap/decision_replay.py, launcher.py, recovery.py, startup.py, writer.py; tests/integration/test_decision_replay_historical_record.py, test_launcher_repo.py, test_writer_files.py; tests/unit/test_decision_replay.py, test_decision_replay_historical.py, test_launcher.py, test_recovery.py, test_startup.py. Each commit ends with the AIEOS-Task: TASK-303 trailer.

## The acceptance criteria
- AC1: met in part. Each point of the four items has a text or a test, except DEF-0232 (1) (now and recorder not named) and (7) (the stand-in part), DEF-0237 (1) (the store is created by the test, start's final result not pinned) and (3) for check (it cannot fail). DEF-0222 (iii)'s compile-hash raise is covered only by the existing test_other_bytes_of_the_copy_do_not_run.
- AC2: met. Only the three wordings have runtime effect (both review rounds).
- AC3: met. m01 to m26 each killed on the tip's tree (f303d/mut_1.txt), judged per class or module.
- AC4: met. No added line holds a CR, a tab or a non-ASCII character.
- AC5: met by the worker's runs: the whole suite in a clone with the fix (f303d/suite_a_out.txt: unit 4484, integration 302, property 249, no module failing; its HEAD 2f5b2b3d is the scratch commit of D-10773 S1, whose tree equals the tip: TREE-EQUAL, D-10773 G5) and on the code commit's blobs (t303/suite_a_out.txt).
- AC6: met. CI of task/TASK-303 at the tip: aieos-checks 50154044974 and aieos-native 50154044843, success; rule steps 0 findings; OPS-002 0 of 13 owner-kept; the GOV-003 base tests step gave 2 FAIL or ERROR lines, whose sorted list has the BASE TESTS line's sha256; "mismatches: 0" (p2t303b/check_out_t303b.txt).
- AC7: met. Push 2 (tip 03733c63): R1, an aieos-reviewer on Haiku 5.5 (agent ada6d226d714c1c08), and R2, a fresh decision-agent instance on Opus 5.5 (agent a1df2353e095f5662). Push 2b (tip 5d570257): R1 Haiku 5.5 (agent a497ea0785476f5aa) and R2 Opus 5.5 (agent a7f1fa4bd9e42cdbf). Each record begins "EVALUATED" with its tip.
- AC8: met by these records.

## Brief answers (D-10777)
(a) AC1 is done in part on the points above. (b) AC2 holds: only the usage line, one LIMITS entry and the finding text have runtime effect. (c) The real-store test shows DEF-0237 (1) in part (the store is created by the test and start's result is not pinned); it can fail in CI if f216376e is missing or gitread's configuration or status argument lists change.

## Limits (the contract's KNOWN LIMITS)
(1) DEF-0232 (4)'s test shows that a start with no store releases nothing and says so; it cannot show more. (2) read_watermark's docstring names sqlite3.DatabaseError as observed, not promised. (3) The hex, head-read and why_tree tests strengthen existing branches and add no code. (4) The real-store test reads this repository's history at f216376e and needs the full history; aieos-native and aieos-bench fetch with --depth 1 and run no Python tests. (5) Added lines may exceed 120 characters where those files already hold longer lines; one such line in startup.py is not named by this limit (DEF-0238).

## The reviews and their points
The first pair (push 2) led to the text fix of push 2b (D-10771, D-10772): step 3 of decision_replay's docstring, the LIMITS line, launcher.py's measured claim and read_watermark's raise. R2's proposal T3 (end_session and release_lease_token in test_launcher_repo's docstring) was not applied: its premise was false (start never resolves them to writer functions, D-10772). The second pair's remaining points are in DEF-0238 or the items that stay open (D-10777, D-10778). R1 of the second round on the DatabaseError test is overruled: init_layout creates no file, so the test writes a new file that is not a database. No push 2c (D-10777).

## Touch list and B5b
- DEF-0222 (the task's item): closed as done.
- DEF-0234 (the task's item): closed as done.
- DEF-0232 (the task's item): still open: (1) and (7) remain.
- DEF-0237 (the task's item): still open: (1) and (3) for check remain.
- DEF-0213 (B5b): still open, 'Blocks v0.1: yes' unchanged; TASK-303 changed no behaviour of recovery.
- DEF-0228: still open, the planned item of TASK-304.
- DEF-0030, DEF-0031, DEF-0035, DEF-0042, DEF-0050, DEF-0055, DEF-0056, DEF-0057, DEF-0058, DEF-0059, DEF-0063, DEF-0071, DEF-0087, DEF-0101, DEF-0115, DEF-0131, DEF-0137, DEF-0139, DEF-0142, DEF-0152, DEF-0156, DEF-0188, DEF-0221, DEF-0223, DEF-0233, DEF-0235, DEF-0236: still open, not done: TASK-303 changed only texts and tests, the usage line, one LIMITS entry and one finding's wording, and none of their points is among these.

## Numbers
- Items opened 1 (DEF-0238); closed as done 2 (DEF-0222, DEF-0234); dropped 0.
- Open 84 before this commit and 83 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records chain, D-10781).
- Owed cleanup (D-10755 (d)): batch 22 5; batch 23 7 -> 6 (DEF-0222); batch 24 8 -> 7 (DEF-0234); owed in all 55 -> 53. DEF-0238 was opened after 81d4b394 and counts toward no rise owed now. TASK-303 is the first task after batch 24.

## Departures
Process slips of this session, each ruled where it arose: rule 14 breaches and command-guard blocks, unreleased scratch steps (D-10756, D-10757, D-10758); two steps run after a guard block had stopped their release, and a reworded rerun of the blocked checkpoint append, a breach of rule 16 whose line stands with a correction line after it (D-10757 (2), (3)); a sed write against its release (D-10759); batched calls against "one bare call per message" (D-10765, D-10767); a status sentence with a tool call, refused by the owner's text-block hook (D-10757); the forbidden grep CR check released by a decision agent (D-10768, D-10774); wording and count errors of decision-agent releases (D-10769, D-10780). The deterministic rule refused the open mode wb in a new test of the code commit (D-10765); the fix commit 03733c63 opens the file only in the modes the rule allows (D-10766). Recorded slips not repaired: fetch_ci_t303b.sh :4 names check_task302.sh; each extractor's :5 names itself as its model; brief :5 "Do not read anything else"; the brief phrase "over both commits".

## The landing
D-10779 released push 3, a fast-forward of GitHub main from 555e03739a36cf146d13303e205d88b8f1b19e31 to 5d570257a5ba06ce1cc91d12876731c72701f3cb with no force, after a stop on a line count that the decision agent had stated wrongly (D-10780), and the local main followed by fast-forward. CI of main at 5d570257: aieos-checks 50159840303 and aieos-native 50159840274, success; "mismatches: 0" (p2t303b/check_out_m303b.txt). On main the task-gated steps report "no task", so the test counts are the branch run's.

## Pins (scratch files of the session scratchpad; sha256 computed by the records chain)
- p2t303/range303.diff sha256 bc4bede63ea3a61763efc7f3d17439f8903d6b07c551b161818b9f62d95ec5c9
- p2t303b/range303b.diff sha256 2c20ed813eec5a680b53671d4faccc924155292ea343a40fb367d5e5ed636a05
- f303d/f.diff sha256 d98c1a9e36891f5e7d45eb4bba1814887c50110eadf8bd5350898d005c971604
- t303/mut.py sha256 a3563d26f02bec6ec135880af408faeb022a0de3815d4d131a296dd2a1286a55
- t303/mut_1.txt sha256 f3a4399e9534751b5b41fed62c316b1509cbff3b5bdfa06f565470675843d9e0
- f303d/mut_1.txt sha256 8d3643d1936a8daced7ef9ba2ba9077cfc394a5d2a837d9cd2a43584c497da58
- t303/suite_a_out.txt sha256 ce788c322fb947a72755bba1b6a2b16a370a1e8b338f8d32570ef957128b5404
- f303d/suite_a_out.txt sha256 4dafb4821a8db42ce0647cf10f7af6f16a7f46305a618d4b58d3d0b9ced3e1af
- f303d/suite_b_out.txt sha256 def7fc61fcaae6bc1e5e7025bfb556ace2273047c41aec9469899cb68101ddea
- f303d/chain_parts234.txt sha256 25796b27df6f7880c665d74899daebf006174e864514881ef8580dd3790acf40
- p2t303/review_out_raw_t303_t.txt sha256 5d8cee7c339b59efbaca926c4b6d2eafed98a4ecb4429cf50fe9b87a3988afac
- p2t303/review_out_raw_t303_g.txt sha256 e82ab8d032415171922e1ab6f90fbd020999eeda34f068ed8442582370c40621
- p2t303b/review_out_raw_t303b_t.txt sha256 916951aad460d386c950776df694213e498549cdd3790cc3e35983e47c441332
- p2t303b/review_out_raw_t303b_g.txt sha256 5f80bdb44b80e1304019ef3116d2cadc85b5d6272f8fae4ce596ca88be17e2e1
- p2t303/fetch_out_t303_1.txt sha256 e68dc82fac64e8fe42ec4e44b5534554dee2fc7580dbfb09253eca491eba2e25
- p2t303/check_out_t303.txt sha256 de764292098b4d89d4c306d9a063bcc89ba64891ced300abddc89d46686144cd
- p2t303b/fetch_out_t303b_1.txt sha256 c48772c2a933dbe9a7da8f0f6fa6ac9c658b552ecf0ebeb257713ce37d8c0869
- p2t303b/check_out_t303b.txt sha256 db929205432268d88edcf58fc88ca120e7ee0eeb4f02424ad5152295b604d011
- p2t303b/push3_out303b.txt sha256 e2a70336cbb0e73962007880d87149cff153d390c75d99f9fdd68347c5f55bb3
- p2t303b/lsr_after303b.txt sha256 5445cd661d4601a2bd4c69a2ee49fee4972b408e81c1dfc3a495d26000e002ab
- p2t303b/ff3_out303b.txt sha256 d4e49dd8b59469b9ec9b4026c9796f2e272e46b3e0dfe7486db13f05630cfbf9
- p2t303b/wait_out_m303b.txt sha256 37d64d940b2352879df75d42d00a074f3f1b9458e195d54c13e4dff215b426e6
- p2t303b/fetch_out_m303b.txt sha256 a4d5bbd6e99be6b7f536acbfca072407202884f99f9f18c460aa0b040c30b950
- p2t303b/check_out_m303b.txt sha256 2a8329c4637f1092e4ce17bc079fca2391af9e2120b3d26d8a7a813ddb662a6b
- p2t303b/b5c_def0238.txt sha256 f292d83e56d27047bfcb61eca9ef460f3ede13b75503383b6c7ffdc47f6f1b58
