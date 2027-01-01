"""The launcher's core path of gov-AIEOS (task TASK-086; specification 7 revision 2, section 5; specification 5
revision 5, section 11 point 7; specification 3 revision 5, sections 1 and 2): start and end of one session over
adapter.start and adapter.end (TASK-051), callable by tests. Its own code starts no runtime: no process but through gitread, no
hook placed, no setting changed; the starter that the entry line of cli.py passes (src/aieos_runtime) is the caller's and
starts the pinned runtime; who decides each real launch is set by specification 7 :35.

``start(root, repo, task_id, adapter_name, holder, recorder, now, expires_at, ...)`` returns a mapping with exactly
START_KEYS and never raises once it is called with its signature (a keyword max_risk, which start no longer has, is a
TypeError of the call itself). It has no tier argument (TASK-117): the runtime's tier is read from the declaration at the
base, by the callee read_declaration (adapter_declaration.read_declaration), in the step "declaration" below. In order
(specification 7: the gone sessions' records, then recovery at start, then the expiry, then the Resume Check, then
the grant):

1. The arguments: root an absolute path (a drive letter followed by ":/" or ":\\", or a leading "/"), repo checked by
   gitread.form_error with the HEAD read's form and TIMEOUT, task_id TASK-<digits>, adapter_name, holder and recorder
   non-empty strings, now and expires_at timezone-aware UTC whole seconds with expires_at after now, base (TASK-106;
   default "main") a str that gitread.is_base_name accepts, every callee None or callable; a wrong one gives
   "refused" with reason "argument" and no callee called. A keyword max_risk is not accepted (the call itself raises
   TypeError). Production passes no read_declaration, so the tier comes from the declaration read.
1a. The gone sessions' records, before the expiry (task TASK-090; specification 5 section 11 point 10; specification
   7 :47): read_sessions(root, task_id) lists the sessions that hold stored reads for the task; for each, in order,
   session_leases(root, session_id, now) is read once and the session is skipped when any of its rows is unexpired at
   now, whatever the row's task and whatever "ended" says (a session whose lease row is still unexpired is not
   processed); otherwise stored_reads, then read_set_record.observe_gone with 'lease gone (released or expired)' and
   the recorder followed by " at the next start, for session " and the session id, as the core's own observation with
   no fencing token, written even when no read is stored; then remove_reads once the record is found present. Every
   outcome is a "gone_records: <session_id>: " line (the listing's own lines name the task), put first in the findings
   of every result after the arguments; a failure ends that session only, and start goes on.
2. (Task TASK-302: the core's expiry is step 3b3, after recovery at start.)
3. HEAD, read once through read by gitread's fixed form; an answer that is not exactly 40 lowercase hex characters
   gives "refused". AIEOS_BASE is the head_commit read here; step 3a finds it equal to the base branch's tip at that
   read.
3a. The base (task TASK-106; specification 7 revision 5, section 5): the local ref refs/heads/<base> is read once
   through read by gitread's rev-parse form, after the HEAD read and before the log read: an answer that is not a
   mapping with no error, exit 0 and bytes, or is not exactly 40 lowercase hex characters, gives "refused" with reason
   "base"; a HEAD that does not equal the ref's answer gives "not granted" with reason "base"; each with no session
   row opened and read_log, held, start and end not called. Only the local ref is read, nothing is fetched, and the
   ref can move after the read; a base out of form was refused in step 1 with reason "argument".
3b. The root (task TASK-109; specification 7 revision 7, section 5; DEF-0101): right after the base check and before
   the log read, the repository's configuration and then its status are read, each once through read. First the
   configuration (task TASK-110; specification 7 revision 8, section 5), by gitread's sixth form (gitread.CONFIG_LIST):
   an answer that is not a mapping, an error, a non-zero exit, output that is not bytes, a non-empty output that does
   not end in a NUL or a record with an empty key gives "refused" with reason "root" and a fixed finding that holds no
   byte of the answer; only then, any key (the text of a record up to its first newline, ASCII-lowercased) that begins
   with "filter." or equals "core.worktree" gives "not granted" with reason "root", the finding "root:
   configuration names filter driver or work tree keys: <n>" and at most 20 findings "root: key <repr of the key's
   bytes, cut to 80>", never a value; with no such key the status is read next. The status is read through gitread's
   status form (gitread.STATUS_HEAD
   followed by ":(exclude)" and writer.STATE_DIR, so the project-state directory is left out). A clean answer (no
   error, exit 0, no output) goes on. Any entry (a change against HEAD in the index or the working tree, or an
   untracked file) gives "not granted" with reason "root", the finding "root: <n> entries (changes against HEAD in
   the index or the working tree, or untracked files)" and at most 20 findings "root: <repr of the entry's path
   bytes>", in git's order. An answer that is not a mapping, an error, a non-zero exit, output that is not bytes, an
   entry out of the form [two status characters][space][path][NUL], an unterminated answer or a "##" entry gives
   "refused" with reason "root" (_root_entries parses the answer and raises nothing). Either way no session row is
   opened and read_log, held, start and end are not called.
3b2. Recovery at start (task TASK-302; DEF-0213; D-10698 (R)): recover(root, repo, recorder, now, head=<the head of
   step 3>, read, read_log, append and expire as given to start) (startup.recover) is called once, after the root
   check and before the core's expiry, since reconcile compensates only under an unexpired lease. A result other than
   "recovered", or an answer that is not a mapping, gives "refused" with reason "recover", with no session row opened,
   no expiry by start and no lease granted. After the gone records lines, that refusal's findings are, for a mapping
   answer, one "recover: result <r>, reason <r>" line, recover's findings each prefixed "recover: " and one "recover: "
   line for each non-empty list of what it appended, released, expired and left out; for any other answer, one line
   naming its type; a raise of recover gives the one line "recover: a step raised <type>".
   On "recovered" the same lines without the result line are kept in the findings of every later result, after the gone
   records lines. A line for a list shows at most 20 of its items: a mapping by its task_id, a text as it is, and
   otherwise the type name (for a mapping, of its task_id); a finding that is not a text gives no line, and findings
   that are not a list give none. What recover appended stands even when start refuses later. A start refused at HEAD,
   base or root runs neither recovery nor the expiry. Limits: a writer of the local store is not guarded against
   (DEF-0213); `aieos end` and the hooks do not run recovery; recovery walks every commit reachable from HEAD at every
   start, the time growing with the history up to startup's bound of commits, past which every start is refused; the
   first recovery on a repository whose commits name tasks without submissions appends one observation for each such
   commit.
3b3. The core's expiry, expire(root, now) (writer.expire_leases): the core's expiry runs before a grant (specification
   5 :112).
3b4. The stale-evidence trigger (task TASK-315; DEF-0030; master-plan.md :185, the session start): after the
   expiry (3b3) and before the declaration (3c), trigger(root, repo, <the head of step 3>, recorder, now, read,
   read_log and append) (stale_trigger.run_trigger, its default max_tasks and max_commits) is
   called once. A result other than "reconciled", a "reconciled" answer with no reconcile mapping, or an answer
   that is not a mapping gives "refused" with reason "stale_trigger", no session row opened and no lease granted.
   After the gone records and recover lines, the findings of the first two are "stale_trigger: result <r>,
   step <s>" (each a repr) and the trigger's findings each prefixed "stale_trigger: ", cut after the twentieth
   line (later lines are dropped); an answer that is not a mapping gives the one line "stale_trigger:
   run_trigger gave <type>, not a mapping"; a raise gives the one line "stale_trigger: a step raised <type>".
   On "reconciled" one line
   "stale_trigger: reconciled, <n> appended; uncovered by kind: <kind> <count>, ..." (or "none"; a kind is an
   uncovered entry's detail up to its first comma or colon, over the values' and reconcile's entries, except
   that reconcile's four decision-record details count under one kind each, without the record id (task
   TASK-339); at most 20 kinds are shown, followed by ", and <n> more kinds" when there are more) is kept in the
   findings of every later result, after the recover lines. What the trigger appended
   stands even when start refuses later. Limits: the trigger runs at every start and reads the log again. What
   follows holds for start's default callees only: a caller can replace the trigger, recover, the git reader,
   the log reader and the log appender through the trigger=, recover=, read=, read_log= and append= arguments
   of start. A constitution of the project's own that was not read or is out of its form (task TASK-385;
   reconcile_values._own_articles), and without one the policy and the fixed constitution missing too, a policy that
   cannot be read or that the policy reader refuses, a policy with no articles list or an empty one
   (reconcile_values._articles;
   run_trigger's step "articles"), a decision matrix that cannot be read (a project with a constitution of its own may
   have none, but a file at the root named docs counts as a matrix that cannot be read), an intent file that exists but
   cannot be read or
   decoded, an intent file whose path holds, above the file, a part that is not a folder, an intent file whose result
   from the matrix is form, revisions, entity or argument (stale_trigger._intent_failures), an intent path out of the
   path-name form (the same function), an id key whose file a rule of specification 2 section 10a refuses (a
   specification that names a requirement which cannot be read or is refused included), or a trigger that cannot
   reconcile, refuses every start until a decision or the head changes. An
   intent file that is missing with a path in the path-name form, or that no row of the matrix names (the
   reason no_row), refuses nothing:
   values_at leaves its entity out and it stays uncovered, and what then reaches stale.stale through reconcile
   is the entity's absence from the task's intent_current, which can make a record stale by intent_version
   (stale.py :168-:170) and so give an evidence.stale event. A log longer than the trigger's log bound
   (stale_trigger.MAX_TRIGGER_LOG_BYTES) refuses every start; the head does not lift that, and no change of
   the log lifts it either, since the log is only appended to and recover's appends only lengthen it; a log
   cut inside its last line is refused earlier, at recover (3b2), and never reaches the trigger; the trigger's
   reads and bytes bounds are counted afresh in each run_trigger call, so whether they are crossed depends on
   the head and the log, and a start is refused at each head and log where they are crossed; values_at's
   max_tasks (default 1000, at most 10000: stale_trigger._argument_findings and
   reconcile_values._arguments) refuses every start once the log holds more DONE
   tasks than it; since the log is only appended to, only a larger max_tasks lifts that, which for the default
   call is a change of the code (and, above 10000 DONE tasks, of both argument checks), not a decision;
   crossing reconcile's max_commits refuses nothing: its walk stops there, and a task whose accepted commit it
   did not reach is uncovered; the trigger's time is not bounded. As specification 4 section 7 item 4 says,
   nothing runs the trigger when a task is submitted; the next start does.
3c. The declaration (task TASK-117; specification 2 section 7.1; specification 5 section 11 point 14): after the
   recovery (3b2) and the expiry (3b3) and before the log read, read_declaration(repo, head, adapter_name) is called
   once, with the repo
   path and the head commit that step 3 gave and no run, never with the root argument. Step "base" (3a) has already
   found that head equal to the base branch's tip, so the declaration is read at that head. Its result "absent" (no
   declaration for the adapter at the base) gives a runtime tier of null, so check 7 fires with "the runtime has no
   declaration"; "low" gives the tier "low" (every declaration is read at its weakest, since no measurement resolves
   through the core); "refused", "error" or an answer out of form gives "refused" with reason "declaration", its
   findings kept, and no session row is opened and read_log, held, start and end are not called.
4. The log, read once by read_log(root), then execution.task_view over those bytes: its findings give "refused";
   then a task IN_PROGRESS (a lease still held after the expiry) gives "not granted" with reason "held", and any
   other state outside READY and REWORK gives "not granted" with reason "state"; all before adapter.start, with no
   session row opened and no end.
4a. The re-verify scheduler (task TASK-321; specification 4 section 7 item 5; DEF-0030): after the log read
   of step 4 and before execution.task_view, reverify.due(<the log bytes of step 4>, <the key "values" of the
   trigger's answer of 3b4>) is called once, when that answer holds a "values" mapping. One line
   "reverify: due <n>, failed <m>" (the numbers of due entries and failed answers over every DONE task), then
   the lines "reverify: due <task> <record id> (<reason>)" and
   "reverify: failed <task> <record id> answers <due id>", at most 20 of them (later lines are dropped), are kept
   in the findings of every later result, after the stale_trigger line. The step never refuses a start: an
   answer with no "values" mapping keeps the one line "reverify: the trigger gave no values mapping", and a
   raise (a log or values out of reverify.due's form) the one line "reverify: a step raised <type>"; start goes
   on. It appends nothing and changes no state; the list is derived again at every start, and a start refused
   at the log read or before it shows no reverify line. The check of the log before due is called (DEF-0030 (u3))
   is made by start's default trigger and by start's default recover (startup.recover), which refuses on a
   finding; each covers only the bytes it read, not lines appended after that read. Limits: "due" means derived
   and shown as due; carrying
   out a re-verify is an act outside the scheduler; an answer bound to a commit other than the trigger commit
   of the event that lists the id is not counted; a DONE task for which the trigger's values hold no current
   intent versions can never be answered, so its stale ids stay due; DONE is read without reconcile's
   evaluated_commit check.
4a2. The open claims of scope drift (task TASK-354; specification 4 section 7 item 2; DEF-0030): after the
   re-verify lines, scope_review.claims_at(repo, <the log bytes of step 4>, read) is computed, and one line with
   the number of open claims, the commits not judged and those held by a committed contract with no approval, then
   at most 20 claim lines, or one line "scope: nothing judged: <why>", are kept after the reverify lines. It never
   refuses, appends nothing and changes no state; a raise gives the one line "scope: a step raised <type>".
5. The session id, "launch-" followed by the first 32 hex characters of the SHA-256 of
   "<task_id> <now.isoformat()> <head_commit>".
6. The 22 inputs at HEAD: resume_inputs.git_inputs (ten), resume_log_inputs.log_inputs (seven), task_id, runtime
   {adapter, max_risk} (the adapter name the caller's, the tier the one step "declaration" gave) and task_view's
   log_seq, task_state and approved_contract_hash;
   code_sha256 the SHA-256 of the installed resume_check.py as it is on the disk at that moment (task TASK-385;
   specification 3 section 9). A project that holds src/aieos_bootstrap/resume_check.py at HEAD, as gov-AIEOS does,
   must hold the same file (base_files), or the inputs are refused; one that holds no such path needs none.
   A reader's findings give "refused" with the reason "inputs", no adapter.start call and no record; among them, in a
   project with rules of its own, a write path that is not the path of one file (task TASK-385). A constitution that is
   missing or refused ends a start earlier, with the reason "stale_trigger" (3b4); but where a project without one of
   its own holds the evaluation policy and the decision matrix at gov-AIEOS's paths, 3b4 takes the articles from the
   policy and does not read the fixed constitution, so one that is missing, was not read or is out of form ends the
   start here; without the matrix it ends at 3b4.
6a. The granted reading (task TASK-374; specification 2 section 7.1; decision matrix row A106): when the step
   "declaration" gave "low", adapter_declaration.granted_reading judges the contract of step 6 and the policy file at
   HEAD; when it answers "critical", that value takes the place of "low" in the inputs of this one start. Its line,
   the granted one or the refused one, begins "declaration: " and is kept after the scope lines, so the answer of the
   start shows it. Only a contract in the form of the drafting task of aieos run gets a line; another one, the
   drafting task of aieos import for one, gets none. Any project whose own policy file grants the reading gets it, so
   a start above "low" is not gov-AIEOS's alone.
7. adapter.start, which opens the session row and runs execution.execute (the Resume Check, its record, its state
   effect and the grant on CONTINUE or CONTINUE_WITH).
8. When no fencing token was granted and the row was opened (adapter.start's reason neither "argument" nor
   "session"), adapter.end at once with no token: a start without a grant is ended at once (specification 5 :112).

On a grant the result's environment is {AIEOS_SESSION_ID, AIEOS_ROOT, AIEOS_BASE}, the names the hooks and the MCP
server read; on anything else it is None. Every callee is a keyword argument whose default is taken at call time.

``end(root, task_id, session_id, fencing_token, now, write_set, allowlist, recorder, violation=False, ...)`` (task
TASK-089; specification 5 section 11 points 7 and 10; specification 7 section 5) returns a mapping with exactly
END_KEYS and never raises. It writes the session's observed read-set record and removes the stored reads before
adapter.end, the record before the release, and passes adapter.end's result in "end". In order:

1. The arguments: root an absolute Windows path (claude_code_channel.context_findings' form), task_id TASK-<digits>,
   session_id a non-empty string, fencing_token None or a mapping (its form is adapter.end's to check), now UTC whole
   seconds, violation a bool, every callee None or callable; a wrong one gives "refused" with reason "argument".
2. The path, by the session's own lease rows, read once by session_leases(root, session_id, now), every row of the
   session counting, whatever its task: "fenced" when the session has at least one row unexpired at now and every
   such row is the task's and holds a fencing_token equal to the given one; "held" when the session has any other row
   unexpired at now, which is refused with nothing written, nothing removed and no adapter.end; otherwise "gone". A
   refused or malformed answer gives "refused" with reason "lease_rows" and nothing done. violation only picks the
   gone path's reason: "violation", else "no fencing token given" when the token is None, else "lease gone (released
   or expired)".
3. The stored reads, read once by stored_reads(root, session_id, task_id).
4. The record: on "fenced", read_set_record.observe with the context {root, task_id, session_id, fencing_token,
   write_set, allowlist, recorder}; on "gone", read_set_record.observe_gone, as the core's own observation with no
   fencing token. The record is written even when no read is stored.
5. Once the record is found present ("written", "duplicate", or "refused" with core reason "conflict", its event id
   already holding a record), remove_reads(root, session_id, task_id); a refused or raising removal is named in the
   findings.
6. adapter.end(root, task_id, session_id, fencing_token, now, ...), its result passed in "end"; the result is "done"
   when it gave "done".

Failing closed: a refusal or a raise before the record, a "held" path, or a fenced record not found present gives
"refused" with no removal and no adapter.end, so no lease is released before its record; a gone record not found
present gives no removal, and adapter.end is still called, since no row of the session is unexpired.

The rulings, each this task's choice (decisions D-2673, D-2675, D-2681):
- max_risk null never grants: the Resume Check's check 7 fires with "the runtime has no declaration", and the
  decision is the highest fired one by its ORDER. The tier is not an argument of start (TASK-117): it is the Resume
  Check's runtime.max_risk from the answer of read_declaration, run at the base by the step "declaration"; the default
  read_declaration gives low (the only tier it names), absent (no tier, when there is no declaration), or refused or
  error (no tier; the launcher then refuses with reason "declaration"), and a declaration is unmeasured and read at
  its weakest (low), so a task above low is never granted through the core until the owner's measurement is
  backed, but for a drafting task in the form of step 6a, whose kind of work the policy file grants (TASK-374);
  a caller that
  passes its own read_declaration chooses the answer, as the tests do with a stand-in that may answer a higher tier
  only to exercise the path.
- A dependency not DONE makes check 5 fire BLOCKED on the grant path (DEF-0099); a dependency's stale_evidence is
  checked for form only (DEF-0100).
- Each run, the log is read twice: once here, whose bytes go to task_view and log_inputs, and once by execute; a
  change between the reads gives execute's "inputs" refusal, which fails closed. A lease taken between task_view and
  execute fails closed too: execute reads it, finds that it is not this session's own and refuses with reason "lease".

Stated limits: the observed read-set record is written at four call places: end writes it at the normal end and for the
gone session at the end after a violation or an expiry, with the reads' removal (TASK-089), start's step 1a writes it at
the next start, before the expiry, for a session gone with no end (TASK-090), and end_outside for `aieos end`; the declared
tier and the root (DEF-0101, which no longer blocks v0.1, D-11573; the root is checked before the grant by step 3b and, since task TASK-127, once more after the session by launch_outside; the tier is read at the
base, unmeasured and advisory: a statement, not a lock; check 0 is made by the Resume Check at every start and the base-tip check by step 3a). The base's limits
(TASK-106): the hook still makes no check 0 (specification 5 :121; specification 7 revision 5 :49); the base-name rule
of gitread.is_base_name is stricter than git's own, so a base that git accepts but the rule refuses is refused in step 1
with reason "argument"; `aieos launch` passes no base, so the default "main" holds, and an option for other bases is
open (specification 7 section 10 item 7). Step 1a's limits: with no later start of the task no record is written; a gone session that
stored no read is never listed; now is the caller's, so a now later than the real time reads a live lease as expired;
it writes records and removes reads even when start then refuses or does not grant; a session that can never be
processed keeps its reads and gives its line at every start; a project with no store gives a line at each start; the
listing, the rows and the reads are read at separate moments. end's limits: on the fail-closed paths the
session stays open, its lease held until it expires, for the next start or `aieos end`; a "held" session stays open
until expiry or end is called with its token, or `aieos end` ends it; a token mapping out of the store's form is checked
only by adapter.end, so on the gone path the record is written and the reads removed before adapter.end refuses it;
the lease rows are read at one moment, so a lease expiring before observe makes its fenced append refused; a record
found present as a conflict is the earlier record, so reads added after it are in no record and are removed with the
rest; write_set, allowlist and recorder are the caller's, checked only by observe's context check. As in adapter.py,
the store is the caller's (writer.open_store). adapter.end
returns before the session row is closed when the release raises or is refused otherwise, so the row then stays open
for `aieos end`; a raising start_session gives "session" with the row possibly present and not ended. code_sha256 is
the hash of the installed file as it is on the disk at that moment: a change of it after the import is not seen, and the
other modules of the installed AIEOS are named by no hash. Two starts of one task in the same second
at the same HEAD make the same session id, and the second is refused "started". One run at a time (the writer's
limit); the expiry's result is not checked against the task; every limit of git_inputs, log_inputs, adapter.start and
execute holds here. The root check's limits (TASK-109 and TASK-110), in plain words: (1) the configuration and then
the status are read, each once and one after the other, not atomically, before the grant: a change between the two
reads is acted on by the status read itself, a change after them is not seen (the log, the view and the inputs come
after them), and the root after the session is read once more by launch_outside (task TASK-127), whose limits are
stated there (DEF-0101); (2) the project-state
directory is left out, so a change to a tracked file inside it is not counted (only the task's own contract there is
covered, by check 0), and gitread's name rule accepts any name that begins with ".", and that this module passes
writer.STATE_DIR is pinned by a test only; (3) the ignore set is the repository's own ignore files and the clone's own
.git/info/exclude, the user's own global ignore file is meant not to be read (whether
git on a machine finds a home directory is not checked), so an untracked file those files do not list, a cache or
a tool file among them, refuses the launch, as does any uncommitted edit of the owner's; (4) a change of mode only, of
a symbolic link, of case only, of line endings only, a file flagged assume-unchanged or skip-worktree, a change inside
a submodule, a path outside the root, an unfinished merge, rebase or cherry-pick, stashes and other refs may not be
counted or are not looked at; (5) status is the first form of gitread that can make git start a program named in
configuration: no repository content can define a filter driver, but a driver named in the clone's own .git/config (or
a file it includes, or the configuration a linked worktree shares) is started for files whose attributes name it when
their stat data changed, and gitread cannot override driver names it does not know; since TASK-110 the
configuration read refuses the launch when a key begins with "filter." or equals "core.worktree", matched on the key
text only, so a clone that names a driver and uses none is refused (for example after git lfs install --local), and
other keys that change what the status read counts are not refused (core.excludesFile, core.ignoreStat,
core.sparseCheckout, core.sparseCheckoutCone, index.sparse, core.autocrlf, core.eol, core.attributesFile,
core.checkStat, core.trustctime, and attr.tree, which makes git read .gitattributes from a named tree (git 2.40 and
later; per git's documentation, not run here)), and the limits above still hold; this is a stated limit and a review
finding for INV-001, not a change to it, and it is carried to DEF-0101; (6) the workflow's check of
gitread.SUBCOMMANDS accepts exactly the six subcommands since its revision 17 (decision A66; revision 16 accepted
exactly the five); (7) the form needs a git that honours
GIT_OPTIONAL_LOCKS (2.15 or later; that floor is for this variable only) and accepts --no-renames,
--untracked-files=all and --ignore-submodules=all on status; the version in which each option appeared is not stated
here, no floor is claimed for the whole form, and the version is not checked; a git that refuses an option exits
non-zero, which refuses the launch with reason "root"; (8) the self-build's own use: the project root must be clean
to be launched from, so the owner's uncommitted edits refuse the launch; (9) the configuration read (TASK-110) has
its own limits: a bare clone is not refused by it, since the status read exits non-zero there and refuses the launch;
git's newer spelling ``git config list`` exists beside ``--list``, and if ``--list`` is ever removed the read fails and
the launch is refused (per git's documentation, not run here); and a partial clone can make git start a lazy fetch,
which can start the programs the transport names (per git's documentation, not run here): GIT_NO_LAZY_FETCH closes it
only from git 2.44, so a git before 2.44 is not closed, and refusing partial-clone keys would change the refused set
and is not done here.

Purity: it opens no file but the installed resume_check.py (_installed), reads no clock and no environment, and
starts no process but through gitread; __init__.py is not changed.

end_outside (task TASK-092; `aieos end <session>`, specification 7 :33, :48; specification 5 :112, :119) ends a
crashed session from outside the runtime and returns a mapping with exactly OUTSIDE_KEYS; it never raises. Its steps,
in order: argument; lease_rows (the session's rows read once,
in _path's form with the task_id checked); ended; then for each distinct task of the rows, in str sorted order,
stored_reads, record (observe_gone with 'no fencing token given' and the recorder followed by " outside the runtime,
for session ", the session id and ", its lease row possibly unexpired") and the stored reads' removal, whose failure
is named and does not stop the steps; then end (writer.end_session, which releases every lease of the session). A
refusal carries the reason of the step that refuses, "ended" among them; the stored reads' removal is no reason of its
own (its failure, a raise included, is a finding and the steps go on). A raise gives the reason the function's step
variable holds at that point, one of argument, lease_rows, stored_reads, record and end; "ended" is a refusal's reason
only. end_outside is
the record before the release: a refusal or a raise before every task's record is present ends nothing, so no lease
is released before its record. Its limits: it departs, and so does launch_outside where it calls it (TASK-094,
below), from specification 5 :125's "a session whose lease row is
still unexpired is not processed" (D-3047 (c1)), the recorder naming the possibly unexpired row; an expired row also
gets "no fencing token given"; a session with no lease row left gets no record; the rows, the reads, the records and
the end are read and written at separate moments, so a lease added to the session between them is released with no
record (a finding names it); a refusal before the end leaves the session open until its leases expire.

init_project (task TASK-095; `aieos init`, specification 7 :28) calls writer.init_layout once, looked up at call
time, and returns a mapping with exactly INIT_KEYS; it never raises. An answer is in form only as a writer.StoreResult
that is "done" with reason None, no findings and a non-empty tuple of str, or "refused" with a str reason and a tuple
of str findings; any other answer, or a raise, gives reason "init_layout". It creates nothing itself; the folders are
the writer's.

launch_outside (task TASK-094; `aieos launch`, specification 7 :34-35, sections 5 and 7) composes one launch from
outside the runtime and returns a mapping with exactly LAUNCH_KEYS; it never raises an Exception. It calls start with
no tier argument (TASK-117): the tier is the declaration read at the base, so it grants nothing while the base holds
no declaration for its adapter, and a declaration reads low at most; only the granted reading of start (step 6a,
TASK-374) can put critical in the place of low; on a grant it reads the contract's write
set by base_inputs.contract_at at the grant's head, adds the findings of the check of unfiled handoffs (task
TASK-348), checks the session's Work Order when work_order is given (task
TASK-329; a refusal calls no starter), calls the caller's starter with a copy of the environment, ends the
session in every case after a grant (end, or end_outside where end cannot take the session: launch_outside is a second
caller of end_outside beside `aieos end`), and writes the handoff file by handoff_file.write after an end that gave
"done", passing the grant's fencing token by the keyword fencing_token (task TASK-111) so that the commit the session
submitted is found in the event log (handoff_file.py's docstring states the lookup and its limits); the handoff's
findings, for "written" and "none" as for a refusal, join the launch's findings. A session that submitted ends by the
"gone" path, because the submission released its lease first; that is open (specification 7 section 7); the read-set
record of such a session carries the reason 'lease gone (released or expired)', and task TASK-111 changes no record.
With two task.submitted events that carry the token the launch still reports "done", with the lookup's finding among its
findings and the commit null. A grant whose token is None (an out-of-form grant with a str session id) takes
handoff_file.write's path without a token: commit null and no finding; a grant token that is neither None nor a mapping
is refused by handoff_file.write with reason "argument" and handled as any refused handoff. The shipped
command passes the starter of src/aieos_runtime, which starts the pinned runtime. launch_outside reads the
caller's clock twice and calls the caller's starter, the two exceptions to "reads no clock" and "starts no process but
through gitread" above: the starter does whatever the caller's code does; the core's own code starts no process. A
BaseException from work_order or starter is re-raised after the end and the handoff. Since TASK-125 a write set read at
the grant's head is refused, with reason "contract" and no starter call, when a path has the project-state directory as
its first segment (compared in any letter case, the name taken from writer.STATE_DIR) or a first segment that holds
"*", because such a segment may cover that directory. Since task TASK-126 the same refusal, with the finding of the
pattern rule, applies to the segment forms that `aieos run` refuses (a path that starts with "./", a segment "." or "..",
a segment that ends with "."), checked before the first-segment rules; a "*" after the first segment is still allowed.
Stated limits: a contract whose write set is read at the base by another reader (the hook, base_inputs) is not changed
here; the state commit is not automated, and the root's state after the session is read once by launch_outside (task TASK-127; advisory, see its docstring).

approval_act (task TASK-096; `aieos approve`, `aieos edit` and `aieos reject`, specification 1 section 12,
specification 7 section 4) records an approval, a rejection or an edit note of a task's drafted contract version and
returns a mapping with exactly APPROVAL_KEYS; it never raises an Exception. It writes through writer.append_event only:
for approve a contract-kind authority record (approval_binding kind contract, no outcome) and then task.approved citing
it; for reject the same binding with outcome fail and no state event; for edit a claim marked contract_edit, holding the
note as text, and no state event. It writes no acceptance-kind approval, so nothing it writes is counted by the
governor at acceptance. It reads the contract at HEAD through start's own reader, _head; that HEAD is the base
branch's tip is not checked here (the base-tip check is start's step 3a, not approval_act's), and the check that the contract equals the last drafted
version binds the approval to the drafted text whatever HEAD is. The source class and the name are the caller's
statement, not checked. approval_act reads the caller's clock once, an exception to "reads no clock" above.

import_task (task TASK-097; `aieos import`, specification 7 section 3 :29) makes and records a drafting task and
returns a mapping with exactly IMPORT_KEYS; it never raises an Exception. It drafts nothing: it fills a fixed
template with the task id and HEAD only (HEAD read through start's own reader, _head, and refused unless it is 40
lowercase hex), writes it through writer.write_contract and then appends task.drafted with the text's hash through
writer.append_event, and refuses a task id that already has events in the log. Reading the repository and drafting
the proposals are a launched session's, and every launch is decided as specification 7 :35 says. The contract
that it writes is found by
launch and approve since TASK-107 (base_inputs). import_task reads the caller's clock once, an exception to "reads no
clock" above, and writes through writer.write_contract and writer.append_event, the writer being the one module that
opens a file to write it.
Since task TASK-104 its root is an absolute Windows or POSIX path, as run_task's is, and TASK-097's limit
(a Windows root only) is closed for import; end, launch_outside and approval_act keep their Windows-only root (a stated
limit).

run_task (task TASK-098; `aieos run`, specification 7 section 3 :30, specification 1 section 12) records the intent
as a claim and makes and records one task; it returns a mapping with exactly RUN_KEYS and never raises an Exception.
It drafts nothing and runs no model: it classes the literal write set at the base by the project's own rules (refused
ones give none; project_rules), or read_base's if it has none, by scope_drift.path_class, each path as it is and in its
lowercased form against the rules with their patterns lowercased, failing closed to no class; a low class gives a
single task from a fixed template, anything else a drafting task from another fixed template, both ending owner_kept_act: true, or owner_kept_act: false
when the caller states the text false (task TASK-115: accepted only with source_class decision_agent, and refused when
a write path is under .github/, is the measurement protocol or is under docs/pre-genesis/measurements/, or, task
TASK-347, is one that _run_kept_path refuses). Each file of
the keyword trace (task TASK-163; specification 7 section 3) is written into the contract's traces_to, and into its
input_state.intent_versions with the SHA-256 of the UTF-8 text that base_files.read_file gives at the head read: step
"trace", after the intent's checks and before the contract is made; a file not read there refuses with reason "trace"
and nothing is written or appended. At the same step (task TASK-239; DEF-0192) the decision matrix is read at that head
and intent_map.map_intent_versions, which the evaluation uses, is given the traced files with those SHA-256 values and
that text: a matrix not read or a refusal of the mapper refuses with reason "trace" in the same way, so no contract is
made that names a file the matrix gives no version. With no trace the contract is made as before. Step argument takes
at most 100 distinct entries of a write path's form whose first character is an ASCII letter, digit or "_", without "#",
not a REQ, SPEC or ADR id and not beginning "owner_kept_act" in any letter case. It writes the contract through
writer.write_contract before any append, then appends the intent's
claim and task.drafted through writer.append_event; the claim names who stated the
intent, as approval_act's records do, with decision_ref for decision_agent (r3). run_task reads the caller's
clock once, an exception to "reads no clock" above. Since task TASK-104 it refuses with reason "intent", before
writer.write_contract, exactly when eventlog.append, given the log read at step "log", would answer "conflict" for the
intent's claim event (a dry run of eventlog.append with the event the real append gives it); nothing is written and
nothing is appended, and TASK-098's limit that the second statement of an intent under another name was refused only
after the contract was written is closed. Stated limits of that check: the check and the write are not one step, the
check sees the bytes read at step "log", so a race can still end in eventlog's "conflict" refusal after the write (seen
as reason "append"); the Windows-only roots of end, launch_outside and approval_act stay; who commits the files of the
tasks folder of the project-state directory (link 1 of DEF-0105) stays open; the second person's statement of the same
intent is not recorded, because run_task takes the intent id from the first claim of the record_id in the log, and a
refused statement appends nothing.
"""

import datetime
import hashlib
import pathlib
import re

from aieos_bootstrap import adapter
from aieos_bootstrap import adapter_declaration
from aieos_bootstrap import base_files
from aieos_bootstrap import base_inputs
from aieos_bootstrap import capture_submit, concept_form
from aieos_bootstrap import eventlog
from aieos_bootstrap import execution
from aieos_bootstrap import gitread
from aieos_bootstrap import handoff_file
from aieos_bootstrap import intent_map, project_constitution, project_rules
from aieos_bootstrap import read_set_record
from aieos_bootstrap import records
from aieos_bootstrap import resume_check
from aieos_bootstrap import resume_inputs
from aieos_bootstrap import resume_log_inputs
from aieos_bootstrap import reverify
from aieos_bootstrap import scope_drift
from aieos_bootstrap import scope_reconcile
from aieos_bootstrap import scope_review
from aieos_bootstrap import stale_trigger
from aieos_bootstrap import startup
from aieos_bootstrap import writer

START_KEYS = ('result', 'reason', 'findings', 'session_id', 'head_commit', 'decision', 'fencing_token', 'environment',
              'start', 'end')
TIMEOUT = 30
RISKS = ('low', 'medium', 'high', 'critical')
GRANT_STATES = ('READY', 'REWORK')
HEAD_ARGS = ('rev-parse', '--verify', '--end-of-options', 'HEAD')
RESUME_CHECK = 'src/aieos_bootstrap/resume_check.py'
SESSION_PREFIX = 'launch-'
OPENED_REFUSALS = ('argument', 'session')
END_KEYS = ('result', 'reason', 'findings', 'path', 'record', 'removed', 'end')
END_REASONS = ('argument', 'lease_rows', 'held', 'stored_reads', 'record', 'end')
FOUND_PRESENT = ('written', 'duplicate')
_ROOT = re.compile(r'[A-Za-z]:[/\\].*|/.*', re.DOTALL)
_TASK = re.compile(r'TASK-[0-9]+')
_HEX40 = re.compile(r'[0-9a-f]{40}')
_ZERO = datetime.timedelta(0)
_CALLEES = ('read', 'read_log', 'read_declaration', 'expire', 'start', 'end', 'check', 'append', 'grant',
            'release', 'held', 'start_session', 'end_session', 'release_lease_token', 'recover', 'trigger',
            'read_sessions', 'session_leases', 'stored_reads', 'remove_reads', 'observe_gone')
_GONE_FOR = ' at the next start, for session '


def _result(result, reason=None, findings=(), session_id=None, head_commit=None, decision=None, fencing_token=None,
            environment=None, started=None, ended=None, gone=()):
    return {'result': result, 'reason': reason, 'findings': [f for f in tuple(gone) + tuple(findings)
                                                             if isinstance(f, str)],
            'session_id': session_id, 'head_commit': head_commit, 'decision': decision, 'fencing_token': fencing_token,
            'environment': environment, 'start': started, 'end': ended}


def _recover_lines(out):
    """The "recover: " lines of a recover answer: its findings and one line for each non-empty list (TASK-302)."""
    found = out.get('findings')
    lines = ['recover: %s' % f for f in found if isinstance(f, str)] if isinstance(found, list) else []
    for key in ('appended', 'released', 'expired', 'left_out'):
        items = out.get(key)
        if isinstance(items, list) and items:
            shown = []
            for item in items[:20]:
                if isinstance(item, dict):
                    item = item.get('task_id')
                shown.append(item if isinstance(item, str) else type(item).__name__)
            lines.append('recover: %s %d: %s' % (key, len(items), ', '.join(shown)))
    return lines


_RECORD_DETAIL = 'decision record '
_RECORD_ENDS = (' not in the log', ' is not an ACCEPT decision', ' has no evaluated_commit',
                ' is ambiguous: its matches differ on evaluated_commit')


def _kind(entry):
    """The kind of an uncovered entry (TASK-315): its detail up to the first comma or colon, else a type name. Each
    of reconcile's four decision-record details is one kind without the record id, whatever the id holds (task
    TASK-339, AC4)."""
    detail = entry.get('detail') if isinstance(entry, dict) else None
    if not isinstance(detail, str):
        return type(detail).__name__
    if detail.startswith(_RECORD_DETAIL):
        for end in _RECORD_ENDS:
            if detail.endswith(end):
                return _RECORD_DETAIL.rstrip() + end
    return detail.replace(':', ',').split(',', 1)[0]


def _trigger_lines(out):
    """Step 3b4 (TASK-315): ([the one kept line], None) on "reconciled", else (None, at most 20 refusal lines)."""
    if not isinstance(out, dict):
        return None, ['stale_trigger: run_trigger gave %s, not a mapping' % type(out).__name__]
    recon = out.get('reconcile')
    if out.get('result') != 'reconciled' or not isinstance(recon, dict):
        given = out.get('findings')
        more = ['stale_trigger: %s' % f for f in given if isinstance(f, str)] if isinstance(given, list) else []
        return None, (['stale_trigger: result %r, step %r' % (out.get('result'), out.get('step'))] + more)[:20]
    counts = {}
    for entries in (out.get('values_uncovered'), recon.get('uncovered')):
        for entry in entries if isinstance(entries, list) else []:
            counts[_kind(entry)] = counts.get(_kind(entry), 0) + 1
    appended = recon.get('appended')
    shown = ', '.join('%s %d' % (k, counts[k]) for k in sorted(counts)[:20]) or 'none'
    if len(counts) > 20:
        shown += ', and %d more kinds' % (len(counts) - 20)
    return ['stale_trigger: reconciled, %d appended; uncovered by kind: %s'
            % (len(appended) if isinstance(appended, list) else 0, shown)], None


SCOPE_SHOWN = 20


def _scope_lines(log, repo, read):
    """Step 4a2 (DEF-0030; specification 4 section 7 item 2): the open claims of scope drift, never a refusal. One
    line with their number and at most SCOPE_SHOWN claim lines; when nothing is judged, one line that says why."""
    try:
        got = scope_review.claims_at(repo, log, read=read)
        if got['line'] is None:
            return ['scope: nothing judged: %s' % got['reason']]
        head = ('scope: %d open claim(s), %d commit(s) not judged, %d held by a committed contract with no approval '
                'in this log' % (len(got['claims']), got['left'], got['unapproved']))
        return [head] + ['scope: claim %s' % scope_review.claim_text(c) for c in got['claims'][:SCOPE_SHOWN]]
    except Exception as exc:
        return ['scope: a step raised %s' % type(exc).__name__]


REVERIFY_SHOWN = 20


def _reverify_lines(log, answer):
    """Step 4a (task TASK-321; specification 4 section 7 item 5): the kept lines of the re-verify scheduler,
    never a refusal. One line "reverify: due <n>, failed <m>" and at most REVERIFY_SHOWN entry lines; a raise, or
    an answer with no values mapping, gives the one line "reverify: ..." and start goes on."""
    try:
        values = answer.get('values') if isinstance(answer, dict) else None
        if not isinstance(values, dict):
            return ['reverify: the trigger gave no values mapping']
        found = reverify.due(log, values)
        lines = ['reverify: due %d, failed %d' % (sum(len(v['due']) for v in found.values()),
                                                  sum(len(v['failed']) for v in found.values()))]
        for task, entry in found.items():
            lines += ['reverify: due %s %s (%s)' % (task, d['record_id'], d['reason']) for d in entry['due']]
            lines += ['reverify: failed %s %s answers %s' % (task, f['record_id'], f['refers_to'])
                      for f in entry['failed']]
        return lines[:1 + REVERIFY_SHOWN]
    except Exception as exc:
        return ['reverify: a step raised %s' % type(exc).__name__]


def _text(value):
    return isinstance(value, str) and value != ''


def _utc_whole(value):
    return (isinstance(value, datetime.datetime) and value.tzinfo is not None and value.utcoffset() == _ZERO
            and value.microsecond == 0)


def _base_finding(base):
    """The finding for a base that gitread.is_base_name refuses, or None (TASK-106 AC1)."""
    if gitread.is_base_name(base):
        return None
    shown = repr(base[:60]) if isinstance(base, str) else type(base).__name__
    return ('argument: base %s is not a base branch name of specification 7 revision 5 (1 to 100 of the ASCII letters, '
            'digits, ".", "_", "-" and "/"; split on "/", every part non-empty, beginning with a letter or a digit and '
            'not ending in "." or ".lock"; ".." nowhere)' % shown)


def _argument_findings(root, repo, task_id, adapter_name, holder, recorder, now, expires_at, callees, base='main'):
    found = []
    if not (isinstance(root, str) and _ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute path')
    why = gitread.form_error(repo, list(HEAD_ARGS), TIMEOUT)
    if why is not None:
        found.append('argument: repo: %s' % why)
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    for name, value in (('adapter_name', adapter_name), ('holder', holder), ('recorder', recorder)):
        if not _text(value):
            found.append('argument: %s is not a non-empty string' % name)
    base_found = _base_finding(base)
    if base_found is not None:
        found.append(base_found)
    times = True
    for name, value in (('now', now), ('expires_at', expires_at)):
        if not _utc_whole(value):
            found.append('argument: %s is not a timezone-aware datetime in UTC with whole seconds' % name)
            times = False
    if times and not expires_at > now:
        found.append('argument: expires_at is not after now')
    for name, value in zip(_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _head(read, repo):
    """Step 3: the head_commit, or (None, findings)."""
    r = read(repo, list(HEAD_ARGS), TIMEOUT)
    if not (isinstance(r, dict) and r.get('error') is None and r.get('exit') == 0 and isinstance(r.get('out'), bytes)):
        return None, ['head: rev-parse HEAD gave no answer (%r)' % (r.get('error') if isinstance(r, dict) else r,)]
    try:
        head = r['out'].decode('ascii').strip()
    except UnicodeDecodeError:
        return None, ['head: rev-parse HEAD gave a non-ASCII answer']
    if _HEX40.fullmatch(head) is None:
        return None, ['head: rev-parse HEAD gave %r, not 40 lowercase hex characters' % head[:80]]
    return head, None


def _base_tip(read, repo, base, head):
    """Step 3a (TASK-106): (None, None) when HEAD is the tip of refs/heads/<base>, else ("refused" or "not granted",
    findings)."""
    name = 'refs/heads/%s' % base
    r = read(repo, ['rev-parse', '--verify', '--end-of-options', name], TIMEOUT)
    if not (isinstance(r, dict) and r.get('error') is None and r.get('exit') == 0 and isinstance(r.get('out'), bytes)):
        return 'refused', ['base: rev-parse %s gave no answer (%r)' % (name, r.get('error') if isinstance(r, dict) else r)]
    try:
        tip = r['out'].decode('ascii').strip()
    except UnicodeDecodeError:
        return 'refused', ['base: rev-parse %s gave a non-ASCII answer' % name]
    if _HEX40.fullmatch(tip) is None:
        return 'refused', ['base: rev-parse %s gave %r, not 40 lowercase hex characters' % (name, tip[:80])]
    if tip != head:
        return 'not granted', ['base: HEAD %s is not the tip %s of %s' % (head, tip, name)]
    return None, None


_STATUS_CHARS = frozenset(b' MTADRCU?!')
_ROOT_SHOWN = 20


def _root_entries(output):
    """Step 3b (TASK-109 AC3): (the path bytes of every entry of git status --porcelain=v1 -z, None) or (None, a
    finding). Pure; raises nothing. An entry is two status characters, a space, a non-empty path and a NUL."""
    if not isinstance(output, bytes):
        return None, 'root: git status gave output that is not bytes'
    parts = output.split(b'\0')
    if parts[-1] != b'':
        return None, 'root: git status gave an answer that does not end in the NUL of its last entry'
    entries = []
    for part in parts[:-1]:
        if part[:2] == b'##':
            return None, 'root: git status gave a branch entry (%r)' % part[:80]
        if len(part) < 4 or part[0] not in _STATUS_CHARS or part[1] not in _STATUS_CHARS or part[2:3] != b' ':
            return None, 'root: git status gave an entry out of form (%r)' % part[:80]
        entries.append(part[3:])
    return entries, None


_CONFIG_SHOWN = 20
_CONFIG_KEY_CUT = 80


def _config_keys(output):
    """Step 3b (TASK-110 AC3): (the refused keys of git config --list -z in output order, None) or (None, a finding). A
    key is refused when, ASCII-lowercased, it begins with b'filter.' or equals b'core.worktree'. The output must be
    bytes, end in a NUL (b'' is zero records) and hold no record with an empty key; each record is a key and a value
    split at the first newline, a record with no newline being a key with no value. A malformed answer gives a finding
    whatever keys it holds, and a finding holds no byte of the answer. Pure; raises nothing."""
    if not isinstance(output, bytes):
        return None, 'root: the configuration answer is not bytes'
    parts = output.split(b'\0')
    if parts[-1] != b'':
        return None, 'root: the configuration answer does not end in NUL'
    refused = []
    for part in parts[:-1]:
        key = part.split(b'\n', 1)[0]
        if key == b'':
            return None, 'root: the configuration answer has an empty key'
        low = key.lower()
        if low.startswith(b'filter.') or low == b'core.worktree':
            refused.append(key)
    return refused, None


def _root(read, repo, keep=None):
    """Step 3b (TASK-109, TASK-110): (None, None) when the root is untouched, else ("refused" or "not granted",
    findings). The configuration is read first, once; only a clean answer lets the status be read. When keep is a
    list, the status answer's bytes are appended to it once the answer is in form as a read (TASK-227); the result is
    the same with or without it."""
    c = read(repo, list(gitread.CONFIG_LIST), TIMEOUT)
    if not (isinstance(c, dict) and c.get('error') is None and c.get('exit') == 0):
        shown = (c.get('error'), c.get('exit')) if isinstance(c, dict) else type(c).__name__
        return 'refused', ['root: git config gave no answer (%r)' % (shown,)]
    keys, found = _config_keys(c.get('out'))
    if found is not None:
        return 'refused', [found]
    if keys:
        return 'not granted', (['root: configuration names filter driver or work tree keys: %d' % len(keys)] +
                               ['root: key ' + repr(k[:_CONFIG_KEY_CUT]) for k in keys[:_CONFIG_SHOWN]])
    r = read(repo, list(gitread.STATUS_HEAD) + [':(exclude)' + writer.STATE_DIR], TIMEOUT)
    if not (isinstance(r, dict) and r.get('error') is None and r.get('exit') == 0 and isinstance(r.get('out'), bytes)):
        shown = (r.get('error'), r.get('exit')) if isinstance(r, dict) else r
        return 'refused', ['root: git status gave no answer (%r)' % (shown,)]
    if keep is not None:
        keep.append(r['out'])
    entries, found = _root_entries(r['out'])
    if found is not None:
        return 'refused', [found]
    if entries:
        return 'not granted', (['root: %d entries (changes against HEAD in the index or the working tree, or untracked '
                                'files)' % len(entries)] + ['root: %r' % e for e in entries[:_ROOT_SHOWN]])
    return None, None


def session_id_of(task_id, now, head_commit):
    """Step 5: "launch-" followed by the first 32 hex characters of the SHA-256 of "<task_id> <now.isoformat()>
    <head_commit>"."""
    text = '%s %s %s' % (task_id, now.isoformat(), head_commit)
    return SESSION_PREFIX + hashlib.sha256(text.encode('utf-8')).hexdigest()[:32]


def _installed():
    """The bytes of the installed resume_check.py as it is on the disk now, at the place the running check came from."""
    return pathlib.Path(resume_check.__file__).read_bytes()


_NO_FOLDER = tuple(['%s is a %s' % (name, kind)] for name in ('src', 'src/aieos_bootstrap')
                   for kind in ('blob, not a tree', 'symbolic link', 'submodule'))  # base_files' own words


def _engine(repo, head, read):
    """Step 6 (task TASK-385): (the SHA-256 of the installed resume_check.py, None), or (None, findings) when it was not
    read, or when the project holds a file at RESUME_CHECK that was not read or is not the same file, so that no start
    takes a project's other check for the one that judges. A change of the installed file after the import is not seen.
    A project that holds no such path needs none, also where "src" or "src/aieos_bootstrap" is a file, a symbolic link
    or a submodule and no folder (task TASK-398; DEF-0271). What lies behind such a link or in such a submodule is not
    looked at, so another resume_check.py there is not seen; the installed one judges the start in every case."""
    try:
        code = hashlib.sha256(_installed()).hexdigest()
    except Exception as exc:
        return None, ['the installed resume_check.py was not read: %s' % type(exc).__name__]
    own, found = base_files.read_file(repo, head, RESUME_CHECK, read)
    if project_rules.is_missing(found, RESUME_CHECK) or found in _NO_FOLDER:
        return code, None
    if found is not None:
        return None, ['%s: %s' % (RESUME_CHECK, f) for f in found]
    if hashlib.sha256(own['text'].encode('utf-8')).hexdigest() != code:
        return None, ['%s in this project is not the resume_check.py of the AIEOS that is running, so the check that '
                      'judges the start cannot be named' % RESUME_CHECK]
    return code, None


def _inputs(repo, head, task_id, log, read, adapter_name, max_risk, view):
    """Step 6: (the 22 inputs, code_sha256, None), or (None, None, findings)."""
    given, found = resume_inputs.git_inputs(repo, head, task_id, log, read)
    if found is not None:
        return None, None, ['inputs: git_inputs: %s' % f for f in found]
    logged, found = resume_log_inputs.log_inputs(repo, head, task_id, log, read)
    if found is not None:
        return None, None, ['inputs: log_inputs: %s' % f for f in found]
    code_sha256, found = _engine(repo, head, read)
    if found is not None:
        return None, None, ['inputs: %s' % f for f in found]
    inputs = dict(given)
    inputs.update(logged)
    inputs.update({'task_id': task_id, 'runtime': {'adapter': adapter_name, 'max_risk': max_risk},
                   'log_seq': view['log_seq'], 'task_state': view['task_state'],
                   'approved_contract_hash': view['approved_contract_hash']})
    if set(inputs) != resume_check.INPUT_KEYS:
        return None, None, ['inputs: the keys are not resume_check.INPUT_KEYS']
    return inputs, code_sha256, None


def _declaration(read_declaration, repo, head, adapter_name):
    """Step 3c (TASK-117 AC3): (the runtime's max_risk, None) or (None, findings). The seam is called once with the
    repo, the head commit and the adapter name, and no run. Its result "absent" gives max_risk None (check 7 then fires
    with "the runtime has no declaration"), "low" gives the tier it names (the real read names only "low"; a test stand-in
    may name a higher tier, which the Resume Check still compares); "refused", "error" and any answer out of form give
    findings and no tier, so no lease is granted."""
    got = read_declaration(repo, head, adapter_name)
    if not isinstance(got, dict):
        return None, ['declaration: read_declaration gave %s, not a mapping' % type(got).__name__]
    result = got.get('result')
    if result == 'absent':
        return None, None
    if result == 'low':
        tier = got.get('max_risk')
        if isinstance(tier, str) and tier in RISKS:
            return tier, None
        return None, ['declaration: the declaration read gave result low with a tier out of form']
    given = got.get('findings')
    more = ['declaration: %s' % f for f in given if isinstance(f, str)] if isinstance(given, (list, tuple)) else []
    return None, ['declaration: the read answered %s; only absent and low go on, so no lease is granted' % (
        repr(result) if isinstance(result, str) else type(result).__name__)] + more


def _granted_reading(repo, head, inputs, read):
    """Step 6a (TASK-374): the lines of the granted reading; a granted one puts its tier in inputs' runtime. Only the
    tier "low" is ever replaced, so a missing declaration and a stand-in's higher tier stay as they are."""
    if inputs['runtime']['max_risk'] != 'low':
        return []
    got = adapter_declaration.granted_reading(repo, head, inputs['contract'], read)
    if got['max_risk'] is not None:
        inputs['runtime'] = dict(inputs['runtime'], max_risk=got['max_risk'])
    return ['declaration: %s' % f for f in got['findings']]


def _gone_session(root, task_id, session_id, now, recorder, session_leases, stored_reads, remove_reads,
                  observe_gone):
    """Step 1a for one listed session (TASK-090 AC4 to AC6): its "gone_records: <session_id>: " lines. _path,
    _present, _conflict and _store_findings are end's; the stored_reads check and the removal are a small stated
    parallel of end's. A raise names the call in progress and keeps the lines already built (TASK-090 AC5)."""
    head = 'gone_records: %s: ' % session_id
    lines = []
    call = 'session_leases'
    try:
        path, found = _path(session_leases(root, session_id, now), task_id, None, now)
        if found:
            return [head + f for f in found]
        if path != 'gone':
            return [head + 'skipped, a lease row is unexpired']
        call = 'stored_reads'
        got = stored_reads(root, session_id, task_id)
        reads = getattr(got, 'value', None)
        if getattr(got, 'result', None) != 'done' or not isinstance(reads, list):
            return [head + f for f in _store_findings('stored_reads', got)]
        call = 'observe_gone'
        record = observe_gone(root, task_id, session_id, list(reads), read_set_record.GONE_WHY[1], now,
                              recorder + _GONE_FOR + session_id)
        if not _present(record):
            given = record.get('findings') if isinstance(record, dict) else None
            more = [f for f in given if isinstance(f, str)] if isinstance(given, list) else []
            return [head + f for f in ['record: the record was not found present'] + more]
        if _conflict(record):
            lines.append(head + 'record: a record is already present under its event id (conflict)')
        lines.append(head + 'record %s' % record['result'])
        call = 'remove_reads'
        removed = remove_reads(root, session_id, task_id)
        if getattr(removed, 'result', None) != 'done':
            return lines + [head + f for f in _store_findings('remove_reads', removed)]
        return lines[:-1] + [head + 'record %s, %r reads removed' % (record['result'],
                                                                    getattr(removed, 'value', None))]
    except Exception as exc:  # AC5: the callee in progress named, the lines already built kept
        return lines + [head + '%s: a step raised %s' % (call, type(exc).__name__)]


def _gone_records(root, task_id, now, recorder, read_sessions, session_leases, stored_reads, remove_reads,
                  observe_gone):
    """Step 1a (TASK-090 AC4 to AC6): the gone sessions' records before the expiry, as "gone_records: " lines; a
    failure ends its session only; never raises."""
    head = 'gone_records: %s: ' % task_id
    try:
        listing = read_sessions(root, task_id)
        if getattr(listing, 'result', None) != 'done':
            return [head + f for f in _store_findings('read_sessions', listing)]
        ids = getattr(listing, 'value', None)
        if not (isinstance(ids, list) and all(_text(i) for i in ids)):
            return [head + 'read_sessions gave a value that is not a list of non-empty strings']
    except Exception as exc:  # AC5: a failing listing ends the step only
        return [head + 'read_sessions raised %s' % type(exc).__name__]
    lines = []
    for session_id in ids:
        try:
            lines.extend(_gone_session(root, task_id, session_id, now, recorder, session_leases, stored_reads,
                                       remove_reads, observe_gone))
        except Exception as exc:  # AC5: a failing session ends that session only
            lines.append('gone_records: %s: a step raised %s' % (session_id, type(exc).__name__))
    return lines


def start(root, repo, task_id, adapter_name, holder, recorder, now, expires_at, read=None, read_log=None,
          read_declaration=None, expire=None, start=None, end=None, check=None, append=None, grant=None, release=None,
          held=None, start_session=None, end_session=None, release_lease_token=None, read_sessions=None,
          session_leases=None, stored_reads=None, remove_reads=None, observe_gone=None, base='main', recover=None,
          trigger=None):
    """Start one session (TASK-086 AC1 to AC7; TASK-090 AC3 to AC6; TASK-106 AC1 and AC2, the keyword base; TASK-117
    AC3, the keyword read_declaration in place of the argument max_risk): a mapping with exactly START_KEYS; never
    raises once it is called with its signature (a keyword max_risk, which start no longer has, is a TypeError of the
    call itself)."""
    callees = (read, read_log, read_declaration, expire, start, end, check, append, grant, release, held,
               start_session, end_session, release_lease_token, recover, trigger, read_sessions, session_leases,
               stored_reads, remove_reads, observe_gone)
    try:
        found = _argument_findings(root, repo, task_id, adapter_name, holder, recorder, now, expires_at, callees, base)
    except Exception as exc:  # AC1: an argument whose own methods raise
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if found:
        return _result('refused', 'argument', found)
    read = gitread.run if read is None else read
    read_log = writer.read_log if read_log is None else read_log
    read_declaration = adapter_declaration.read_declaration if read_declaration is None else read_declaration
    expire = writer.expire_leases if expire is None else expire
    recover = startup.recover if recover is None else recover
    trigger = stale_trigger.run_trigger if trigger is None else trigger
    start = adapter.start if start is None else start
    end = adapter.end if end is None else end
    read_sessions = writer.read_sessions if read_sessions is None else read_sessions
    session_leases = writer.session_leases if session_leases is None else session_leases
    stored_reads = writer.stored_reads if stored_reads is None else stored_reads
    remove_reads = writer.remove_reads if remove_reads is None else remove_reads
    observe_gone = read_set_record.observe_gone if observe_gone is None else observe_gone
    try:
        gone = _gone_records(root, task_id, now, recorder, read_sessions, session_leases, stored_reads, remove_reads,
                             observe_gone)
    except Exception as exc:  # AC5: the step never stops start
        gone = ['gone_records: %s: the step raised %s' % (task_id, type(exc).__name__)]
    step = 'head'
    head = session_id = None
    try:
        head, found = _head(read, repo)
        if found:
            return _result('refused', 'head', found, gone=gone)
        step = 'base'
        outcome, found = _base_tip(read, repo, base, head)
        if outcome is not None:
            return _result(outcome, 'base', found, head_commit=head, gone=gone)
        step = 'root'
        outcome, found = _root(read, repo)
        if outcome is not None:
            return _result(outcome, 'root', found, head_commit=head, gone=gone)
        step = 'recover'
        recovered = recover(root, repo, recorder, now, head=head, read=read, read_log=read_log, append=append,
                            expire=expire)
        if not isinstance(recovered, dict):
            return _result('refused', 'recover', ['recover: recover gave %s, not a mapping' % type(recovered).__name__],
                           head_commit=head, gone=gone)
        if recovered.get('result') != 'recovered':
            found = ['recover: result %r, reason %r' % (recovered.get('result'), recovered.get('reason'))]
            return _result('refused', 'recover', found + _recover_lines(recovered), head_commit=head, gone=gone)
        gone = list(gone) + _recover_lines(recovered)
        step = 'expire'
        expired = expire(root, now)
        if not isinstance(expired, list):
            return _result('refused', 'expire', ['expire: expire_leases gave %s, not a list' % type(expired).__name__],
                           head_commit=head, gone=gone)
        step = 'stale_trigger'
        answer = trigger(root, repo, head, recorder, now, read=read, read_log=read_log, append=append)
        kept, found = _trigger_lines(answer)
        if found:
            return _result('refused', 'stale_trigger', found, head_commit=head, gone=gone)
        gone = list(gone) + kept
        step = 'declaration'
        max_risk, found = _declaration(read_declaration, repo, head, adapter_name)
        if found:
            return _result('refused', 'declaration', found, head_commit=head, gone=gone)
        step = 'log'
        log = read_log(root)
        if not isinstance(log, bytes):
            return _result('refused', 'log', ['log: read_log gave %s, not bytes' % type(log).__name__],
                           head_commit=head, gone=gone)
        step = 'reverify'
        gone = list(gone) + _reverify_lines(log, answer)
        step = 'scope'
        gone = list(gone) + _scope_lines(log, repo, read)
        step = 'view'
        view, found = execution.task_view(log, root, task_id, now, held=held)
        if found is not None:
            return _result('refused', 'view', found, head_commit=head, gone=gone)
        if view['task_state'] == 'IN_PROGRESS':
            return _result('not granted', 'held', ['held: a lease is held on %s after the expiry' % task_id],
                           head_commit=head, gone=gone)
        if view['task_state'] not in GRANT_STATES:
            return _result('not granted', 'state', ['state: %s is in %s' % (task_id, view['task_state'])],
                           head_commit=head, gone=gone)
        session_id = session_id_of(task_id, now, head)
        step = 'inputs'
        inputs, code_sha256, found = _inputs(repo, head, task_id, log, read, adapter_name, max_risk, view)
        if found:
            return _result('refused', 'inputs', found, session_id, head, gone=gone)
        gone = list(gone) + _granted_reading(repo, head, inputs, read) + _rule_lines(repo, head, read)
        step = 'start'
        started = start(root, task_id, session_id, holder, inputs, code_sha256, expires_at, recorder, now,
                        start_session=start_session, read_log=read_log, append=append, grant=grant, release=release,
                        held=held, check=check)
    except Exception as exc:  # AC7: no exception escapes; a raising step opens no row this module knows of
        return _result('refused', step, ['%s: a step raised %s' % (step, type(exc).__name__)], session_id, head,
                       gone=gone)
    if not isinstance(started, dict):
        return _result('refused', 'start', ['start: adapter.start gave %s, not a mapping' % type(started).__name__],
                       session_id, head, gone=gone)
    decision = started.get('decision')
    token = started.get('fencing_token')
    if started.get('result') == 'done' and token is not None:
        environment = {'AIEOS_SESSION_ID': session_id, 'AIEOS_ROOT': root, 'AIEOS_BASE': head}
        return _result('granted', None, [], session_id, head, decision, token, environment, started, gone=gone)
    reason = started.get('reason')
    given = started.get('findings')
    findings = [f for f in given if isinstance(f, str)] if isinstance(given, (list, tuple)) else []
    if started.get('result') != 'done' and reason in OPENED_REFUSALS:
        return _result('refused', reason, findings, session_id, head, decision, started=started, gone=gone)
    try:
        ended = end(root, task_id, session_id, None, now, release_lease_token=release_lease_token,
                    end_session=end_session)
    except Exception as exc:  # AC7
        return _result('refused', 'end', findings + ['end: adapter.end raised %s' % type(exc).__name__], session_id,
                       head, decision, started=started, gone=gone)
    if not (isinstance(ended, dict) and ended.get('result') == 'done'):
        given = ended.get('findings') if isinstance(ended, dict) else None
        more = [f for f in given if isinstance(f, str)] if isinstance(given, (list, tuple)) else []
        return _result('refused', 'end', findings + ['end: adapter.end did not end the session'] + more, session_id,
                       head, decision, started=started, ended=ended, gone=gone)
    if started.get('result') != 'done':
        return _result('refused', reason, findings, session_id, head, decision, started=started, ended=ended,
                       gone=gone)
    return _result('not granted', 'decision', ['decision: %r granted no lease' % (decision,)], session_id, head,
                   decision, started=started, ended=ended, gone=gone)


# ---- end (task TASK-089) ----

_WINDOWS_ROOT = re.compile(r'[A-Za-z]:[/\\].*', re.DOTALL)
_ROW_KEYS = frozenset({'task_id', 'fencing_token', 'expires_at'})
_END_CALLEES = ('release_lease_token', 'end_session', 'session_leases', 'stored_reads', 'remove_reads', 'observe',
                'observe_gone')


def _end_result(result, reason=None, findings=(), path=None, record=None, removed=None, ended=None):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)], 'path': path,
            'record': record, 'removed': removed, 'end': ended}


def _end_argument_findings(root, task_id, session_id, fencing_token, now, violation, callees):
    found = []
    if not (isinstance(root, str) and _WINDOWS_ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute Windows path')
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    if not _text(session_id):
        found.append('argument: session_id is not a non-empty string')
    if not (fencing_token is None or isinstance(fencing_token, dict)):
        found.append('argument: fencing_token is neither None nor a mapping')
    if not _utc_whole(now):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    if type(violation) is not bool:
        found.append('argument: violation is not a bool')
    for name, value in zip(_END_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _store_findings(name, answer):
    given = getattr(answer, 'findings', None)
    more = [f for f in given if isinstance(f, str)] if isinstance(given, (list, tuple)) else []
    head = '%s: %s gave %r (%r)' % (name, name, getattr(answer, 'result', None), getattr(answer, 'reason', None))
    return [head] + more


def _aware(value):
    return isinstance(value, datetime.datetime) and value.tzinfo is not None and value.utcoffset() == _ZERO


def _path(answer, task_id, fencing_token, now):
    """Step 2: ("fenced" | "held" | "gone", None), or (None, findings) for a refused or malformed answer."""
    if getattr(answer, 'result', None) != 'done':
        return None, _store_findings('session_leases', answer)
    value = getattr(answer, 'value', None)
    if not (isinstance(value, dict) and set(value) == {'ended', 'leases'} and type(value['ended']) is bool
            and isinstance(value['leases'], list)):
        return None, ['lease_rows: session_leases gave a value that is not {ended: a bool, leases: a list}']
    for row in value['leases']:
        if not (isinstance(row, dict) and set(row) == _ROW_KEYS and _aware(row['expires_at'])):
            return None, ['lease_rows: a lease row is not a mapping of task_id, fencing_token and a UTC expires_at']
    unexpired = [row for row in value['leases'] if row['expires_at'] > now]
    if not unexpired:
        return 'gone', None
    if fencing_token is not None and all(row['task_id'] == task_id and row['fencing_token'] == fencing_token
                                         for row in unexpired):
        return 'fenced', None
    return 'held', None


def _gone_reason(violation, fencing_token):
    if violation:
        return read_set_record.GONE_WHY[0]
    if fencing_token is None:
        return read_set_record.GONE_WHY[2]
    return read_set_record.GONE_WHY[1]


def _conflict(record):
    core = record.get('core')
    return (record.get('result') == 'refused' and record.get('reason') == 'core' and isinstance(core, dict)
            and core.get('result') == 'refused' and core.get('reason') == 'conflict')


def _present(record):
    """Step 5's test: the record is found present when written, a duplicate, or a core "conflict"."""
    return isinstance(record, dict) and (record.get('result') in FOUND_PRESENT or _conflict(record))


def end(root, task_id, session_id, fencing_token, now, write_set, allowlist, recorder, violation=False,
        release_lease_token=None, end_session=None, session_leases=None, stored_reads=None, remove_reads=None,
        observe=None, observe_gone=None):
    """End one session (TASK-089 AC1 to AC7; TASK-086 AC8): the record before the release, then the stored reads'
    removal, then adapter.end; a mapping with exactly END_KEYS; never raises."""
    callees = (release_lease_token, end_session, session_leases, stored_reads, remove_reads, observe, observe_gone)
    try:
        found = _end_argument_findings(root, task_id, session_id, fencing_token, now, violation, callees)
    except Exception as exc:  # AC1: an argument whose own methods raise
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if found:
        return _end_result('refused', 'argument', found)
    session_leases = writer.session_leases if session_leases is None else session_leases
    stored_reads = writer.stored_reads if stored_reads is None else stored_reads
    remove_reads = writer.remove_reads if remove_reads is None else remove_reads
    observe = read_set_record.observe if observe is None else observe
    observe_gone = read_set_record.observe_gone if observe_gone is None else observe_gone
    step = 'lease_rows'
    path = None
    try:
        path, found = _path(session_leases(root, session_id, now), task_id, fencing_token, now)
        if found:
            return _end_result('refused', 'lease_rows', found)
        if path == 'held':
            return _end_result('refused', 'held', ['held: the session has an unexpired lease row that is not the '
                                                   "task's own with the given token"])
        step = 'stored_reads'
        got = stored_reads(root, session_id, task_id)
        reads = getattr(got, 'value', None)
        if getattr(got, 'result', None) != 'done' or not isinstance(reads, list):
            return _end_result('refused', 'stored_reads', _store_findings('stored_reads', got), path)
        step = 'record'
        if path == 'fenced':
            context = {'root': root, 'task_id': task_id, 'session_id': session_id, 'fencing_token': fencing_token,
                       'write_set': write_set, 'allowlist': allowlist, 'recorder': recorder}
            record = observe(context, list(reads), now)
        else:
            record = observe_gone(root, task_id, session_id, list(reads), _gone_reason(violation, fencing_token), now,
                                  recorder)
    except Exception as exc:  # AC7: a raise before the record writes nothing more and releases nothing
        if not (step == 'record' and path == 'gone'):
            return _end_result('refused', step, ['%s: a step raised %s' % (step, type(exc).__name__)], path)
        # AC7: on the gone path no unexpired row of the session is held, so adapter.end still follows
        record = None
        findings = ['record: observe_gone raised %s' % type(exc).__name__]
    else:
        findings = []
    removed = None
    if _present(record):
        if _conflict(record):
            findings.append('record: a record is already present under its event id (conflict)')
        try:
            r = remove_reads(root, session_id, task_id)
            if getattr(r, 'result', None) == 'done':
                removed = getattr(r, 'value', None)
            else:
                findings.extend(_store_findings('remove_reads', r))
        except Exception as exc:  # AC7: the record is present, so adapter.end still follows
            findings.append('remove_reads: remove_reads raised %s' % type(exc).__name__)
    else:
        given = record.get('findings') if isinstance(record, dict) else None
        more = [f for f in given if isinstance(f, str)] if isinstance(given, list) else []
        findings = findings + ['record: the record was not found present'] + more
        if path == 'fenced':
            return _end_result('refused', 'record', findings, path, record)
    try:
        ended = adapter.end(root, task_id, session_id, fencing_token, now, release_lease_token=release_lease_token,
                            end_session=end_session)
    except Exception as exc:  # adapter.end catches its own, so this is a last guard
        return _end_result('refused', 'end', findings + ['end: adapter.end raised %s' % type(exc).__name__], path,
                           record, removed)
    if isinstance(ended, dict) and ended.get('result') == 'done':
        return _end_result('done', None, findings, path, record, removed, ended)
    given = ended.get('findings') if isinstance(ended, dict) else None
    more = [f for f in given if isinstance(f, str)] if isinstance(given, list) else []
    return _end_result('refused', 'end', findings + ['end: adapter.end did not end the session'] + more, path, record,
                       removed, ended)


# ---- end_outside, `aieos end` (task TASK-092) ----

OUTSIDE_KEYS = ('result', 'reason', 'findings', 'records', 'released')
_OUTSIDE_FOR = ' outside the runtime, for session '
_OUTSIDE_TAIL = ', its lease row possibly unexpired'
_OUTSIDE_CALLEES = ('session_leases', 'stored_reads', 'remove_reads', 'observe_gone', 'end_session')


def _outside_result(result, reason=None, findings=(), records=(), released=()):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)],
            'records': [r for r in records if isinstance(r, str)],
            'released': [t for t in released if isinstance(t, str)] if result == 'done' else []}


def _outside_argument_findings(root, session_id, now, recorder, callees):
    found = []
    if not (isinstance(root, str) and _ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute path')
    if not _text(session_id):
        found.append('argument: session_id is not a non-empty string')
    if not _utc_whole(now):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    if not _text(recorder):
        found.append('argument: recorder is not a non-empty string')
    for name, value in zip(_OUTSIDE_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _outside_store(head, name, answer):
    """A store refusal's findings: the own line "<head><name> did not give done", which quotes nothing the callee gave,
    then the callee's own str findings."""
    given = getattr(answer, 'findings', None)
    more = [f for f in given if isinstance(f, str)] if isinstance(given, (list, tuple)) else []
    return ['%s%s did not give done' % (head, name)] + more


def _outside_rows(answer):
    """Step 2: (the value, None), or (None, findings) for a refused or malformed answer; _path's form check with the
    task_id check added."""
    if getattr(answer, 'result', None) != 'done':
        return None, _outside_store('lease_rows: ', 'session_leases', answer)
    value = getattr(answer, 'value', None)
    if not (isinstance(value, dict) and set(value) == {'ended', 'leases'} and type(value['ended']) is bool
            and isinstance(value['leases'], list)):
        return None, ['lease_rows: session_leases gave a value that is not {ended: a bool, leases: a list}']
    for row in value['leases']:
        if not (isinstance(row, dict) and set(row) == _ROW_KEYS and _aware(row['expires_at'])
                and isinstance(row['task_id'], str) and _TASK.fullmatch(row['task_id']) is not None):
            return None, ['lease_rows: a lease row is not a mapping of a task_id (TASK- followed by digits), '
                          'fencing_token and a UTC expires_at']
    return value, None


def _outside_released(value):
    """Step 4: the released leases' task ids, each TASK- followed by digits, or None when the value is out of form."""
    if not isinstance(value, list):
        return None
    ids = []
    for lease in value:
        if not (isinstance(lease, dict) and isinstance(lease.get('task_id'), str)
                and _TASK.fullmatch(lease['task_id']) is not None):
            return None
        ids.append(str.__str__(lease['task_id']))
    return ids


def end_outside(root, session_id, now, recorder, session_leases=None, stored_reads=None, remove_reads=None,
                observe_gone=None, end_session=None):
    """End a crashed session from outside the runtime (TASK-092 AC1 to AC3; `aieos end`, specification 7 :33, :48):
    for each task among the session's lease rows, the record before the release, then the stored reads' removal; then
    writer.end_session, which releases every lease of the session; no lease is released before its record. A
    mapping with exactly OUTSIDE_KEYS; never raises."""
    findings, records = [], []
    step, head = 'argument', ''
    try:
        callees = (session_leases, stored_reads, remove_reads, observe_gone, end_session)
        try:
            found = _outside_argument_findings(root, session_id, now, recorder, callees)
        except Exception as exc:  # AC1: an argument whose own methods raise
            found = ['argument: checking the arguments raised %s' % type(exc).__name__]
        if found:
            return _outside_result('refused', 'argument', found)
        session_leases = writer.session_leases if session_leases is None else session_leases
        stored_reads = writer.stored_reads if stored_reads is None else stored_reads
        remove_reads = writer.remove_reads if remove_reads is None else remove_reads
        observe_gone = read_set_record.observe_gone if observe_gone is None else observe_gone
        end_session = writer.end_session if end_session is None else end_session
        step = 'lease_rows'
        value, found = _outside_rows(session_leases(root, session_id, now))
        if found:
            return _outside_result('refused', 'lease_rows', found)
        if value['ended']:
            return _outside_result('refused', 'ended', ['ended: the session is already ended'])
        tasks = sorted(set(row['task_id'] for row in value['leases']))
        for task_id in tasks:
            head = task_id + ': '
            step = 'stored_reads'
            got = stored_reads(root, session_id, task_id)
            reads = getattr(got, 'value', None)
            if getattr(got, 'result', None) != 'done' or not isinstance(reads, list):
                return _outside_result('refused', 'stored_reads',
                                       findings + _outside_store(head + 'stored_reads: ', 'stored_reads', got),
                                       records)
            step = 'record'
            record = observe_gone(root, task_id, session_id, list(reads), read_set_record.GONE_WHY[2], now,
                                  recorder + _OUTSIDE_FOR + session_id + _OUTSIDE_TAIL)
            if not _present(record):
                given = record.get('findings') if isinstance(record, dict) else None
                more = [f for f in given if isinstance(f, str)] if isinstance(given, list) else []
                return _outside_result('refused', 'record',
                                       findings + [head + 'record: the record was not found present'] + more, records)
            if _conflict(record):
                kind = 'conflict (present)'
                findings.append(head + 'record: a record is already present under its event id (conflict)')
            else:
                kind = record['result']
            try:
                r = remove_reads(root, session_id, task_id)
                if getattr(r, 'result', None) == 'done':
                    records.append('%srecord %s, %r reads removed' % (head, kind, getattr(r, 'value', None)))
                else:
                    findings.extend(_outside_store(head + 'remove_reads: ', 'remove_reads', r))
                    records.append('%srecord %s, reads not removed' % (head, kind))
            except Exception as exc:  # AC3: the record is present, so the steps go on
                findings.append('%sremove_reads: a step raised %s' % (head, type(exc).__name__))
                records.append('%srecord %s, reads not removed' % (head, kind))
        step, head = 'end', ''
        try:
            ended = end_session(root, session_id, now)
        except Exception as exc:  # AC3: the end may have committed before the raise
            return _outside_result('refused', 'end', findings + ['end: a step raised %s; the session may be ended'
                                                                 % type(exc).__name__], records)
        if getattr(ended, 'result', None) != 'done':
            return _outside_result('refused', 'end', findings + _outside_store('end: ', 'end_session', ended), records)
        released = _outside_released(getattr(ended, 'value', None))
        if released is None:
            return _outside_result('done', None, findings + ["end: end_session's value is out of form"], records)
        for task_id in released:
            if task_id not in tasks:
                findings.append('end: %s released with no record (it was not among the rows read)' % task_id)
        return _outside_result('done', None, findings, records, released)
    except Exception as exc:  # AC3: a raise names its step and keeps the records lines already made
        text = '%s%s: a step raised %s' % (head, step, type(exc).__name__)
        if step == 'end':  # end_session was called: it may have committed before the raise
            text += '; the session may be ended'
        try:
            return _outside_result('refused', step, findings + [text], records)
        except Exception:  # the result's building raised: the step and its line only
            return {'result': 'refused', 'reason': step, 'findings': [text], 'records': [], 'released': []}


# ---- init_project, `aieos init` (task TASK-095) ----

INIT_KEYS = ('result', 'reason', 'findings', 'created')
_INIT_PROJECT_OUT_OF_FORM = 'init_layout: init_layout gave an answer out of form'


def _init_project_result(result, reason=None, findings=(), created=()):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'created': list(created)}


def _init_project_str_tuple(value):
    return type(value) is tuple and all(type(v) is str for v in value)


def init_project(root, init_layout=None):
    """Create the project-state layout's folders under root through writer.init_layout (task TASK-095; `aieos init`,
    specification 7 :28): a mapping with exactly INIT_KEYS; it never raises. init_layout defaults, at call time, to
    writer.init_layout and is called once with root. An answer in form is a writer.StoreResult (its type exactly)
    that is "done" with reason None, findings () and a non-empty tuple of str as its value, giving result "done" and
    created the value as a list; or "refused" with a str reason and a tuple of str findings, giving result "refused"
    with that reason and those findings. Any other answer gives reason "init_layout" and the one finding
    "init_layout: init_layout gave an answer out of form"; a raise gives "init_layout: a step raised <type>"."""
    try:
        init_layout = writer.init_layout if init_layout is None else init_layout
        answer = init_layout(root)
    except Exception as exc:
        return _init_project_result('refused', 'init_layout', ['init_layout: a step raised %s' % type(exc).__name__])
    try:
        if type(answer) is writer.StoreResult:
            if (answer.result == 'done' and answer.reason is None and answer.findings == ()
                    and _init_project_str_tuple(answer.value) and answer.value):
                return _init_project_result('done', created=answer.value)
            if (answer.result == 'refused' and type(answer.reason) is str
                    and _init_project_str_tuple(answer.findings)):
                return _init_project_result('refused', answer.reason, answer.findings)
        return _init_project_result('refused', 'init_layout', [_INIT_PROJECT_OUT_OF_FORM])
    except Exception as exc:
        return _init_project_result('refused', 'init_layout', ['init_layout: a step raised %s' % type(exc).__name__])


# ---- launch_outside, `aieos launch` (task TASK-094) ----

LAUNCH_KEYS = ('result', 'reason', 'findings', 'session_id', 'start', 'run', 'end', 'handoff')
LAUNCH_REASONS = ('argument', 'clock', 'start', 'contract', 'run', 'end', 'handoff', 'root after', 'capture',
                  'work order')
# TASK-329 (DEF-0142): the longest text of get_work_order, in bytes of UTF-8, with which a session is started. An
# observation of one runtime build (2.1.334), not a guarantee: results of 49,488 and 49,495 characters arrived
# inline, one of 62,895 was saved to a file that the session did not get to read. Each was ASCII, a byte a
# character, so bytes are what was seen (task TASK-398).
LAUNCH_WORK_ORDER_MAX = 49000
_WORK_ORDER_ERROR_CUT = 300
# TASK-225 (DEF-0151): the lease covers the session (the starter's bound, 6600 s) and the capture step up to the
# submission: nine git calls of at most 60 s, five core reads of at most 30 s and the writer's 30 s lock wait, 720 s;
# counted to the append; the writer compares the expiry with the clock read before the submission; the other 780 s are
# spare for the reads before the session.
LAUNCH_LEASE = datetime.timedelta(hours=2, minutes=15)
LAUNCH_ADAPTER = 'claude-code'
LAUNCH_RECORDER = 'aieos cli launch'
LAUNCH_HOLDER = 'aieos cli launch'
_LAUNCH_PATH = re.compile(r'[A-Za-z0-9._*/-]+')
_LAUNCH_FOR = ' for session '
_LAUNCH_ENVIRONMENT = frozenset({'AIEOS_SESSION_ID', 'AIEOS_ROOT', 'AIEOS_BASE'})
_LAUNCH_CALLEES = ('begin', 'contract_at', 'finish', 'finish_outside', 'write_handoff', 'read', 'work_order',
                   'handoff_gaps', 'capture', 'restore')
_LAUNCH_AFTER = ('argument', 'record')
_LAUNCH_NOT_WRITTEN = "handoff: not written, the session's end was not done"
_LAUNCH_BAD_CLOCK = 'clock: the clock gave no timezone-aware UTC time with whole seconds'


def _launch_result(result, reason=None, findings=(), session_id=None, started=None, run=None, ended=None,
                   handoff=None):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)],
            'session_id': session_id, 'start': started, 'run': run, 'end': ended, 'handoff': handoff}


def _launch_strs(value):
    """Only the str items of a list or a tuple; any other value gives none."""
    return [f for f in value if isinstance(f, str)] if isinstance(value, (list, tuple)) else []


def _launch_argument_findings(root, task_id, clock, starter, callees, base='main', requested_model=None):
    found = []
    if requested_model is not None and not (type(requested_model) is str and requested_model != ''):
        found.append('argument: requested_model is neither None nor a non-empty string')
    if not (isinstance(root, str) and _WINDOWS_ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute Windows path')
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    if not callable(clock):
        found.append('argument: clock is not callable')
    if not callable(starter):
        found.append('argument: starter is not callable')
    for name, value in zip(_LAUNCH_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    if (callees[-2] is None) != (callees[-1] is None):
        found.append('argument: capture and restore are given together or not at all')
    base_found = _base_finding(base)
    if base_found is not None:
        found.append(base_found)
    return found


def _launch_grant_in_form(session_id, token, head, environment):
    """Step 4: the granted answer's values, each checked by its exact type."""
    try:
        return (type(session_id) is str and type(token) is dict and type(head) is str
                and _HEX40.fullmatch(head) is not None and type(environment) is dict
                and set(environment) == _LAUNCH_ENVIRONMENT
                and all(type(k) is str and type(v) is str for k, v in environment.items()))
    except Exception:  # an answer whose own methods raise is out of form
        return False


def _under_state_dir(path):
    """True when the first segment of the path is the project-state directory, in any letter case."""
    return path.split('/')[0].lower() == writer.STATE_DIR.lower()


def _segment_forms_ok(path):
    """True when the path has none of the refused segment forms: it does not start with "/" or "./", does not end with
    "/", and has no segment that is empty, "." or ".." or that ends with "." or " "."""
    if path.startswith(('/', './')) or path.endswith('/'):
        return False
    return not any(p in ('', '.', '..') or p.endswith(('.', ' ')) for p in path.split('/'))


def _launch_write_set(answer):
    """Step 5: (the write set, None), or (None, findings) for a contract read that does not pass."""
    if not (type(answer) is tuple and len(answer) == 2):
        return None, ['contract: contract_at gave an answer out of form']
    value, found = answer
    if value is None:
        return None, ['contract: %s' % f for f in _launch_strs(found)] or ['contract: contract_at gave no value']
    if found is not None:
        return None, ['contract: %s' % f for f in _launch_strs(found)] or ['contract: findings beside a value']
    if not (type(value) is tuple and len(value) == 2 and type(value[0]) is dict):
        return None, ['contract: contract_at gave an answer out of form']
    write_set = value[0].get('write_set')
    paths = write_set.get('paths') if type(write_set) is dict else None
    if not (type(paths) is list and paths and all(type(p) is str for p in paths)):
        return None, ['contract: the write set is not a non-empty list of str']
    for p in paths:
        if _LAUNCH_PATH.fullmatch(p) is None or not _segment_forms_ok(p):
            return None, ['contract: a write-set path is outside the pattern rule']
        if '*' in p.split('/')[0]:
            return None, ['contract: a write-set path may cover the project-state directory']
        if _under_state_dir(p):
            return None, ['contract: a write-set path is under the project-state directory']
    return list(paths), None


def _launch_forbidden(answer):
    """Step 5a (TASK-148): the forbidden list of the same contract answer, or None when it is not a list of str. The
    contract step's own refusals are not changed: a contract with no usable forbidden list is refused later, by the
    capture step, with reason "scope"."""
    try:
        value = answer[0] if type(answer) is tuple and len(answer) == 2 else None
        forbidden = value[0].get('forbidden') if type(value) is tuple and type(value[0]) is dict else None
        usable = type(forbidden) is list and bool(forbidden) and all(type(p) is str for p in forbidden)
    except Exception:  # an answer whose own methods raise is not usable
        return None
    return list(forbidden) if usable else None


def _launch_work_order(state, work_order, environment):
    """After the write set of step 5 is read and before the starter (TASK-329; DEF-0142): work_order(a copy of the
    granted environment, the launch's time) once; True when the session may start. An error answer, an answer out of
    form, a raise of an Exception or a text over LAUNCH_WORK_ORDER_MAX bytes is a finding and gives False. The text of
    a Work Order is never put in a finding; an error's text is, cut to 300 characters."""
    findings = state['findings']
    try:
        got = work_order(dict(environment), state['now'])
    except Exception as exc:
        findings.append('work order: a step raised %s' % type(exc).__name__)
        return False
    if not (type(got) is tuple and len(got) == 2 and type(got[0]) is str and type(got[1]) is bool):
        findings.append('work order: an answer out of form')
        return False
    text, is_error = got
    if is_error:
        findings.append('work order: an error: %s' % text[:_WORK_ORDER_ERROR_CUT])
        return False
    size = len(text.encode('utf-8', 'surrogatepass'))
    if size > LAUNCH_WORK_ORDER_MAX:
        findings.append('work order: %d bytes, over the bound' % size)
        return False
    findings.append('work order: %d bytes' % size)
    return True


def _launch_capture_step(state, clock, head, capture, restore):
    """Step 5b (TASK-148): after a session whose starter returned, capture_submit.capture_and_submit with the grant's
    head, the contract's write set and forbidden list, the clock, the recorder and the two injected callees, and, only
    when launch_outside was given one, the keyword requested_model (task TASK-206); a refusal
    sets the reason "capture" when no earlier reason is set; an Exception of the step is a finding and the same reason;
    a BaseException is not caught here, so the end still runs in the caller's finally."""
    findings = state['findings']
    extra = {} if state.get('requested_model') is None else {'requested_model': state['requested_model']}
    try:
        got = capture_submit.capture_and_submit(state['root'], state['root'], state['task_id'], state['token'], head,
                                                state['write_set'], state['forbidden'], writer.STATE_DIR, clock,
                                                state['recorder'], state['read'], capture, restore, **extra)
        ok = type(got) is dict and got.get('result') in ('done', 'none', 'refused')
        if ok:
            findings.append('capture: %s %s' % (got.get('result'), got.get('reason')))
            findings.extend(_launch_strs(got.get('findings')))
    except Exception as exc:
        findings.append('capture: a step raised %s' % type(exc).__name__)
        ok = False
    if not ok or got.get('result') == 'refused':
        state['reason'] = state['reason'] or 'capture'


def _launch_end_call(callee, args, findings):
    """One end call of step 6: (the answer when it is a dict, else None; True when it gave "done"); never raises."""
    try:
        answer = callee(*args)
    except Exception as exc:
        findings.append('end: a step raised %s' % type(exc).__name__)
        return None, False
    if type(answer) is not dict:
        findings.append('end: the end gave an answer that is not a mapping')
        return None, False
    if answer.get('result') == 'done':
        findings.extend(_launch_strs(answer.get('findings')))
        return answer, True
    findings.append('end: %s %s' % (answer.get('result'), answer.get('reason')))
    findings.extend(_launch_strs(answer.get('findings')))
    return answer, False


_ROOT_AFTER_SHOWN = 20
_ROOT_AFTER_CUT = 80


def _root_after_inside(kept, refused, state):
    """TASK-227 (DEF-0147): the findings of a root after the session whose every change stays inside the contract's
    write set, or None. The status bytes kept by _root are read with capture_submit's own parser and its own scope check
    (the check the capture step makes: plain modification, deletion or untracked file only, each path well formed, not
    under the state directory or .git, inside the write set and outside the forbidden list); no second matcher is
    written. None for a refusal other than a changed root, for no status kept, for a contract with no write set or no
    usable forbidden list, for a write-set or forbidden pattern that conformance.pattern_ok refuses (the capture
    step's own precondition), and for any entry or path the check refuses, so that the refusal stays."""
    if refused != 'not granted' or len(kept) != 1 or state['write_set'] is None or state['forbidden'] is None:
        return None
    try:
        if not all(capture_submit.conformance.pattern_ok(p) for p in state['write_set'] + state['forbidden']):
            return None
        entries, found = capture_submit._status_entries(kept[0])
        if found is not None:
            return None
        got, found = capture_submit._classes(entries)
        if got is None:
            return None
        paths = got[0]
        if capture_submit._scope(paths, state['write_set'], state['forbidden'], writer.STATE_DIR):
            return None
    except Exception:  # a path that is not UTF-8, or an answer whose own methods raise: the refusal stays
        return None
    return (['root after: only paths of the write set changed: %d' % len(paths)] +
            ['root after: %r' % p[:_ROOT_AFTER_CUT] for p in paths[:_ROOT_AFTER_SHOWN]])


def _launch_finish(state, clock, finish, finish_outside, write_handoff):
    """Steps 6 to 8: the session's end in every case after a grant, the handoff after a done end, the result."""
    findings, reason = state['findings'], state['reason']
    try:
        now2 = clock()
        if not _utc_whole(now2):
            findings.append(_LAUNCH_BAD_CLOCK)
            now2 = state['now']
    except Exception as exc:
        findings.append('clock: the clock raised %s' % type(exc).__name__)
        now2 = state['now']
    root, task_id, session_id, recorder = state['root'], state['task_id'], state['session_id'], state['recorder']
    if state['write_set'] is not None:
        ended, done = _launch_end_call(finish, (root, task_id, session_id, state['token'], now2, state['write_set'], [],
                                                recorder), findings)
        if not done:
            reason = reason or 'end'
            if ended is not None and ended.get('result') == 'refused' and ended.get('reason') in _LAUNCH_AFTER:
                ended, done = _launch_end_call(finish_outside, (root, session_id, now2, recorder), findings)
    else:
        ended, done = _launch_end_call(finish_outside, (root, session_id, now2, recorder), findings)
    kept = []
    try:  # TASK-127: the root read once more after the session's end and before the handoff
        refused, found = _root(state['read'], root, kept)
    except Exception as exc:
        findings.append('root after: reading the root raised %s' % type(exc).__name__)
        reason = reason or 'root after'
    else:
        if refused is None:
            findings.append('root after: clean')
        else:
            inside = _root_after_inside(kept, refused, state)  # TASK-227 (DEF-0147)
            if inside is not None:
                findings.extend(inside)
            else:
                findings.extend('root after: %s' % f for f in found)
                reason = reason or 'root after'
    handoff = None
    if not done:
        reason = reason or 'end'
        findings.append(_LAUNCH_NOT_WRITTEN)
    else:
        try:
            got = write_handoff(root, task_id, session_id, None, fencing_token=state['token'])
        except Exception as exc:
            got = None
            findings.append('handoff: a step raised %s' % type(exc).__name__)
        else:
            if type(got) is dict:
                handoff = got
            else:
                findings.append('handoff: the handoff gave an answer that is not a mapping')
        if not (handoff is not None and handoff.get('result') in ('written', 'none')):
            reason = reason or 'handoff'
            if handoff is not None:
                findings.append('handoff: %s %s' % (handoff.get('result'), handoff.get('reason')))
                findings.extend(_launch_strs(handoff.get('findings')))
        else:
            findings.extend(_launch_strs(handoff.get('findings')))
    return _launch_result('done' if reason is None else 'refused', reason, findings, session_id, state['started'],
                          state['run'], ended, handoff)


def launch_outside(root, task_id, clock, starter, begin=None, contract_at=None, finish=None, finish_outside=None,
                   write_handoff=None, base='main', read=None, capture=None, restore=None, requested_model=None,
                   work_order=None, handoff_gaps=None):
    """Launch one session from outside the runtime (task TASK-094; `aieos launch`, specification 7 :34-35, sections 5
    and 7): start with no tier argument (the tier is the declaration read at the base, TASK-117, or that of start's
    step 6a, TASK-374), on a grant the contract's write set at the grant's head, the caller's starter, the
    session's end in every case after a grant, then the handoff file after a done end. A mapping with exactly
    LAUNCH_KEYS; it raises no Exception; a BaseException from work_order or starter is re-raised after the end and the
    handoff. The keyword base (task TASK-106; default "main") names the base branch: a base that gitread.is_base_name
    refuses gives "refused" with reason "argument" before the clock and begin are called, and begin is always called with
    base=base by keyword; `aieos launch` passes no base, so the default "main" holds and an option for other bases is
    open (specification 7 section 10 item 7). The keyword read (task TASK-127; default gitread.run, looked up at the
    call; it is not passed to begin) gives the root after the session: once the session's end has been made and before
    the handoff, in every case in which the end is made after a grant, the step root is made again with the same two
    reads. A clean root adds the finding "root after: clean"; any other answer, a read that raises included, adds
    findings that begin "root after:" and, when no earlier reason is set, the reason "root after", so that the result
    is "refused"; the end and the handoff are made as before. With the contract's write set and a usable forbidden list
    read (TASK-227; DEF-0147), an answer whose entries are all plain modifications, deletions or untracked files and
    every path of which is inside the write set and outside the forbidden list, by the check the capture step makes
    (capture_submit), adds the finding "root after: only paths of the write set changed: N" and then one finding per
    path (the text "root after: " and the quoted path; the first 20) and sets no reason; a staged or other entry, a path
    outside the write set, a forbidden path, an answer out of form, a pattern that conformance.pattern_ok refuses and a
    contract with no usable forbidden list keep the refusal. The finding is advisory and no event is written. The
    limits: a change made and undone within the session is not seen; a change after the read is not seen; aieos end
    after a crash makes no read; every limit of the step root applies again; an interrupt (a BaseException that is not
    an Exception) during the read is not caught: it escapes from launch_outside after the end, and no handoff is
    written.

    The keywords capture and restore (task TASK-148; default None; both None or both callable, else "refused" with reason
    "argument" before the clock and begin are called) are the runtime's two git-writing functions, injected by the entry
    line of cli.py. When both are given, the starter's run is "returned" and the contract's write set was read, the step
    capture_submit.capture_and_submit is made once, inside the try whose finally makes the end, with the grant's head,
    the write set and the forbidden list of the same contract answer: the session's changes are written as one commit
    on refs/heads/task/<id> and submitted, and the tree is put back only after a submission that gave "submitted" or
    "duplicate". The capture step starts no process itself, the injected callables do. A "refused" answer sets the reason
    "capture" when no earlier reason is set, so that the result is "refused", as for "root after"; an Exception of the
    step is a finding and the same reason; a BaseException is not caught there, so the end and the handoff are made and
    it is re-raised after them. "none" and "done" add their findings only. The end goes on as before; a session that
    submitted has had its lease released by the submission, so the end finds it gone. With the two keywords None nothing
    changes in the session's end; the root-after read is as stated above.

    The keyword requested_model (task TASK-206; default None; None or a non-empty str, else "refused" with reason
    "argument" before the clock and begin are called) is the model id the caller says the runtime was asked for; the
    entry line passes the starter's MODEL. It is not given to the starter here; the capture step passes it to
    capture_and_submit, which records it on the submission. With no capture step a None or a value in form changes
    nothing, and a value out of form is still refused.

    The keyword work_order (task TASK-329; DEF-0142; default None; None or callable, else "refused" with reason
    "argument" before the clock and begin are called) gives the text a session would get from get_work_order; the
    entry line passes mcp_server.work_order_for_tree(claude_starter.MCP_TREE) (task TASK-339; DEF-0258), which gives
    the letters outside ASCII of an error as codes, since a launch prints it, and whose answer is an error when the
    session's server loads another source tree than this code's, so that no session is
    started on a Work Order measured elsewhere. After the write set is read and before the starter, inside the try
    whose finally makes the end, it is called once with a copy of the granted environment and the launch's time and
    must give (text, is_error). An error, an answer out of form, a raise or a text over LAUNCH_WORK_ORDER_MAX bytes
    gives "refused" with reason "work order": the starter and the capture step are not called, and the end and the
    handoff are made as after any grant. A pass adds one finding with the number of bytes. Limits: the bound is
    an observation of one runtime build; the text is measured at the launch, and an approval, a decision, an intent
    claim or a deferred item recorded before the session's own call can change it; with None nothing is checked.

    The keyword handoff_gaps (task TASK-348; DEF-0095; None or callable; with both it and contract_at None it is
    base_inputs.unfiled_handoffs) is called once after a grant in form with the root, the grant's head, the task and
    the log's bytes; its texts are added to the findings and change neither the result nor the reason. With
    contract_at given and handoff_gaps None nothing is checked; a value that is neither None nor callable is refused
    with reason "argument"."""
    callees = (begin, contract_at, finish, finish_outside, write_handoff, read, work_order, handoff_gaps, capture,
               restore)
    try:
        found = _launch_argument_findings(root, task_id, clock, starter, callees, base, requested_model)
    except Exception as exc:  # an argument whose own methods raise
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if found:
        return _launch_result('refused', 'argument', found)
    begin = start if begin is None else begin
    if handoff_gaps is None and contract_at is None:
        handoff_gaps = base_inputs.unfiled_handoffs
    contract_at = base_inputs.contract_at if contract_at is None else contract_at
    finish = end if finish is None else finish
    finish_outside = end_outside if finish_outside is None else finish_outside
    write_handoff = handoff_file.write if write_handoff is None else write_handoff
    read = gitread.run if read is None else read
    try:
        now = clock()
    except Exception as exc:
        return _launch_result('refused', 'clock', ['clock: the clock raised %s' % type(exc).__name__])
    if not _utc_whole(now):
        return _launch_result('refused', 'clock', [_LAUNCH_BAD_CLOCK])
    try:
        started = begin(root, root, task_id, LAUNCH_ADAPTER, LAUNCH_HOLDER, LAUNCH_RECORDER, now, now + LAUNCH_LEASE,
                        base=base)
    except Exception as exc:
        return _launch_result('refused', 'start', ['start: a step raised %s' % type(exc).__name__])
    if type(started) is not dict:
        return _launch_result('refused', 'start', ['start: start gave an answer that is not a mapping'])
    try:
        findings = ['start: %s %s' % (started.get('result'), started.get('reason'))]
        findings.extend(_launch_strs(started.get('findings')))
        granted = started.get('result') == 'granted'
    except Exception as exc:  # an answer whose own values raise
        return _launch_result('refused', 'start', ['start: reading the answer raised %s' % type(exc).__name__],
                              started=started)
    if not granted:
        result = 'not granted' if started.get('result') == 'not granted' else 'refused'
        return _launch_result(result, 'start', findings, started=started)
    findings = findings[1:]
    session_id, token = started.get('session_id'), started.get('fencing_token')
    head, environment = started.get('head_commit'), started.get('environment')
    state = {'root': root, 'task_id': task_id, 'now': now, 'started': started, 'findings': findings, 'reason': None,
             'run': None, 'write_set': None, 'session_id': session_id, 'token': token, 'recorder': None, 'read': read,
             'forbidden': None, 'requested_model': requested_model}
    if not _launch_grant_in_form(session_id, token, head, environment):
        findings.append('start: the granted answer is out of form')
        if type(session_id) is not str:
            return _launch_result('refused', 'start', findings, None, started)
        state['reason'] = 'start'
    else:
        try:
            answer = contract_at(root, head, task_id)
            state['write_set'], found = _launch_write_set(answer)
            state['forbidden'] = _launch_forbidden(answer)
        except Exception as exc:
            found = ['contract: a step raised %s' % type(exc).__name__]
        if state['write_set'] is None:
            findings.extend(found)
            state['reason'] = 'contract'
        if handoff_gaps is not None:
            try:
                findings.extend(_launch_strs(handoff_gaps(root, head, task_id, writer.read_log(root))))
            except Exception as exc:
                findings.append('handoff: the check of the handoffs raised %s' % type(exc).__name__)
    state['recorder'] = LAUNCH_RECORDER + _LAUNCH_FOR + session_id
    if state['write_set'] is None:
        return _launch_finish(state, clock, finish, finish_outside, write_handoff)
    try:
        if work_order is not None and not _launch_work_order(state, work_order, environment):
            state['reason'] = 'work order'
        else:
            try:
                starter(dict(environment))
                state['run'] = 'returned'
            except Exception as exc:
                state['run'] = 'raised %s' % type(exc).__name__
                findings.append('run: the starter raised %s' % type(exc).__name__)
                state['reason'] = 'run'
            if capture is not None and state['run'] == 'returned':
                _launch_capture_step(state, clock, head, capture, restore)
    finally:
        out = _launch_finish(state, clock, finish, finish_outside, write_handoff)
    return out


# ---- approval_act, `aieos approve`, `aieos edit` and `aieos reject` (task TASK-096) ----

APPROVAL_KEYS = ('result', 'reason', 'findings', 'record_id', 'event_ids', 'appends')
APPROVAL_REASONS = ('argument', 'clock', 'head', 'contract', 'log', 'state', 'version', 'dependencies',
                    'owner_kept_act', 'rejected', 'append')
APPROVAL_ACTS = ('approve', 'edit', 'reject')
APPROVAL_CLASSES = ('decision_agent', 'human_authority')
APPROVAL_EDIT_TYPE = 'contract_edit'
APPROVAL_TEXT_MAX = 2000
_APPROVAL_NAME_MAX = 200
_APPROVAL_DECISION = re.compile(r'D-[0-9]+')
_APPROVAL_HASH = re.compile(r'[0-9a-f]{64}')
_APPROVAL_CALLEES = ('read', 'read_log', 'append', 'contract_at', 'task_states')
_APPROVAL_DRAFTED = ('task.drafted', 'task.replanned')
_APPROVAL_STATE_EVENTS = ('task.approved', 'decision.acceptance')
_APPROVAL_APPENDED = ('appended', 'duplicate')
_APPROVAL_WORD = 'owner'
_APPROVAL_BAD_CLOCK = 'clock: the clock gave no timezone-aware UTC time with whole seconds'


class _approval_stop(Exception):
    """A refusal at a step: its reason and its findings."""

    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = list(findings)


def _approval_result(result, reason=None, findings=(), record_id=None, event_ids=(), appends=()):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)],
            'record_id': record_id, 'event_ids': list(event_ids), 'appends': list(appends)}


def _approval_strs(value):
    """Only the str items of a list or a tuple; any other value gives none."""
    return [f for f in value if isinstance(f, str)] if isinstance(value, (list, tuple)) else []


def _approval_line(value, most):
    """A non-empty one-line str of at most ``most`` printable characters (no control character, no line break)."""
    return type(value) is str and 0 < len(value) <= most and value.isprintable()


def _approval_argument_findings(root, task_id, act, source_class, who, note, clock, callees):
    """Step 1: the arguments' findings."""
    found = []
    if not (isinstance(root, str) and _WINDOWS_ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute Windows path')
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    if not (type(act) is str and act in APPROVAL_ACTS):
        found.append('argument: act is not approve, edit or reject')
    if not (type(source_class) is str and source_class in APPROVAL_CLASSES):
        found.append('argument: source_class is not decision_agent or human_authority')
    elif source_class == 'decision_agent':
        if not (type(who) is str and _APPROVAL_DECISION.fullmatch(who) is not None):
            found.append('argument: who is not a decision id D- followed by digits')
    elif not (_approval_line(who, _APPROVAL_NAME_MAX) and _APPROVAL_WORD not in who.lower()):
        found.append('argument: who is not a one-line name of at most %d printable characters without the word '
                     '"%s"' % (_APPROVAL_NAME_MAX, _APPROVAL_WORD))
    if act == 'edit':
        if not (_approval_line(note, APPROVAL_TEXT_MAX) and _APPROVAL_WORD not in note.lower()):
            found.append('argument: note is not a one-line text of at most %d printable characters without the word '
                         '"%s"' % (APPROVAL_TEXT_MAX, _APPROVAL_WORD))
    elif note is not None:
        found.append('argument: a note is given, but act is not edit')
    if not callable(clock):
        found.append('argument: clock is not callable')
    for name, value in zip(_APPROVAL_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _approval_contract(answer):
    """Step 4: (contract, contract_hash) from contract_at's answer, or a stop with reason "contract"."""
    if not (type(answer) is tuple and len(answer) == 2):
        raise _approval_stop('contract', ['contract: contract_at gave an answer out of form'])
    value, found = answer
    if value is None:
        raise _approval_stop('contract', ['contract: %s' % f for f in _approval_strs(found)]
                            or ['contract: contract_at gave no value'])
    if found is not None:
        raise _approval_stop('contract', ['contract: %s' % f for f in _approval_strs(found)]
                            or ['contract: findings beside a value'])
    if not (type(value) is tuple and len(value) == 2 and type(value[0]) is dict and type(value[1]) is str
            and _APPROVAL_HASH.fullmatch(value[1]) is not None and type(value[0].get('contract_version')) is str):
        raise _approval_stop('contract', ['contract: contract_at gave an answer out of form'])
    return value


def _approval_events(log, task_id):
    """Step 5: the task's own events in log order, ignored duplicate lines left out, after records.check_log."""
    if type(log) is not bytes:
        raise _approval_stop('log', ['log: read_log gave an answer that is not bytes'])
    report = records.check_log(log)
    found = ['log: %s' % f for _, f in report.findings()]
    if found:
        raise _approval_stop('log', found)
    return [line.event for line in report.lines if line.duplicate_of is None and line.event.get('task_id') == task_id]


def _approval_drafted(mine, task_id):
    """Step 6: the index of the task's last state-setting event, which must be task.drafted or task.replanned."""
    kinds = set(execution.STATE_OF) | set(_APPROVAL_STATE_EVENTS)
    setting = [i for i, e in enumerate(mine) if e.get('type') in kinds]
    if not setting or mine[setting[-1]].get('type') not in _APPROVAL_DRAFTED:
        raise _approval_stop('state', ['state: %s is not in DRAFT' % task_id])
    return setting[-1]


def _approval_dependencies(contract, log, task_states):
    """Step 8, the dependencies: each of the contract's depends_on DONE by task_states."""
    state = contract.get('input_state')
    depends = state.get('depends_on') if type(state) is dict else None
    if not (type(depends) is list and all(type(d) is str and _TASK.fullmatch(d) is not None for d in depends)):
        raise _approval_stop('dependencies', ['dependencies: depends_on is not a list of TASK- ids'])
    answer = task_states(log, list(depends))
    if not (type(answer) is tuple and len(answer) == 2):
        raise _approval_stop('dependencies', ['dependencies: task_states gave an answer out of form'])
    states, found = answer
    if found is not None or type(states) is not dict:
        raise _approval_stop('dependencies', ['dependencies: %s' % f for f in _approval_strs(found)]
                            or ['dependencies: task_states gave an answer out of form'])
    missing = [d for d in depends if not (type(states.get(d)) is dict and states[d].get('state') == 'DONE')]
    if missing:
        raise _approval_stop('dependencies', ['dependencies: %s is not DONE' % d for d in missing])


def _approval_rejected(mine, start, contract_hash):
    """Step 8, the earlier Reject: an authority record of the version with outcome fail after the last draft."""
    binding = {'kind': 'contract', 'hash': contract_hash}
    for event in mine[start + 1:]:
        payload = event.get('payload')
        if (event.get('type') == 'record.added' and type(payload) is dict and payload.get('fact_kind') == 'authority'
                and payload.get('approval_binding') == binding and payload.get('outcome') == 'fail'):
            raise _approval_stop('rejected', ['rejected: this contract version was rejected after its last draft'])


def _approval_record(act, task_id, source_class, who, note, contract_hash):
    """Step 9: the record and its recorder."""
    parts = ('approval', act, task_id, contract_hash)
    if act == 'edit':
        parts += (source_class, who, note)
    record_id = 'approval/' + hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()
    if source_class == 'decision_agent':
        recorder = 'decided by: decision agent (A41, A51), decision %s, through aieos cli %s' % (who, act)
    else:
        recorder = '%s, as stated to aieos cli %s (not checked)' % (who, act)
    record = {'record_id': record_id, 'source_class': source_class, 'recorder': recorder, 'subject': task_id}
    if act == 'edit':
        record.update({'fact_kind': 'claim', 'evidence_type': APPROVAL_EDIT_TYPE, 'text': note})
    else:
        record.update({'fact_kind': 'authority', 'approval_binding': {'kind': 'contract', 'hash': contract_hash}})
        if act == 'reject':
            record['outcome'] = 'fail'
    if source_class == 'decision_agent':
        record['decision_ref'] = who
    return record, recorder


def _approval_append(append, root, task_id, event_type, payload, record_id, now, recorder):
    """Step 10, one append: (its event id, "appended" or "duplicate"), or a stop with reason "append"."""
    event_id = hashlib.sha256('\n'.join(('approval-event', event_type, record_id)).encode('utf-8')).hexdigest()
    try:
        got = append(root, event_type, payload, event_id, now, recorder, task_id=task_id)
    except Exception as exc:
        raise _approval_stop('append', ['append: %s: a step raised %s' % (event_type, type(exc).__name__)])
    result = got.result if isinstance(got, writer.WriteResult) else None
    if result not in _APPROVAL_APPENDED:
        if isinstance(got, writer.WriteResult):
            raise _approval_stop('append', ['append: %s: %s %s' % (event_type, got.result, got.reason)]
                                + _approval_strs(got.findings))
        raise _approval_stop('append', ['append: %s: append gave an answer that is not a WriteResult' % event_type])
    return event_id, result


def approval_act(root, task_id, act, source_class, who, note, clock, read=None, read_log=None, append=None,
                 contract_at=None, task_states=None):
    """Record an approval, a rejection or an edit note of a task's drafted contract version (task TASK-096; `aieos
    approve`, `aieos edit` and `aieos reject`, specification 1 section 12, specification 7 section 4): a mapping with
    exactly APPROVAL_KEYS; it never raises an Exception. Its steps, in order: argument; clock; head (start's own
    reader, _head); contract (contract_at at that head); log (read_log, then records.check_log); state (the last
    state-setting event task.drafted or task.replanned); version
    (the contract's hash and contract_version equal to that event's); for approve, dependencies, owner_kept_act and
    rejected; then the appends through append only: record.added, and for approve task.approved citing the record. A
    refusal carries the reason of the step that refuses, the appends refusing with "append". A raise gives the reason
    the function's step variable holds at that point, one of argument, clock, head, contract, log, state, version,
    dependencies, owner_kept_act, rejected (these three only for approve) and append."""
    callees = (read, read_log, append, contract_at, task_states)
    step = 'argument'
    record_id, event_ids, appends = None, [], []
    try:
        found = _approval_argument_findings(root, task_id, act, source_class, who, note, clock, callees)
        if found:
            raise _approval_stop('argument', found)
        read = gitread.run if read is None else read
        read_log = writer.read_log if read_log is None else read_log
        append = writer.append_event if append is None else append
        contract_at = base_inputs.contract_at if contract_at is None else contract_at
        task_states = execution.task_states if task_states is None else task_states
        step = 'clock'
        moment = clock()
        if not _utc_whole(moment):
            raise _approval_stop('clock', [_APPROVAL_BAD_CLOCK])
        step = 'head'
        head, found = _head(read, root)
        if found is not None:
            raise _approval_stop('head', found)
        step = 'contract'
        contract, contract_hash = _approval_contract(contract_at(root, head, task_id))
        step = 'log'
        log = read_log(root)
        mine = _approval_events(log, task_id)
        step = 'state'
        start = _approval_drafted(mine, task_id)
        step = 'version'
        drafted = mine[start].get('payload') or {}
        if (drafted.get('contract_hash') != contract_hash
                or drafted.get('contract_version') != contract['contract_version']):
            raise _approval_stop('version', ['version: the contract at HEAD is not the version of the last %s'
                                            % mine[start].get('type')])
        if act == 'approve':
            step = 'dependencies'
            _approval_dependencies(contract, log, task_states)
            step = 'owner_kept_act'
            if source_class == 'decision_agent' and contract.get('owner_kept_act') != 'false':
                raise _approval_stop('owner_kept_act', ['owner_kept_act: a decision_agent approval of a task whose '
                                                       'owner_kept_act is set is refused'])
            step = 'rejected'
            _approval_rejected(mine, start, contract_hash)
        step = 'append'
        record, recorder = _approval_record(act, task_id, source_class, who, note, contract_hash)
        record_id = record['record_id']
        events = [('record.added', record)]
        if act == 'approve':
            events.append(('task.approved', {'contract_version': contract['contract_version'],
                                             'contract_hash': contract_hash, 'approval_record': record_id}))
        for event_type, payload in events:
            try:
                event_id, result = _approval_append(append, root, task_id, event_type, payload, record_id, moment,
                                                    recorder)
            except _approval_stop as stop:
                if event_ids:
                    stop.findings.append('append: the record %s is in the log, the task.approved is not; running '
                                         'approve again appends it' % record_id)
                raise
            event_ids.append(event_id)
            appends.append(result)
    except _approval_stop as stop:
        return _approval_result('refused', stop.reason, stop.findings, record_id, event_ids, appends)
    except Exception as exc:  # TASK-096: a raise at a step gives that step's reason
        return _approval_result('refused', step, ['%s: a step raised %s' % (step, type(exc).__name__)], record_id,
                                event_ids, appends)
    return _approval_result('done', None, [], record_id, event_ids, appends)


# ---- import_task, `aieos import` (task TASK-097) ----

IMPORT_KEYS = ('result', 'reason', 'findings', 'path', 'contract_hash', 'event_id', 'append')
IMPORT_REASONS = ('argument', 'clock', 'head', 'log', 'exists', 'layout', 'write', 'append')
IMPORT_RECORDER = 'aieos cli import'
_IMPORT_CALLEES = ('read', 'read_log', 'write_contract', 'append')
_IMPORT_APPENDED = ('appended', 'duplicate')
_IMPORT_PASSED = ('exists', 'layout')
_IMPORT_BAD_CLOCK = 'clock: the clock gave no timezone-aware UTC time with whole seconds'
_IMPORT_TEMPLATE = '''task: %(task)s
contract_version: v1
task_type: drafting
objective: >-
  Read the repository and draft an architecture proposal and a constitution change request, proposing only and
  changing nothing else.
traces_to: []
input_state:
  base_commit: %(head)s
  depends_on: []
  intent_versions: {}
write_set:
  paths:
    - docs/proposals/ARCH-001.md
    - docs/proposals/CHG-001.md
read_set:
  paths: []
  interfaces: []
  schemas: []
forbidden:
  - %(state)s/**
constitution: []
acceptance_criteria:
  - AC1: >-
      docs/proposals/ARCH-001.md is an architecture proposal in specification 2 section 4.2's form.
  - AC2: >-
      docs/proposals/CHG-001.md is a change request in specification 2 section 4.3's form naming the constitution as a
      target with no current version, a new entity.
  - AC3: >-
      No other path is changed.
capabilities:
  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}
  shell: {allow: []}
  network: {allow: []}
  git: {allow: [commit], forbid: [push, "push --force", rebase, "reset --hard", tag]}
  secrets: deny
  external_side_effects: deny
risk: critical
autonomy:
  max_level: L1
  budgets: {tokens: 400k, wall_time: 2h, retries: 1, human_attention: 0m}
verification_plan:
  - {gate: G0, check: scope}
  - {gate: G3, check: constitution, args: [AC1, AC2, AC3]}
exit_conditions:
  success: both proposals present in their forms and nothing else changed
  escalate: [needs_out_of_scope_change, needs_owner_act]
owner_kept_act: true
'''


class _import_stop(Exception):
    """A refusal at a step: its reason and its findings."""

    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = list(findings)


def _import_result(result, reason=None, findings=(), path=None, contract_hash=None, event_id=None, append=None):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)],
            'path': path, 'contract_hash': contract_hash, 'event_id': event_id, 'append': append}


def _import_argument_findings(root, task_id, clock, callees):
    """Step 1: the arguments' findings."""
    found = []
    if not (isinstance(root, str) and _ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute Windows or POSIX path')
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    if not callable(clock):
        found.append('argument: clock is not callable')
    for name, value in zip(_IMPORT_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _import_seen(log, task_id):
    """Step 5: whether any event of the log, an ignored duplicate line included, has task_id the task."""
    if type(log) is not bytes:
        raise _import_stop('log', ['log: read_log gave an answer that is not bytes'])
    report = records.check_log(log)
    found = ['log: %s' % f for _, f in report.findings()]
    if found:
        raise _import_stop('log', found)
    return any(line.event.get('task_id') == task_id for line in report.lines)


def _import_contract(task_id, head):
    """Step 6: the template filled with the task id and the head only."""
    return _IMPORT_TEMPLATE % {'task': task_id, 'head': head, 'state': writer.STATE_DIR}


def _store_check(root, task_id):
    """Before the contract is written (task TASK-339; DEF-0257): the local store is read once by
    writer.read_sessions, which opens it read-only. "done", "no_store" and "root" go on; any other answer stops with
    reason "log"."""
    got = writer.read_sessions(root, task_id)
    if not isinstance(got, writer.StoreResult):
        raise _import_stop('log', ['log: the local store: read_sessions gave an answer that is not a StoreResult'])
    if got.result != 'done' and not (got.result == 'refused' and got.reason in ('no_store', 'root')):
        raise _import_stop('log', ['log: the local store: %s' % got.reason])


def _import_write(write_contract, root, task_id, text):
    """Step 7: the path written, or a stop with reason "exists", "layout" or "write"."""
    want = '%s/tasks/%s.yaml' % (writer.STATE_DIR, task_id)
    got = write_contract(root, task_id, text)
    if not isinstance(got, writer.StoreResult):
        raise _import_stop('write', ['write: write_contract gave an answer that is not a StoreResult'])
    if got.result == 'done' and got.value == want:
        return want
    if got.result == 'refused' and got.reason in _IMPORT_PASSED:
        raise _import_stop(got.reason, [f for f in got.findings if isinstance(f, str)]
                           or ['%s: write_contract refused' % got.reason])
    raise _import_stop('write', ['write: write_contract gave %s %s' % (got.result, got.reason)])


def import_task(root, task_id, clock, read=None, read_log=None, write_contract=None, append=None):
    """Make and record a drafting task (task TASK-097; `aieos import`, specification 7 section 3 :29): a mapping with
    exactly IMPORT_KEYS; it never raises an Exception. Its steps, in order: argument; clock; head (start's own reader,
    _head, 40 lowercase hex); log (read_log, then
    records.check_log); exists (any event of the task in the log); the template; the local store (task TASK-339:
    writer.read_sessions, reason "log", so that no contract is written for a store that cannot be read); write
    (write_contract, whose "exists" and "layout" pass through); append (task.drafted with the text's hash, no
    fencing token). A refusal carries the reason of the step that refuses; the template is no reason of its own. A
    raise gives the reason the function's step variable holds at that point (the step last entered), one of
    argument, clock, head, log, exists, write and append: "log" for a raise in the store check, and "exists" for a
    raise while the template is built. The template's read set is empty (paths, interfaces and schemas), as `aieos run`
    writes it without a trace: the Work Order's inputs then choose files by the write set's patterns (and the derived
    read-set), so their size does not grow with the repository through the read set (DEF-0105)."""
    callees = (read, read_log, write_contract, append)
    step = 'argument'
    path = contract_hash = event_id = None
    try:
        found = _import_argument_findings(root, task_id, clock, callees)
        if found:
            raise _import_stop('argument', found)
        read = gitread.run if read is None else read
        read_log = writer.read_log if read_log is None else read_log
        write_contract = writer.write_contract if write_contract is None else write_contract
        append = writer.append_event if append is None else append
        step = 'clock'
        moment = clock()
        if not _utc_whole(moment):
            raise _import_stop('clock', [_IMPORT_BAD_CLOCK])
        step = 'head'
        head, found = _head(read, root)
        if found is not None:
            raise _import_stop('head', found)
        if not (isinstance(head, str) and _HEX40.fullmatch(head) is not None):
            raise _import_stop('head', ['head: not 40 lowercase hex characters'])
        step = 'log'
        log = read_log(root)
        seen = _import_seen(log, task_id)
        step = 'exists'
        if seen:
            raise _import_stop('exists', ['exists: %s has events in the log' % task_id])
        text = _import_contract(task_id, head)
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        step = 'log'
        _store_check(root, task_id)
        step = 'write'
        path = _import_write(write_contract, root, task_id, text)
        contract_hash = digest
        step = 'append'
        parts = ('import-event', 'task.drafted', task_id, digest)
        event_id = hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()
        stuck = 'append: the contract %s (%s) is written, the task.drafted is not' % (path, digest)
        try:
            got = append(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': digest}, event_id, moment,
                         IMPORT_RECORDER, task_id=task_id)
        except Exception as exc:
            raise _import_stop('append', ['append: task.drafted: a step raised %s' % type(exc).__name__, stuck])
        if not isinstance(got, writer.WriteResult):
            raise _import_stop('append', ['append: task.drafted: append gave an answer that is not a WriteResult',
                                          stuck])
        result = got.result
        if result not in _IMPORT_APPENDED:
            raise _import_stop('append', ['append: task.drafted: %s %s' % (got.result, got.reason), stuck])
    except _import_stop as stop:
        return _import_result('refused', stop.reason, stop.findings, path, contract_hash, event_id)
    except Exception as exc:  # TASK-097: a raise at a step gives that step's reason
        return _import_result('refused', step, ['%s: a step raised %s' % (step, type(exc).__name__)], path,
                              contract_hash, event_id)
    return _import_result('done', None, [], path, contract_hash, event_id, result)


# ---- run_task, `aieos run` (task TASK-098) ----

RUN_KEYS = ('result', 'reason', 'findings', 'intent_id', 'claim_id', 'kind', 'risk', 'path', 'contract_hash',
            'event_ids', 'appends')
RUN_REASONS = ('argument', 'clock', 'head', 'log', 'exists', 'intent', 'trace', 'layout', 'write', 'append')
RUN_KINDS = ('single', 'drafting')
RUN_RECORDER = 'aieos cli run'
RUN_INTENT_MAX = 2000
RUN_WRITE_MAX = 50
RUN_TRACE_MAX = 100
RUN_TRACE_MATRIX = 'docs/pre-genesis/decision-matrix.md'
_RUN_CALLEES = ('read', 'read_log', 'read_base', 'write_contract', 'append')
_RUN_PATH = re.compile(r'[A-Za-z0-9_./-]+')
_RUN_TRACE_FIRST = re.compile(r'[A-Za-z0-9_]')
_RUN_ID = re.compile(r'(?:REQ|SPEC|ADR)-[0-9]+|SPEC-[0-9]+[.][0-9]+')
_RUN_INTENT_ID = re.compile(r'INT-([0-9]+)')
_RUN_APPENDED = ('appended', 'duplicate')
_RUN_BAD_CLOCK = 'clock: the clock gave no timezone-aware UTC time with whole seconds'
_RUN_TAIL = '''capabilities:
  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}
  shell: {allow: []}
  network: {allow: []}
  git: {allow: [commit], forbid: [push, "push --force", rebase, "reset --hard", tag]}
  secrets: deny
  external_side_effects: deny
risk: %(risk)s
autonomy:
  max_level: L1
  budgets: {tokens: 400k, wall_time: 2h, retries: 1, human_attention: 0m}
verification_plan:
  - {gate: G0, check: scope}
%(gates)sexit_conditions:
  success: %(success)s
  escalate: [needs_out_of_scope_change, needs_owner_act]
owner_kept_act: %(kept)s
'''
_RUN_HEAD = '''task: %(task)s
contract_version: v1
task_type: %(kind)s
objective: >-
%(objective)straces_to:%(traces)s
input_state:
  base_commit: %(head)s
  depends_on: []
  intent_versions:%(versions)s
write_set:
  paths:
%(paths)sread_set:
  paths:%(reads)s
  interfaces: []
  schemas: []
forbidden:
  - %(state)s/**
constitution: []
acceptance_criteria:
%(criteria)s'''
_RUN_SINGLE = {
    'kind': 'implementation',
    'objective': '  Make the change that intent %(intent)s states, within the write set.\n',
    'criteria': ('  - AC1: >-\n      The change does what intent %(intent)s states, within the write set.\n'
                 '  - AC2: >-\n      No other path is changed.\n'),
    'risk': 'low',
    # DEF-0118 follow-up 2 (TASK-129), amended by TASK-164 (decision-matrix row A82): the low default plan is G0 scope,
    # G1 build, G2 lint, G3 constitution. The CI steps of the G3 constitution gate do not check AC1 (the change does what
    # the intent states), nor the path part of AC2 (G0 scope checks that); each of the seven steps checks only what its own
    # workflow text says, with the limits that text states. AC1 is judged by the decision agent's review while the task is
    # in review (A82).
    'gates': '  - {gate: G1, check: build}\n  - {gate: G2, check: lint}\n  - {gate: G3, check: constitution, args: [AC1, AC2]}\n',
    'success': 'the change is made within the write set and nothing else changed',
}
_RUN_DRAFTING = {
    'kind': 'drafting',
    'objective': ('  Write the concept of intent %(intent)s: one text in plain words that the person who asked can '
                  'read and correct,\n  proposing only and changing nothing else.\n'),
    # The four criteria hold the form of the one file whole (task TASK-378; DEF-0273): the session that drafts is given
    # no document that a criterion only names, and another project has no AIEOS specification. The text stands in
    # concept_form.py, which says how it is written; _run_contract fills in the intent id and its digits. No code
    # compares the concept with the form: AC1 to AC3 are judged by the reviews, AC4 by the gate G0 scope. The import
    # task's template above still names the specification's sections; its session cannot be leased (DEF-0273). Tasks
    # are not drafted here: they are cut from an agreed concept later (docs/plan/v0.2-plan.md section 3).
    'criteria': concept_form.CRITERIA,
    'risk': 'critical',
    'gates': '  - {gate: G3, check: constitution, args: [AC1, AC2, AC3, AC4]}\n',  # A108; limits: gate_records
    'success': 'the concept present and nothing else changed',
}
_RUN_CONCEPT = 'docs/proposals/%s-concept.md'  # the one file of a drafting task; adapter_declaration reads the name


def _run_result(result, reason=None, findings=(), intent_id=None, claim_id=None, kind=None, risk=None, path=None,
                contract_hash=None, event_ids=(), appends=()):
    return {'result': result, 'reason': reason, 'findings': [f for f in findings if isinstance(f, str)],
            'intent_id': intent_id, 'claim_id': claim_id, 'kind': kind, 'risk': risk, 'path': path,
            'contract_hash': contract_hash, 'event_ids': list(event_ids), 'appends': list(appends)}


def _run_path_ok(path):
    """A literal file path of the write set (step 1): task_contract's _item_ok form, no "*", no segment ending with
    "." or " ", not "-", and not under the project-state directory in any case."""
    if not (isinstance(path, str) and _RUN_PATH.fullmatch(path) is not None) or path == '-':
        return False
    if not _segment_forms_ok(path):
        return False
    return not _under_state_dir(path)


def _run_argument_findings(root, task_id, intent, source_class, who, write, clock, callees):
    """Step 1: the arguments' findings; who is checked as approval_act checks it (r3, D-3296)."""
    found = []
    if not (isinstance(root, str) and _ROOT.fullmatch(root) is not None):
        found.append('argument: root is not an absolute Windows or POSIX path')
    if not (isinstance(task_id, str) and _TASK.fullmatch(task_id) is not None):
        found.append('argument: task_id is not TASK- followed by digits')
    if not (isinstance(intent, str) and 0 < len(intent) <= RUN_INTENT_MAX and intent.isprintable()):
        found.append('argument: intent is not 1 to %d printable characters' % RUN_INTENT_MAX)
    if not (isinstance(source_class, str) and source_class in APPROVAL_CLASSES):
        found.append('argument: source_class is not one of %s' % ', '.join(APPROVAL_CLASSES))
    elif source_class == 'decision_agent':
        if not (type(who) is str and _APPROVAL_DECISION.fullmatch(who) is not None):
            found.append('argument: who is not a decision id D- followed by digits')
    elif not (_approval_line(who, _APPROVAL_NAME_MAX) and _APPROVAL_WORD not in who.lower()):
        found.append('argument: who is not a one-line name of at most %d printable characters without the word '
                     '"%s"' % (_APPROVAL_NAME_MAX, _APPROVAL_WORD))
    if not (isinstance(write, (list, tuple)) and len(write) <= RUN_WRITE_MAX and all(_run_path_ok(p) for p in write)
            and len(set(write)) == len(write)):
        found.append('argument: write is not up to %d distinct literal file paths of form' % RUN_WRITE_MAX)
    if not callable(clock):
        found.append('argument: clock is not callable')
    for name, value in zip(_RUN_CALLEES, callees):
        if value is not None and not callable(value):
            found.append('argument: %s is neither None nor callable' % name)
    return found


def _run_trace_ok(path):
    """One entry of the trace (task TASK-163): a write path's form (_run_path_ok) with its first character an ASCII
    letter, digit or "_" (the contract reader refuses another as an intent_versions key), no "#" (a traces_to entry is
    split there), not a REQ, SPEC or ADR id and not beginning "owner_kept_act" in any letter case (the evaluation would
    count its line as a second owner_kept_act line). A form only: an evaluation can still refuse an entry that passes,
    as an id written another way (REQ-1.md) or a file that is not there at the evaluated commit."""
    if not _run_path_ok(path):
        return False
    return (_RUN_TRACE_FIRST.match(path) is not None and '#' not in path and _RUN_ID.fullmatch(path) is None
            and not path.lower().startswith('owner_kept_act'))


def _run_trace_findings(trace):
    """Step 1, the trace (task TASK-163): a list or tuple of at most RUN_TRACE_MAX distinct entries in form."""
    if (isinstance(trace, (list, tuple)) and len(trace) <= RUN_TRACE_MAX and all(_run_trace_ok(p) for p in trace)
            and len(set(trace)) == len(trace)):
        return []
    return ['argument: trace is not up to %d distinct file paths in the form of a trace'
            % RUN_TRACE_MAX]


def _run_trace_text(read, root, head, path):
    """The text of one file at head, or a stop with reason "trace"."""
    value, found = base_files.read_file(root, head, path, read)
    if value is None:
        raise _import_stop('trace', ['trace: %s was not read at the base' % path] + ['trace: %s' % f for f in found])
    return value['text']


def _run_trace_versions(read, root, head, trace):
    """Step "trace" (task TASK-163): ((entry, the SHA-256 of its text at head), ...) in the order given, or a stop
    with reason "trace" at the first entry that is not read. Since task TASK-239 (specification 7 section 3, revision 23;
    DEF-0192), after every entry is read, also a stop with reason "trace" when the decision matrix is not read at head,
    or when the mapper of intent versions that the evaluation uses, given these paths with their SHA-256 values and that
    text, refuses; its finding names the mapper's reason and detail."""
    versions = []
    for path in trace:
        text = _run_trace_text(read, root, head, path)
        versions.append((path, hashlib.sha256(text.encode('utf-8')).hexdigest()))
    answer = intent_map.map_intent_versions(dict(versions), _run_trace_text(read, root, head, RUN_TRACE_MATRIX))
    if answer['value'] is None:
        finding = answer['findings'][0]
        raise _import_stop('trace', ['trace: %s: %s' % (finding['reason'], finding['detail'])])
    return tuple(versions)


def _run_kept_path(path):
    """The one list of the files that carry an act the owner keeps (DM A51 item (4); CR-002 part 4 limits 5 and 8;
    task TASK-347, DEF-0117): None, or the finding that refuses the path, compared without regard to case. .github/
    carries the workflows and the CI; the measurement protocol and the measurements folder carry the measurements;
    AIEOS-concept.md and docs/pre-genesis/CR-*.md the concept and its errata; the decision matrix and the constitution
    the delegation and the base rules; CLAUDE.md, a part .claude at any depth and a file named CLAUDE.local.md,
    AGENTS.md or .mcp.json at any depth the settings, hooks and standing instructions. Refused too, as a precaution:
    a part .claude-plugin, a file named .env or .env.* and a file named CODEOWNERS, at any depth; and a path without a
    folder that ends .md, since a write set entry without a folder covers that file name in every folder. Rows A66 and
    A73 give some of these acts to the decision agent for the self-build; the list refuses them all the same. The list
    is not complete, and a path is judged by its text, not by what a link on disk points at. Not refused are, among
    others, a CLAUDE.md below the root, a file that an instruction file imports, the files of a plugin beside its
    manifest, key files of other names, a bare name of no listed kind that does not end .md, the assurance model and
    the risk rules: for these only the class that the project's risk rules give decides whether a run makes a single
    task."""
    low = path.lower()
    parts = low.split('/')
    if (parts[0] == '.github' or low == 'docs/pre-genesis/measurement-protocol.md'
            or low == 'docs/pre-genesis/measurements' or low.startswith('docs/pre-genesis/measurements/')):
        return ('argument: owner_kept_act false is refused for a write path under .github/, the measurement protocol '
                'or the measurements folder')
    errata = len(parts) == 3 and parts[:2] == ['docs', 'pre-genesis'] and parts[2].startswith('cr-') \
        and parts[2].endswith('.md')
    name = parts[-1]
    if (errata or '.claude' in parts or '.claude-plugin' in parts or name.startswith('.env.')
            or name in ('claude.local.md', 'agents.md', '.mcp.json', 'codeowners', '.env')
            or low in ('aieos-concept.md', 'docs/pre-genesis/decision-matrix.md', 'docs/pre-genesis/constitution.md',
                       'claude.md')):
        return ('argument: owner_kept_act false is refused for a write path that is AIEOS-concept.md, a concept '
                'errata, the decision matrix, the constitution, CLAUDE.md, CLAUDE.local.md, AGENTS.md, .mcp.json, '
                'CODEOWNERS, a .env file or under a .claude or .claude-plugin folder')
    if '/' not in path and '\\' not in path and low.endswith('.md'):
        return ('argument: owner_kept_act false is refused for a write path without a folder that ends .md, since it '
                'covers that file name in every folder')
    return None


def _run_statement_findings(source_class, write, owner_kept_act):
    """Step 1, the caller's statement (task TASK-115): none, or exactly the text false with decision_agent and no
    write path that _run_kept_path refuses (tasks TASK-128 and TASK-347). The statement is judged on the contracts of
    both kinds, by act, before either exists, so what is read here is the caller's write paths: both templates allow no
    shell, network, secret, outside effect, push or tag, so the one act a run-made contract holds is the change of the
    files of its write set, and an act the owner keeps that is no file change cannot be done under it. Of several
    refused paths, the finding for .github/ and the measurements is given where such a path is among them, else that of
    the first refused path. Which files carry a kept act is told by path, and an entry without a folder covers
    its name in every folder (see _run_kept_path). What a file says is not read here: a text of a low file that speaks
    for the owner stays with the reviews (GOV-005). A write path written with a leading ./, with a backslash or with a
    trailing slash is not normalised by this function, so for example ./CLAUDE.md is not refused here; a run refuses
    these forms at the same step through _run_path_ok."""
    if owner_kept_act is None:
        return []
    if not (type(owner_kept_act) is str and owner_kept_act == 'false'):
        return ['argument: owner_kept_act is not None or the text false']
    if source_class != 'decision_agent':
        return ['argument: owner_kept_act false is accepted only with source_class decision_agent']
    if isinstance(write, (list, tuple)):
        refused = [_run_kept_path(path) for path in write if isinstance(path, str)]
        return sorted((text for text in refused if text is not None), key=lambda text: '.github/' not in text)[:1]
    return []


def _run_log(log, task_id):
    """Steps 4 and 5: the log's report, or a stop with reason "log" or "exists"."""
    if type(log) is not bytes:
        raise _import_stop('log', ['log: read_log gave an answer that is not bytes'])
    report = records.check_log(log)
    found = ['log: %s' % f for _, f in report.findings()]
    if found:
        raise _import_stop('log', found)
    if any(line.event.get('task_id') == task_id for line in report.lines):
        raise _import_stop('exists', ['exists: %s has events in the log' % task_id])
    return report


def _run_class(read_base, read, root, head, write):
    """Step 6: (the class or None, the findings); never a refusal."""
    if not write:
        return None, []
    try:
        base = read_base(root, head, read)
    except Exception as exc:
        return None, ['class: ' + _run_why(exc)]
    try:
        rules = scope_reconcile.rules_from_policy(base['policy'])
        if not rules or any(rule.get('class') not in RISKS for rule in rules):
            return None, _run_unfit(base['policy'])
        lowered = [{'match': [p.lower() for p in rule['match']], 'class': rule['class']} for rule in rules]
        best = None
        for path in write:
            both = [scope_drift.path_class(rules, path), scope_drift.path_class(lowered, path.lower())]
            if None in both:
                return None, ['class: %s matches no rule' % path] + list(base.get('told', ()))
            cls = max(both, key=RISKS.index)
            best = cls if best is None or RISKS.index(cls) > RISKS.index(best) else best
        return best, list(base.get('told', ()))
    except Exception as exc:
        return None, ['class: a step raised %s' % type(exc).__name__]


def _run_intent(report, intent, source_class, who):
    """Step 7: (the intent id, the claim's record); the record's recorder in approval_act's two forms and, for
    decision_agent, decision_ref who (r3, D-3296); who does not enter the record_id."""
    record_id = 'intent/' + hashlib.sha256('\n'.join(('intent', source_class, intent)).encode('utf-8')).hexdigest()
    highest, mine = 0, None
    for line in report.lines:
        event = line.event
        payload = event.get('payload') if isinstance(event, dict) else None
        if not (isinstance(event, dict) and event.get('type') == 'record.added' and isinstance(payload, dict)
                and payload.get('fact_kind') == 'claim' and payload.get('evidence_type') == 'intent'):
            continue
        m = _RUN_INTENT_ID.fullmatch(payload.get('subject')) if isinstance(payload.get('subject'), str) else None
        if m is None:
            continue
        highest = max(highest, int(m.group(1)))
        if payload.get('record_id') == record_id and mine is None:
            mine = payload.get('subject')
    intent_id = mine if mine is not None else 'INT-%03d' % (highest + 1)
    if source_class == 'decision_agent':
        recorder = 'decided by: decision agent (A41, A51), decision %s, through aieos cli run' % who
    else:
        recorder = '%s, as stated to aieos cli run (not checked)' % who
    record = {'record_id': record_id, 'fact_kind': 'claim', 'source_class': source_class, 'recorder': recorder,
              'subject': intent_id, 'evidence_type': 'intent', 'text': intent}
    if source_class == 'decision_agent':
        record['decision_ref'] = who
    return intent_id, record


def _run_conflict(report, log, record, claim_event, moment):
    """Step 7a (task TASK-104): the findings of a refusal with reason "intent", or None. A dry run of eventlog.append
    over the bytes read at step "log" with the event the real claim append gives it (the type, the payload, the
    event id and the time); the refusal is exactly an answer "refused" with reason "conflict". Any other answer
    lets the run go on."""
    answer = eventlog.append(log, 'record.added', record, claim_event, moment)
    if not (answer.result == 'refused' and answer.reason == 'conflict'):
        return None
    event = next((line.event for line in report.lines if line.event.get('seq') == answer.seq), None)
    payload = event.get('payload') if isinstance(event, dict) else None
    payload = payload if isinstance(payload, dict) else {}
    named = [v if isinstance(v, str) else 'not a string' for v in (payload.get('subject'), payload.get('recorder'))]
    # %r keeps a stored value with a line feed on one line; the subject is a cause only of a claim of this record_id
    hint = '; the subject alone can cause this' if payload.get('record_id') == record['record_id'] else ''
    return ['intent: the log already holds, under this intent\'s claim event id, a claim that differs from this '
            'one (intent %r, recorder %r)%s' % (named[0], named[1], hint)]


def _run_contract(kind, task_id, head, intent_id, write, owner_kept_act=None, versions=()):
    """Step 8: the template of the kind, filled with the task id, the head, the intent id, the write set and the
    traced files with their versions (traces_to [] and intent_versions {} when there are none, task TASK-163); the
    read set's paths are the traced files, in the order given ([] when there are none), for both kinds: the Work
    Order's compiler adds the write set's files itself, and a read set of every file of a large repository is past
    its bound (DEF-0142). The contract ends owner_kept_act: true, or false when the statement is the text false and
    one of two things holds (task TASK-347, DEF-0117): a single task, which run_task makes only for a write set classed
    low, whose write set has no path that _run_kept_path refuses; or a drafting task, which writes only its one
    file, the concept."""
    form = _RUN_SINGLE if kind == 'single' else _RUN_DRAFTING
    paths = list(write) if kind == 'single' else [_RUN_CONCEPT % intent_id]
    values = {'task': task_id, 'head': head, 'intent': intent_id, 'state': writer.STATE_DIR, 'number': intent_id[4:]}
    filled = dict((k, v % values) if k in ('objective', 'criteria') else (k, v) for k, v in form.items())
    traces = ''.join('\n  - %s' % p for p, _ in versions) or ' []'
    entries = ''.join('\n    %s: %s' % pair for pair in versions) or ' {}'
    reads = ''.join('\n    - %s' % p for p, _ in versions) or ' []'
    text = _RUN_HEAD % dict(values, kind=filled['kind'], objective=filled['objective'], criteria=filled['criteria'],
                            paths=''.join('    - %s\n' % p for p in paths), traces=traces, versions=entries,
                            reads=reads)
    kept = 'true'
    if owner_kept_act == 'false' and (kind != 'single' or all(_run_kept_path(p) is None for p in paths)):
        kept = 'false'
    return text + _RUN_TAIL % {'risk': filled['risk'], 'gates': filled['gates'], 'success': filled['success'],
                               'kept': kept}


def _run_append(append, root, event_type, payload, event_id, now, recorder, task_id, stuck):
    """Steps 10 and 11: one append, its answer's word, or a stop with reason "append"."""
    try:
        if task_id is None:
            got = append(root, event_type, payload, event_id, now, recorder)
        else:
            got = append(root, event_type, payload, event_id, now, recorder, task_id=task_id)
    except Exception as exc:
        raise _import_stop('append', ['append: %s: a step raised %s' % (event_type, type(exc).__name__), stuck])
    if not isinstance(got, writer.WriteResult):
        raise _import_stop('append', ['append: %s: append gave an answer that is not a WriteResult' % event_type,
                                      stuck])
    if got.result not in _RUN_APPENDED:
        raise _import_stop('append', ['append: %s: %s %s' % (event_type, got.result, got.reason), stuck])
    return got.result


def run_task(root, task_id, intent, source_class, who, write, clock, read=None, read_log=None, read_base=None,
             write_contract=None, append=None, owner_kept_act=None, trace=()):
    """Record an intent and make and record its task (task TASK-098; `aieos run`, specification 7 section 3 :30): a
    mapping with exactly RUN_KEYS; it never raises an Exception. Its steps, in order: argument (who as approval_act
    checks it, r3; the statement owner_kept_act, None or the
    text false, TASK-115, and the trace's entries, TASK-163); clock; head (start's own reader, _head, 40
    lowercase hex); log (read_log, then records.check_log); exists (any event of the task in the log); the class at the
    base (never a refusal); the intent's id and claim; intent (a dry run of eventlog.append: a claim that would answer
    "conflict" is refused before anything is written, TASK-104); the kind; trace (only with a trace, TASK-163: each
    entry read at the head; then, TASK-239, the decision matrix at the head must give each of them a version); the kind's
    template; the local store (task TASK-339: writer.read_sessions, reason "log"); write (write_contract,
    before any append, whose "exists" and "layout" pass through); append (the intent's claim with its record's
    recorder, then task.drafted with RUN_RECORDER, no fencing token). A refusal carries the reason of the step that
    refuses, "exists" and "intent" among them (these two are refusal reasons only); the class at the base, the intent's
    id and claim, the kind and the kind's template are no reasons of their own; the write step passes write_contract's
    "exists" and "layout". A raise gives the reason the function's step variable holds at that point (the step last
    entered), one of argument, clock, head, log, trace (only with a trace), write and append: "log" for a raise in the
    exists check, the intent's id and claim, the dry run of eventlog.append, the kind and the store check (the class
    raises no Exception: its failures give "class: ..." findings and the run goes on); for a raise while the kind's
    template is filled, "log" without a trace and "trace" after a trace was read. The contract's read set: paths the
    trace's entries in the order given, [] without a trace; interfaces and schemas []."""
    callees = (read, read_log, read_base, write_contract, append)
    step = 'argument'
    found = []
    intent_id = claim_id = kind = risk = path = contract_hash = None
    event_ids, appends = [], []
    try:
        bad = (_run_argument_findings(root, task_id, intent, source_class, who, write, clock, callees)
               + _run_statement_findings(source_class, write, owner_kept_act) + _run_trace_findings(trace))
        if bad:
            raise _import_stop('argument', bad)
        write, trace = tuple(write), tuple(trace)
        read = gitread.run if read is None else read
        read_log = writer.read_log if read_log is None else read_log
        read_base = _run_base if read_base is None else read_base
        write_contract = writer.write_contract if write_contract is None else write_contract
        append = writer.append_event if append is None else append
        step = 'clock'
        moment = clock()
        if not _utc_whole(moment):
            raise _import_stop('clock', [_RUN_BAD_CLOCK])
        step = 'head'
        head, bad = _head(read, root)
        if bad is not None:
            raise _import_stop('head', bad)
        if not (isinstance(head, str) and _HEX40.fullmatch(head) is not None):
            raise _import_stop('head', ['head: not 40 lowercase hex characters'])
        step = 'log'
        log_bytes = read_log(root)
        report = _run_log(log_bytes, task_id)
        risk, found = _run_class(read_base, read, root, head, write)
        intent_id, record = _run_intent(report, intent, source_class, who)
        claim_id = record['record_id']
        claim_event = hashlib.sha256('\n'.join(('run-event', 'record.added', claim_id)).encode('utf-8')).hexdigest()
        clash = _run_conflict(report, log_bytes, record, claim_event, moment)
        if clash is not None:
            raise _import_stop('intent', clash)
        kind = 'single' if risk == 'low' else 'drafting'
        versions = ()
        if trace:
            step = 'trace'
            versions = _run_trace_versions(read, root, head, trace)
        text = _run_contract(kind, task_id, head, intent_id, write, owner_kept_act, versions)
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        step = 'log'
        _store_check(root, task_id)
        step = 'write'
        path = _import_write(write_contract, root, task_id, text)
        contract_hash = digest
        step = 'append'
        event_ids.append(claim_event)
        appends.append(_run_append(append, root, 'record.added', record, claim_event, moment, record['recorder'], None,
                                   "append: the contract %s (%s) is written, the intent's claim is not" % (path,
                                                                                                          digest)))
        drafted_event = hashlib.sha256('\n'.join(('run-event', 'task.drafted', task_id, digest)).encode('utf-8'))
        event_ids.append(drafted_event.hexdigest())
        appends.append(_run_append(append, root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': digest},
                                   event_ids[-1], moment, RUN_RECORDER, task_id,
                                   'append: the contract %s (%s) is written, the task.drafted is not' % (path, digest)))
    except _import_stop as stop:
        return _run_result('refused', stop.reason, found + stop.findings, intent_id, claim_id, kind, risk, path,
                           contract_hash, event_ids[:len(appends)], appends)
    except Exception as exc:  # TASK-098: a raise at a step gives that step's reason
        return _run_result('refused', step, found + ['%s: a step raised %s' % (step, type(exc).__name__)], intent_id,
                           claim_id, kind, risk, path, contract_hash, event_ids[:len(appends)], appends)
    return _run_result('done', None, found, intent_id, claim_id, kind, risk, path, contract_hash, event_ids, appends)


class _rules_refused(Exception):
    """The project's own rules were not read, are refused, or stand in neither place (tasks TASK-383, TASK-384)."""


def _run_base(root, head, read):
    """run_task's read_base when none is given (task TASK-383; DEF-0271), by the three answers of project_rules.read:
    "present" gives the project's own rules at the head and _own_lines; "refused" raises
    with its findings; "absent" gives scope_reconcile.read_base's answer, and where the fixed file is missing too, a
    raise that says what to write."""
    own = project_rules.read(root, head, read)
    if own['result'] == 'refused':
        raise _rules_refused('; '.join(own['findings']))
    if own['result'] == 'present':
        return {'policy_blob': own['blob'], 'policy': own['text'],
                'told': _own_lines(root, head, own, read)}
    try:
        return scope_reconcile.read_base(root, head, read)
    except Exception:
        why = project_rules.neither(base_files.read_file(root, head, scope_reconcile.POLICY_PATH, read)[1])
        if why is None:
            raise
        raise _rules_refused(why) from None


def _run_why(exc):
    """What _run_class says when it got no rules: the finding on the project's own rules, which were not read, are
    refused or are not there; for any other failure, that the policy was not read, and the exception's type."""
    if isinstance(exc, _rules_refused):
        return "the project's own rules give no class (%s)" % exc
    return 'the policy at the base was not read (%s)' % type(exc).__name__


def _run_unfit(policy):
    """What _run_class says of rules that hold a refused one: the floor's findings (task TASK-384), else the form."""
    return ['class: ' + f for f in scope_reconcile.floor_findings(policy)] or [
        "class: the policy's rules are not in form"]


def _own_lines(repo, head, own, read):
    """The lines for the person on a project's own rules (own, a "present" answer): those on its parts (task TASK-398)
    and those on the patterns of its rules and parts that meet no file at the head (task TASK-384)."""
    return (project_rules.parts_told(repo, head, own['parts'], read)
            + project_rules.unmet(repo, head, own['text'], read, own['parts']))


def _rule_lines(repo, head, read):
    """After step 6a (task TASK-384): start's _own_lines; none for rules from the fixed file;
    then project_constitution.told's lines on the articles of a project's own
    constitution (task TASK-385). They refuse nothing."""
    own = project_rules.read(repo, head, read)
    lines = _own_lines(repo, head, own, read) if own['result'] == 'present' else []
    return lines + project_constitution.told(repo, head, read)
