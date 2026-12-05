# DEF-0128: stale line citations and comments after the pin upgrade of src/aieos_bootstrap/resume_check.py (TASK-122)

- Status: done
- Opened: 2026-11-05 (session 43f86835-8e74-41ad-8a42-ea9e67c52d9b; TASK-122, decision D-5024 C6)
- Deferred by: decision agent (A41, A51), D-5024 (the two entries of this records commit)
- Decision group: A (self-build)
- Blocks v0.1: no (stale citations and comments after the pin upgrade; no behaviour)
- Scheduled in: v0.2 or later (concept section 16)

## What
TASK-122 (L 837f4ec3778ee09b9beabf1d38bcd5b564bf27e8, accepted at D-5016) removed the import line and one blank line from src/aieos_bootstrap/resume_check.py, so every line of that file after line 41 now sits 2 lines higher. These texts were outside the contract's write set and stay as they were, and are now stale:

- src/aieos_bootstrap/claude_code_channel.py:23 cites `resume_check.py:290, :405`, and tests/unit/test_claude_code_channel.py:307 pins the cited text `resume_check.py:290`.
- docs/specs/conformance-files.md:133 cites `resume_check.py:731`, and docs/specs/spec-07-cli-and-zero-friction-path.md:49 cites `resume_check.py:529`.
- .github/workflows/aieos-checks.yml:177 says "Set by revision 6 to the version accepted by decision D-363 (the file at commit 99cd8c5c)" above the pin value that TASK-122 changed; the comment still names the old version's decision.
- tests/integration/test_ci_resume_pin_logic.py: the docstring of test_the_env_line_and_its_comment (:84) begins "TASK-121 AC1 and AC6: the pin line is as before"; the pin line is no longer as before. TASK-122 AC2(c) allowed one wording change in that docstring, and the rest stays.

## Why deferred
The contract of TASK-122 forbade these paths (src/aieos_bootstrap/claude_code_channel.py, tests/unit/test_claude_code_channel.py, the whole docs folder) and allowed in the workflow only the two value lines; a comment is not a value line. The test tests/unit/test_claude_code_channel.py pins the cited text `resume_check.py:290`, so changing that citation is a change of a test as well.

## Resume when
A task whose write set covers these files changes the citations and the comments, reading the new line numbers from the then-current file (they are not stated here, so that this entry does not become stale in its turn), and records the change; the part under docs/specs follows that spec's own change rule.

## Depends on
TASK-122; DEF-0129 for the workflow file (the same file changes there under A66, each change its own decision).

## Log
- 2026-11-05: opened (session 43f86835), in the records commit of TASK-122 (decision D-5024 C6).
- 2026-11-06 (session 43f86835): the docstring of test_the_previous_value_line_and_the_two_pins says the previous value Q is 64 lowercase hex digits; since TASK-123 the workflow value is empty and the test checks only the constant OLD_PIN (found by the TASK-123 way-2 reviews, decision D-5053; the contract keeps that line byte for byte, so the stale statement is recorded here and the status stays open).
- 2026-11-06 (session ce14b08a; triage decision D-5143 C3, pass E decision D-5258): read in full; the Resume-when event (a task whose write set covers these files) is not met; the workflow comment part goes with the CI workflow revision task, the citations in claude_code_channel.py and its test with the Claude Code hook fix task's next change of those files. State: open; Blocks v0.1: no (stale citations and comments after the pin upgrade; no behaviour); Scheduled in: M8, the CI workflow revision task (each change its own A66 decision), before the M8 exit review.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): moved to "v0.2 or later (concept section 16)" under master plan section 6 point (6) (f): the item names no concrete wrong result of the kind of point (6) (a). Status and Resume when unchanged.
- 2026-11-27 (session 228f426b; closure pass 2 of the deferred items, D-7443, D-7485; decided by: decision agent (A41, A51), D-7485): a correction of line citations, read at 96f2a658: the citation of resume_check.py:529 is at spec-07-cli-and-zero-friction-path.md :60 (the item says :49); the workflow comment "Set by revision 6 to the version accepted by decision D-363" is at aieos-checks.yml :217 (the item says :177); the other cited lines read as the item states. Status and schedule unchanged by this line.
- 2026-12-01 (session bd47a24b; TASK-187, D-8136 C4, D-8148 C8, D-8151): two more stale texts, read at 6348caede6a5afb16a9b9b31e55aadce7f58ff25: .github/workflows/aieos-checks.yml :174 and :700-:701 still call the engine's second hashing (B2, DEF-0138 item 7) open, though the command-line entry now hashes the compiled bytes; src/aieos_bootstrap/decision_replay.py :9 gives the signature of main without watch=False. The workflow comments go with the CI workflow revision task; the docstring with the next change of that module. Status and schedule unchanged.
- 2026-12-05 (session 3f15befe; TASK-218, D-8976 C2; decided by: decision agent (A41, A51), D-8976 and the decision that approves this records commit): two more stale texts at e52bdbd4f11b2c259ca8b9f993d78eb9e015946e: the comment of the step "GOV-003 base tests (failing tests are reported only)" in .github/workflows/aieos-checks.yml still says it exits 0 when tests ran, although since revision 43 a group that did not run ends it with 1; the module docstring of tests/integration/test_ci_step_forms.py says it tests three step forms and does not name the Collect step. The workflow comment goes with the next workflow revision, the docstring with the next change of that module. Status and schedule unchanged.
- 2026-12-05 (session 3f15befe; the read of DEF-0168; decided by: decision agent (A41, A51), D-8989 and the decision that approves this records commit): one more stale text at 75d08a750e5b828a0bf4c9bd3dece6f588e34d30: the comment of the step "GOV-003 evaluator lists equal" (.github/workflows/aieos-checks.yml :659-661) says that the governor reads the list from the base's workflow; the reader through scope_reconcile.evaluator_from_workflow is the scope-drift caller, not the governor. It goes with the next workflow revision. Status and schedule unchanged.
- 2026-12-05 (session 3f15befe; TASK-221, commit bb96508bed6aecdf8048111f42ff6c8cc6ff9b10, docs/runs/TASK-221-acceptance.md; decided by: decision agent (A41, A51, A66), D-9019 and D-9028): closed, done. The texts this item and its Log name are corrected: comments of aieos-checks.yml (revision 44, comments only), docstrings of two test modules and of decision_replay.py, the citation and its test string of claude_code_channel.py, and the citations of conformance-files.md (revision 15) and specification 7 (revision 22). The Log's ":700-:701" was the replay step's comment at the base and is corrected; its ":174" stays as history in revision 21's paragraph of the workflow header, which revision 44 supersedes (D-9019).
