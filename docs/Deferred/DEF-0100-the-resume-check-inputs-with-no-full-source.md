# DEF-0100: the Resume Check inputs with no full source, for specification 3's next revision

- Status: open
- Opened: 2026-10-24 (session 3797498a; TASK-088's contract, decisions D-2582 and D-2584)
- Deferred by: decision agent (A41, A51), D-2582 ruling 1 (TASK-088 reads every input whose source exists today and
  gives a stated value for the rest; the rest is carried here).
- Decision group: A (specification 3's next revision is its own decision; nothing here changes a specification).
- Blocks v0.1: no (D-10542: the wrong result verified on 2026-12-12, check 8 passed and CONTINUE on a budget form that cannot be parsed, now gives an error record (TASK-294, AC2, AC7 and the CI of 86b97ef5); the points left have stated values, the three unreported budgets are named uncovered, and the observed_read_set point is tied to P-LOC)
- Scheduled in: v0.2 or later (concept section 16), as stated values with no wrong result named; the observed read-set waits for the owner's P-LOC measurement and is shown at the M8 exit review

## What
TASK-088's resume_log_inputs.log_inputs gives these inputs a stated value, not a read one:
- dependencies' stale_evidence: read as true when the log holds an evidence.stale event of the dependency after its
  last task.done (TASK-088's reading); specification 3 and conformance-files.md section 9 (:94) do not fix its
  meaning, and the Resume Check checks it for form only (resume_check.py :245-250); an evidence.stale with no
  task_id (records.py :675) is never counted.
- budget_use for tokens, wall_time and human_attention: reported false (used 0), since no source reads a runtime's
  reports (specification 5); the Resume Check names each as uncovered (resume_check.py :648-650).
- budget_use's retries: used is read (the count of specification 1 section 5.1), but the contract's limit is a str
  (base_inputs.py :17 keeps values as strs), so check 8 gives "a form that cannot be parsed" for retries
  (resume_check.py :652-655; rv85b N11, disp85 row 17).
- articles' scope: each article's prose scope given as a str, running from "Scope: " to the first ". " or the line's
  end, since constitution.md states scope in prose, not as paths or components (constitution.md :30, :35); a scope
  that is not a mapping makes every article whose applicability is null or names the task's task_type applicable
  (resume_check.py :443-447, :425-426; specification 3 :45), a departure from conformance-files.md section 9's {paths,
  components} form, kept until specification 3's next revision (a null scope would leave an unlisted article out,
  :421-424).
- risk_rules' component_tags rules: given as their TAGS_MATCH entry's paths (src/** and tests/**), the risk rules'
  point 3 reading (risk-rules-gov-aieos.md :18), kept until the architecture names components (D-2602 C1).
- intent_current: each entity read as a file path and its version as the SHA-256 of the file (the self-build's
  contracts' form, not specification 1's "id and version"); an entity that is not a path in form, a non-UTF-8 or
  over-size file fails the call; an entity deeper than base_files.MAX_DEPTH whose folder is not listed gives null.
- check 8: with three budgets unreported and the retries limit a str, check 8 is inert for every budget of the
  self-build (its fail-closed backstop, specification 3 :47, never fires).
- the whole-call failures: a symbolic link, a submodule or an out-of-form name under a listed folder, and the
  repository read at one moment; an intent entity at the repository root lists the whole tree (base_inputs.py
  :415-418), so one such entry anywhere fails the call.
- articles' violated: null for every article at an unevaluated commit (no check result exists before CI); the
  Resume Check names each applicable one as uncovered (resume_check.py :624-625).
- observed_read_set: null by rule while no runtime's tier is measured (read_set_record.py :38-43; C6, P-LOC).

## Why deferred
D-2582 ruling 1: each needs a source or a reading that a specification revision fixes, or a change to resume_check
(TASK-008's code), which is not a readers task's.

## Resume when
At specification 3's next revision, or a task that changes resume_check's budget parse; this item closes when each
point above is read from a fixed source or ruled by that revision's decision.

## Depends on
TASK-085 and TASK-088 (the readers), TASK-008 (resume_check); specification 3 sections 1, 2 and 9;
conformance-files.md section 9; DEF-0097 (open; it closes at TASK-086's records).

## Log
- 2026-10-24: opened (session 3797498a; decisions D-2582, D-2584).
- 2026-10-24: written with TASK-088's records (decision D-2662).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass C decisions D-5257 and D-5258): read in full; git log of resume_check.py since 2026-10-24 printed one commit, 837f4ec (TASK-122, import and pins only), so its second event (a task changing the budget parse) is not met; specification 3 has no revision after 6, and revision 6 (D-3604) is citation only, so its first event (specification 3's next revision) passed without fixing any of the ten points; the observed_read_set point is tied to P-LOC (an owner measurement) and cannot be closed by that task. State: open; Blocks v0.1: no (the inputs have stated values; check 8 is inert but its fail-closed backstop is stated; no failure is known); Scheduled in: M8, a specification 3 revision task, after the first real run and before the M8 exit review.
- 2026-12-12 (session a8e50aac; entry under master plan section 6 point (6) (a), rule 19 B5a (a) and (c); decisions D-10250 and D-10254): verified by run (t286b/repro_A4.py): REPRO A4: WRONG decision CONTINUE; check 8 status passed with detail 'every reported budget use is within its limit'; uncovered ['budget tokens: a form that cannot be parsed', 'read-set: no observed source, the effective read-set is an estimate']. Check 8 of the Resume Check, a check of the product, gives 'passed' and the decision CONTINUE when a budget's form cannot be parsed (in the run, tokens; for the self-build, retries, :19-21 above) and the observed read-set is null: the unparseable form and the null read-set are only uncovered notes (resume_check.py :638-666); so check 8 and the read-set freshness are inert for every budget of the self-build and a wrong change can pass them. The reason of the earlier Blocks line ('check 8 is inert but its fail-closed backstop is stated') no longer holds: the run shows no fail-closed backstop. Blocks v0.1 changes from no to yes (rule 19 B5a (c)); the fix is a contract ahead of other clean-up and product contracts unless the decision agent records why not (D-10254 ruled the class).
- 2026-12-13 (session a8e50aac; TASK-291 accepted as built, D-10494; landed D-10496; decided by: decision agent (A41, A51), D-10494, D-10497): the historical-engine loader exists (TASK-291; DEF-0210 closed as done), which D-10442 names as the only route of the fix of point A4. A4 as described in the entry of 2026-12-12 (a change of check 8, resume_check.py :638-666) need not change any helper that the readers call (resume_check.matches, direct_imports, signature_form, INPUT_KEYS), so the loader serves it unless its task changes one of them (DEF-0221); its task carries the A4 work list of DEF-0221 (the real-record test that gives no historical value, and the workflow comment that becomes false when the pin changes). The A4 fix itself, a change of resume_check.py with the pinned-engine upgrade, is its own later task. Status open and 'Blocks v0.1: yes' unchanged.
- 2026-12-14 (session a8e50aac; TASK-294 accepted as built, D-10542; landed D-10546, main at the tip 86b97ef5c0105b348464f41058d76cbc505a93f9; decided by: decision agent (A41, A51), D-10542, D-10549): the retries point (:19-21 above) and the check 8 point (:33-34 above) are done by TASK-294 (point A4, rule 19 B5a (c); design D1 to D8 of D-10499): a contract's retries limit given as an int or as a text 0|[1-9][0-9]* is read; every limit and every reported use of a listed budget is parsed; a limit, a budget name or a reported use that cannot be parsed gives a record with decision null and error; and check 8 compares the parsed numbers. The input of the run of 2026-12-12 (a tokens limit 1m with the reported use abc) now gives error (a test of AC2; AC7 and the CI of the tip). Left for the next revisions of the specifications: the error for a reported use whose form cannot be parsed is a reading of specification 3 :86, for specification 3's next revision; F1: _amount still reads 'd', unit-less ints and leading zeros for tokens, wall_time and human_attention, which specification 2 :111 does not allow (its value syntax is "proposed"), for specification 2's next revision; F4 (b): the governor reads the retries limit as a text of 1 to 3 digits at most 100 (src/aieos_bootstrap/eval_inputs.py :79, :180-185), while the Resume Check also accepts an int and a text of any length; both refuse what they do not read, so neither fails open. 'Blocks v0.1' changes from yes to no (D-10542); the earlier line read: "yes (rule 19 B5a (c), 2026-12-12, D-10254: check 8 gives 'passed' and CONTINUE when a budget's form cannot be parsed and the observed read-set is null, verified by run; see the Log entry of 2026-12-12)". The other points keep their stated values, the three unreported budgets are named uncovered, and observed_read_set stays tied to P-LOC; the item stays open for them.
- 2026-12-27 (session a8e50aac; TASK-357; decided by: decision agent (A41, A51), D-11691): the sentence of this item on intent_current (a file path and the SHA-256 of the file) holds for path keys only; for an id key it is the version in the file the id names (resume_log_inputs.py). The points stay for specification 3's next revision. Status unchanged.
- 2026-12-28 (session 4f6b121c; decided by: decision agent (A41, A51), D-11831): the schedule is changed: the values are stated and no wrong result is named; the observed read-set waits for a measurement of the owner. No new finding; the item stays open.
- 2026-12-31 (session 4f6b121c; TASK-388, docs/runs/TASK-388-acceptance.md; decided by: decision agent (A41, A51), D-12088 and D-12098; landed at D-12099): done in part: in every project but gov-AIEOS a symbolic link, a submodule or a name out of form under a listed folder no longer fails the whole call; each is listed as one path. A name that is not UTF-8 still does. For gov-AIEOS the strict reading stays, as meant: it holds no such entry. "Specification 3's next revision" has come several times and is no date, so each point that is left gets the task that needs it. The three budgets that nobody reports (tokens, time, a person's attention): piece D, whose row in the plan names this item and holds the amount and the stop; the launched sessions of piece C are only the first source. The rules by component: TASK-389, where a project names its parts and whose contract takes it or says why not. The scope of an article in prose: no task needs it, since another project gives paths or none since TASK-385 (project_constitution.py :6 and :7) and only gov-AIEOS has prose. The meaning of stale evidence of a dependency, an intent read as a file, what an article's violation is at an unevaluated commit, and the reading of the repository at one moment: no task of the plan of v0.2 needs a change of them; each has its stated value. The observed read-set: DEF-0090 and a measurement of the owner. Status and Blocks v0.1 are unchanged.
- 2027-01-01 (session 4f6b121c; decided by: decision agent (A41, A51), D-12161): the rules by component: TASK-389 takes them in the form that specification 2 section 7.3 (revision 70) gives: a project marks a part with auth, payments or crypto, and the part is at least high. A rule by component_tags or touches in the risk rules of another project stays refused, and for gov-AIEOS the stated value stays. Not built. Status and Blocks v0.1 are unchanged.
- 2027-01-02 (session 4f6b121c; TASK-398, docs/runs/TASK-398-acceptance.md; decided by: decision agent (A41, A51), D-12190; landed at D-12191): the rules by component are done in the form of specification 2 section 7.3: a project marks a part with auth, payments or crypto, and each file of the part is at least high for aieos run and for a start. Built and tried on made-up projects. A rule by component_tags or touches in the risk rules of another project stays refused, and for gov-AIEOS the stated value stays. The evaluation does not read a mark yet (DEF-0271, task 6). The other points are as in the entry on TASK-388. Status and Blocks v0.1 are unchanged.
