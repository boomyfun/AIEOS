"""Recovery between Git and the event log at start (task TASK-009): specification 1 section 7.

``reconcile`` takes an event log as bytes, the commits whose messages the caller read from Git (oldest first), the
leases the local store holds, the recovery time, the recorder and, required since task TASK-290, the submission rows
the local store holds, and returns a ``RecoveryResult``: the log after every event that recovery appends, the events it
built, the leases whose expiry has passed, and findings that change no state.

- Step 1: for every commit whose trailer names a task and that no task.submitted event names, a compensating
  task.submitted when a lease counts (AC3) and a submission row of that commit, that task and that token is given;
  nothing, no event and no finding, at this start when a lease counts and no such row is given, so that its holder may
  still submit it; else a record.added event with the observation of an unfenced write, which a row does not change
  (specification 1 revision 6 section 7 step 1; task TASK-290 closes DEF-0214 by this rule). A commit
  whose message names AIEOS-Task or AIEOS-Fence outside the last paragraph, in another letter case, or twice gives
  findings and no event (AC2; decision D-393 C2). A malformed value (an AIEOS-Task value that is not TASK- followed
  by digits, or an AIEOS-Fence value that is not <epoch>:<counter>) gives a finding, and that value is not used.
- Step 2: a task.submitted event whose commit is not among the given commits is reported; Git wins, and the log is
  never rewritten (AC4). A task.submitted event names its commit only when the trailer of that commit gives the same
  task and the same fencing token as the event (specification 1 section 8: every submission and its commit's trailer
  carry the token of the lease (proposed; spelling: specification 2);
  section 7 step 2: Git wins); an event that disagrees, or that names a commit whose
  trailer gives no task, no fence or a finding, is reported and names nothing, and its commit is judged by step 1
  (decision D-10369, DEF-0213). Since task TASK-299 (specification 1 revision 8 section 7 step 2): an agreeing event
  whose line ends past the watermark also needs a submission row of the same commit, task and token; without one it is
  reported, names nothing and its commit is judged by step 1.
- Step 3 (an intent file against a projection) has nothing to act on: no projection exists in the bootstrap (AC10).
- Step 4: an event the log already holds under its event_id is a duplicate and changes nothing (TASK-007's AC2).
- Step 5: the leases whose expiry is at or before the recovery time are returned, never changed (AC5).

Every event is built by ``eventlog.append``, one at a time, so TASK-007's form, idempotency and fence rules apply
unchanged; this module builds no log line itself.

Departure from a proposed sentence (decision D-390, reading (t1); stated in the contract's header): specification 1
section 7 step 1 counts "a lease on that task which the local store still holds (this step runs before step 5)";
here a lease counts only when its expiry is after the recovery time, as section 8 and concept line 849 say, so a
commit made under a lease past its expiry gives the observation, never a compensating submission.

Recorded behaviours of the trailer reading and of the checks:
- A message with CR LF line ends is read as one paragraph, since an empty line of CR LF does not separate
  paragraphs here; a line that names a key and ends with a carriage return gives a finding and no value.
- A line with text before a key is not read as a trailer. A task is read only from a line of the last paragraph that
  is exactly "AIEOS-Task: " followed by TASK- and digits, and a fence only from a line that is exactly
  "AIEOS-Fence: " followed by a non-empty epoch that neither starts nor ends with a space, ":" and digits, the form
  capture_submit writes; a line with a carriage return or a leading or trailing space is not exact. Every other line
  of the last paragraph that names either key gives a finding that names the key first, and no value. Whenever a
  finding concerns the AIEOS-Task key, no task is given; a finding on the fence key alone keeps the task and gives no
  fence (TASK-183 AC6).
- Findings echo message text with %r.
- The import check of tests/unit/test_recovery.py (ImportsTest) needs Python 3.10 or later
  (sys.stdlib_module_names).
- The purity limits below (AC10) rest on the code check; no unit test asserts them.

Limits (AC10):
- It reads nothing and writes nothing: it opens, writes and removes no file, reads no clock (the recovery time is
  given) and expires no lease. How the commits are read from Git and the leases and the submission rows from the local
  store is not shown.
- Whether an unfenced write blocks the task's acceptance stays open (specification 2 section 10 point 7).
- The agreement check reads the trailer, which any pusher writes: a form-valid line, edited or added, whose task and
  token copy the named commit's own trailer still names it (at or before the watermark with no row, past it only with
  its row), so a fenced commit under an expired or lost lease then loses its observation with no finding; the log is
  not tamper-evident (specification 1 section 10 point 3; DEF-0213).
- A cut log no longer names some commits, and step 1 judges each of them like any commit that no line names: a
  compensating task.submitted when its trailer's fence gives a pair that no task.submitted line uses, a held, unexpired
  lease of that task and token is given and its submission row is given; nothing at this start when its pair is unused,
  such a lease is given and no row is given; else the observation. An event that eventlog.append refuses gives a
  finding instead of the line, as everywhere in step 1. reconcile gives no finding for the cut itself (startup.recover's
  step 0 checks the log against the watermark).
- Every task.submitted line gives its task and token to the used pairs, whether or not it names its commit: a line that
  disagrees with its commit's trailer, a line whose commit is not given, a line past the watermark without its row and a
  compensating line appended earlier in this same start too. No compensating submission is made under that pair, and a
  commit of that pair that no line names gets the observation.
- The submission row is recorded before the append and kept when the append raises or is refused (submit's module
  docstring), so a later start under the counting lease compensates the commit its holder made, or, when the line stands
  after a raise, names the commit through that line and releases the lease; past the watermark a hand-written line of
  that commit, task and token names it. A commit captured before its row is recorded is no
  longer compensated and may get the observation (specification 1 section 10 point 6, a reading of the specification
  and not of the concept).
- A line at or before the watermark needs no submission row, a line adopted unverified too (specification 1 section 7
  step 2), so it still releases its lease at start.
- A lease whose line names nothing (it disagrees, its commit is not given, or it lies past the watermark without its
  row) is not released at start; it expires by its own expiry, which fails closed and costs only time.
- ``mark_length`` None, the default, means that no line is past the watermark. startup.recover gives it only when the
  watermark covers a shorter prefix of the log; with no local store every line counts as lying before the watermark,
  so no line then needs a row (DEF-0213).
- A writer of the local store is not guarded against.
- An event whose fencing token's epoch is an integer never agrees with a trailer, whose epoch is always text
  (decision D-391 C4 (i)): it is reported and names nothing, and its commit is judged by step 1.
"""

import datetime
import hashlib
import json
import re

from aieos_bootstrap import eventlog
from aieos_bootstrap import records

_TASK = re.compile(r'TASK-[0-9]+')
_COMMIT = re.compile(r'[0-9a-f]{40}')
_COUNTER = re.compile(r'[0-9]+')
# TASK-183 AC6: the only lines that give a value, matched against a whole line.
_TASK_LINE = re.compile(r'AIEOS-Task: (TASK-[0-9]+)')
_FENCE_LINE = re.compile(r'AIEOS-Fence: ([^ \r](?:[^\r]*[^ \r])?):([0-9]+)')
_ZERO = datetime.timedelta(0)
TASK_KEY = 'AIEOS-Task'
FENCE_KEY = 'AIEOS-Fence'
COMMIT_KEYS = frozenset({'commit', 'message'})
SUBMISSION_KEYS = frozenset({'commit', 'task_id', 'fencing_token'})
ID_PREFIX = 'recovery'


class RecoveryResult:
    """The result of one recovery.

    - ``log``: the bytes of the log after every appended event (the given bytes when nothing is appended).
    - ``events``: one dict per event built, {event_id, type, task_id, result}, result ``appended`` or ``duplicate``,
      in the order they were built.
    - ``expired``: the given leases whose expires_at is at or before the recovery time, in the given order.
    - ``findings``: what changes no state, as text.
    - ``named``: (task_id, token text) of every task.submitted line that named its commit, the compensating lines of
      this start included.
    """

    __slots__ = ('log', 'events', 'expired', 'findings', 'named')

    def __init__(self, log, events, expired, findings, named=frozenset()):
        self.log = log
        self.events = tuple(events)
        self.expired = tuple(expired)
        self.findings = tuple(findings)
        self.named = frozenset(named)

    def __repr__(self):
        return 'RecoveryResult(events=%r, expired=%d, findings=%r)' % (self.events, len(self.expired), self.findings)


def _id(commit, kind):
    """AC6: the SHA-256 hex digest of the UTF-8 text "recovery", the commit id and the kind, joined by LF."""
    return hashlib.sha256('\n'.join((ID_PREFIX, commit, kind)).encode('utf-8')).hexdigest()


def _token_text(token):
    """The one form in which two fencing tokens are compared (decision D-391 C4 (i)): the canonical JSON text of
    specification 2 section 6.1's {epoch, counter}, as eventlog compares them; None when it cannot be written, so it
    equals nothing. An epoch given as an integer and one given as text are different tokens (fail closed)."""
    try:
        return json.dumps(token, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)
    except (TypeError, ValueError, RecursionError):
        return None


def _is_utc(value):
    return isinstance(value, datetime.datetime) and value.tzinfo is not None and value.utcoffset() == _ZERO


def trailers(message):
    """AC2: the AIEOS-Task and AIEOS-Fence values of a commit message's last paragraph (Git's trailer block).

    Returns (trailer, findings): trailer is {task, fence}, each None when absent, fence {epoch, counter}; findings is a
    list of text, not empty when a line names either key in another form or names a key twice. A line naming either key
    (ignoring letter case) outside the last paragraph, or in it in another letter case, is such a form (decision D-393
    C2): the CI's own trailer rule reads an AIEOS-Task line anywhere in the message, so recovery reports it rather
    than leave the commit alone (fail closed).

    TASK-183 AC6: a value is given only by the exact line (see the module docstring), and no task is given whenever a
    finding concerns the AIEOS-Task key."""
    if not isinstance(message, str):
        raise TypeError('the message is given as a string, not %s' % type(message).__name__)
    paragraphs = [p for p in re.split(r'\n[ \t]*\n', message.strip('\n')) if p.strip()]
    last = paragraphs[-1].split('\n') if paragraphs else []
    keys = {k.lower(): k for k in (TASK_KEY, FENCE_KEY)}
    found = {TASK_KEY: [], FENCE_KEY: []}
    findings = []
    about = set()  # the keys the findings concern

    def report(key, text):
        about.add(key)
        findings.append(text)

    for paragraph in paragraphs[:-1]:
        for line in paragraph.split('\n'):
            key, sep, _ = line.partition(':')
            name = key.strip()
            if sep and name.lower() in keys:
                report(keys[name.lower()], 'trailer: %r is named outside the last paragraph' % name)
    for line in last:
        key, sep, _ = line.partition(':')
        name = key.strip()
        if not (sep and name.lower() in keys):
            continue
        if name != keys[name.lower()]:
            report(keys[name.lower()], 'trailer: %r is not spelled %r' % (name, keys[name.lower()]))
            continue
        if key != name:
            report(name, 'trailer: %r is not at the start of its line' % name)
        found[name].append(line)
    trailer = {'task': None, 'fence': None}
    for key in (TASK_KEY, FENCE_KEY):
        if len(found[key]) > 1:
            report(key, 'trailer: %s is given %d times' % (key, len(found[key])))
    if len(found[TASK_KEY]) == 1:
        line = found[TASK_KEY][0]
        exact = _TASK_LINE.fullmatch(line)
        value = line.partition(':')[2].strip()
        if exact:
            trailer['task'] = exact.group(1)
        elif not _TASK.fullmatch(value):
            report(TASK_KEY, 'trailer: %s %r is not TASK- followed by digits' % (TASK_KEY, value))
        elif line.startswith(TASK_KEY + ':'):
            report(TASK_KEY, 'trailer: %s line %r is not exactly "%s: <task>"' % (TASK_KEY, line, TASK_KEY))
    if len(found[FENCE_KEY]) == 1:
        line = found[FENCE_KEY][0]
        exact = _FENCE_LINE.fullmatch(line)
        value = line.partition(':')[2].strip()
        epoch, sep, counter = value.rpartition(':')
        if exact:
            trailer['fence'] = {'epoch': exact.group(1), 'counter': int(exact.group(2))}
        elif not (sep and epoch and _COUNTER.fullmatch(counter)):
            report(FENCE_KEY, 'trailer: %s %r is not <epoch>:<counter>' % (FENCE_KEY, value))
        elif line.startswith(FENCE_KEY + ':'):
            report(FENCE_KEY, 'trailer: %s line %r is not exactly "%s: <epoch>:<counter>"'
                   % (FENCE_KEY, line, FENCE_KEY))
    if TASK_KEY in about:
        trailer['task'] = None
    if FENCE_KEY in about:
        trailer['fence'] = None
    return trailer, findings


def _check_arguments(log, commits, leases, now, recorder, submissions, mark_length=None):
    if not isinstance(log, (bytes, bytearray)):
        raise TypeError('the log is given as bytes, not %s' % type(log).__name__)
    if not isinstance(commits, list):
        raise TypeError('the commits are given as a list')
    seen = set()
    for c in commits:
        if not isinstance(c, dict) or set(c) != COMMIT_KEYS:
            raise ValueError('a commit is not a mapping with exactly commit and message')
        if not (isinstance(c['commit'], str) and _COMMIT.fullmatch(c['commit'])):
            raise ValueError('a commit id is not 40 lowercase hex digits')
        if not isinstance(c['message'], str):
            raise ValueError('a commit message is not a string')
        if c['commit'] in seen:
            raise ValueError('a commit id is given twice')
        seen.add(c['commit'])
    if not isinstance(leases, list):
        raise TypeError('the leases are given as a list')
    for lease in leases:
        if not isinstance(lease, dict) or set(lease) != eventlog.LEASE_KEYS:
            raise ValueError('a lease is not a mapping with exactly task_id, fencing_token and expires_at')
        if not _is_utc(lease['expires_at']):
            raise ValueError('a lease\'s expires_at is not a timezone-aware UTC datetime')
    if not _is_utc(now):
        raise ValueError('the recovery time is not a timezone-aware UTC datetime')
    if not (isinstance(recorder, str) and recorder):
        raise ValueError('the recorder is not a non-empty string')
    if not isinstance(submissions, list):
        raise TypeError('the submission rows are given as a list')
    for row in submissions:
        if not isinstance(row, dict) or set(row) != SUBMISSION_KEYS:
            raise ValueError('a submission row is not a mapping with exactly commit, task_id and fencing_token')
        if not (isinstance(row['commit'], str) and _COMMIT.fullmatch(row['commit'])):
            raise ValueError('a submission row\'s commit is not 40 lowercase hex digits')
        if not (isinstance(row['task_id'], str) and _TASK.fullmatch(row['task_id'])):
            raise ValueError('a submission row\'s task_id is not TASK- followed by digits')
        token = row['fencing_token']
        if not (isinstance(token, dict) and set(token) == {'epoch', 'counter'} and isinstance(token['epoch'], str)
                and token['epoch'] and type(token['counter']) is int and token['counter'] >= 0):
            raise ValueError('a submission row\'s fencing_token is not {epoch: a non-empty string, counter: an int at '
                             'least 0}')
    if mark_length is not None and not (type(mark_length) is int and mark_length >= 0):
        raise ValueError('mark_length is not None or an int at least 0')


def _submissions(log):
    """The task.submitted events of a log free of findings: (commit, task_id, token text, end) of each first line,
    where end is the number of bytes of the log up to and with the line's LF. check_log splits at LF, so its lines and
    the parts of the split are in step, ignored duplicates included."""
    out = []
    end = 0
    for line, raw in zip(records.check_log(log).lines, log.split(b'\n')):
        end += len(raw) + 1
        e = line.event
        if line.duplicate_of is None and e is not None and e.get('type') == 'task.submitted':
            out.append((e['payload'].get('commit'), e.get('task_id'), _token_text(e.get('fencing_token')), end))
    return out


def observation(commit, task_id, recorder):
    """The payload of the record.added event of an unfenced write (specification 2 section 6.2; AC3)."""
    return {'record_id': _id(commit, 'unfenced_write'), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': recorder, 'subject': task_id,
            'evidence_type': 'unfenced_write', 'outcome': 'fail', 'refers_to': commit}


def reconcile(log, commits, leases, now, recorder, submissions, mark_length=None):
    """Recover the event log against the given commits at the given time. Returns a RecoveryResult (AC1).
    ``submissions``, required (task TASK-290; DEF-0214), is the local store's submission rows, each {commit, task_id,
    fencing_token}; step 1 compensates a commit only when one of them has its commit, its task and its token.
    ``mark_length`` (task TASK-299) is the watermark's length in bytes of the log: a task.submitted line that ends past
    it names its commit only when one of the rows has that commit, task and token.
    A commit id given twice raises ValueError before anything is decided, an earlier argument check raising first;
    only a direct caller can give one, since startup._walk gives each commit once."""
    _check_arguments(log, commits, leases, now, recorder, submissions, mark_length)
    log = bytes(log)
    expired = [lease for lease in leases if not lease['expires_at'] > now]
    report = records.check_log(log)
    damaged = [str(f) for _, f in report.findings()]
    if log and not log.endswith(b'\n'):
        damaged.append('2:lf: the log does not end with LF')
    if damaged:
        return RecoveryResult(log, (), expired, ['log: %s' % f for f in damaged])

    findings = []
    events = []
    given = {c['commit'] for c in commits}
    submitted = _submissions(log)
    # What each given commit's own trailer gives, when it gives a task and no finding: (task, token text), the token
    # None for no fence. An event names a commit only when it agrees with this (DEF-0213).
    own = {}
    for c in commits:
        trailer, bad = trailers(c['message'])
        if not bad and trailer['task'] is not None:
            own[c['commit']] = (trailer['task'], None if trailer['fence'] is None else _token_text(trailer['fence']))
    # Step 2: Git wins; a submission naming a commit that is not given is reported, nothing is appended; one that
    # disagrees with the trailer of the given commit it names, or lies past the watermark without its submission row,
    # is reported and names nothing.
    rows = {(s['commit'], s['task_id'], _token_text(s['fencing_token'])) for s in submissions}
    named = set()  # the commits a line names
    named_leases = set()  # (task, token) of the lines that name their commit
    for commit, task_id, token, end in submitted:
        if commit not in given:
            findings.append('step 2: the log\'s task.submitted of %s names the commit %s, which is not among the '
                            'given commits; nothing is appended' % (task_id, commit))
        elif token is None or own.get(commit) != (task_id, token):
            findings.append('step 2: the log\'s task.submitted of %s names the commit %s, whose trailer does not give '
                            'the same task and token; the event names nothing and nothing is appended'
                            % (task_id, commit))
        elif mark_length is not None and end > mark_length and (commit, task_id, token) not in rows:
            findings.append('step 2: the log\'s task.submitted of %s names the commit %s past the watermark, and the '
                            'local store holds no submission row of that commit, task and token; the event names '
                            'nothing and nothing is appended' % (task_id, commit))
        else:
            named.add(commit)
            named_leases.add((task_id, token))
    used = {(task_id, token) for _, task_id, token, _ in submitted}

    def add(event_type, payload, event_id, task_id, fencing_token=None, lease=None):
        nonlocal log
        r = eventlog.append(log, event_type, payload, event_id, now, task_id=task_id, fencing_token=fencing_token,
                            lease=lease, recorder=recorder, record_id=_id(event_id, 'refused_submission'))
        if r.result == 'refused':
            findings.append('step 1: eventlog.append refused the %s of %s (reason %s): %s'
                            % (event_type, task_id, r.reason, '; '.join(r.findings)))
            return False
        if r.result == 'appended':
            log = r.log
        events.append({'event_id': event_id, 'type': event_type, 'task_id': task_id, 'result': r.result})
        return True

    # Step 1, oldest first.
    for c in commits:
        trailer, bad = trailers(c['message'])
        if bad:
            findings.extend('commit %s: %s' % (c['commit'], f) for f in bad)
            continue
        task_id = trailer['task']
        if task_id is None or c['commit'] in named:
            continue
        token = _token_text(trailer['fence']) if trailer['fence'] is not None else None
        lease = None
        if token is not None and (task_id, token) not in used:
            for held in leases:
                if (held['task_id'] == task_id and _token_text(held['fencing_token']) == token
                        and held['expires_at'] > now):
                    lease = held
                    break
        if lease is not None and not any(s['commit'] == c['commit'] and s['task_id'] == task_id
                                         and _token_text(s['fencing_token']) == token for s in submissions):
            # Specification 1 revision 6 section 7 step 1 (DEF-0214): a counting lease and no submission row of this
            # commit, task and token: nothing is recorded for the commit at this start.
            continue
        if lease is not None:
            if add('task.submitted', {'commit': c['commit'], 'compensating': True}, _id(c['commit'], 'task.submitted'),
                   task_id, fencing_token=trailer['fence'], lease=lease):
                used.add((task_id, token))
                named.add(c['commit'])
                named_leases.add((task_id, token))
        else:
            add('record.added', observation(c['commit'], task_id, recorder), _id(c['commit'], 'record.added'), task_id)
    return RecoveryResult(log, events, expired, findings, named_leases)
