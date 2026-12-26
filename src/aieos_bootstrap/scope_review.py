"""The claims of scope drift that no review has closed, and the scope review that closes them (DEF-0030; specification 4
section 7 item 2; specification 7 section 3; specification 2 section 6.2).

``claims_at(repo, log, upto=None, read=None)`` computes; it writes nothing. ``review(root, repo, commit, decision_id, now,
read=None, read_log=None, append=None)`` lists the claims up to one commit and, with a decision id, appends the
drift.detected (when there is a claim) and the authority record, through the one writer.

The commits are those of the first-parent line of refs/heads/main after the commit that the latest scope review names,
oldest first, at most MAX_JUDGED in one run; the line is read back from the tip for at most MAX_LINE commits. A scope
review counts only when its line is a record.added with neither task_id nor fencing_token, records.check_record gives no
finding and both its hashes, computed here, are the ones it holds (D-11647 ruling (1)); the latest such record in the
log is the one used. With none, or when its commit is not found on the line, nothing is judged and the answer says why.
A review made then only sets the start. A review is refused while a commit between the tip and the latest review cannot
be read, and a commit there that gitread.parse_commit refuses (one with a byte that is not UTF-8, for example) keeps it
so until it lies MAX_LINE or more commits behind the tip.

An AIEOS-Task trailer counts only when the message has at least two paragraphs: git reads the first as the subject.
A commit is judged by its changes against its first parent, with the policy and the workflow at that parent. A commit
that cannot be judged is a claim, with the paths that could be read; a commit with no changed path is no claim. The
contract of a trailer task is the file at the first parent: when the log has a task.approved of the task, only the
version that the latest one names counts; when it has none, the committed file is used and a commit it holds is counted
apart. A merge holds every path it brings to the line against the write set of the merge's own task; how a commit of the
side names its task is not seen, nor a change that the side made and undid. The reason "outside the write set" speaks of
all changed paths of a commit, while the paths listed with it leave out the non-task ones and can all lie inside it.

Limits: the claims are computed, not stored. The decision id is the statement of the caller and is not looked up. The
command has no class for a person's review. It does not check that a commit of A51 item (4) is closed only under a
decision that quotes the owner. The policy read is the self-build's, so a project without that file gets only claims
that cannot be judged. The log is read once before the two appends; the first goes only to that log, the second only to
that log plus the line the first added. A record that is well formed and whose two hashes agree counts, whoever wrote
it: its claims are not compared with the computed ones, its from is not compared with the review before, and the
drift.detected that refers_to names is not looked for. A review with a decision id needs the local store under the
root, since the writer refuses an expected log hash without one. A refused review may have appended: the drift.detected
stays in the log when the record's line is refused or the record's append raises, and a line whose own append raises
after writing it is not named in the answer. A review line's corrects key is not read, a refs/replace entry of the
repository is honoured, and nothing checks that the repository is that of the root. The count of commits that only an
unapproved contract holds is shown, never recorded.
"""
import datetime
import hashlib
import re

from aieos_bootstrap import base_inputs
from aieos_bootstrap import gitread
from aieos_bootstrap import records
from aieos_bootstrap import scope_drift
from aieos_bootstrap import scope_reconcile
from aieos_bootstrap import writer

BASE = 'refs/heads/main'
MAX_LINE = 1000
MAX_JUDGED = 100
KEY = 'held_scope_review'
EVENT_TYPE = 'drift.detected'
RECORDER = 'aieos cli scope-review'
REVIEW_KEYS = ('result', 'reason', 'findings', 'start', 'commit', 'claims', 'left', 'unapproved', 'appended',
               'duplicate')
_COMMIT = re.compile(r'[0-9a-f]{40}|[0-9a-f]{64}')
_TASK = re.compile(r'TASK-[0-9]+')
_DECISION = re.compile(r'[A-Za-z0-9-]+')
_ZERO = datetime.timedelta(0)
NO_REVIEW = 'no scope review'
NOT_ON_LINE = ('the commit of the latest scope review is not found on the first-parent line of %s (at most %d commits '
               'read)' % (BASE, MAX_LINE))


def claims_hash(claims):
    """The binding's hash of a scope review: the claimed commit ids, each followed by a line feed."""
    return hashlib.sha256(''.join(c + '\n' for c in claims).encode('ascii')).hexdigest()


def event_id(to):
    """The event id of the drift.detected of the review of ``to``."""
    return hashlib.sha256('\n'.join((EVENT_TYPE, 'scope-review', to)).encode('ascii')).hexdigest()


def _counts(record):
    """Whether a record with the key counts as a review: in form, and both hashes as computed."""
    if records.check_record(record):
        return False
    value = record[KEY]
    claims = value['claims']
    if record['approval_binding']['hash'] != claims_hash(claims):
        return False
    return not claims or record['refers_to'] == event_id(value['to'])


def reviews(events):
    """The records of the events that count as scope reviews, in log order."""
    out = []
    for event in events:
        if event.get('type') != 'record.added':
            continue
        if event.get('task_id') is not None or event.get('fencing_token') is not None:
            continue
        record = event.get('payload')
        if type(record) is dict and KEY in record and _counts(record):
            out.append(record)
    return out


def _events(log):
    """The events of the log, or None with findings."""
    report = records.check_log(log)
    found = ['log: line %d: %s' % (n, f) for n, f in report.findings()]
    if found:
        return None, found[:20]
    return [line.event for line in report.lines if line.duplicate_of is None], []


def _commit(read, repo, oid):
    """The parsed commit, or None."""
    got = read(repo, ['cat-file', '-p', oid])
    if scope_reconcile._read_failure('cat-file', got) is not None:
        return None
    parsed = gitread.parse_commit(got['out'])
    return None if parsed['error'] is not None else parsed


def _memo(read):
    seen = {}

    def run(repo, args, timeout=30):
        key = (repo, tuple(args))
        if key not in seen:
            seen[key] = read(repo, args, timeout)
        return seen[key]
    return run


def _paths(read, repo, commit, parents):
    """The changed paths against the first parent, or None."""
    if len(parents) == 1:
        got = read(repo, gitread.DIFF_TREE + [commit])
    else:
        got = read(repo, gitread.DIFF_PARENT + [parents[0], commit])
    if scope_reconcile._read_failure('diff-tree', got) is not None:
        return None
    parsed = gitread.parse_paths(got['out'])
    return None if parsed['error'] is not None else list(parsed['paths'])


def _contract(read, repo, parent, task, events):
    """(the write set or None, True when it is a committed contract with no approval in this log)."""
    got, found = base_inputs.contract_at(repo, parent, task, read)
    if found is not None:
        return None, False
    contract, digest = got
    write_set = contract.get('write_set') if type(contract) is dict else None
    paths = write_set.get('paths') if type(write_set) is dict else None
    if type(paths) is not list or not all(type(p) is str for p in paths):
        return None, False
    approved = [e for e in events if e.get('type') == 'task.approved' and e.get('task_id') == task]
    if not approved:
        return paths, True
    if approved[-1]['payload'].get('contract_hash') != digest:
        return None, False
    return paths, False


def _claim(commit, paths, tasks, why):
    return {'commit': commit, 'paths': sorted(set(paths)), 'tasks': sorted(set(tasks)), 'why': why}


def judge(read, repo, commit, events):
    """(the claim of one commit or None, True when it is no claim and only a contract with no approval holds it)."""
    parsed = _commit(read, repo, commit)
    if parsed is None or not parsed['parents']:
        return _claim(commit, [], [], 'the commit cannot be read'), False
    body = len([p for p in parsed['message'].strip('\n').split('\n\n') if p.strip()]) > 1
    values = [v for k, v in parsed['trailers'] if k == 'AIEOS-Task' and body]
    tasks = sorted({v for v in values if _TASK.fullmatch(v)})
    paths = _paths(read, repo, commit, parsed['parents'])
    if paths is None:
        return _claim(commit, [], tasks, 'its changes cannot be read'), False
    if not paths:
        return None, False
    junk = len(tasks) != len(set(values))
    held_by = [] if junk else tasks
    parent = parsed['parents'][0]
    try:
        base = scope_reconcile.read_base(repo, parent, read)
    except Exception:
        return _claim(commit, paths, tasks, 'the policy or the workflow at its parent cannot be read'), False
    contracts, committed = {}, False
    if len(held_by) == 1:
        write_set, committed = _contract(read, repo, parent, held_by[0], events)
        if write_set is not None:
            contracts[held_by[0]] = write_set
    out = scope_drift.claims({
        'commit': commit, 'parents': 1, 'trailer_tasks': held_by, 'changed_paths': paths, 'contracts': contracts,
        'non_task': scope_drift.non_task_list(base['policy']),
        'risk_rules': scope_reconcile.rules_from_policy(base['policy']),
        'evaluator': scope_reconcile.evaluator_from_workflow(base['workflow']),
        'constitution_path': scope_reconcile.CONSTITUTION_PATH, 'policy_path': scope_reconcile.POLICY_PATH})
    if out['error'] is not None:
        return _claim(commit, paths, tasks, 'the scope computation gave an error'), False
    if not out['events']:
        return None, committed and not out['detected']
    lacking = [entry['detail'] for entry in out['uncovered']]
    why = ('a task trailer out of form' if junk else 'no task' if not tasks
           else lacking[0] if lacking else 'outside the write set')
    return _claim(commit, out['events'][0]['payload']['paths'], tasks, why), False


def _line(read, repo, start):
    """The first-parent line from the tip of BASE: (the commits after ``start`` oldest first, None) or (None, why)."""
    got = read(repo, ['rev-parse', '--verify', '--end-of-options', BASE])
    if scope_reconcile._read_failure('rev-parse', got) is not None:
        return None, 'git gave no commit for %s' % BASE
    current = got['out'].decode('ascii', 'replace').strip()
    after = []
    for _ in range(MAX_LINE):
        if current == start:
            return after[::-1], None
        after.append(current)
        parsed = _commit(read, repo, current)
        if parsed is None:
            return None, 'a commit of the line cannot be read'
        if not parsed['parents']:
            break
        current = parsed['parents'][0]
    return None, NOT_ON_LINE


def _answer(reason=None, start=None, claims=(), left=0, unapproved=0, line=None):
    return {'reason': reason, 'start': start, 'claims': list(claims), 'left': left, 'unapproved': unapproved,
            'line': line}


def claims_at(repo, log, upto=None, read=None):
    """The claims that are open: a mapping with the keys reason (None when the line after the latest review was read, else
    why it was not),
    start (the commit of the latest review), claims (oldest first), left (commits of the line not judged), unapproved
    (commits held by a committed contract with no approval) and line (the commits judged; None when none could be).
    ``upto``, a commit of the line after the start, ends the run at that commit."""
    read = _memo(gitread.run if read is None else read)
    events, found = _events(log)
    if events is None:
        return _answer(reason=found[0])
    held = reviews(events)
    if not held:
        return _answer(reason=NO_REVIEW)
    start = held[-1]['commit']
    after, why = _line(read, repo, start)
    if after is None:
        return _answer(reason=why, start=start)
    judged = after[:MAX_JUDGED]
    if upto is not None and upto in judged:
        judged = judged[:judged.index(upto) + 1]
    claims, unapproved = [], 0
    for commit in judged:
        claim, committed = judge(read, repo, commit, events)
        unapproved += 1 if committed else 0
        if claim is not None:
            claims.append(claim)
    return _answer(start=start, claims=claims, left=len(after) - len(judged), unapproved=unapproved, line=judged)


def claim_text(claim):
    """One claim as one line of text: the commit, why, its tasks and at most five of its paths."""
    paths = claim['paths']
    shown = ', '.join(repr(p)[1:-1] for p in paths[:5])
    if len(paths) > 5:
        shown += ', and %d more' % (len(paths) - 5)
    return '%s (%s%s): %s' % (claim['commit'], claim['why'], ''.join(', ' + t for t in claim['tasks']),
                             shown or 'no path read')


def _result(result, reason=None, findings=(), start=None, commit=None, claims=(), left=0, unapproved=0, appended=(),
            duplicate=()):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'start': start, 'commit': commit,
            'claims': list(claims), 'left': left, 'unapproved': unapproved, 'appended': list(appended),
            'duplicate': list(duplicate)}


def _off_line(read, repo, commit):
    """None when commit is on the first-parent line of BASE within MAX_LINE commits, else why that was not found."""
    after, why = _line(read, repo, commit)
    if after is not None:
        return None
    if why != NOT_ON_LINE:
        return why
    return 'the commit is not found on the first-parent line of %s (at most %d commits read)' % (BASE, MAX_LINE)


def review(root, repo, commit, decision_id, now, read=None, read_log=None, append=None):
    """The claims up to ``commit`` and, when ``decision_id`` is not None, the review that closes them. A mapping with
    the keys of REVIEW_KEYS; result is "listed" (nothing written), "reviewed" or "refused". No exception escapes."""
    read_log = writer.read_log if read_log is None else read_log
    append = writer.append_event if append is None else append
    step = 'argument'
    try:
        if not (type(commit) is str and _COMMIT.fullmatch(commit)):
            return _result('refused', step, ['argument: the commit is not 40 or 64 lowercase hex characters'])
        if decision_id is not None and not (type(decision_id) is str and _DECISION.fullmatch(decision_id)):
            return _result('refused', step, ['argument: the decision id is not ASCII letters, digits and "-"'])
        if not (isinstance(now, datetime.datetime) and now.utcoffset() == _ZERO):
            return _result('refused', step, ['argument: now is not a datetime in UTC'])
        step = 'log'
        log = read_log(root)
        events, found = _events(log)
        if events is None:
            return _result('refused', step, found, commit=commit)
        step = 'line'
        runner = _memo(gitread.run if read is None else read)
        why = _off_line(runner, repo, commit)
        if why is not None:
            return _result('refused', step, ['line: %s' % why], commit=commit)
        if any(e.get('type') == 'record.added' and e['payload'].get('record_id') == 'scope-review-' + commit
               for e in events):
            return _result('refused', 'reviewed', ['reviewed: a record of this commit\'s review is in the log'],
                           commit=commit)
        got = claims_at(repo, log, upto=commit, read=runner)
        if got['line'] is None and got['reason'] not in (NO_REVIEW, NOT_ON_LINE):
            return _result('refused', step, ['line: %s' % got['reason']], start=got['start'], commit=commit)
        start = got['start'] if got['line'] is not None else None
        if got['line'] is not None and commit not in got['line']:
            return _result('refused', 'range', ['range: the commit is not after the latest review within the %d commits '
                                                'one run judges' % MAX_JUDGED], start=start, commit=commit)
        ids = [c['commit'] for c in got['claims']]
        listed = dict(start=start, commit=commit, claims=got['claims'], left=got['left'], unapproved=got['unapproved'])
        note = [got['reason']] if got['reason'] else []
        if decision_id is None:
            return _result('listed', findings=note, **listed)
        step = 'append'
        return _write(root, commit, decision_id, now, log, start, ids, got, listed, note, append)
    except Exception as exc:
        return _result('refused', step, ['%s: a step raised %s' % (step, type(exc).__name__)])


def _write(root, commit, decision_id, now, log, start, ids, got, listed, note, append):
    """The one or two appends of a review, each only to the log it read or that log plus its own line."""
    appended, duplicate = [], []
    events = []
    if ids:
        payload = {'paths': sorted({p for c in got['claims'] for p in c['paths']}),
                   'entities': sorted({t for c in got['claims'] for t in c['tasks']})}
        events.append((EVENT_TYPE, payload, event_id(commit)))
    record = {'record_id': 'scope-review-' + commit, 'fact_kind': 'authority', 'source_class': 'decision_agent',
              'recorder': RECORDER, 'subject': commit, 'commit': commit,
              'approval_binding': {'kind': 'scope_review', 'hash': claims_hash(ids)}, 'decision_ref': decision_id,
              KEY: {'from': start, 'to': commit, 'claims': ids}}
    if ids:
        record['refers_to'] = event_id(commit)
    events.append(('record.added', record,
                   hashlib.sha256('\n'.join(('record.added', 'scope-review', commit)).encode('ascii')).hexdigest()))
    for event_type, payload, identifier in events:
        try:
            answer = append(root, event_type, payload, identifier, now, RECORDER,
                            expected_log_sha256=hashlib.sha256(log).hexdigest())
        except Exception as exc:
            return _result('refused', 'append', ['append: a step raised %s' % type(exc).__name__], appended=appended,
                           duplicate=duplicate, **listed)
        outcome = getattr(answer, 'result', None)
        if outcome not in ('appended', 'duplicate'):
            why = getattr(answer, 'reason', None)
            return _result('refused', 'append', ['append: %s was not appended: %r' % (event_type, why)], appended=appended,
                           duplicate=duplicate, **listed)
        (appended if outcome == 'appended' else duplicate).append(identifier)
        if outcome == 'appended':
            log += answer.line
    return _result('reviewed', findings=note, appended=appended, duplicate=duplicate, **listed)
