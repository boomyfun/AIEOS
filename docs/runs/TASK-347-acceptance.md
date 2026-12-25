# TASK-347: acceptance (session a8e50aac-87a1-4948-a7ea-3f7e99a12969; recorded 2026-12-26)

Decided by: decision agent (A41, A51), D-11569; landed by D-11570; these records D-11573. Not the owner's acceptance. Effect: advisory. Bound to the commit 0408f25fcc69ccf6f7ca54eec2e952e66ebfc1d0 on the branch task/TASK-347 (four commits on main 10874562330173d2414e194cf1fa8d62f4f7492c) and to the contract docs/tasks/TASK-347.yaml. Risk high; owner_kept_act false. No human reviewed this change. The reviews and the acceptance are Claude's. Accepted; DEF-0117 is done.

## The criteria
- AC1: met. launcher.py _run_kept_path is the one list; both reviews (answer (a)) find AC1 as stated. The hook's own list of instruction names for edit approval (claude_code_pretool_hook.py :95) is not a kept-act list.
- AC2: met. Template and run behave as stated; limit: no test calls the template with a several-path write set of a single task (L-T1).
- AC3: met. The test reads the 7-line tail of both templates; the docstring says the statement is judged on the contracts of both kinds, by act.
- AC4: met for the test's list and the entries of the contract. The entries added beyond the contract (CODEOWNERS, .env, .env.*, a part .claude-plugin, a name without a folder that ends .md) are tested apart from that list.
- AC5: met. Main's two test files run against the new source fail in one test only, test_paths_that_only_contain_the_names_are_not_refused (the moved path x/.claude/settings.json); no removed "def test_" line. The finding for .github/, the measurement protocol and the measurements folder is given first for a list that holds such a path.
- AC6: below.
- AC7: below.

## The items of the contract's search (AC6): one state each
- DEF-0117: closed as done (AC1 to AC5). Its second gap asks that the statements a run may make be decided by act and not by path: the statement is now judged on the contracts of both kinds, whose templates allow no act beyond the change of the files of the write set; which files carry a kept act is told by path, in one function. Its first gap was met by TASK-128 (the item's Log, 2026-11-12 and 2026-11-14). It closes although limit L-D stands: L-D reaches only a file named exactly docs, the repository has none, main behaved the same, and DEF-0269 carries it.
- DEF-0030: open (not taken, 3).
- DEF-0101: open (not taken, 3).
- DEF-0131: open (not taken, 3).
- DEF-0233: open (not taken, 3).
- DEF-0237: open (not taken, 5).
- DEF-0256: open (not taken, 5).
- DEF-0105 (named by hand): open (not taken, 4).

## Kept acts that no file carries (AC6)
Accounts, passwords, keys, money and a permission prompt; also the acts the matrix rows A51, A66 and A73 keep that are not the change of a file, such as turning on or off a service or granting an access outside the repository. The templates allow none of them.

## Reviews of the evaluated commit
Both first lines name 0408f25fcc69ccf6f7ca54eec2e952e66ebfc1d0.
- R1, claude-haiku-5-5 (agent-a8e18a8069c8e8ada; every message line of its transcript is claude-haiku-5-5; the one line that names claude-opus-5-6 is the request's list of tools, which declares an advisor tool that was never called; the main session's model is claude-sonnet-5-6): no class B or R. U1: the docstring of _run_kept_path cites CR-002 part 4 limit 8 although the carriers of limit 8 that the contract names are not refused. U2: the contract's KNOWN LIMITS (5) is wrong as worded, not only incomplete. W3 to W7.
- R2, decision_agent_review, claude-opus-5-6, same lineage as the worker (agent-af237c7d044c2ce35): B1: the bare name docs; U2: the several-path test; W3: the templates also allow the local git commit.

## Rulings on the findings
- R2 B1 (the bare name docs): accepted as limit L-D (D-11568). DISSENT kept: the review classes it B.
- R1 U1, R1 U2, R2 U2, R2 W3, R1 W3 to W7: no mend (D-11565 ruling (5), D-11568 ruling (4)); accepted limits below. R1 W7 needs none: the hook's list is not a kept-act list.
- Earlier commits of this task had their own reviews; their class B findings were mended (the path without a folder, D-11559; the finding text of a mixed list, D-11565) or are limits below.

## Accepted limits (each "Blocks v0.1: no")
Why no: no refusal that main had is lost. Why no mend inside the task: a change of the code lapses both reviews and costs another suite and two more reviews (D-11569 (6)).
- L-D. Under this repository's own risk rules the write path `docs`, without a folder, is classed low and is not refused, so a run can make a single task for it that ends owner_kept_act: false. The entry covers only files named exactly docs, in any folder, also under .github/, .claude/ and the measurements folder. The same held at main. The root of the case: governor.matches lets "**" take no name, the matcher of the write set does not.
- Plugin files beside a .claude-plugin manifest, such as docs/hooks/hooks.json, are not refused.
- Key files of other names than .env and .env.* are not refused.
- A file that an instruction file imports is not refused for that.
- A path is judged by its text, not by what a link on disk points at (0 symlinks tracked).
- Under another project's risk rules a bare name that does not end .md, or a CLAUDE.md below the root, could be classed low and is not refused.
- A .github folder below the root is not refused, as at main.
- The contract's KNOWN LIMITS (1) overstates the gap for runs: a run itself refuses those path forms.
- The contract's KNOWN LIMITS (1) and (5) are incomplete, and (5) is wrong as worded: the concept errata and the decision matrix are in the list too.
- AC4 and the contract's comment (d) do not name the entries added beyond the contract.
- The docstring of _run_kept_path cites row A51 item (4) and CR-002 part 4 limits 5 and 8, not A51 item (5) or the last clause of row A73, and limit 8's named carriers are not refused.
- For a write list with several refused paths the finding for .github/ and the measurements comes first, also where main gave another text because another refused path stood first; the refusal is the same.
- A root file such as README.md can no longer be changed through a run with the statement false.
- Test strength: no several-path single case (L-T1); AC3 is a substring check; the drafting assertion holds for any drafting behaviour; new refusal texts are not pinned by a literal.
- L-6. The branch of the template that ends true for a single task with a kept path is reached only by a direct call: a run refuses before it. The wording "the one act" leaves out that the local git commit carries the change.

## Items opened
- DEF-0269: the bare name docs (L-D) and the missing several-path test; due with the next task that changes _run_kept_path or _run_contract. Blocks v0.1: no.
- DEF-0270: whether the risk rules should class higher the files that only the list guards (CLAUDE.local.md, AGENTS.md, .mcp.json, a part .claude below the root, CODEOWNERS, .env files, plugin manifests). A decision on the risk rules. Blocks v0.1: no.

## Batch count
TASK-347 closes one item as done (DEF-0117), so it is a clean-up task, the first accepted task of batch 32.

## Evidence (AC7)
By machine at the evaluated commit: launcher.py SHA-256 b3cd70886e12059a5e3691a7c13166f713ffa5d1c4f9c7888eae3f9f9ab497d3, 167695 bytes, 2609 lines, numstat from main 59 23; test_cli_launch.py SHA-256 6416674a5fccdac40a18b93289f9c51600491943be85b7a48374178d43ab536a, 97614 bytes, 1620 lines, 6 5; test_cli_run.py SHA-256 e1f809f13521c264921053f8ee7518276c709d2f88c5e6409d9c548496979287, 103040 bytes, 1721 lines, 122 3. Added lines: 187, of which with a byte outside printable ASCII (CR and tab among them): 0.
Rule steps: deterministic_rule 363 files, 3 changed paths, 0 findings; OPS-003 363 files, 0 findings (p184m565/rules347v.txt). Lint: BANDIT-EXIT 0, PYFLAKES-EXIT 0 (p184m565/ana347v.txt).
Suite, one module per run, in a clone of the commit (p78t340/suite_c_out.txt): unit 4769, integration 322, property 253; FAILING lines 0; SUITE-GATE-347V WRITER 0.
Branch CI (task/TASK-347): aieos-checks and aieos-native completed, success, in the shape written before the push (p184m565/expect_ci347v.md); p182p347/check347b.txt: mismatches 0. Ran 4769, 322 and 253 tests; G0 scope commits 4, paths 3, failures 0; conformance base run outcome pass; GOV-003 base tests 5336 run, 1 failed (the expected test); replay 30 records, 27 passed, 0 failed, 3 not replayed.
The first run of the CI check refused by a fault of the check script (it took four ids where it compares three); the script was mended and run again on the same fetched output.
DEF-0117 is closed, and DEF-0269 and DEF-0270 are opened, only by the records commit, after main's CI read at the landed commit ends with mismatches: 0.

## The landing
By D-11570: one push of the four commits to main (10874562330173d2414e194cf1fa8d62f4f7492c to 0408f25fcc69ccf6f7ca54eec2e952e66ebfc1d0), no force, after a dry run and a secret and e-mail scan of each commit, then a guarded fast-forward of the local main. No launched session was running (a process count of 0). `aieos done` does not apply: the task was not launched.

## The CI of main at the landed commit
aieos-checks run 51841114110 and aieos-native run 51841114180: both succeed, mismatches 0 (decided by: decision agent (A41, A51), D-11570; read before these records). Ran 4769 unit, 322 integration and 253 property tests; deterministic_rule: files 363, changed paths 0, findings 0; OPS-003: files 363, findings 0; five lines 'No issues identified.'; conformance base run outcome pass on base 10874562330173d2414e194cf1fa8d62f4f7492c; G0 scope and the GOV-003 base tests printed 'no task', as expected; replay 30 records, 27 passed, 0 failed, 3 not replayed (violation path).

## Slips
None changed anything of the repository or of GitHub beyond the released steps. The stops and slips are on the History page of these records.

## Running totals
Items opened 2 (DEF-0269, DEF-0270), closed as done 1 (DEF-0117), dropped 0; open items 74 (73 before); with 'Blocks v0.1: yes' 7 (9 before: DEF-0117 is closed, and DEF-0101 stays open but no longer blocks v0.1, D-11573 (2)). Accepted limits 14: the list above without L-D, which DEF-0269 carries; batch 32's running total of limits is 14.
DEF-0117 has been open since 2026-11-02, so it was open at each commit that revision 22 of master plan section 6 point (6) (c) names; batches 22 and 23 owe nothing, so its closing counts toward batch 24, whose remaining figure falls from 1 to 0, and owed in all from 132 to 131 (D-11573 (1)). Running totals: first batch 10; second batch 0; older series 2; batch 13 0; batch 14 2; batches 15 to 19 20; batch 22 0; batch 23 0; batch 24 0; batch 25 0; batch 26 18; batch 27 24; batch 28 13; batch 29 16; batch 30 12; batch 31 14; together 131.
