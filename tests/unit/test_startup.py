"""Unit tests of aieos_bootstrap.startup (task TASK-026, its rules R1 to R12); every rule has at least one passing case
and one failing case. The Git reader and the writer's functions are replaced by stand-ins: the reader answers from a
table of commits, and the stand-in writer keeps a log as bytes and the leases as a list, deciding each append with
eventlog.append as the real writer does, so no git starts and no file is touched here. Each test names the criteria it
stands for in its own docstring."""

import ast
import datetime
import hashlib
import pathlib
import unittest

from aieos_bootstrap import eventlog
from aieos_bootstrap import gitread
from aieos_bootstrap import recovery
from aieos_bootstrap import startup
from aieos_bootstrap import writer

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODULE = ROOT / 'src' / 'aieos_bootstrap' / 'startup.py'
FS_ROOT = str(ROOT / 'no-such-state-root')
REPO = str(ROOT)
TREE = 'b' * 40
TASK = 'TASK-026'
REC = 'aieos-core'
UTC = datetime.timezone.utc
NOW = datetime.datetime(2026, 10, 12, 10, 0, 0, tzinfo=UTC)
H1 = datetime.timedelta(hours=1)
FENCE = {'epoch': 'e0', 'counter': 3}
LEASE = {'task_id': TASK, 'fencing_token': FENCE, 'expires_at': NOW + H1}
# Task TASK-290: the submission row of the FENCED commit, which the histories below put second (cid(2)).
ROW = {'commit': '%040x' % 2, 'task_id': TASK, 'fencing_token': FENCE}
# Task TASK-300: the watermark of an empty log.
EMPTY_MARK = {'length': 0, 'sha256': hashlib.sha256(b'').hexdigest()}
PLAIN = 'Initial commit\n'
WORK = 'Do some work\n\nThe body.\n'
FENCED = 'Do the task\n\nThe body.\n\nAIEOS-Task: TASK-026\nAIEOS-Fence: e0:3\n'
UNFENCED = 'Do the task\n\nThe body.\n\nAIEOS-Task: TASK-026\n'


def cid(n):
    return '%040x' % n


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def commit_bytes(parents, message):
    head = 'tree %s\n' % TREE + ''.join('parent %s\n' % p for p in parents)
    head += 'author Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n'
    return (head + message).encode('utf-8')


class Repo:
    """A stand-in for gitread.run: HEAD and the commits from a table {id: (parents, message)}; ``fail`` maps "HEAD"
    or an id to the result (or exception) given instead."""

    def __init__(self, table, head, fail=None):
        self.table = table
        self.head = head
        self.fail = fail or {}
        self.calls = []

    def __call__(self, repo, args, *rest):
        self.calls.append((repo, list(args)) + rest)
        key = 'HEAD' if args[0] == 'rev-parse' else args[-1]
        if key in self.fail:
            given = self.fail[key]
            if isinstance(given, BaseException):
                raise given
            return given
        if key == 'HEAD':
            return ok((self.head + '\n').encode('ascii'))
        parents, message = self.table[key]
        return ok(commit_bytes(parents, message))

    def reads(self):
        return [c[1][-1] for c in self.calls if c[1][0] == 'cat-file']


def line_history(*messages):
    """A line of history, oldest first: ids cid(1) .. cid(n); returns (table, head)."""
    table = {}
    for i, message in enumerate(messages, 1):
        table[cid(i)] = ([cid(i - 1)] if i > 1 else [], message)
    return table, cid(len(messages))


class Done:
    def __init__(self, value):
        self.result = 'done'
        self.value = value


class Refused:
    def __init__(self, reason):
        self.result = 'refused'
        self.reason = reason
        self.value = None


class Store:
    """A stand-in writer that keeps a log and the leases; append decides with eventlog.append and the held lease, as
    writer.append_event does; ``stop_after`` raises on the append after that many have been made."""

    def __init__(self, log=b'', leases=None, stop_after=None, release_gives=None, release_raises=None, rows=None,
                 mark=None, no_mark=False):
        self.log = log
        self.leases = list(leases or [])
        self.rows = [dict(ROW)] if rows is None else list(rows)
        self.mark = dict(EMPTY_MARK) if mark is None else dict(mark)
        self.no_mark = no_mark
        self.stop_after = stop_after
        self.release_gives = release_gives
        self.release_raises = release_raises
        self.calls = []
        self.expected = []

    def read_log(self, root):
        self.calls.append(('read_log', root))
        return self.log

    def held(self, root):
        self.calls.append(('leases', root))
        return [dict(x) for x in self.leases]

    def submissions(self, root):
        self.calls.append(('submissions', root))
        return [dict(x) for x in self.rows]

    def mark_state(self, root, log):
        """Task TASK-300: the watermark row of the stand-in. With no mark given, a watermark of length 0: every
        log begins with it and it covers every bytes log (writer.watermark_covers raises ValueError for another
        type), so every line is past it (the strictest case; not recorded in ``calls``).
        TASK-308: a given mark is the row that mark_state returns. TASK-313: with no_mark there is no row."""
        if self.no_mark:
            return {'mark': None, 'malformed': False, 'covers': False, 'held_back': False}
        return {'mark': dict(self.mark), 'malformed': False,
                'covers': writer.watermark_covers(self.mark, log), 'held_back': False}

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None,
               expected_log_sha256=None):
        self.expected.append(expected_log_sha256)
        self.calls.append(('append', event_type, payload, event_id, appended_at, recorder, task_id, fencing_token))
        if self.stop_after is not None and len([c for c in self.calls if c[0] == 'append']) > self.stop_after:
            raise RuntimeError('stopped')
        lease = next((x for x in self.leases if x['task_id'] == task_id), None)
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id,
                            fencing_token=fencing_token, lease=lease, recorder=recorder, record_id='r' + event_id)
        if r.result == 'appended':
            self.log += r.line
        return r

    def release(self, root, task_id, token):
        self.calls.append(('release', task_id, token))
        if self.release_raises is not None:
            raise self.release_raises
        if self.release_gives is not None:
            return self.release_gives
        for x in self.leases:
            if x['task_id'] == task_id and x['fencing_token'] == token:
                self.leases.remove(x)
                return Done(x)
        return Refused('none')

    def expire(self, root, now):
        self.calls.append(('expire', now))
        gone = [x for x in self.leases if not x['expires_at'] > now]
        for x in gone:
            self.leases.remove(x)
        return gone

    def names(self):
        return [c[0] for c in self.calls]

    def appends(self):
        return [c for c in self.calls if c[0] == 'append']


def run(table, top, store, **kw):
    reader = kw.pop('reader', None) or Repo(table, top)
    kw.setdefault('submissions', store.submissions)
    kw.setdefault('mark_state', store.mark_state)
    r = startup.recover(FS_ROOT, REPO, REC, NOW, read=reader, read_log=store.read_log, append=store.append,
                        leases=store.held, release=store.release, expire=store.expire, **kw)
    return r, reader


def submitted_line(commit, compensating=False):
    """The bytes of a log holding one task.submitted of TASK-026 with FENCE for the commit, built by eventlog."""
    r = eventlog.append(b'', 'task.submitted', {'commit': commit, 'compensating': compensating}, 'ev-sub', NOW,
                        task_id=TASK, fencing_token=FENCE, lease=LEASE, recorder=REC, record_id='rec-sub')
    return r.log


class R1Arguments(unittest.TestCase):
    """TASK-026's R1: AC1."""

    def test_good_arguments_read_head(self):
        """TASK-026 AC1 and TASK-026 AC15: arguments in form are accepted and the walk starts at HEAD."""
        table, head = line_history(PLAIN)
        r, reader = run(table, head, Store())
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(reader.calls[0][1], ['rev-parse', '--verify', '--end-of-options', 'HEAD'])

    def test_each_wrong_argument_refused_before_read(self):
        """TASK-026 AC1 and TASK-026 AC15: each argument wrong in turn gives refused, reason argument, a finding
        naming it, and read is not called."""
        good = {'root': FS_ROOT, 'repo': REPO, 'recorder': REC, 'now': NOW}
        wrong = [('root', 'relative/path'), ('root', ''), ('root', None), ('repo', 'relative'), ('repo', b'/x'),
                 ('recorder', ''), ('recorder', 7), ('now', NOW.replace(tzinfo=None)),
                 ('now', NOW.replace(microsecond=5)),
                 ('now', NOW.astimezone(datetime.timezone(H1))), ('now', '2026-10-12T10:00:00Z'),
                 ('head', 'A' * 40), ('head', 'a' * 39), ('head', 7), ('max_commits', 0), ('max_commits', True),
                 ('max_commits', 100001), ('max_commits', 5.0)]
        for name, value in wrong:
            with self.subTest(name=name, value=value):
                store = Store()
                reader = Repo({}, cid(1))
                args = dict(good)
                kw = {}
                if name in args:
                    args[name] = value
                else:
                    kw[name] = value
                r = startup.recover(args['root'], args['repo'], args['recorder'], args['now'], read=reader,
                                    read_log=store.read_log, append=store.append, leases=store.held,
                                    release=store.release, expire=store.expire, **kw)
                self.assertEqual((r['result'], r['reason']), ('refused', 'argument'))
                self.assertTrue(any(name in f for f in r['findings']), r['findings'])
                self.assertEqual(reader.calls, [])
                self.assertEqual(store.calls, [])

    def test_given_head_skips_rev_parse(self):
        """TASK-026 AC1 and TASK-026 AC15: a given head is walked from without rev-parse; the bounds 1 and 100000
        are accepted."""
        table, head = line_history(PLAIN)
        for bound in (1, 100000):
            r, reader = run(table, head, Store(), head=head, max_commits=bound)
            self.assertEqual(r['result'], 'recovered')
            self.assertEqual([c[1] for c in reader.calls],
                             [['rev-list', '--header', '-n', str(bound), head], ['cat-file', '-p', head]])


class R2Walk(unittest.TestCase):
    """TASK-026's R2: AC2."""

    def test_line_of_history(self):
        """TASK-026 AC2 and TASK-026 AC15: a line of history is read once per commit with cat-file -p, when the one read
        before the walk gives none of them (TASK-386)."""
        table, head = line_history(PLAIN, WORK, WORK)
        r, reader = run(table, head, Store())
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(sorted(reader.reads()), sorted(table))
        self.assertEqual(reader.calls[1][1][:2], ['rev-list', '--header'])
        for c in reader.calls[2:]:
            self.assertEqual(c[1][:2], ['cat-file', '-p'])

    def test_merge_and_commit_reached_twice(self):
        """TASK-026 AC2 and TASK-026 AC15: a merge's two parents are both followed, and a commit reached twice is
        read once."""
        table = {cid(1): ([], PLAIN), cid(2): ([cid(1)], WORK), cid(3): ([cid(1)], WORK),
                 cid(4): ([cid(2), cid(3)], WORK)}
        r, reader = run(table, cid(4), Store())
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(sorted(reader.reads()), sorted(table))
        self.assertEqual(len(reader.reads()), 4)

    def test_each_failing_read_refuses_with_nothing_appended(self):
        """TASK-026 AC2 and TASK-026 AC15: a refused form, a timeout, a non-zero exit, an exception, a result out of
        form, an object that is not a commit and a bad HEAD answer each give refused, reason git, and nothing is
        read from the store, appended, released or expired."""
        table, head = line_history(PLAIN, UNFENCED)
        bad = [
            (head, {'exit': None, 'out': b'', 'err': b'', 'error': 'refused: the form'}),
            (head, {'exit': None, 'out': b'', 'err': b'', 'error': 'timeout'}),
            (cid(1), {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}),
            (cid(1), OSError('no git')),
            (cid(1), {'out': b''}),
            (cid(1), ok(b'not a commit object')),
            (cid(1), ok(b'\xff\xfe')),
            ('HEAD', ok(b'deadbeef\n')),
            ('HEAD', ok((head + '\n\n').encode())),
            ('HEAD', {'exit': 1, 'out': b'', 'err': b'', 'error': None}),
        ]
        for key, given in bad:
            with self.subTest(key=key, given=given):
                store = Store()
                r, _ = run(table, head, store, reader=Repo(table, head, fail={key: given}))
                self.assertEqual((r['result'], r['reason']), ('refused', 'git'))
                self.assertTrue(r['findings'] and all(f.startswith('git: ') for f in r['findings']))
                self.assertEqual(store.calls, [])
                self.assertEqual((r['appended'], r['released'], r['expired']), ([], [], []))

    def test_parent_not_forty_hex_refused(self):
        """TASK-026 AC2 and TASK-026 AC15: a parent id of 64 hexadecimal characters is refused (reason git)."""
        table = {cid(2): (['c' * 64], WORK)}
        store = Store()
        r, _ = run(table, cid(2), store)
        self.assertEqual((r['result'], r['reason']), ('refused', 'git'))
        self.assertTrue(any('parent that is not 40' in f for f in r['findings']), r['findings'])
        self.assertEqual(store.calls, [])

    def test_the_one_read_gives_a_merge_and_a_commit_out_of_form(self):
        """TASK-398 AC6 (DEF-0237), as TASK-386 AC2 asks: a history with a merge, each commit given by the one read, is
        walked as it is when each is read alone, a commit reached twice once; a commit that its bytes prove and that is
        out of form refuses, and the finding names the one read and not a read that did not run."""
        table = {}

        def add(parents, message):
            data = commit_bytes(parents, message)
            name = hashlib.sha1(b'commit %d\0' % len(data) + data, usedforsecurity=False).hexdigest()
            table[name] = data
            return name

        def walk(head, listed):
            alone = []

            def read(repo, args):
                if args[0] == 'rev-list':
                    out = b''
                    for name in listed:
                        top, _, message = table[name].partition(b'\n\n')
                        lines = b'\n'.join(b'    ' + line for line in message.split(b'\n'))
                        out += name.encode('ascii') + b'\n' + top + b'\n\n' + lines + b'\0'
                    return ok(out)
                alone.append(args[2])
                return ok(table[args[2]])
            return startup._walk(read, REPO, head, 10), alone
        root = add([], PLAIN)
        left, right = add([root], WORK), add([root], UNFENCED)
        head = add([left, right], WORK)
        plain, alone = walk(head, [])
        self.assertEqual(([name for name, _ in plain], len(alone)), ([root, left, right, head], 4))
        self.assertEqual(walk(head, list(table)), (plain, []))
        bad = add(['c' * 64], WORK)
        for listed, words in (([bad], 'git: the commit %s in rev-list --header names a parent' % bad),
                              ([], 'git: cat-file -p %s names a parent' % bad)):
            with self.assertRaises(startup._Stop) as stop:
                walk(bad, listed)
            self.assertTrue(stop.exception.findings[0].startswith(words), stop.exception.findings)

    def test_the_one_read_gives_the_commits_and_the_walk_decides(self):
        """TASK-386 AC2: with the commits given by the one read, no commit is read alone and the walk is the same as
        with that read refused, failing, raising or out of form; a commit it does not give is read alone; a commit it
        gives that HEAD does not reach is not in the walk; and the bound refuses as before."""
        commits, parents = [], []
        for message in (PLAIN, WORK, UNFENCED, WORK):
            data = commit_bytes(parents, message)
            commits.append((hashlib.sha1(b'commit %d\0' % len(data) + data, usedforsecurity=False).hexdigest(), data))
            parents = [commits[-1][0]]
        head, table = commits[2][0], dict(commits)

        def record(name):
            top, _, message = table[name].partition(b'\n\n')
            lines = b'\n'.join(b'    ' + line for line in message.split(b'\n'))
            return name.encode('ascii') + b'\n' + top + b'\n\n' + lines + b'\0'

        def walk(given, bound=10):
            alone = []

            def read(repo, args):
                if args[0] == 'rev-list':
                    if isinstance(given, Exception):
                        raise given
                    return given
                alone.append(args[2])
                return ok(table[args[2]])
            return startup._walk(read, REPO, head, bound), alone
        plain, alone = walk({'exit': None, 'out': b'', 'err': b'', 'error': 'timeout'})
        self.assertEqual([name for name, _ in plain], [name for name, _ in commits[:3]])
        self.assertEqual(sorted(alone), sorted(name for name, _ in commits[:3]))
        everything = ok(b''.join(record(name) for name in table))
        self.assertEqual(walk(everything), (plain, []))
        self.assertEqual(walk(ok(record(head) + record(commits[0][0]))), (plain, [commits[1][0]]))
        for bad in (OSError('no git'), {'out': b''}, ok(None), ok(b'\xff'), dict(everything, exit=128),
                    dict(everything, error='timeout')):
            self.assertEqual(walk(bad)[0], plain)
            self.assertEqual(len(walk(bad)[1]), 3)
        with self.assertRaises(startup._Stop) as stop:
            walk(everything, bound=2)
        self.assertEqual(stop.exception.reason, 'bound')

    def test_bound(self):
        """TASK-026 AC2 and TASK-026 AC15: more than max_commits distinct commits gives refused, reason bound, with
        nothing read further and nothing appended; exactly max_commits passes."""
        table, head = line_history(PLAIN, WORK, WORK, UNFENCED)
        store = Store()
        r, reader = run(table, head, store, max_commits=3)
        self.assertEqual((r['result'], r['reason']), ('refused', 'bound'))
        self.assertEqual(len(reader.reads()), 3)
        self.assertEqual(store.calls, [])
        r, reader = run(table, head, Store(), max_commits=4)
        self.assertEqual(r['result'], 'recovered')


class R3OrderAndBody(unittest.TestCase):
    """TASK-026's R3: AC3."""

    def given(self, table, head, store=None):
        seen = []

        def spy(log, commits, leases, now, recorder, submissions):
            seen.append(commits)
            return original(log, commits, leases, now, recorder, submissions)
        original = recovery.reconcile
        recovery.reconcile = spy
        try:
            # Task TASK-300: the default watermark reader, so a root with no store gives its one finding.
            r, _ = run(table, head, store if store is not None else Store(), mark_state=None)
        finally:
            recovery.reconcile = original
        return r, seen[0]

    def test_parents_before_children(self):
        """TASK-026 AC3 and TASK-026 AC15: commits are given as {commit, message}, parents before children, a merge's
        parents in header order; a line of history oldest first."""
        table = {cid(1): ([], WORK), cid(2): ([cid(1)], WORK), cid(3): ([cid(1)], WORK),
                 cid(4): ([cid(3), cid(2)], WORK), cid(5): ([cid(4)], WORK)}
        r, commits = self.given(table, cid(5))
        self.assertEqual([c['commit'] for c in commits], [cid(1), cid(3), cid(2), cid(4), cid(5)])
        self.assertEqual(set(commits[0]), {'commit', 'message'})
        self.assertEqual(commits[0]['message'], WORK)
        table, head = line_history(WORK, WORK, WORK)
        r, commits = self.given(table, head)
        self.assertEqual([c['commit'] for c in commits], [cid(1), cid(2), cid(3)])

    def test_one_paragraph_with_task_left_out_with_finding(self):
        """TASK-026 AC3 and TASK-026 AC15: a one-paragraph message whose trailers give a task, or a finding (a
        mis-cased key), is not given; left_out lists it and a finding names it; nothing is appended for it."""
        for message in ('AIEOS-Task: TASK-026\n', 'aieos-task: TASK-026\n'):
            with self.subTest(message=message):
                table = {cid(1): ([], message)}
                store = Store()
                r, commits = self.given(table, cid(1), store)
                self.assertEqual(commits, [])
                self.assertEqual(r['left_out'], [cid(1)])
                self.assertTrue(any(cid(1) in f and f.startswith('left out: ') for f in r['findings']))
                self.assertEqual(store.appends(), [])

    def test_one_paragraph_without_trailer_left_out_silently(self):
        """TASK-026 AC3 and TASK-026 AC15: a one-paragraph message with no trailer is not given and not listed."""
        table = {cid(1): ([], PLAIN), cid(2): ([cid(1)], WORK)}
        r, commits = self.given(table, cid(2))
        self.assertEqual([c['commit'] for c in commits], [cid(2)])
        self.assertEqual(r['left_out'], [])
        self.assertEqual(r['findings'], [startup._NO_STORE])


class R4Reconcile(unittest.TestCase):
    """TASK-026's R4: AC4."""

    def test_log_and_leases_read_once_and_findings_copied(self):
        """TASK-026 AC4 and TASK-026 AC15: the log and the leases are read once each before reconcile (the log once
        more after the appends), and reconcile's other findings are copied."""
        table, head = line_history(PLAIN, 'Two\n\nBody.\n\nAIEOS-Task: TASK-026\nAIEOS-Task: TASK-027\n')
        store = Store()
        r, _ = run(table, head, store)
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(store.names()[:2], ['read_log', 'leases'])
        self.assertEqual(store.names().count('read_log'), 2)
        self.assertEqual(store.names().count('leases'), 1)
        self.assertTrue(any('is given 2 times' in f for f in r['findings']), r['findings'])

    def test_damaged_log_refused(self):
        """TASK-026 AC4 and TASK-026 AC15: a damaged log gives refused, reason log, its "log: " findings, and nothing
        appended, released or expired."""
        table, head = line_history(UNFENCED)
        for log in (b'not json\n', submitted_line(cid(9))[:-1]):
            with self.subTest(log=log):
                store = Store(log=log, leases=[LEASE])
                r, _ = run(table, head, store)
                self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
                self.assertTrue(r['findings'] and all(f.startswith('log: ') for f in r['findings']))
                self.assertEqual(store.names(), ['read_log', 'leases', 'submissions'])


class R5Appends(unittest.TestCase):
    """TASK-026's R5: AC5."""

    def test_exact_append_calls(self):
        """TASK-026 AC5 and TASK-026 AC15: each event reconcile appended goes to append once, in order, with the line's
        own type, payload, event_id, task_id and token; the log after equals reconcile's log."""
        table, head = line_history(PLAIN, FENCED, UNFENCED)
        store = Store(leases=[LEASE])
        given = [{'commit': cid(2), 'message': FENCED}, {'commit': cid(3), 'message': UNFENCED}]
        expected = recovery.reconcile(b'', given,
                                      [LEASE], NOW, REC, [ROW])
        r, _ = run(table, head, store)
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(store.log, expected.log)
        calls = store.appends()
        self.assertEqual([c[1] for c in calls], ['task.submitted', 'record.added'])
        self.assertEqual(calls[0][2], {'commit': cid(2), 'compensating': True})
        self.assertEqual(calls[0][6:], (TASK, FENCE))
        self.assertEqual(calls[1][6:], (TASK, None))
        self.assertEqual(calls[1][2]['refers_to'], cid(3))
        self.assertEqual([c[3] for c in calls], [e['event_id'] for e in expected.events])
        self.assertEqual(r['appended'], [e['event_id'] for e in expected.events])
        for c in calls:
            self.assertEqual((c[4], c[5]), (NOW, REC))

    def test_refused_append_stops_the_rest(self):
        """TASK-026 AC5 and TASK-026 AC15: an append refused (or raising) stops the appends there, partial, reason
        store, a finding naming the event, and nothing is released or expired."""
        table, head = line_history(PLAIN, FENCED, UNFENCED)

        class Refuse(Store):
            def append(self, *args, **kw):
                self.calls.append(('append',) + args[1:])
                return Refused('fence')
        for store in (Refuse(leases=[LEASE]), Store(leases=[LEASE], stop_after=0)):
            with self.subTest(store=type(store).__name__):
                r, _ = run(table, head, store)
                self.assertEqual((r['result'], r['reason']), ('partial', 'store'))
                self.assertEqual(len(store.appends()), 1)
                self.assertTrue(any(store.appends()[0][3] in f for f in r['findings']))
                self.assertNotIn('release', store.names())
                self.assertNotIn('expire', store.names())

    def test_log_inequality_finding(self):
        """TASK-026 AC5 and TASK-026 AC15: when the log read after the appends differs from reconcile's, a finding
        says so and the result is partial, with nothing released or expired."""
        table, head = line_history(PLAIN, UNFENCED)

        class Drift(Store):
            def append(self, *args, **kw):
                r = Store.append(self, *args, **kw)
                self.log = self.log.replace(b'"outcome":"fail"', b'"outcome":"pass"')
                return r
        store = Drift()
        r, _ = run(table, head, store)
        self.assertEqual((r['result'], r['reason']), ('partial', 'store'))
        self.assertTrue(any('not reconcile\'s log' in f for f in r['findings']))
        self.assertNotIn('expire', store.names())


class R6Release(unittest.TestCase):
    """TASK-026's R6: AC6."""

    def test_compensating_submission_released_by_token(self):
        """TASK-026 AC6 and TASK-026 AC15: the lease of a compensating submission is released by its token."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        r, _ = run(table, head, store)
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual([c for c in store.calls if c[0] == 'release'], [('release', TASK, FENCE)])
        self.assertEqual(r['released'], [LEASE])
        self.assertEqual(store.leases, [])

    def test_earlier_logged_submission_releases(self):
        """TASK-026 AC6 and TASK-026 AC15: a held lease whose task and token an earlier logged task.submitted names
        is released, though nothing is appended in this run."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(log=submitted_line(cid(2)), leases=[LEASE])
        r, _ = run(table, head, store)
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(store.appends(), [])
        self.assertEqual(r['released'], [LEASE])

    def test_other_token_or_task_not_released(self):
        """TASK-026 AC6 and TASK-026 AC15: a held lease of another token, of a task no task.submitted names, or of
        another task with the submitted token, is not released; no release for an observation."""
        other_token = {'task_id': TASK, 'fencing_token': {'epoch': 'e0', 'counter': 4}, 'expires_at': NOW + H1}
        other_task = {'task_id': 'TASK-099', 'fencing_token': {'epoch': 'e0', 'counter': 5}, 'expires_at': NOW + H1}
        same_token = {'task_id': 'TASK-098', 'fencing_token': FENCE, 'expires_at': NOW + H1}
        table, head = line_history(PLAIN, UNFENCED)
        store = Store(log=submitted_line(cid(9)), leases=[other_token, other_task, same_token])
        r, _ = run(table, head, store)
        self.assertEqual(r['result'], 'recovered')
        self.assertNotIn('release', store.names())
        self.assertEqual(r['released'], [])
        self.assertEqual(len(store.appends()), 1)

    def test_refused_or_raising_release_goes_on(self):
        """TASK-026 AC6 and TASK-026 AC15: a refused, unreadable or raising release gives a finding naming the task,
        and the recovery goes on to the expiry."""

        class Bad:
            @property
            def result(self):
                raise ValueError('unreadable')
        table, head = line_history(PLAIN, FENCED)
        for kw in ({'release_gives': Refused('token')}, {'release_raises': OSError('locked')},
                   {'release_gives': Bad()}, {'release_gives': object()}):
            with self.subTest(kw=kw):
                store = Store(leases=[LEASE], **kw)
                r, _ = run(table, head, store)
                self.assertEqual(r['result'], 'recovered')
                self.assertEqual(r['released'], [])
                self.assertTrue(any(TASK in f and 'release' in f for f in r['findings']), r['findings'])
                self.assertIn('expire', store.names())


class R7Expiry(unittest.TestCase):
    """TASK-026's R7: AC7."""

    def test_expire_once_after_complete_replay(self):
        """TASK-026 AC7 and TASK-026 AC15: expire is called once, last, and its leases are the result's expired."""
        past = {'task_id': 'TASK-099', 'fencing_token': {'epoch': 'e0', 'counter': 1}, 'expires_at': NOW}
        table, head = line_history(PLAIN, UNFENCED)
        store = Store(leases=[past])
        r, _ = run(table, head, store)
        self.assertEqual((r['result'], r['reason']), ('recovered', None))
        self.assertEqual(store.names().count('expire'), 1)
        self.assertEqual(store.names()[-1], 'expire')
        self.assertEqual(r['expired'], [past])

    def test_no_expiry_after_incomplete_replay_or_raise(self):
        """TASK-026 AC7 and TASK-026 AC15: no expiry when an append fails; an expiry that raises gives partial,
        reason store, and a finding."""
        table, head = line_history(PLAIN, UNFENCED)
        store = Store(stop_after=0)
        r, _ = run(table, head, store)
        self.assertNotIn('expire', store.names())

        class Raise(Store):
            def expire(self, root, now):
                self.calls.append(('expire', now))
                raise OSError('locked')
        store = Raise()
        r, _ = run(table, head, store)
        self.assertEqual((r['result'], r['reason']), ('partial', 'store'))
        self.assertTrue(any('expiry raised OSError' in f for f in r['findings']))


class R8Reruns(unittest.TestCase):
    """TASK-026's R8: AC8."""

    def test_rerun_appends_nothing_new(self):
        """TASK-026 AC8 and TASK-026 AC15: a second recover over the same repository, log and store appends nothing
        new and releases nothing more."""
        table, head = line_history(PLAIN, FENCED, UNFENCED)
        store = Store(leases=[LEASE])
        first, _ = run(table, head, store)
        self.assertEqual(len(first['appended']), 2)
        log = store.log
        second, _ = run(table, head, store)
        self.assertEqual(second['result'], 'recovered')
        self.assertEqual(second['appended'], [])
        self.assertEqual(second['released'], [])
        self.assertEqual(store.log, log)
        self.assertEqual(len(store.appends()), 2)

    def test_run_stopped_after_one_append_completed(self):
        """TASK-026 AC8 and TASK-026 AC15: a run stopped after one of three appends is completed by the next, which
        appends the remaining two and nothing else."""
        table, head = line_history(PLAIN, UNFENCED, UNFENCED, UNFENCED)
        store = Store(stop_after=1)
        first, _ = run(table, head, store)
        self.assertEqual(first['result'], 'partial')
        self.assertEqual(first['appended'], [store.appends()[0][3]])
        store.stop_after = None
        before = len(store.appends())
        second, _ = run(table, head, store)
        self.assertEqual(second['result'], 'recovered')
        self.assertEqual(len(store.appends()) - before, 2)
        self.assertEqual(store.log.count(b'\n'), 3)
        clean = Store()
        run(table, head, clean)
        self.assertEqual(store.log, clean.log)

    def test_run_stopped_before_release_completed(self):
        """TASK-026 AC8 and TASK-026 AC15: a run stopped after a compensating append and before its release is
        completed by the next, which releases that lease by its token."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE], release_raises=RuntimeError('stopped'))
        first, _ = run(table, head, store)
        self.assertEqual(first['released'], [])
        self.assertEqual(store.leases, [LEASE])
        store.release_raises = None
        second, _ = run(table, head, store)
        self.assertEqual(second['result'], 'recovered')
        self.assertEqual(second['appended'], [])
        self.assertEqual(second['released'], [LEASE])
        self.assertEqual(store.leases, [])


class R9Defaults(unittest.TestCase):
    """TASK-026's R9: AC9."""

    def test_six_defaults_resolved_at_call_time(self):
        """TASK-026 AC9 and TASK-026 AC15: with no stand-ins given, recover calls gitread.run, writer.read_log,
        writer.append_event, writer.held_leases, writer.release_lease_token, writer.expire_leases and (task TASK-290)
        writer.held_submissions, looked up at
        call time (the module attributes are replaced for the test and restored)."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        reader = Repo(table, head)
        names = {(gitread, 'run'): reader, (writer, 'read_log'): store.read_log, (writer, 'append_event'): store.append,
                 (writer, 'held_leases'): store.held, (writer, 'release_lease_token'): store.release,
                 (writer, 'expire_leases'): store.expire, (writer, 'held_submissions'): store.submissions}
        saved = {key: getattr(*key) for key in names}
        try:
            for (module, name), value in names.items():
                setattr(module, name, value)
            r = startup.recover(FS_ROOT, REPO, REC, NOW)
        finally:
            for (module, name), value in saved.items():
                setattr(module, name, value)
        self.assertEqual(r['result'], 'recovered')
        self.assertTrue(reader.calls)
        self.assertEqual(sorted(set(store.names())), ['append', 'expire', 'leases', 'read_log', 'release',
                                                      'submissions'])
        self.assertIs(gitread.run, saved[(gitread, 'run')])

    def test_given_functions_win(self):
        """TASK-026 AC9 and TASK-026 AC15: given stand-ins are used and the defaults are not called."""
        table, head = line_history(PLAIN)
        saved = writer.read_log

        def boom(root):
            raise AssertionError('the default was called')
        writer.read_log = boom
        try:
            r, _ = run(table, head, Store())
        finally:
            writer.read_log = saved
        self.assertEqual(r['result'], 'recovered')


class R10Result(unittest.TestCase):
    """TASK-026's R10: AC10."""

    def test_result_keys(self):
        """TASK-026 AC10 and TASK-026 AC15: the result has exactly the seven keys, for each kind of result."""
        table, head = line_history(PLAIN, UNFENCED)
        for r in (run(table, head, Store())[0], run(table, head, Store(stop_after=0))[0],
                  startup.recover('x', REPO, REC, NOW)):
            self.assertEqual(set(r), startup.RESULT_KEYS)
            self.assertIn(r['result'], ('recovered', 'partial', 'refused'))
            self.assertIsInstance(r['findings'], list)

    def test_exceptions_from_each_function_caught(self):
        """TASK-026 AC10 and TASK-026 AC15: an exception from each injected function, or from reading what it
        returns, becomes a result with a finding naming its type; none escapes."""
        table, head = line_history(PLAIN, FENCED)

        def raising(*args, **kw):
            raise KeyError('x')
        for name in ('read', 'read_log', 'leases', 'submissions', 'append', 'release', 'expire'):
            with self.subTest(name=name):
                store = Store(leases=[LEASE])
                kw = {'read': Repo(table, head), 'read_log': store.read_log, 'append': store.append,
                      'leases': store.held, 'release': store.release, 'expire': store.expire,
                      'submissions': store.submissions}
                kw[name] = raising
                r = startup.recover(FS_ROOT, REPO, REC, NOW, **kw)
                self.assertEqual(set(r), startup.RESULT_KEYS)
                self.assertTrue(any('KeyError' in f for f in r['findings']), r['findings'])
        for bad in (b'x', 'not bytes', None):
            with self.subTest(log=bad):
                store = Store(leases=[LEASE])
                store.log = bad
                r, _ = run(table, head, store)
                self.assertEqual(r['result'], 'refused')
        store = Store(leases=[LEASE])
        r = startup.recover(FS_ROOT, REPO, REC, NOW, read=Repo(table, head), read_log=store.read_log,
                            append=lambda *a, **k: object(), leases=store.held, release=store.release,
                            expire=store.expire, submissions=store.submissions)
        self.assertEqual((r['result'], r['reason']), ('partial', 'store'))
        self.assertNotIn('expire', store.names())
        store = Store(leases=[LEASE])
        r = startup.recover(FS_ROOT, REPO, REC, NOW, read=Repo(table, head), read_log=store.read_log,
                            append=store.append, leases=store.held, release=store.release,
                            expire=lambda root, now: 7, submissions=store.submissions)
        self.assertEqual((r['result'], r['reason']), ('partial', 'store'))
        self.assertTrue(any('expiry raised TypeError' in f for f in r['findings']), r['findings'])

    def test_a_lease_whose_task_cannot_be_compared_does_not_escape(self):
        """TASK-026 AC10 and TASK-026 AC15 (decision D-622, F1): a held lease whose task_id cannot be hashed (a list)
        gives a finding and is not released, the other lease is still released, and no exception escapes."""
        odd = {'task_id': ['TASK-026'], 'fencing_token': FENCE, 'expires_at': NOW + H1}
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[odd, LEASE])
        r, _ = run(table, head, store)
        self.assertEqual(set(r), startup.RESULT_KEYS)
        self.assertEqual(r['result'], 'recovered')
        self.assertTrue(any('could not be compared' in f and 'TypeError' in f for f in r['findings']), r['findings'])
        self.assertEqual([c for c in store.calls if c[0] == 'release'], [('release', TASK, FENCE)])
        self.assertEqual(r['released'], [LEASE])

    def test_bad_leases_from_the_store_refused(self):
        """TASK-026 AC10 and TASK-026 AC15: leases out of form make reconcile raise; the result is refused, reason
        store, with nothing appended."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[{'task_id': TASK}])
        r, _ = run(table, head, store)
        self.assertEqual((r['result'], r['reason']), ('refused', 'store'))
        self.assertEqual(store.appends(), [])


class OncePassList(list):
    """A list whose iterations after the first ``passes`` raise."""

    def __init__(self, items, passes=1):
        super().__init__(items)
        self.left = passes

    def __iter__(self):
        if self.left < 1:
            raise RuntimeError('iterated again')
        self.left -= 1
        return super().__iter__()


class NoText(str):
    """A task_id equal to its text whose text form raises."""

    def __str__(self):
        raise RuntimeError('no text form')


class HeldLeases(unittest.TestCase):
    """TASK-170 AC4 (DEF-0054)."""

    def recover_with(self, held, **kw):
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE], **kw)
        store.held = held
        r, _ = run(table, head, store)
        return r, store

    def test_a_lease_list_is_iterated_once_by_recover(self):
        """TASK-170 AC4 (M1): recover copies the list the reader returns, so a list that can be iterated only once
        gives "recovered" and its lease is released."""
        r, _ = self.recover_with(lambda root: OncePassList([dict(LEASE)]))
        self.assertEqual((r['result'], r['released']), ('recovered', [LEASE]))

    def test_a_list_that_cannot_be_iterated_is_refused_at_the_read(self):
        """TASK-170 AC4: a list whose copy raises is refused with the read's finding."""
        r, store = self.recover_with(lambda root: OncePassList([dict(LEASE)], passes=0))
        self.assertEqual((r['result'], r['reason']), ('refused', 'store'))
        self.assertEqual(r['findings'][-1], 'store: reading the log or the leases raised RuntimeError')
        self.assertEqual(store.appends(), [])

    def test_a_tuple_of_leases_is_still_refused(self):
        """TASK-170 AC4: only a list is copied; a tuple reaches reconcile, which refuses it."""
        r, store = self.recover_with(lambda root: (dict(LEASE),))
        self.assertEqual((r['result'], r['reason']), ('refused', 'store'))
        self.assertEqual(store.appends(), [])

    def test_a_task_id_without_a_text_form_does_not_escape(self):
        """TASK-170 AC4 (M7): a refused or raising release of a lease whose task_id has no text form gives the
        finding, and no exception escapes."""
        lease = dict(LEASE, task_id=NoText(TASK))
        for kw in ({'release_gives': Refused('token')}, {'release_raises': OSError('locked')}):
            with self.subTest(kw=sorted(kw)):
                r, store = self.recover_with(lambda root: [dict(lease)], **kw)
                self.assertEqual((r['result'], r['released']), ('recovered', []))
                self.assertTrue(any('release of a task whose id cannot be shown' in f for f in r['findings']),
                                r['findings'])
                self.assertIn('expire', store.names())


class R11ReadLog(unittest.TestCase):
    """TASK-026's R11: AC11, as far as startup uses it (its own test is in tests/unit/test_writer.py)."""

    def test_read_log_is_a_writer_function(self):
        """TASK-026 AC11 and TASK-026 AC15: writer.read_log exists and refuses a root that is not a folder."""
        self.assertTrue(callable(writer.read_log))
        with self.assertRaises(ValueError):
            writer.read_log(FS_ROOT)
        with self.assertRaises(TypeError):
            writer.read_log('')


class R12Purity(unittest.TestCase):
    """TASK-026's R12: AC12, a script check of the module's source."""

    def tree(self):
        return ast.parse(MODULE.read_text(encoding='utf-8'))

    def test_imports(self):
        """TASK-026 AC12 and TASK-026 AC15: only standard-library modules and gitread, recovery and writer are
        imported."""
        names = set()
        for node in ast.walk(self.tree()):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.update('%s.%s' % (node.module, a.name) for a in node.names)
        self.assertEqual(names, {'datetime', 'json', 'os', 're', 'aieos_bootstrap.gitread',
                                 'aieos_bootstrap.recovery', 'aieos_bootstrap.writer'})

    def test_no_process_file_clock_environment_or_store_change(self):
        """TASK-026 AC12 and TASK-026 AC15: no open, process, clock, environment, dynamic code or assert; of the
        writer only the five named functions and, as task TASK-290 widens it, writer.held_submissions and, as task
        TASK-300 widens it, the watermark functions; no string naming the project-state directory."""
        tree = self.tree()
        called = set()
        attrs = set()
        for node in ast.walk(tree):
            self.assertNotIsInstance(node, ast.Assert)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                called.add(node.func.id)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                attrs.add('%s.%s' % (node.value.id, node.attr))
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                self.assertNotIn('.aieos', node.value)
        self.assertFalse(called & {'open', 'exec', 'eval', 'compile', '__import__', 'input'})
        writer_used = {a for a in attrs if a.startswith('writer.')}
        self.assertEqual(writer_used, {'writer.read_log', 'writer.append_event', 'writer.held_leases',
                                       'writer.release_lease_token', 'writer.expire_leases',
                                       'writer.held_submissions', 'writer.watermark_state', 'writer.set_watermark',
                                       'writer.log_damaged', 'writer.submitted_count', 'writer.log_id'})
        os_used = {a for a in attrs if a.startswith('os.')}
        self.assertEqual(os_used, {'os.path'})
        for bad in ('subprocess', 'importlib', 'environ', 'getenv', 'now', 'utcnow', 'time', 'open_store',
                    'grant_lease', 'start_session', 'end_session', 'release_lease', 'system', 'popen'):
            self.assertNotIn(bad, {a.split('.', 1)[1] for a in attrs}, bad)
        self.assertEqual({a for a in attrs if a.startswith('gitread.')},
                         {'gitread.run', 'gitread.parse_commit', 'gitread.parse_listed'})

    def test_check_fails_on_a_forbidden_call(self):
        """TASK-026 AC12 and TASK-026 AC15: the same check finds a forbidden call in a sample text (its failing
        case)."""
        sample = ast.parse('import subprocess\nwriter.grant_lease(x)\nopen("f")\n')
        attrs = {'%s.%s' % (n.value.id, n.attr) for n in ast.walk(sample)
                 if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        called = {n.func.id for n in ast.walk(sample) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertIn('writer.grant_lease', attrs)
        self.assertIn('open', called)


class TASK290SubmissionRows(unittest.TestCase):
    """Task TASK-290 (DEF-0214): recover reads the submission rows once and gives them to reconcile."""

    def test_the_rows_are_read_once_and_given_to_reconcile(self):
        """TASK-290: the rows are read once, after the log and the leases, and reconcile gets them as its sixth
        argument; with the row the FENCED commit is compensated."""
        seen = []
        original = recovery.reconcile

        def spy(*args):
            seen.append(args)
            return original(*args)
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        recovery.reconcile = spy
        try:
            r, _ = run(table, head, store)
        finally:
            recovery.reconcile = original
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(store.names()[:3], ['read_log', 'leases', 'submissions'])
        self.assertEqual(store.names().count('submissions'), 1)
        self.assertEqual(len(seen), 1)
        self.assertEqual(len(seen[0]), 6)
        self.assertEqual(seen[0][5], [ROW])
        self.assertEqual([c[1] for c in store.appends()], ['task.submitted'])

    def test_no_row_under_a_held_lease_appends_nothing(self):
        """TASK-290: with the lease held and no row, nothing is appended for the FENCED commit and its lease is not
        released."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE], rows=[])
        r, _ = run(table, head, store)
        self.assertEqual((r['result'], r['appended'], r['released']), ('recovered', [], []))
        self.assertEqual(store.appends(), [])
        self.assertEqual(store.leases, [LEASE])

    def test_a_raising_read_of_the_rows_is_refused(self):
        """TASK-290: a read of the rows that raises gives "refused", reason "store", its own finding, and nothing
        appended."""
        def raising(root):
            raise OSError('locked')
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        r, _ = run(table, head, store, submissions=raising)
        self.assertEqual((r['result'], r['reason']), ('refused', 'store'))
        self.assertEqual(r['findings'][-1], 'store: reading the submission rows raised OSError')
        self.assertEqual(store.appends(), [])

    def test_the_default_reads_through_the_writer(self):
        """TASK-290: with no submissions given, recover reads the rows through writer.held_submissions, looked up at
        call time."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        saved = writer.held_submissions
        writer.held_submissions = store.submissions
        try:
            r = startup.recover(FS_ROOT, REPO, REC, NOW, read=Repo(table, head), read_log=store.read_log,
                                append=store.append, leases=store.held, release=store.release, expire=store.expire)
        finally:
            writer.held_submissions = saved
        self.assertEqual(r['result'], 'recovered')
        self.assertEqual(store.names().count('submissions'), 1)
        self.assertEqual([c[1] for c in store.appends()], ['task.submitted'])


def mark_of(log):
    return {'length': len(log), 'sha256': hashlib.sha256(log).hexdigest()}


def state_of(mark, held=False, malformed=False):
    """A stand-in for writer.watermark_state with the given row."""
    def mark_state(root, log):
        covers = mark is not None and writer.watermark_covers(mark, log)
        return {'mark': mark, 'malformed': malformed, 'covers': covers, 'held_back': covers and held}
    return mark_state


class TASK300Watermark(unittest.TestCase):
    """Task TASK-300 (DEF-0213): step 0 of recover and the re-adoption, with stand-in writer functions."""

    def setter(self, result=None):
        seen = []

        def set_mark(root, log):
            seen.append(log)
            return Done(mark_of(log)) if result is None else result
        return set_mark, seen

    def test_a_log_not_beginning_with_the_watermark_is_refused(self):
        """TASK-300 AC3: a log edited below the watermark, and one cut below it, are each refused with reason "log",
        with nothing appended, released or expired; lines past the watermark are not refused."""
        log = submitted_line(cid(2))
        table, head = line_history(PLAIN, FENCED)
        for mark in (mark_of(log[:-1] + b' '), mark_of(log + b'x')):
            with self.subTest(length=mark['length']):
                store = Store(log=log, leases=[LEASE])
                set_mark, seen = self.setter()
                r, _ = run(table, head, store, mark_state=state_of(mark), set_mark=set_mark)
                self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
                self.assertEqual(r['findings'], [startup._REFUSED_WATERMARK])
                self.assertEqual((store.appends(), seen), ([], []))
                self.assertNotIn('release', store.names())
                self.assertNotIn('expire', store.names())
        store = Store(log=log, leases=[LEASE])
        r, _ = run(table, head, store, mark_state=state_of(mark_of(log[:0])))
        self.assertEqual(r['result'], 'recovered')

    def test_a_malformed_row_is_refused(self):
        """TASK-300 AC3: a malformed watermark row refuses the recovery with reason "log" and one finding, with nothing
        appended, released or expired, and no adoption."""
        log = submitted_line(cid(2))
        table, head = line_history(PLAIN, FENCED)
        store = Store(log=log, leases=[LEASE])
        set_mark, seen = self.setter()
        r, _ = run(table, head, store, mark_state=state_of(None, malformed=True), set_mark=set_mark)
        self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
        self.assertEqual(r['findings'], [startup._MALFORMED_WATERMARK])
        self.assertEqual((store.appends(), seen), ([], []))
        self.assertNotIn('release', store.names())
        self.assertNotIn('expire', store.names())

    def test_no_row_adopts_the_log_as_read_with_the_count(self):
        """TASK-300 AC4: with no watermark row the log as read, before any append of this start, is adopted and one
        finding gives its number of task.submitted lines and says they are not verified."""
        log = submitted_line(cid(9))
        table, head = line_history(PLAIN)
        store = Store(log=log)
        set_mark, seen = self.setter()
        r, _ = run(table, head, store, mark_state=state_of(None), set_mark=set_mark)
        self.assertEqual(seen, [log])
        self.assertEqual([f for f in r['findings'] if f.startswith('step 0: ')], [startup._ADOPTED % 1])
        self.assertIn('not verified', startup._ADOPTED)

    def test_a_damaged_log_is_not_adopted(self):
        """TASK-300 AC4: a damaged log is refused by reconcile and never adopted."""
        table, head = line_history(PLAIN)
        store = Store(log=b'not an event\n')
        set_mark, seen = self.setter()
        r, _ = run(table, head, store, mark_state=state_of(None), set_mark=set_mark)
        self.assertEqual((r['result'], r['reason'], seen), ('refused', 'log', []))

    def test_no_store_gives_one_finding(self):
        """TASK-300 AC4: with no local store nothing is checked and one finding says so; TASK-398 AC6: it names the
        command that makes the store."""
        self.assertIn('run aieos store once', startup._NO_STORE)
        table, head = line_history(PLAIN)
        store = Store()
        r = startup.recover(FS_ROOT, REPO, REC, NOW, read=Repo(table, head), read_log=store.read_log,
                            append=store.append, leases=lambda root: [], release=store.release,
                            expire=store.expire, submissions=lambda root: [])
        self.assertEqual(r['result'], 'recovered', r['findings'])
        self.assertEqual(r['findings'], [startup._NO_STORE])

    def test_no_store_with_a_damaged_log_still_says_so(self):
        """TASK-300 AC4: with no local store the finding is given also when the log is damaged."""
        table, head = line_history(PLAIN)
        store = Store(log=b'not an event\n')
        r, _ = run(table, head, store, mark_state=None)
        self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
        self.assertEqual(r['findings'].count(startup._NO_STORE), 1)

    def readopt(self, store, mark, held=False, malformed=False, read_log=None):
        set_mark, seen = self.setter()
        r = startup.readopt(FS_ROOT, REC, NOW, read_log=read_log or store.read_log, append=store.append,
                            mark_state=state_of(mark, held, malformed), set_mark=set_mark)
        self.assertEqual(set(r), startup.READOPT_KEYS)
        return r, seen

    def test_readopt_after_a_refusal_appends_the_observation_and_sets_the_mark(self):
        """TASK-300 AC5: after a refusal every task.submitted line is uncovered; the observation is appended (eventlog
        accepts it), its subject states that number, and the watermark is set to the log with it."""
        log = submitted_line(cid(2))
        store = Store(log=log)
        r, seen = self.readopt(store, mark_of(log + b'x'))
        self.assertEqual(len(store.appends()), 1)
        self.assertEqual(set(store.appends()[0][2]),
                         {'record_id', 'fact_kind', 'source_class', 'recorder', 'subject'})
        self.assertEqual((r['result'], r['count']), ('done', 1))
        self.assertEqual(store.appends()[0][1], 'record.added')
        self.assertEqual(store.appends()[0][2]['subject'], startup._READOPT_SUBJECT % 1)
        self.assertGreater(len(store.log), len(log))
        self.assertEqual(seen, [store.log])

    def test_readopt_while_held_back_counts_only_the_uncovered_lines(self):
        """TASK-300 AC5: with the watermark covering the log and a line holding it back, only the lines past it
        count."""
        first = submitted_line(cid(2))
        both = eventlog.append(first, 'task.submitted', {'commit': cid(3), 'compensating': False}, 'ev-two', NOW,
                               task_id=TASK, fencing_token=FENCE, lease=LEASE, recorder=REC, record_id='rec-two').log
        store = Store(log=both)
        r, seen = self.readopt(store, mark_of(first), held=True)
        self.assertEqual((r['result'], r['count']), ('done', 1))
        self.assertEqual(seen, [store.log])

    def test_readopt_of_a_malformed_row_counts_every_line(self):
        """TASK-300 AC5: a malformed row is a refusal, so the re-adoption is allowed and every line is uncovered."""
        log = submitted_line(cid(2))
        store = Store(log=log)
        r, seen = self.readopt(store, None, malformed=True)
        self.assertEqual((r['result'], r['count']), ('done', 1))
        self.assertEqual(seen, [store.log])

    def test_readopt_refuses_a_line_written_between_its_append_and_its_read(self):
        """TASK-300 AC5: a line written after the act's record, before the read, gives "refused" with the record
        appended and the watermark not set. TASK-398 AC6: it says that the record may no longer stand."""
        log = submitted_line(cid(2))
        store = Store(log=log)
        reads = []

        def read_log(root):
            reads.append(1)
            if len(reads) == 2:
                store.log += b'{"event_id": "foreign"}\n'
            return store.log
        r, seen = self.readopt(store, mark_of(log + b'x'), read_log=read_log)
        self.assertEqual((r['result'], r['reason'], r['count']), ('refused', 'store', None))
        self.assertIn('the record was appended and may no longer stand; the re-adoption\'s own setting was not made, '
                      'and an append, its own included, can have moved the watermark', r['findings'][0])
        self.assertEqual(len(store.appends()), 1)
        self.assertEqual(seen, [])

    def test_readopt_says_whether_the_record_stands(self):
        """TASK-300 AC5: when setting the watermark is refused or raises after the act's record, the finding says that
        the record was appended; when the append itself raises, that it may stand. TASK-386 AC4: it says that the
        re-adoption did not set the watermark, and when the setting raises, that the watermark may be set. TASK-398 AC6:
        no finding says that the record stands."""
        log = submitted_line(cid(2))

        def refused(root, data):
            return Refused('no_store')

        def raises(*args, **kw):
            raise RuntimeError('made-up')

        for name, append, set_mark, said, appends in (
                ('refused', None, refused,
                 'the record was appended and the re-adoption\'s own setting was not made', 1),
                ('set raises', None, raises, 'the record was appended and the watermark may be set', 1),
                ('append raises', raises, refused,
                 'the record may stand and the re-adoption did not set the watermark', 0)):
            with self.subTest(name=name):
                store = Store(log=log)
                r = startup.readopt(FS_ROOT, REC, NOW, read_log=store.read_log, append=append or store.append,
                                    mark_state=state_of(mark_of(log + b'x')), set_mark=set_mark)
                self.assertEqual((r['result'], r['reason'], r['count']), ('refused', 'store', None))
                self.assertIn(said, r['findings'][0])
                self.assertEqual(len(store.appends()), appends)

    def test_readopt_refuses_arguments_out_of_form_and_an_append_not_made(self):
        """TASK-301: a relative root is "argument"; a record not appended is "store" and no watermark is set."""
        r = startup.readopt('relative', REC, NOW)
        self.assertEqual((r['result'], r['reason']), ('refused', 'argument'))
        log = submitted_line(cid(2))
        store = Store(log=log)
        set_mark, seen = self.setter()
        r = startup.readopt(FS_ROOT, REC, NOW, read_log=store.read_log, append=lambda *a, **kw: Refused('fence'),
                            mark_state=state_of(mark_of(log + b'x')), set_mark=set_mark)
        self.assertEqual((r['result'], r['reason'], seen), ('refused', 'store', []))
        self.assertEqual(r['findings'], ["store: the writer gave 'refused' for the re-adoption record"])

    def test_readopt_view_gives_each_state_and_writes_nothing(self):
        """TASK-369 AC1: the state, the count, the length and the SHA-256 of the log as read once; nothing is
        appended."""
        log = submitted_line(cid(2))
        for name, data, state, expected in (
                ('no store', log, lambda root, given: None, ('no_store', None)),
                ('no row', log, state_of(None), ('no_row', None)),
                ('damaged', b'bad\n', state_of(mark_of(log)), ('damaged', None)),
                ('covered', log, state_of(mark_of(log)), ('covered', None)),
                ('held back', log, state_of(mark_of(b''), True), ('held_back', 1)),
                ('not covered', log, state_of(mark_of(log + b'x')), ('not_covered', 1)),
                ('malformed', log, state_of(None, False, True), ('malformed', 1))):
            with self.subTest(name=name):
                store = Store(log=data)
                r = startup.readopt_view(FS_ROOT, read_log=store.read_log, mark_state=state)
                self.assertEqual(set(r), startup.READOPT_VIEW_KEYS)
                self.assertEqual((r['state'], r['count']), expected)
                self.assertEqual((r['length'], r['sha256']), (len(data), hashlib.sha256(data).hexdigest()))
                self.assertEqual(store.names(), ['read_log'])

    def test_readopt_takes_only_the_log_whose_digest_was_given(self):
        """TASK-369 AC2: another SHA-256 is refused before the append, also when nothing is to adopt; the right one is
        adopted, and the append carries the SHA-256 of the log read, given or not."""
        log = submitted_line(cid(2))
        own = hashlib.sha256(log).hexdigest()
        for name, expected, mark, wanted in (
                ('another', 'f' * 64, mark_of(log + b'x'), ('refused', 'changed')),
                ('another over a covered log', 'f' * 64, mark_of(log), ('refused', 'changed')),
                ('its own', own, mark_of(log + b'x'), ('done', None)),
                ('none given', None, mark_of(log + b'x'), ('done', None))):
            with self.subTest(name=name):
                store = Store(log=log)
                set_mark, seen = self.setter()
                r = startup.readopt(FS_ROOT, REC, NOW, read_log=store.read_log, append=store.append,
                                    mark_state=state_of(mark), set_mark=set_mark, expected=expected)
                self.assertEqual((r['result'], r['reason']), wanted)
                done = wanted[0] == 'done'
                self.assertEqual(store.expected, [own] if done else [])
                self.assertEqual(seen, [store.log] if done else [])
                self.assertEqual(store.log == log, not done)

    def test_readopt_tells_a_missing_store_from_a_missing_row(self):
        """TASK-369 AC2 and TASK-369 AC3: no store and no watermark row are refused, each with its own finding, and
        nothing is written."""
        log = submitted_line(cid(2))
        for name, state, words in (
                ('no store', lambda root, given: None, 'store: no store, so there is no watermark'),
                ('no row', state_of(None),
                 'store: no watermark row; the next start adopts the log, unless it is damaged')):
            with self.subTest(name=name):
                store = Store(log=log)
                set_mark, seen = self.setter()
                r = startup.readopt(FS_ROOT, REC, NOW, read_log=store.read_log, append=store.append,
                                    mark_state=state, set_mark=set_mark)
                self.assertEqual((r['result'], r['reason'], r['findings'], r['count']),
                                 ('refused', 'no_watermark', [words], None))
                self.assertEqual((store.appends(), seen), ([], []))

    def test_readopt_says_when_the_writer_found_another_log(self):
        """TASK-369 AC2: the writer's refusal "changed" gives the reason "changed" and no watermark."""
        log = submitted_line(cid(2))
        set_mark, seen = self.setter()
        r = startup.readopt(FS_ROOT, REC, NOW, read_log=Store(log=log).read_log,
                            append=lambda *a, **kw: Refused('changed'),
                            mark_state=state_of(mark_of(log + b'x')), set_mark=set_mark)
        self.assertEqual((r['result'], r['reason'], seen), ('refused', 'changed', []))
        self.assertEqual(r['findings'], ['log: the log changed after it was read; nothing is written'])

    def test_the_findings_of_a_refused_start_name_the_command(self):
        """TASK-369 AC4: both findings of step 0 that refuse a start name aieos readopt."""
        for text in (startup._REFUSED_WATERMARK, startup._MALFORMED_WATERMARK):
            self.assertTrue(text.endswith('; see aieos readopt'))

    def test_the_log_is_adopted_once_before_any_append_of_this_start(self):
        """TASK-301: the adopted bytes are the log as read, not the log after this start's appends."""
        table, head = line_history(PLAIN, FENCED)
        store = Store(leases=[LEASE])
        set_mark, seen = self.setter()

        def ordered(root, log):
            store.calls.append(('set_mark',))
            return set_mark(root, log)
        r, _ = run(table, head, store, mark_state=state_of(None), set_mark=ordered)
        self.assertEqual((r['result'], len(store.appends()), seen), ('recovered', 1, [b'']))
        self.assertLess(store.names().index('set_mark'), store.names().index('append'))

    def test_a_raising_step_0_says_whether_an_adoption_may_stand(self):
        """TASK-301: the finding says so only when the raise comes once set_mark was called."""
        def raises(*args):
            raise RuntimeError('made-up')

        table, head = line_history(PLAIN)
        for name, kw, said in (('read', {'mark_state': raises}, ''),
                               ('set', {'mark_state': state_of(None), 'set_mark': raises},
                                '; the adoption of the watermark may stand')):
            with self.subTest(name=name):
                r, _ = run(table, head, Store(), **kw)
                self.assertEqual(r['findings'][-1], 'store: the watermark check raised RuntimeError' + said)

    def test_rows_out_of_form_are_named_in_the_finding(self):
        """TASK-301: a reconcile that raises on the rows says that the rows are among its inputs."""
        table, head = line_history(PLAIN, FENCED)
        r, _ = run(table, head, Store(leases=[LEASE], rows=[{'commit': 'x'}]))
        self.assertEqual(r['findings'][-1],
                         'store: reconcile raised ValueError (in its checks of the log, the commits, the leases, '
                         'the recovery time, the recorder, the submission rows or the watermark length, in its own '
                         'body, or in reading its findings)')

    def test_readopt_does_nothing_or_refuses(self):
        """TASK-300 AC5: nothing held back gives "nothing"; no watermark row and a damaged log are refused; recover
        never calls it, by name or by attribute."""
        log = submitted_line(cid(2))
        for name, store, mark, expected in (
                ('nothing', Store(log=log), mark_of(log), ('nothing', None)),
                ('no row', Store(log=log), None, ('refused', 'no_watermark')),
                ('damaged', Store(log=b'bad\n'), mark_of(log), ('refused', 'log'))):
            with self.subTest(name=name):
                r, seen = self.readopt(store, mark)
                self.assertEqual((r['result'], r['reason']), expected)
                self.assertEqual((store.appends(), seen), ([], []))
        tree = ast.parse(MODULE.read_text(encoding='utf-8'))
        recover = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'recover')
        used = [n.id for n in ast.walk(recover) if isinstance(n, ast.Name)]
        used += [n.attr for n in ast.walk(recover) if isinstance(n, ast.Attribute)]
        self.assertNotIn('readopt', used)


class TASK299Release(unittest.TestCase):
    """Task TASK-299 (DEF-0213): a lease is released only for a task.submitted line that named its commit."""

    def recovered(self, mark_state, rows=()):
        table, head = line_history(PLAIN, FENCED)
        store = Store(log=submitted_line(cid(2)), leases=[LEASE], rows=list(rows))
        r, _ = run(table, head, store, mark_state=mark_state, set_mark=lambda root, log: Done(mark_of(log)))
        self.assertEqual(r['result'], 'recovered', r['findings'])
        return r, store

    def test_a_line_past_the_watermark_without_its_row_releases_nothing(self):
        """TASK-299: a line past the watermark without its row releases no lease and is reported."""
        r, store = self.recovered(state_of(mark_of(b'')))
        self.assertEqual((r['released'], store.leases), ([], [LEASE]))
        self.assertNotIn('release', store.names())
        self.assertEqual([c[1] for c in store.appends()], ['record.added'])
        self.assertTrue(any('past the watermark' in f for f in r['findings']), r['findings'])

    def test_a_line_past_the_watermark_with_its_row_releases(self):
        """TASK-299: with its row the line names its commit and the lease is released."""
        r, _ = self.recovered(state_of(mark_of(b'')), rows=[dict(ROW)])
        self.assertEqual(r['released'], [LEASE])

    def test_a_line_before_a_shorter_watermark_releases(self):
        """TASK-301: with lines past a watermark that covers the submission, the submission needs no row."""
        first = submitted_line(cid(2))
        record = {'record_id': 'r-after', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                  'recorder': REC, 'subject': 'a subject'}
        both = eventlog.append(first, 'record.added', record, 'ev-after', NOW, recorder=REC).log
        table, head = line_history(PLAIN, FENCED)
        store = Store(log=both, leases=[LEASE], rows=[])
        r, _ = run(table, head, store, mark_state=state_of(mark_of(first)))
        self.assertEqual((r['result'], r['released']), ('recovered', [LEASE]), r['findings'])
        self.assertEqual(store.appends(), [])

    def test_a_line_that_needs_no_row_releases(self):
        """TASK-299: a line under a watermark that covers the whole log, a line of an adopted log and, with no store
        (a stand-in that still gives a held lease), any line need no row."""
        for name, mark_state in (('covered', state_of(mark_of(submitted_line(cid(2))))), ('adopted', state_of(None)),
                                 ('no store', lambda root, log: None)):
            with self.subTest(name=name):
                r, _ = self.recovered(mark_state)
                self.assertEqual(r['released'], [LEASE])


class TASK308Watermark(unittest.TestCase):
    """Task TASK-308 (DEF-0232 (7)) and TASK-313 (DEF-0243): the stand-in Store's own watermark, through run()."""

    def setter(self):
        seen = []

        def set_mark(root, log):
            seen.append(log)
            return Done(mark_of(log))
        return set_mark, seen

    def test_the_stand_in_store_holds_its_own_watermark(self):
        """TASK-308 (DEF-0232 (7)), DEF-0243 (ii): with run() given no mark_state, recover receives
        store.mark_state and it decides: a mark of a shorter prefix of the log covers (the lease is released by
        design and set_mark is not called), a mark of another log does not (nothing is appended, released,
        expired or set)."""
        first = submitted_line(cid(2))
        record = {'record_id': 'r-after', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                  'recorder': REC, 'subject': 'a subject'}
        both = eventlog.append(first, 'record.added', record, 'ev-after', NOW, recorder=REC).log
        table, head = line_history(PLAIN, FENCED)
        set_mark, seen = self.setter()
        store = Store(log=both, leases=[LEASE], rows=[], mark=mark_of(first))
        r, _ = run(table, head, store, set_mark=set_mark)
        self.assertEqual((r['result'], r['released']), ('recovered', [LEASE]), r['findings'])
        self.assertEqual((store.appends(), seen), ([], []))
        log = submitted_line(cid(2))
        set_mark, seen = self.setter()
        store = Store(log=log, leases=[LEASE], mark=mark_of(log[:-1] + b' '))
        r, _ = run(table, head, store, set_mark=set_mark)
        self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
        self.assertEqual(r['findings'], [startup._REFUSED_WATERMARK])
        self.assertEqual((store.appends(), seen), ([], []))
        self.assertNotIn('release', store.names())
        self.assertNotIn('expire', store.names())

    def test_the_default_store_reaches_the_no_mark_branches(self):
        """DEF-0243 (v) (TASK-313): a store with no watermark row, through run() and its own mark_state, reaches
        step 0's adoption of a log as read and its refusal of a damaged log (which is not adopted)."""
        log = submitted_line(cid(9))
        table, head = line_history(PLAIN)
        set_mark, seen = self.setter()
        r, _ = run(table, head, Store(log=log, no_mark=True), set_mark=set_mark)
        self.assertEqual(seen, [log])
        self.assertEqual([f for f in r['findings'] if f.startswith('step 0: ')], [startup._ADOPTED % 1])
        set_mark, seen = self.setter()
        r, _ = run(table, head, Store(log=b'not an event\n', no_mark=True), set_mark=set_mark)
        self.assertEqual((r['result'], r['reason'], seen), ('refused', 'log', []))


if __name__ == '__main__':
    unittest.main()
