"""Unit tests of aieos_bootstrap.writer (TASK-016 AC12, rules R1 to R8); every rule has at least one passing case and
one failing case, and each test works in its own temporary folder, removed by tempfile's own cleanup."""

import ast
import datetime
import hashlib
import io
import os
import sqlite3
import tempfile
import unittest
from unittest import mock

from aieos_bootstrap import eventlog, records, writer

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 10, 11, 12, 0, 0, tzinfo=UTC)
H1 = datetime.timedelta(hours=1)
H64 = '0123456789abcdef' * 4
C40 = 'fedcba9876543210fedcba9876543210fedcba98'
TASK = 'TASK-016'
DRAFTED = {'contract_version': 'v1', 'contract_hash': H64}
SUBMITTED = {'commit': C40, 'compensating': False}
REC = 'aieos-core'
SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'src',
                   'aieos_bootstrap')


def files_under(root):
    """Every file under the root, as paths relative to it with "/"."""
    out = []
    for here, _, names in os.walk(root):
        for name in names:
            out.append(os.path.relpath(os.path.join(here, name), root).replace(os.sep, '/'))
    return sorted(out)


def read(path):
    with open(path, 'rb') as f:
        return f.read()


class Case(unittest.TestCase):
    """Each test in its own temporary folder (AC12)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def store(self, epoch='epoch-1'):
        return writer.open_store(self.root, epoch)

    def session(self, sid='s-1', holder='agent-1', at=T0):
        r = writer.start_session(self.root, sid, holder, at)
        self.assertEqual(r.result, 'done', r)

    def grant(self, task=TASK, state='READY', holder='agent-1', sid='s-1', at=T0, until=None):
        return writer.grant_lease(self.root, task, state, holder, sid, at, at + H1 if until is None else until)

    def draft(self, event_id='ev-d', task=TASK):
        return writer.append_event(self.root, 'task.drafted', DRAFTED, event_id, T0, REC, task_id=task)


class R1Paths(Case):

    def test_only_the_two_paths_after_each_transaction(self):
        self.assertEqual(files_under(self.root), [])
        self.store()
        self.assertEqual(files_under(self.root), ['.aieos/local/state.sqlite'])
        self.session()
        self.assertEqual(self.grant().result, 'done')
        self.assertEqual(files_under(self.root), ['.aieos/local/state.sqlite'])
        self.draft()
        self.assertEqual(files_under(self.root), ['.aieos/events.jsonl', '.aieos/local/state.sqlite'])
        writer.release_lease(self.root, TASK)
        writer.expire_leases(self.root, T0)
        writer.end_session(self.root, 's-1', T0)
        self.assertEqual(files_under(self.root), ['.aieos/events.jsonl', '.aieos/local/state.sqlite'])

    def test_paths_created_on_first_use(self):
        self.draft()
        self.assertEqual(files_under(self.root), ['.aieos/events.jsonl'])
        self.assertEqual(writer.log_path(self.root), os.path.join(self.root, '.aieos', 'events.jsonl'))
        self.assertEqual(writer.store_path(self.root), os.path.join(self.root, '.aieos', 'local', 'state.sqlite'))

    def test_a_root_that_is_not_a_folder_raises(self):
        missing = os.path.join(self.root, 'absent')
        with self.assertRaises(ValueError):
            writer.append_event(missing, 'task.drafted', DRAFTED, 'ev-1', T0, REC, task_id=TASK)
        with self.assertRaises(ValueError):
            writer.open_store(missing)
        self.draft()
        with self.assertRaises(ValueError):
            writer.open_store(writer.log_path(self.root))
        with self.assertRaises(TypeError):
            writer.held_leases(None)
        self.assertFalse(os.path.exists(missing))


class R2AppendEvent(Case):

    def test_an_append_is_the_given_bytes_plus_the_line(self):
        r1 = self.draft('ev-1')
        self.assertEqual((r1.result, r1.seq), ('appended', 1))
        before = read(writer.log_path(self.root))
        r2 = self.draft('ev-2')
        self.assertEqual((r2.result, r2.seq), ('appended', 2))
        self.assertEqual(read(writer.log_path(self.root)), before + r2.line)
        self.assertEqual(records.check_log(read(writer.log_path(self.root))).findings(), [])

    def test_a_duplicate_writes_nothing(self):
        self.draft('ev-1')
        before = read(writer.log_path(self.root))
        r = self.draft('ev-1')
        self.assertEqual((r.result, r.seq, r.refusal), ('duplicate', 1, None))
        self.assertEqual(read(writer.log_path(self.root)), before)

    def test_a_refusal_writes_nothing(self):
        self.draft('ev-1')
        before = read(writer.log_path(self.root))
        r = writer.append_event(self.root, 'task.drafted', {'contract_version': 'x'}, 'ev-2', T0, REC, task_id=TASK)
        self.assertEqual((r.result, r.reason), ('refused', 'event'))
        self.assertEqual(read(writer.log_path(self.root)), before)
        r = writer.append_event(self.root, 'task.drafted', DRAFTED, 'ev-1', T0, REC, task_id='TASK-099')
        self.assertEqual((r.result, r.reason), ('refused', 'conflict'))
        self.assertEqual(read(writer.log_path(self.root)), before)

    def test_a_cut_last_line_is_never_extended(self):
        self.draft('ev-1')
        with open(writer.log_path(self.root), 'ab') as f:
            f.write(b'{"event_id":"ev-cut"')
        damaged = read(writer.log_path(self.root))
        r = self.draft('ev-2')
        self.assertEqual((r.result, r.reason), ('refused', 'log'))
        self.assertEqual(read(writer.log_path(self.root)), damaged)

    def test_recorder_is_required(self):
        for bad in (None, '', 7):
            with self.assertRaises(ValueError):
                writer.append_event(self.root, 'task.drafted', DRAFTED, 'ev-1', T0, bad, task_id=TASK)
        self.assertEqual(files_under(self.root), [])

    def test_a_failed_read_back_raises(self):
        path = writer.log_path(self.root)
        self.draft('ev-1')
        log = read(path)
        with self.assertRaises(RuntimeError):
            writer._append_line(path, log + b'x', b'{}\n')

    def test_a_failed_read_back_through_append_event_raises_and_repairs_nothing(self):
        """TASK-183 AC1: a byte added to the log before the read-back makes the public append_event raise, and the file
        keeps the earlier bytes, the new line and the added byte."""
        path = writer.log_path(self.root)
        self.draft('ev-1')
        before = read(path)
        line = eventlog.append(before, 'task.drafted', DRAFTED, 'ev-2', T0, task_id=TASK, recorder=REC).line

        def add_a_byte(_):
            with open(path, 'ab') as f:
                f.write(b'?')

        with mock.patch.object(writer.os, 'fsync', add_a_byte):
            with self.assertRaises(RuntimeError):
                self.draft('ev-2')
        self.assertEqual(read(path), before + line + b'?')

    def test_a_lease_holding_submission_is_appended(self):
        self.store()
        self.session()
        lease = self.grant().value
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-s', T0, REC, task_id=TASK,
                                fencing_token=lease['fencing_token'])
        self.assertEqual((r.result, r.refusal), ('appended', None))


class R3Refusals(Case):

    def submit(self, event_id='ev-s', token=None, task=TASK):
        return writer.append_event(self.root, 'task.submitted', SUBMITTED, event_id, T0, REC, task_id=task,
                                   fencing_token={'epoch': 'epoch-1', 'counter': 9} if token is None else token)

    def test_a_fence_refusal_is_recorded_once(self):
        r = self.submit()
        self.assertEqual((r.result, r.reason), ('refused', 'fence'))
        self.assertEqual((r.refusal.result, r.refusal.seq), ('appended', 1))
        log = read(writer.log_path(self.root))
        lines = records.check_log(log).lines
        self.assertEqual(len(lines), 1)
        event = lines[0].event
        self.assertEqual((event['type'], event['task_id']), ('record.added', TASK))
        self.assertEqual(event['event_id'], writer._digest('refusal', 'ev-s'))
        self.assertEqual(event['payload']['record_id'], writer._digest('refusal-record', 'ev-s'))
        self.assertEqual(event['payload']['refers_to'], 'ev-s')
        self.assertEqual(event['payload']['recorder'], REC)
        again = self.submit()
        self.assertEqual((again.result, again.reason, again.refusal.result), ('refused', 'fence', 'duplicate'))
        self.assertEqual(read(writer.log_path(self.root)), log)

    def test_the_ids_are_the_digests_of_the_contract(self):
        import hashlib
        self.assertEqual(writer._digest('refusal', 'ev-s'), hashlib.sha256(b'refusal\nev-s').hexdigest())
        self.assertEqual(writer._digest('refusal-record', 'ev-s'), hashlib.sha256(b'refusal-record\nev-s').hexdigest())

    def test_no_record_for_no_task_id(self):
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-s', T0, REC,
                                fencing_token={'epoch': 'e', 'counter': 1})
        self.assertEqual((r.result, r.reason, r.refusal), ('refused', 'fence', None))
        self.assertIn('fence: no refusal record, the event names no task_id', r.findings)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_a_held_lease_with_another_token_is_refused_and_recorded(self):
        self.store()
        self.session()
        lease = self.grant().value
        token = dict(lease['fencing_token'], counter=lease['fencing_token']['counter'] + 1)
        r = self.submit(token=token)
        self.assertEqual((r.reason, r.refusal.result), ('fence', 'appended'))


class R4Store(Case):

    def test_the_tables_and_the_given_epoch(self):
        self.assertEqual(self.store('epoch-1'), {'epoch': 'epoch-1', 'counter': 0})
        con = sqlite3.connect(writer.store_path(self.root))
        try:
            self.assertEqual(writer._tables(con), writer.TABLES)
            self.assertEqual(con.execute('SELECT epoch, counter FROM store').fetchall(), [('epoch-1', 0)])
        finally:
            con.close()

    def test_the_tables_are_the_specified_ones(self):
        self.assertEqual(writer.TABLES, {
            'store': ('epoch', 'counter'),
            'leases': ('task_id', 'holder', 'session_id', 'fencing_epoch', 'fencing_counter', 'granted_at',
                       'expires_at'),
            'sessions': ('session_id', 'holder', 'started_at', 'ended_at'),
            'reads': ('session_id', 'task_id', 'seq', 'path'),
            'submissions': ('task_id', 'fencing_epoch', 'fencing_counter', 'commit_id', 'recorded_at'),
            'log_watermark': ('length', 'sha256')})

    def test_a_random_epoch(self):
        epoch = writer.open_store(self.root)['epoch']
        self.assertEqual(len(epoch), 32)
        int(epoch, 16)

    def test_an_existing_store_is_opened_unchanged(self):
        self.store()
        self.session()
        self.grant()
        before = read(writer.store_path(self.root))
        self.assertEqual(writer.open_store(self.root), {'epoch': 'epoch-1', 'counter': 1})
        self.assertEqual(writer.open_store(self.root, 'epoch-1')['counter'], 1)
        self.assertEqual(read(writer.store_path(self.root)), before)

    def test_a_differing_epoch_is_refused(self):
        self.store()
        with self.assertRaises(ValueError):
            writer.open_store(self.root, 'epoch-2')
        with self.assertRaises(ValueError):
            writer.open_store(self.root, '')

    def test_a_store_that_is_not_ours_is_refused(self):
        self.store()
        con = sqlite3.connect(writer.store_path(self.root))
        try:
            con.execute('DROP TABLE sessions')
            con.commit()
        finally:
            con.close()
        with self.assertRaises(ValueError):
            writer.open_store(self.root)
        with self.assertRaises(ValueError):
            writer.held_leases(self.root)

    def test_a_new_store_gives_tokens_unequal_to_a_lost_one(self):
        self.store(None)
        self.session()
        first = self.grant().value['fencing_token']
        with tempfile.TemporaryDirectory() as other:
            writer.open_store(other)
            writer.start_session(other, 's-1', 'agent-1', T0)
            second = writer.grant_lease(other, TASK, 'READY', 'agent-1', 's-1', T0, T0 + H1).value['fencing_token']
        self.assertEqual((first['counter'], second['counter']), (1, 1))
        self.assertNotEqual(first, second)


class R5Grants(Case):

    def setUp(self):
        super().setUp()
        self.store()
        self.session()

    def test_a_grant_in_ready_and_in_rework(self):
        r = self.grant()
        self.assertEqual(r.result, 'done')
        self.assertEqual(r.value, {'task_id': TASK, 'fencing_token': {'epoch': 'epoch-1', 'counter': 1},
                                   'expires_at': T0 + H1})
        self.assertEqual(set(r.value), eventlog.LEASE_KEYS)
        self.assertEqual(self.grant(task='TASK-017', state='REWORK').value['fencing_token']['counter'], 2)

    def test_each_refusal_reason_changes_nothing(self):
        self.grant()
        before = read(writer.store_path(self.root))
        cases = [(dict(task='TASK-017', state='IN_PROGRESS'), 'state'),
                 (dict(), 'held'),
                 (dict(task='TASK-017', until=T0), 'expiry'),
                 (dict(task='TASK-017', sid='s-9'), 'session'),
                 (dict(task='TASK-017', holder='agent-2'), 'session')]
        for kw, reason in cases:
            r = self.grant(**kw)
            self.assertEqual((r.result, r.reason), ('refused', reason), kw)
            self.assertTrue(r.findings)
        self.assertEqual(read(writer.store_path(self.root)), before)
        writer.end_session(self.root, 's-1', T0)
        self.assertEqual(self.grant(task='TASK-017').reason, 'session')
        self.assertEqual(writer.open_store(self.root)['counter'], 1)

    def test_the_counter_only_increases(self):
        counters = []
        for i in range(5):
            lease = self.grant().value
            counters.append(lease['fencing_token']['counter'])
            writer.release_lease(self.root, TASK)
        self.assertEqual(counters, [1, 2, 3, 4, 5])

    def test_bad_arguments_raise(self):
        with self.assertRaises(ValueError):
            self.grant(task='task-1')
        with self.assertRaises(ValueError):
            writer.grant_lease(self.root, TASK, 'READY', 'agent-1', 's-1', T0.replace(tzinfo=None), T0 + H1)
        with self.assertRaises(ValueError):
            writer.grant_lease(self.root, TASK, 'READY', 'agent-1', 's-1', T0, T0 + H1 + datetime.timedelta(
                microseconds=5))
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(ValueError):
                writer.grant_lease(empty, TASK, 'READY', 'agent-1', 's-1', T0, T0 + H1)
            self.assertEqual(files_under(empty), [])


class R6ReleaseExpiryLookup(Case):

    def setUp(self):
        super().setUp()
        self.store()
        self.session()

    def test_release(self):
        lease = self.grant().value
        self.assertEqual(writer.release_lease(self.root, TASK), lease)
        self.assertIsNone(writer.release_lease(self.root, TASK))
        self.assertIsNone(writer.held_lease(self.root, TASK))

    def test_expiry_at_and_before_now(self):
        a = self.grant(task='TASK-001', until=T0 + datetime.timedelta(minutes=10)).value
        b = self.grant(task='TASK-002', until=T0 + datetime.timedelta(minutes=5)).value
        c = self.grant(task='TASK-003', until=T0 + datetime.timedelta(minutes=20)).value
        self.assertEqual(writer.expire_leases(self.root, T0 + datetime.timedelta(minutes=4)), [])
        self.assertEqual(writer.expire_leases(self.root, T0 + datetime.timedelta(minutes=10)), [b, a])
        self.assertEqual(writer.held_leases(self.root), [c])

    def test_lookups_in_lease_keys_form(self):
        a = self.grant(task='TASK-001').value
        b = self.grant(task='TASK-002').value
        self.assertEqual(writer.held_lease(self.root, 'TASK-002'), b)
        self.assertEqual(writer.held_leases(self.root), [a, b])
        for lease in writer.held_leases(self.root):
            self.assertEqual(set(lease), eventlog.LEASE_KEYS)
            self.assertEqual(lease['expires_at'].tzinfo, UTC)

    def test_an_expired_lease_that_is_not_removed_still_counts_as_held(self):
        lease = self.grant().value
        later = T0 + 2 * H1
        r = self.grant(at=later, until=later + H1)
        self.assertEqual((r.result, r.reason), ('refused', 'held'))
        self.assertEqual(writer.held_lease(self.root, TASK), lease)
        self.assertEqual(writer.expire_leases(self.root, later), [lease])
        self.assertEqual(self.grant(at=later, until=later + H1).result, 'done')

    def test_a_missing_store_is_not_created(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertIsNone(writer.held_lease(empty, TASK))
            self.assertEqual(writer.held_leases(empty), [])
            self.assertEqual(writer.expire_leases(empty, T0), [])
            self.assertIsNone(writer.release_lease(empty, TASK))
            self.assertEqual(files_under(empty), [])


class R7Sessions(Case):

    def setUp(self):
        super().setUp()
        self.store()

    def test_start_and_end_need_a_store(self):
        with tempfile.TemporaryDirectory() as empty:
            with self.assertRaises(ValueError):
                writer.start_session(empty, 's-1', 'agent-1', T0)
            with self.assertRaises(ValueError):
                writer.end_session(empty, 's-1', T0)
            self.assertEqual(files_under(empty), [])

    def test_start_once(self):
        self.session()
        r = writer.start_session(self.root, 's-1', 'agent-1', T0)
        self.assertEqual((r.result, r.reason), ('refused', 'started'))

    def test_end_once_releases_the_sessions_leases(self):
        self.session()
        self.session('s-2', 'agent-2')
        a = self.grant(task='TASK-001').value
        b = self.grant(task='TASK-002', holder='agent-2', sid='s-2').value
        r = writer.end_session(self.root, 's-1', T0 + H1)
        self.assertEqual((r.result, r.value), ('done', [a]))
        self.assertEqual(writer.held_leases(self.root), [b])
        again = writer.end_session(self.root, 's-1', T0 + H1)
        self.assertEqual((again.result, again.reason), ('refused', 'ended'))
        unknown = writer.end_session(self.root, 's-9', T0)
        self.assertEqual((unknown.result, unknown.reason), ('refused', 'session'))


def opens_and_strings(path):
    """The calls of open, the strings naming the project-state directory and the imports of one source file."""
    tree = ast.parse(read(path).decode('utf-8'))
    opens, strings, imports = [], [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'open':
            opens.append(node.lineno)
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in ('open', 'connect'):
            opens.append(node.lineno)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and '.aieos' in node.value:
            strings.append(node.lineno)
        elif isinstance(node, ast.Import):
            imports.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            imports.add(node.module if not node.level else '.')
    return opens, strings, imports


# TASK-183 AC3: the forms that change a file or start a process, as the CI's deterministic_rule step lists its os
# names and attribute calls, and the modules that step does not all refuse.
WRITE_MODULES = frozenset({'shutil', 'tempfile', 'zipfile', 'tarfile', 'logging', 'gzip', 'bz2', 'lzma', 'mmap',
                           'sqlite3', 'io', 'csv', 'pickle', 'marshal', 'shelve', 'dbm'})
WRITE_OS = frozenset({'system', 'popen', 'fork', 'forkpty', 'kill', 'remove', 'unlink', 'rename', 'renames', 'replace',
                      'mkdir', 'makedirs', 'rmdir', 'removedirs', 'chmod', 'chown', 'write', 'open', 'fdopen',
                      'truncate', 'link', 'symlink'})
WRITE_ATTRS = frozenset({'write_text', 'write_bytes', 'touch', 'mkdir', 'unlink', 'rmdir', 'rename', 'symlink_to',
                         'hardlink_to', 'open', 'fdopen', 'chmod', 'lchmod'})


def changes_by_os(name):
    return name == '*' or name in WRITE_OS or name.startswith(('spawn', 'exec', 'posix_spawn'))


def file_changing_uses(path):
    """The listed forms one source file holds: module imports, os names (through os or an alias of it, or imported
    from os), attribute uses, and a .replace call in the form of Path.replace."""
    tree = ast.parse(read(path).decode('utf-8'))
    os_names = {'os'} | {a.asname for n in ast.walk(tree) if isinstance(n, ast.Import)
                         for a in n.names if a.name == 'os' and a.asname}
    found = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            found.update('import ' + a.name.split('.')[0] for a in n.names if a.name.split('.')[0] in WRITE_MODULES)
        elif isinstance(n, ast.ImportFrom) and not n.level:
            top = (n.module or '').split('.')[0]
            if top in WRITE_MODULES:
                found.add('import ' + top)
            if n.module == 'os':
                found.update('os.' + a.name for a in n.names if changes_by_os(a.name))
        elif (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'replace'
              and ((len(n.args) == 1 and not isinstance(n.args[0], ast.Starred) and not n.keywords)
                   or (not n.args and [k.arg for k in n.keywords] == ['target']))):
            found.add('.replace')
        elif isinstance(n, ast.Attribute):
            if isinstance(n.value, ast.Name) and n.value.id in os_names:
                if changes_by_os(n.attr):
                    found.add('os.' + n.attr)
            elif n.attr in WRITE_ATTRS:
                found.add('.' + n.attr)
    return found


class R8SingleWriter(unittest.TestCase):

    def test_only_the_writer_opens_files_or_names_the_directory(self):
        """TASK-076 AC7: only writer.py opens files; besides it, exactly claude_code_shell_allow.py may hold strings
        naming the project-state directory (the policy file it reads from Git objects), its opens still refused."""
        names = sorted(n for n in os.listdir(SRC) if n.endswith('.py'))
        self.assertIn('writer.py', names)
        self.assertIn('claude_code_shell_allow.py', names)
        for name in names:
            opens, strings, _ = opens_and_strings(os.path.join(SRC, name))
            if name == 'writer.py':
                self.assertTrue(opens and strings)
            elif name == 'claude_code_shell_allow.py':
                self.assertEqual((name, opens), (name, []))
            else:
                self.assertEqual((name, opens, strings), (name, [], []))

    def test_the_writers_imports(self):
        """TASK-183 AC3: the name json, which writer.py does not import, is no longer allowed."""
        _, _, imports = opens_and_strings(os.path.join(SRC, 'writer.py'))
        allowed = {'datetime', 'hashlib', 'os', 're', 'secrets', 'sqlite3', 'aieos_bootstrap'}
        self.assertLessEqual(imports, allowed)
        self.assertIn('sqlite3', imports)

    def test_the_writers_imports_are_exactly_these(self):
        _, _, imports = opens_and_strings(os.path.join(SRC, 'writer.py'))
        self.assertEqual(imports, {'datetime', 'hashlib', 'os', 're', 'secrets', 'sqlite3', 'aieos_bootstrap'})

    def test_no_other_module_holds_a_file_changing_form(self):
        """TASK-183 AC3: writer.py holds exactly the module sqlite3 and the os name makedirs of the listed forms, and
        no other module of the core holds any."""
        for name in sorted(n for n in os.listdir(SRC) if n.endswith('.py')):
            want = {'import sqlite3', 'os.makedirs'} if name == 'writer.py' else set()
            with self.subTest(name=name):
                self.assertEqual(file_changing_uses(os.path.join(SRC, name)), want)

    def test_the_scan_finds_each_form(self):
        """TASK-183 AC3: each listed form is found in a made-up source, and the allowed forms are not."""
        forms = [('import %s\n' % m, {'import ' + m}) for m in sorted(WRITE_MODULES)]
        forms += [('from %s import x\n' % m, {'import ' + m}) for m in sorted(WRITE_MODULES)]
        forms += [('import os\nos.%s\n' % n, {'os.' + n}) for n in sorted(WRITE_OS)]
        forms += [('from os import %s\n' % n, {'os.' + n}) for n in sorted(WRITE_OS)]
        forms += [('import os as o\no.remove\n', {'os.remove'}), ('import os\nos.spawnl\n', {'os.spawnl'}),
                  ('import os\nos.execv\n', {'os.execv'}), ('from os import *\n', {'os.*'})]
        forms += [('p.%s\n' % a, {'.' + a}) for a in sorted(WRITE_ATTRS)]
        forms += [('p.replace(q)\n', {'.replace'}), ('p.replace(target=q)\n', {'.replace'})]
        forms += [('import os\nos.path.join("a", "b")\n"a".replace("a", "b")\np.replace(*q)\n', set())]
        with tempfile.TemporaryDirectory() as d:
            for i, (text, want) in enumerate(forms):
                path = os.path.join(d, 'm%d.py' % i)
                with open(path, 'ab') as f:
                    f.write(text.encode('utf-8'))
                with self.subTest(text=text):
                    self.assertEqual(file_changing_uses(path), want)

    def test_the_check_finds_an_open_elsewhere(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'other.py')
            with open(path, 'ab') as f:
                f.write(b"x = open('a', 'rb')\ny = '.aieos/x'\n")
            opens, strings, _ = opens_and_strings(path)
            self.assertEqual((opens, strings), ([1], [2]))

    def test_the_writer_reads_no_clock(self):
        tree = ast.parse(read(os.path.join(SRC, 'writer.py')).decode('utf-8'))
        calls = {n.func.attr for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)}
        imports = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        self.assertFalse(calls & {'now', 'utcnow', 'today', 'time', 'monotonic', 'perf_counter'})
        self.assertNotIn('time', imports)


class R9ReleaseByToken(Case):
    """TASK-028's rules R1 to R3 on the store: release_lease_token."""

    def setUp(self):
        super().setUp()
        self.store()
        self.session()

    def test_the_held_token_releases_the_lease(self):
        """TASK-028 AC1 and TASK-028 AC11: the held lease's own token removes it and returns it; the store then holds
        none."""
        lease = self.grant().value
        r = writer.release_lease_token(self.root, TASK, dict(lease['fencing_token']))
        self.assertEqual((r.result, r.reason, r.value), ('done', None, lease))
        self.assertIsNone(writer.held_lease(self.root, TASK))

    def test_another_token_changes_nothing(self):
        """TASK-028 AC1 and TASK-028 AC11: another epoch or another counter is refused with reason "token" and one
        finding, and the lease is still held."""
        lease = self.grant().value
        token = lease['fencing_token']
        for other in (dict(token, epoch='epoch-2'), dict(token, counter=token['counter'] + 1), dict(token, counter=0)):
            with self.subTest(other=other):
                r = writer.release_lease_token(self.root, TASK, other)
                self.assertEqual((r.result, r.reason, r.value, len(r.findings)), ('refused', 'token', None, 1))
                for part in (repr(token['epoch']), repr(token['counter']), repr(other['epoch']), repr(other['counter'])):
                    self.assertIn(part, r.findings[0])
                self.assertEqual(writer.held_lease(self.root, TASK), lease)

    def test_no_lease_or_no_store_changes_nothing(self):
        """TASK-028 AC1 and TASK-028 AC11: with no lease held, or no store under the root, the result is refused with
        reason "none", and no store is created."""
        r = writer.release_lease_token(self.root, TASK, {'epoch': 'epoch-1', 'counter': 1})
        self.assertEqual((r.result, r.reason, r.value, len(r.findings)), ('refused', 'none', None, 1))
        with tempfile.TemporaryDirectory() as empty:
            r = writer.release_lease_token(empty, TASK, {'epoch': 'epoch-1', 'counter': 1})
            self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', 'none', 1))
            self.assertEqual(files_under(empty), [])

    def test_a_malformed_token_raises_before_the_store_is_looked_at(self):
        """TASK-028 AC2 and TASK-028 AC11: with no store under the root, a malformed token still raises ValueError (it
        is checked before the store is looked for), and nothing is created."""
        with tempfile.TemporaryDirectory() as empty:
            for bad in (None, {'epoch': 'epoch-1', 'counter': True}, {'epoch': 1, 'counter': 1}):
                with self.subTest(bad=bad):
                    with self.assertRaises(ValueError):
                        writer.release_lease_token(empty, TASK, bad)
            self.assertEqual(files_under(empty), [])

    def test_a_malformed_token_raises_and_changes_nothing(self):
        """TASK-028 AC2 and TASK-028 AC11: a token out of the store's form raises ValueError, a bool counter and an
        integer epoch among them, and the store is unchanged."""
        lease = self.grant().value
        good = lease['fencing_token']
        for bad in (None, [], 'epoch-1:1', {'epoch': 'epoch-1'}, dict(good, extra=1), dict(good, epoch=1),
                    dict(good, epoch=''), dict(good, epoch=None), dict(good, counter=True), dict(good, counter=False),
                    dict(good, counter=1.0), dict(good, counter='1'), dict(good, counter=-1)):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    writer.release_lease_token(self.root, TASK, bad)
                self.assertEqual(writer.held_lease(self.root, TASK), lease)
        with self.assertRaises(ValueError):
            writer.release_lease_token(self.root, 'task-1', good)

    def test_the_removal_is_keyed_on_task_epoch_and_counter(self):
        """TASK-028 AC3 and TASK-028 AC11: the one DELETE of release_lease_token names the task, the epoch and the
        counter as parameters, in one transaction with the read."""
        source = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        body = source.split('def release_lease_token(', 1)[1].split('\ndef ', 1)[0]
        self.assertIn("'DELETE FROM leases WHERE task_id = ? AND fencing_epoch = ? AND fencing_counter = ?'", body)
        self.assertEqual(body.count('DELETE'), 1)
        self.assertEqual(body.count('_transaction('), 1)

    def test_a_lease_granted_since_is_not_released_by_the_old_token(self):
        """TASK-028 AC3 and TASK-028 AC11 (DEF-0053 F3): a lease expires, the task is granted again to another holder,
        and the first lease's token releases nothing; the old token's release_lease would have removed the new lease."""
        first = self.grant(until=T0 + datetime.timedelta(minutes=5)).value
        self.assertEqual(writer.expire_leases(self.root, T0 + datetime.timedelta(minutes=5)), [first])
        self.session(sid='s-2', holder='agent-2')
        second = self.grant(holder='agent-2', sid='s-2', at=T0 + datetime.timedelta(minutes=6)).value
        r = writer.release_lease_token(self.root, TASK, first['fencing_token'])
        self.assertEqual((r.result, r.reason), ('refused', 'token'))
        self.assertEqual(writer.held_lease(self.root, TASK), second)


class R10ReadLog(Case):
    """TASK-026's R11 on the writer: read_log."""

    def test_an_absent_log_is_empty_bytes_and_nothing_is_created(self):
        """TASK-026 AC11 and TASK-026 AC15: with no log under the root, read_log gives b"" and creates nothing."""
        self.assertEqual(writer.read_log(self.root), b'')
        self.assertEqual(files_under(self.root), [])

    def test_a_log_with_lines_is_its_bytes(self):
        """TASK-026 AC11 and TASK-026 AC15: with a log of two lines, read_log gives its bytes and changes nothing."""
        self.draft('ev-1')
        self.draft('ev-2')
        before = files_under(self.root)
        data = read(writer.log_path(self.root))
        self.assertEqual(data.count(b'\n'), 2)
        self.assertEqual(writer.read_log(self.root), data)
        self.assertEqual(files_under(self.root), before)
        self.assertEqual(read(writer.log_path(self.root)), data)

    def test_a_root_out_of_form_raises(self):
        """TASK-026 AC11 and TASK-026 AC15: the root is checked as the writer's other functions check it."""
        with self.assertRaises(TypeError):
            writer.read_log('')
        with self.assertRaises(ValueError):
            writer.read_log(os.path.join(self.root, 'missing'))


class R11SessionLease(Case):
    """TASK-066's rule R1 over real stores: session_lease's arguments, order and cases."""

    def lookup(self, sid='s-1', now=T0, root=None, timeout=5.0):
        return writer.session_lease(self.root if root is None else root, sid, now, timeout)

    def refused(self, r, reason):
        self.assertEqual((r.result, r.reason, r.value, len(r.findings)), ('refused', reason, None, 1), r)
        self.assertTrue(r.findings[0].startswith(reason + ': '), r.findings)

    def sql(self, *statements):
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            for s in statements:
                con.execute(s)
        finally:
            con.close()

    def test_the_tied_lease(self):
        """TASK-066 AC1, TASK-066 AC2 and TASK-066 AC9: one unexpired lease of a started session gives "done", reason
        "tied", value the lease as held_lease gives it; judge gives "tied" too."""
        from aieos_bootstrap import claude_code_store
        self.store()
        self.session()
        lease = self.grant().value
        r = self.lookup()
        self.assertEqual((r.result, r.reason, r.findings, r.value), ('done', 'tied', (), lease))
        self.assertEqual(r.value, writer.held_lease(self.root, TASK))
        self.assertEqual(set(r.value), eventlog.LEASE_KEYS)
        out = claude_code_store.judge('s-1', self.root, None, T0)
        self.assertEqual((out['outcome'], out['root'], out['lease']), ('tied', self.root, lease))

    def test_each_bad_argument(self):
        """TASK-066 AC1 and TASK-066 AC9: each bad session id, now and timeout gives "argument", checked before the
        root (here a missing one); a raising tzinfo and a lone surrogate among them; no exception escapes."""

        class Raising(datetime.tzinfo):
            def utcoffset(self, dt):
                raise RuntimeError('made-up')
        missing = os.path.join(self.root, 'absent')
        cases = [dict(sid=''), dict(sid=0), dict(sid=b's-1'), dict(sid=['s']), dict(sid='s-\ud800'),
                 dict(now=None), dict(now=T0.replace(tzinfo=None)), dict(now=T0.replace(microsecond=1)),
                 dict(now=T0.astimezone(datetime.timezone(H1))), dict(now=T0.date()),
                 dict(now=T0.replace(tzinfo=Raising())), dict(timeout=0), dict(timeout=-1), dict(timeout=61),
                 dict(timeout=float('inf')), dict(timeout=float('nan')), dict(timeout=True), dict(timeout='5'),
                 dict(timeout=None)]
        for kw in cases:
            with self.subTest(kw=kw):
                self.refused(self.lookup(root=missing, **kw), 'argument')
        self.assertEqual(self.lookup(root=missing, timeout=60).reason, 'root')
        self.assertEqual(self.lookup(root=missing, timeout=0.5).reason, 'root')

    def test_the_root(self):
        """TASK-066 AC1, TASK-066 AC2 and TASK-066 AC9: a missing root, a root that is a file and a relative root,
        with a session id set, give "root" through session_lease; through judge the missing and the file root give
        "root" and the relative root judge's own "argument"; nothing is created."""
        from aieos_bootstrap import claude_code_store
        self.draft()
        missing = os.path.join(self.root, 'absent')
        a_file = writer.log_path(self.root)
        for bad in (missing, a_file, 'relative-folder', os.curdir, '', None, 7):
            with self.subTest(bad=bad):
                self.refused(writer.session_lease(bad, 's-1', T0), 'root')
        for bad, reason in ((missing, 'root'), (a_file, 'root'), ('relative-folder', 'argument'),
                            (os.curdir, 'argument')):
            with self.subTest(bad=bad):
                out = claude_code_store.judge('s-1', bad, None, T0)
                self.assertEqual((out['outcome'], out['reason']), ('refuse', reason))
        self.assertEqual(files_under(self.root), ['.aieos/events.jsonl'])

    def test_no_store(self):
        """TASK-066 AC2 and TASK-066 AC9: no store under an existing root gives "no_store" and creates nothing."""
        self.refused(self.lookup(), 'no_store')
        self.refused(self.lookup(sid=None), 'no_store')
        self.assertEqual(files_under(self.root), [])

    def test_tables_of_another_form(self):
        """TASK-066 AC2 and TASK-066 AC9: a missing table, a fourth table and two store rows give "tables"."""
        self.store()
        self.session()
        self.grant()
        self.sql('CREATE TABLE extra (task_id TEXT)')
        self.refused(self.lookup(), 'tables')
        self.sql('DROP TABLE extra', "INSERT INTO store (epoch, counter) VALUES ('x', 0)")
        self.refused(self.lookup(), 'tables')
        self.sql("DELETE FROM store WHERE epoch = 'x'")
        self.assertEqual(self.lookup().reason, 'tied')
        self.sql('DROP TABLE sessions')
        self.refused(self.lookup(), 'tables')

    def test_no_session_id(self):
        """TASK-066 AC2 and TASK-066 AC9: with no session id, no lease row gives "done", reason "no_lease_row", value
        None; an unexpired or an expired lease row gives "lease_row_without_session"."""
        self.store()
        self.session()
        r = self.lookup(sid=None)
        self.assertEqual((r.result, r.reason, r.value, r.findings), ('done', 'no_lease_row', None, ()))
        self.grant(until=T0 + datetime.timedelta(minutes=5))
        self.refused(self.lookup(sid=None), 'lease_row_without_session')
        self.refused(self.lookup(sid=None, now=T0 + H1), 'lease_row_without_session')

    def test_a_session_id_with_no_lease_row(self):
        """TASK-066 AC2 and TASK-066 AC9: with a session id set, a store with no lease row refuses "no_lease_row"."""
        self.store()
        self.session()
        self.refused(self.lookup(), 'no_lease_row')

    def test_the_session_cases(self):
        """TASK-066 AC2 and TASK-066 AC9: no such session gives "session"; an ended session (two sessions, a lease
        granted to the second, the first ended) gives "ended", and so does ended_at ""."""
        self.store()
        self.session()
        self.session('s-2', 'agent-2')
        self.grant(holder='agent-2', sid='s-2')
        self.refused(self.lookup(sid='s-9'), 'session')
        writer.end_session(self.root, 's-1', T0)
        self.refused(self.lookup(sid='s-1'), 'ended')
        self.sql("UPDATE sessions SET ended_at = '' WHERE session_id = 's-2'")
        self.refused(self.lookup(sid='s-2'), 'ended')

    def test_the_count_of_unexpired_leases(self):
        """TASK-066 AC2 and TASK-066 AC9: zero and two unexpired leases of the session give "leases"; one unexpired
        and one expired give "tied"; a lease expiring exactly at now is expired (expires_at > now)."""
        self.store()
        self.session()
        a = self.grant(task='TASK-001', until=T0 + datetime.timedelta(minutes=5)).value
        self.assertEqual(self.lookup().value, a)
        self.refused(self.lookup(now=T0 + datetime.timedelta(minutes=5)), 'leases')
        b = self.grant(task='TASK-002', until=T0 + H1).value
        self.refused(self.lookup(), 'leases')
        r = self.lookup(now=T0 + datetime.timedelta(minutes=5))
        self.assertEqual((r.reason, r.value), ('tied', b))
        self.refused(self.lookup(now=T0 + H1), 'leases')

    def test_a_malformed_stored_time(self):
        """TASK-066 AC2 and TASK-066 AC9: a malformed time on the session's own lease row gives "unreadable"; one on
        another session's lease row is not parsed."""
        self.store()
        self.session()
        self.session('s-2', 'agent-2')
        lease = self.grant().value
        self.grant(task='TASK-002', holder='agent-2', sid='s-2')
        self.sql("UPDATE leases SET expires_at = 'soon' WHERE session_id = 's-2'")
        self.assertEqual(self.lookup().value, lease)
        self.refused(self.lookup(sid='s-2'), 'unreadable')

    def test_a_zero_byte_and_a_garbage_store(self):
        """TASK-066 AC2 and TASK-066 AC9: a 0-byte store file gives "tables" and a garbage file of at least 100 bytes
        "unreadable"; both are built by open_store with a failing statement, which leaves the folders and an empty
        store file after its rollback, and the garbage is written with open "ab"."""
        from unittest import mock
        with mock.patch.object(writer, '_SCHEMA', ('CREATE TABLE broken (',)):
            with self.assertRaises(sqlite3.Error):
                writer.open_store(self.root, 'epoch-1')
        path = writer.store_path(self.root)
        self.assertEqual(read(path), b'')
        self.refused(self.lookup(), 'tables')
        self.assertEqual(read(path), b'')
        with open(path, 'ab') as f:
            f.write(b'made-up bytes, not a store. ' * 5)
        self.assertGreaterEqual(len(read(path)), 100)
        self.refused(self.lookup(), 'unreadable')
        self.assertEqual(files_under(self.root), ['.aieos/local/state.sqlite'])


class R12StoreUri(unittest.TestCase):
    """TASK-066's rule R2 on _store_uri: fixed strings on every platform, its separators given by the test."""

    def test_fixed_strings(self):
        """TASK-066 AC3 and TASK-066 AC9: a POSIX path, a Windows-form path, a backslash in a POSIX name, a space, "#",
        "%", "?", a colon outside a drive and a non-ASCII name."""
        cases = [(('/home/u/p/.aieos/local/state.sqlite', '/', None), 'file:///home/u/p/.aieos/local/state.sqlite?mode=ro'),
                 (('C:\\Users\\u\\p\\state.sqlite', '\\', '/'), 'file:///C:/Users/u/p/state.sqlite?mode=ro'),
                 (('c:/u\\p', '\\', '/'), 'file:///c:/u/p?mode=ro'),
                 (('/a/b\\c', '/', None), 'file:///a/b%5Cc?mode=ro'),
                 (('/a b/c#d/e%f/g?h', '/', None), 'file:///a%20b/c%23d/e%25f/g%3Fh?mode=ro'),
                 (('/a:b/C:', '/', None), 'file:///a%3Ab/C%3A?mode=ro'),
                 (('/caf\u00e9/\u65e5', '/', None), 'file:///caf%C3%A9/%E6%97%A5?mode=ro'),
                 (('D:\\x y', '\\', '/'), 'file:///D:/x%20y?mode=ro')]
        for args, want in cases:
            with self.subTest(args=args):
                self.assertEqual(writer._store_uri(*args), want)

    def test_unc_and_surrogates_are_refused(self):
        """TASK-066 AC3 and TASK-066 AC9: a path starting with two separators (a UNC path) and a path not encodable as
        UTF-8 raise ValueError."""
        for args in (('\\\\server\\share\\x', '\\', '/'), ('//server/share/x', '\\', '/'), ('//x', '/', None),
                     ('/a/\udcff', '/', None)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    writer._store_uri(*args)


class R13PresenceAndLink(Case):
    """TASK-066's rule R3: the presence step and the link check through stand-ins for os.lstat, os.path.realpath and
    os.path.normcase, each patched on writer's os functions for one call and passing every other path to the real
    function. No link or folder is created."""

    def setUp(self):
        super().setUp()
        self.store()
        self.session()
        self.lease = self.grant().value
        self.path = writer.store_path(self.root)

    def lookup(self):
        return writer.session_lease(self.root, 's-1', T0)

    def with_lstat(self, effect):
        import types
        from unittest import mock
        real = writer.os.lstat

        def fake(p, *a, **k):
            if p == self.path:
                if isinstance(effect, BaseException):
                    raise effect
                return types.SimpleNamespace(st_mode=effect)
            return real(p, *a, **k)
        with mock.patch.object(writer.os, 'lstat', fake):
            return self.lookup()

    def with_realpath(self, mapping, normcase=None):
        from unittest import mock
        real = writer.os.path.realpath

        def fake(p, *a, **k):
            if p in mapping:
                if isinstance(mapping[p], BaseException):
                    raise mapping[p]
                return mapping[p]
            return real(p, *a, **k)
        with mock.patch.object(writer.os.path, 'realpath', fake):
            if normcase is None:
                return self.lookup()
            with mock.patch.object(writer.os.path, 'normcase', normcase):
                return self.lookup()

    def test_the_presence_step(self):
        """TASK-066 AC2 and TASK-066 AC9: FileNotFoundError and NotADirectoryError give "no_store"; another OSError
        and a ValueError "unreadable"; a directory, a link and another kind at the store path give "link"; a regular
        file goes on to "tied"."""
        for effect, reason in ((FileNotFoundError('x'), 'no_store'), (NotADirectoryError('x'), 'no_store'),
                               (PermissionError('x'), 'unreadable'), (OSError('x'), 'unreadable'),
                               (ValueError('x'), 'unreadable'), (0o040755, 'link'), (0o120777, 'link'),
                               (0o010644, 'link'), (0o140755, 'link')):
            with self.subTest(effect=effect):
                r = self.with_lstat(effect)
                self.assertEqual((r.result, r.reason), ('refused', reason))
        self.assertEqual(self.with_lstat(0o100600).value, self.lease)

    def test_a_path_resolving_elsewhere_is_a_link(self):
        """TASK-066 AC2 and TASK-066 AC9: the store file, the local folder or the project-state folder resolving
        elsewhere gives "link"."""
        rroot = os.path.realpath(self.root)
        for there in (os.path.join(rroot, '.aieos', 'local', 'other.sqlite'),
                      os.path.join(rroot, '.aieos', 'elsewhere', 'state.sqlite'),
                      os.path.join(rroot, 'elsewhere', 'local', 'state.sqlite'),
                      os.path.join(os.path.dirname(rroot), 'other-root', '.aieos', 'local', 'state.sqlite')):
            with self.subTest(there=there):
                r = self.with_realpath({self.path: there})
                self.assertEqual((r.result, r.reason), ('refused', 'link'))

    def test_case_and_separator_differences_are_not_links(self):
        """TASK-066 AC2 and TASK-066 AC9: with ntpath.normcase standing in for os.path.normcase, a root whose
        realpath differs only in case or in separators gives no "link"; nor does a short name whose realpath is the
        same expanded form on both sides."""
        import ntpath
        rroot = os.path.realpath(self.root)
        for other in (rroot.upper(), rroot.lower(), rroot.replace(os.sep, '/')):
            with self.subTest(other=other):
                r = self.with_realpath({self.root: other}, normcase=ntpath.normcase)
                self.assertEqual((r.reason, r.value), ('tied', self.lease))
        from unittest import mock
        short = os.path.join(self.root, '.')
        keyed = {writer.store_path(short): os.path.join(rroot, '.aieos', 'local', 'state.sqlite'), short: rroot}
        hits = dict.fromkeys(keyed, 0)
        real = writer.os.path.realpath

        def counting(p, *a, **k):
            if p in keyed:
                hits[p] += 1
                return keyed[p]
            return real(p, *a, **k)
        with mock.patch.object(writer.os.path, 'realpath', counting):
            r = writer.session_lease(short, 's-1', T0)
        for p in keyed:
            with self.subTest(keyed=p):
                self.assertGreaterEqual(hits[p], 1)
        self.assertNotEqual(r.reason, 'link')
        self.assertEqual((r.reason, r.value), ('tied', self.lease))
        self.assertEqual(writer.session_lease(short, 's-1', T0).reason, 'tied')

    def test_a_raising_check_or_uri(self):
        """TASK-066 AC1 and TASK-066 AC9: a raising realpath gives "link", a raising _store_uri "unreadable"; the
        finding names the type only."""
        from unittest import mock
        r = self.with_realpath({self.path: RuntimeError('made-up message')})
        self.assertEqual((r.reason, r.findings), ('link', ('link: RuntimeError',)))

        def boom(*a):
            raise ValueError('made-up message')
        with mock.patch.object(writer, '_store_uri', boom):
            r = self.lookup()
        self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: ValueError',)))


class R14WhatTheWriterSays(unittest.TestCase):
    """TASK-066's rules R5 and R6 on writer.py: the current text's calls and the docstrings' words."""

    def source(self):
        return read(os.path.join(SRC, 'writer.py')).decode('utf-8')

    def test_the_lookup_connects_read_only(self):
        """TASK-066 AC3 and TASK-066 AC6: the lookup's one connect passes the URI, uri=True, the timeout and
        isolation_level None, runs a deferred BEGIN, ends the transaction and closes in finally blocks; no PRAGMA; no
        one-argument replace."""
        text = self.source()
        part = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)[1]
        self.assertIn("sqlite3.connect(uri, uri=True, timeout=timeout, isolation_level=None)", part)
        self.assertIn("'?mode=ro'", part)
        self.assertIn("con.execute('BEGIN DEFERRED')", part)
        self.assertIn("con.execute('ROLLBACK')", part)
        self.assertIn('con.close()', part)
        self.assertEqual(part.count('finally:'), 2)
        self.assertNotIn('PRAGMA', part)
        self.assertNotIn('INSERT', part)
        self.assertNotIn('UPDATE', part)
        self.assertNotIn('DELETE', part)
        self.assertNotIn('makedirs', part)
        tree = ast.parse(part)
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'replace':
                self.assertEqual(len(n.args), 2)

    def test_the_docstrings_state_what_the_contract_names(self):
        """TASK-066 AC7: the module docstring names session_lease and TASK-066 and its limits the read-only and lock
        text; session_lease's docstring states the outcomes, read-only and the lock, the URI rule, the table form,
        the presence step and the link check with their limits, the arguments and the fail-open direction of now, and
        that nothing is placed or measured (whitespace collapsed)."""
        tree = ast.parse(self.source())
        mod = ' '.join(ast.get_docstring(tree).split())
        for words in ('``session_lease`` (task TASK-066', 'reads the store only', 'takes only a shared lock',
                      'refused without a record'):
            with self.subTest(words=words):
                self.assertIn(words, mod)
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'session_lease')
        doc = ' '.join(ast.get_docstring(fn).split())
        for words in ('bullets 3 to 6', '"tied"', 'enforce nothing', 'refuse without a record', 'empty-as-absent rule',
                      'expires_at > now', 'read-only mode', 'deferred BEGIN', 'shared lock', 'long commit',
                      'hot rollback journal', 'WAL state', 'link check\'s verified left-hand string', 'UNC path',
                      'not encodable as UTF-8', 'four-table form', 'K1', 'Specification 2 revision 7 section 3',
                      'os.lstat of the store path first', 'never exercised in CI, which runs on Linux',
                      'short (8.3) names', 'hard links and bind mounts', 'two steps', 'a later contract\'s',
                      'fail-open direction', 'process clock', 'No hook is placed', 'nothing measured', 'CC-3', 'C6'):
            with self.subTest(words=words):
                self.assertIn(words, doc)


class TASK183WhatTheWriterSays(unittest.TestCase):
    """TASK-183's sentences of writer.py's docstrings (whitespace collapsed)."""

    def doc(self, name=None):
        tree = ast.parse(read(os.path.join(SRC, 'writer.py')).decode('utf-8'))
        node = tree if name is None else next(
            n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == name)
        return ' '.join(ast.get_docstring(node).split())

    def test_no_link_check_on_the_log_or_the_folders(self):
        """TASK-183 AC2: append_event says that the log's path and the two folders get no link check either."""
        self.assertIn('No realpath or link check is made on the store path. Nor is one made on the log\'s path or '
                      'on the .aieos/ and .aieos/local/ folders, so a symbolic link there makes the log or the store '
                      'be read and written outside the root.', self.doc('append_event'))

    def test_the_result_the_grant_and_the_ignore_file(self):
        """TASK-183 AC5: the three corrected statements."""
        result = self.doc('WriteResult')
        self.assertIn('else None. For a ``fence`` refusal without a refusal record, the findings say why none exists',
                      result)
        self.assertNotIn('else None, and the findings say', result)
        self.assertIn('A lease past its expiry that no call has removed counts as held, so the task is refused.',
                      self.doc('grant_lease'))
        module = self.doc()
        self.assertIn('the repository\'s root .gitignore, set by TASK-113, ignores .aieos/local/, and this module '
                      'writes no ignore file.', module)
        self.assertNotIn('``.gitignore`` is not changed here', module)


# ---- task TASK-067: the reads table and the read-set accumulation ----

class ReadsCase(Case):
    """A store with session s-1 and one live lease of it on TASK-067, and helpers over a test connection."""

    def tied(self, task='TASK-067', until=None):
        self.store()
        self.session()
        return self.grant(task=task, until=until).value

    def sql(self, *statements):
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            out = None
            for s in statements:
                out = con.execute(s).fetchall()
            return out
        finally:
            con.close()

    def rows(self):
        return self.sql('SELECT session_id, task_id, seq, path FROM reads ORDER BY rowid')

    def dump(self):
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            out = {}
            for line in con.iterdump():
                if line.startswith(('CREATE TABLE ', 'INSERT INTO ')):
                    out.setdefault(line.split()[2].strip('"'), []).append(line)
            return out
        finally:
            con.close()

    def refused(self, r, reason):
        self.assertEqual((r.result, r.reason, r.value, len(r.findings)), ('refused', reason, None, 1), r)
        self.assertTrue(r.findings[0].startswith(reason + ': '), r.findings)

    def add(self, paths, sid='s-1', now=T0, timeout=5.0, root=None):
        return writer.add_reads(self.root if root is None else root, sid, paths, now, timeout)


class R15ReadsTable(ReadsCase):
    """TASK-067's rule R1: the four-table form and its constraints."""

    def test_the_four_table_form_is_created(self):
        """TASK-067 AC1 and TASK-067 AC9, as task TASK-290 widens them: open_store creates the five tables,
        sqlite_master holds exactly them and their automatic indexes and no sqlite_sequence, and reads is an ordinary
        rowid table."""
        self.store()
        names = self.sql("SELECT type, name FROM sqlite_master ORDER BY name")
        tables = sorted(n for t, n in names if t == 'table')
        self.assertEqual(tables, ['leases', 'log_watermark', 'reads', 'sessions', 'store', 'submissions'])
        self.assertEqual(sorted(t for t, n in names), ['index'] * (len(names) - 6) + ['table'] * 6)
        self.assertTrue(all(n.startswith('sqlite_autoindex_') for t, n in names if t == 'index'))
        self.assertNotIn('sqlite_sequence', [n for _, n in names])
        self.assertEqual(writer.TABLES['reads'], ('session_id', 'task_id', 'seq', 'path'))
        self.sql("INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', 0, 'a')")
        self.assertEqual(self.sql('SELECT rowid FROM reads'), [(1,)])
        self.assertEqual(writer.open_store(self.root, 'epoch-1')['epoch'], 'epoch-1')

    def test_the_constraints_hold(self):
        """TASK-067 AC1 and TASK-067 AC9: a duplicate (session, task, path), a duplicate (session, task, seq) and a
        NULL in each column raise sqlite3.IntegrityError through a test connection."""
        self.store()
        self.sql("INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', 0, 'a')")
        bad = ["INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', 1, 'a')",
               "INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', 0, 'b')",
               "INSERT INTO reads (session_id, task_id, seq, path) VALUES (NULL, 'TASK-1', 2, 'c')",
               "INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', NULL, 3, 'd')",
               "INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', NULL, 'e')",
               "INSERT INTO reads (session_id, task_id, seq, path) VALUES ('s', 'TASK-1', 4, NULL)"]
        for s in bad:
            with self.subTest(s=s):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.sql(s)

    def test_a_three_table_store_is_refused(self):
        """TASK-067 AC1 and TASK-067 AC9: on a store whose reads table a test connection dropped, open_store and every
        existing writer function raise, session_lease gives "tables", and add_reads, stored_reads and remove_reads
        give "tables"; _check_schema's message names reads."""
        self.tied()
        self.sql('DROP TABLE reads')
        with self.assertRaises(ValueError) as cm:
            writer.open_store(self.root)
        self.assertIn('reads', str(cm.exception))
        for call in (lambda: writer.start_session(self.root, 's-2', 'agent-2', T0),
                     lambda: writer.end_session(self.root, 's-1', T0),
                     lambda: writer.grant_lease(self.root, 'TASK-002', 'READY', 'agent-1', 's-1', T0, T0 + H1),
                     lambda: writer.release_lease(self.root, 'TASK-067'), lambda: writer.expire_leases(self.root, T0),
                     lambda: writer.held_lease(self.root, 'TASK-067'), lambda: writer.held_leases(self.root)):
            with self.subTest(call=call):
                with self.assertRaises(ValueError):
                    call()
        self.refused(writer.session_lease(self.root, 's-1', T0), 'tables')
        self.refused(self.add(['a']), 'tables')
        self.refused(writer.stored_reads(self.root, 's-1', 'TASK-067'), 'tables')
        self.refused(writer.remove_reads(self.root, 's-1', 'TASK-067'), 'tables')

    def test_a_reads_table_without_the_constraints_passes_the_check(self):
        """TASK-067 AC1 and TASK-067 AC9: a reads table whose columns match but whose constraints are missing passes
        _check_schema (a stated limit)."""
        self.tied()
        self.sql('DROP TABLE reads', 'CREATE TABLE reads (session_id, task_id, seq, path)')
        self.assertEqual(self.add(['a']).value, 1)


class R16AddReads(ReadsCase):
    """TASK-067's rule R2: add_reads' arguments, order, bounds, seq and cases over real stores."""

    def test_paths_are_added_once_in_first_seen_order(self):
        """TASK-067 AC2 and TASK-067 AC9: an added path, a path repeated in one call and a path stored before are
        each kept once; the seq values read through a test connection are 0, 1, 2 across calls; a tuple is accepted;
        numeric-looking and whitespace paths come back unchanged as text."""
        self.tied()
        self.assertEqual(self.add(['a', 'b', 'a']).value, 2)
        self.assertEqual(self.add(('b', '007', '1e3', ' ')).value, 3)
        self.assertEqual(self.rows(), [('s-1', 'TASK-067', 0, 'a'), ('s-1', 'TASK-067', 1, 'b'), ('s-1', 'TASK-067', 2, '007'),
                                       ('s-1', 'TASK-067', 3, '1e3'), ('s-1', 'TASK-067', 4, ' ')])
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['a', 'b', '007', '1e3', ' '])

    def test_the_next_seq_is_the_largest_plus_one(self):
        """TASK-067 AC2 and TASK-067 AC9: after a gap made by a test connection, the next seq is the largest stored
        plus one, not the count."""
        self.tied()
        self.add(['a', 'b', 'c'])
        self.sql("DELETE FROM reads WHERE path = 'b'")
        self.add(['d'])
        self.assertEqual([r[2:] for r in self.rows()], [(0, 'a'), (2, 'c'), (3, 'd')])

    def test_two_tasks_of_one_session_are_kept_apart(self):
        """TASK-067 AC2 and TASK-067 AC9: the task is the lease's; a lease released and another granted keeps the
        reads of each task apart."""
        self.tied()
        self.add(['a'])
        writer.release_lease(self.root, 'TASK-067')
        self.grant(task='TASK-068')
        self.add(['a', 'b'])
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['a'])
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-068').value, ['a', 'b'])

    def test_an_empty_list(self):
        """TASK-067 AC2 and TASK-067 AC9: an empty list gives "done" 0 with a live lease and is refused without one."""
        self.store()
        self.session()
        self.refused(self.add([]), 'no_lease_row')
        self.grant(task='TASK-067')
        self.assertEqual((self.add([]).result, self.add([]).value), ('done', 0))

    def test_each_bad_argument(self):
        """TASK-067 AC2 and TASK-067 AC9: each bad session id, paths, now and timeout gives "argument", before the root
        (a missing one); a str subclass session id and a list subclass are refused; a raising tzinfo too."""

        class S(str):
            pass

        class L(list):
            pass

        class Raising(datetime.tzinfo):
            def utcoffset(self, dt):
                raise RuntimeError('made-up')
        missing = os.path.join(self.root, 'absent')
        cases = [dict(sid=''), dict(sid=None), dict(sid=7), dict(sid=S('s-1')), dict(sid='s-\ud800'),
                 dict(paths='a'), dict(paths=None), dict(paths=L(['a'])), dict(paths={'a'}),
                 dict(now=T0.replace(tzinfo=None)), dict(now=T0.replace(microsecond=1)),
                 dict(now=T0.astimezone(datetime.timezone(H1))), dict(now=T0.date()),
                 dict(now=T0.replace(tzinfo=Raising())), dict(timeout=True), dict(timeout=0), dict(timeout=61),
                 dict(timeout=float('inf')), dict(timeout=float('nan')), dict(timeout='5'), dict(timeout=None)]
        for kw in cases:
            paths = kw.pop('paths', ['a'])
            with self.subTest(kw=kw, paths=paths):
                self.refused(self.add(paths, root=missing, **kw), 'argument')
        self.refused(self.add(['a'], root=missing), 'root')

    def test_each_bad_path(self):
        """TASK-067 AC2 and TASK-067 AC9: a path not exactly a str (a str subclass among them), empty, holding NUL,
        longer than 4096 characters or holding a lone surrogate gives "path", before any store read; 4096 passes."""

        class S(str):
            pass
        self.tied()
        for bad in (S('a'), 7, None, '', 'a\x00b', 'x' * 4097, 'a\ud800'):
            with self.subTest(bad=bad):
                self.refused(self.add(['ok', bad]), 'path')
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.add(['x' * 4096]).value, 1)

    def test_the_earlier_reason_wins(self):
        """TASK-067 AC2 and TASK-067 AC9: an argument and a path error give "argument"; an early bound and a path error
        "bound"; a path error on a store with no lease row "path"; a bad path on a missing root "path"."""
        self.store()
        self.refused(self.add(['']), 'path')
        self.refused(self.add([''], timeout=0), 'argument')
        self.refused(self.add(['a'] * 10000 + ['']), 'bound')
        self.refused(self.add([''], root=os.path.join(self.root, 'absent')), 'path')

    def test_the_bounds(self):
        """TASK-067 AC2 and TASK-067 AC9: 10000 paths in one call pass and 10001 are refused early; with 9999 stored
        one new and one duplicate pass and two new are refused; with exactly 10000 stored a duplicate and an empty list
        pass with 0 and a new path is refused; nothing changes on a refusal."""
        self.tied()
        self.refused(self.add(['p%d' % i for i in range(10001)]), 'bound')
        self.assertEqual(self.rows(), [])
        self.assertEqual(self.add(['p%d' % i for i in range(10000)]).value, 10000)
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-067').value, 10000)
        self.assertEqual(self.add(['p%d' % i for i in range(9999)]).value, 9999)
        before = self.dump()
        self.refused(self.add(['n1', 'n2']), 'bound')
        self.assertEqual(self.dump(), before)
        self.assertEqual(self.add(['n1', 'p0']).value, 1)
        self.assertEqual(self.add(['n1', 'p0']).value, 0)
        self.assertEqual(self.add([]).value, 0)
        self.refused(self.add(['n2']), 'bound')

    def test_a_stored_count_above_the_bound(self):
        """TASK-067 AC2 and TASK-067 AC9: more than 10000 stored rows (written by a test connection) refuse "bound"
        before any path is read."""
        self.tied()
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN')
            con.executemany('INSERT INTO reads (session_id, task_id, seq, path) VALUES (?, ?, ?, ?)',
                            [('s-1', 'TASK-067', i, 'p%d' % i) for i in range(10001)])
            con.execute('COMMIT')
        finally:
            con.close()
        self.refused(self.add(['p0']), 'bound')

    def test_the_live_lease_reasons(self):
        """TASK-067 AC2 and TASK-067 AC9: no lease row, no such session, an ended session, zero and two live leases,
        and a malformed stored time give the helper's reasons; nothing is stored."""
        self.store()
        self.session()
        self.refused(self.add(['a']), 'no_lease_row')
        self.session('s-2', 'agent-2')
        self.grant(task='TASK-002', holder='agent-2', sid='s-2')
        self.refused(self.add(['a'], sid='s-9'), 'session')
        self.refused(self.add(['a']), 'leases')
        self.grant(task='TASK-003', until=T0 + datetime.timedelta(minutes=5))
        self.grant(task='TASK-004')
        self.refused(self.add(['a']), 'leases')
        self.assertEqual(self.add(['a']).findings, ('leases: not exactly one unexpired lease of the session (2)',))
        self.assertEqual(self.add(['a'], now=T0 + datetime.timedelta(minutes=5)).value, 1)
        writer.end_session(self.root, 's-2', T0)
        self.refused(self.add(['a'], sid='s-2'), 'ended')
        self.sql("UPDATE leases SET expires_at = 'soon' WHERE task_id = 'TASK-004'")
        r = self.add(['b'])
        self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: ValueError',)))

    def test_a_lease_whose_task_id_is_out_of_form(self):
        """TASK-067 AC2, TASK-067 AC4 and TASK-067 AC9: a lease row whose task_id fails the writer's form (a number, a
        blob) gives "unreadable" with the fixed finding, while session_lease gives "tied"."""
        self.tied()
        for value in (7, b'\x00', 'task-1'):
            with self.subTest(value=value):
                con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
                try:
                    con.execute('UPDATE leases SET task_id = ?', (value,))
                finally:
                    con.close()
                r = self.add(['a'])
                self.assertEqual((r.reason, r.findings),
                                 ('unreadable', ("unreadable: the lease's task id is not in the writer's form",)))
                self.assertEqual(writer.session_lease(self.root, 's-1', T0).reason, 'tied')
        self.assertEqual(self.rows(), [])

    def test_a_malformed_stored_seq(self):
        """TASK-067 AC2 and TASK-067 AC9: a stored seq that is not a number (a test connection, on a table without the
        constraints) gives "unreadable" and stores nothing."""
        self.tied()
        self.sql('DROP TABLE reads', 'CREATE TABLE reads (session_id, task_id, seq, path)',
                 "INSERT INTO reads VALUES ('s-1', 'TASK-067', 'x', 'a')")
        r = self.add(['b'])
        self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: TypeError',)))
        self.assertEqual(len(self.rows()), 1)

    def test_a_held_write_lock_and_the_timeout(self):
        """TASK-067 AC2 and TASK-067 AC9: while another connection holds BEGIN IMMEDIATE, add_reads with a timeout of
        about 0.2 gives "unreadable"; the timeout is passed to connect (a recording stand-in)."""
        from unittest import mock
        self.tied()
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN IMMEDIATE')
            self.refused(self.add(['a'], timeout=0.2), 'unreadable')
        finally:
            con.close()
        seen = []
        real = sqlite3.connect

        def recording(*a, **k):
            seen.append(k.get('timeout'))
            return real(*a, **k)
        with mock.patch.object(writer.sqlite3, 'connect', recording):
            self.assertEqual(self.add(['a'], timeout=7).value, 1)
        self.assertEqual(seen, [7])

    def test_a_garbage_and_a_zero_byte_store(self):
        """TASK-067 AC2 and TASK-067 AC9: a 0-byte store file gives "tables" and a garbage file "unreadable", for
        add_reads, stored_reads and remove_reads."""
        from unittest import mock
        with mock.patch.object(writer, '_SCHEMA', ('CREATE TABLE broken (',)):
            with self.assertRaises(sqlite3.Error):
                writer.open_store(self.root, 'epoch-1')
        calls = (lambda: self.add(['a']), lambda: writer.stored_reads(self.root, 's-1', 'TASK-067'),
                 lambda: writer.remove_reads(self.root, 's-1', 'TASK-067'))
        for call in calls:
            self.refused(call(), 'tables')
        with open(writer.store_path(self.root), 'ab') as f:
            f.write(b'made-up bytes, not a store. ' * 5)
        for call in calls:
            self.refused(call(), 'unreadable')


class R17StoredAndRemoved(ReadsCase):
    """TASK-067's rule R3: stored_reads and remove_reads, and the presence step of the four functions."""

    def test_order_count_and_scope(self):
        """TASK-067 AC3 and TASK-067 AC9: stored_reads gives the paths in seq order (empty when none) and changes no
        byte; remove_reads removes only that session's and task's rows and gives the DELETE's count."""
        self.tied()
        self.add(['b', 'a'])
        self.sql("INSERT INTO reads VALUES ('s-2', 'TASK-067', 0, 'x')", "INSERT INTO reads VALUES ('s-1', 'TASK-1', 0, 'y')")
        before = read(writer.store_path(self.root))
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['b', 'a'])
        self.assertEqual(writer.stored_reads(self.root, 's-9', 'TASK-067').value, [])
        self.assertEqual(read(writer.store_path(self.root)), before)
        r = writer.remove_reads(self.root, 's-1', 'TASK-067')
        self.assertEqual((r.result, r.value), ('done', 2))
        self.assertEqual(sorted(x[:2] for x in self.rows()), [('s-1', 'TASK-1'), ('s-2', 'TASK-067')])
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-067').value, 0)

    def test_a_seq_tie_is_ordered_by_rowid(self):
        """TASK-067 AC3 and TASK-067 AC9: on a reads table without the constraints, two rows with one seq come back in
        rowid order."""
        self.tied()
        self.sql('DROP TABLE reads', 'CREATE TABLE reads (session_id, task_id, seq, path)',
                 "INSERT INTO reads VALUES ('s-1', 'TASK-067', 1, 'b')", "INSERT INTO reads VALUES ('s-1', 'TASK-067', 1, 'a')",
                 "INSERT INTO reads VALUES ('s-1', 'TASK-067', 0, 'c')")
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['c', 'b', 'a'])

    def test_a_stored_path_that_is_not_text(self):
        """TASK-067 AC3 and TASK-067 AC9: a stored path that is not a str gives "unreadable" with the fixed finding."""
        self.tied()
        self.sql('DROP TABLE reads', 'CREATE TABLE reads (session_id, task_id, seq, path)',
                 "INSERT INTO reads VALUES ('s-1', 'TASK-067', 0, 7)")
        r = writer.stored_reads(self.root, 's-1', 'TASK-067')
        self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: a stored path is not text',)))

    def test_no_lease_is_checked(self):
        """TASK-067 AC3 and TASK-067 AC9 (D-1395 M2): both work for a session with no lease, an expired lease, an ended
        session and an unknown session id."""
        self.tied(until=T0 + datetime.timedelta(minutes=5))
        self.add(['a'])
        self.sql("INSERT INTO reads VALUES ('s-9', 'TASK-067', 0, 'z')")
        writer.expire_leases(self.root, T0 + H1)
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['a'])
        writer.end_session(self.root, 's-1', T0 + H1)
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['a'])
        self.assertEqual(writer.stored_reads(self.root, 's-9', 'TASK-067').value, ['z'])
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-067').value, 1)
        self.assertEqual(writer.remove_reads(self.root, 's-9', 'TASK-067').value, 1)

    def test_each_bad_argument_and_root(self):
        """TASK-067 AC3 and TASK-067 AC9: bad session ids, task ids and timeouts give "argument", a bad root "root"."""

        class S(str):
            pass
        self.tied()
        missing = os.path.join(self.root, 'absent')
        for fn in (writer.stored_reads, writer.remove_reads):
            for sid, task, timeout in (('', 'TASK-067', 5), (S('s-1'), 'TASK-067', 5), ('s-1', 'task-1', 5), ('s-1', S('TASK-067'), 5),
                                       ('s-1', None, 5), ('s-1', 'TASK-067', 0), ('s-1', 'TASK-067', True)):
                with self.subTest(fn=fn, sid=sid, task=task, timeout=timeout):
                    self.refused(fn(missing, sid, task, timeout), 'argument')
            for bad in (missing, 'relative', '', None, writer.store_path(self.root)):
                with self.subTest(fn=fn, bad=bad):
                    self.refused(fn(bad, 's-1', 'TASK-067'), 'root')

    def test_the_read_helper_fails_closed(self):
        """TASK-067 AC3 and TASK-067 AC9: stored_reads gives "unreadable" when ROLLBACK or close fails (a connect
        stand-in), and a failed BEGIN DEFERRED skips ROLLBACK; the timeout is passed to connect (a recording
        stand-in)."""
        from unittest import mock
        self.tied()
        real = sqlite3.connect

        class Wrap:
            def __init__(self, con, fail):
                self.con, self.fail, self.ran = con, fail, []

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                self.ran.append(s)
                if s == self.fail:
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
                if self.fail == 'close':
                    raise sqlite3.OperationalError('made-up')
        for fail in ('ROLLBACK', 'close', 'BEGIN DEFERRED'):
            made = []

            def connect(*a, **k):
                made.append(Wrap(real(*a, **k), fail))
                return made[-1]
            with self.subTest(fail=fail):
                with mock.patch.object(writer.sqlite3, 'connect', connect):
                    r = writer.stored_reads(self.root, 's-1', 'TASK-067')
                self.assertEqual((r.result, r.reason), ('refused', 'unreadable'))
                if fail == 'BEGIN DEFERRED':
                    self.assertNotIn('ROLLBACK', made[0].ran)
        seen = []

        def recording(*a, **k):
            seen.append(k.get('timeout'))
            return real(*a, **k)
        with mock.patch.object(writer.sqlite3, 'connect', recording):
            self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067', timeout=7).result, 'done')
        self.assertEqual(seen, [7])

    def test_the_presence_step_of_the_four_functions(self):
        """TASK-067 AC3 and TASK-067 AC9: through the stand-ins of R13's form, each of the four functions gives
        "no_store", "unreadable" (an lstat OSError, a ValueError) and "link" (a directory, a raising realpath, a
        realpath elsewhere), each with the same reason and finding as session_lease."""
        import types
        from unittest import mock
        self.tied()
        path = writer.store_path(self.root)
        rroot = os.path.realpath(self.root)
        calls = {'add_reads': lambda: self.add(['a']), 'stored_reads': lambda: writer.stored_reads(self.root, 's-1', 'TASK-067'),
                 'remove_reads': lambda: writer.remove_reads(self.root, 's-1', 'TASK-067'),
                 'migrate_store': lambda: writer.migrate_store(self.root),
                 'session_lease': lambda: writer.session_lease(self.root, 's-1', T0)}
        lstat, realpath = writer.os.lstat, writer.os.path.realpath

        def with_lstat(effect):
            def fake(p, *a, **k):
                if p == path:
                    if isinstance(effect, BaseException):
                        raise effect
                    return types.SimpleNamespace(st_mode=effect)
                return lstat(p, *a, **k)
            return mock.patch.object(writer.os, 'lstat', fake)

        def with_realpath(effect):
            def fake(p, *a, **k):
                if p == path:
                    if isinstance(effect, BaseException):
                        raise effect
                    return effect
                return realpath(p, *a, **k)
            return mock.patch.object(writer.os.path, 'realpath', fake)
        stands = [(with_lstat(FileNotFoundError('x')), 'no_store'), (with_lstat(PermissionError('x')), 'unreadable'),
                  (with_lstat(ValueError('x')), 'unreadable'), (with_lstat(0o040755), 'link'),
                  (with_realpath(RuntimeError('x')), 'link'),
                  (with_realpath(os.path.join(rroot, '.aieos', 'local', 'other.sqlite')), 'link')]
        for patcher, reason in stands:
            got = {}
            for name, call in calls.items():
                with patcher:
                    got[name] = call()
            with self.subTest(reason=reason):
                for name, r in got.items():
                    self.assertEqual((name, r.result, r.reason, r.findings),
                                     (name, 'refused', reason, got['session_lease'].findings))


class R18TheSharedRule(ReadsCase):
    """TASK-067's rule R4: the live-lease helper through both callers, and session_lease's exact findings."""

    def test_session_lease_findings_are_unchanged(self):
        """TASK-067 AC4 and TASK-067 AC9 (D-1395 M3): session_lease's exact finding for each refusal reason with fixed
        text, the strings copied by hand from the base text of writer.py, never imported."""
        self.store()
        self.session()
        self.assertEqual(writer.session_lease(self.root, 's-1', T0).findings,
                         ('no_lease_row: the store holds no lease row',))
        self.session('s-2', 'agent-2')
        self.grant(task='TASK-002', holder='agent-2', sid='s-2')
        self.assertEqual(writer.session_lease(self.root, None, T0).findings,
                         ('lease_row_without_session: the store holds a lease row',))
        self.assertEqual(writer.session_lease(self.root, 's-9', T0).findings, ('session: no session with this id',))
        self.assertEqual(writer.session_lease(self.root, 's-1', T0).findings,
                         ('leases: not exactly one unexpired lease of the session (0)',))
        writer.end_session(self.root, 's-1', T0)
        self.assertEqual(writer.session_lease(self.root, 's-1', T0).findings, ('ended: the session is ended',))
        self.sql("UPDATE leases SET expires_at = 'soon'")
        self.assertEqual(writer.session_lease(self.root, 's-2', T0).findings, ('unreadable: ValueError',))

    def test_both_callers_agree(self):
        """TASK-067 AC4 and TASK-067 AC9: over the helper's cases, in order, session_lease and add_reads give the same
        reason and finding, an unknown session on a store with no lease row among them; "tied" exactly when add_reads
        accepts."""
        self.store()
        self.session()
        self.session('s-2', 'agent-2')

        def both(sid, now=T0):
            a = writer.session_lease(self.root, sid, now)
            b = self.add(['p'], sid=sid, now=now)
            return a, b
        a, b = both('s-9')
        self.assertEqual((a.reason, a.findings), (b.reason, b.findings))
        self.assertEqual(a.reason, 'no_lease_row')
        self.grant(task='TASK-002', holder='agent-2', sid='s-2', until=T0 + datetime.timedelta(minutes=5))
        for sid, now in (('s-9', T0), ('s-1', T0), ('s-2', T0 + datetime.timedelta(minutes=5))):
            a, b = both(sid, now)
            with self.subTest(sid=sid, now=now):
                self.assertEqual((a.reason, a.findings), (b.reason, b.findings))
        a, b = both('s-2')
        self.assertEqual((a.reason, b.result), ('tied', 'done'))
        self.grant(task='TASK-003')
        writer.end_session(self.root, 's-2', T0)
        a, b = both('s-2')
        self.assertEqual((a.reason, a.findings), (b.reason, b.findings))
        self.assertEqual(a.reason, 'ended')


class R19MigrateAndTheWriteHelper(ReadsCase):
    """TASK-067's rule R5: migrate_store's table of outcomes, the write helper's ending, the "?mode=rw" reading and
    the catch-all."""

    def three_tables(self, rows=1):
        self.tied()
        self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark')
        if rows != 1:
            self.sql("INSERT INTO store (epoch, counter) VALUES ('x', 0)")

    def test_migrated_and_current(self):
        """TASK-067 AC5 and TASK-067 AC9: a three-table store is "migrated", the other rows unchanged by a dump, and
        then every writer function reads it as a four-table store; a four-table store is "current", bytes unchanged."""
        self.three_tables()
        self.add(['ignored'])
        before = self.dump()
        r = writer.migrate_store(self.root)
        self.assertEqual((r.result, r.value), ('done', 'migrated'))
        after = self.dump()
        self.assertEqual([x for x in after.pop('reads') if x.startswith('INSERT INTO ')], [])
        self.assertEqual([x for x in after.pop('submissions') if x.startswith('INSERT INTO ')], [])
        self.assertEqual([x for x in after.pop('log_watermark') if x.startswith('INSERT INTO ')], [])
        self.assertEqual(after, before)
        self.assertEqual(writer.held_lease(self.root, 'TASK-067')['task_id'], 'TASK-067')
        self.assertEqual(self.add(['a']).value, 1)
        self.assertEqual(writer.session_lease(self.root, 's-1', T0).reason, 'tied')
        data = read(writer.store_path(self.root))
        self.assertEqual(writer.migrate_store(self.root).value, 'current')
        self.assertEqual(read(writer.store_path(self.root)), data)

    def test_other_forms_give_tables(self):
        """TASK-067 AC5 and TASK-067 AC9: a leftover reads table of other columns, an extra table, a missing table and
        two store rows give "tables", the store unchanged; a pre-task form with two store rows runs the CREATE and is
        refused at the second check, rolled back."""
        for setup in (lambda: self.sql('DROP TABLE reads', 'CREATE TABLE reads (x)'),
                      lambda: self.sql('CREATE TABLE extra (x)'), lambda: self.sql('DROP TABLE reads', 'DROP TABLE sessions'),
                      lambda: self.sql("INSERT INTO store (epoch, counter) VALUES ('x', 0)"),
                      lambda: self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark',
                                       "INSERT INTO store (epoch, counter) VALUES ('x', 0)")):
            with self.subTest(setup=setup):
                self.tearDown()
                self.setUp()
                self.tied()
                setup()
                before = self.dump()
                self.refused(writer.migrate_store(self.root), 'tables')
                self.assertEqual(self.dump(), before)

    def test_arguments_root_store_link_and_lock(self):
        """TASK-067 AC5 and TASK-067 AC9: its "argument", "root", "no_store" (nothing created), "link" and held-lock
        "unreadable" cases."""
        import types
        from unittest import mock
        for bad in (0, 61, True, 'x', None):
            self.refused(writer.migrate_store(self.root, bad), 'argument')
        self.refused(writer.migrate_store(os.path.join(self.root, 'absent')), 'root')
        self.refused(writer.migrate_store(self.root), 'no_store')
        self.assertEqual(files_under(self.root), [])
        self.three_tables()
        with mock.patch.object(writer.os, 'lstat', lambda p, *a, **k: types.SimpleNamespace(st_mode=0o040755)):
            self.refused(writer.migrate_store(self.root), 'link')
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN IMMEDIATE')
            self.refused(writer.migrate_store(self.root, 0.2), 'unreadable')
        finally:
            con.close()
        self.assertNotIn('reads', self.dump())

    def test_every_cell_of_the_table(self):
        """TASK-067 AC5 and TASK-067 AC9 (D-1395 M5): the probe's and the second check's ValueError and sqlite3.Error
        by a stand-in for _check_schema keyed on its call count, and the CREATE's sqlite3.Error and another exception
        by a connect stand-in whose execute raises for the CREATE TABLE reads text; the store unchanged after each
        refusal."""
        from unittest import mock
        real_check, real_connect = writer._check_schema, sqlite3.connect

        def keyed(effects):
            calls = []

            def check(con):
                calls.append(1)
                e = effects.get(len(calls))
                if e is not None:
                    raise e
                return real_check(con)
            return check
        cells = [({1: sqlite3.OperationalError('x')}, 'unreadable'), ({2: ValueError('x')}, 'tables'),
                 ({2: sqlite3.OperationalError('x')}, 'unreadable')]
        for effects, reason in cells:
            with self.subTest(effects=effects):
                self.tearDown()
                self.setUp()
                self.three_tables()
                before = self.dump()
                with mock.patch.object(writer, '_check_schema', keyed(effects)):
                    self.refused(writer.migrate_store(self.root), reason)
                self.assertEqual(self.dump(), before)

        class Wrap:
            def __init__(self, con, error):
                self.con, self.error = con, error

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                if s.startswith('CREATE TABLE reads'):
                    raise self.error
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
        for error, finding in ((sqlite3.OperationalError('x'), 'unreadable: OperationalError'),
                               (RuntimeError('x'), 'unreadable: RuntimeError')):
            with self.subTest(error=error):
                self.tearDown()
                self.setUp()
                self.three_tables()
                before = self.dump()
                with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real_connect(*a, **k), error)):
                    r = writer.migrate_store(self.root)
                self.assertEqual((r.reason, r.findings), ('unreadable', (finding,)))
                self.assertEqual(self.dump(), before)

    def test_the_write_helpers_ending(self):
        """TASK-067 AC9 (D-1393 K1): normal calls return "done" with their change; a refusal from the work leaves the
        store unchanged; a failing close after a successful COMMIT still gives "done"; a failing COMMIT and a work
        result that is not a StoreResult give "unreadable" with the store unchanged; a failing ROLLBACK after a refusal
        from the work gives "unreadable" from the write helper itself, no exception escaping it."""
        from unittest import mock
        self.tied()
        self.assertEqual(self.add(['a']).value, 1)
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-067').value, 1)
        real = sqlite3.connect

        class Wrap:
            def __init__(self, con, fail):
                self.con, self.fail = con, fail

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                if s == self.fail:
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
                if self.fail == 'close':
                    raise sqlite3.OperationalError('made-up')
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k), 'close')):
            self.assertEqual(self.add(['b']).value, 1)
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['b'])
        before = self.dump()
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k), 'COMMIT')):
            self.refused(self.add(['c']), 'unreadable')
        self.assertEqual(self.dump(), before)
        self.refused(self.add(['c'], sid='s-9'), 'session')
        self.assertEqual(self.dump(), before)
        real_store = writer._store_present(self.root)[1]
        r = writer._write_store(real_store, 5.0, lambda con: (con.execute(
            "INSERT INTO reads VALUES ('s-1', 'TASK-067', 9, 'z')"), None)[1])
        self.assertEqual(r.reason, 'unreadable')
        self.assertEqual(self.dump(), before)
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k), 'ROLLBACK')):
            r = writer._write_store(real_store, 5.0, lambda con: writer._refused('session', 'session: made-up'))
        self.assertEqual((r.result, r.reason, r.findings), ('refused', 'unreadable', ('unreadable: OperationalError',)))
        self.assertEqual(self.dump(), before)

    def test_the_rw_open_never_creates_a_store(self):
        """TASK-067 AC9 (D-1393 K7, C1 (d)): a stand-in for _store_present returns a missing file in an existing folder;
        a connect recorder shows the open was reached with a URI ending "?mode=rw"; the three write functions give
        "unreadable" and no file is created; the suffix change touches only the final suffix."""
        from unittest import mock
        self.tied()
        missing = os.path.join(self.root, 'made-up.sqlite')
        before = files_under(self.root)
        seen = []
        real = sqlite3.connect

        def recording(target, *a, **k):
            seen.append(target)
            return real(target, *a, **k)
        calls = (lambda: self.add(['a']), lambda: writer.remove_reads(self.root, 's-1', 'TASK-067'),
                 lambda: writer.migrate_store(self.root))
        for call in calls:
            with mock.patch.object(writer, '_store_present', lambda root: (None, missing)), \
                    mock.patch.object(writer.sqlite3, 'connect', recording):
                self.refused(call(), 'unreadable')
        self.assertEqual(len(seen), 3)
        self.assertTrue(all(u.endswith('made-up.sqlite?mode=rw') for u in seen), seen)
        self.assertEqual(files_under(self.root), before)
        seen.clear()
        odd = os.path.join(self.root, 'a?mode=ro')
        with mock.patch.object(writer, '_store_present', lambda root: (None, odd)), \
                mock.patch.object(writer.sqlite3, 'connect', recording):
            self.add(['a'])
        self.assertTrue(seen[0].endswith('a%3Fmode%3Dro?mode=rw'), seen)

    def test_the_catch_all(self):
        """TASK-067 AC9 (D-1395 M1, C1 (b); D-1397 C1): a UNC-form path and a path not encodable as UTF-8 from a
        _store_present stand-in reach _store_uri (a recorder) and give, for all four functions, "unreadable:
        ValueError" (the UNC path) and "unreadable: UnicodeEncodeError" (the path not encodable as UTF-8; a subclass
        of ValueError; D-1421 E1); a URI without the "?mode=ro" suffix gives "unreadable" for the three write functions; a stand-in
        for a named helper raising RuntimeError gives "unreadable: RuntimeError", the store unchanged."""
        from unittest import mock
        self.tied()
        before = self.dump()
        calls = {'add_reads': lambda: self.add(['a']), 'stored_reads': lambda: writer.stored_reads(self.root, 's-1', 'TASK-067'),
                 'remove_reads': lambda: writer.remove_reads(self.root, 's-1', 'TASK-067'),
                 'migrate_store': lambda: writer.migrate_store(self.root)}
        real_uri = writer._store_uri
        # The surrogate case raises UnicodeEncodeError, a subclass of ValueError, inside _store_uri; the finding names
        # the exception's own type, under the contract's type rule (D-1421 E1; AC9's text says "unreadable: ValueError").
        self.assertTrue(issubclass(UnicodeEncodeError, ValueError))
        for odd, kind in (('//server/share/state.sqlite', 'ValueError'),
                          (os.path.join(self.root, 'x\udcff'), 'UnicodeEncodeError')):
            for name, call in calls.items():
                reached = []

                def uri(*a):
                    reached.append(a)
                    return real_uri(*a)
                with self.subTest(odd=odd, name=name):
                    with mock.patch.object(writer, '_store_present', lambda root: (None, odd)), \
                            mock.patch.object(writer, '_store_uri', uri):
                        r = call()
                    self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: ' + kind,)))
                    self.assertEqual(len(reached), 1)
        for name in ('add_reads', 'remove_reads', 'migrate_store'):
            with self.subTest(name=name):
                with mock.patch.object(writer, '_store_uri', lambda *a: 'file:///x'):
                    self.refused(calls[name](), 'unreadable')

        def boom(*a, **k):
            raise RuntimeError('made-up')
        helpers = {'add_reads': ('_store_present', '_write_store'), 'remove_reads': ('_store_present', '_write_store'),
                   'migrate_store': ('_store_present', '_write_store'), 'stored_reads': ('_store_present', '_read_reads')}
        for name, names in helpers.items():
            for helper in names:
                with self.subTest(name=name, helper=helper):
                    with mock.patch.object(writer, helper, boom):
                        r = calls[name]()
                    self.assertEqual((r.reason, r.findings), ('unreadable', ('unreadable: RuntimeError',)))
                    self.assertEqual(self.dump(), before)

    def test_no_finding_holds_the_callers_text(self):
        """TASK-067 AC9 (D-1393 K3): for every refusal reason of the four functions, with a made-up hostile session
        id, task id, root and path, none of their text appears in the finding."""
        from unittest import mock
        hostile = 'zz-HOSTILE-zz'
        root = os.path.join(self.root, hostile)
        self.store()
        self.session(hostile)
        out = [self.add(['a'], sid=hostile), self.add([hostile + '\x00']), self.add(['a'], sid=hostile, root=root),
               writer.stored_reads(root, hostile, 'TASK-1'), writer.remove_reads(root, hostile, 'TASK-1'),
               writer.stored_reads(self.root, hostile, hostile), writer.migrate_store(root),
               self.add(['a'] * 10001, sid=hostile)]
        with mock.patch.object(writer, '_store_present', lambda r: (None, '//' + hostile)):
            out += [self.add(['a'], sid=hostile), writer.stored_reads(self.root, hostile, 'TASK-1')]
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))


class R20TheQueries(unittest.TestCase):
    """TASK-067's rule R6: every execute call of writer.py takes a constant query."""

    @staticmethod
    def bad_queries(source):
        """The line numbers of execute calls whose query is not a str constant (implicit concatenation included), a
        module-level name bound to a str constant, or a name bound by a for loop over _SCHEMA."""
        tree = ast.parse(source)
        consts = {t.id for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant)
                  and isinstance(n.value.value, str) for t in n.targets if isinstance(t, ast.Name)}
        loops = {n.target.id for n in ast.walk(tree) if isinstance(n, ast.For) and isinstance(n.target, ast.Name)
                 and isinstance(n.iter, ast.Name) and n.iter.id == '_SCHEMA'}
        bad = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ('execute', 'executemany'):
                q = n.args[0] if n.args else None
                ok = (isinstance(q, ast.Constant) and isinstance(q.value, str)) or (
                    isinstance(q, ast.Name) and (q.id in consts or q.id in loops))
                if not ok:
                    bad.append(n.lineno)
        return bad

    def test_every_query_is_a_constant(self):
        """TASK-067 AC6 and TASK-067 AC9: no execute call of writer.py builds its query; the check finds each of an
        f-string, "%", "+", a call and a subscript in a hostile sample."""
        self.assertEqual(self.bad_queries(read(os.path.join(SRC, 'writer.py')).decode('utf-8')), [])
        sample = ("Q = 'SELECT 1'\nN = 1\ncon.execute(Q)\ncon.execute('SELECT ' 'x')\ncon.execute(f'SELECT {x}')\n"
                  "con.execute('SELECT %s' % x)\ncon.execute('SELECT ' + x)\ncon.execute(q())\ncon.execute(A[0])\n"
                  "con.execute(N)\n")
        self.assertEqual(self.bad_queries(sample), [5, 6, 7, 8, 9, 10])

    def test_the_lookup_test_still_passes_with_the_new_code_above_the_marker(self):
        """TASK-067 AC9: every new definition stands above the marker of TASK-066's lookup, whose text keeps no
        INSERT, UPDATE, DELETE or PRAGMA and two "finally:"."""
        text = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        head, part = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)
        for name in ('def add_reads(', 'def stored_reads(', 'def remove_reads(', 'def migrate_store(',
                     'def _live_lease(', 'def _store_present(', 'def _write_store(', 'def _read_reads('):
            with self.subTest(name=name):
                self.assertIn(name, head)
                self.assertNotIn(name, part)
        for word in ('INSERT', 'UPDATE', 'DELETE', 'PRAGMA'):
            self.assertNotIn(word, part)
        self.assertEqual(part.count('finally:'), 2)


class R21TheReviewPoints(ReadsCase):
    """TASK-067's review points of round t67a that touch the contract's own words (D-1431 C1, D-1436): every refusal
    reason against the finding rule, release_lease_token on a three-table store, the rows after each refusal, every
    writer function after "migrated", and the order of the stored-count check."""

    HOSTILE = 'zz-HOSTILE-zz'

    def stored_rows(self, root, sid, task, n):
        con = sqlite3.connect(writer.store_path(root), isolation_level=None)
        try:
            con.execute('DELETE FROM reads WHERE session_id = ? AND task_id = ?', (sid, task))
            con.execute('BEGIN')
            con.executemany('INSERT INTO reads (session_id, task_id, seq, path) VALUES (?, ?, ?, ?)',
                            [(sid, task, i, self.HOSTILE + '-p%d' % i) for i in range(n)])
            con.execute('COMMIT')
        finally:
            con.close()

    def sql_at(self, root, statement, args=()):
        con = sqlite3.connect(writer.store_path(root), isolation_level=None)
        try:
            return con.execute(statement, args).fetchall()
        finally:
            con.close()

    def test_every_refusal_reason_keeps_the_callers_text_out(self):
        """TASK-067 AC2, TASK-067 AC3, TASK-067 AC5 and TASK-067 AC9 (D-1393 K3; D-1436 C4): each refusal reason of the
        four functions is reached, as asserted case by case, with a made-up hostile text in the root (a folder made by
        tempfile with the text as its prefix), in the session id, in the task id or in a path, as each case's table
        row says; none of that text appears in any finding."""
        import types
        from unittest import mock
        h = self.HOSTILE
        hp = [h + '-a', h + '-b']
        got = []

        def case(label, carries, reason, call):
            got.append((label, carries, reason, call()))
        with tempfile.TemporaryDirectory(prefix=h) as root:
            absent = os.path.join(root, h + '-absent')
            four = {'add_reads': lambda **k: writer.add_reads(k.get('root', root), k.get('sid', h), k.get('paths', hp),
                                                              k.get('now', T0), k.get('timeout', 5.0)),
                    'stored_reads': lambda **k: writer.stored_reads(k.get('root', root), k.get('sid', h),
                                                                    k.get('task', 'TASK-067'), k.get('timeout', 5.0)),
                    'remove_reads': lambda **k: writer.remove_reads(k.get('root', root), k.get('sid', h),
                                                                    k.get('task', 'TASK-067'), k.get('timeout', 5.0)),
                    'migrate_store': lambda **k: writer.migrate_store(k.get('root', root), k.get('timeout', 5.0))}
            for name, fn in four.items():
                case(name, 'root, session id, path', 'no_store', fn)
                case(name, 'root, session id', 'argument', lambda fn=fn: fn(timeout=0))
                case(name, 'root (an absent folder under it), session id', 'root', lambda fn=fn: fn(root=absent))
            case('add_reads', 'session id, path', 'argument', lambda: four['add_reads'](paths=h))
            case('stored_reads', 'session id, task id', 'argument', lambda: four['stored_reads'](task=h))
            case('remove_reads', 'session id, task id', 'argument', lambda: four['remove_reads'](task=h))
            case('add_reads', 'root, session id, path', 'bound', lambda: four['add_reads'](paths=[h] * 10001))
            case('add_reads', 'root, session id, path', 'path', lambda: four['add_reads'](paths=[h + '\x00']))
            writer.open_store(root, 'epoch-1')
            self.assertEqual(writer.start_session(root, h, 'agent-1', T0).result, 'done')
            case('add_reads', 'root, session id, path', 'no_lease_row', four['add_reads'])
            self.assertEqual(writer.start_session(root, 's-other', 'agent-2', T0).result, 'done')
            self.assertEqual(writer.grant_lease(root, 'TASK-002', 'READY', 'agent-2', 's-other', T0, T0 + H1).result, 'done')
            case('add_reads', 'root, session id, path', 'leases', four['add_reads'])
            case('add_reads', 'root, session id (unknown), path', 'session', lambda: four['add_reads'](sid=h + '-unknown'))
            self.assertEqual(writer.start_session(root, h + '-ended', 'agent-3', T0).result, 'done')
            self.assertEqual(writer.end_session(root, h + '-ended', T0).result, 'done')
            case('add_reads', 'root, session id (ended), path', 'ended', lambda: four['add_reads'](sid=h + '-ended'))
            self.assertEqual(writer.grant_lease(root, 'TASK-067', 'READY', 'agent-1', h, T0, T0 + H1).result, 'done')
            (until,), = self.sql_at(root, 'SELECT expires_at FROM leases WHERE session_id = ?', (h,))
            self.sql_at(root, 'UPDATE leases SET expires_at = ? WHERE session_id = ?', (h, h))
            case('add_reads', 'root, session id, path, a stored time', 'unreadable', four['add_reads'])
            self.sql_at(root, 'UPDATE leases SET expires_at = ? WHERE session_id = ?', (until, h))
            self.sql_at(root, 'UPDATE leases SET task_id = ? WHERE session_id = ?', (h, h))
            case('add_reads', 'root, session id, path, a stored task id', 'unreadable', four['add_reads'])
            self.sql_at(root, 'UPDATE leases SET task_id = ? WHERE session_id = ?', ('TASK-067', h))
            self.stored_rows(root, h, 'TASK-067', 10001)
            case('add_reads', 'root, session id, path, stored paths', 'bound', four['add_reads'])
            self.stored_rows(root, h, 'TASK-067', 9999)
            case('add_reads', 'root, session id, path, stored paths', 'bound', four['add_reads'])
            path = writer.store_path(root)
            lstat = writer.os.lstat

            def with_lstat(effect):
                def fake(p, *a, **k):
                    if p == path:
                        if isinstance(effect, BaseException):
                            raise effect
                        return types.SimpleNamespace(st_mode=effect)
                    return lstat(p, *a, **k)
                return mock.patch.object(writer.os, 'lstat', fake)
            for name, fn in four.items():
                with with_lstat(PermissionError(h)):
                    case(name, 'root, session id, path, the error message', 'unreadable', fn)
                with with_lstat(0o040755):
                    case(name, 'root, session id, path', 'link', fn)
            self.sql_at(root, 'DROP TABLE reads')
            self.sql_at(root, 'CREATE TABLE reads (x)')
            for name, fn in four.items():
                case(name, 'root, session id, path', 'tables', fn)
        self.assertEqual(len(got), 37)
        for label, carries, reason, r in got:
            with self.subTest(label=label, carries=carries, reason=reason):
                self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)
                self.assertNotIn(h, r.findings[0])
        reached = {(label, reason) for label, _, reason, _ in got}
        for name in ('add_reads', 'stored_reads', 'remove_reads', 'migrate_store'):
            for reason in ('argument', 'root', 'no_store', 'unreadable', 'link', 'tables'):
                self.assertIn((name, reason), reached)
        for reason in ('bound', 'path', 'no_lease_row', 'session', 'ended', 'leases'):
            self.assertIn(('add_reads', reason), reached)

    def test_release_lease_token_raises_on_a_three_table_store(self):
        """TASK-067 AC1 and TASK-067 AC9 (D-1436 C6): release_lease_token, an existing writer function that opens the
        store, raises on a store whose reads table a test connection dropped, and removes nothing."""
        token = self.tied()['fencing_token']
        self.sql('DROP TABLE reads')
        with self.assertRaises(ValueError) as cm:
            writer.release_lease_token(self.root, 'TASK-067', token)
        self.assertIn('reads', str(cm.exception))
        self.assertEqual(len(self.sql('SELECT task_id FROM leases')), 1)

    def test_no_refusal_changes_the_rows(self):
        """TASK-067 AC2 and TASK-067 AC9: the store's rows, by a dump, are the same before and after each refusal of
        add_reads: argument, the early bound, path, no_lease_row, session, ended, leases, a malformed stored time, a
        lease task id out of form, the stored bound and the bound of the stored and the new paths."""
        self.store()
        self.session()
        before = self.dump()
        self.refused(self.add(['a'], timeout=0), 'argument')
        self.refused(self.add(['a'] * 10001), 'bound')
        self.refused(self.add(['a', '']), 'path')
        self.refused(self.add(['a']), 'no_lease_row')
        self.assertEqual(self.dump(), before)
        self.session('s-2', 'agent-2')
        self.grant(task='TASK-002', holder='agent-2', sid='s-2')
        self.session('s-3', 'agent-3')
        writer.end_session(self.root, 's-3', T0)
        before = self.dump()
        self.refused(self.add(['a'], sid='s-9'), 'session')
        self.refused(self.add(['a'], sid='s-3'), 'ended')
        self.refused(self.add(['a']), 'leases')
        self.assertEqual(self.dump(), before)
        self.grant(task='TASK-067')
        self.sql("UPDATE leases SET expires_at = 'soon' WHERE task_id = 'TASK-067'")
        before = self.dump()
        self.refused(self.add(['a']), 'unreadable')
        self.assertEqual(self.dump(), before)
        self.sql("UPDATE leases SET expires_at = (SELECT expires_at FROM leases WHERE task_id = 'TASK-002') "
                 "WHERE task_id = 'TASK-067'", "UPDATE leases SET task_id = 'task-1' WHERE task_id = 'TASK-067'")
        before = self.dump()
        self.refused(self.add(['a']), 'unreadable')
        self.assertEqual(self.dump(), before)
        self.sql("UPDATE leases SET task_id = 'TASK-067' WHERE task_id = 'task-1'")
        self.assertEqual(self.add(['a']).value, 1)
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN')
            con.executemany('INSERT INTO reads (session_id, task_id, seq, path) VALUES (?, ?, ?, ?)',
                            [('s-1', 'TASK-067', i, 'p%d' % i) for i in range(1, 10001)])
            con.execute('COMMIT')
        finally:
            con.close()
        before = self.dump()
        self.refused(self.add(['new']), 'bound')
        self.assertEqual(self.dump(), before)
        self.sql("DELETE FROM reads WHERE seq >= 9999")
        before = self.dump()
        self.refused(self.add(['n1', 'n2']), 'bound')
        self.assertEqual(self.dump(), before)

    def test_every_writer_function_reads_a_migrated_store(self):
        """TASK-067 AC5 and TASK-067 AC9: after "migrated", every writer function that opens the store reads it as a
        four-table store: session_lease, add_reads, stored_reads, remove_reads, held_lease, held_leases, start_session,
        grant_lease, release_lease_token, release_lease, expire_leases, end_session, open_store and migrate_store
        ("current")."""
        self.tied()
        self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark')
        self.assertEqual(writer.migrate_store(self.root).value, 'migrated')
        self.assertEqual(writer.session_lease(self.root, 's-1', T0).reason, 'tied')
        self.assertEqual(self.add(['a']).value, 1)
        self.assertEqual(writer.stored_reads(self.root, 's-1', 'TASK-067').value, ['a'])
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-067').value, 1)
        self.assertEqual(writer.held_lease(self.root, 'TASK-067')['task_id'], 'TASK-067')
        self.assertEqual(writer.append_event(self.root, 'task.drafted', DRAFTED, 'ev-m', T0, REC,
                                             task_id='TASK-067').result, 'appended')
        self.assertEqual([x['task_id'] for x in writer.held_leases(self.root)], ['TASK-067'])
        self.session('s-2', 'agent-2')
        token = self.grant(task='TASK-002', holder='agent-2', sid='s-2').value['fencing_token']
        self.assertEqual(writer.release_lease_token(self.root, 'TASK-002', token).result, 'done')
        self.assertEqual(writer.release_lease(self.root, 'TASK-067')['task_id'], 'TASK-067')
        self.assertEqual(writer.expire_leases(self.root, T0 + 2 * H1), [])
        self.assertEqual(writer.end_session(self.root, 's-2', T0).result, 'done')
        self.assertEqual(writer.open_store(self.root)['epoch'], 'epoch-1')
        self.assertEqual(writer.migrate_store(self.root).value, 'current')

    def test_the_stored_count_is_checked_before_the_paths_are_read(self):
        """TASK-067 AC2 and TASK-067 AC9 (D-1436 C5): with more than 10000 stored rows, add_reads gives the stored
        bound's own finding, and the statements its connection runs (recorded by set_trace_callback on the real
        connection, the form of AC7 (b)) hold the count but no "SELECT path FROM reads" before the refusal."""
        from unittest import mock
        self.tied()
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN')
            con.executemany('INSERT INTO reads (session_id, task_id, seq, path) VALUES (?, ?, ?, ?)',
                            [('s-1', 'TASK-067', i, 'p%d' % i) for i in range(10001)])
            con.execute('COMMIT')
        finally:
            con.close()
        seen = []
        real = sqlite3.connect

        def traced(*a, **k):
            c = real(*a, **k)
            c.set_trace_callback(seen.append)
            return c
        with mock.patch.object(writer.sqlite3, 'connect', traced):
            r = self.add(['p0'])
        self.assertEqual((r.result, r.reason, r.findings),
                         ('refused', 'bound', ('bound: more than 10000 paths are stored for the session and its task',)))
        self.assertTrue(any(s.startswith('SELECT COUNT(*) FROM reads') for s in seen), seen)
        self.assertFalse(any(s.lstrip().startswith('SELECT path FROM reads') for s in seen), seen)
        self.assertFalse(any('SELECT path FROM reads' in s for s in seen), seen)


class R22SessionLeases(Case):
    """writer.session_leases (task TASK-078 AC1) over real stores."""

    def rows(self, sid='s-1', now=T0):
        r = writer.session_leases(self.root, sid, now)
        self.assertEqual((r.result, r.reason), ('done', 'rows'), r)
        return r.value

    def test_no_store_and_unknown_session(self):
        """TASK-078 AC1: no store gives "no_store"; a session never started gives "session"."""
        r = writer.session_leases(self.root, 's-1', T0)
        self.assertEqual((r.result, r.reason), ('refused', 'no_store'))
        self.store()
        r = writer.session_leases(self.root, 's-1', T0)
        self.assertEqual((r.result, r.reason), ('refused', 'session'))
        self.assertEqual(len(r.findings), 1)

    def test_a_started_session_with_no_row(self):
        """TASK-078 AC1: a started session with no lease row gives {ended: False, leases: []}."""
        self.store()
        self.session()
        self.assertEqual(self.rows(), {'ended': False, 'leases': []})

    def test_one_unexpired_and_one_expired_row(self):
        """TASK-078 AC1: one row is returned with its expiry, whether it is unexpired or expired at now (expired rows
        stay until expire_leases)."""
        self.store()
        self.session()
        self.assertEqual(self.grant().result, 'done')
        live = self.rows(now=T0)
        self.assertEqual(live['ended'], False)
        self.assertEqual([(x['task_id'], x['expires_at']) for x in live['leases']], [(TASK, T0 + H1)])
        later = self.rows(now=T0 + 2 * H1)
        self.assertEqual([(x['task_id'], x['expires_at']) for x in later['leases']], [(TASK, T0 + H1)])
        self.assertEqual(sorted(later['leases'][0]), sorted(eventlog.LEASE_KEYS))
        writer.expire_leases(self.root, T0 + 2 * H1)
        self.assertEqual(self.rows(now=T0 + 2 * H1)['leases'], [])

    def test_two_rows_in_counter_order(self):
        """TASK-078 AC1: two rows of one session come in fencing-counter order."""
        self.store()
        self.session()
        self.assertEqual(self.grant(task='TASK-016').result, 'done')
        self.assertEqual(self.grant(task='TASK-017').result, 'done')
        got = self.rows()['leases']
        self.assertEqual([x['task_id'] for x in got], ['TASK-016', 'TASK-017'])
        counters = [x['fencing_token']['counter'] for x in got]
        self.assertEqual(counters, sorted(counters))

    def test_an_ended_session(self):
        """TASK-078 AC1: an ended session gives {ended: True, leases: []} (end_session removes its rows)."""
        self.store()
        self.session()
        self.grant()
        self.assertEqual(writer.end_session(self.root, 's-1', T0).result, 'done')
        self.assertEqual(self.rows(), {'ended': True, 'leases': []})

    def test_the_argument_and_root_refusals(self):
        """TASK-078 AC1: a session id, now or timeout out of form gives "argument"; a root out of form "root"."""
        self.store()
        naive = datetime.datetime(2026, 10, 11, 12, 0, 0)
        cases = [('', T0, 5.0), (None, T0, 5.0), (3, T0, 5.0), ('s-1', naive, 5.0),
                 ('s-1', T0.replace(microsecond=1), 5.0), ('s-1', T0, 0), ('s-1', T0, 61), ('s-1', T0, True)]
        for sid, now, timeout in cases:
            with self.subTest(sid=sid, now=now, timeout=timeout):
                r = writer.session_leases(self.root, sid, now, timeout)
                self.assertEqual((r.result, r.reason), ('refused', 'argument'))
        for root in ('', 'relative/root', os.path.join(self.root, 'missing'), None):
            with self.subTest(root=root):
                self.assertEqual(writer.session_leases(root, 's-1', T0).reason, 'root')

    def test_it_writes_and_creates_nothing(self):
        """TASK-078 AC1: a call leaves the store's bytes and the folder's files as they were."""
        self.store()
        self.session()
        self.grant()
        path = writer.store_path(self.root)
        before, files = read(path), files_under(self.root)
        self.rows()
        writer.session_leases(self.root, 's-9', T0)
        self.assertEqual((read(path), files_under(self.root)), (before, files))
        with tempfile.TemporaryDirectory() as empty:
            writer.session_leases(empty, 's-1', T0)
            self.assertEqual(files_under(empty), [])


class R23TheNamesAtTheBase(unittest.TestCase):
    """writer.py's names (task TASK-078 AC2)."""

    BASE = frozenset([
        'GRANT_STATES', 'LOCAL_DIR', 'LOG_NAME', 'STATE_DIR', 'STORE_NAME', 'StoreResult', 'TABLES', 'WriteResult',
        '_CREATE_READS', '_DRIVE_LETTERS', '_KIND_BITS', '_LEASES', '_LEASES_OF_SESSION', '_LEASE_OF_TASK',
        '_LOOKUP_TIMEOUT_MAX', '_PRE_READS_TABLES', '_READS_COUNT', '_READS_INSERT', '_READS_IN_ORDER', '_READS_MAX',
        '_READS_PATHS', '_READS_REMOVE', '_READS_TOP', '_READ_PATH_MAX', '_REGULAR_FILE', '_RO_SUFFIX', '_RW_SUFFIX',
        '_SCHEMA', '_TABLES_FINDING', '_TASK', '_TIME', '_URI_KEEP', '_UTC', '_ZERO', '_add_work', '_append_line',
        '_check_lookup', '_check_lookup_root', '_check_read_path', '_check_reads_session', '_check_reads_task',
        '_check_reads_timeout', '_check_root', '_check_schema', '_check_task', '_check_time', '_check_token',
        '_connect', '_digest', '_existing_store', '_is_str', '_lease', '_live_lease', '_migrate_work', '_named',
        '_read_log', '_read_reads', '_read_store', '_reads_answer', '_refused', '_store_answer', '_store_present',
        '_store_uri', '_tables', '_time_text', '_time_value', '_transaction', '_write_steps', '_write_store',
        'add_reads', 'append_event', 'datetime', 'end_session', 'eventlog', 'expire_leases', 'grant_lease', 'hashlib',
        'held_lease', 'held_leases', 'log_path', 'migrate_store', 'open_store', 'os', 're', 'read_log', 'release_lease',
        'release_lease_token', 'remove_reads', 'secrets', 'session_lease', 'sqlite3', 'start_session', 'store_path',
        'stored_reads'])

    @staticmethod
    def names(tree):
        out = set()
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                out.add(n.name)
            elif isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        out.add(t.id)
                    elif isinstance(t, ast.Tuple):
                        out.update(e.id for e in t.elts if isinstance(e, ast.Name))
            elif isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                out.add(n.target.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                out.update((a.asname or a.name).split('.')[0] for a in n.names)
        return out

    def test_only_the_new_function_and_its_helpers_are_added(self):
        """TASK-078 AC2, as TASK-090 AC2, TASK-087 AC4, TASK-095 AC5 and TASK-097 AC3 widen it, and as TASK-117 AC4
        widens it: writer.py's top-level names are exactly the base's 94 plus session_leases, read_sessions,
        write_handoff, init_layout, write_contract, write_policy and names that begin "_session_leases",
        "_SESSION_LEASES", "_read_sessions", "_READ_SESSIONS", "_write_handoff", "_HANDOFF", "_init_layout",
        "_INIT_LAYOUT", "_write_contract", "_CONTRACT", "_write_policy" or "_POLICY", all above the TASK-066 marker. As
        TASK-161 AC1 widens it, the names APPEND_LOCK_TIMEOUT and _guard_refusal join, and no other. As task TASK-290
        widens it, record_submission, held_submissions, _CREATE_SUBMISSIONS, _PRE_SUBMISSIONS_TABLES and names that
        begin "_submission" or "_SUBMISSION" join. As task TASK-300 widens it, the watermark's names join. As task
        TASK-374 widens it, replace_policy and _policy_data join."""
        text = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        names = self.names(ast.parse(text))
        self.assertEqual(len(self.BASE), 94)
        self.assertLessEqual(self.BASE, names)
        added = names - self.BASE
        self.assertIn('session_leases', added)
        self.assertIn('read_sessions', added)
        self.assertIn('write_handoff', added)
        self.assertIn('init_layout', added)
        self.assertIn('write_contract', added)
        self.assertIn('write_policy', added)
        for name in added - {'session_leases', 'read_sessions', 'write_handoff', 'init_layout', 'write_contract',
                             'write_policy', 'APPEND_LOCK_TIMEOUT', '_guard_refusal', 'record_submission',
                             'held_submissions', '_CREATE_SUBMISSIONS', '_PRE_SUBMISSIONS_TABLES',
                             '_PRE_WATERMARK_TABLES', '_CREATE_WATERMARK', '_WATERMARK', '_WATERMARK_REMOVE',
                             '_WATERMARK_INSERT', '_SHA256', '_check_log_bytes', 'log_id', 'log_damaged',
                             'submitted_count', '_mark_row', 'watermark_covers', '_unanchored', '_set_mark',
                             '_advance', 'read_watermark', 'set_watermark', 'watermark_state',
                             '_watermark_store', 'replace_policy', '_policy_data'}:
            self.assertTrue(name.startswith(('_session_leases', '_SESSION_LEASES', '_read_sessions', '_READ_SESSIONS',
                                             '_write_handoff', '_HANDOFF', '_init_layout', '_INIT_LAYOUT',
                                             '_write_contract', '_CONTRACT', '_write_policy', '_POLICY', '_submission',
                                             '_SUBMISSION')), name)
        head, part = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)
        for name in added:
            with self.subTest(name=name):
                self.assertTrue(('def %s(' % name) in head or ('%s = ' % name) in head, name)
                self.assertNotIn('def %s(' % name, part)


class R24StatusOverRealStores(Case):
    """mcp_server.status over real stores (task TASK-078 AC5): the stand-in tests' join to the real function."""

    def status(self, now):
        from aieos_bootstrap import mcp_server
        return mcp_server.status({'AIEOS_SESSION_ID': 's-1', 'AIEOS_ROOT': self.root}, now)

    def test_live_expired_none_and_ended(self):
        """TASK-078 AC5: live with its expiry, expired with its task, none with no row, none for an ended session,
        and no_session with no store, over real stores."""
        self.assertEqual(self.status(T0), (None, 'no_session'))
        self.store()
        self.assertEqual(self.status(T0), ({'task': None, 'lease': 'none'}, None))
        self.session()
        self.assertEqual(self.status(T0), ({'task': None, 'lease': 'none'}, None))
        self.grant()
        self.assertEqual(self.status(T0), ({'task': TASK, 'lease': 'live', 'expires_at': '2026-10-11T13:00:00Z'},
                                           None))
        self.assertEqual(self.status(T0 + 2 * H1), ({'task': TASK, 'lease': 'expired'}, None))
        writer.end_session(self.root, 's-1', T0 + 2 * H1)
        self.assertEqual(self.status(T0 + 2 * H1), ({'task': None, 'lease': 'none'}, None))


class R25ClaimToolsOverRealStores(Case):
    """The MCP server's claim tools over real stores (task TASK-079): the stand-in tests' join to the real writer."""

    HANDOFF = {'done': ['d1', 'd2'], 'not_done': ['n'], 'assumptions': [], 'discoveries': ['x'], 'risks': [],
               'proposals': []}

    def claim(self, tool, args, root=None, now=T0):
        from aieos_bootstrap import mcp_server
        return mcp_server.claim(tool, args, {'AIEOS_SESSION_ID': 's-1', 'AIEOS_ROOT': root or self.root}, now)

    def events(self):
        report = records.check_log(writer.read_log(self.root))
        self.assertEqual([str(f) for _, f in report.findings()], [])
        return [line.event for line in report.lines]

    def live(self):
        self.store()
        self.session()
        r = self.grant()
        self.assertEqual(r.result, 'done')
        return r.value

    def test_the_four_tools_append_valid_claims(self):
        """TASK-079 AC3: the four tools append record.added claims under the lease's task and token, the log reads
        back through records.check_log with no finding, and the answers name the records in order."""
        held = self.live()
        calls = [('acknowledge', {'assumptions': ['a1', 'a2']}), ('ask', {'question': 'q?'}),
                 ('report', {'criteria': [{'ac': 'AC1', 'text': 'met'}], 'notes': 'n'}), ('handoff', self.HANDOFF)]
        ids = []
        for tool, args in calls:
            obj, word = self.claim(tool, args)
            self.assertIsNone(word, tool)
            ids.extend(obj['records'])
        events = self.events()
        self.assertEqual([e['payload']['record_id'] for e in events], ids)
        for e in events:
            self.assertEqual((e['type'], e['task_id'], e['fencing_token']), ('record.added', TASK,
                                                                             held['fencing_token']))
            self.assertEqual((e['payload']['fact_kind'], e['payload']['source_class'], e['payload']['session']),
                             ('claim', 'agent_declared', 's-1'))

    def test_a_retry_appends_nothing_and_a_differing_call_appends(self):
        """TASK-079 AC4: an identical repeated call answers the same record ids and appends nothing; a call with an
        item of the same text at the same place but another input appends new events."""
        self.live()
        first = self.claim('acknowledge', {'assumptions': ['a', 'b']})
        n = len(self.events())
        self.assertEqual(n, 2)
        self.assertEqual(self.claim('acknowledge', {'assumptions': ['a', 'b']}), first)
        self.assertEqual(len(self.events()), n)
        obj, word = self.claim('acknowledge', {'assumptions': ['a', 'c']})
        self.assertIsNone(word)
        self.assertNotEqual(obj['records'][0], first[0]['records'][0])
        self.assertEqual(len(self.events()), n + 2)

    def test_a_lease_that_expires_before_an_append(self):
        """TASK-079 AC5: a lease expired and removed between the tool's lease read and its second append is refused by
        the writer's fence; the writer's refusal record stands, the first claim stays, and the tool reads the lease
        again and answers no_lease."""
        self.live()
        real = writer.append_event
        seen = []

        def append_then_expire(*args, **kw):
            r = real(*args, **kw)
            seen.append(r.result)
            if len(seen) == 1:
                writer.expire_leases(self.root, T0 + 2 * H1)
            return r
        with mock.patch.object(writer, 'append_event', append_then_expire):
            self.assertEqual(self.claim('acknowledge', {'assumptions': ['a', 'b', 'c']}), (None, 'no_lease'))
        self.assertEqual(seen, ['appended', 'refused'])
        events = self.events()
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]['payload']['text'], 'a')
        refusal = events[1]['payload']
        self.assertEqual((refusal['fact_kind'], refusal['evidence_type'], refusal['recorder']),
                         ('observation', 'refused_submission', 'aieos mcp_server, session s-1'))

    def test_a_cut_off_handoff_completed_by_its_retry(self):
        """TASK-079 AC6: a handoff cut off after two of its items, called again with the same lists, appends the
        rest, the first two answering "duplicate"."""
        self.live()
        real = writer.append_event
        count = []

        def cut(*args, **kw):
            count.append(1)
            if len(count) == 3:
                raise OSError('made up: cut off')
            return real(*args, **kw)
        with mock.patch.object(writer, 'append_event', cut):
            self.assertEqual(self.claim('handoff', self.HANDOFF), (None, 'core_error'))
        self.assertEqual(len(self.events()), 2)
        obj, word = self.claim('handoff', self.HANDOFF)
        self.assertIsNone(word)
        events = self.events()
        self.assertEqual([e['payload']['record_id'] for e in events], obj['records'])
        self.assertEqual([e['payload']['refers_to'] for e in events],
                         ['handoffs/%s-s-1.md#%s' % (TASK, x) for x in ('done/1', 'done/2', 'not_done/1',
                                                                          'discoveries/1')])

    def test_a_different_second_handoff_is_refused(self):
        """TASK-079 AC6: after a whole handoff, a superset of it and another handoff answer invalid_input and append
        nothing; the identical call is a retry that appends nothing."""
        self.live()
        self.assertIsNone(self.claim('handoff', self.HANDOFF)[1])
        n = len(self.events())
        for args in (dict(self.HANDOFF, risks=['r']), dict(self.HANDOFF, done=['d1'])):
            with self.subTest(args=args):
                self.assertEqual(self.claim('handoff', args), (None, 'invalid_input'))
        self.assertEqual(len(self.events()), n)
        self.assertIsNone(self.claim('handoff', self.HANDOFF)[1])
        self.assertEqual(len(self.events()), n)

    def test_a_second_handoff_under_another_task_is_refused(self):
        """TASK-079 AC6: a session that handed off under one task and then holds a lease on another cannot hand off
        again (once per session); its other tools still write."""
        self.live()
        self.assertIsNone(self.claim('handoff', self.HANDOFF)[1])
        writer.release_lease(self.root, TASK)
        self.assertEqual(self.grant(task='TASK-017').result, 'done')
        n = len(self.events())
        self.assertEqual(self.claim('handoff', self.HANDOFF), (None, 'invalid_input'))
        self.assertEqual(len(self.events()), n)
        self.assertIsNone(self.claim('ask', {'question': 'q'})[1])
        self.assertEqual(self.events()[-1]['task_id'], 'TASK-017')

    def test_the_unreadable_link_and_tables_refusals(self):
        """TASK-079 AC7: session_leases answers "link" when the store resolves elsewhere, "unreadable" for a store
        file that is not a database, and "tables" for a store with a table of another form; status and the claim tools
        answer core_error on each."""
        from aieos_bootstrap import mcp_server

        def check(root, reason):
            r = writer.session_leases(root, 's-1', T0)
            self.assertEqual((r.result, r.reason), ('refused', reason))
            env = {'AIEOS_SESSION_ID': 's-1', 'AIEOS_ROOT': root}
            self.assertEqual(mcp_server.claim('ask', {'question': 'q'}, env, T0), (None, 'core_error'))
            self.assertEqual(mcp_server.status(env, T0), (None, 'core_error'))
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            elsewhere = os.path.join(root, 'elsewhere', 'state.sqlite')
            real = os.path.realpath

            def moved(p, *a, **k):
                if os.path.normcase(p) == os.path.normcase(writer.store_path(root)):
                    return elsewhere
                return real(p, *a, **k)
            with mock.patch.object(writer.os.path, 'realpath', moved):
                check(root, 'link')
        with tempfile.TemporaryDirectory() as root:
            with mock.patch.object(writer, '_SCHEMA', ('CREATE TABLE broken (',)):
                with self.assertRaises(sqlite3.Error):
                    writer.open_store(root, 'epoch-1')
            with open(writer.store_path(root), 'ab') as f:
                f.write(b'made-up bytes, not a store. ' * 5)
            check(root, 'unreadable')
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            con = sqlite3.connect(writer.store_path(root))
            try:
                con.execute('CREATE TABLE extra (task_id TEXT)')
                con.commit()
            finally:
                con.close()
            check(root, 'tables')


class R26ReadSessions(ReadsCase):
    """writer.read_sessions over real stores (task TASK-090 AC1)."""

    def put(self, *rows):
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.executemany('INSERT INTO reads (session_id, task_id, seq, path) VALUES (?, ?, ?, ?)', rows)
        finally:
            con.close()

    def listed(self, task='TASK-090', timeout=5.0, root=None):
        """read_sessions' answer, with the store's bytes and the folder's files checked unchanged by the call."""
        before = (files_under(self.root), read(writer.store_path(self.root))
                  if os.path.exists(writer.store_path(self.root)) else None)
        r = writer.read_sessions(self.root if root is None else root, task, timeout)
        after = (files_under(self.root), read(writer.store_path(self.root))
                 if os.path.exists(writer.store_path(self.root)) else None)
        self.assertEqual(before, after)
        return r

    def test_the_listing(self):
        """TASK-090 AC1: with no reads, the reads of one session, of several sessions of the task and of another task,
        read_sessions gives "done" with exactly the task's session ids, sorted, each once; after remove_reads of a
        session it is not listed; the store's bytes and the folder's files are unchanged by every call."""
        self.store()
        self.assertEqual((self.listed().result, self.listed().value), ('done', []))
        self.put(('s-2', 'TASK-090', 0, 'a'))
        self.assertEqual(self.listed().value, ['s-2'])
        self.put(('s-1', 'TASK-090', 0, 'a'), ('s-1', 'TASK-090', 1, 'b'), ('s-3', 'TASK-091', 0, 'a'))
        self.assertEqual(self.listed().value, ['s-1', 's-2'])
        self.assertEqual(self.listed('TASK-091').value, ['s-3'])
        self.assertEqual(writer.remove_reads(self.root, 's-1', 'TASK-090').value, 2)
        self.assertEqual(self.listed().value, ['s-2'])

    def test_the_refusals(self):
        """TASK-090 AC1: arguments out of form give "argument", a root that names no existing folder "root", a folder
        with no store "no_store", a store of another table form "tables", each with one finding and nothing
        created."""
        self.store()
        for task, timeout in (('TASK-x', 5.0), (7, 5.0), ('TASK-090', 0), ('TASK-090', 61)):
            with self.subTest(task=task, timeout=timeout):
                self.refused(self.listed(task, timeout), 'argument')
        self.refused(self.listed(root=os.path.join(self.root, 'missing')), 'root')
        with tempfile.TemporaryDirectory() as empty:
            self.refused(writer.read_sessions(empty, 'TASK-090'), 'no_store')
            self.assertEqual(files_under(empty), [])
        self.sql('DROP TABLE reads')
        self.refused(self.listed(), 'tables')

    def test_unreadable(self):
        """TASK-090 AC1: a stored session id that is not text gives "unreadable"; a lock held by a second connection
        (BEGIN EXCLUSIVE), with a small timeout and no sleep, gives "unreadable"."""
        self.store()
        self.sql("INSERT INTO reads (session_id, task_id, seq, path) VALUES (X'00', 'TASK-090', 0, 'a')")
        self.refused(self.listed(), 'unreadable')
        self.sql('DELETE FROM reads')
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN EXCLUSIVE')
            self.refused(self.listed(timeout=0.2), 'unreadable')
        finally:
            con.close()
        self.assertEqual(self.listed().value, [])

    def test_no_finding_holds_the_callers_text(self):
        """TASK-090 AC1: with a made-up hostile root, task id and store path, none of their text appears in the
        finding (the rule of test_no_finding_holds_the_callers_text for the older functions)."""
        from unittest import mock
        hostile = 'zz-HOSTILE-zz'
        out = [writer.read_sessions(os.path.join(self.root, hostile), 'TASK-090')]
        self.store()
        out.append(writer.read_sessions(self.root, hostile))
        with mock.patch.object(writer, '_store_present', lambda r: (None, '//' + hostile)):
            out.append(writer.read_sessions(self.root, 'TASK-090'))
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))


class _ReadBack:
    """A stand-in for the read-back's file object, whose read gives other bytes."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def read(self):
        return b'other bytes'


class TASK087WriteHandoff(unittest.TestCase):
    """writer.write_handoff over real folders (task TASK-087)."""

    TASK = 'TASK-087'
    SESSION = 'launch-0123abcd'

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.addCleanup(self._tmp.cleanup)
        self.rel = '.aieos/handoffs/%s-%s.md' % (self.TASK, self.SESSION)
        self.path = os.path.join(self.root, '.aieos', 'handoffs', '%s-%s.md' % (self.TASK, self.SESSION))

    def put(self, text, task=None, session=None, root=None):
        return writer.write_handoff(self.root if root is None else root, task or self.TASK,
                                    self.SESSION if session is None else session, text)

    def refused(self, r, reason):
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)

    def test_it_creates_the_folder_and_the_file(self):
        """TASK-087 AC3: the first call creates .aieos/handoffs and the file with exactly the text's UTF-8 bytes,
        gives "done" with the relative path, and creates nothing else under the root."""
        text = '---\ntask: TASK-087\nnote: ' + chr(0xe9) + '\n---\n'
        r = self.put(text)
        self.assertEqual((r.result, r.value), ('done', self.rel))
        self.assertEqual(read(self.path), text.encode('utf-8'))
        self.assertEqual(files_under(self.root), [self.rel])

    def test_a_second_call_is_refused(self):
        """TASK-087 AC3: a second call with any text gives "exists" and leaves the file's bytes unchanged."""
        self.assertEqual(self.put('first\n').result, 'done')
        for text in ('first\n', 'second\n', ''):
            with self.subTest(text=text):
                self.refused(self.put(text), 'exists')
                self.assertEqual(read(self.path), b'first\n')

    def test_an_existing_empty_file_is_written(self):
        """TASK-087 AC3: an existing empty file, made by a first call with '', is written by the next call."""
        self.assertEqual(self.put('').result, 'done')
        self.assertEqual(read(self.path), b'')
        self.assertEqual(self.put('now written\n').result, 'done')
        self.assertEqual(read(self.path), b'now written\n')

    def test_arguments_out_of_form(self):
        """TASK-087 AC3: arguments out of form give "argument", and a root naming no existing folder "root", each
        creating nothing."""
        cases = [dict(task='TASK-x'), dict(task='task-1'), dict(session='a/b'), dict(session='a\\b'),
                 dict(session='.'), dict(session='..'), dict(session='x' * 129), dict(session='a b'),
                 dict(session='')]
        for kw in cases:
            with self.subTest(kw=kw):
                self.refused(self.put('t\n', **kw), 'argument')
        self.refused(self.put(b't\n'), 'argument')
        self.refused(self.put(None), 'argument')
        self.refused(self.put('bad ' + chr(0xd800)), 'argument')
        self.refused(self.put('t\n', root=os.path.join(self.root, 'missing')), 'root')
        self.assertEqual(files_under(self.root), [])

    def test_a_link_at_each_place(self):
        """TASK-087 AC3: os.path.islink true for root, root/.aieos, root/.aieos/handoffs or the path, each in turn
        (called whether or not the entry exists; the path's case also after a first call with ''), gives "link" with
        nothing written."""
        places = [self.root, os.path.join(self.root, '.aieos'), os.path.join(self.root, '.aieos', 'handoffs'),
                  self.path]
        for place in places:
            with self.subTest(place=place):
                target = os.path.normcase(place)
                with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
                    self.refused(self.put('t\n'), 'link')
                self.assertEqual(files_under(self.root), [])
        self.assertEqual(self.put('').result, 'done')
        target = os.path.normcase(self.path)
        with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
            self.refused(self.put('t\n'), 'link')
        self.assertEqual(read(self.path), b'')

    def test_a_path_that_resolves_elsewhere(self):
        """TASK-087 AC3: a realpath that differs from the expected one gives "link" with nothing written."""
        real = os.path.realpath
        with mock.patch.object(writer.os.path, 'realpath', side_effect=lambda p: real(p) + 'x'):
            self.refused(self.put('t\n'), 'link')
        self.assertEqual(files_under(self.root), [])

    def test_a_failing_open_and_a_differing_read_back(self):
        """TASK-087 AC3: an OSError raised by the open gives "unwritable"; a read-back that differs gives
        "unwritable"."""
        with mock.patch('aieos_bootstrap.writer.open', create=True, side_effect=OSError):
            self.refused(self.put('t\n'), 'unwritable')

        def fake(path, mode):
            if mode == 'rb':
                return _ReadBack()
            return open(path, 'ab')

        with mock.patch('aieos_bootstrap.writer.open', create=True, side_effect=fake):
            self.refused(self.put('t\n'), 'unwritable')

    def test_no_finding_holds_the_callers_text(self):
        """TASK-087 AC3: no finding holds the root, the session id or the task id; no call raises."""
        hostile = 'zz-HOSTILE-zz'
        out = [self.put('t\n', root=os.path.join(self.root, hostile)), self.put('t\n', session=hostile + '/x'),
               self.put('t\n', task=hostile)]
        self.assertEqual(self.put('t\n', session=hostile).result, 'done')
        out.append(self.put('t\n', session=hostile))
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))

    def test_the_docstrings(self):
        """TASK-087 AC6: write_handoff's docstring says create-only by a size check after opening in append mode and
        that two concurrent writers are not excluded; writer.py's module docstring says the writer also creates
        .aieos/handoffs/<task>-<session>.md."""
        doc = ' '.join(writer.write_handoff.__doc__.split())
        for phrase in ('create-only', 'size check after opening in append mode', 'two concurrent writers are not'
                       ' excluded'):
            self.assertIn(phrase, doc)
        self.assertIn('.aieos/handoffs/<task>-<session>.md', ' '.join(writer.__doc__.split()))


class TASK095InitLayout(unittest.TestCase):
    """writer.init_layout over real temporary folders (task TASK-095)."""

    DIRS = ('intent/requirements', 'intent/specs', 'intent/architecture', 'intent/decisions', 'intent/conventions',
            'changes', 'tasks', 'handoffs', 'genesis', 'conformance', 'plan', 'local')
    EXISTS = 'exists: the project-state directory is present'
    LINK = 'link: a link, or a path that resolves elsewhere'

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    def walk(self, root=None):
        """(the folders, the files) under the root, as '/'-joined paths relative to it."""
        root = self.root if root is None else root
        folders, files = set(), set()
        for here, names, leaves in os.walk(root):
            rel = os.path.relpath(here, root).replace(os.sep, '/')
            for name in names:
                folders.add(name if rel == '.' else rel + '/' + name)
            for leaf in leaves:
                files.add(leaf if rel == '.' else rel + '/' + leaf)
        return folders, files

    def expected(self):
        return {'.aieos', '.aieos/intent'} | {'.aieos/' + d for d in self.DIRS}

    def refused(self, r, reason, finding=None):
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)
        if finding is not None:
            self.assertEqual(r.findings, (finding,))

    def test_it_creates_the_twelve_folders(self):
        """TASK-095 AC1: "done", value the twelve '.aieos/<folder>' paths in order; the folders under the root are
        exactly .aieos, .aieos/intent and the twelve; no file exists anywhere under the root."""
        r = writer.init_layout(self.root)
        self.assertEqual((r.result, r.reason, r.findings), ('done', None, ()))
        self.assertEqual(r.value, tuple('.aieos/' + d for d in self.DIRS))
        self.assertEqual(self.walk(), (self.expected(), set()))

    def test_a_second_call_is_refused(self):
        """TASK-095 AC1 and TASK-095 AC2: a second call gives "exists" with its one finding, and the tree is
        unchanged."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        before = self.walk()
        self.refused(writer.init_layout(self.root), 'exists', self.EXISTS)
        self.assertEqual(self.walk(), before)

    def test_a_root_out_of_form(self):
        """TASK-095 AC2: a root that is not a str, empty, or names no existing folder gives "root" with nothing
        created."""
        for root in (None, 3, b'x', '', os.path.join(self.root, 'missing')):
            with self.subTest(root=root):
                self.refused(writer.init_layout(root), 'root')
        self.assertEqual(self.walk(), (set(), set()))

    def test_an_existing_file_named_like_the_directory(self):
        """TASK-095 AC2: .aieos as an empty file or as a non-empty file gives "exists" with nothing created."""
        path = os.path.join(self.root, '.aieos')
        with open(path, 'ab') as f:
            pass
        self.refused(writer.init_layout(self.root), 'exists', self.EXISTS)
        self.assertEqual(self.walk(), (set(), {'.aieos'}))
        with open(path, 'ab') as f:
            f.write(b'x')
        self.refused(writer.init_layout(self.root), 'exists', self.EXISTS)
        self.assertEqual(self.walk(), (set(), {'.aieos'}))

    def test_a_link_before_the_folders(self):
        """TASK-095 AC2: os.path.islink true at the root or at .aieos gives "link" with nothing created."""
        for place in (self.root, os.path.join(self.root, '.aieos')):
            with self.subTest(place=place):
                target = os.path.normcase(place)
                with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
                    self.refused(writer.init_layout(self.root), 'link', self.LINK)
                self.assertEqual(self.walk(), (set(), set()))

    def test_a_link_after_the_folders(self):
        """TASK-095 AC2: an islink stand-in that answers true for a layout folder only once that folder exists gives
        "link" (the check after the folders); the folders made stay."""
        target = os.path.normcase(os.path.join(self.root, '.aieos', 'plan'))
        isdir = os.path.isdir

        def islink(p):
            return os.path.normcase(p) == target and isdir(p)

        with mock.patch.object(writer.os.path, 'islink', side_effect=islink):
            self.refused(writer.init_layout(self.root), 'link', self.LINK)
        self.assertEqual(self.walk(), (self.expected(), set()))

    def test_a_path_that_resolves_elsewhere(self):
        """TASK-095 AC2: a realpath that resolves a layout folder elsewhere gives "link" with nothing created."""
        real = os.path.realpath
        with mock.patch.object(writer.os.path, 'realpath', side_effect=lambda p: real(p) + 'x'):
            self.refused(writer.init_layout(self.root), 'link', self.LINK)
        self.assertEqual(self.walk(), (set(), set()))

    def test_raises_give_unwritable(self):
        """TASK-095 AC2: a raise in os.path.lexists or in os.makedirs gives "unwritable" naming the exception's type
        only; no call raises."""
        with mock.patch.object(writer.os.path, 'lexists', side_effect=RuntimeError('a')):
            self.refused(writer.init_layout(self.root), 'unwritable', 'unwritable: RuntimeError')
        with mock.patch.object(writer.os, 'makedirs', side_effect=OSError('b')):
            self.refused(writer.init_layout(self.root), 'unwritable', 'unwritable: OSError')
        self.assertEqual(self.walk(), (set(), set()))

    def test_no_finding_holds_the_root(self):
        """TASK-095 AC2: no finding holds the root's text, for a missing root, an existing directory or a raise."""
        hostile = 'zz-HOSTILE-zz'
        named = tempfile.mkdtemp(prefix=hostile, dir=self.root)
        out = [writer.init_layout(os.path.join(self.root, hostile))]
        self.assertEqual(writer.init_layout(named).result, 'done')
        out.append(writer.init_layout(named))
        with mock.patch.object(writer.os, 'makedirs', side_effect=OSError(hostile)):
            out.append(writer.init_layout(self.root))
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))

    def test_it_opens_no_file(self):
        """TASK-095 AC5: by ast, init_layout and the names beginning _init_layout call no open, and are defined above
        the TASK-066 marker."""
        text = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        head = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)[0]
        tree = ast.parse(text)
        mine = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                and (n.name == 'init_layout' or n.name.startswith('_init_layout'))]
        self.assertEqual(sorted(n.name for n in mine), ['_init_layout_links', 'init_layout'])
        for node in mine:
            calls = [c for c in ast.walk(node) if isinstance(c, ast.Call)
                     and ((isinstance(c.func, ast.Name) and c.func.id == 'open')
                          or (isinstance(c.func, ast.Attribute) and c.func.attr == 'open'))]
            self.assertEqual(calls, [], node.name)
            self.assertIn('def %s(' % node.name, head)

    def test_the_docstring(self):
        """TASK-095 AC6: writer.py's module docstring names init_layout, TASK-095, "exists" and "no file"."""
        doc = ' '.join(writer.__doc__.split())
        for phrase in ('init_layout', 'TASK-095', 'exists', 'no file'):
            self.assertIn(phrase, doc)

    def test_every_test_of_this_class_names_its_criteria(self):
        """TASK-095 AC6: every test of this class names "TASK-095 AC" in its own docstring."""
        names = unittest.TestLoader().getTestCaseNames(type(self))
        self.assertGreater(len(names), 10)
        for name in names:
            self.assertIn('TASK-095 AC', getattr(type(self), name).__doc__ or '', name)


class TASK097WriteContract(unittest.TestCase):
    """writer.write_contract over real temporary folders (task TASK-097)."""

    TASK = 'TASK-097'
    TEXT = 'task_id: TASK-097\ntitle: caf' + chr(0xe9) + '\n'
    VALUE = '.aieos/tasks/TASK-097.yaml'
    LAYOUT = 'layout: the tasks folder of the project-state directory is not an existing folder'
    LINK = 'link: a link, or a path that resolves elsewhere'
    EXISTS = 'exists: the contract file is not empty'

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    def walk(self, root=None):
        """(the folders, the files) under the root, as '/'-joined paths relative to it."""
        root = self.root if root is None else root
        folders, files = set(), set()
        for here, names, leaves in os.walk(root):
            rel = os.path.relpath(here, root).replace(os.sep, '/')
            for name in names:
                folders.add(name if rel == '.' else rel + '/' + name)
            for leaf in leaves:
                files.add(leaf if rel == '.' else rel + '/' + leaf)
        return folders, files

    def tasks(self):
        """Make the layout by writer.init_layout (the test may not make folders itself: the deterministic rule refuses
        os.mkdir and os.makedirs here) and give the path of .aieos/tasks."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        return os.path.join(self.root, '.aieos', 'tasks')

    def refused(self, r, reason, finding=None):
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)
        if finding is not None:
            self.assertEqual(r.findings, (finding,))

    def test_it_writes_the_contract(self):
        """TASK-097 AC3: over a folder where .aieos/tasks exists, "done" with value ".aieos/tasks/<task>.yaml"; the
        file holds exactly the text's UTF-8 bytes and is the only file under the root."""
        folder = self.tasks()
        r = writer.write_contract(self.root, self.TASK, self.TEXT)
        self.assertEqual((r.result, r.reason, r.findings, r.value), ('done', None, (), self.VALUE))
        self.assertEqual(read(os.path.join(folder, 'TASK-097.yaml')), self.TEXT.encode('utf-8'))
        self.assertEqual(self.walk()[1], {self.VALUE})

    def test_no_tasks_folder_gives_layout(self):
        """TASK-097 AC3: no .aieos, or .aieos as a file, gives "layout" with its one finding and nothing made."""
        self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'layout', self.LAYOUT)
        self.assertEqual(self.walk(), (set(), set()))
        with open(os.path.join(self.root, '.aieos'), 'ab') as f:
            f.write(b'x')
        self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'layout', self.LAYOUT)
        self.assertEqual(self.walk(), (set(), {'.aieos'}))
        self.assertEqual(read(os.path.join(self.root, '.aieos')), b'x')

    def test_a_second_call_is_refused(self):
        """TASK-097 AC3: a second call, with the same text or another, gives "exists" and the file is unchanged."""
        folder = self.tasks()
        self.assertEqual(writer.write_contract(self.root, self.TASK, self.TEXT).result, 'done')
        for text in (self.TEXT, 'other: text\n'):
            with self.subTest(text=text):
                self.refused(writer.write_contract(self.root, self.TASK, text), 'exists', self.EXISTS)
                self.assertEqual(read(os.path.join(folder, 'TASK-097.yaml')), self.TEXT.encode('utf-8'))

    def test_a_non_empty_file_already_there_is_refused(self):
        """TASK-097 AC3: a non-empty file already at the path gives "exists" and keeps its bytes."""
        folder = self.tasks()
        path = os.path.join(folder, 'TASK-097.yaml')
        with open(path, 'ab') as f:
            f.write(b'x')
        self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'exists', self.EXISTS)
        self.assertEqual(read(path), b'x')

    def test_arguments_out_of_form(self):
        """TASK-097 AC3: a task_id that is not TASK-<digits> or a text that is not a non-empty str encoding as UTF-8,
        text '' among them, gives "argument", before the root is checked, with nothing written."""
        self.tasks()
        for task_id in (None, 3, b'TASK-1', '', 'TASK-', 'task-1', 'TASK-1a', ' TASK-1'):
            with self.subTest(task_id=task_id):
                self.refused(writer.write_contract(self.root, task_id, self.TEXT), 'argument')
        for text in ('', None, b'x', 3, '\ud800'):
            with self.subTest(text=text):
                self.refused(writer.write_contract(self.root, self.TASK, text), 'argument')
        self.refused(writer.write_contract(None, None, None), 'argument')
        self.assertEqual(self.walk()[1], set())

    def test_a_root_out_of_form(self):
        """TASK-097 AC3: a root that is not a str, empty, or names no existing folder gives "root" with nothing
        made."""
        for root in (None, 3, b'x', '', os.path.join(self.root, 'missing')):
            with self.subTest(root=root):
                self.refused(writer.write_contract(root, self.TASK, self.TEXT), 'root')
        self.assertEqual(self.walk(), (set(), set()))

    def test_a_patched_link_at_each_place(self):
        """TASK-097 AC3: os.path.islink patched to return True for the root, .aieos, .aieos/tasks or the path gives
        "link" with no file written."""
        folder = self.tasks()
        places = (self.root, os.path.join(self.root, '.aieos'), folder, os.path.join(folder, 'TASK-097.yaml'))
        for place in places:
            with self.subTest(place=place):
                target = os.path.normcase(place)
                with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
                    self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'link', self.LINK)
                self.assertEqual(self.walk()[1], set())

    def test_a_path_that_resolves_elsewhere(self):
        """TASK-097 AC3: a realpath that resolves the path elsewhere gives "link" with no file written."""
        self.tasks()
        real = os.path.realpath
        with mock.patch.object(writer.os.path, 'realpath', side_effect=lambda p: real(p) + 'x'):
            self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'link', self.LINK)
        self.assertEqual(self.walk()[1], set())

    def test_raises_give_unwritable(self):
        """TASK-097 AC3: a raise in the link check gives "unwritable" with nothing written; a raise in os.fsync gives
        "unwritable" with the file staying; each finding names the exception's type only; no call raises."""
        folder = self.tasks()
        with mock.patch.object(writer.os.path, 'islink', side_effect=RuntimeError('a')):
            self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'unwritable',
                         'unwritable: RuntimeError')
        self.assertEqual(self.walk()[1], set())
        with mock.patch.object(writer.os, 'fsync', side_effect=OSError('b')):
            self.refused(writer.write_contract(self.root, self.TASK, self.TEXT), 'unwritable', 'unwritable: OSError')
        self.assertEqual(self.walk()[1], {self.VALUE})
        self.assertTrue(os.path.isfile(os.path.join(folder, 'TASK-097.yaml')))

    def test_no_finding_holds_caller_text(self):
        """TASK-097 AC3: no finding holds the root's, the task_id's or the text's words, for a missing root, a bad
        task_id, a bad text or a raise."""
        hostile = 'zz-HOSTILE-zz'
        self.tasks()
        out = [writer.write_contract(os.path.join(self.root, hostile), self.TASK, self.TEXT),
               writer.write_contract(self.root, 'TASK-1' + hostile, self.TEXT),
               writer.write_contract(self.root, self.TASK, hostile + '\ud800')]
        with mock.patch.object(writer.os.path, 'islink', side_effect=OSError(hostile)):
            out.append(writer.write_contract(self.root, self.TASK, hostile))
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))

    def test_its_only_open_modes(self):
        """TASK-097 AC3: by ast, write_contract's open calls are exactly two, in the modes 'ab' and 'rb'; the names
        beginning _write_contract call no open."""
        tree = ast.parse(read(os.path.join(SRC, 'writer.py')).decode('utf-8'))
        mine = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)
                and (n.name == 'write_contract' or n.name.startswith('_write_contract'))}
        self.assertEqual(sorted(mine), ['_write_contract_links', 'write_contract'])
        for name, node in mine.items():
            calls = [c for c in ast.walk(node) if isinstance(c, ast.Call)
                     and ((isinstance(c.func, ast.Name) and c.func.id == 'open')
                          or (isinstance(c.func, ast.Attribute) and c.func.attr == 'open'))]
            if name != 'write_contract':
                self.assertEqual(calls, [], name)
                continue
            modes = []
            for c in calls:
                self.assertEqual((len(c.args), c.keywords), (2, []), ast.dump(c))
                self.assertIsInstance(c.args[1], ast.Constant)
                modes.append(c.args[1].value)
            self.assertEqual(modes, ['ab', 'rb'])

    def test_its_names_above_the_marker(self):
        """TASK-097 AC3: write_contract, the names beginning _write_contract and the _CONTRACT constants are defined
        above the TASK-066 marker."""
        text = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        head = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)[0]
        for name in ('write_contract', '_write_contract_links'):
            self.assertIn('def %s(' % name, head)
        for name in ('_CONTRACT_DIR', '_CONTRACT_LAYOUT', '_CONTRACT_LINK', '_CONTRACT_EXISTS'):
            self.assertIn('\n%s = ' % name, head)

    def test_the_docstring(self):
        """TASK-097 AC6: writer.py's module docstring names write_contract, TASK-097, "create-only" and "'ab'"."""
        doc = ' '.join(writer.__doc__.split())
        for phrase in ('write_contract', 'TASK-097', 'create-only', "'ab'"):
            self.assertIn(phrase, doc)

    def test_every_test_of_this_class_names_its_criteria(self):
        """TASK-097 AC3: every test of this class names "TASK-097 AC" in its own docstring."""
        names = unittest.TestLoader().getTestCaseNames(type(self))
        self.assertGreater(len(names), 10)
        for name in names:
            self.assertIn('TASK-097 AC', getattr(type(self), name).__doc__ or '', name)


class TASK117WritePolicy(unittest.TestCase):
    """writer.write_policy over real temporary folders (task TASK-117 AC4); every test of this class names "TASK-117
    AC4" in its own docstring."""

    TEXT = 'adapters:\n  - adapter: claude-code\n    max_risk: low\n# caf' + chr(0xe9) + '\n'
    VALUE = '.aieos/project.yaml'

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.addCleanup(self._tmp.cleanup)

    def walk(self):
        """(the folders, the files) under the root, as '/'-joined paths relative to it."""
        folders, files = set(), set()
        for here, names, leaves in os.walk(self.root):
            rel = os.path.relpath(here, self.root).replace(os.sep, '/')
            for name in names:
                folders.add(name if rel == '.' else rel + '/' + name)
            for leaf in leaves:
                files.add(leaf if rel == '.' else rel + '/' + leaf)
        return folders, files

    def layout(self):
        """Make the layout by writer.init_layout (the deterministic rule refuses os.mkdir and os.makedirs in a test)
        and give the path of the policy file."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        return os.path.join(self.root, '.aieos', 'project.yaml')

    def refused(self, r, reason):
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)
        self.assertTrue(r.findings[0].startswith(reason + ': '), r.findings)

    def test_it_creates_the_policy_file(self):
        """TASK-117 AC4: over a folder where .aieos exists, "done" with value ".aieos/project.yaml" and no finding; the
        file holds exactly the text's UTF-8 bytes; the call made no file but that one."""
        path = self.layout()
        before = self.walk()[1]
        r = writer.write_policy(self.root, self.TEXT)
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, r.findings, r.value), ('done', None, (), self.VALUE))
        self.assertEqual(read(path), self.TEXT.encode('utf-8'))
        self.assertEqual(self.walk()[1], before | {self.VALUE})

    def test_a_second_call_is_refused_and_a_non_empty_file_is_kept(self):
        """TASK-117 AC4: a second call, with the same text or another, and a non-empty file already there, give
        "exists" with one finding and the bytes unchanged."""
        path = self.layout()
        self.assertEqual(writer.write_policy(self.root, self.TEXT).result, 'done')
        for text in (self.TEXT, 'other: text\n'):
            with self.subTest(text=text):
                self.refused(writer.write_policy(self.root, text), 'exists')
                self.assertEqual(read(path), self.TEXT.encode('utf-8'))

    def test_an_empty_file_already_there_is_written(self):
        """TASK-117 AC4: a stated case: the file is opened in 'ab' and refused only when its size is above 0, so an
        existing EMPTY file is written."""
        path = self.layout()
        with open(path, 'ab'):
            pass
        self.assertEqual(read(path), b'')
        r = writer.write_policy(self.root, self.TEXT)
        self.assertEqual((r.result, r.value), ('done', self.VALUE))
        self.assertEqual(read(path), self.TEXT.encode('utf-8'))

    def test_a_non_empty_file_there_keeps_its_bytes(self):
        """TASK-117 AC4: a file holding one byte gives "exists" and keeps that byte."""
        path = self.layout()
        with open(path, 'ab') as f:
            f.write(b'x')
        self.refused(writer.write_policy(self.root, self.TEXT), 'exists')
        self.assertEqual(read(path), b'x')

    def test_no_aieos_folder_gives_layout_and_makes_nothing(self):
        """TASK-117 AC4: no .aieos folder, or .aieos as a file, gives "layout" with one finding; it makes no folder and
        writes nothing else."""
        self.refused(writer.write_policy(self.root, self.TEXT), 'layout')
        self.assertEqual(self.walk(), (set(), set()))
        with open(os.path.join(self.root, '.aieos'), 'ab') as f:
            f.write(b'x')
        self.refused(writer.write_policy(self.root, self.TEXT), 'layout')
        self.assertEqual(self.walk(), (set(), {'.aieos'}))
        self.assertEqual(read(os.path.join(self.root, '.aieos')), b'x')

    def test_arguments_out_of_form(self):
        """TASK-117 AC4: a text that is not a non-empty str encoding as UTF-8, or that holds U+FEFF, a C0 control but
        LF (tab and CR among them), DEL, a C1 control, U+2028 or U+2029, or that is above 1 MiB, gives "argument" with
        nothing written; a text of exactly 1 MiB of ASCII is written."""
        path = self.layout()
        for text in ('', None, b'x', 3, '\ud800', 'a' + chr(0xfeff), 'a\x00b', 'a\tb', 'a\rb', 'a\x7fb', 'a\x85b',
                     'a' + chr(0x2028), 'a' + chr(0x2029), 'a' * (1024 * 1024 + 1)):
            with self.subTest(text=text if not isinstance(text, str) or len(text) < 50 else 'long'):
                self.refused(writer.write_policy(self.root, text), 'argument')
        self.assertEqual(self.walk()[1], set())
        self.assertEqual(writer.write_policy(self.root, 'a' * (1024 * 1024)).result, 'done')
        self.assertEqual(len(read(path)), 1024 * 1024)

    def test_a_root_out_of_form(self):
        """TASK-117 AC4: a root that is not a str, is empty, or names no existing folder gives "root" with nothing
        made."""
        for root in (None, 3, b'x', '', os.path.join(self.root, 'missing')):
            with self.subTest(root=root):
                self.refused(writer.write_policy(root, self.TEXT), 'root')
        self.assertEqual(self.walk(), (set(), set()))

    def test_a_patched_link_at_each_place(self):
        """TASK-117 AC4: os.path.islink patched to return True for the root, .aieos or the file's path gives "link"
        with no file written."""
        self.layout()
        places = (self.root, os.path.join(self.root, '.aieos'), os.path.join(self.root, '.aieos', 'project.yaml'))
        for place in places:
            with self.subTest(place=place):
                target = os.path.normcase(place)
                with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
                    self.refused(writer.write_policy(self.root, self.TEXT), 'link')
                self.assertEqual(self.walk()[1], set())

    def test_a_path_that_resolves_elsewhere(self):
        """TASK-117 AC4: a realpath that resolves the path elsewhere gives "link" with no file written."""
        self.layout()
        real = os.path.realpath
        with mock.patch.object(writer.os.path, 'realpath', side_effect=lambda p: real(p) + 'x'):
            self.refused(writer.write_policy(self.root, self.TEXT), 'link')
        self.assertEqual(self.walk()[1], set())

    def test_raises_give_unwritable(self):
        """TASK-117 AC4: a raise in the link check gives "unwritable" with nothing written; a raise in os.fsync gives
        "unwritable"; each finding names the exception's type only; no call raises."""
        self.layout()
        with mock.patch.object(writer.os.path, 'islink', side_effect=RuntimeError('a')):
            r = writer.write_policy(self.root, self.TEXT)
        self.refused(r, 'unwritable')
        self.assertEqual(r.findings, ('unwritable: RuntimeError',))
        self.assertEqual(self.walk()[1], set())
        with mock.patch.object(writer.os, 'fsync', side_effect=OSError('b')):
            r = writer.write_policy(self.root, self.TEXT)
        self.refused(r, 'unwritable')
        self.assertEqual(r.findings, ('unwritable: OSError',))

    def test_a_read_back_mismatch_leaves_the_file_and_gives_unwritable(self):
        """TASK-117 AC4: when the read-back (an open in 'rb') gives other bytes than were written, the file stays in
        place and the result is "unwritable" (the stand-in answers the 'rb' open with other bytes)."""
        path = self.layout()

        def stand_in(file, mode='r', *args, **kwargs):
            if mode == 'ab':
                return open(file, 'ab')
            return io.BytesIO(b'other bytes')

        with mock.patch.object(writer, 'open', stand_in, create=True):
            r = writer.write_policy(self.root, self.TEXT)
        self.refused(r, 'unwritable')
        self.assertEqual(read(path), self.TEXT.encode('utf-8'))

    def test_no_finding_holds_caller_text(self):
        """TASK-117 AC4: no finding holds the root's or the text's words, for a missing root, a bad text or a raise."""
        hostile = 'zz-HOSTILE-zz'
        self.layout()
        out = [writer.write_policy(os.path.join(self.root, hostile), self.TEXT),
               writer.write_policy(self.root, hostile + '\ud800')]
        with mock.patch.object(writer.os.path, 'islink', side_effect=OSError(hostile)):
            out.append(writer.write_policy(self.root, hostile))
        for r in out:
            with self.subTest(r=r):
                self.assertEqual(r.result, 'refused')
                self.assertNotIn(hostile, ' '.join(r.findings))

    def test_hostile_arguments_raise_nothing(self):
        """TASK-117 AC4: no exception escapes write_policy for arguments of any type."""
        for args in ((None, None), (3, 4), (b'x', b'y'), ([], {}), (self.root, object())):
            with self.subTest(args=repr(args)):
                self.assertEqual(writer.write_policy(*args).result, 'refused')

    def test_its_only_open_modes(self):
        """TASK-117 AC4: by ast, write_policy's open calls are exactly two, in the modes 'ab' and 'rb', each with two
        positional arguments; the names beginning _write_policy call no open."""
        tree = ast.parse(read(os.path.join(SRC, 'writer.py')).decode('utf-8'))
        mine = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)
                and (n.name == 'write_policy' or n.name.startswith('_write_policy'))}
        self.assertIn('write_policy', mine)
        for name, node in mine.items():
            calls = [c for c in ast.walk(node) if isinstance(c, ast.Call)
                     and ((isinstance(c.func, ast.Name) and c.func.id == 'open')
                          or (isinstance(c.func, ast.Attribute) and c.func.attr == 'open'))]
            if name != 'write_policy':
                self.assertEqual(calls, [], name)
                continue
            modes = []
            for c in calls:
                self.assertEqual((len(c.args), c.keywords), (2, []), ast.dump(c))
                self.assertIsInstance(c.args[1], ast.Constant)
                modes.append(c.args[1].value)
            self.assertEqual(modes, ['ab', 'rb'])

    def test_its_names_above_the_marker_and_no_new_import(self):
        """TASK-117 AC4: write_policy, the names beginning _write_policy and the _POLICY constants are defined above
        the TASK-066 marker, add no "finally:" below it, and writer.py's import names stay the base set (the character
        rule is a private copy; no import is added)."""
        text = read(os.path.join(SRC, 'writer.py')).decode('utf-8')
        head, part = text.split('# ---- the read-only lookup of the store (task TASK-066) ----', 1)
        self.assertIn('def write_policy(', head)
        self.assertNotIn('def write_policy(', part)
        self.assertIn('\n_POLICY', head)
        self.assertEqual(part.count('finally:'), 2)
        tree = ast.parse(text)
        imports = set()
        for n in tree.body:
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                imports.update((a.asname or a.name).split('.')[0] for a in n.names)
        self.assertEqual(imports, {'datetime', 'eventlog', 'hashlib', 'os', 're', 'secrets', 'sqlite3'})

    def test_the_docstring(self):
        """TASK-117 AC4: writer.py's module docstring keeps "touches exactly two files" and names write_policy,
        TASK-117, "create-only" and "'ab'"."""
        doc = ' '.join(writer.__doc__.split())
        for phrase in ('touches exactly two files', 'write_policy', 'TASK-117', 'create-only', "'ab'"):
            self.assertIn(phrase, doc)

    def test_every_test_of_this_class_names_its_criteria(self):
        """TASK-117 AC4: every test of this class names "TASK-117 AC4" in its own docstring."""
        names = unittest.TestLoader().getTestCaseNames(type(self))
        self.assertGreater(len(names), 10)
        for name in names:
            self.assertIn('TASK-117 AC4', getattr(type(self), name).__doc__ or '', name)


class TASK374ReplacePolicy(unittest.TestCase):
    """writer.replace_policy over real temporary folders (task TASK-374 AC4)."""

    OLD = 'adapters:\n# caf' + chr(0xe9) + '\n'
    TEXT = 'granted_work: [drafting]\nadapters:\n'
    VALUE = '.aieos/project.yaml'

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self.root, '.aieos', 'project.yaml')

    def made(self):
        """Make the layout and the old policy file; give the SHA-256 of its bytes."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        self.assertEqual(writer.write_policy(self.root, self.OLD).result, 'done')
        return hashlib.sha256(self.OLD.encode('utf-8')).hexdigest()

    def refused(self, r, reason, kept=True):
        self.assertIsInstance(r, writer.StoreResult)
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', reason, 1), r)
        self.assertTrue(r.findings[0].startswith(reason + ': '), r.findings)
        if kept:
            self.assertEqual(read(self.path), self.OLD.encode('utf-8'))

    def files(self):
        return sorted(os.path.join(here, leaf) for here, _, leaves in os.walk(self.root) for leaf in leaves)

    def test_it_replaces_the_bytes_of_the_one_file(self):
        """TASK-374 AC4: with the SHA-256 of the bytes there, the file holds exactly the new text's bytes, longer or
        shorter, and no other file is made."""
        old = self.made()
        before = self.files()
        for text in (self.TEXT * 9, 'a'):
            r = writer.replace_policy(self.root, old, text)
            self.assertEqual((r.result, r.reason, r.findings, r.value), ('done', None, (), self.VALUE))
            self.assertEqual(read(self.path), text.encode('utf-8'))
            old = hashlib.sha256(text.encode('utf-8')).hexdigest()
        self.assertEqual(self.files(), before)

    def test_another_content_is_refused(self):
        """TASK-374 AC4: a SHA-256 of other bytes gives "changed" with the file as it was."""
        self.made()
        for other in ('0' * 64, hashlib.sha256(self.TEXT.encode('utf-8')).hexdigest()):
            self.refused(writer.replace_policy(self.root, other, self.TEXT), 'changed')

    def test_a_file_that_grew_after_the_read_is_refused(self):
        """TASK-374 AC4: a size in the append handle other than that of the bytes read gives "changed" and keeps every
        byte."""
        old = self.made()

        def stand_in(file, mode='r', *args, **kwargs):
            if mode == 'rb':
                return open(file, 'rb')
            with open(file, 'ab') as f:
                f.write(b'x')
            return open(file, 'ab')

        with mock.patch.object(writer, 'open', stand_in, create=True):
            self.refused(writer.replace_policy(self.root, old, self.TEXT), 'changed', kept=False)
        self.assertEqual(read(self.path), self.OLD.encode('utf-8') + b'x')

    def test_nothing_to_replace(self):
        """TASK-374 AC4: no root, no project-state folder, no file or a folder in the file's place is refused and
        nothing is made."""
        sha = '0' * 64
        self.refused(writer.replace_policy(os.path.join(self.root, 'no'), sha, self.TEXT), 'root', kept=False)
        self.refused(writer.replace_policy(self.root, sha, self.TEXT), 'layout', kept=False)
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        self.refused(writer.replace_policy(self.root, sha, self.TEXT), 'absent', kept=False)
        self.assertEqual(self.files(), [])
        with mock.patch.object(writer, '_POLICY_FILE', 'tasks'):  # a folder that init_layout made stands there
            self.refused(writer.replace_policy(self.root, sha, self.TEXT), 'absent', kept=False)
        self.assertEqual(self.files(), [])

    def test_arguments_out_of_form(self):
        """TASK-374 AC4: a hash that is not 64 lowercase hex digits, and a text out of write_policy's form, give
        "argument" with the file as it was."""
        old = self.made()
        for sha in (None, 7, '', old[:-1], old + '\n', old.upper() + 'A', 'A' * 64, 'g' * 64,
                    old.encode('ascii')):
            with self.subTest(sha=sha):
                self.refused(writer.replace_policy(self.root, sha, self.TEXT), 'argument')
        for text in ('', None, b'x', '\ud800', 'a\rb', 'a\tb', 'a' + chr(0xfeff), 'a' * (1024 * 1024 + 1)):
            with self.subTest(text=repr(text)[:20]):
                self.refused(writer.replace_policy(self.root, old, text), 'argument')

    def test_a_link_is_refused(self):
        """TASK-374 AC4: os.path.islink true for the root, the folder or the file, and a path that resolves elsewhere,
        give "link" with the file as it was."""
        old = self.made()
        for place in (self.root, os.path.dirname(self.path), self.path):
            target = os.path.normcase(place)
            with mock.patch.object(writer.os.path, 'islink', side_effect=lambda p: os.path.normcase(p) == target):
                self.refused(writer.replace_policy(self.root, old, self.TEXT), 'link')
        real = os.path.realpath
        with mock.patch.object(writer.os.path, 'realpath', side_effect=lambda p: real(p) + 'x'):
            self.refused(writer.replace_policy(self.root, old, self.TEXT), 'link')

    def test_a_cut_after_the_file_was_emptied(self):
        """TASK-374 AC4: a stop after the file was emptied and before the new bytes leaves an empty file, whose own
        SHA-256 lets the next call write; a raise in os.fsync gives "unwritable"; no exception escapes."""
        old = self.made()

        class Cut:
            def __init__(self, f):
                self.f = f

            def __enter__(self):
                return self

            def __exit__(self, *a):
                self.f.close()

            def __getattr__(self, name):
                return getattr(self.f, name)

            def write(self, data):
                raise OSError('cut')

        def stand_in(file, mode='r', *args, **kwargs):
            return open(file, 'rb') if mode == 'rb' else Cut(open(file, 'ab'))

        with mock.patch.object(writer, 'open', stand_in, create=True):
            r = writer.replace_policy(self.root, old, self.TEXT)
        self.refused(r, 'unwritable', kept=False)
        self.assertEqual((r.findings, read(self.path)), (('unwritable: OSError',), b''))
        with mock.patch.object(writer.os, 'fsync', side_effect=OSError('b')):
            r = writer.replace_policy(self.root, hashlib.sha256(b'').hexdigest(), self.TEXT)
        self.refused(r, 'unwritable', kept=False)
        now = hashlib.sha256(read(self.path)).hexdigest()
        self.assertEqual(writer.replace_policy(self.root, now, self.TEXT).result, 'done')

    def test_a_read_back_mismatch(self):
        """TASK-374 AC4: a read-back that gives other bytes than were written gives "unwritable"."""
        old = self.made()
        seen = []

        def stand_in(file, mode='r', *args, **kwargs):
            seen.append(mode)
            return io.BytesIO(b'other') if len(seen) == 3 else open(file, 'rb') if mode == 'rb' else open(file, 'ab')

        with mock.patch.object(writer, 'open', stand_in, create=True):
            self.refused(writer.replace_policy(self.root, old, self.TEXT), 'unwritable', kept=False)
        self.assertEqual(seen, ['rb', 'ab', 'rb'])

    def test_it_is_the_only_function_that_empties_a_file(self):
        """TASK-374 AC4: by ast, truncate is called once in writer.py, in replace_policy, with the constant 0; the
        function takes no path; the module docstring names it."""
        tree = ast.parse(read(os.path.join(SRC, 'writer.py')).decode('utf-8'))
        calls = [(fn.name, ast.dump(c.args[0])) for fn in tree.body if isinstance(fn, ast.FunctionDef)
                 for c in ast.walk(fn) if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                 and c.func.attr == 'truncate']
        self.assertEqual(calls, [('replace_policy', ast.dump(ast.Constant(0)))])
        self.assertEqual(sum(isinstance(n, ast.Attribute) and n.attr == 'truncate' for n in ast.walk(tree)), 1)
        fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'replace_policy')
        self.assertEqual([a.arg for a in fn.args.args], ['root', 'old_sha256', 'text'])
        for phrase in ('TASK-374', 'replace_policy', 'not atomic'):
            self.assertIn(phrase, ' '.join(writer.__doc__.split()))


# ---- task TASK-161: the guarded append ----

NOTE = {'record_id': 'note-1', 'fact_kind': 'claim', 'source_class': 'decision_agent', 'recorder': REC,
        'subject': 'INT-001', 'evidence_type': 'intent', 'text': 'a made-up intent', 'decision_ref': 'D-1'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


class TASK161GuardedAppend(Case):

    def append(self, event_id='ev-d', expected=None, task=TASK):
        return writer.append_event(self.root, 'task.drafted', DRAFTED, event_id, T0, REC, task_id=task,
                                   expected_log_sha256=expected)

    def note(self, event_id='ev-n', expected=None):
        return writer.append_event(self.root, 'record.added', NOTE, event_id, T0, REC, expected_log_sha256=expected)

    def log(self):
        return writer.read_log(self.root)

    def lock_is_held(self):
        con = sqlite3.connect(writer.store_path(self.root), timeout=0, isolation_level=None)
        try:
            try:
                con.execute('BEGIN IMMEDIATE')
            except sqlite3.OperationalError:
                return True
            con.execute('ROLLBACK')
            return False
        finally:
            con.close()

    def assert_raises_exactly(self, kind, words, call):
        with self.assertRaises(kind) as caught:
            call()
        self.assertIs(type(caught.exception), kind)
        self.assertIn(words, str(caught.exception))

    def pinned_run(self):
        """The calls of the pinned run over a store; returns each result as a tuple."""
        out = []

        def call(*args, **kwargs):
            r = writer.append_event(self.root, *args, **kwargs)
            refusal = None if r.refusal is None else (r.refusal.result, r.refusal.seq)
            out.append((r.result, r.reason, r.seq, refusal))
        self.store()
        self.session()
        call('record.added', NOTE, 'ev-n', T0, REC)
        call('task.drafted', DRAFTED, 'ev-d', T0, REC, task_id=TASK)
        token = self.grant().value['fencing_token']
        wrong = dict(token, counter=token['counter'] + 1)
        call('task.submitted', SUBMITTED, 'ev-bad', T0, REC, task_id=TASK, fencing_token=wrong)
        call('task.drafted', DRAFTED, 'ev-d', T0, REC, task_id=TASK)
        call('task.submitted', SUBMITTED, 'ev-s', T0, REC, task_id=TASK, fencing_token=token)
        call('task.drafted', {'contract_version': 'x'}, 'ev-x', T0, REC, task_id=TASK)
        return out

    def pinned_run_without_a_store(self):
        """The calls of the pinned run without a store; returns each result as a tuple."""
        first = writer.append_event(self.root, 'record.added', NOTE, 'ev-n', T0, REC)
        second = writer.append_event(self.root, 'task.drafted', DRAFTED, 'ev-d', T0, REC, task_id=TASK)
        return [(first.result, first.seq), (second.result, second.seq)]

    def test_unguarded_results_and_bytes_over_a_store_are_the_base_ones(self):
        """TASK-161 AC5: over a present store that no one else holds, an event that names no task, a task event, a fence
        refusal, a duplicate, a submission under the lease and a refused event give the results and the log bytes that
        the base commit's writer gave (literals computed from the base, not from this code)."""
        self.assertEqual(self.pinned_run(), [('appended', None, 1, None), ('appended', None, 2, None), ('refused', 'fence', None, ('appended', 3)), ('duplicate', None, 2, None), ('appended', None, 4, None), ('refused', 'event', None, None)])
        self.assertEqual(self.log(), b'{"appended_at":"2026-10-11T12:00:00Z","event_id":"ev-n","payload":{"decision_ref":"D-1","evidence_type":"intent","fact_kind":"claim","record_id":"note-1","recorder":"aieos-core","source_class":"decision_agent","subject":"INT-001","text":"a made-up intent"},"seq":1,"type":"record.added"}\n{"appended_at":"2026-10-11T12:00:00Z","event_id":"ev-d","payload":{"contract_hash":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","contract_version":"v1"},"seq":2,"task_id":"TASK-016","type":"task.drafted"}\n{"appended_at":"2026-10-11T12:00:00Z","event_id":"91f4a3b42be93de26143da6f5e596c742452774716db8d71d790500faa336bc1","payload":{"evidence_type":"refused_submission","fact_kind":"observation","outcome":"fail","record_id":"2b984a6baa48ff889a70758e58f8319412ed16914e855fec2150b5846ee10ec3","recorder":"aieos-core","refers_to":"ev-bad","source_class":"deterministic_tool_local","subject":"TASK-016"},"seq":3,"task_id":"TASK-016","type":"record.added"}\n{"appended_at":"2026-10-11T12:00:00Z","event_id":"ev-s","fencing_token":{"counter":1,"epoch":"epoch-1"},"payload":{"commit":"fedcba9876543210fedcba9876543210fedcba98","compensating":false},"seq":4,"task_id":"TASK-016","type":"task.submitted"}\n')

    def test_unguarded_results_and_bytes_without_a_store_are_the_base_ones(self):
        """TASK-161 AC5: without a store, an event that names no task and a task event give the base's results and log
        bytes, and no store is made."""
        self.assertEqual(self.pinned_run_without_a_store(), [('appended', 1), ('appended', 2)])
        self.assertEqual(self.log(), b'{"appended_at":"2026-10-11T12:00:00Z","event_id":"ev-n","payload":{"decision_ref":"D-1","evidence_type":"intent","fact_kind":"claim","record_id":"note-1","recorder":"aieos-core","source_class":"decision_agent","subject":"INT-001","text":"a made-up intent"},"seq":1,"type":"record.added"}\n{"appended_at":"2026-10-11T12:00:00Z","event_id":"ev-d","payload":{"contract_hash":"0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef","contract_version":"v1"},"seq":2,"task_id":"TASK-016","type":"task.drafted"}\n')
        self.assertEqual(files_under(self.root), ['.aieos/events.jsonl'])

    def test_an_expected_hash_out_of_form_raises_before_anything(self):
        """TASK-161 AC2: an int, bytes, a short text, upper case, a non-hex letter, an empty text and a hash with a line
        feed raise ValueError before anything is created; a root or recorder out of form is refused first."""
        for bad in (7, b'a' * 64, 'a' * 63, 'A' * 64, 'g' * 64, '', 'a' * 64 + '\n'):
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, 'expected_log_sha256'):
                    self.append(expected=bad)
        with self.assertRaisesRegex(ValueError, 'recorder'):
            writer.append_event(self.root, 'task.drafted', DRAFTED, 'ev-1', T0, '', expected_log_sha256=7)
        with self.assertRaisesRegex(ValueError, 'root'):
            writer.append_event(os.path.join(self.root, 'absent'), 'task.drafted', DRAFTED, 'ev-1', T0, REC,
                                expected_log_sha256=7)
        self.assertEqual(os.listdir(self.root), [])

    def test_the_expected_hash_is_not_passed_to_eventlog(self):
        """TASK-161 AC2: eventlog.append is given no argument for the expected hash."""
        self.store()
        real = eventlog.append
        seen = []

        def recording(*args, **kwargs):
            seen.append((args, kwargs))
            return real(*args, **kwargs)
        with mock.patch.object(writer.eventlog, 'append', recording):
            self.assertEqual(self.append(expected=digest(b'')).result, 'appended')
        self.assertEqual(len(seen), 1)
        self.assertNotIn('expected_log_sha256', seen[0][1])
        self.assertNotIn(digest(b''), seen[0][0])

    def test_a_guard_without_a_store_is_refused_and_creates_nothing(self):
        """TASK-161 AC4: with no store, a guarded call is "nostore" with no seq, line or refusal and one finding, and no
        project-state directory is made."""
        r = self.append(expected=digest(b''))
        self.assertIs(type(r), writer.WriteResult)
        self.assertEqual((r.result, r.reason, r.seq, r.line, r.refusal), ('refused', 'nostore', None, None, None))
        self.assertEqual(len(r.findings), 1)
        self.assertIs(type(r.findings[0]), str)
        self.assertEqual(os.listdir(self.root), [])

    def test_a_changed_log_is_refused_before_eventlog_is_asked(self):
        """TASK-161 AC4 and TASK-161 AC7: a log changed between the caller's read and the append gives "changed", with
        no seq, line or refusal and one finding; eventlog.append is not called and nothing is written."""
        self.store()
        self.append('ev-1')
        stale = digest(self.log())
        self.append('ev-2')
        before = self.log()
        with mock.patch.object(writer.eventlog, 'append', side_effect=AssertionError('asked')):
            r = self.append('ev-3', expected=stale)
        self.assertEqual((r.result, r.reason, r.seq, r.line, r.refusal), ('refused', 'changed', None, None, None))
        self.assertEqual(len(r.findings), 1)
        self.assertIs(type(r.findings[0]), str)
        self.assertEqual(self.log(), before)
        self.assertFalse(self.lock_is_held())

    def test_an_absent_log_has_the_hash_of_empty_bytes(self):
        """TASK-161 AC4: with a store and no log, another hash is "changed" and makes no log; the hash of b"" appends."""
        self.store()
        r = self.append(expected=H64)
        self.assertEqual(r.reason, 'changed')
        self.assertFalse(os.path.exists(writer.log_path(self.root)))
        r = self.append(expected=digest(b''))
        self.assertEqual((r.result, r.seq), ('appended', 1))

    def test_a_duplicate_over_a_changed_log_is_changed(self):
        """TASK-161 AC4: a repeated event with a stale hash is "changed"; with the fresh hash it is "duplicate"."""
        self.store()
        self.append('ev-1')
        stale = digest(b'')
        r = self.append('ev-1', expected=stale)
        self.assertEqual((r.result, r.reason, r.seq), ('refused', 'changed', None))
        r = self.append('ev-1', expected=digest(self.log()))
        self.assertEqual((r.result, r.seq), ('duplicate', 1))

    def test_a_changed_log_gets_no_fence_record(self):
        """TASK-161 AC4 and TASK-161 AC7: a submission with a wrong token and a stale hash is "changed" and no fence
        record is written; with the fresh hash it is refused by the fence and recorded, as unguarded."""
        self.store()
        self.session()
        token = self.grant().value['fencing_token']
        wrong = dict(token, counter=token['counter'] + 1)

        def submit(expected):
            return writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-s', T0, REC, task_id=TASK,
                                       fencing_token=wrong, expected_log_sha256=expected)
        r = submit(H64)
        self.assertEqual((r.reason, r.refusal), ('changed', None))
        self.assertEqual(self.log(), b'')
        r = submit(digest(b''))
        self.assertEqual((r.reason, r.refusal.result), ('fence', 'appended'))

    def test_two_guarded_appends_in_sequence(self):
        """TASK-161 AC7: the second expected hash is the SHA-256 of the first log bytes followed by the first line."""
        self.store()
        self.append('ev-1')
        first_log = self.log()
        one = self.append('ev-2', expected=digest(first_log))
        self.assertEqual((one.result, one.seq), ('appended', 2))
        two = self.append('ev-3', expected=digest(first_log + one.line))
        self.assertEqual((two.result, two.seq), ('appended', 3))
        self.assertEqual(self.log(), first_log + one.line + two.line)

    def test_a_guarded_task_append_under_a_live_lease(self):
        """TASK-161 AC7: a guarded submission under the live lease is appended."""
        self.store()
        self.session()
        token = self.grant().value['fencing_token']
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-s', T0, REC, task_id=TASK,
                                fencing_token=token, expected_log_sha256=digest(b''))
        self.assertEqual((r.result, r.refusal), ('appended', None))

    def test_one_connection_with_the_stated_arguments(self):
        """TASK-161 AC3: a call over a present store opens one connection, on the store's URI in "rw" mode, with uri
        True, APPEND_LOCK_TIMEOUT read at call time and isolation_level None; the constant is 30.0."""
        self.assertEqual(writer.APPEND_LOCK_TIMEOUT, 30.0)
        self.store()
        real = sqlite3.connect
        seen = []

        def recording(*args, **kwargs):
            seen.append((args, kwargs))
            return real(*args, **kwargs)
        uri = writer._store_uri(os.path.abspath(writer.store_path(self.root)), os.sep, os.altsep)
        self.assertTrue(uri.endswith('?mode=ro'))
        with mock.patch.object(writer.sqlite3, 'connect', recording):
            self.append('ev-1')
            with mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.25):
                self.note()
        self.assertEqual([a for a, _ in seen], [(uri[:-len('?mode=ro')] + '?mode=rw',)] * 2)
        self.assertEqual([k for _, k in seen], [{'uri': True, 'timeout': 30.0, 'isolation_level': None},
                                                {'uri': True, 'timeout': 0.25, 'isolation_level': None}])

    def test_the_lock_is_held_from_before_the_read_until_after_the_last_append(self):
        """TASK-161 AC3 and TASK-161 AC7: in a call refused by the fence (two decisions of eventlog.append and the
        record's line), before and after every log read, decision and line append another connection cannot take the
        write lock; after the call it can."""
        self.store()
        held = []

        def probed(name, real):
            def call(*args, **kwargs):
                held.append((name, self.lock_is_held()))
                out = real(*args, **kwargs)
                held.append((name, self.lock_is_held()))
                return out
            return call
        with mock.patch.object(writer, '_read_log', probed('read', writer._read_log)), \
                mock.patch.object(writer, '_append_line', probed('line', writer._append_line)), \
                mock.patch.object(writer.eventlog, 'append', probed('decide', eventlog.append)):
            r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-s', T0, REC, task_id=TASK,
                                    fencing_token={'epoch': 'epoch-1', 'counter': 9})
        self.assertEqual((r.reason, r.refusal.result), ('fence', 'appended'))
        self.assertEqual({name for name, _ in held}, {'read', 'line', 'decide'})
        self.assertEqual({h for _, h in held}, {True})
        self.assertFalse(self.lock_is_held())

    def test_a_raise_under_the_lock_releases_it(self):
        """TASK-161 AC3: when eventlog.append raises, the lock is released and nothing is written."""
        self.store()
        with mock.patch.object(writer.eventlog, 'append', side_effect=KeyError('made up')):
            with self.assertRaises(KeyError):
                self.append()
        self.assertFalse(self.lock_is_held())
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_a_store_of_another_form(self):
        """TASK-161 AC3: on a store without the reads table a task event raises ValueError, also when the log has
        changed, and writes nothing; an event that names no task is appended."""
        self.store()
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('DROP TABLE reads')
        finally:
            con.close()
        for expected in (None, H64):
            with self.subTest(expected=expected):
                with self.assertRaises(ValueError):
                    self.append(expected=expected)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))
        self.assertFalse(self.lock_is_held())
        self.assertEqual(self.note().result, 'appended')

    def test_a_held_write_lock_raises_and_writes_nothing(self):
        """TASK-161 AC6: while another connection of this process holds BEGIN IMMEDIATE, a task event, an event that
        names no task and a guarded call wait and raise sqlite3.OperationalError "database is locked" and write
        nothing; session_lease answers as before; afterwards the call appends."""
        self.store()
        self.session()
        lease = self.grant().value
        con = sqlite3.connect(writer.store_path(self.root), isolation_level=None)
        try:
            con.execute('BEGIN IMMEDIATE')
            with mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.2):
                for call in (self.append, self.note, lambda: self.append(expected=digest(b''))):
                    self.assert_raises_exactly(sqlite3.OperationalError, 'database is locked', call)
            answer = writer.session_lease(self.root, 's-1', T0)
            self.assertEqual((answer.reason, answer.value), ('tied', lease))
            con.execute('ROLLBACK')
        finally:
            con.close()
        self.assertFalse(os.path.exists(writer.log_path(self.root)))
        self.assertEqual(self.append().result, 'appended')

    def test_a_call_inside_a_call_waits_and_raises(self):
        """TASK-161 AC6: a second append made while the first holds the lock raises "database is locked"; the first
        writes nothing here, since the raise passes through it."""
        self.store()

        def nested(*args, **kwargs):
            return self.note()
        with mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.2), \
                mock.patch.object(writer.eventlog, 'append', nested):
            self.assert_raises_exactly(sqlite3.OperationalError, 'database is locked', self.append)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))
        self.assertFalse(self.lock_is_held())

    def test_a_folder_at_the_store_path(self):
        """TASK-161 AC6: a folder at the store path raises sqlite3.OperationalError "unable to open database file", and
        no project-state directory is made."""
        with tempfile.TemporaryDirectory() as folder:
            with mock.patch.object(writer, 'store_path', lambda root: folder):
                for call in (self.append, self.note, lambda: self.append(expected=digest(b''))):
                    self.assert_raises_exactly(sqlite3.OperationalError, 'unable to open database file', call)
        self.assertEqual(os.listdir(self.root), [])

    def test_a_file_that_is_not_a_database(self):
        """TASK-161 AC6: a store file that is not a database raises sqlite3.DatabaseError "file is not a database" and
        writes nothing."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        with open(writer.store_path(self.root), 'ab') as f:
            f.write(b'this is not a database\n' * 100)
        for call in (self.append, self.note):
            self.assert_raises_exactly(sqlite3.DatabaseError, 'file is not a database', call)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_a_store_that_cannot_be_written(self):
        """TASK-161 AC6: over a store opened read-only, on which BEGIN IMMEDIATE passes, the statement that changes no
        row raises sqlite3.OperationalError "attempt to write a readonly database" and nothing is written."""
        self.store()
        real = sqlite3.connect

        def read_only(database, *args, **kwargs):
            self.assertTrue(database.endswith('?mode=rw'), database)
            return real(database[:-len('?mode=rw')] + '?mode=ro', *args, **kwargs)
        with mock.patch.object(writer.sqlite3, 'connect', read_only):
            for call in (self.append, self.note):
                self.assert_raises_exactly(sqlite3.OperationalError, 'attempt to write a readonly database', call)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_an_empty_store_file(self):
        """TASK-161 AC6: on an empty store file an event that names no task raises sqlite3.OperationalError "no such
        table: store" and a task event raises ValueError, as before; nothing is written."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        with open(writer.store_path(self.root), 'ab'):
            pass
        self.assert_raises_exactly(sqlite3.OperationalError, 'no such table: store', self.note)
        with self.assertRaises(ValueError):
            self.append()
        self.assertEqual(read(writer.store_path(self.root)), b'')
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_a_task_id_out_of_form_counts_as_no_task(self):
        """TASK-161 AC3 and TASK-161 AC6: a task_id out of the writer's form gets no table check; on an empty store
        file the call raises sqlite3.OperationalError "no such table: store" at the statement that changes no row, and
        writes nothing."""
        self.assertEqual(writer.init_layout(self.root).result, 'done')
        with open(writer.store_path(self.root), 'ab'):
            pass
        self.assert_raises_exactly(sqlite3.OperationalError, 'no such table: store',
                                   lambda: self.append(task='task-1'))
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_the_transaction_ends_in_rollback_and_the_connection_is_closed(self):
        """TASK-161 AC3: after an append and after a raise of eventlog.append the transaction ends in ROLLBACK, never
        COMMIT, and the connection is closed; when BEGIN IMMEDIATE fails the connection is closed too."""
        self.store()
        real = sqlite3.connect
        seen = []

        class Recorded:
            def __init__(self, con):
                self.con = con

            def execute(self, sql, *args):
                seen.append(sql.split()[0])
                return self.con.execute(sql, *args)

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def close(self):
                seen.append('close')
                self.con.close()

        def recorded(*args, **kwargs):
            return Recorded(real(*args, **kwargs))
        with mock.patch.object(writer.sqlite3, 'connect', recorded):
            self.assertEqual(self.append('ev-1').result, 'appended')
        self.assertEqual((seen[0], seen[-2:]), ('BEGIN', ['ROLLBACK', 'close']))
        self.assertNotIn('COMMIT', seen)
        del seen[:]
        with mock.patch.object(writer.sqlite3, 'connect', recorded), \
                mock.patch.object(writer.eventlog, 'append', side_effect=KeyError('made up')):
            with self.assertRaises(KeyError):
                self.append('ev-2')
        self.assertEqual(seen[-2:], ['ROLLBACK', 'close'])
        self.assertNotIn('COMMIT', seen)
        holder = real(writer.store_path(self.root), isolation_level=None)
        try:
            holder.execute('BEGIN IMMEDIATE')
            del seen[:]
            with mock.patch.object(writer.sqlite3, 'connect', recorded), \
                    mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.2):
                self.assert_raises_exactly(sqlite3.OperationalError, 'database is locked', self.append)
            self.assertEqual(seen, ['BEGIN', 'close'])
            holder.execute('ROLLBACK')
        finally:
            holder.close()

    def test_a_path_the_uri_refuses(self):
        """TASK-161 AC6: a ValueError of _store_uri passes unchanged and nothing is written."""
        self.store()
        with mock.patch.object(writer, '_store_uri', side_effect=ValueError('made up refusal')):
            for call in (self.append, self.note):
                self.assert_raises_exactly(ValueError, 'made up refusal', call)
        self.assertFalse(os.path.exists(writer.log_path(self.root)))

    def test_the_store_and_its_folder_are_unchanged(self):
        """TASK-161 AC7: after an unguarded and after a guarded append on a store with no hot journal, the store's bytes
        are the same and no journal or WAL file is beside it."""
        self.store()
        path = writer.store_path(self.root)
        before = read(path)
        for expected in (None, 'fresh'):
            with self.subTest(expected=expected):
                value = None if expected is None else digest(self.log())
                r = self.append('ev-%s' % expected, expected=value)
                self.assertEqual(r.result, 'appended')
                self.assertEqual(read(path), before)
                self.assertEqual(os.listdir(os.path.dirname(path)), ['state.sqlite'])

    def test_the_docstrings_say_what_is_true(self):
        """TASK-161 AC1: the docstrings of append_event and of the module name the lock, the new waits and raises, the
        guard's two refusals and what is not excluded."""
        doc = ' '.join(writer.append_event.__doc__.split())
        for words in ('TASK-161', 'os.path.lexists', 'BEGIN IMMEDIATE', 'APPEND_LOCK_TIMEOUT', 'database is locked',
                      'hot journal', 'sqlite3.DatabaseError', '"nostore"', '"changed"', 'is not excluded',
                      'A root without a store takes no lock'):
            with self.subTest(words=words):
                self.assertIn(words, doc)
        module = ' '.join(writer.__doc__.split())
        self.assertIn('From task TASK-161, ``append_event`` holds a present store\'s write lock', module)

    def test_every_test_of_this_class_names_its_criteria(self):
        """TASK-161 AC7: every test of this class names a criterion of TASK-161 in its own docstring."""
        names = unittest.TestLoader().getTestCaseNames(type(self))
        self.assertGreater(len(names), 20)
        for name in names:
            self.assertIn('TASK-161 AC', getattr(type(self), name).__doc__ or '', name)


class TASK290Submissions(ReadsCase):
    """Task TASK-290 (DEF-0214; specification 1 revision 6 section 8; specification 2 revision 32 section 3): the
    submissions table, record_submission, held_submissions and the migration of the three-table and four-table forms,
    over real stores."""

    COMMIT = 'c' * 40

    def record(self, lease=None, commit=None, task='TASK-067', token=None, now=T0):
        token = lease['fencing_token'] if token is None else token
        return writer.record_submission(self.root, self.COMMIT if commit is None else commit, task, token, now)

    def submission_rows(self):
        return self.sql('SELECT task_id, fencing_epoch, fencing_counter, commit_id, recorded_at FROM submissions '
                        'ORDER BY rowid')

    def test_a_row_is_recorded_under_the_held_lease(self):
        """TASK-290: under a held lease with exactly the given token and an expiry after now, record_submission gives
        "done", "recorded", the row in recovery.reconcile's form, and the table holds that one row with now as
        recorded_at."""
        lease = self.tied()
        r = self.record(lease)
        self.assertEqual((r.result, r.reason, r.findings), ('done', 'recorded', ()))
        self.assertEqual(r.value, {'commit': self.COMMIT, 'task_id': 'TASK-067',
                                   'fencing_token': lease['fencing_token']})
        self.assertEqual(self.submission_rows(), [('TASK-067', 'epoch-1', 1, self.COMMIT, '2026-10-11T12:00:00Z')])

    def test_the_same_row_again_changes_nothing(self):
        """TASK-290: recording the same commit, task and token again gives "done", "unchanged", and the store's rows
        are the same by a dump; a later time does not change recorded_at."""
        lease = self.tied()
        self.assertEqual(self.record(lease).reason, 'recorded')
        before = self.dump()
        r = self.record(lease, now=T0 + datetime.timedelta(minutes=5))
        self.assertEqual((r.result, r.reason), ('done', 'unchanged'))
        self.assertEqual(r.value['commit'], self.COMMIT)
        self.assertEqual(self.dump(), before)

    def test_no_lease_records_no_row(self):
        """TASK-290: with no lease on the task, or with no store at all (none is created), record_submission gives
        "refused", "lease", one finding, and no row."""
        self.store()
        self.session()
        r = self.record(token={'epoch': 'epoch-1', 'counter': 1})
        self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', 'lease', 1))
        self.assertTrue(r.findings[0].startswith('lease: '))
        self.assertEqual(self.submission_rows(), [])
        with tempfile.TemporaryDirectory() as empty:
            r = writer.record_submission(empty, self.COMMIT, 'TASK-067', {'epoch': 'e', 'counter': 1}, T0)
            self.assertEqual((r.result, r.reason), ('refused', 'lease'))
            self.assertEqual(files_under(empty), [])

    def test_another_token_records_no_row(self):
        """TASK-290: a token with another counter or another epoch than the held lease's gives "refused", "lease",
        and no row; the lease of another task does not count."""
        lease = self.tied()
        for token in (dict(lease['fencing_token'], counter=2), dict(lease['fencing_token'], epoch='epoch-2')):
            with self.subTest(token=token):
                self.assertEqual(self.record(token=token).reason, 'lease')
        self.assertEqual(self.record(lease, task='TASK-068').reason, 'lease')
        self.assertEqual(self.submission_rows(), [])

    def test_an_expired_lease_records_no_row(self):
        """TASK-290: a lease whose expiry is at or before now, one the store has not expired, gives "refused", "lease",
        and no row; one second before its expiry the row is recorded."""
        lease = self.tied()
        for now in (T0 + H1, T0 + H1 + datetime.timedelta(seconds=1)):
            with self.subTest(now=now):
                self.assertEqual(self.record(lease, now=now).reason, 'lease')
        self.assertEqual(self.submission_rows(), [])
        self.assertEqual(self.record(lease, now=T0 + H1 - datetime.timedelta(seconds=1)).reason, 'recorded')

    def test_a_row_of_the_commit_under_another_task_or_token_is_refused(self):
        """TASK-290: once the commit's row is recorded, recording it under the same task with a new lease's token, or
        under another task's held lease, gives "refused", "conflict", one finding, and the rows unchanged by a dump."""
        lease = self.tied()
        self.assertEqual(self.record(lease).reason, 'recorded')
        self.assertEqual(writer.release_lease_token(self.root, 'TASK-067', lease['fencing_token']).result, 'done')
        second = self.grant(task='TASK-067').value
        other = self.grant(task='TASK-068').value
        before = self.dump()
        for task, held in (('TASK-067', second), ('TASK-068', other)):
            with self.subTest(task=task):
                r = self.record(held, task=task)
                self.assertEqual((r.result, r.reason, len(r.findings)), ('refused', 'conflict', 1))
                self.assertTrue(r.findings[0].startswith('conflict: '))
        self.assertEqual(self.dump(), before)

    def test_arguments_out_of_form_raise_before_the_store(self):
        """TASK-290: a commit id, a task id, a token or a time out of form raises ValueError before the store is
        looked at; nothing is created."""
        with tempfile.TemporaryDirectory() as empty:
            good = (empty, self.COMMIT, 'TASK-067', {'epoch': 'e', 'counter': 1}, T0)
            for i, bad in ((1, 'C' * 40), (1, 'c' * 39), (1, None), (2, 'task-1'), (3, {'epoch': 'e'}),
                           (3, {'epoch': '', 'counter': 1}), (3, {'epoch': 'e', 'counter': True}),
                           (4, T0.replace(tzinfo=None)), (4, T0.replace(microsecond=5))):
                args = list(good)
                args[i] = bad
                with self.subTest(i=i, bad=bad):
                    with self.assertRaises(ValueError):
                        writer.record_submission(*args)
            self.assertEqual(files_under(empty), [])

    def test_a_raising_insert_is_rolled_back(self):
        """TASK-290: an sqlite3 error at the row's INSERT (a stand-in connection) raises from record_submission and
        leaves the store's rows unchanged by a dump; a store of another form raises ValueError."""
        lease = self.tied()
        before = self.dump()
        real = writer._connect

        class Wrap:
            def __init__(self, con):
                self.con = con

            def execute(self, s, *a):
                if s.startswith('INSERT INTO submissions'):
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
        with mock.patch.object(writer, '_connect', lambda path: Wrap(real(path))):
            with self.assertRaises(sqlite3.OperationalError):
                self.record(lease)
        self.assertEqual(self.dump(), before)
        self.sql('DROP TABLE submissions')
        with self.assertRaises(ValueError):
            self.record(lease)

    def test_held_submissions(self):
        """TASK-290: held_submissions gives the rows in recovery.reconcile's form in commit id order, [] for a store
        with none and for a root with no store (none is created), and raises on a store of another form."""
        lease = self.tied()
        self.assertEqual(writer.held_submissions(self.root), [])
        other = self.grant(task='TASK-068').value
        self.assertEqual(self.record(other, commit='d' * 40, task='TASK-068').reason, 'recorded')
        self.assertEqual(self.record(lease).reason, 'recorded')
        self.assertEqual(writer.held_submissions(self.root), [
            {'commit': 'c' * 40, 'task_id': 'TASK-067', 'fencing_token': {'epoch': 'epoch-1', 'counter': 1}},
            {'commit': 'd' * 40, 'task_id': 'TASK-068', 'fencing_token': {'epoch': 'epoch-1', 'counter': 2}}])
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(writer.held_submissions(empty), [])
            self.assertEqual(files_under(empty), [])
        self.sql('DROP TABLE submissions')
        with self.assertRaises(ValueError):
            writer.held_submissions(self.root)

    def test_the_table_and_its_constraint(self):
        """TASK-290: open_store's store holds the table with the specified columns, and a second row of one commit_id
        or a NULL in a column raises sqlite3.IntegrityError through a test connection."""
        self.store()
        self.assertEqual(writer.TABLES['submissions'],
                         ('task_id', 'fencing_epoch', 'fencing_counter', 'commit_id', 'recorded_at'))
        con = sqlite3.connect(writer.store_path(self.root))
        try:
            self.assertEqual(writer._tables(con)['submissions'], writer.TABLES['submissions'])
        finally:
            con.close()
        insert = ("INSERT INTO submissions VALUES ('TASK-1', 'e', 1, "
                  "'cccccccccccccccccccccccccccccccccccccccc', '2026-10-11T12:00:00Z')")
        self.sql(insert)
        for s in (insert.replace("'TASK-1'", "'TASK-2'"),
                  insert.replace("'e'", 'NULL').replace(self.COMMIT, 'd' * 40)):
            with self.subTest(s=s):
                with self.assertRaises(sqlite3.IntegrityError):
                    self.sql(s)

    def test_a_three_table_store_is_migrated_in_one_transaction(self):
        """TASK-290: a store of the three-table form (reads and submissions dropped) is "migrated" with both tables
        added and every row unchanged by a dump, and its tables are then exactly TABLES; a second call is "current"
        with the store's bytes unchanged; then a row is recorded."""
        lease = self.tied()
        self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark')
        before = self.dump()
        r = writer.migrate_store(self.root)
        self.assertEqual((r.result, r.value), ('done', 'migrated'))
        after = self.dump()
        for name in ('reads', 'submissions', 'log_watermark'):
            self.assertEqual([x for x in after.pop(name) if x.startswith('INSERT INTO ')], [], name)
        self.assertEqual(after, before)
        con = sqlite3.connect(writer.store_path(self.root))
        try:
            self.assertEqual(writer._tables(con), writer.TABLES)
        finally:
            con.close()
        data = read(writer.store_path(self.root))
        self.assertEqual(writer.migrate_store(self.root).value, 'current')
        self.assertEqual(read(writer.store_path(self.root)), data)
        self.assertEqual(self.record(lease).reason, 'recorded')

    def test_a_four_table_store_is_migrated_with_its_reads_kept(self):
        """TASK-290: a store of the four-table form (submissions dropped) holding a reads row is "migrated" with the
        submissions table added and the reads row and every other row unchanged by a dump; a second call is
        "current"; then a row is recorded."""
        lease = self.tied()
        self.assertEqual(self.add(['a']).value, 1)
        self.sql('DROP TABLE submissions', 'DROP TABLE log_watermark')
        before = self.dump()
        self.assertEqual(writer.migrate_store(self.root).value, 'migrated')
        after = self.dump()
        for name in ('submissions', 'log_watermark'):
            self.assertEqual([x for x in after.pop(name) if x.startswith('INSERT INTO ')], [], name)
        self.assertEqual(after, before)
        self.assertEqual(self.rows(), [('s-1', 'TASK-067', 0, 'a')])
        self.assertEqual(writer.migrate_store(self.root).value, 'current')
        self.assertEqual(self.record(lease).reason, 'recorded')

    def test_a_failing_second_create_leaves_no_table(self):
        """TASK-290: when the CREATE TABLE submissions raises (a stand-in connection) after the CREATE TABLE reads of
        a three-table store, migrate_store gives "unreadable" and the store holds neither new table: both are made in
        one transaction."""
        self.tied()
        self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark')
        before = self.dump()
        real = sqlite3.connect
        creates = []

        class Wrap:
            def __init__(self, con):
                self.con = con

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                if s.startswith('CREATE TABLE'):
                    creates.append(s.split(' (')[0])
                if s.startswith('CREATE TABLE submissions'):
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k))):
            r = writer.migrate_store(self.root)
        self.assertEqual((r.result, r.reason, r.findings), ('refused', 'unreadable', ('unreadable: OperationalError',)))
        self.assertEqual(creates, ['CREATE TABLE reads', 'CREATE TABLE submissions'])
        self.assertEqual(self.dump(), before)

    def test_only_the_two_earlier_forms_are_migrated(self):
        """TASK-290: a store with submissions but no reads, which is neither earlier form, gives "tables" with the
        store unchanged by a dump."""
        self.tied()
        self.sql('DROP TABLE reads')
        before = self.dump()
        self.refused(writer.migrate_store(self.root), 'tables')
        self.assertEqual(self.dump(), before)


class TASK300Watermark(ReadsCase):
    """Task TASK-300 (DEF-0213; specification 1 revision 8 section 8): the watermark of the event log over real
    stores."""

    TASK_ID = 'TASK-067'

    def held_back(self):
        return writer.watermark_state(self.root, self.log())['held_back']

    def log(self):
        return writer.read_log(self.root)

    def mark_of(self, log):
        return {'length': len(log), 'sha256': hashlib.sha256(log).hexdigest()}

    def draft(self, event_id):
        r = writer.append_event(self.root, 'task.drafted', DRAFTED, event_id, T0, REC, task_id=self.TASK_ID)
        self.assertEqual(r.result, 'appended')

    def submit(self, lease, event_id, record=True):
        if record:
            self.assertEqual(writer.record_submission(self.root, C40, self.TASK_ID, lease['fencing_token'], T0).result,
                             'done')
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, event_id, T0, REC, task_id=self.TASK_ID,
                                fencing_token=lease['fencing_token'])
        self.assertEqual(r.result, 'appended')

    def foreign(self, lease):
        """Append a task.submitted line without the writer and without a row."""
        r = eventlog.append(self.log(), 'task.submitted', SUBMITTED, 'ev-foreign', T0, task_id=self.TASK_ID,
                            fencing_token=lease['fencing_token'], lease=lease, recorder=REC, record_id='r-foreign')
        self.assertEqual(r.result, 'appended')
        with open(writer.log_path(self.root), 'ab') as f:
            f.write(r.line)

    def set_at_start(self):
        lease = self.tied()
        self.draft('ev-1')
        self.assertEqual(writer.set_watermark(self.root, self.log()).result, 'done')
        return lease

    def test_no_row_sets_none(self):
        """TASK-300 AC2: a store with no watermark row stays without one after appends."""
        lease = self.tied()
        self.draft('ev-1')
        self.submit(lease, 'ev-2')
        self.assertIsNone(writer.read_watermark(self.root))

    def test_it_moves_over_an_append_and_an_anchored_submission(self):
        """TASK-300 AC2: with the four conditions the watermark is the new log, also after a submission with its row."""
        lease = self.set_at_start()
        self.draft('ev-2')
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(self.log()))
        self.submit(lease, 'ev-3')
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(self.log()))

    def test_a_submission_without_its_row_does_not_move_it(self):
        """TASK-300 AC2: task.submitted appended through append_event with no submission row leaves it unmoved."""
        lease = self.set_at_start()
        mark = writer.read_watermark(self.root)
        self.submit(lease, 'ev-2', record=False)
        self.assertEqual(writer.read_watermark(self.root), mark)
        self.assertTrue(self.held_back())

    def test_an_edit_below_it_is_not_moved_over(self):
        """TASK-300 AC2: after an edit below the watermark an append does not move it. The edited log is a new file
        beside a copy of the store."""
        self.set_at_start()
        mark = writer.read_watermark(self.root)
        edited = self.log().replace(b'ev-1', b'ev-9', 1)
        self.assertNotEqual(edited, self.log())
        with tempfile.TemporaryDirectory() as other:
            writer.open_store(other)
            source = sqlite3.connect(writer.store_path(self.root))
            target = sqlite3.connect(writer.store_path(other))
            try:
                source.backup(target)
            finally:
                target.close()
                source.close()
            with open(writer.log_path(other), 'ab') as f:
                f.write(edited)
            self.assertEqual(writer.read_watermark(other), mark)
            r = writer.append_event(other, 'task.drafted', DRAFTED, 'ev-2', T0, REC, task_id=self.TASK_ID)
            self.assertEqual(r.result, 'appended')
            self.assertEqual(writer.read_watermark(other), mark)

    def test_a_foreign_line_held_back_across_appends(self):
        """TASK-300 AC6: a task.submitted line without its row past the watermark is not moved over by a later append
        of the core, so the watermark still lies before it."""
        lease = self.set_at_start()
        before = self.log()
        self.foreign(lease)
        self.draft('ev-2')
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(before))
        self.assertTrue(self.held_back())

    def test_a_fence_refusal_record_does_not_move_it_over_a_foreign_line(self):
        """TASK-300 AC2 and AC7: the record of a fence refusal is appended, but the watermark is not moved over a
        task.submitted line without its row."""
        lease = self.set_at_start()
        before = self.log()
        self.foreign(lease)
        stale = {'epoch': lease['fencing_token']['epoch'], 'counter': lease['fencing_token']['counter'] + 1}
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-fence', T0, REC, task_id=self.TASK_ID,
                                fencing_token=stale)
        self.assertEqual((r.result, r.reason, r.refusal.result), ('refused', 'fence', 'appended'))
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(before))

    def test_a_fence_refusal_record_moves_it_when_the_four_conditions_hold(self):
        """TASK-300 AC2: with no foreign line the record of a fence refusal is moved over."""
        lease = self.set_at_start()
        stale = {'epoch': lease['fencing_token']['epoch'], 'counter': lease['fencing_token']['counter'] + 1}
        r = writer.append_event(self.root, 'task.submitted', SUBMITTED, 'ev-fence', T0, REC, task_id=self.TASK_ID,
                                fencing_token=stale)
        self.assertEqual((r.result, r.reason, r.refusal.result), ('refused', 'fence', 'appended'))
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(self.log()))

    def test_a_malformed_row_appends_and_stays(self):
        """TASK-300 AC2: with a malformed row an append raises nothing, the row stays and watermark_state says so."""
        self.set_at_start()
        self.sql('DELETE FROM log_watermark', "INSERT INTO log_watermark (length, sha256) VALUES (-1, 'x')")
        self.draft('ev-2')
        self.assertEqual(writer.watermark_state(self.root, self.log()),
                         {'mark': None, 'malformed': True, 'covers': False, 'held_back': False})
        con = sqlite3.connect(writer.store_path(self.root))
        try:
            self.assertEqual(con.execute('SELECT length, sha256 FROM log_watermark').fetchall(), [(-1, 'x')])
        finally:
            con.close()

    def test_a_failing_create_of_the_watermark_table_leaves_the_store_unchanged(self):
        """TASK-300 AC1: when the CREATE TABLE log_watermark raises, migrate_store gives "unreadable" and the store is
        unchanged."""
        self.tied()
        self.sql('DROP TABLE log_watermark')
        before = self.dump()
        real = sqlite3.connect

        class Wrap:
            def __init__(self, con):
                self.con = con

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                if s.startswith('CREATE TABLE log_watermark'):
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k))):
            r = writer.migrate_store(self.root)
        self.assertEqual((r.result, r.reason), ('refused', 'unreadable'))
        self.assertEqual(self.dump(), before)

    def test_a_failing_third_create_leaves_a_three_table_store_unchanged(self):
        """TASK-301: when the CREATE TABLE log_watermark raises after the two earlier CREATEs of a three-table store,
        the store holds no new table."""
        self.tied()
        self.sql('DROP TABLE reads', 'DROP TABLE submissions', 'DROP TABLE log_watermark')
        before = self.dump()
        real = sqlite3.connect
        creates = []

        class Wrap:
            def __init__(self, con):
                self.con = con

            @property
            def in_transaction(self):
                return self.con.in_transaction

            def execute(self, s, *a):
                if s.startswith('CREATE TABLE'):
                    creates.append(s.split(' (')[0])
                if s.startswith('CREATE TABLE log_watermark'):
                    raise sqlite3.OperationalError('made-up')
                return self.con.execute(s, *a)

            def close(self):
                self.con.close()
        with mock.patch.object(writer.sqlite3, 'connect', lambda *a, **k: Wrap(real(*a, **k))):
            r = writer.migrate_store(self.root)
        self.assertEqual((r.result, r.reason), ('refused', 'unreadable'))
        self.assertEqual(creates, ['CREATE TABLE reads', 'CREATE TABLE submissions', 'CREATE TABLE log_watermark'])
        self.assertEqual(self.dump(), before)

    def test_reads_and_watermark_without_submissions_is_refused(self):
        """TASK-300 AC1: a store with log_watermark and reads but no submissions is none of the earlier forms."""
        self.tied()
        self.sql('DROP TABLE submissions')
        before = self.dump()
        self.refused(writer.migrate_store(self.root), 'tables')
        self.assertEqual(self.dump(), before)

    def test_a_line_written_between_the_read_and_the_append(self):
        """TASK-300 AC2: a foreign line written after the core's read makes the read-back raise and leaves the watermark
        unchanged."""
        lease = self.set_at_start()
        mark = writer.read_watermark(self.root)
        real = writer._append_line

        def with_foreign(path, log, line):
            self.foreign(lease)
            real(path, log, line)
        with mock.patch.object(writer, '_append_line', with_foreign):
            with self.assertRaises(RuntimeError):
                self.draft('ev-2')
        self.assertEqual(writer.read_watermark(self.root), mark)

    def test_an_earlier_form_store_appends_an_event_without_a_task(self):
        """TASK-300 AC1: on a store without the six tables an event that names no task is appended as before."""
        self.tied()
        self.sql('DROP TABLE log_watermark')
        record = {'record_id': 'r1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                  'recorder': REC, 'subject': 'a subject'}
        before = self.dump()
        r = writer.append_event(self.root, 'record.added', record, 'ev-1', T0, REC)
        self.assertEqual(r.result, 'appended')
        self.assertEqual(self.dump(), before)

    def test_a_five_table_store_is_migrated(self):
        """TASK-300 AC1: a store of the five-table form gets log_watermark, empty, and keeps every row."""
        self.tied()
        self.sql('DROP TABLE log_watermark')
        before = self.dump()
        self.assertEqual(writer.migrate_store(self.root).value, 'migrated')
        after = self.dump()
        self.assertEqual([x for x in after.pop('log_watermark') if x.startswith('INSERT INTO ')], [])
        self.assertEqual(after, before)
        self.assertIsNone(writer.read_watermark(self.root))

    def test_set_and_read(self):
        """TASK-300 AC1: set_watermark keeps one row; with no store nothing is created and None is read."""
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(writer.set_watermark(empty, b'').reason, 'no_store')
            self.assertIsNone(writer.read_watermark(empty))
            self.assertIsNone(writer.watermark_state(empty, b''))
            self.assertEqual(files_under(empty), [])
            missing = os.path.join(empty, 'no-such-root')
            self.assertIsNone(writer.read_watermark(missing))
            self.assertEqual(writer.set_watermark(missing, b'').reason, 'no_store')
            self.assertIsNone(writer.watermark_state(missing, b''))
            self.assertEqual(files_under(empty), [])
        self.store()
        for log in (b'', b'abc\n'):
            self.assertEqual(writer.set_watermark(self.root, log).value, self.mark_of(log))
        self.assertEqual(writer.read_watermark(self.root), self.mark_of(b'abc\n'))
        self.assertTrue(writer.watermark_covers(self.mark_of(b'abc\n'), b'abc\nmore\n'))
        self.assertFalse(writer.watermark_covers(self.mark_of(b'abc\n'), b'abd\n'))


if __name__ == '__main__':
    unittest.main()
