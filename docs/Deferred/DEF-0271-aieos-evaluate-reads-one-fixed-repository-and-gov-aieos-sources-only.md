# DEF-0271: aieos evaluate reads one fixed repository and gov-AIEOS's sources only

- Status: open
- Opened: 2026-12-28
- Deferred by: decision agent (A41, A51), D-11795 (7) and D-11796 (4)
- Blocks v0.1: no (the master plan measures v0.1 on the self-build, docs/plan/master-plan.md:17-18, and says at :143 that it does not cover AIEOS projects; the limit fails closed: for another repository no CI answer of that repository can be read, so `CI_CLASS_VERIFIED` is never `PASS` and no automatic acceptance follows (by reading, not run))
- Scheduled in: v0.2 or later (concept section 16), a candidate for the first work of v0.2: only the self-build can be evaluated, a limit that the exit review tells the owner

## What
`ci_read.py` reads one fixed GitHub repository, and `aieos evaluate` loads the sources of gov-AIEOS only (specification 7 section 3: "a product project's sources are not specified here"). So for another project the evaluation cannot be run as built.

This item takes over from DEF-0030 two points: a product project's source of the policy (D-11452 (7)), and the scope claims of a project whose approver is a person, which have no class that closes them (D-11646; DM row A96).

If this is not done: the features that rest on the evaluation, autonomy L2 among them, work for gov-AIEOS alone.

## Why deferred
It needs the design of a product project's sources, which no specification states.

## Resume when
The first task that specifies a product project's sources, or the M8 exit review.

## Depends on
DEF-0132. Related: DEF-0030.

## Log
- 2026-12-28 (session a8e50aac; decided by: decision agent (A41, A51), D-11795 (7) and D-11796 (4)): opened. Searches of docs/Deferred run before it: the pattern "(ci_read|evaluat)...(product project|another repository|one repository|fixed repository)" in either order and the pattern "gov-AIEOS's sources|sources of gov-AIEOS|product project's sources|sources.*product project" matched nothing; "ci_read|product project's sources|for a product project" matched DEF-0051 (done) and DEF-0115 (another subject). DEF-0030 holds the two points named under What in the words "a product project's source of the policy", which these patterns did not find.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11884 (3) and D-11894): read whole for the M8 exit review; "Scheduled in" is changed (it read "the M8 exit review, which gives it its state and tells the owner the limit in plain words"). Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11903 (3) and D-11909): a new finding: another project stops already at its first start, not only at the evaluation. The risk rules are read from `docs/specs/risk-rules-gov-aieos.md` (`scope_reconcile.py` :103), so with that file absent every intent becomes a drafting task, and the inputs of the Resume Check are refused ("docs/specs/risk-rules-gov-aieos.md: docs is missing"). Fixed in the same way are the paths of the constitution (`base_inputs.py` :86), the workflow, the decision matrix and the evaluation policy, and the launcher reads `src/aieos_bootstrap/resume_check.py` in the project itself (`launcher.py` :426 and :718). Shown by a trial on a made-up project without a launch: init, run and approve worked, the inputs of the check were refused; the paths of the evaluation are by reading only. For the risk rules a rule exists and is not built: specification 7 :30 says that a product project's rules are those of its own `project.yaml`. Status, Blocks v0.1 and Resume when are unchanged.
- 2026-12-29 (session 4f6b121c; decided by: decision agent (A41, A51), D-11913 (3)): a new finding of the reading for the plan of v0.2 (`docs/plan/v0.2-plan.md` section 2, F6; by reading, nothing was run): the start of a session is bound to one computer. `claude_starter.py` :35 to :45 holds the program, the settings file and the tool file as fixed paths, and AIEOS's own code is loaded from one fixed folder, so AIEOS installed on another computer cannot launch a session. Piece B of that plan takes it with the fixed paths named above. Status and Blocks v0.1 are unchanged.
