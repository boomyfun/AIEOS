TASK-302 acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; accepted 2026-12-18, recorded 2026-12-18). Decided by: decision agent (A41, A51), the acceptance decision D-10750 (a fresh decider instance, definition revision 16), after the decisions D-10726, D-10728 and D-10732 (design and contract), D-10733 (push 1), D-10734 to D-10749 (the code commit, its remaking, the pushes, the fix commit and the read-backs); landed by D-10752 after its preparation D-10751; records D-10753; not the owner's acceptance and not a governor result. Bound to the head 5dffc39aaf2735cfef75148286db97b9270ac4b1 of the branch task/TASK-302 (the code commit 4a4479915cf43f120138eaab2bbeeca1ea811442 and the fix commit 5dffc39aaf2735cfef75148286db97b9270ac4b1, on the contract commit 18c257858b4f8596e8eda0f54e3c9b60d0cb9555) and to the contract docs/tasks/TASK-302.yaml (sha256 ad570ce115df1851af96f1f9b3927df1f591984a72a0de810a99547739066884, base aab9e6922e76d360808db67c6157b178aaf5544b). Risk high; owner_kept_act false (the decision agent accepts). No human reviewed this change. The high profile (AC10): an other-model review and a separate decision-agent review of each task commit, read-only and bound to the evaluated commit before any fast-forward of main; the standing is advisory (A31). Accepted as built, with the limits and readings below; DEF-0213 stays open; DEF-0233 to DEF-0237 are opened.

## The change
launcher.start runs startup.recover once, after the root check and before the core's expiry, with the head it read and its own read, read_log, append and expire; a result other than "recovered", an answer that is not a mapping or a raise gives "refused" with reason "recover", with no expiry, no declaration read, no session and no lease; one new keyword, recover; START_KEYS unchanged (specification 7 revision 31, on main as aab9e6922e76d360808db67c6157b178aaf5544b). The fix commit states the docstring's limits and refusal lines, takes recover's findings only when they are a list, and adds the tests the first reviews asked for. Paths over both commits: src/aieos_bootstrap/launcher.py +64 -18, tests/integration/test_launcher_repo.py +52 -4, tests/unit/test_launcher.py +137 -31, tests/unit/test_launcher_gone.py +17 -7; 82 changed lines outside tests (rule 15). Both commits end with the AIEOS-Task: TASK-302 trailer.

## The acceptance criteria
- AC1: met. test_recover_gets_the_head_and_the_callees_and_runs_before_the_expiry and test_recover_gets_starts_own_callees; mutants m1, m4, m8 and m8b each killed (f302b/mutf_out.txt).
- AC2: met. Every refused, partial, non-mapping and raising case is refused with nothing after recovery; m2 killed.
- AC3: met under the reading "one line for each non-empty list" (D-10750 (b)); m3, m6 and m9 killed; the gone records lines come first on every later result.
- AC4: met. A refusal at HEAD, base or root calls neither recover nor the expiry; START_KEYS unchanged.
- AC5: met (D-10750 (b)): the docstring states the order of the steps with recovery and limits (1) to (6); it says "one line each" where an empty list gives none and does not name the raise case (DEF-0234).
- AC6: met. m0 passes; m1 to m10 with m8b each fail at least one test on their own; m7 also fails the integration test. The mutant unit group is four modules loaded by name (test_launcher, test_launcher_gone, test_launcher_end, test_launcher_outside), 162 tests (f302b/mutb/m0/run_unit.py).
- AC7: met. No added line over 120 characters or with a CR, a tab or a non-ASCII character (f302r/ac7_out.txt, f302b/ac7_f.txt). This page states each point of the KNOWN LIMITS line.
- AC8: met by the worker's runs: in a clone of the base with the write-set files at the fix commit's blobs, unit 4472, integration 299 and property 249 tests, no module failing (f302b/suite_f_out.txt); the branch CI ran the same counts.
- AC9: met. CI of task/TASK-302 at 5dffc39aaf2735cfef75148286db97b9270ac4b1: aieos-checks 50107896649 and aieos-native 50107896174, both success; the rule steps 0 findings; OPS-002 0 of 4 owner-kept; the GOV-003 base tests step 5010 run, 72 failed, the BASE TESTS count, and the local base-tests list has the contract's sha256 (f302b/suite_fb/failing.txt); "mismatches: 0" (p2t302b/check_out_t302b.txt).
- AC10: met. Code commit: R1, an aieos-reviewer on Haiku 5.5 (agent a29cefd3e8d3542a7), and R2, a fresh decision-agent instance on Opus 5.5 (agent a2ae43c320d753f95). Fix commit: R1 on Haiku 5.5 (agent a015699e71c1d7e7f) and R2 on Opus 5.5 (agent ac58ac03e1b16c3e1). Each record begins "EVALUATED" with its commit; all were made while main was not the tip.
- AC11: met by these records (DEF-0233 for the bounded walk; DEF-0213's Log line and 'Blocks v0.1'; the touch list and B5b states) and by the batch 24 count, made after the records commit (section "Batches and running totals").
- AC12: met under the reading of D-10750 (b): "a new store root" is a root with no store yet. The test starts the real recovery inside start from the existing tests/integration folder, with HEAD fixed at f216376e, an in-memory log and stand-ins for start's other store functions; the narrower form is DEF-0237. That the real HEAD recovers rests on the worker's measurement on a scratch clone (contract :18-:19).

## Limits (the contract's KNOWN LIMITS)
(1) A start refused at HEAD, base or root runs neither recovery nor the expiry. (2) What recovery appended stands when start refuses later. (3) A writer of the local store is not guarded against; DEF-0213's remaining conditions stand: a line adopted with no local store, lines past the watermark other than task.submitted lines, a writer of the store, and a submission row left after a failed or refused append. (4) `aieos end` and the hooks do not run recovery, nor do the other log writers. (5) Recovery walks every commit reachable from HEAD at every start, 24 to 31 s on 1483 commits and about 18 s on a second run; past 10000 commits every start is refused (DEF-0233). (6) The first recovery on a repository whose commits name tasks without submissions appends one observation for each (measured: 375 on a clone; a second run appends none; both are the worker's measurements) (DEF-0233).
Accepted limits (master plan section 6 point (6) (a); Blocks v0.1: no), with why and why not fixed inside the task:
- (1), (2) and (4): the design of D-10726 R4 (D-10698 (R)); they fail closed or keep what was true. Changing them changes the design, which is not the task's.
- recover gets only four of start's callees; its other store functions are the real writer functions (the product passes none). Why not fixed: recover's own signature is startup.py's, outside the write set.
- recover's findings are copied unbounded into a start's result (only list lines are capped at 20): they are the product's own texts. Why not fixed: a cap is a new behaviour no criterion names.
- A refusal at "expire" now carries head_commit: it follows from the new order and loses nothing. Why not fixed: removing it would hide a fact start has.
- Findings are taken only as a list, while other callees accept a list or a tuple: the product's recover returns lists (startup.py). Why not fixed: no caller gives a tuple.
- The real-recovery test's root lies in the work tree: the deterministic rule refuses tempfile there. Why not fixed: a temporary root is allowed only in the writer test modules, outside the write set.

## The reviews
Four read-only reviews, two of each task commit, each its own instance, each bound by its brief to the commit, the contract and the pins; each record is the transcript's hand-back, extracted unchanged by a create-only script (pinned in section "Pins"): p2t302/review_out_raw_t302_t.txt and _g.txt (code commit), p2t302b/review_out_raw_t302b_t.txt and _g.txt (fix commit). The first pair's AC5 gap, the surviving mutants and the non-list findings were fixed by the fix commit (D-10742); the second pair found no wrong behaviour against AC1 to AC4 (D-10749). Open points: DEF-0233 to DEF-0237, DEF-0213 and the accepted limits above; the docstring's layout breaks: no action. Under A97 (5) and A98 (1) only the Haiku reviews count as independent; all are advisory (A31). One dissent: R2 of the fix commit said AC12 may need action; settled by D-10750 (b).

## The landing
D-10751 prepared push 3 and D-10752 released it, a fast-forward of GitHub main from 18c257858b4f8596e8eda0f54e3c9b60d0cb9555 to 5dffc39aaf2735cfef75148286db97b9270ac4b1 with no force, and the local main followed by ff. CI of main at 5dffc39aaf2735cfef75148286db97b9270ac4b1: aieos-checks 50115526229 and aieos-native 50115526311, success; the conformance base run passed with record conformance-run-5130ea535eca723f325493774977a931877ebd1753c3bdd8eb2e36149fef026a (rec302l outputs, pinned). On main the task-gated steps report "no task", so the test counts are the branch run's. The exit condition "the aieos-checks run of the accepted commit succeeds" holds on the branch and on main.

## Touch list and B5b
The touch list is the contract's (:20) and the B5b list the contract's (:21); the records script reads both from the contract, reruns the B5b search at the base read-only and refuses unless its open matches are exactly DEF-0030, DEF-0101, DEF-0213 and DEF-0232.
- DEF-0030 (B5b): still open, not done: the stale-evidence trigger, the re-verify scheduler and its other points are not taken.
- DEF-0031 (touch list): still open, not related (texts on who changes .github).
- DEF-0101 (touch list; B5b): still open, not done: recovery is added to start; its open point (a change made and undone between the read and the grant) is untouched.
- DEF-0131 (touch list): still open; 'Resume when' not met (launcher.py changed, not for REPLAN or ESCALATE).
- DEF-0142 (touch list): still open, not related (route (2), the Work Order read bound).
- DEF-0152 (touch list): still open, not related (the gate maker's caller).
- DEF-0156 (touch list): still open, not related (no producer of intent_versions).
- DEF-0213 (B5b; the task's item): still open with 'Blocks v0.1: yes' (decided again by D-10750, C4 of D-10584); startup.recover now runs at every launch through launcher.start (its Log line of 2026-12-18).
- DEF-0232 (B5b): still open, not done: its points are in recovery.py, startup.py and writer.py and their tests, outside this write set.
- New items, after the rule 19 B5c searches cited in them: DEF-0233 (the bounded walk and the lease budget), DEF-0234 (docstrings), DEF-0235 (a refused log and no readopt command), DEF-0236 (gone records before recovery), DEF-0237 (test points).

## Numbers
- Items opened 5 (DEF-0233 to DEF-0237); closed as done 0; dropped 0.
- Open 79 before this commit and 84 after it; with 'Blocks v0.1: yes' 13 before and 13 after (counted by the records script).
- Entries added to items that stay open: 1 (DEF-0213).
- Accepted limits that no item carries: 8 (the list above; (1), (2) and (4) count one each). Batch 24's running total of limits 18 + 8 = 26 (docs/runs/TASK-301-acceptance.md :52).

## Batches and running totals
TASK-302 is the fifth accepted task of batch 24, so the batch ends at this acceptance. It closes no item as done, so the owed totals stay 47 (docs/runs/TASK-301-acceptance.md :55). Batch 24's count is made after the records commit with count_batches.py (sha256 checked against docs/runs/batches-15-to-19-count.md :25) and stated in its own section, added by the commit after the records commit.

## Departures
The literal "two reviewers, Haiku" of D-10726 R9: the second review of each commit ran on Opus 5.5, the contract's AC10 governing (D-10739 (4)). The contract's SIZE comment (:22) and MUTANTS line (:15-:17) are stale: the figures are those above, and m8, m8b, m9 and m10 were added; m7 is killed by unit tests too. The first code commit imported tempfile, which the deterministic rule refuses in tests/integration; it was never pushed, was deleted locally (D-10736) and remade (D-10737) with the test redrafted. A multi-call slip bundled into D-10742 and accepted there; a cd before a read-only count, accepted by D-10750 (e). The other stops are ruled where they arose (rule 18 B4).

## Notes
18c257858b4f8596e8eda0f54e3c9b60d0cb9555 is the contract commit, main before push 3; aab9e6922e76d360808db67c6157b178aaf5544b is the contract's base_commit, the specification commit (spec 7 revision 31).

## Pins (scratch files of the session scratchpad; sha256 computed by the records script)
- f302r/code302s.diff sha256 a70b6357d19c480bdef16c8d238615b213efa4876aef4b66e554f892aee9f090
- f302b/code302f.diff sha256 486911611b87c8721fce52436cc7bc1e3be5df49240d555122031c0ec5323e9b
- f302b/mutf_out.txt sha256 360053f5aa487426eff6a011c97aa69ae61a385bd72a1c0c9393ea4fbfd3b08a
- f302b/suite_f_out.txt sha256 850e972002580404ddc143fce4a1c0e3501d4327aa1f5de56a34a9169865f7cb
- f302b/suite_fb_out.txt sha256 7723c7dee15c6f610831eecc20489e6760fb686f95f8ecf3fdb02786e23c8566
- f302b/suite_fb/failing.txt sha256 7e3fc6481be874839e1f0161a157b24a4dcf001ee1a3f939e7e86d9a39ec0c80
- f302b/ac7_f.txt sha256 e99b1ed524c9a6a0e9534e912183ad23d1851011e6e7e46c465d07f9d0279d18
- rec302l/push_out_main302.txt sha256 b73995cc79d0e3ed955c319b646953ed90d922708278e6343a72dd9e3bad2ea8
- rec302l/ff_out_main302.txt sha256 a3b071edf195c77b6e9eefb27465e61fcc5002a9abd1988af63ce36403e70814
- rec302l/post_out_main302.txt sha256 3733f4fe2c924056d11b5550b19d25ec7766857ee108c9f7fe73b22135d6e276
- f302r/ac7_out.txt sha256 1ee910eed55d6b66776f5869794dce4e6d8fe90e230b51e74a9ec4a3ad6a9bb0
- f302b/mutb/m0/run_unit.py sha256 0aa46b1843bed70c3b613f163ccf8f744eb63d7c0ddd718423a3142f713a79ff
- p2t302/review_out_raw_t302_t.txt sha256 854d898cddc8cd87e62c08603b033ae10c2aca64b9ac5c15e6bb8b12d3b63945
- p2t302/review_out_raw_t302_g.txt sha256 787cbf3d0f15ba08a3951d956d3da527a8cc7d0411bf4c49423d0ad99cbb86f2
- p2t302b/review_out_raw_t302b_t.txt sha256 55442f12e1d74659932bc515af88488019dfa9d71d79a456e83a8236dc1844ca
- p2t302b/review_out_raw_t302b_g.txt sha256 551efd56287a14aeb711722e35e0ffc1da162ed7df40bbac350b90f715f07892
- p2t302b/fetch_out_t302b_1.txt sha256 ec1551d68b4fcd49885aca15b83b25ac77929475dd709c653012a38090fd8558
- p2t302b/check_out_t302b.txt sha256 afe2883bcb6cee10fd4642dfc7064846f88c1816d9da7ac66f3d1575c6cc8593
- rec302l/checks_out_main302.txt sha256 27e1346c83d393d9a68806cdd7e2aa7fa394dc4a6f1098e471f629459e3e4868
- rec302l/wait_out_main302.txt sha256 3c54631888c95a78d82e05f598bc5620a08a652d78d9963c0194ab7143e97158
- rec302l/fetch_out_main302_1.txt sha256 a68ab1cb65d60deefc19c1aa832b31824bf4854d917c804904df8dc33b6c5cb1
- rec302l/check_out_main302.txt sha256 a245ae33c01837e82b55d76302438518346e9262c40aa99b9564898ad5c00c18
