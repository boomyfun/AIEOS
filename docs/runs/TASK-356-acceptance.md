# TASK-356: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-27)

Decided by: decision agent (A41, A51), D-11682. Not the owner's acceptance. Effect: advisory. Bound to the commit c9e52d7fc3e3a0b5fc6246557f7f6cb98a3ac966 on the branch task/TASK-356 (three commits on main 7d6337ca48e07d183fe862d4c286d4864a1bc459) and to the contract docs/tasks/TASK-356.yaml (SHA-256 a5365e5e12c26793b05699585d75c90fb941fe8bd666c539d642f98a324b826a, base_commit 8ccdcf13b713a06ded3e62b3ee579de3706f9140). Risk critical; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's; the two decision agent reviews are of the worker's model family and are not independent.

TASK-355 (its contract at 8ccdcf1) is not executed and not accepted: its write set lacked tests/unit/test_resume_inputs.py, and TASK-356 replaces it.

## What the task did
A requirement, a specification and an ADR named by their ids are read from the project's intent files for what a session is given, with every doubt refused, and a change under the intent folder counts as an evaluator change in the evidence-defining paths and in both lists of the CI's GOV-003. Specification 2 section 10a, first of three tasks: the Resume Check, the evaluation and a requirement's profile are not built.

## Slips and stops of this task
- The compaction reading was skipped before requests more than once (D-11675, D-11678 (6), D-11679 (2)); the reading was done each time it was found, and the check now runs before each request.
- A compaction came before the CI read of the first push; no write ran before the reading (D-11680 (2)).
- A scratch script removed two folders of its own scratch clone (D-11680 (2)); scratch only.
- A request said that the compaction check's print before it was in section 2; that print was the one before an earlier step (D-11681 (2)).

## The criteria
- AC1 (a traces_to entry of an id form is read from its one place): met. tests/unit/test_base_inputs.py test_intent_ids; tests/unit/test_intent_files.py test_the_three_forms_and_their_places and the property test.
- AC2 (an ADR id in traces_to is a finding; the ADRs are those intent_versions names; no map is a finding; the compiler refuses an adrs map keyed otherwise): met. test_intent_files, test_base_inputs, and two tests of test_context_compiler. The finding for an ADR id in traces_to is the reader's (intent_files.py :157 to :158); the compiler alone does not refuse one, and its one source of inputs in src is base_inputs.work_order_inputs, called at mcp_server.py :384 before build_work_order at :391 (search of src for "work_order_inputs(" and "build_work_order").
- AC3 (each refusal gives a finding and no inputs): met. tests/unit/test_intent_files.py (parse and read cases, among them test_a_key_of_another_kind) and test_intent_ids.
- AC4 (a requirement named only by a traced specification is read and checked and is no item): met. test_intent_files and test_intent_ids.
- AC5 (the evidence-defining paths and both evaluator lists): met. test_evaluation_policy, test_evaluation_sources, test_evaluation_derive, tests/unit/test_evaluator_covers_evidence_paths.py; the workflow diff is the one approved in D-11678.
- AC6 (each new test fails without the module; each mutant that drops one refusal of AC3 is killed or named): met in purpose. Two new tests of test_context_compiler.py do not meet "each fails without the new module", because the compiler does not import it; each kills its own mutant instead (D-11678 (3)). test_intent_files, its property tests and test_base_inputs fail to import without the module. The worker's 27 mutants: none survived. One more, found by a review (a key of another kind accepted), survived the second commit and is killed by test_a_key_of_another_kind since the third.
- AC7 (the diff read whole; write set only; the workflow only in the two list entries and the paragraph): met. The decision agent read each commit's diff (D-11678, D-11680, D-11682); 14 paths of the write set.
- AC8 (scope and suite by machine): met, by Evidence below.
- AC9 (CI of the task branch): met, by Evidence below.
- AC10 (reviews and limits): met by Reviews and limits below, with the dated lines on DEF-0105 and DEF-0256.

## Reviews of the evaluated commit
(R1) other_model_review, agent-ab8617b4c94c10cf5, claude-haiku-5-5. (R2) decision_agent_review, agent-a2f8f427eff32142c, claude-opus-5-6. (R3) second decision_agent_review, agent-ad4a04b661606fc63, claude-opus-5-6. Each first line names the three commit ids. All three found that the third commit changes no behaviour. R1 9 lists what R1 did not check; R3 read the grounds of limits (1) and (2), and the suite and CI ran the three unchanged test files (D-11682 (6)). R2 and R3 report no B; R1 reports two points as B (below). The reviews of the second commit are ruled in D-11679 (5) and D-11680 (4) to (6) and were carried out by the third commit.

## One state for each finding of the reviews of the evaluated commit
- R2 U1 (launcher.py :2333 to :2336 and :2348, the docstring of _run_trace_ok and its finding text: a trace entry of the form REQ-<n> or SPEC-<n> is no longer "taken as written by every reader"): true. The contract's list "THE DOCSTRINGS THAT BECOME UNTRUE" was incomplete by this one; launcher.py is on the contract's forbidden list. It fails closed. Not an accepted limit: a dated line on DEF-0105; a later contract that may write launcher.py mends it, preferably by refusing those forms in the trace check. Until then no --trace of the self-build names an entry of an id form (D-11681 (6)).
- R3 U1 (intent_files.py :33: a dimension may hold only a to z and "_", so "data-loss" or "tier2" is refused with a finding that does not name the cause, while limit (6) says the form specification 2 states): true; fails closed. Limit (6) is not exact here. Left to the third task, which applies the profile (D-11681 (7)).
- R1 1 (B) and R2 W (an intent file named in traces_to by its path, or reached by a read_set or write_set pattern, is carried unchecked): specification 2 :305 orders that any other entry is read as a path; no refused file is read by its id. A limit not stated in the contract, named here (D-11679 (5), D-11681 (8)); not a defect of this task; written on DEF-0105 and not only an accepted limit (D-11682 (4)).
- R1 2 (B, low confidence: an intent_versions key of a path form is read by no code of the Work Order): the Work Order did not read intent_versions keys before this task either (base_inputs.py at main gave 'adrs': {}), and a path key is read by the Resume Check as before; no behaviour changes. Ruled no defect (D-11682 (5)): at main the Work Order had 'adrs': {} and read no such key; this change adds only the reading of the id keys, and test_adrs_are_keyed_by_the_adr_keys_of_intent_versions builds a Work Order with a path key present.
- R2 W (the property test takes the expected places from path_of; the unit test states the folders by hand), R3 W1 (the workflow header names a file of the next commit), R3 W2 (evaluation_policy.py :65 "requirement's profile" means the intent file's), R3 W3 (limits (1) and (2) hold also for a REQ or SPEC key with a "v<N>" value), R1 3 to 5 (wording, true): accepted limits.

## Known limits of the contract
(1) the Resume Check reads an id key as a path: test_resume_inputs holds its imports; no test of the answer. (2) the evaluation refuses such a contract: intent_map.py :73; no new test. (3) a requirement's profile is not applied: no test. With it: a requirement named only in traces_to now gets a Work Order, where it was refused before, and the evaluation uses the risk default, not the file's profile (D-11679 (5)). Until the third task has landed no contract of the self-build names a REQ or SPEC id in traces_to. (4) no approval is looked for: no test. (5) three id forms only: test_the_three_forms_and_their_places. (6) one front-matter form: parse cases of test_intent_files; not exact for dimension names (above). (7) --trace takes paths only: no new test; see R2 U1. (8) a read_set folder entry ending "/" carries no file (DEF-0256): no new test. (9) a root file named as an id is read as an id: no test. Also: an entry with a "#" fragment is no id form and is read as the path before the "#" (R1 and R3 of the second commit); an intent file named by path is unchecked (above).

## Accepted limits (each "Blocks v0.1: no"; a change of the code lapses the reviews and the branch CI)
- L-B: the compiler alone does not refuse an ADR id in traces_to; the reader does. Blocks v0.1: no: its one source of inputs refuses the id. Not fixed inside: AC2 asks of the compiler only the adrs map.
- L-C: a title or an evidence type may hold a control character; quotes are kept in an evidence type; a non-map input_state gives the finding of intent_versions; the _versions docstring does not say that it raises (W points of the second commit's reviews; no effect before the third task). Blocks v0.1: no: none changes what is refused or counted. Not fixed inside: D-11679 (5) kept every behaviour change out of the third commit.
- L-D: on a task branch deterministic_rule already fails a changed path under .aieos/; neither the workflow header nor the limits say so. Blocks v0.1: no: the rule refuses more, not less. Not fixed inside: the workflow text was approved by its hash before it was found, and the contract bounds its change.
- L-E: the wording and test-strength points listed as W above, and base_inputs.py :2 naming specification 7 "revision 2" (now revision 42; D-11680 (6)). Blocks v0.1: no: words and test strength only. Not fixed inside: the one push 2b of the task is used.

## Open items
- DEF-0105: open (taken in part: point (c) for what a session is given). Dated line below.
- DEF-0256: open (taken in part: point (1) of its Log line of 2026-12-23). Dated line below.
- The others of the contract's search: open, not taken, with the reason numbers of the contract's comment.

## Size
By machine from main to the evaluated commit (numstat, added and removed): 8 0 .github/workflows/aieos-checks.yml; 11 12 src/aieos_bootstrap/base_inputs.py; 26 11 src/aieos_bootstrap/context_compiler.py; 9 4 src/aieos_bootstrap/evaluation_policy.py; 175 0 src/aieos_bootstrap/intent_files.py; tests: 9 files. Outside tests 5 files, 256 changed lines (limits 8 files, 500 lines; the contract's estimate 240).

## Evidence
By machine at the evaluated commit:
.github/workflows/aieos-checks.yml: SHA-256 cd3c363e93ce1f557d2db6d66d6247bd0ccf0a2293b06046aa9d58b0a1127975, 221657 bytes, 2893 lines
src/aieos_bootstrap/base_inputs.py: SHA-256 97120b90fd18010eca05f995cd052d3d4bcd9531d93fbf6acd0dd83fc5b7764c, 42865 bytes, 906 lines
src/aieos_bootstrap/context_compiler.py: SHA-256 1ba7ca6052f84d8ddec7ec8bb87c26594b34df6ae78b64bdf586d10f032459c0, 22847 bytes, 431 lines
src/aieos_bootstrap/evaluation_policy.py: SHA-256 17df7b6b5b0a1362c34f8b01de780d4b31ac78ea74ff6f3b10e4e03611854c63, 28090 bytes, 474 lines
src/aieos_bootstrap/intent_files.py: SHA-256 919ab5aae21f1a04f1124937b0c91daf1e0d79d8c2e158a28761cf9efc9d2dde, 7583 bytes, 175 lines
tests/property/test_context_compiler_properties.py: SHA-256 7c52e548092ec079e5d9ce0b0ca474d205cd6af9f304380516ea3d1d9e34486c, 9131 bytes, 166 lines
tests/property/test_intent_files_properties.py: SHA-256 bb18b4944dc5d0d6892dfd68773e535086a561c9eddc806e174ea682bd1a3d63, 3561 bytes, 83 lines
tests/unit/test_base_inputs.py: SHA-256 b2a8f372148323ae2c7fa04f52fc16b16954b565ce24036b09a7b1d3ea386cef, 51190 bytes, 927 lines
tests/unit/test_context_compiler.py: SHA-256 a8ae443a28e0c65e74f84a3ddfcf56605fd4967058d441957978913925b6ee3f, 38796 bytes, 785 lines
tests/unit/test_evaluation_derive.py: SHA-256 1c87ff33e2da28d5bf009e37eff48e50d2b478243e2ef060ad94a01606d35f03, 14870 bytes, 305 lines
tests/unit/test_evaluation_policy.py: SHA-256 bab87d805353302d99b4f3dd691c5b2e3212dc74b615ec3422f33080954b4ecf, 37754 bytes, 637 lines
tests/unit/test_evaluation_sources.py: SHA-256 8a7e291ae5a922361766fd45b17c99feaad1935c9c20219359c0036b7739778c, 91020 bytes, 1463 lines
tests/unit/test_intent_files.py: SHA-256 2829816beda663598e008016ec1f9963ecc7abc569d49d344ea408ce9718997e, 8249 bytes, 159 lines
tests/unit/test_resume_inputs.py: SHA-256 39ca7bada567fe23fccb4a6375a0183cdb633179a09320100d4681e4b3131ff8, 34428 bytes, 672 lines
Added lines of each commit: 8, 532 and 18; secret, address and e-mail scan: 0 hits each.
Rule and lint runs: deterministic_rule: files 375, changed paths 14, findings 0; OPS-003: files 375, findings 0; BANDIT-EXIT 0, PYFLAKES-EXIT 0; local G0: commits 3, paths 14, failures 0.
Suite, one module per run, in a clone of the commit:
clone s_mend HEAD c9e52d7fc3e3a0b5fc6246557f7f6cb98a3ac966
GROUP unit: modules 144, tests 4870, modules not exit 0: 0
GROUP integration: modules 56, tests 333, modules not exit 0: 0
GROUP property: modules 54, tests 256, modules not exit 0: 0
Branch CI at the evaluated commit: aieos-checks run 52016632862 and aieos-native run 52016632896, completed, success; the read by script ended "mismatches: 0". G0 detect named TASK-356; scope commits 3, paths 14, failures 0; SEC-001 0 and 0; SEC-002 0; SEC-003 1 changed path under .github/; GOV-003 14 of 14, lists equal with 44 entries; OPS-002 0 of 14; INV-001, INV-002 and INV-004 verdict pass; deterministic_rule files 375, changed paths 14, findings 0; OPS-003 files 375, findings 0; conformance base run: outcome pass, no candidate run; replay: 30 decision records, 27 replayed and passed, failed 0, 3 not replayed; 31 and 19 conclusions success; tests 4870, 333, 256.
GOV-003 base tests: 5436 run, 48 failed, all in the seven changed test modules of the write set, each because the base's test states what the task changed: the adrs map is now keyed by the ADR ids of intent_versions (test_context_compiler, test_context_compiler_properties); the imports of base_inputs and of evaluation_policy (test_base_inputs, test_resume_inputs, test_evaluation_policy); the longer list of evidence-defining paths (test_evaluation_derive, test_evaluation_sources, test_evaluation_policy).
property_test: tests/property/test_intent_files_properties.py and test_context_compiler_properties.py exercise the change and pass.

## The measurement (D-11616 number 2)
TASK-356: not measured.

## Running totals
Items opened 0, closed as done 0, dropped 0. Accepted limits of this task 4 (L-B to L-E). Open items as after TASK-354 (74; not recounted), with 'Blocks v0.1: yes' 7. Batch 33: TASK-356 is the fourth accepted task (TASK-355 is not accepted and does not count); the batch's running total of limits is 18. Both numbers of master plan revision 24: owed in all 138 (docs/runs/TASK-351-acceptance.md; no item closed since) against 74 open, so the roadmap orders the tasks.

## Entries to add (master plan revision 24)
DEF-0105 and DEF-0256 take dated lines. The line of DEF-0105 counts, because it records new findings; the line of DEF-0256 does not, because it reports progress only.

## Dated line for DEF-0105 (one line)
- 2026-12-27 (session a8e50aac; TASK-356, docs/runs/TASK-356-acceptance.md; decided by: decision agent (A41, A51), D-11682): point (c), first of three tasks, built: a requirement, a specification and an ADR are read by their ids for what a session is given. Remaining: the Resume Check and the evaluation (second task); the requirement's profile (third). Until then: a requirement named only in traces_to gets a Work Order and is evaluated on the risk default, so no contract of the self-build names a REQ or SPEC id there; launcher.py :2333 to :2336 and :2348 say each accepted trace entry is taken as written, which no longer holds for REQ and SPEC forms (to be mended by the second task or one its contract names; no --trace of the self-build names an id form); the dimension form of intent_files.py :33 is narrower than specification 2 states (the third task settles it); an intent file named in traces_to by its path, or reached by a read_set or write_set pattern, is carried unchecked (specification 2 :305), and whether a requirement named so brings its profile is not settled: the third task settles it in the specification or refuses such an entry, and until then no contract of the self-build names a file of the intent folder by its path in traces_to. TASK-355 was never executed, is not accepted and is replaced by TASK-356. Blocks v0.1: yes, as for the item. Status and Scheduled in unchanged.

## Dated line for DEF-0256 (one line)
- 2026-12-27 (session a8e50aac; TASK-356, docs/runs/TASK-356-acceptance.md; decided by: decision agent (A41, A51), D-11682): point (1) of the line of 2026-12-23 is done: context_compiler.py's words on the Work Order's bound now name the launch bound. Points (2) and (3), and the points on folder entries, remain. Status unchanged.

## The landing
By D-11683: one push of the three commits to main, from 7d6337ca48e07d183fe862d4c286d4864a1bc459 to c9e52d7fc3e3a0b5fc6246557f7f6cb98a3ac966, no force; the local main followed by fast-forward. Main's CI at that commit: aieos-checks run 52018380773 and aieos-native run 52018380455, completed, success; the read by script ended "mismatches: 0" (tests 4870, 333 and 256; three verdict lines pass). Slip: after a compaction that was not noticed, the local fast-forward and the CI read ran before the working rules were read again; each command ended with its success word (D-11684 (1)).
