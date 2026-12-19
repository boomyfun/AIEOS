# DEF-0244: text and test points left after TASK-309

- Status: done
- Opened: 2026-12-18 (docs/runs/TASK-309-acceptance.md; the reviews of TASK-309's push 2; D-10890)
- Deferred by: decision agent (A41, A51), D-10890 and D-10893
- Decision group: A (src/aieos_bootstrap/decision_replay.py, resume_inputs.py and resume_log_inputs.py and their tests, class high)
- Blocks v0.1: no (wording and test strength; no wrong result: a copy that lacks a name fails closed, and a copy whose names are of the wrong kind fails later as a generic finding)
- Scheduled in: v0.2 or later (concept section 16): no point is a contract breach, a wrong check result for a committed contract, a lost record, a secret or an owner matter (master plan section 6 point (6) (g))

## What
- (i) The step-4 paragraph of the decision_replay.py module docstring says without condition that on the historical path the two readers are given the record's copy and that "a copy that lacks one fails closed", and the first two LIMITS entries say without condition that on the historical path the readers take the six names of DEF-0221 from the record's copy; both hold only when the default builder is used (production); an injected build_inputs is neither given the copy nor gated (limit (1) of the acceptance; the code texts do not say it).
- (ii) The module docstrings of resume_inputs.py and resume_log_inputs.py show git_inputs(repo, commit, task_id, log, read=None) and log_inputs(repo, commit, task_id, log, read=None) at :4, without engine=None; the contract's D3 named :5 of both, which was left.
- (iii) test_the_default_is_the_present_engine (test_resume_inputs.py) compares the results of no engine, None and resume_check by equality only; it does not pin the default to resume_check, so a default swapped for another module with the six names (for example the copy) would survive; mutant m7 was killed only because base_inputs has no signature_form. A direct check, for example assertIs(resume_inputs._state('r', None)['engine'], resume_check), would kill it.
- (iv) test_an_engine_that_lacks_a_name_fails_closed (test_resume_inputs.py) calls refused(), which accepts any finding, so it does not show that the missing signature_form is the cause.
- (v) The gate of _replay checks presence with hasattr only: a copy whose names exist but are of the wrong kind (for example None, as the test's own stand-in Whole sets them) passes the gate and fails later as a generic finding (for example "git_inputs: an unexpected TypeError", R2 F8), not as the DEF-0221 finding. A copy whose names are callable but wrong is used as is, by design, since the copy is bound by its hash.
File names are of the session scratchpad and are pinned in docs/runs/TASK-309-acceptance.md.

## Why deferred
Found by the two reviews of TASK-309's push 2 after the bytes were pinned, and ruled by D-10890: none is a path that fails open; a push 2b would cost a full cycle (commit, CI, two reviews, acceptance) for wording and test strength. Rule 18 B1 puts a finding that is neither fixed nor an accepted limit into an item.

## Resume when
At the next task contract whose write set holds src/aieos_bootstrap/decision_replay.py, resume_inputs.py or resume_log_inputs.py, or their unit tests.

## Depends on
TASK-309 accepted (done, D-10890). Related: DEF-0221 (done by TASK-309), DEF-0241, DEF-0238.

## Search before opening (rule 19 B5c)
Run read-only at main after the landing over docs/Deferred, ignoring case, with the pattern `_ENGINE_NAMES|lacks a name|hasattr|assertIs|engine=None|INPUT_KEYS does not name|missing-name|the default engine|presence`; the whole output (5 hits) is t309/rec/b5c_t309.txt, pinned in docs/runs/TASK-309-acceptance.md. In items that are done: DEF-0085 :16 (the presence and link stand-ins of a store lookup) and DEF-0205 :14 (the purity denylist, which does not see hasattr). In open items: DEF-0004 :18 and :43 (a signing key with user presence, a trust-boundary point) and DEF-0087 :16 (the presence, link and open steps of the reads table, limits of TASK-067) name other points. Ruling (D-10893): no open item names a point of this item, so none goes under rule 19 B5a (a).

## Log
- 2026-12-18: opened (D-10890, D-10893).
- 2026-12-19 (session a8e50aac; TASK-313 accepted as built, D-10990; landed D-10991 and D-10992; decided by: decision agent (A41, A51), D-10990): closed as done, point by point: (i) step 4 and the first two LIMITS entries of decision_replay.py hold only with the default builder (D1); (ii) the signature lines of resume_inputs.py and resume_log_inputs.py show engine=None (D2); (iii) a test pins the default engine of resume_inputs._state to resume_check (m8); (iv) the stand-in without signature_form gives the exact finding (m15x); (v) the gate of _replay refuses a name of the wrong kind with the DEF-0221 finding, naming it (D3; m1, m2, m2b, m2c); a name of the right kind with wrong contents is used as is, limit (2) of the acceptance. Evidence: docs/runs/TASK-313-acceptance.md (AC1). The points left in the new text are in DEF-0250.
