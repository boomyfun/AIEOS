"""Recovery at start of gov-AIEOS (task TASK-026; specification 1 sections 5.1, 7 and 8; specification 2 sections 6.1,
6.3 and 6.6; DEF-0030): the third piece of the core's caller, after the Git reader and the submission path.

``recover(root, repo, recorder, now)`` runs specification 1 section 7 at start:

1. Arguments (AC1): every argument is checked before anything is read; a wrong one gives a refusal result.
2. The walk (AC2): HEAD is resolved through gitread.run ("rev-parse"), and every commit reachable from it, every
   parent of every commit, is taken once and parsed by gitread.parse_commit, up to ``max_commits`` distinct commits
   (default 10000); a read that fails, or a walk past the bound, refuses the whole recovery. One read before the walk
   ("rev-list --header"; task TASK-386) gives the bytes of many commits, each taken only when they hash to the
   commit's id; a commit it does not give, or gives with other bytes, is read alone ("cat-file -p"), and when that one
   read fails all are.
3. The order and the body rule (AC3): the commits go to reconcile parents before children (a post-order that visits
   a commit's parents in the order its header lists them). A commit whose message has fewer than two paragraphs is
   not given, since git would read its only paragraph as the subject and not as a trailer block; when its trailers
   still give a task or any finding, its id is listed in ``left_out`` and a finding names it.
4. Reconcile (AC4): the log and the held leases are read once through the writer, and so are the submission rows
   (writer.held_submissions; task TASK-290; DEF-0214), and recovery.reconcile decides every event; a damaged log
   refuses the whole recovery. Before it, step 0 (task TASK-300; specification 1 revision 8 sections 7 and 8;
   DEF-0213) checks the log against the watermark of the local store (writer.watermark_state): a log that does not begin
   with the watermark's bytes (cut or changed below it), and a malformed watermark row, refuse the whole recovery with
   reason "log" and nothing is appended, released or expired; a store with no watermark row adopts the log as read
   (writer.set_watermark), unless it is damaged, and a finding gives the number of its task.submitted lines, which are
   not verified; with no store nothing is checked and one finding says so. ``readopt`` is the explicit re-adoption after
   such a refusal, or while a task.submitted line without its submission row holds the watermark back; ``recover`` never
   calls it.
5. The appends (AC5): each event reconcile appended is appended through writer.append_event with the line's own type,
   payload, event_id, task_id and fencing token, one at a time; the log is then read again and compared with
   reconcile's log.
6. The release (AC6): every held lease whose task and token equal those of a task.submitted line that named its commit
   in reconcile (its ``named``; task TASK-299) is released by its token through writer.release_lease_token, so a run or
   a submission that stopped between its append and its release is completed here. recover gives reconcile the
   watermark's length when the watermark covers a shorter prefix of the log, so a line past it without its submission
   row releases nothing.
7. The expiry (AC7): only after a complete replay, the leases whose expiry has passed are expired through
   writer.expire_leases.

The result (AC10) is a mapping with exactly the keys result ("recovered", "partial" or "refused"), reason, findings,
appended, released, expired and left_out; ``appended`` lists the event_ids the writer gave "appended" or "duplicate"
for, so an event a stopped earlier run already appended is listed too. An exception raised by an injected function, or
by reading what it returns, is caught and becomes a result; none escapes.

``read``, ``read_log``, ``append``, ``leases``, ``release`` and ``expire`` default, at call time, to gitread.run,
writer.read_log, writer.append_event, writer.held_leases, writer.release_lease_token and writer.expire_leases (AC9),
``submissions`` to writer.held_submissions (task TASK-290), and ``mark_state`` and ``set_mark`` to
writer.watermark_state and writer.set_watermark (task TASK-300); tests pass stand-ins.

Purity (AC12): this module starts no process except through ``read``, opens no file itself, reads no clock and no
environment variable, grants no lease, creates no store (it never calls open_store, so DEF-0041 (c), never giving an
earlier store's epoch to a recreated store, does not apply), and builds no event-log line itself.

Readings (the implementer's, not the contract's own words; approved by the decision agent in decision D-622):
- A commit or parent id that is not 40 lowercase hexadecimal characters (a SHA-256 repository) is refused as a read
  that fails, reason "git", since recovery.reconcile takes 40-hex commit ids only.
- A read of the log, of the leases or of the submission rows that raises, or a reconcile that raises, gives "refused"
  with reason "store";
  reconcile's log that does not match its own events gives "refused" with reason "log"; in both cases nothing is
  appended.
- When the log read after the appends differs from reconcile's log, the result is "partial", reason "store", and
  nothing is released or expired, since reconcile's ``named``, on which the release is decided, is of reconcile's log
  and not of the log read.

Limits (AC13):
- The PATH git is found by is the caller's precondition (DEF-0052 G1): gitread refuses an empty or relative entry,
  which closes that route on POSIX only, and an absolute entry is trusted as given.
- The unit tests use stand-ins for the writer except read_log's own test; recover runs end to end over a real store
  only in the watermark's integration test, so the rest of the real store's path is covered by the writer's tests.
- v0.1 runs one task at a time. A start of the launcher appends the observed read-set records of gone sessions before
  recovery (specification 1 revision 10); nothing else writes the log or the store while recovery runs.
- The walk goes over every reachable commit each time: its cost and its memory grow with the history, and the bound
  refuses past it. A commit read alone is not compared with its id. When the one read before the walk runs out of
  gitread's 30 seconds, that time is lost and the commits are read one by one.
- A commit left out by the body rule stands in Git with no observation.
- The release and the expiry are separate calls after the appends, so a stop between them is completed by the next
  run, which releases by token every held lease whose task and token a naming task.submitted line gives, or by the
  lease's own expiry.
- Whether an unfenced write blocks the task's acceptance stays open (specification 2 section 10 point 7).
- The watermark (task TASK-300), with the four conditions of its move in the writer's module docstring:
  (1) lines present when a watermark is adopted are not verified;
  (2) a writer of the local store is not guarded against;
  (3) the move checks the task.submitted lines past the watermark, step 0 checks no line past it, and other lines past
      it are not checked;
  (4) while a task.submitted line without its row, or with a malformed payload, or an unreadable line, lies past the
      watermark, the watermark does not move, and a change or a cut after that line is not refused at start; such a
      task.submitted line without its row names nothing and releases no lease (task TASK-299);
  (5) appends between the creation of a store and its first recovery set no watermark, and step 0 then adopts the whole
      log, reported;
  (6) since task TASK-302 launcher.start calls recover once at each start past its HEAD, base and root checks, so the
      guard is in force there;
  (7) the re-adoption is the act of the command ``aieos readopt`` (cli.py; specification 7 section 3; task TASK-369);
      the lines it takes are not verified;
  (8) a COMMIT or a read of the store that fails after the line is written raises, with the line standing;
  (9) step 0, ``readopt`` and ``readopt_view`` read the log first and the watermark after it. An append between these
      two reads can move the watermark past the log that was read: step 0 and ``readopt`` then refuse a log that is not
      cut (they fail closed), and the view shows it as not covered. When there is no row, step 0 reads that in one
      transaction and sets the row in another, and an append before the second leaves the watermark at the shorter log
      that was read;
  (10) an unreadable line makes recovery and ``readopt`` refuse the log until it is repaired by hand, and a malformed
      watermark row refuses every start until ``readopt`` replaces it;
  (11) when the process stops between the append of ``readopt`` and its setting of the watermark, or when its second
      read finds a changed log, its record was appended and may no longer stand, and the re-adoption's own setting was
      not made; an append, its own included, can have moved the watermark. It does not see a change
      after its second read: the watermark is then that of the log it read, and the next start checks the log against
      it.
- The release (task TASK-299): a line at or before the watermark needs no submission row, a line adopted unverified too,
  so it releases its lease; a lease whose line names nothing is not released at start and expires by its own expiry.
"""

import datetime
import json
import os
import re

from aieos_bootstrap import gitread
from aieos_bootstrap import recovery
from aieos_bootstrap import writer

_COMMIT = re.compile(r'[0-9a-f]{40}')
_HEAD_OUT = re.compile(rb'[0-9a-f]{40}\n')
_PARAGRAPH = re.compile(r'\n[ \t]*\n')
_ZERO = datetime.timedelta(0)
DEFAULT_MAX_COMMITS = 10000
MAX_COMMITS = 100000
RESULT_KEYS = frozenset({'result', 'reason', 'findings', 'appended', 'released', 'expired', 'left_out'})
READOPT_KEYS = frozenset({'result', 'reason', 'findings', 'count'})
READOPT_VIEW_KEYS = frozenset({'state', 'count', 'length', 'sha256'})
_REFUSED_WATERMARK = ('log: step 0: the log does not begin with the bytes of the watermark, so it was cut or changed '
                      'below it; nothing is appended, released or expired; see aieos readopt')
_MALFORMED_WATERMARK = ('log: step 0: the watermark row is malformed, so the log cannot be checked against it; '
                        'nothing is appended, released or expired; see aieos readopt')
_NO_STORE = ('step 0: no local store exists, so the log is not checked against a watermark and no session can start; '
             'run aieos store once for this project on this machine')
_ADOPTED = ('step 0: the store held no watermark; the present log is adopted as the watermark, with %d task.submitted '
            'lines, which are not verified')
_READOPT_SUBJECT = ('re-adoption of the event log watermark: %d task.submitted lines not covered by the old watermark')


class _Stop(Exception):
    """A step that ends the recovery with a refusal: its reason and findings."""

    def __init__(self, reason, findings):
        Exception.__init__(self, reason)
        self.reason = reason
        self.findings = list(findings)


def _is_str(value):
    return isinstance(value, str) and value != ''


def _token_text(token):
    """Two fencing tokens are compared as eventlog and recovery compare them: the canonical JSON text (None when it
    cannot be written, so it equals nothing)."""
    try:
        return json.dumps(token, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)
    except (TypeError, ValueError, RecursionError):
        return None


def _argument_findings(root, repo, recorder, now, head, max_commits):
    """AC1: what is wrong with the arguments, as a list of findings (empty when every argument is in form)."""
    found = []
    for name, value in (('root', root), ('repo', repo)):
        if not (_is_str(value) and os.path.isabs(value)):
            found.append('argument: %s is not a non-empty absolute path string' % name)
    if not _is_str(recorder):
        found.append('argument: recorder is not a non-empty string')
    if not (isinstance(now, datetime.datetime) and now.tzinfo is not None and now.utcoffset() == _ZERO
            and now.microsecond == 0):
        found.append('argument: now is not a timezone-aware datetime in UTC with whole seconds')
    if head is not None and not (isinstance(head, str) and _COMMIT.fullmatch(head)):
        found.append('argument: head is not None or 40 lowercase hexadecimal characters')
    if type(max_commits) is not int or not 1 <= max_commits <= MAX_COMMITS:
        found.append('argument: max_commits is not an int from 1 to %d' % MAX_COMMITS)
    return found


def _read_failure(name, r):
    """AC2: why a read result does not count, or None when it does."""
    if not isinstance(r, dict) or not {'exit', 'out', 'err', 'error'} <= set(r):
        return 'git: %s gave no result in gitread.run\'s form' % name
    if r['error'] is not None:
        return 'git: %s was not run or did not finish: %s' % (name, r['error'])
    if r['exit'] != 0:
        return 'git: %s exited with %r' % (name, r['exit'])
    return None


def _call(read, repo, args):
    name = ' '.join(args)
    try:
        r = read(repo, list(args))
        why = _read_failure(name, r)
    except Exception as exc:  # AC10: no exception escapes
        raise _Stop('git', ['git: %s raised %s' % (name, type(exc).__name__)])
    if why is not None:
        raise _Stop('git', [why])
    return name, r


def _resolve_head(read, repo):
    """AC2: the 40-hex id HEAD names."""
    name, r = _call(read, repo, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
    out = r['out']
    if not (isinstance(out, bytes) and _HEAD_OUT.fullmatch(out)):
        raise _Stop('git', ['git: %s did not give 40 lowercase hexadecimal characters and one LF' % name])
    return out[:40].decode('ascii')


def _listed(read, repo, head, max_commits):
    """{id: bytes} of commits reachable from head, by one start of git; {} when that read fails in any way. It is only a
    store of bytes, each proved by its own id: the walk decides which commits belong (task TASK-386; DEF-0233)."""
    try:
        r = _call(read, repo, ['rev-list', '--header', '-n', str(max_commits), head])[1]
        return gitread.parse_listed(r['out'])
    except _Stop:
        return {}


def _read_commit(read, repo, commit_id, listed):
    """AC2: the parsed commit, from the listed bytes or by a read of its own; raises _Stop when it cannot be read."""
    name = 'the commit %s in rev-list --header' % commit_id
    data = listed.get(commit_id)
    if data is None:
        name, r = _call(read, repo, ['cat-file', '-p', commit_id])  # the finding names the read that gave the bytes
        data = r['out']
    parsed = gitread.parse_commit(data)
    if parsed['error'] is not None:
        raise _Stop('git', ['git: %s is out of form: %s' % (name, parsed['error'])])
    for parent in parsed['parents']:
        if not _COMMIT.fullmatch(parent):
            raise _Stop('git', ['git: %s names a parent that is not 40 lowercase hexadecimal characters' % name])
    return parsed


def _walk(read, repo, head, max_commits):
    """AC2, AC3: every commit reachable from head, each once, in a post-order that visits a commit's parents in the
    order its header lists them (parents before children); raises _Stop on a failed read or past the bound. A commit
    that the one read gives and that is not proved by its bytes is read a second time, alone."""
    listed = _listed(read, repo, head, max_commits)
    parsed = {head: _read_commit(read, repo, head, listed)}
    order = []
    stack = [(head, iter(parsed[head]['parents']))]
    while stack:
        commit_id, parents = stack[-1]
        parent = next(parents, None)
        if parent is None:
            stack.pop()
            order.append(commit_id)
            continue
        if parent in parsed:
            continue
        if len(parsed) >= max_commits:
            raise _Stop('bound', ['bound: more than %d commits are reachable from %s' % (max_commits, head)])
        parsed[parent] = _read_commit(read, repo, parent, listed)
        stack.append((parent, iter(parsed[parent]['parents'])))
    return [(c, parsed[c]['message']) for c in order]


def _body_rule(walked):
    """AC3: the commits given to reconcile, the ids left out with a finding, and those findings."""
    commits, left_out, findings = [], [], []
    for commit_id, message in walked:
        paragraphs = [p for p in _PARAGRAPH.split(message.strip('\n')) if p.strip()]
        if len(paragraphs) >= 2:
            commits.append({'commit': commit_id, 'message': message})
            continue
        trailer, bad = recovery.trailers(message)
        if trailer['task'] is not None or bad:
            left_out.append(commit_id)
            findings.append('left out: commit %s has no message body, so git reads no trailer block in it; its '
                            'trailers are not taken and nothing is appended for it (DEF-0030)' % commit_id)
    return commits, left_out, findings


def _new_lines(given, r):
    """AC5: the event lines reconcile appended after the given bytes, matched one to one with its appended events."""
    log = r.log
    if not (isinstance(log, bytes) and log.startswith(given)):
        raise _Stop('log', ['log: reconcile\'s log does not begin with the log it was given; nothing is appended'])
    new = log[len(given):]
    lines = new.split(b'\n')[:-1] if new.endswith(b'\n') or not new else None
    events = [e for e in r.events if e['result'] == 'appended']
    if lines is None or len(lines) != len(events):
        raise _Stop('log', ['log: reconcile\'s new lines do not match its appended events; nothing is appended'])
    out = []
    for event, raw in zip(events, lines):
        line = json.loads(raw.decode('utf-8'))
        if not isinstance(line, dict) or line.get('event_id') != event['event_id']:
            raise _Stop('log', ['log: reconcile\'s line for %s is not its event; nothing is appended'
                                % event['event_id']])
        out.append(line)
    return out


def _outcome(w):
    """AC5: the writer's result as an exact str; raises when it cannot be read."""
    outcome = getattr(w, 'result', None)
    if type(outcome) is not str:
        raise TypeError('the result is not a string')
    return outcome


def _one_record_line(after, log, event_id):
    """True when ``after`` is ``log`` followed by exactly one LF-terminated line whose event_id is ``event_id``."""
    rest = after[len(log):]
    if not (after.startswith(log) and rest.endswith(b'\n') and rest.count(b'\n') == 1):
        return False
    line = json.loads(rest.decode('utf-8'))
    return isinstance(line, dict) and line.get('event_id') == event_id


def _readopt_state(root, log, mark_state):
    """What a re-adoption of ``log`` meets, as (state, count): "no_store", "no_row" (no watermark row), "damaged" (the
    log), "covered" (nothing to adopt), "held_back", "not_covered" (the log does not begin with the watermark's
    bytes) or "malformed" (the row). count is the number of task.submitted lines the old watermark does not cover,
    None for the first four."""
    found = mark_state(root, log)
    if found is None:
        return 'no_store', None
    if found['mark'] is None and not found['malformed']:
        return 'no_row', None
    if writer.log_damaged(log):
        return 'damaged', None
    if found['covers']:
        if not found['held_back']:
            return 'covered', None
        return 'held_back', writer.submitted_count(log, found['mark']['length'])
    return 'malformed' if found['malformed'] else 'not_covered', writer.submitted_count(log)


def readopt_view(root, read_log=None, mark_state=None):
    """What ``readopt`` would meet, with nothing written (task TASK-369; specification 7 section 3): a mapping with
    READOPT_VIEW_KEYS, the state and the count of _readopt_state, the log's length in bytes and its SHA-256, all of the
    log as read once. writer.watermark_state takes the store's write lock for its read. An exception of a read, that
    of a store that stays locked included, reaches the caller."""
    log = (writer.read_log if read_log is None else read_log)(root)
    state, count = _readopt_state(root, log, writer.watermark_state if mark_state is None else mark_state)
    return {'state': state, 'count': count, 'length': len(log), 'sha256': writer.log_id(log)}


def readopt(root, recorder, now, read_log=None, append=None, mark_state=None, set_mark=None, expected=None):
    """The explicit re-adoption of the watermark (task TASK-300; specification 1 revision 8 section 7 step 0); recover
    never calls it. It is allowed after a refusal of step 0 (the log does not begin with the watermark's bytes, or the
    row is malformed) or while a task.submitted line without its submission row holds the watermark back.
    ``mark_state`` reads the row and the held-back state in one transaction. It appends one record.added observation
    whose subject states the act and the number of task.submitted lines the old watermark did not cover (all of them
    when the log was refused). ``expected`` (task TASK-369), when given, is the SHA-256 of the log the caller was shown:
    another log is refused with reason "changed" before the append, and so is, by the writer's guard, a log that
    changed between its read here and that guard. The watermark is set only when the log read after that append is the
    checked log followed by exactly one line with the record's event_id (its other keys are not compared). Returns a
    mapping with READOPT_KEYS: result "done", "nothing" (the watermark covers the log and nothing holds it back) or
    "refused" with reason "argument", "no_watermark" (no store or no row), "log" (a damaged log), "changed" or
    "store"; count is that number for "done", else None. When the record was appended and the watermark was not set,
    the record may no longer stand, and an append, its own included, can have moved the watermark. An exception of an
    injected function becomes a result."""
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    mark_state = writer.watermark_state if mark_state is None else mark_state
    set_mark = writer.set_watermark if set_mark is None else set_mark

    def ended(result, reason=None, findings=(), count=None):
        return {'result': result, 'reason': reason, 'findings': list(findings), 'count': count}

    if not (_is_str(root) and os.path.isabs(root) and _is_str(recorder) and isinstance(now, datetime.datetime)
            and now.tzinfo is not None and now.utcoffset() == _ZERO and now.microsecond == 0):
        return ended('refused', 'argument', ['argument: root, recorder or now is out of form'])
    standing = ''
    try:
        log = read_log(root)
        log_sha256 = writer.log_id(log)
        if expected is not None and log_sha256 != expected:
            return ended('refused', 'changed', ['log: not the log whose SHA-256 was given; nothing is written'])
        state, count = _readopt_state(root, log, mark_state)
        if state == 'no_store':
            return ended('refused', 'no_watermark', ['store: no store, so there is no watermark'])
        if state == 'no_row':
            return ended('refused', 'no_watermark', ['store: no watermark row; the next start adopts the log, '
                                                     'unless it is damaged'])
        if state == 'damaged':
            return ended('refused', 'log', ['log: the log is damaged, so it is not adopted'])
        if state == 'covered':
            return ended('nothing')
        event_id = 'readopt-%s' % log_sha256
        record = {'record_id': event_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                  'recorder': recorder, 'subject': _READOPT_SUBJECT % count}
        standing = '; the record may stand and the re-adoption did not set the watermark'
        answer = append(root, 'record.added', record, event_id, now, recorder, expected_log_sha256=log_sha256)
        outcome = _outcome(answer)
        if outcome == 'refused' and getattr(answer, 'reason', None) == 'changed':
            return ended('refused', 'changed', ['log: the log changed after it was read; nothing is written'])
        if outcome != 'appended':
            return ended('refused', 'store', ['store: the writer gave %r for the re-adoption record' % outcome])
        standing = ('; the record was appended and may no longer stand; the re-adoption\'s own setting was not made, '
                    'and an append, its own included, can have moved the watermark')
        after = read_log(root)
        if not _one_record_line(after, log, event_id):
            return ended('refused', 'store', ['store: the log is not the checked log followed by the re-adoption '
                                              'record%s' % standing])
        standing = '; the record was appended and the watermark may be set'
        state = getattr(set_mark(root, after), 'result', None)
        if state != 'done':
            return ended('refused', 'store', ['store: setting the watermark gave %r; the record was appended and the '
                                              're-adoption\'s own setting was not made' % (state,)])
    except Exception as exc:
        return ended('refused', 'store', ['store: the re-adoption raised %s%s' % (type(exc).__name__, standing)])
    return ended('done', count=count)


def _task_text(task_id):
    """A held lease's task_id as a finding shows it; it raises nothing (DEF-0054 M7)."""
    try:
        return '%s' % (task_id,)
    except Exception:  # noqa: BLE001 - AC10: a task_id whose text form raises
        return 'a task whose id cannot be shown'


def recover(root, repo, recorder, now, head=None, max_commits=DEFAULT_MAX_COMMITS, read=None, read_log=None,
            append=None, leases=None, release=None, expire=None, submissions=None, mark_state=None, set_mark=None):
    """Run recovery at start (TASK-026 AC1 to AC10); returns a mapping with RESULT_KEYS. ``submissions`` reads the
    local store's submission rows once, for recovery.reconcile (task TASK-290). ``mark_state`` reads the store's
    watermark and ``set_mark`` sets it, for step 0 (task TASK-300)."""
    read = gitread.run if read is None else read
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    leases = writer.held_leases if leases is None else leases
    release = writer.release_lease_token if release is None else release
    expire = writer.expire_leases if expire is None else expire
    submissions = writer.held_submissions if submissions is None else submissions
    mark_state = writer.watermark_state if mark_state is None else mark_state
    set_mark = writer.set_watermark if set_mark is None else set_mark
    out = {'result': 'refused', 'reason': None, 'findings': [], 'appended': [], 'released': [], 'expired': [],
           'left_out': []}

    def ended(result, reason, findings=()):
        out['result'] = result
        out['reason'] = reason
        out['findings'].extend(findings)
        return out

    try:
        found = _argument_findings(root, repo, recorder, now, head, max_commits)
    except Exception as exc:  # AC10: an argument whose own methods raise (for example a tzinfo's utcoffset)
        found = ['argument: checking the arguments raised %s' % type(exc).__name__]
    if found:
        return ended('refused', 'argument', found)

    # AC2, AC3: the walk and the body rule.
    try:
        start = _resolve_head(read, repo) if head is None else head
        walked = _walk(read, repo, start, max_commits)
        commits, left_out, found = _body_rule(walked)
    except _Stop as stop:
        return ended('refused', stop.reason, stop.findings)
    except Exception as exc:  # AC10
        return ended('refused', 'git', ['git: the walk raised %s' % type(exc).__name__])
    out['left_out'] = left_out
    out['findings'].extend(found)

    # AC4: the log and the leases, each read once, then reconcile once.
    try:
        given = read_log(root)
        held = leases(root)
        if isinstance(held, list):
            held = list(held)  # one list for reconcile and the release step (DEF-0054 M1)
    except Exception as exc:  # AC10
        return ended('refused', 'store', ['store: reading the log or the leases raised %s' % type(exc).__name__])
    try:
        rows = submissions(root)
    except Exception as exc:  # AC10
        return ended('refused', 'store', ['store: reading the submission rows raised %s' % type(exc).__name__])
    # Step 0 (task TASK-300): the watermark, before reconcile and before any append of this function (a
    # start of the launcher can append before it calls this function).
    adopting = ''  # says that an adoption row may have been written when step 0 raises after set_mark is called
    try:
        found = mark_state(root, given)
        mark_length = None  # no line is past the watermark: an adopted log and a missing store count whole
        if found is None:
            out['findings'].append(_NO_STORE)
        elif found['malformed']:
            return ended('refused', 'log', [_MALFORMED_WATERMARK])
        elif found['mark'] is not None:
            if not found['covers']:
                return ended('refused', 'log', [_REFUSED_WATERMARK])
            if found['mark']['length'] < len(given):
                mark_length = found['mark']['length']
        elif not writer.log_damaged(given):
            adopting = '; the adoption of the watermark may stand'
            adopted = set_mark(root, given)
            state = getattr(adopted, 'result', None)
            if state == 'done':
                out['findings'].append(_ADOPTED % writer.submitted_count(given))
            elif getattr(adopted, 'reason', None) == 'no_store':
                out['findings'].append(_NO_STORE)
            else:
                return ended('refused', 'store', ['store: the adoption of the watermark gave %r' % (state,)])
    except Exception as exc:  # AC10
        return ended('refused', 'store', ['store: the watermark check raised %s%s' % (type(exc).__name__, adopting)])
    try:
        beyond = {} if mark_length is None else {'mark_length': mark_length}
        r = recovery.reconcile(given, commits, held, now, recorder, rows, **beyond)
        rfindings = [f for f in r.findings]
    except Exception as exc:  # AC10
        return ended('refused', 'store', ['store: reconcile raised %s (in its checks of the log, the commits, '
                                          'the leases, the recovery time, the recorder, the submission rows '
                                          'or the watermark length, in its own body, or in reading its findings)'
                                          % type(exc).__name__])
    damaged = [f for f in rfindings if isinstance(f, str) and f.startswith('log: ')]
    if damaged:
        return ended('refused', 'log', damaged)
    out['findings'].extend(rfindings)
    try:
        lines = _new_lines(given, r)
    except _Stop as stop:
        return ended('refused', stop.reason, stop.findings)
    except Exception as exc:  # AC10
        return ended('refused', 'log', ['log: reading reconcile\'s new lines raised %s' % type(exc).__name__])

    # AC5: the appends through the writer, one at a time.
    for line in lines:
        event_id = line.get('event_id')
        try:
            w = append(root, line.get('type'), line.get('payload'), event_id, now, recorder,
                       task_id=line.get('task_id'), fencing_token=line.get('fencing_token'))
            outcome = _outcome(w)
        except Exception as exc:  # AC10
            return ended('partial', 'store', ['store: the append of %s raised %s; nothing further is released or '
                                              'expired' % (event_id, type(exc).__name__)])
        if outcome not in ('appended', 'duplicate'):
            return ended('partial', 'store', ['store: the writer gave %r for %s; nothing further is released or '
                                              'expired' % (outcome, event_id)])
        out['appended'].append(event_id)
    try:
        after = read_log(root)
        same = after == r.log
    except Exception as exc:  # AC10
        return ended('partial', 'store', ['store: reading the log after the appends raised %s' % type(exc).__name__])
    if not same:
        return ended('partial', 'store', ['store: the log after the appends is not reconcile\'s log; nothing is '
                                          'repaired, released or expired'])

    # AC6: the release by token of every held lease that a task.submitted line naming its commit gives (TASK-299).
    for lease in held:
        try:
            task_id, token = lease['task_id'], lease['fencing_token']
            if (task_id, _token_text(token)) not in r.named:
                continue
        except Exception as exc:  # AC10: a lease whose task cannot be compared (for example an unhashable task_id)
            out['findings'].append('store: a held lease could not be compared with the logged submissions (%s); it '
                                   'is not released' % type(exc).__name__)
            continue
        try:
            rel = release(root, task_id, token)
            state = getattr(rel, 'result', None)
            done = type(state) is str and state == 'done'
            value = getattr(rel, 'value', None) if done else None
        except Exception as exc:  # AC10
            out['findings'].append('store: the release of %s raised %s; it expires by its own expiry'
                                   % (_task_text(task_id), type(exc).__name__))
            continue
        if not done:
            shown = state if type(state) is str else type(state).__name__
            out['findings'].append('store: the release of %s gave %r; it expires by its own expiry'
                                   % (_task_text(task_id), shown))
            continue
        out['released'].append(value)

    # AC7: the expiry, after a complete replay.
    try:
        out['expired'] = list(expire(root, now))
    except Exception as exc:  # AC10
        return ended('partial', 'store', ['store: the expiry raised %s' % type(exc).__name__])
    return ended('recovered', None)
