"""The bootstrap's command-line entry point and its commands, tasks, end, status, init, launch, approve, edit, reject,
import, run and evaluate, decision record, main-run, scope-review, readopt and store (tasks TASK-091,
TASK-092, TASK-093, TASK-095, TASK-094, TASK-096, TASK-097,
TASK-098, TASK-162 and TASK-204; specification 7 revision 4, section 3 :26, :28, :29, :30, :31, :32, :33-35; section 4;
section 5 :45, :48; section 10 points 4, 5, 6, 10, 11 and 15; specification 7 revision 14, section 3 :37-:46; specification 7
revision 20, section 3).

decision record (task TASK-204; DEF-0171; specification 7 revision 20 section 3): argv is decision, record, the task,
--root, --id, --file, --model, --session and --line (a positive integer of at most 18 digits), each once, and --json;
any other flag, --fencing-token among them, is a usage error (exit 2), as is a value beginning "--". It refuses (exit 1)
inside a runtime, before it reads the file; reads the whole file, then refuses one over DECISION_FILE_CAP bytes (a
device or a pipe may never return, as for --reviews); and calls held_decision_record.record once. An exception raised
after the writer's line was written (its read-back) gives exit 1 although the record may be in the log; a retry then
answers repeated.

scope-review (task TASK-354; DEF-0030; specification 4 section 7 item 2): argv is scope-review, the reviewed commit
(40 or 64 lowercase hex characters), --root, --repo and, at most once each, --by (a decision id) and --json; any other
flag, --class among them, is a usage error. It refuses (exit 1) inside a runtime; else it calls scope_review.review
once with the clock's time. Without --by it lists the open claims up to the commit and writes nothing; with --by it
lists them and records the review on the caller's word (the decision id is not looked up). A refusal (exit 1) may
follow an append: a retry then answers as the log stands.

readopt (task TASK-369; DEF-0235; specification 7 revision 46 section 3): argv is readopt, --root and, at most once
each, --adopt (64 lowercase hex characters, the SHA-256 of the event log) and --json; any other flag is a usage error.
It refuses (exit 1) inside a runtime, with --adopt or without. Without --adopt it prints what startup.readopt_view
gives (of a missing store, a missing row or a damaged log only that, as one finding with exit 1) and writes nothing;
with it it calls startup.readopt once with the clock's time, the recorder READOPT_RECORDER and that value as expected.
A refusal with reason "store" may follow the append of the act's record, which its
finding then says; the log is then another one, and a repeat needs its SHA-256. An output that cannot be written gives
exit 1 although the adoption stands.

accept (task TASK-242; DEF-0176; specification 7 revision 24 section 3): argv is accept, the task, --root, --by (a
decision id of ASCII letters, digits and "-"), each once, --open any number of times, and --json; any other flag,
--fencing-token and --class among them, is a usage error (exit 2). --open <item>=<reason> (task TASK-370; DM A83) says
why an open deferred item that the task touches stays open: it is split at the first "=", the item is "DEF-" and digits,
the reason is not empty and does not begin with "--", else exit 2; the recorder refuses (exit 1) unless the items named
are exactly those touched. It records, on the caller's word, an acceptance by the decision agent of a
task in IN_REVIEW (the log cannot show that the named decision accepted it) and offers no class for a person's.
It refuses (exit 1) inside a runtime; else it calls held_acceptance_record.record once with the clock's time,
whose refusals it prints. Exit 0 says the record was written, not that the task was accepted: an evaluation decides that.
An exception raised after the writer's line was written gives exit 1 although the record may be in the log; a retry then
answers repeated.

done (task TASK-312; DEF-0119; specification 7 revision 33 section 3): argv is done, the task, --root and --json, each
once; any other flag, --fencing-token, --by and --class among them, is a usage error (exit 2). It refuses (exit 1)
inside a runtime; else it calls done.done once with the clock's time, the recorder DONE_RECORDER, no event id, so
that done.done derives the id from the task and the acceptance record, and landed, a check that the accepted commit is
on the first-parent line of refs/heads/main of the repository that holds root (_landed; task TASK-334; DEF-0260; at
most DONE_WALK_MAX commits compared; a Git error refuses; a refs/replace entry there is honoured). A done or a
duplicate answer gives exit 0 and one line, or
one JSON line; a refusal gives exit 1 with its reason and findings; an answer out of form, or a raise in the clock or
in done.done, gives exit 1 and one finding. An exception raised after the writer's line was written gives exit 1
although the event may be in the log; a retry then answers duplicate only when the log then holds that line and passes
records.check_log, and otherwise its answer depends on the log (done.py's limits).

defer (task TASK-263; DEF-0158; specification 7 revision 26 section 3): argv is defer and one of the sub-commands open,
limit, drop, close or list, then that sub-command's own flags. This module does not parse them: before its own parse,
main's _run hands argv[1:], the environment and the clock to defer_command.run once, and the answer of that function,
its exit code and its text, is the answer; a wrong form is exit 2 and defer_command.USAGE (not cli.USAGE), and the
refusal inside a runtime of the four writing sub-commands is defer_command's. An exception of the call gives exit 1 and
"cli: a step raised <type>". USAGE lists the five forms, and COMMANDS holds defer before import.

What it does:
- It is run as ``python -m aieos_bootstrap.cli <command> [flags]``; the installed name is open (specification 7 :26),
  and "aieos <command>" in texts means that run form. ``main(argv, stdout, environ, clock, starter=None)`` returns 0,
  1 or 2 and never raises: every Exception is caught; KeyboardInterrupt and SystemExit are not. os.environ is read only
  in the entry line, which passes the starter of src/aieos_runtime.
- Its own parser, not argparse: argv is exactly a list of str; argv[0] is a command of COMMANDS, tasks, end, status,
  init, launch, approve, edit, reject, import, run or evaluate, or decision (decision record, below) or accept (above); end takes its
  session as argv[1], and launch, approve, edit, reject, import, run and evaluate their task as argv[1]; run takes its intent as argv[2] (a non-empty value not beginning
  "--"); the flags are --root <path> (required, once, a non-empty value not beginning "--") and --json (optional,
  once); approve, edit and reject also take --class and --by (each required, once) and edit --note (required, once,
  edit only); run also takes --class and --by (each required, once), --write <path> (any number of times),
  --trace <path> (any number of times, task TASK-163) and
  --owner-kept-act false (optional, once, only with --class decision_agent: the caller's statement that the task's
  contract ends owner_kept_act: false); evaluate also takes --repo <path> (required, once) and
  --reviews <path> (optional, once; task TASK-166); accept takes its task as argv[1] and also takes
  --by <decision id> (required, once), --open <item>=<reason> (any number of times, task TASK-370) and no --class
  (task TASK-244). done is also a command of COMMANDS (above): it
  takes its task as argv[1] and only --root and --json (task TASK-312). main-run takes a run id as argv[1], --root and
  --repo (each required, once) and --json (task TASK-349). scope-review takes the flags named above (task TASK-354).
  readopt, a command of COMMANDS with no positional argument, takes exactly --root, --adopt and --json, as named above
  (task TASK-369), and store, another, exactly --root and --json (task TASK-388).
  Anything else gives exit 2 and USAGE, with neither the clock nor a command's callee called.
- tasks calls the clock once, then execution.list_tasks(root, now) once, looked up at each call. A list gives exit 0
  and one line "<task> <state> <contract_hash> lease=<lease>" per item (or "no task may be taken"), or under --json
  one JSON line; findings give exit 1 and one "finding: <text>" line each (or one JSON line), list_tasks' str findings
  printed as given, and "tasks: list_tasks gave no finding" when none is left; an answer out of form gives the finding
  "tasks: list_tasks gave an answer out of form"; a raise in the clock or list_tasks gives "tasks: a step raised
  <type>". _render makes the lines of an answer; _findings, a separate fixed function, makes every finding. A raise in
  the parser or in _render gives exit 1 and "cli: a step raised <type>". The whole output is written by one
  stdout.write call, then flush when the sink has one; a write or a flush that raises gives exit 1.
- tasks writes nothing: it reads the log and the store through list_tasks' readers (whose held_leases takes the
  store's write lock for its read, changing no content).
- end <session> (task TASK-092) ends a crashed session from outside the runtime through launcher.end_outside: the
  session must fully match SESSION (mcp_server._SESSION's pattern), not be "." or "..", and not begin with "-". After
  the parse, it is refused inside a runtime: in_runtime(environ) true gives exit 1 and the one finding "end: refused
  inside a runtime (spec 7 :34)", with neither the clock nor end_outside called; else the clock once, then
  launcher.end_outside(root, session, now, RECORDER) once, looked up at each call. "done" gives exit 0 and the lines
  "record: <line>", then "released: <task>" (or "ended, no lease released"), then "finding: <text>", or under --json
  one JSON line of findings, records and released; "refused" gives exit 1 and the findings "end: <reason>", the record
  lines and end_outside's findings; an answer out of form gives "end: end_outside gave an answer out of form"; a raise
  in the clock or end_outside gives "end: a step raised <type>". end writes the core's store and log through the
  writer; it starts no process.
- status (task TASK-093; specification 7 :31), ``aieos status``, gives the project's status through
  execution.status_report: the clock once, then execution.status_report(root, now) once, looked up at each call; it
  does not call in_runtime (spec 7 :34 names only end and launch). An answer gives exit 0 and the lines "progress:
  <task> <state>" per approved task, " stale" added when its stale_evidence is true (or "progress: no approved task"),
  then "drift: not available", "waiting for approval: not available" and "requirements lacking assurance: not
  available", or under --json one JSON line; findings give exit 1 and one "finding: <text>" line each, status_report's
  str findings printed as given, and "status: status_report gave no finding" when none is left; an answer out of form,
  its types checked exactly, gives "status: status_report gave an answer out of form"; a raise in the clock or
  status_report gives "status: a step raised <type>", and a raise in _render_status "cli: a step raised <type>".
  status writes nothing: status_report reads the log once and reads no store. Since task TASK-264 (specification 7 :54,
  :58) an answer also holds the key deferred, exactly the seven counts of deferred items, each an int of 0 or more,
  and the text form adds three lines after the three "not available" lines: the numbers, then "release: not ready (N
  blocking items open)" when N is not 0, or "release: no blocking item is open" (not a statement that a release is
  ready), then the line that says the numbers are counted from the event log only; under --json the one line gains the
  key deferred and no release key. The findings of the deferred reader are not printed (see aieos defer list).
  Since task TASK-276 (specification 7 :58) the text form ends with the flow lines of status_flow.flow_lines, after the
  log-only line: the log is read a second time (execution.log_events), and only when it holds an accepted task HEAD is
  resolved and flow_limit.read_flow_limit read; the lines are "flow: limit exceeded (...)", "flow: so far (...)" and
  one "flow: finding: ..." per finding; a complete batch not exceeded and a log with no acceptance print nothing. Limits:
  --json holds no flow and starts no git process; an append between the two reads shows only in the flow lines; a
  second read that gives findings prints nothing about the flow; HEAD is that of the repository that encloses the root;
  the exit code is never changed.
- init (task TASK-095; specification 7 :28), ``aieos init``, creates the folders of the project-state layout the
  owner settled, through launcher.init_project, which calls the writer. After the parse it is refused inside a
  runtime: in_runtime(environ) true gives exit 1 and the one finding INIT_RUNTIME_REFUSAL, with init_project not
  called (stricter than spec 7 :34, since init writes); else launcher.init_project(root) once, looked up at each call;
  it calls no clock. "done" gives exit 0 and one line "created: <path>" per folder, or under --json one JSON line of
  created and findings; "refused" gives exit 1 and the findings "init: <reason>" then init_project's findings; an
  answer out of form, its types checked exactly, gives "init: init_project gave an answer out of form"; a raise in
  init_project gives "init: a step raised <type>", and a raise in _render_init "cli: a step raised <type>". init
  creates folders only, through the writer, and is refused where a project-state directory exists.
- store (task TASK-388), ``aieos store``, makes the local store that every start needs: store_command.run(root, as_json,
  environ) gives the exit code and the output, its refusal inside a runtime among them; its docstring says the rest.
- launch <task> (task TASK-094; specification 7 :34-35), ``aieos launch``, launches a session for the task from
  outside the runtime through launcher.launch_outside; the task must fully match TASK. After the parse it is refused
  inside a runtime: in_runtime(environ) true gives exit 1 and the one finding LAUNCH_RUNTIME_REFUSAL; else, with no
  starter (main's starter is None, as in a test; the entry line passes the starter of src/aieos_runtime), it gives exit
  1 and the one finding NO_STARTER, no runtime starter given to main (the entry line always passes the starter of
  src/aieos_runtime, so this is the case of a test), with neither the clock nor launch_outside called;
  else
  launcher.launch_outside(root, task, clock, starter) once, looked up at each call. "done" gives exit 0 and the lines
  "session: <id>", "run: returned", "end: done" and "handoff: <written or none>", then "finding: <text>" per finding,
  or under --json one JSON line of session_id and findings; "not granted" and "refused" give exit 1 and the findings
  "launch: <result> <reason>" then the answer's findings; an answer out of form, its types checked exactly, gives
  LAUNCH_OUT_OF_FORM; a raise in launch_outside gives "launch: a step raised <type>", and a raise in _render_launch
  "cli: a step raised <type>". As shipped, the entry line passes the starter of src/aieos_runtime, which starts the
  pinned runtime; who decides each real launch, and the first real run, is set by specification 7 :35. The entry line
  also passes capture and restore (task TASK-148), the two functions of src/aieos_runtime.task_capture; launch hands
  them to launcher.launch_outside as keywords only when both are given, and then the session's changes are captured on
  refs/heads/task/<id> and submitted before the session's end (the capture step is capture_submit's). The entry line
  also passes requested_model, the MODEL of that starter (task TASK-206); launch hands it to launch_outside only with
  capture and restore, and the submission records it. The entry line also passes work_order,
  mcp_server.work_order_for_tree(claude_starter.MCP_TREE) (tasks TASK-329 and TASK-339; DEF-0142, DEF-0258); launch
  hands it to launch_outside whenever it is given, with or without capture and restore, and launch_outside starts no
  session whose Work Order cannot be made, is too long, or was measured in another source tree than the one the
  session's server loads. run and import write no contract when the local store cannot be read (task TASK-339;
  DEF-0257).
- approve <task>, edit <task> and reject <task> (task TASK-096; specification 7 section 4, specification 1 section
  12), ``aieos approve``, ``aieos edit`` and ``aieos reject``, record an approval, an edit note or a rejection of the
  task's drafted contract version through launcher.approval_act, which writes through the writer. --class is
  decision_agent or human_authority, with no default, and --by the decision id or the person's name; the class and the
  name are the caller's statement, not checked. After the parse each is refused inside a runtime: in_runtime(environ)
  true gives exit 1 and the one finding APPROVAL_RUNTIME_REFUSAL filled with the command; else
  launcher.approval_act(root, task, act, class, by, note, clock) once, looked up at each call. "done" gives exit 0 and
  the lines "record: <id>" and "event: <id> <appended or duplicate>" per event, then "finding: <text>" per finding, or
  under --json one JSON line of record_id, event_ids, appends and findings; "refused" gives exit 1 and the findings
  "<command>: refused <reason>" then the answer's findings, its record_id and event ids not printed; an answer out of
  form, its types checked exactly, gives "<command>: approval_act gave an answer out of form"; a raise in approval_act
  gives "<command>: a step raised <type>", and a raise in _render_approval "cli: a step raised <type>". approve writes a
  contract-kind approval and task.approved; it writes nothing the governor counts at acceptance. Since task TASK-277
  (specification 7 :58) approve's "done" answer, and no other answer or command, ends its findings with the line
  "flow: limit exceeded (rise R in the last batch of B accepted tasks, limit L)" when the limit is exceeded: the log is
  read a second time (execution.log_events) after approval_act; only when it holds an accepted task, HEAD is resolved
  and flow_limit.read_flow_limit read, and the line is added to the answer's findings (the text form prints it as
  "finding: flow: ...", the JSON line has the same string in findings, its keys are unchanged); the so-far line, the
  reader's finding and any "not computed" case are not shown, a raise or a failed second read adds nothing, and no exit
  code changes. Limits: an append between the two reads shows only in the line (approve's own two appends are neither
  an acceptance); the limit is read at HEAD of the repository that encloses the root; up to four git processes start,
  also under --json, after the records are written; the line is about the whole log, not the task approved.
- import <task> (task TASK-097; specification 7 section 3 :29), ``aieos import``, makes and records a drafting task
  through launcher.import_task, which fills a fixed template with the task and HEAD, writes the contract through the
  writer and appends task.drafted; it drafts nothing: reading the repository and drafting the proposals are a
  launched session's. After the parse it is refused inside a runtime: in_runtime(environ) true gives exit
  1 and the one finding IMPORT_RUNTIME_REFUSAL; else launcher.import_task(root, task, clock) once, looked up at each
  call. "done" gives exit 0 and the lines "contract: <path> <hash>" and "event: <id> <appended or duplicate>", then
  "finding: <text>" per finding, or under --json one JSON line of path, contract_hash, event_id, append and findings;
  "refused" gives exit 1 and the findings "import: refused <reason>" then the answer's findings; an answer out of form,
  its types checked exactly, gives IMPORT_OUT_OF_FORM; a raise in import_task gives "import: a step raised <type>",
  and a raise in _render_import "cli: a step raised <type>". Its use on a real project is not decided by this text.
- evaluate <task> (task TASK-162; specification 7 section 3 :37-:46), ``aieos evaluate``, evaluates one submitted
  task through evaluate_command.evaluate. After the parse it is refused inside a runtime: in_runtime(environ) true
  gives exit 1 and the one finding EVALUATE_RUNTIME_REFUSAL, before standard input is read and before the clock.
  Else stdin.buffer.read(STDIN_CAP + 1) is called once: a stdin that is None or has no buffer, an access or a read
  that raises, a value that is not bytes, more than STDIN_CAP bytes (64 MiB) or bytes that are not UTF-8 give exit 1
  and the one finding STDIN_REFUSAL; the text is the CI data. With --reviews (task TASK-166) pathlib's read_bytes
  then reads that path once: any Exception of the read, a value that is not bytes, more than REVIEWS_CAP bytes
  (1 MiB) or bytes that are not UTF-8 give exit 1 and the one finding REVIEWS_REFUSAL, with neither the clock nor
  evaluate called; a byte-order mark is kept, and the maker then refuses the text. Then the clock once, then
  evaluate(root, repo, task, text, EVALUATE_RECORDER, now) once, looked up at each call, with the keyword
  reviews_text, the text of the reviews file, only when --reviews was given. "evaluated" and "duplicate" with a decision that is
  not None give exit 0; "refused", and an answer whose decision is None (the governor's error record: appended, but
  no decision), give exit 1; an answer out of form, its types checked exactly, gives exit 1 and EVALUATE_OUT_OF_FORM;
  a raise in the clock or evaluate gives "evaluate: a step raised <type>". The text lines are "evaluate: <result>
  <decision or none> <next state or none> <event id>" or "evaluate: refused <reason>", then "manifest-sha256: <hex>"
  and "manifest: <text>" when the answer carries them, "appended: <record id>" per record, "uncovered: <JSON>" per
  entry and "finding: <text>" per finding; --json gives one sorted JSON line of the whole answer. No line says that the
  task was accepted: exit 0 says a decision was recorded or already held. Limit: the text lines are written in the
  output's own encoding, so a character it cannot write gives exit 1 after the appends; --json writes ASCII only.
  Limits of --reviews: AIEOS records what the caller states about who reviewed what and checks neither that a
  review happened, nor who wrote the file, nor the models, nor the decision reference (the same limit as
  approve --class); the refusal inside a runtime keeps a session under the runtime from giving its own reviews
  through this command, and no more is claimed; the file is read whole before the size check, and a path that is
  no regular file (a device, a pipe) may never return.
- run <task> <intent> (task TASK-098; specification 7 section 3 :30), ``aieos run``, records the intent and makes
  and records its task through launcher.run_task, which classes the --write paths at the base and fills a fixed
  template; it drafts nothing: doing the change or drafting a concept is a launched session's.
  After the parse it is refused inside a runtime: in_runtime(environ) true gives exit 1 and the one finding
  RUN_RUNTIME_REFUSAL; else launcher.run_task(root, task, intent, class, who, write, clock) once, looked up at each
  call, who being --by, the decision id (decision_agent) or the name (human_authority), as approve's is (r3).
  With --owner-kept-act false (task TASK-115) the call also passes the keyword owner_kept_act='false', and run_task
  writes the contract ending owner_kept_act: false; without the flag no keyword is passed and the contract ends
  owner_kept_act: true. With --trace (task TASK-163; specification 7 section 3) the call also passes the keyword
  trace, the paths in the order given, and run_task writes each into the contract's traces_to and intent_versions;
  without the flag no keyword is passed. aieos import has no such flag.
  "done" gives exit 0 and the lines "intent: <id> <claim id>", "contract: <path> <hash> <kind> <risk or none>" and
  "event: <id> <appended or duplicate>" twice, then "finding: <text>" per finding, or under --json one sorted JSON
  line; "refused" gives exit 1 and the findings "run: refused <reason>" then the answer's findings; an answer out of
  form, its types checked exactly, gives RUN_OUT_OF_FORM; a raise in run_task gives "run: a step raised <type>", and
  a raise in _render_intent_run "cli: a step raised <type>". Its use on a real project is not decided by this text.
- RUNTIME_VARS and in_runtime(environ): outside any runtime means none of the three names is in the environment.
  in_runtime is true when any of them is present; AIEOS_BASE is counted beside the session id and the root, and a
  name whose value is '' counts as present (two stated choices, both fail-closed); an environment whose membership
  test raises counts as inside. tasks and status do not call it; end and init call it after the parse; launch also
  calls it after the parse, then refuses with no starter; approve, edit and reject also call it after the parse; import
  also calls it after the parse; run also calls it after the parse; evaluate also calls it after the parse; decision
  record also calls it after the parse, before it reads its file; accept also calls it after the parse;
  done also calls it after the parse, before the clock; main-run also calls it after the parse, before the run is
  read; scope-review also calls it after the parse, before the clock; readopt also calls it after the parse, before
  the log is read; store does not call it: store_command looks for the same three names.

Limits, stated: a determined agent can start a nested runtime with an environment it chooses (spec 5 :120); a root
value beginning "--" cannot be given; a root that names no folder gives only list_tasks' "a step raised" finding; a
non-ASCII value in the text form on a stdout in a legacy code page raises at the write (exit 1); a stdout in Windows
text mode writes CRLF. __init__.py is not changed, and its module list stays as it was. Nothing runs this module but
its tests and its uses on a real project, each decided on its own.
"""

import datetime
import json
import os
import pathlib
import re
import sys

from aieos_bootstrap import defer_command
from aieos_bootstrap import done
from aieos_bootstrap import evaluate_command
from aieos_bootstrap import execution
from aieos_bootstrap import flow_limit
from aieos_bootstrap import gitread
from aieos_bootstrap import held_acceptance_record
from aieos_bootstrap import held_decision_record
from aieos_bootstrap import launcher
from aieos_bootstrap import main_run
from aieos_bootstrap import mcp_server
from aieos_bootstrap import scope_review
from aieos_bootstrap import startup
from aieos_bootstrap import status_flow
from aieos_bootstrap import store_command

RUNTIME_VARS = ('AIEOS_SESSION_ID', 'AIEOS_ROOT', 'AIEOS_BASE')
COMMANDS = ('tasks', 'end', 'status', 'init', 'store', 'launch', 'approve', 'edit', 'reject', 'decision', 'accept',
            'done', 'main-run', 'scope-review', 'readopt', 'defer', 'import', 'run', 'evaluate')
USAGE = ('usage: python -m aieos_bootstrap.cli tasks --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli end <session> --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli status --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli init --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli store --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli launch <task> --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli approve <task> --root <path> --class <decision_agent|human_authority> '
         '--by <decision id or name> [--json]\n'
         '       python -m aieos_bootstrap.cli edit <task> --root <path> --class <decision_agent|human_authority> '
         '--by <decision id or name> --note <text> [--json]\n'
         '       python -m aieos_bootstrap.cli reject <task> --root <path> --class <decision_agent|human_authority> '
         '--by <decision id or name> [--json]\n'
         '       python -m aieos_bootstrap.cli import <task> --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli run <task> <intent> --root <path> '
         '--class <decision_agent|human_authority> --by <decision id or name> [--owner-kept-act false] '
         '[--write <path>]... [--trace <path>]... [--json]\n'
         '       python -m aieos_bootstrap.cli evaluate <task> --root <path> --repo <path> [--reviews <path>] '
         '[--json]\n'
         '       python -m aieos_bootstrap.cli decision record <task> --root <path> --id <id> --file <path> '
         '--model <model> --session <session> --line <n> [--json]\n'
         '       python -m aieos_bootstrap.cli accept <task> --root <path> --by <decision id> '
         '[--open <item>=<reason>]... [--json]\n'
         '       python -m aieos_bootstrap.cli done <task> --root <path> [--json]\n'
         '       python -m aieos_bootstrap.cli main-run <run id> --root <path> --repo <path> [--json]\n'
         '       python -m aieos_bootstrap.cli scope-review <commit> --root <path> --repo <path> '
         '[--by <decision id>] [--json]\n'
         '       python -m aieos_bootstrap.cli readopt --root <path> [--adopt <SHA-256 of the log>] [--json]\n'
         '       python -m aieos_bootstrap.cli defer open <item> --root <path> --title <text> --why <text> '
         '--resume-when <text> --resolve-in <text> --blocks-release <true|false> [--path <path>]... [--json]\n'
         '       python -m aieos_bootstrap.cli defer limit <item> --root <path> --title <text> --why <text> '
         '--task <TASK-n> [--path <path>]... [--json]\n'
         '       python -m aieos_bootstrap.cli defer drop <item> --root <path> --why <text> [--json]\n'
         '       python -m aieos_bootstrap.cli defer close <item> --root <path> --commit <sha> '
         '--evidence <record id> [--json]\n'
         '       python -m aieos_bootstrap.cli defer list --root <path> [--detail] [--json]\n'
         '  tasks          the tasks that may be taken\n'
         '  end <session>  end a crashed session from outside the runtime\n'
         '  status         the status of the project\n'
         '  init           create the project-state layout in a folder that has none\n'
         '  store          make this machine\'s local store, which a start needs (after init, or after a clone)\n'
         '  launch <task>  launch a session for a task through the pinned runtime starter\n'
         '  approve <task> approve the task\'s drafted contract version\n'
         '  edit <task>    record an edit note on the task\'s drafted contract version\n'
         '  reject <task>  reject the task\'s drafted contract version\n'
         '  import <task>  make and record a drafting task for a repository\'s proposals\n'
         '  run <task>     record an intent and make and record its task\n'
         '  evaluate <task> evaluate a submitted task, its CI data given on standard input\n'
         '  decision record <task> hold one decision of the decision agent for a task (it accepts no fencing token)\n'
         '  accept <task>  record on your word a decision agent acceptance (IN_REVIEW; no fencing token)\n'
         '  done <task>    record that an accepted task is done (ACCEPTED to DONE; no fencing token)\n'
         '  main-run <run id> record the failed rules of one CI run of main\n'
         '  scope-review <commit> list the open claims of scope drift up to a commit, and with --by close them\n'
         '  readopt        show whether the store covers the event log, and with --adopt take the log as shown\n'
         '  defer <sub>    the deferred items of the project: open, limit, drop, close and list\n'
         '  --root <path>  the project root (required)\n'
         '  --repo <path>  the Git repository (evaluate, main-run and scope-review; required)\n'
         '  --reviews <path> the reviews file (evaluate only; at most once)\n'
         '  --adopt <SHA-256> the SHA-256 of the log that readopt showed (readopt only; at most once)\n'
         '  --class <c>    who acts, decision_agent or human_authority, as the caller states it (not checked)\n'
         '  --by <who>     the decision id (decision_agent) or the name (human_authority); accept and scope-review '
         'take a decision id\n'
         '  --open <item>=<reason> why an open deferred item that the task touches stays open (accept only; one for '
         'each such item)\n'
         '  --note <text>  the edit note (edit only)\n'
         '  --write <path> a file the run task may change (run only; any number of times)\n'
         '  --trace <path> a file the run task traces to (run only; any number of times)\n'
         '  --owner-kept-act false  the caller\'s statement that the run task ends owner_kept_act: false (run only; '
         'once; with --class decision_agent)\n'
         '  --json         one JSON line in place of text lines\n')
OUT_OF_FORM = 'tasks: list_tasks gave an answer out of form'
NO_FINDING = 'tasks: list_tasks gave no finding'
_ITEM_KEYS = ('task', 'state', 'contract_hash', 'lease')
SESSION = r'[A-Za-z0-9._-]{1,128}'
TASK = r'TASK-[0-9]+'
ITEM = r'DEF-[0-9]+'
COMMIT = r'[0-9a-f]{40}|[0-9a-f]{64}'
RECORDER = 'aieos cli end'
RUNTIME_REFUSAL = 'end: refused inside a runtime (spec 7 :34)'
END_OUT_OF_FORM = 'end: end_outside gave an answer out of form'
NO_LEASE = 'ended, no lease released'
_VALUE_OUT_OF_FORM = "end: end_session's value is out of form"
STATUS_OUT_OF_FORM = 'status: status_report gave an answer out of form'
STATUS_NO_FINDING = 'status: status_report gave no finding'
_PROGRESS_KEYS = ('task', 'state', 'stale_evidence')
_DEFERRED_KEYS = ('opened', 'closed', 'dropped', 'accepted_limits', 'open', 'open_blocking', 'blocking_dropped')
DEFERRED_LOG_ONLY = 'deferred items: counted from the event log only (the files under docs/Deferred are not read)'
INIT_RUNTIME_REFUSAL = ('init: refused inside a runtime (it writes; specification 7 :34 names end and launch, and init '
                        'is refused for the same reason)')
INIT_OUT_OF_FORM = 'init: init_project gave an answer out of form'
LAUNCH_RUNTIME_REFUSAL = 'launch: refused inside a runtime (spec 7 :34)'
NO_STARTER = 'launch: no runtime starter is shipped (specification 7 :35, DEF-0101)'
LAUNCH_OUT_OF_FORM = 'launch: launch_outside gave an answer out of form'
APPROVAL_COMMANDS = ('approve', 'edit', 'reject')
APPROVAL_RUNTIME_REFUSAL = ('%s: refused inside a runtime (it writes; specification 7 :34 names end and launch, and %s '
                            'is refused for the same reason)')
APPROVAL_OUT_OF_FORM = '%s: approval_act gave an answer out of form'
_APPROVAL_FLAGS = ('--class', '--by', '--note')
_DECISION_FLAGS = ('--id', '--file', '--model', '--session', '--line')
DECISION_ID = r'[A-Za-z0-9-]+'
LINE = r'[1-9][0-9]{0,17}'
DECISION_FILE_CAP = 1048576
DECISION_RUNTIME_REFUSAL = 'decision record: refused inside a runtime (it writes; specification 7 section 3)'
DECISION_FILE_REFUSAL = 'decision record: the file gave no bytes within the cap'
DECISION_OUT_OF_FORM = 'decision record: record gave an answer out of form'
ACCEPT_RUNTIME_REFUSAL = 'accept: refused inside a runtime (it writes; specification 7 section 3)'
ACCEPT_OUT_OF_FORM = 'accept: record gave an answer out of form'
DONE_RUNTIME_REFUSAL = 'done: refused inside a runtime (it writes; specification 7 section 3)'
DONE_OUT_OF_FORM = 'done: done gave an answer out of form'
DONE_RECORDER = 'aieos cli done'
DONE_BASE = 'refs/heads/main'
DONE_WALK_MAX = 1000
MAIN_RUN_RUNTIME_REFUSAL = 'main-run: refused inside a runtime (it writes; specification 7 section 3)'
MAIN_RUN_OUT_OF_FORM = 'main-run: record gave an answer out of form'
MAIN_RUN_RECORDER = 'aieos cli main-run'
SCOPE_REVIEW_RUNTIME_REFUSAL = 'scope-review: refused inside a runtime (it writes; specification 7 section 3)'
SCOPE_REVIEW_OUT_OF_FORM = 'scope-review: review gave an answer out of form'
READOPT_RUNTIME_REFUSAL = 'readopt: refused inside a runtime (with --adopt it writes; specification 7 section 3)'
READOPT_OUT_OF_FORM = 'readopt: the core gave an answer out of form'
READOPT_RECORDER = 'aieos cli readopt'
READOPT_STATES = {'covered': 'the watermark covers the log and nothing holds it back',
                  'held_back': 'a task.submitted line without its submission row holds the watermark back',
                  'not_covered': 'the log does not begin with the bytes of the watermark',
                  'malformed': 'the watermark row is out of form'}
READOPT_REFUSED = {'no_store': 'the project has no store',
                   'no_row': 'the store holds no watermark row; the next start adopts the log, unless it is damaged',
                   'damaged': 'the log is damaged; it is mended by hand first'}
_APPROVAL_EVENTS = {'approve': 2, 'edit': 1, 'reject': 1}
IMPORT_RUNTIME_REFUSAL = ('import: refused inside a runtime (it writes; specification 7 :34 names end and launch, and '
                          'import is refused for the same reason)')
IMPORT_OUT_OF_FORM = 'import: import_task gave an answer out of form'
RUN_RUNTIME_REFUSAL = ('run: refused inside a runtime (it writes; specification 7 :34 names end and launch, and run '
                       'is refused for the same reason)')
RUN_OUT_OF_FORM = 'run: run_task gave an answer out of form'
_RUN_RISKS = ('low', 'medium', 'high', 'critical')
EVALUATE_RECORDER = 'aieos cli evaluate'
STDIN_CAP = 67108864
EVALUATE_RUNTIME_REFUSAL = ('evaluate: refused inside a runtime (it writes; specification 7 :34 names end and launch, and '
                            'evaluate is refused for the same reason)')
STDIN_REFUSAL = 'evaluate: standard input gave no UTF-8 bytes within the cap'
EVALUATE_OUT_OF_FORM = 'evaluate: evaluate gave an answer out of form'
REVIEWS_CAP = 1048576
REVIEWS_REFUSAL = 'evaluate: the reviews file gave no UTF-8 bytes within the cap'


def in_runtime(environ):
    """True when any name of RUNTIME_VARS is in environ, '' counting as present; true when the test raises."""
    try:
        return any(name in environ for name in RUNTIME_VARS)
    except Exception:
        return True


def _session_in_form(session):
    return (re.fullmatch(SESSION, session) is not None and session not in ('.', '..')
            and not session.startswith('-'))


def _parse(argv):
    """(command, session or task or run id or commit, root, as_json, source_class, who, note, write, owner_kept_act, trace,
    reviews)
    for a well-formed
    argv, else None (a usage error); source_class, who and note are None except for approve, edit and reject, for
    accept (whose --by is who) and for run, whose --class is source_class, whose --by is who and whose intent is
    in the note's place; write is run's
    --write paths, a tuple, () for every other command; owner_kept_act is None, or the text false when run was given
    --owner-kept-act false (once, with --class decision_agent only; it is kept out of the required flags); for
    evaluate, main-run and scope-review, --repo is in the note's place (and scope-review's --by is who), for
    accept its --open arguments, a tuple of (item, reason), for readopt its --adopt, or None; trace is run's
    --trace paths, a tuple, () for every other command; for decision a tuple of --id, --file, --model, --session and
    --line, the last an int, is in the note's place;
    reviews is evaluate's --reviews path, or None."""
    if type(argv) is not list or not argv or any(type(a) is not str for a in argv):
        return None
    if argv[0] not in COMMANDS:
        return None
    command, session, rest, intent = argv[0], None, argv[1:], None
    if command == 'end':
        if not rest or not _session_in_form(rest[0]):
            return None
        session, rest = rest[0], rest[1:]
    elif command == 'decision':
        if len(rest) < 2 or rest[0] != 'record' or re.fullmatch(TASK, rest[1]) is None:
            return None
        session, rest = rest[1], rest[2:]
    elif command in ('accept', 'done', 'launch', 'import', 'run', 'evaluate') or command in APPROVAL_COMMANDS:
        if not rest or re.fullmatch(TASK, rest[0]) is None:
            return None
        session, rest = rest[0], rest[1:]
    elif command == 'main-run':
        if not rest or re.fullmatch(main_run.RUN_ID, rest[0]) is None:
            return None
        session, rest = rest[0], rest[1:]
    elif command == 'scope-review':
        if not rest or re.fullmatch(COMMIT, rest[0]) is None:
            return None
        session, rest = rest[0], rest[1:]
    if command == 'run':
        if not rest or not rest[0] or rest[0].startswith('--'):
            return None
        intent, rest = rest[0], rest[1:]
    allowed = ()
    if command in APPROVAL_COMMANDS:
        allowed = _APPROVAL_FLAGS if command == 'edit' else _APPROVAL_FLAGS[:2]
    elif command == 'run':
        allowed = _APPROVAL_FLAGS[:2]
    elif command == 'evaluate':
        allowed = ('--repo', '--reviews')
    elif command == 'main-run':
        allowed = ('--repo',)
    elif command == 'scope-review':
        allowed = ('--repo', '--by')
    elif command == 'readopt':
        allowed = ('--adopt',)
    elif command == 'decision':
        allowed = _DECISION_FLAGS
    elif command == 'accept':
        allowed = ('--by',)
    root, as_json, values, write, kept, i, trace, opens = None, False, {}, [], None, 0, [], []
    while i < len(rest):
        flag = rest[i]
        if (flag == '--root' or flag in allowed or (command == 'accept' and flag == '--open')
                or (command == 'run' and flag in ('--write', '--owner-kept-act', '--trace'))):
            if ((flag == '--root' and root is not None) or flag in values or i + 1 >= len(rest)
                    or (flag == '--owner-kept-act' and kept is not None)):
                return None
            value = rest[i + 1]
            if not value or value.startswith('--'):
                return None
            if flag == '--root':
                root = value
            elif flag == '--write':
                write.append(value)
            elif flag == '--trace':
                trace.append(value)
            elif flag == '--open':
                item, _, reason = value.partition('=')
                if re.fullmatch(ITEM, item) is None or not reason or reason.startswith('--'):
                    return None
                opens.append((item, reason))
            elif flag == '--owner-kept-act':
                if value != 'false':
                    return None
                kept = value
            else:
                values[flag] = value
            i += 2
        elif flag == '--json':
            if as_json:
                return None
            as_json, i = True, i + 1
        else:
            return None
    optional = {'--reviews', '--by'} if command == 'scope-review' else {'--reviews', '--adopt'}
    if root is None or set(values) - optional != set(allowed) - optional:
        return None
    if command == 'scope-review' and '--by' in values and re.fullmatch(DECISION_ID, values['--by']) is None:
        return None
    if '--adopt' in values and re.fullmatch(r'[0-9a-f]{64}', values['--adopt']) is None:
        return None
    if (command in APPROVAL_COMMANDS or command == 'run') and values['--class'] not in launcher.APPROVAL_CLASSES:
        return None
    if kept is not None and values['--class'] != 'decision_agent':
        return None
    if command == 'accept' and re.fullmatch(DECISION_ID, values['--by']) is None:
        return None
    if command == 'decision':
        if (re.fullmatch(DECISION_ID, values['--id']) is None or re.fullmatch(LINE, values['--line']) is None):
            return None
        note = (values['--id'], values['--file'], values['--model'], values['--session'], int(values['--line']))
    elif command == 'run':
        note = intent
    elif command in ('evaluate', 'main-run', 'scope-review'):
        note = values.get('--repo')
    elif command == 'readopt':
        note = values.get('--adopt')
    elif command == 'accept':
        note = tuple(opens)
    else:
        note = values.get('--note')
    return (command, session, root, as_json, values.get('--class'), values.get('--by'), note, tuple(write), kept,
            tuple(trace), values.get('--reviews'))


def _findings(texts, as_json):
    """The output of findings: one "finding: <text>" line each, or one JSON line."""
    if as_json:
        return json.dumps({'findings': list(texts)}, sort_keys=True) + '\n'
    return ''.join('finding: %s\n' % text for text in texts)


def _render(answer, as_json):
    """The output of tasks' list: one line per item, "no task may be taken" for none, or one JSON line."""
    if as_json:
        return json.dumps({'tasks': answer}, sort_keys=True) + '\n'
    if not answer:
        return 'no task may be taken\n'
    return ''.join('%s %s %s lease=%s\n' % (item['task'], item['state'], item['contract_hash'], item['lease'])
                   for item in answer)


def _item_in_form(item):
    return (type(item) is dict and len(item) == len(_ITEM_KEYS) and all(k in item for k in _ITEM_KEYS)
            and all(type(item[k]) is str for k in _ITEM_KEYS))


def _tasks(root, clock):
    """(0, 'tasks', the list) or (1, 'findings', the texts)."""
    try:
        now = clock()
        answer = execution.list_tasks(root, now)
    except Exception as exc:
        return 1, 'findings', ['tasks: a step raised %s' % type(exc).__name__]
    if type(answer) is not tuple or len(answer) != 2:
        return 1, 'findings', [OUT_OF_FORM]
    value, found = answer
    if value is None:
        texts = [f for f in found if isinstance(f, str)] if isinstance(found, (list, tuple)) else []
        return 1, 'findings', texts or [NO_FINDING]
    if type(value) is not list or found is not None or not all(_item_in_form(item) for item in value):
        return 1, 'findings', [OUT_OF_FORM]
    return 0, 'tasks', value


def _str_list(value):
    return type(value) is list and all(type(v) is str for v in value)


def _end_in_form(answer):
    return (type(answer) is dict and len(answer) == len(launcher.OUTSIDE_KEYS)
            and all(k in answer for k in launcher.OUTSIDE_KEYS) and answer['result'] in ('done', 'refused')
            and (answer['result'] == 'done' or type(answer['reason']) is str)
            and _str_list(answer['records']) and _str_list(answer['released']) and _str_list(answer['findings']))


def _end(session, root, as_json, environ, clock):
    """(the exit code, the whole output) of end."""
    if in_runtime(environ):
        return 1, _findings([RUNTIME_REFUSAL], as_json)
    try:
        now = clock()
        answer = launcher.end_outside(root, session, now, RECORDER)
    except Exception as exc:
        return 1, _findings(['end: a step raised %s' % type(exc).__name__], as_json)
    if not _end_in_form(answer):
        return 1, _findings([END_OUT_OF_FORM], as_json)
    records, released, found = answer['records'], answer['released'], answer['findings']
    if answer['result'] == 'refused':
        return 1, _findings(['end: %s' % answer['reason']] + ['record: %s' % r for r in records] + found, as_json)
    if as_json:
        return 0, json.dumps({'findings': found, 'records': records, 'released': released}, sort_keys=True) + '\n'
    lines = ['record: %s' % r for r in records] + ['released: %s' % t for t in released]
    if not released and _VALUE_OUT_OF_FORM not in found:
        lines.append(NO_LEASE)
    lines += ['finding: %s' % f for f in found]
    return 0, ''.join(line + '\n' for line in lines)


def _progress_in_form(item):
    return (type(item) is dict and len(item) == len(_PROGRESS_KEYS) and all(k in item for k in _PROGRESS_KEYS)
            and type(item['task']) is str and type(item['state']) is str and type(item['stale_evidence']) is bool)


def _deferred_in_form(item):
    return (type(item) is dict and len(item) == len(_DEFERRED_KEYS) and all(k in item for k in _DEFERRED_KEYS)
            and all(type(item[k]) is int and item[k] >= 0 for k in _DEFERRED_KEYS))


def _status_in_form(value):
    others = [k for k in execution.STATUS_KEYS if k not in ('progress', 'deferred')]
    return (type(value) is dict and len(value) == len(execution.STATUS_KEYS)
            and all(k in value for k in execution.STATUS_KEYS) and type(value['progress']) is list
            and all(_progress_in_form(item) for item in value['progress'])
            and all(type(value[k]) is str and value[k] == execution.NOT_AVAILABLE for k in others)
            and _deferred_in_form(value['deferred']))


def _render_status(answer, as_json):
    """The output of status' answer: the progress lines, the three other items and the deferred numbers with the
    release line, or one JSON line."""
    if as_json:
        return json.dumps({'deferred': answer['deferred'], 'drift': answer['drift'], 'progress': answer['progress'],
                           'requirements_lacking_assurance': answer['requirements_lacking_assurance'],
                           'waiting_for_approval': answer['waiting_for_approval']}, sort_keys=True) + '\n'
    lines = ['progress: %s %s%s' % (item['task'], item['state'], ' stale' if item['stale_evidence'] else '')
             for item in answer['progress']] or ['progress: no approved task']
    lines += ['drift: %s' % answer['drift'], 'waiting for approval: %s' % answer['waiting_for_approval'],
              'requirements lacking assurance: %s' % answer['requirements_lacking_assurance']]
    d = answer['deferred']
    lines.append('deferred items: opened %d, closed %d, dropped %d, accepted limits %d, open %d, open blocking %d, '
                 'blocking dropped %d' % (d['opened'], d['closed'], d['dropped'], d['accepted_limits'], d['open'],
                                          d['open_blocking'], d['blocking_dropped']))
    lines.append('release: not ready (%d blocking items open)' % d['open_blocking'] if d['open_blocking'] != 0
                 else 'release: no blocking item is open')
    lines.append(DEFERRED_LOG_ONLY)
    return ''.join(line + '\n' for line in lines)


def _flow_limit_at_head(root):
    """flow_limit.read_flow_limit's answer at the commit HEAD names in the repository that encloses root (git
    rev-parse through gitread.run); where HEAD gives no commit id, the defaults with one finding."""
    repo = str(pathlib.Path(root).absolute())
    got = gitread.run(repo, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
    out = got.get('out') if type(got) is dict else None
    head = re.fullmatch(rb'(?:[0-9a-f]{40}|[0-9a-f]{64})\n', out) if isinstance(out, bytes) else None
    if type(got) is dict and got.get('exit') == 0 and head is not None:
        return flow_limit.read_flow_limit(repo, out[:-1].decode('ascii'))
    return {'result': 'refused', 'batch': flow_limit.DEFAULT_BATCH, 'max_rise': flow_limit.DEFAULT_MAX_RISE,
            'findings': ['head: rev-parse HEAD gave no commit id']}


def _flow_text(root):
    """The flow lines of status' text form (task TASK-276; specification 7 :58), each ending with a newline: the log's
    events by a second read (execution.log_events), then status_flow.flow_lines with the limit read at HEAD only when
    the log holds an accepted task. When that read gives findings nothing is printed about the flow; nothing escapes
    but a line "flow: not computed (...)"; the exit code is never changed."""
    try:
        events, found = execution.log_events(root)
        if events is None or found is not None:
            return ''
        return ''.join(line + '\n' for line in status_flow.flow_lines(events, lambda: _flow_limit_at_head(root)))
    except Exception as exc:
        return 'flow: not computed (a step raised %s)\n' % type(exc).__name__


def _approve_flow(root):
    """The flow lines that approve's "done" answer adds to its findings (task TASK-277; specification 7 :58): the
    exceeded line only, as a list of str, from the log read a second time (execution.log_events) and status_flow's
    lines; the so-far line, the reader's finding and "not computed" are dropped. Never raises: any failure gives []."""
    try:
        events, found = execution.log_events(root)
        if events is None or found is not None:
            return []
        lines = status_flow.flow_lines(events, lambda: _flow_limit_at_head(root))
        return [line for line in lines if line.startswith('flow: limit exceeded (')]
    except Exception:
        return []


def _status(root, as_json, clock):
    """(the exit code, the whole output) of status."""
    try:
        now = clock()
        answer = execution.status_report(root, now)
    except Exception as exc:
        return 1, _findings(['status: a step raised %s' % type(exc).__name__], as_json)
    if type(answer) is not tuple or len(answer) != 2:
        return 1, _findings([STATUS_OUT_OF_FORM], as_json)
    value, found = answer
    if value is None:
        texts = [f for f in found if isinstance(f, str)] if isinstance(found, (list, tuple)) else []
        return 1, _findings(texts or [STATUS_NO_FINDING], as_json)
    if found is not None or not _status_in_form(value):
        return 1, _findings([STATUS_OUT_OF_FORM], as_json)
    text = _render_status(value, as_json)
    return 0, (text if as_json else text + _flow_text(root))


def _init_in_form(answer):
    """True for init_project's mapping in form: exactly launcher.INIT_KEYS, "done" with reason None, findings [] and a
    non-empty list of str created, or "refused" with a str reason, a list of str findings and created []."""
    if type(answer) is not dict or len(answer) != len(launcher.INIT_KEYS):
        return False
    if not all(k in answer for k in launcher.INIT_KEYS):
        return False
    if type(answer['result']) is not str:
        return False
    if answer['result'] == 'done':
        return (answer['reason'] is None and type(answer['findings']) is list and answer['findings'] == []
                and _str_list(answer['created']) and len(answer['created']) > 0)
    if answer['result'] == 'refused':
        return (type(answer['reason']) is str and _str_list(answer['findings'])
                and type(answer['created']) is list and answer['created'] == [])
    return False


def _render_init(created, as_json):
    """The output of init's "done": one "created: <path>" line per folder, or one JSON line."""
    if as_json:
        return json.dumps({'findings': [], 'created': created}, sort_keys=True) + '\n'
    return ''.join('created: %s\n' % path for path in created)


def _init(root, as_json, environ):
    """(the exit code, the whole output) of init."""
    if in_runtime(environ):
        return 1, _findings([INIT_RUNTIME_REFUSAL], as_json)
    try:
        answer = launcher.init_project(root)
    except Exception as exc:
        return 1, _findings(['init: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _init_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([INIT_OUT_OF_FORM], as_json)
    if answer['result'] == 'refused':
        return 1, _findings(['init: %s' % answer['reason']] + answer['findings'], as_json)
    return 0, _render_init(answer['created'], as_json)


def _launch_run_in_form(value):
    return value is None or (type(value) is str and (value == 'returned' or value.startswith('raised ')))


def _launch_in_form(answer):
    """True for launch_outside's mapping in form, its types checked exactly: exactly launcher.LAUNCH_KEYS; result
    "done", "not granted" or "refused"; findings a list of str; session_id None or a str; start, end and handoff each
    None or a dict; run None, "returned" or "raised <type>"; "done" with reason None, a str session_id, a granted start,
    run "returned", a done end and a written or empty handoff; the others with a reason of launcher.LAUNCH_REASONS."""
    if type(answer) is not dict or len(answer) != len(launcher.LAUNCH_KEYS):
        return False
    if not all(k in answer for k in launcher.LAUNCH_KEYS):
        return False
    if not (type(answer['result']) is str and answer['result'] in ('done', 'not granted', 'refused')):
        return False
    if not (_str_list(answer['findings']) and (answer['session_id'] is None or type(answer['session_id']) is str)
            and all(answer[k] is None or type(answer[k]) is dict for k in ('start', 'end', 'handoff'))
            and _launch_run_in_form(answer['run'])):
        return False
    if answer['result'] == 'done':
        return (answer['reason'] is None and type(answer['session_id']) is str and answer['run'] == 'returned'
                and answer['start'] is not None and answer['start'].get('result') == 'granted'
                and answer['end'] is not None and answer['end'].get('result') == 'done'
                and answer['handoff'] is not None and answer['handoff'].get('result') in ('written', 'none'))
    return type(answer['reason']) is str and answer['reason'] in launcher.LAUNCH_REASONS


def _render_launch(answer, as_json):
    """The output of launch's "done": the four lines, then the findings, or one JSON line."""
    if as_json:
        return json.dumps({'session_id': answer['session_id'], 'findings': answer['findings']}, sort_keys=True) + '\n'
    lines = ['session: %s' % answer['session_id'], 'run: returned', 'end: done',
             'handoff: %s' % answer['handoff']['result']]
    lines += ['finding: %s' % f for f in answer['findings']]
    return ''.join(line + '\n' for line in lines)


def _launch(task, root, as_json, environ, clock, starter, capture=None, restore=None, requested_model=None,
            work_order=None):
    """(the exit code, the whole output) of launch. capture and restore (task TASK-148) are passed to
    launcher.launch_outside as keywords only when both are not None, and with them requested_model (task TASK-206) only
    when it is not None; work_order (task TASK-329) is passed whenever it is not None; the four-argument call is
    otherwise unchanged."""
    if in_runtime(environ):
        return 1, _findings([LAUNCH_RUNTIME_REFUSAL], as_json)
    if starter is None:
        return 1, _findings([NO_STARTER], as_json)
    try:
        extra = {} if work_order is None else {'work_order': work_order}
        if capture is not None and restore is not None:
            if requested_model is not None:
                extra['requested_model'] = requested_model
            answer = launcher.launch_outside(root, task, clock, starter, capture=capture, restore=restore, **extra)
        else:
            answer = launcher.launch_outside(root, task, clock, starter, **extra)
    except Exception as exc:
        return 1, _findings(['launch: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _launch_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([LAUNCH_OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['launch: %s %s' % (answer['result'], answer['reason'])] + answer['findings'], as_json)
    return 0, _render_launch(answer, as_json)


def _approval_in_form(answer, act):
    """True for approval_act's mapping in form, its types checked exactly: exactly launcher.APPROVAL_KEYS; result
    "done" or "refused"; findings a list of str; event_ids and appends lists of str of equal length, each append
    "appended" or "duplicate"; "done" with reason None, a str record_id and two event ids for approve, one for edit and
    reject; "refused" with a reason of launcher.APPROVAL_REASONS and a record_id None or a str."""
    if type(answer) is not dict or len(answer) != len(launcher.APPROVAL_KEYS):
        return False
    if not all(k in answer for k in launcher.APPROVAL_KEYS):
        return False
    if not (type(answer['result']) is str and answer['result'] in ('done', 'refused')):
        return False
    if not (_str_list(answer['findings']) and _str_list(answer['event_ids']) and _str_list(answer['appends'])
            and len(answer['event_ids']) == len(answer['appends'])
            and all(a in ('appended', 'duplicate') for a in answer['appends'])):
        return False
    if answer['result'] == 'done':
        return (answer['reason'] is None and type(answer['record_id']) is str
                and len(answer['event_ids']) == _APPROVAL_EVENTS[act])
    return (type(answer['reason']) is str and answer['reason'] in launcher.APPROVAL_REASONS
            and (answer['record_id'] is None or type(answer['record_id']) is str))


def _render_approval(answer, as_json):
    """The output of approve's, edit's or reject's "done": the record line and one event line per event, then the
    findings, or one JSON line."""
    if as_json:
        return json.dumps({'record_id': answer['record_id'], 'event_ids': answer['event_ids'],
                           'appends': answer['appends'], 'findings': answer['findings']}, sort_keys=True) + '\n'
    lines = ['record: %s' % answer['record_id']]
    lines += ['event: %s %s' % pair for pair in zip(answer['event_ids'], answer['appends'])]
    lines += ['finding: %s' % f for f in answer['findings']]
    return ''.join(line + '\n' for line in lines)


def _approval(act, task, root, source_class, who, note, as_json, environ, clock):
    """(the exit code, the whole output) of approve, edit or reject."""
    if in_runtime(environ):
        return 1, _findings([APPROVAL_RUNTIME_REFUSAL % (act, act)], as_json)
    try:
        answer = launcher.approval_act(root, task, act, source_class, who, note, clock)
    except Exception as exc:
        return 1, _findings(['%s: a step raised %s' % (act, type(exc).__name__)], as_json)
    try:
        in_form = _approval_in_form(answer, act)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([APPROVAL_OUT_OF_FORM % act], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['%s: refused %s' % (act, answer['reason'])] + answer['findings'], as_json)
    shown = dict(answer, findings=answer['findings'] + _approve_flow(root)) if act == 'approve' else answer
    return 0, _render_approval(shown, as_json)


def _none_or_str(value):
    return value is None or type(value) is str


def _import_in_form(answer):
    """True for import_task's mapping in form, its types checked exactly: exactly launcher.IMPORT_KEYS; result "done"
    or "refused"; findings a list of str; "done" with reason None, path, contract_hash and event_id each a str and
    append "appended" or "duplicate"; "refused" with a reason of launcher.IMPORT_REASONS, path, contract_hash and
    event_id each None or a str, and append None or a str."""
    if type(answer) is not dict or len(answer) != len(launcher.IMPORT_KEYS):
        return False
    if not all(k in answer for k in launcher.IMPORT_KEYS):
        return False
    if not (type(answer['result']) is str and answer['result'] in ('done', 'refused')
            and _str_list(answer['findings'])):
        return False
    if answer['result'] == 'done':
        return (answer['reason'] is None
                and all(type(answer[k]) is str for k in ('path', 'contract_hash', 'event_id'))
                and type(answer['append']) is str and answer['append'] in ('appended', 'duplicate'))
    return (type(answer['reason']) is str and answer['reason'] in launcher.IMPORT_REASONS
            and all(_none_or_str(answer[k]) for k in ('path', 'contract_hash', 'event_id', 'append')))


def _render_import(answer, as_json):
    """The output of import's "done": the contract line and the event line, then the findings, or one JSON line."""
    if as_json:
        return json.dumps({'path': answer['path'], 'contract_hash': answer['contract_hash'],
                           'event_id': answer['event_id'], 'append': answer['append'],
                           'findings': answer['findings']}, sort_keys=True) + '\n'
    lines = ['contract: %s %s' % (answer['path'], answer['contract_hash']),
             'event: %s %s' % (answer['event_id'], answer['append'])]
    lines += ['finding: %s' % f for f in answer['findings']]
    return ''.join(line + '\n' for line in lines)


def _import(task, root, as_json, environ, clock):
    """(the exit code, the whole output) of import."""
    if in_runtime(environ):
        return 1, _findings([IMPORT_RUNTIME_REFUSAL], as_json)
    try:
        answer = launcher.import_task(root, task, clock)
    except Exception as exc:
        return 1, _findings(['import: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _import_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([IMPORT_OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['import: refused %s' % answer['reason']] + answer['findings'], as_json)
    return 0, _render_import(answer, as_json)


def _intent_run_in_form(answer):
    """True for run_task's mapping in form, its types checked exactly: exactly launcher.RUN_KEYS; result "done" or
    "refused"; findings, event_ids and appends lists of str; "done" with reason None, intent_id, claim_id, path and
    contract_hash each a str, kind one of launcher.RUN_KINDS, risk None or a risk class, two event ids and two
    appends "appended" or "duplicate"; "refused" with a reason of launcher.RUN_REASONS, the others None or a str, kind
    None or one of launcher.RUN_KINDS, and as many appends as event ids."""
    if type(answer) is not dict or len(answer) != len(launcher.RUN_KEYS):
        return False
    if not all(k in answer for k in launcher.RUN_KEYS):
        return False
    if not (type(answer['result']) is str and answer['result'] in ('done', 'refused')
            and _str_list(answer['findings']) and _str_list(answer['event_ids']) and _str_list(answer['appends'])):
        return False
    if len(answer['event_ids']) != len(answer['appends']):
        return False
    if any(a not in ('appended', 'duplicate') for a in answer['appends']):
        return False
    risk_ok = answer['risk'] is None or (type(answer['risk']) is str and answer['risk'] in _RUN_RISKS)
    if answer['result'] == 'done':
        return (answer['reason'] is None and risk_ok
                and all(type(answer[k]) is str for k in ('intent_id', 'claim_id', 'path', 'contract_hash'))
                and type(answer['kind']) is str and answer['kind'] in launcher.RUN_KINDS
                and len(answer['appends']) == 2)
    return (type(answer['reason']) is str and answer['reason'] in launcher.RUN_REASONS and risk_ok
            and all(_none_or_str(answer[k]) for k in ('intent_id', 'claim_id', 'path', 'contract_hash'))
            and (answer['kind'] is None or (type(answer['kind']) is str and answer['kind'] in launcher.RUN_KINDS)))


def _render_intent_run(answer, as_json):
    """The output of run's "done": the intent line, the contract line and the two event lines, then the findings, or
    one JSON line."""
    if as_json:
        keys = ('intent_id', 'claim_id', 'kind', 'risk', 'path', 'contract_hash', 'event_ids', 'appends', 'findings')
        return json.dumps(dict((k, answer[k]) for k in keys), sort_keys=True) + '\n'
    lines = ['intent: %s %s' % (answer['intent_id'], answer['claim_id']),
             'contract: %s %s %s %s' % (answer['path'], answer['contract_hash'], answer['kind'],
                                        answer['risk'] or 'none')]
    lines += ['event: %s %s' % (e, a) for e, a in zip(answer['event_ids'], answer['appends'])]
    lines += ['finding: %s' % f for f in answer['findings']]
    return ''.join(line + '\n' for line in lines)


def _intent_run(task, intent, root, source_class, who, write, as_json, environ, clock, owner_kept_act=None,
                trace=()):
    """(the exit code, the whole output) of run."""
    if in_runtime(environ):
        return 1, _findings([RUN_RUNTIME_REFUSAL], as_json)
    try:
        keywords = {} if owner_kept_act is None else {'owner_kept_act': owner_kept_act}
        if trace:
            keywords['trace'] = trace
        answer = launcher.run_task(root, task, intent, source_class, who, write, clock, **keywords)
    except Exception as exc:
        return 1, _findings(['run: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _intent_run_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([RUN_OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['run: refused %s' % answer['reason']] + answer['findings'], as_json)
    return 0, _render_intent_run(answer, as_json)


def _evaluate_in_form(answer):
    optional = ('event_id', 'decision', 'next_task_state', 'manifest_sha256', 'manifest')
    return (type(answer) is dict and len(answer) == len(evaluate_command.RESULT_KEYS)
            and all(k in answer for k in evaluate_command.RESULT_KEYS)
            and answer['result'] in ('evaluated', 'duplicate', 'refused')
            and (answer['reason'] is None) == (answer['result'] != 'refused')
            and (answer['reason'] is None or type(answer['reason']) is str)
            and all(answer[k] is None or type(answer[k]) is str for k in optional)
            and _str_list(answer['findings']) and _str_list(answer['appended'])
            and (answer['uncovered'] is None or type(answer['uncovered']) is list))


def _render_evaluate(answer, as_json):
    """The output of evaluate's answer: the result line, the manifest, the appended record ids, the uncovered
    entries and the findings, or one JSON line."""
    if as_json:
        return json.dumps(answer, sort_keys=True) + '\n'
    if answer['result'] == 'refused':
        lines = ['evaluate: refused %s' % answer['reason']]
    else:
        lines = ['evaluate: %s %s %s %s' % (answer['result'], answer['decision'] or 'none',
                                            answer['next_task_state'] or 'none', answer['event_id'])]
    if answer['manifest'] is not None:
        lines += ['manifest-sha256: %s' % answer['manifest_sha256'], 'manifest: %s' % answer['manifest']]
    lines += ['appended: %s' % r for r in answer['appended']]
    lines += ['uncovered: %s' % json.dumps(e, sort_keys=True) for e in answer['uncovered'] or []]
    lines += ['finding: %s' % f for f in answer['findings']]
    return ''.join(line + '\n' for line in lines)


def _evaluate(task, root, repo, as_json, environ, clock, stdin, reviews=None):
    """(the exit code, the whole output) of evaluate."""
    if in_runtime(environ):
        return 1, _findings([EVALUATE_RUNTIME_REFUSAL], as_json)
    try:
        data = stdin.buffer.read(STDIN_CAP + 1)
        text = bytes.decode(data, 'utf-8') if type(data) is bytes and len(data) <= STDIN_CAP else None
    except Exception:
        text = None
    if text is None:
        return 1, _findings([STDIN_REFUSAL], as_json)
    keywords = {}
    if reviews is not None:
        try:
            data = pathlib.Path(reviews).read_bytes()
            given = bytes.decode(data, 'utf-8') if type(data) is bytes and len(data) <= REVIEWS_CAP else None
        except Exception:
            given = None
        if given is None:
            return 1, _findings([REVIEWS_REFUSAL], as_json)
        keywords['reviews_text'] = given
    try:
        now = clock()
        answer = evaluate_command.evaluate(root, repo, task, text, EVALUATE_RECORDER, now, **keywords)
    except Exception as exc:
        return 1, _findings(['evaluate: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _evaluate_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([EVALUATE_OUT_OF_FORM], as_json)
    code = 0 if answer['result'] != 'refused' and answer['decision'] is not None else 1
    return code, _render_evaluate(answer, as_json)


def _decision_in_form(answer):
    return (isinstance(answer, dict) and set(answer) == set(held_decision_record.RESULT_KEYS)
            and answer['result'] in ('done', 'refused') and _str_list(answer['findings'])
            and all(_none_or_str(answer[k]) for k in ('reason', 'record_id', 'event_id')))


def _decision(task, root, args, as_json, environ, clock):
    """(the exit code, the whole output) of decision record."""
    if in_runtime(environ):
        return 1, _findings([DECISION_RUNTIME_REFUSAL], as_json)
    decision_id, path, model, session, line = args
    try:
        data = pathlib.Path(path).read_bytes()
        if type(data) is not bytes or len(data) > DECISION_FILE_CAP:
            data = None
    except Exception:
        data = None
    if data is None:
        return 1, _findings([DECISION_FILE_REFUSAL], as_json)
    try:
        answer = held_decision_record.record(root, task, decision_id, data, model, session, line, clock())
    except Exception as exc:
        return 1, _findings(['decision record: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = _decision_in_form(answer)
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([DECISION_OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['decision record: refused %s' % answer['reason']] + answer['findings'], as_json)
    if as_json:
        return 0, json.dumps({'result': 'done', 'record_id': answer['record_id'], 'event_id': answer['event_id']},
                             sort_keys=True) + '\n'
    return 0, 'held %s for %s: record %s\n' % (decision_id, task, answer['record_id'])


def _accept(task, root, decision_id, open_items, as_json, environ, clock):
    """(the exit code, the whole output) of accept."""
    if in_runtime(environ):
        return 1, _findings([ACCEPT_RUNTIME_REFUSAL], as_json)
    try:
        answer = held_acceptance_record.record(root, task, decision_id, clock(), open_items=open_items)
    except Exception as exc:
        return 1, _findings(['accept: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = (isinstance(answer, dict) and set(answer) == set(held_acceptance_record.RESULT_KEYS)
                   and answer['result'] in ('done', 'refused') and _str_list(answer['findings'])
                   and all(_none_or_str(answer[k]) for k in ('reason', 'record_id', 'event_id')))
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([ACCEPT_OUT_OF_FORM], as_json)
    if answer['result'] != 'done':
        return 1, _findings(['accept: refused %s' % answer['reason']] + answer['findings'], as_json)
    if as_json:
        return 0, json.dumps({'result': 'done', 'record_id': answer['record_id'], 'event_id': answer['event_id']},
                             sort_keys=True) + '\n'
    return 0, 'recorded an acceptance of %s by %s: record %s\n' % (task, decision_id, answer['record_id'])


def _landed(root, commit):
    """True when commit is on the first-parent line of DONE_BASE (the tip included, at most DONE_WALK_MAX commits
    compared) in the repository that holds root, else a finding text (task TASK-334)."""
    repo = str(pathlib.Path(root).absolute())
    got = gitread.run(repo, ['rev-parse', '--verify', '--end-of-options', DONE_BASE])
    current = got['out'].decode('ascii', 'replace').strip()
    if got['error'] is not None or got['exit'] != 0 or gitread.OBJECT_ID.fullmatch(current) is None:
        return 'landed: git gave no commit for %s' % DONE_BASE
    for _ in range(DONE_WALK_MAX):
        if current == commit:
            return True
        got = gitread.run(repo, ['cat-file', '-p', current])
        if got['error'] is not None or got['exit'] != 0:
            return 'landed: git could not read a commit of %s' % DONE_BASE
        parsed = gitread.parse_commit(got['out'])
        if parsed['error'] is not None:
            return 'landed: a commit of %s is out of form' % DONE_BASE
        if not parsed['parents']:
            break
        current = parsed['parents'][0]
    return ('landed: the accepted commit was not found on the first-parent line of %s (at most %d commits compared)'
            % (DONE_BASE, DONE_WALK_MAX))


def _done(task, root, as_json, environ, clock):
    """(the exit code, the whole output) of done."""
    if in_runtime(environ):
        return 1, _findings([DONE_RUNTIME_REFUSAL], as_json)
    try:
        answer = done.done(root, task, None, DONE_RECORDER, clock(), landed=lambda commit: _landed(root, commit))
    except Exception as exc:
        return 1, _findings(['done: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = (isinstance(answer, dict) and set(answer) == set(done.RESULT_KEYS)
                   and answer['result'] in ('done', 'duplicate', 'refused') and _none_or_str(answer['reason'])
                   and _str_list(answer['findings']))
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([DONE_OUT_OF_FORM], as_json)
    if answer['result'] == 'refused':
        return 1, _findings(['done: refused %s' % answer['reason']] + answer['findings'], as_json)
    if as_json:
        return 0, json.dumps({'result': answer['result'], 'task': task}, sort_keys=True) + '\n'
    return 0, 'done %s: %s\n' % (task, answer['result'])


def _main_run(run_id, root, repo, as_json, environ, clock):
    """(the exit code, the whole output) of main-run."""
    if in_runtime(environ):
        return 1, _findings([MAIN_RUN_RUNTIME_REFUSAL], as_json)
    try:
        answer = main_run.record(root, str(pathlib.Path(repo).absolute()), int(run_id), MAIN_RUN_RECORDER, clock())
    except Exception as exc:
        return 1, _findings(['main-run: a step raised %s' % type(exc).__name__], as_json)
    try:
        in_form = (isinstance(answer, dict) and set(answer) == set(main_run.RESULT_KEYS)
                   and answer['result'] in ('done', 'refused')
                   and all(_str_list(answer[k]) for k in main_run.RESULT_KEYS[1:]))
    except Exception:
        in_form = False
    if not in_form:
        return 1, _findings([MAIN_RUN_OUT_OF_FORM], as_json)
    code = 1 if answer['result'] != 'done' or answer['unrecorded'] else 0
    if as_json:
        return code, json.dumps(answer, sort_keys=True) + '\n'
    lines = ['finding: %s' % f for f in answer['findings']]
    for key, label in (('appended', 'appended'), ('duplicate', 'duplicate'), ('already', 'already recorded'),
                       ('passed', 'passed'), ('unjudged', 'unjudged'), ('unrecorded', 'failed, not recorded')):
        lines += ['%s: %s' % (label, v) for v in answer[key]]
    return code, ''.join(line + '\n' for line in lines)


def _scope_review(commit, root, repo, decision_id, as_json, environ, clock):
    """(the exit code, the whole output) of scope-review."""
    if in_runtime(environ):
        return 1, _findings([SCOPE_REVIEW_RUNTIME_REFUSAL], as_json)
    try:
        answer = scope_review.review(root, str(pathlib.Path(repo).absolute()), commit, decision_id, clock())
    except Exception as exc:
        return 1, _findings(['scope-review: a step raised %s' % type(exc).__name__], as_json)
    if not (isinstance(answer, dict) and set(answer) == set(scope_review.REVIEW_KEYS)
            and answer['result'] in ('listed', 'reviewed', 'refused') and _str_list(answer['findings'])):
        return 1, _findings([SCOPE_REVIEW_OUT_OF_FORM], as_json)
    if answer['result'] == 'refused':
        written = ['scope-review: appended before the refusal: %s' % i for i in answer['appended']]
        return 1, _findings(['scope-review: refused %s' % answer['reason']] + answer['findings'] + written, as_json)
    if as_json:
        return 0, json.dumps(answer, sort_keys=True) + '\n'
    lines = ['finding: %s' % f for f in answer['findings']]
    lines += ['claim: %s' % scope_review.claim_text(c) for c in answer['claims']]
    if answer['start'] is None:
        lines.append('%s %s: nothing judged' % (answer['result'], commit))
    else:
        lines.append('%s %s: %d claim(s), %d commit(s) not judged, %d held by a committed contract with no '
                     'approval in this log' % (answer['result'], commit, len(answer['claims']), answer['left'],
                                               answer['unapproved']))
    return 0, ''.join(line + '\n' for line in lines)


def _readopt(root, adopt, as_json, environ, clock):
    """(the exit code, the whole output) of readopt (task TASK-369)."""
    if in_runtime(environ):
        return 1, _findings([READOPT_RUNTIME_REFUSAL], as_json)
    root = str(pathlib.Path(root).absolute())
    try:
        if adopt is None:
            answer = startup.readopt_view(root)
        else:
            answer = startup.readopt(root, READOPT_RECORDER, clock(), expected=adopt)
    except Exception as exc:
        return 1, _findings(['readopt: a step raised %s' % type(exc).__name__], as_json)
    if adopt is None:
        if not (isinstance(answer, dict) and set(answer) == startup.READOPT_VIEW_KEYS
                and answer['state'] in tuple(READOPT_STATES) + tuple(READOPT_REFUSED)):
            return 1, _findings([READOPT_OUT_OF_FORM], as_json)
        if answer['state'] in READOPT_REFUSED:
            return 1, _findings(['readopt: refused: %s' % READOPT_REFUSED[answer['state']]], as_json)
        lines = ['state: %s' % READOPT_STATES[answer['state']], 'log: %d bytes' % answer['length'],
                 'sha256: %s' % answer['sha256']]
        if answer['count'] is not None:
            lines.append('would adopt: %d task.submitted line(s), not verified' % answer['count'])
    else:
        if not (isinstance(answer, dict) and set(answer) == startup.READOPT_KEYS and _str_list(answer['findings'])
                and answer['result'] in ('done', 'nothing', 'refused')):
            return 1, _findings([READOPT_OUT_OF_FORM], as_json)
        if answer['result'] == 'refused':
            return 1, _findings(['readopt: refused %s' % answer['reason']] + answer['findings'], as_json)
        lines = ['adopted: %d task.submitted line(s), not verified' % answer['count']
                 if answer['result'] == 'done' else 'nothing to adopt: %s' % READOPT_STATES['covered']]
    if as_json:
        return 0, json.dumps(answer, sort_keys=True) + '\n'
    return 0, ''.join(line + '\n' for line in lines)


def _run(argv, environ, clock, starter=None, capture=None, restore=None, stdin=None, requested_model=None,
         work_order=None):
    """(the exit code, the whole output)."""
    try:
        if type(argv) is list and argv and argv[0] == 'defer':
            return defer_command.run(argv[1:], environ, clock)
    except Exception as exc:
        return 1, _findings(['cli: a step raised %s' % type(exc).__name__], False)
    try:
        parsed = _parse(argv)
    except Exception as exc:
        return 1, _findings(['cli: a step raised %s' % type(exc).__name__], False)
    if parsed is None:
        return 2, USAGE
    command, session, root, as_json, source_class, who, note, write, owner_kept_act, trace, reviews = parsed
    if command == 'end':
        try:
            return _end(session, root, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'status':
        try:
            return _status(root, as_json, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'init':
        try:
            return _init(root, as_json, environ)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'store':
        return store_command.run(root, as_json, environ)
    if command == 'launch':
        try:
            return _launch(session, root, as_json, environ, clock, starter, capture, restore, requested_model,
                           work_order)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command in APPROVAL_COMMANDS:
        try:
            return _approval(command, session, root, source_class, who, note, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'decision':
        try:
            return _decision(session, root, note, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'accept':
        try:
            return _accept(session, root, who, note, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'scope-review':
        try:
            return _scope_review(session, root, note, who, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'readopt':
        try:
            return _readopt(root, note, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'main-run':
        try:
            return _main_run(session, root, note, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'done':
        try:
            return _done(session, root, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'import':
        try:
            return _import(session, root, as_json, environ, clock)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'run':
        try:
            return _intent_run(session, note, root, source_class, who, write, as_json, environ, clock,
                               owner_kept_act, trace)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    if command == 'evaluate':
        try:
            return _evaluate(session, root, note, as_json, environ, clock, stdin, reviews)
        except Exception as exc:
            return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)
    code, kind, payload = _tasks(root, clock)
    if kind == 'findings':
        return code, _findings(payload, as_json)
    try:
        return code, _render(payload, as_json)
    except Exception as exc:
        return 1, _findings(['cli: a step raised %s' % type(exc).__name__], as_json)


def main(argv, stdout, environ, clock, starter=None, capture=None, restore=None, stdin=None, requested_model=None,
         work_order=None):
    """Run one command; return 0, 1 or 2; never raise an Exception. environ is read by end, init, launch, approve,
    edit, reject, import, run and evaluate, after the parse, through in_runtime, and by decision record, accept,
    scope-review, readopt, done and main-run in the same
    way; store passes it to store_command.run, which reads it for the same names; defer passes it to
    defer_command.run, which reads it for open, limit, drop and close; tasks and status do not read it. stdin is
    None unless a caller passes one, and only evaluate reads it; the
    entry line passes sys.stdin. starter is None unless a caller passes one; the entry line passes the starter of src/aieos_runtime. capture and restore (task
    TASK-148) are None unless a caller passes them; the entry line passes the two functions of
    src/aieos_runtime.task_capture, and launch hands them to launcher.launch_outside only when both are given.
    requested_model (task TASK-206) is None unless a caller passes one; the entry line passes the starter's MODEL, and
    launch hands it to launcher.launch_outside only with capture and restore. work_order (task TASK-329) is None unless
    a caller passes it; the entry line passes mcp_server.work_order_for_tree(claude_starter.MCP_TREE) (task
    TASK-339)."""
    try:
        code, text = _run(argv, environ, clock, starter, capture, restore, stdin, requested_model, work_order)
    except Exception:
        return 1
    try:
        stdout.write(text)
        flush = getattr(stdout, 'flush', None)
        if flush is not None:
            flush()
    except Exception:
        return 1
    return code


def _clock():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)


if __name__ == '__main__':
    from aieos_runtime import claude_starter, task_capture
    sys.exit(main(sys.argv[1:], sys.stdout, os.environ, _clock, starter=claude_starter.starter,
                  capture=task_capture.capture, restore=task_capture.restore, stdin=sys.stdin,
                  requested_model=claude_starter.MODEL,
                  work_order=mcp_server.work_order_for_tree(claude_starter.MCP_TREE)))
