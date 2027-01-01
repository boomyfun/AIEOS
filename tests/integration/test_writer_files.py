"""Integration tests of aieos_bootstrap.writer (TASK-016 AC12): a full flow on real files in a temporary folder: a
store, a session, a grant, appends under the lease, a refused submission recorded, recovery's reconcile over the file's
bytes and the store's held leases, and expiry."""

import datetime
import hashlib
import io
import json
import os
import pathlib
import re
import sqlite3
import tempfile
import unittest
from unittest import mock

from aieos_bootstrap import (adapter, base_files, base_inputs, cli, eventlog, evaluate_command, evaluation_sources,
                             execution, gitread, handoff_file, launcher, project_constitution, read_set_record,
                             reconcile_values, records, recovery, resume_check, resume_inputs, scope_reconcile, startup,
                             submit, violation, writer)


# TASK-192: trees for the read stand-in of this module (a test module may import only the standard library and the own
# packages, so each module holds its own copy of this helper, as the stand-ins themselves are copied). snapshots(commits) takes
# a list of (commit id, parent id or None, paths the commit changes) and gives ({commit id: tree id}, {tree id: the bytes
# of its text listing}): each commit's tree holds its own paths and its parent's, every path a regular file
# (mode 100644), each
# folder a tree object with an id derived from its content; ``modes`` maps a path to another mode text ('120000', '160000').
def _raw_tree(listing):
    """The raw bytes of a tree, from the text listing that this module's stand-in holds (task TASK-250: evaluation reads
    a tree with "cat-file -t" and "cat-file tree")."""
    out = b''
    for line in listing.split(b'\n'):
        if line:
            head, name = line.split(b'\t', 1)
            mode, _, ident = head.split(b' ')
            out += mode.lstrip(b'0') + b' ' + name + b'\0' + bytes.fromhex(ident.decode('ascii'))
    return out


def _tree_oid(text):
    return hashlib.sha1(text.encode('utf-8'), usedforsecurity=False).hexdigest()


def _tree_build(paths, objects, modes=None):
    modes = modes or {}
    files = {}
    folders = {}
    for p in sorted(paths):
        head, sep, rest = p.partition('/')
        if sep:
            folders.setdefault(head, set()).add(rest)
        else:
            files[head] = modes.get(p, '100644')
    lines = []
    for name, mode in files.items():
        kind = 'commit' if mode == '160000' else 'blob'
        lines.append((name, '%s %s %s\t%s' % (mode, kind, _tree_oid('blob ' + name + mode), name)))
    for name, inner in folders.items():
        sub = _tree_build(set(inner), objects, {q: modes[name + '/' + q] for q in inner if (name + '/' + q) in modes})
        lines.append((name, '040000 tree %s\t%s' % (sub, name)))
    text = ''.join(line + '\n' for _, line in sorted(lines))
    tree = _tree_oid('tree ' + text)
    objects[tree] = text.encode('utf-8')
    return tree


def snapshots(commits, modes=None):
    trees = {}
    objects = {}
    own = {oid: (parent, paths) for oid, parent, paths in commits}
    held = {}

    def state_of(oid):
        if oid not in own:
            return set()
        if oid not in held:
            parent, paths = own[oid]
            held[oid] = state_of(parent) | set(paths)
        return held[oid]
    for oid in own:
        trees[oid] = _tree_build(state_of(oid), objects, modes)
    return trees, objects

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 10, 11, 12, 0, 0, tzinfo=UTC)
H64 = '0123456789abcdef' * 4
C40 = 'fedcba9876543210fedcba9876543210fedcba98'
REC = 'aieos-core'


def read(path):
    with open(path, 'rb') as f:
        return f.read()


class FullFlow(unittest.TestCase):

    def test_a_task_from_grant_to_recovery(self):
        with tempfile.TemporaryDirectory() as root:
            store = writer.open_store(root)
            self.assertEqual(store['counter'], 0)
            self.assertEqual(writer.start_session(root, 's-1', 'agent-1', T0).result, 'done')
            r = writer.append_event(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64}, 'ev-1',
                                    T0, REC, task_id='TASK-016')
            self.assertEqual(r.result, 'appended')
            lease = writer.grant_lease(root, 'TASK-016', 'READY', 'agent-1', 's-1', T0,
                                       T0 + datetime.timedelta(hours=1)).value
            self.assertEqual(lease['fencing_token'], {'epoch': store['epoch'], 'counter': 1})

            # a submission under another token is refused by the fence and recorded once
            wrong = dict(lease['fencing_token'], counter=7)
            refused = writer.append_event(root, 'task.submitted', {'commit': C40, 'compensating': False}, 'ev-bad',
                                          T0 + datetime.timedelta(minutes=1), REC, task_id='TASK-016',
                                          fencing_token=wrong)
            self.assertEqual((refused.reason, refused.refusal.result), ('fence', 'appended'))

            # the submission under the lease is appended
            ok = writer.append_event(root, 'task.submitted', {'commit': C40, 'compensating': False}, 'ev-s',
                                     T0 + datetime.timedelta(minutes=2), REC, task_id='TASK-016',
                                     fencing_token=lease['fencing_token'])
            self.assertEqual((ok.result, ok.seq), ('appended', 3))
            log = read(writer.log_path(root))
            self.assertEqual(records.check_log(log).findings(), [])
            self.assertEqual([x.event['type'] for x in records.check_log(log).lines],
                             ['task.drafted', 'record.added', 'task.submitted'])

            # recovery over the file's bytes and the store's held leases
            message = 'Work\n\nAIEOS-Task: TASK-016\nAIEOS-Fence: %s:1\n' % store['epoch']
            result = recovery.reconcile(log, [{'commit': C40, 'message': message}], writer.held_leases(root),
                                        T0 + datetime.timedelta(minutes=3), REC, writer.held_submissions(root))
            self.assertEqual(result.expired, ())
            self.assertEqual((result.log, result.events, result.findings), (log, (), ()))
            self.assertEqual(writer.held_leases(root), [lease])
            late = recovery.reconcile(log, [{'commit': C40, 'message': message}], writer.held_leases(root),
                                      T0 + datetime.timedelta(hours=1), REC, writer.held_submissions(root))
            self.assertEqual(late.expired, (lease,))

            # expiry, then the files are still exactly the two
            gone = writer.expire_leases(root, T0 + datetime.timedelta(hours=1))
            self.assertEqual(gone, [lease])
            self.assertEqual(writer.end_session(root, 's-1', T0 + datetime.timedelta(hours=2)).value, [])
            found = sorted(os.path.relpath(os.path.join(h, n), root).replace(os.sep, '/')
                           for h, _, ns in os.walk(root) for n in ns)
            self.assertEqual(found, ['.aieos/events.jsonl', '.aieos/local/state.sqlite'])
            self.assertEqual(read(writer.log_path(root)), log)


class ReleaseByToken(unittest.TestCase):

    def test_the_old_token_never_releases_a_lease_granted_since(self):
        """TASK-028 AC3 and TASK-028 AC11 (DEF-0053 F3), on real files: a lease expires and is granted again to another
        holder; the first token is refused and the second lease stays; the second token then releases it, and the store
        file is the only file under .aieos/local/."""
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            for sid, holder in (('s-1', 'agent-1'), ('s-2', 'agent-2')):
                self.assertEqual(writer.start_session(root, sid, holder, T0).result, 'done')
            first = writer.grant_lease(root, 'TASK-028', 'READY', 'agent-1', 's-1', T0,
                                       T0 + datetime.timedelta(minutes=5)).value
            self.assertEqual(writer.expire_leases(root, T0 + datetime.timedelta(minutes=5)), [first])
            later = T0 + datetime.timedelta(minutes=6)
            second = writer.grant_lease(root, 'TASK-028', 'READY', 'agent-2', 's-2', later,
                                        later + datetime.timedelta(hours=1)).value
            r = writer.release_lease_token(root, 'TASK-028', first['fencing_token'])
            self.assertEqual((r.result, r.reason), ('refused', 'token'))
            self.assertEqual(writer.held_lease(root, 'TASK-028'), second)
            r = writer.release_lease_token(root, 'TASK-028', second['fencing_token'])
            self.assertEqual((r.result, r.value), ('done', second))
            self.assertEqual(writer.held_leases(root), [])
            self.assertEqual(sorted(os.listdir(os.path.dirname(writer.store_path(root)))), ['state.sqlite'])


def tied_store(root, sid='s-1'):
    """A store with one session and one unexpired lease of it; returns the lease."""
    writer.open_store(root, 'epoch-1')
    writer.start_session(root, sid, 'agent-1', T0)
    return writer.grant_lease(root, 'TASK-001', 'READY', 'agent-1', sid, T0, T0 + datetime.timedelta(hours=1)).value


def snapshot(root):
    """The store file's bytes and the list of files under the root's project-state directory."""
    files = []
    for here, _, names in os.walk(os.path.join(root, '.aieos')):
        files.extend(os.path.relpath(os.path.join(here, n), root) for n in names)
    path = writer.store_path(root)
    return (read(path) if os.path.isfile(path) else None), sorted(files)


class StoreLookupFiles(unittest.TestCase):
    """TASK-066's rule R2 on real files: read-only, the special-character root, the locks and the hot journal."""

    def test_no_case_changes_the_store_or_its_folder(self):
        """TASK-066 AC3 and TASK-066 AC9: over the cases of AC2 the store file's bytes and the files under the
        project-state directory are the same before and after the lookup; no journal is left."""
        import sqlite3
        steps = [lambda r: None,
                 lambda r: writer.open_store(r, 'epoch-1'),
                 lambda r: writer.start_session(r, 's-1', 'agent-1', T0),
                 lambda r: writer.start_session(r, 's-2', 'agent-2', T0),
                 lambda r: writer.grant_lease(r, 'TASK-001', 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1)),
                 lambda r: writer.grant_lease(r, 'TASK-002', 'READY', 'agent-1', 's-1', T0,
                                              T0 + datetime.timedelta(minutes=5)),
                 lambda r: writer.end_session(r, 's-2', T0)]
        reasons = set()
        with tempfile.TemporaryDirectory() as root:
            for step in steps:
                step(root)
                for sid in (None, 's-1', 's-2', 's-9'):
                    for now in (T0, T0 + datetime.timedelta(minutes=5), T0 + datetime.timedelta(hours=2)):
                        before = snapshot(root)
                        r = writer.session_lease(root, sid, now)
                        reasons.add(r.reason)
                        self.assertEqual(snapshot(root), before, (sid, now, r))
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('CREATE TABLE extra (task_id TEXT)')
            finally:
                con.close()
            before = snapshot(root)
            reasons.add(writer.session_lease(root, 's-1', T0).reason)
            self.assertEqual(snapshot(root), before)
        self.assertEqual(reasons, {'no_store', 'no_lease_row', 'lease_row_without_session', 'session', 'ended',
                                   'leases', 'tied', 'tables'})

    def lookup_in(self, prefix, suffix):
        with tempfile.TemporaryDirectory(prefix=prefix, suffix=suffix) as root:
            lease = tied_store(root)
            before = snapshot(root)
            r = writer.session_lease(root, 's-1', T0)
            self.assertEqual((r.result, r.reason, r.value), ('done', 'tied', lease))
            self.assertEqual(snapshot(root), before)

    def test_a_root_with_special_characters(self):
        """TASK-066 AC3 and TASK-066 AC9: a root whose path holds a space, "#" and "%" is looked up correctly."""
        self.lookup_in('a #%b ', ' c%20')

    @unittest.skipIf(os.sep != '/', 'Windows file names cannot hold "?"')
    def test_a_root_with_a_question_mark(self):
        """TASK-066 AC3 and TASK-066 AC9: where os.sep is "/", a root holding "?" too is looked up correctly."""
        self.lookup_in('a ?#%b ', '?x=1')

    def test_the_locks(self):
        """TASK-066 AC3 and TASK-066 AC9: while another connection holds a write transaction that has not reached its
        commit (BEGIN IMMEDIATE) the lookup still reads; while another holds an exclusive lock (BEGIN EXCLUSIVE) the
        lookup with a short timeout gives "unreadable"."""
        import sqlite3
        with tempfile.TemporaryDirectory() as root:
            lease = tied_store(root)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('BEGIN IMMEDIATE')
                con.execute('UPDATE store SET counter = counter')
                r = writer.session_lease(root, 's-1', T0, 0.2)
                self.assertEqual((r.reason, r.value), ('tied', lease))
                con.execute('ROLLBACK')
                con.execute('BEGIN EXCLUSIVE')
                r = writer.session_lease(root, 's-1', T0, 0.2)
                self.assertEqual((r.result, r.reason, r.findings), ('refused', 'unreadable',
                                                                    ('unreadable: OperationalError',)))
                con.execute('ROLLBACK')
            finally:
                con.close()
            self.assertEqual(writer.session_lease(root, 's-1', T0).reason, 'tied')

    def test_a_hot_journal_is_refused(self):
        """TASK-066 AC3 and TASK-066 AC9 (D-1362 C6): a second store is made by open_store (tests may not make
        folders); on a first store a write transaction is held open after it has written pages (a cache of one page
        makes SQLite spill them, so its journal holds records), and that journal's bytes, read with open "rb", are
        written with open "ab" to the journal path beside the second store; the lookup on the second store then gives
        "unreadable", where it gave "tied" before."""
        import sqlite3
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            tied_store(first)
            lease = tied_store(second)
            self.assertEqual(writer.session_lease(second, 's-1', T0).value, lease)
            con = sqlite3.connect(writer.store_path(first), isolation_level=None)
            try:
                con.execute('PRAGMA cache_size = 1')
                con.execute('BEGIN IMMEDIATE')
                con.execute('UPDATE store SET counter = 7')
                con.execute('CREATE TABLE pad (v TEXT)')
                for _ in range(200):
                    con.execute('INSERT INTO pad VALUES (?)', ('y' * 500,))
                journal = read(writer.store_path(first) + '-journal')
                con.execute('ROLLBACK')
            finally:
                con.close()
            self.assertEqual(journal[:8], b'\xd9\xd5\x05\xf9\x20\xa1\x63\xd7')
            self.assertNotEqual(journal[8:12], b'\x00\x00\x00\x00')
            with open(writer.store_path(second) + '-journal', 'ab') as f:
                f.write(journal)
            r = writer.session_lease(second, 's-1', T0)
            self.assertEqual((r.result, r.reason, r.value), ('refused', 'unreadable', None))

    def test_judge_searches_real_folders(self):
        """TASK-066 AC4, TASK-066 AC5 and TASK-066 AC9: judge with neither value searches up from a real working
        folder, passes over a folder whose project-state directory holds no store file, and judges the outer store:
        "enforce_nothing" with no lease row, "refuse" with one; with both values it gives "tied"."""
        from aieos_bootstrap import claude_code_store
        with tempfile.TemporaryDirectory() as outer:
            writer.open_store(outer, 'epoch-1')
            with tempfile.TemporaryDirectory(dir=outer) as inner:
                writer.append_event(inner, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64}, 'ev-1',
                                    T0, REC, task_id='TASK-001')
                out = claude_code_store.judge(None, '', inner, T0)
                self.assertEqual((out['outcome'], out['reason'], out['root']),
                                 ('enforce_nothing', 'no_lease_row', outer))
                writer.start_session(outer, 's-1', 'agent-1', T0)
                lease = writer.grant_lease(outer, 'TASK-001', 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1)).value
                out = claude_code_store.judge(None, None, inner, T0)
                self.assertEqual((out['outcome'], out['reason']), ('refuse', 'lease_row_without_session'))
                out = claude_code_store.judge('s-1', outer, inner, T0)
                self.assertEqual((out['outcome'], out['lease'], out['root']), ('tied', lease, outer))


class ReadsFiles(unittest.TestCase):
    """TASK-067's rule R7 on real files: DEF-0085's writer-side points (AC7 (a) and (b))."""

    def test_a_wal_mode_store(self):
        """TASK-067 AC7 and TASK-067 AC9: a store set to WAL mode by a test connection; session_lease and stored_reads
        each give "unreadable" or the right answer, and the store's bytes are unchanged; whether a file appears beside
        the store is printed as an observation, not asserted (a limit: the disjunction cannot fail for code that always
        refuses)."""
        import sqlite3
        with tempfile.TemporaryDirectory() as root:
            lease = tied_store(root)
            writer.add_reads(root, 's-1', ['a', 'b'], T0)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                self.assertEqual(con.execute('PRAGMA journal_mode=WAL').fetchone()[0], 'wal')
            finally:
                con.close()
            data, files = snapshot(root)
            r = writer.session_lease(root, 's-1', T0)
            self.assertIn((r.result, r.reason, r.value), (('refused', 'unreadable', None), ('done', 'tied', lease)))
            s = writer.stored_reads(root, 's-1', 'TASK-001')
            self.assertIn((s.result, s.reason, s.value), (('refused', 'unreadable', None), ('done', None, ['a', 'b'])))
            after = snapshot(root)
            self.assertEqual(after[0], data)
            print('\nTASK-067 AC7 (a) observation: lookup %s, stored_reads %s, files before %s, after %s'
                  % (r.reason, s.result, files, after[1]))

    def test_the_read_paths_run_only_deferred_reads(self):
        """TASK-067 AC7 and TASK-067 AC9: by set_trace_callback on the real connection (a stand-in for writer's
        sqlite3.connect for one call), session_lease and stored_reads run only BEGIN DEFERRED, SELECT and ROLLBACK, by
        each statement's leading keyword, case-insensitively; never BEGIN IMMEDIATE; the trace's own comment lines are
        allowed only in the form "-- PRAGMA table_info=" (D-1421 E2)."""
        import sqlite3
        from unittest import mock
        real = sqlite3.connect
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            writer.add_reads(root, 's-1', ['a'], T0)
            for call in (lambda: writer.session_lease(root, 's-1', T0),
                         lambda: writer.stored_reads(root, 's-1', 'TASK-001')):
                ran = []

                def traced(*a, **k):
                    con = real(*a, **k)
                    con.set_trace_callback(ran.append)
                    return con
                with mock.patch.object(writer.sqlite3, 'connect', traced):
                    self.assertEqual(call().result, 'done')
                # SQLite's trace also reports "-- PRAGMA table_info=..." comment lines for the table-valued function
                # pragma_table_info that the table check's SELECT reads; exactly that form is allowed, and any other
                # line starting "--" fails (D-1421 E2).
                notes = [s for s in ran if s.lstrip().startswith('--')]
                words = [' '.join(s.split()[:2]).upper() if s.split()[0].upper() == 'BEGIN' else s.split()[0].upper()
                         for s in ran if not s.lstrip().startswith('--')]
                with self.subTest(call=call):
                    for s in notes:
                        self.assertTrue(s.lstrip().startswith('-- PRAGMA table_info='), s)
                    self.assertTrue(words)
                    self.assertLessEqual(set(words), {'BEGIN DEFERRED', 'SELECT', 'ROLLBACK'}, ran)
                    self.assertEqual(words[0], 'BEGIN DEFERRED')


def read_input(path, tool='Read'):
    """The bytes of a PostToolUse input for a tool call, with a made-up path (json escapes a NUL)."""
    import json
    return json.dumps({'session_id': 'made-up-input-session', 'cwd': 'made-up-input-cwd', 'tool_name': tool,
                       'tool_input': {'file_path': path}}).encode('utf-8')


def dump(root):
    """The store's tables, reads included, as SQL text (None when there is no store file)."""
    import sqlite3
    path = writer.store_path(root)
    if not os.path.isfile(path):
        return None
    con = sqlite3.connect(path)
    try:
        return list(con.iterdump())
    finally:
        con.close()


class ReadHookFiles(unittest.TestCase):
    """TASK-068's rule R4 on real files: run end to end over real stores."""

    def hook(self, root, data, env, folder=None, now=T0):
        from aieos_bootstrap import claude_code_read_hook as hook
        names = {}
        if env[0] is not None:
            names[hook.SESSION_VAR] = env[0]
        if env[1] is not None:
            names[hook.ROOT_VAR] = env[1]
        return hook.run(data, names, folder, now)

    def assert_refused(self, out, reason):
        self.assertEqual((out['outcome'], out['reason']), ('skip', 'refuse'))
        self.assertTrue(out['findings'][0].startswith(reason + ':'), out)

    def test_a_read_is_recorded_once(self):
        """TASK-068 AC4 and TASK-068 AC9 and TASK-073 AC6: a Read input under a live tied lease gives "recorded" and
        stored_reads shows the path; the same call again gives "recorded" and the path is stored once. The store's
        dump, taken before the first call and after each call, gains at the first call exactly one line, starting
        'INSERT INTO "reads"' and holding the path, and loses none; the second call leaves it unchanged."""
        import collections
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            dumps = [dump(root)]
            for _ in range(2):
                out = self.hook(root, read_input('made-up/a.txt'), ('s-1', root))
                self.assertEqual(out, {'exit_code': 0, 'outcome': 'recorded', 'reason': None, 'findings': []})
                self.assertEqual(writer.stored_reads(root, 's-1', 'TASK-001').value, ['made-up/a.txt'])
                dumps.append(dump(root))
            gained = collections.Counter(dumps[1]) - collections.Counter(dumps[0])
            lost = collections.Counter(dumps[0]) - collections.Counter(dumps[1])
            self.assertEqual(sum(gained.values()), 1, gained)
            line = next(iter(gained))
            self.assertTrue(line.startswith('INSERT INTO "reads"'), line)
            self.assertIn('made-up/a.txt', line)
            self.assertEqual(lost, collections.Counter())
            self.assertEqual(dumps[2], dumps[1])

    def test_nothing_is_stored_without_a_live_tie(self):
        """TASK-068 AC4 and TASK-068 AC9 and TASK-073 AC6: an expired lease, an ended session, an unknown session id,
        a session id without a root, a root without a session id, a root whose store holds no lease row, a root with
        no store, two unexpired leases of the session and a store of the three-table form each give "skip", "refuse"
        with judge's own reason, and the store's tables are unchanged; the two "leases" cases give their exact
        findings, the live lease count 0 for the expired lease and 2 for the two leases."""
        import sqlite3

        def other_lease(root):
            tied_store(root)
            writer.start_session(root, 's-2', 'agent-2', T0)
            writer.grant_lease(root, 'TASK-002', 'READY', 'agent-2', 's-2', T0, T0 + datetime.timedelta(hours=1))

        def ended(root):
            other_lease(root)
            writer.end_session(root, 's-1', T0)

        def two_leases(root):
            tied_store(root)
            writer.grant_lease(root, 'TASK-002', 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1))

        def three_tables(root):
            tied_store(root)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('DROP TABLE reads')
            finally:
                con.close()
        cases = [('leases', tied_store, ('s-1', 'R'), T0 + datetime.timedelta(hours=2)),
                 ('ended', ended, ('s-1', 'R'), T0),
                 ('session', other_lease, ('s-9', 'R'), T0),
                 ('session_without_root', tied_store, ('s-1', None), T0),
                 ('root_without_session', tied_store, (None, 'R'), T0),
                 ('no_lease_row', lambda r: writer.open_store(r, 'epoch-1'), ('s-1', 'R'), T0),
                 ('no_store', lambda r: None, ('s-1', 'R'), T0),
                 ('leases', two_leases, ('s-1', 'R'), T0),
                 ('tables', three_tables, ('s-1', 'R'), T0)]
        exact = {('leases', tied_store): ['leases: not exactly one unexpired lease of the session (0)'],
                 ('leases', two_leases): ['leases: not exactly one unexpired lease of the session (2)']}
        for reason, setup, env, now in cases:
            with self.subTest(reason=reason, setup=setup):
                with tempfile.TemporaryDirectory() as root:
                    setup(root)
                    before = dump(root)
                    out = self.hook(root, read_input('made-up/a.txt'), tuple(root if v == 'R' else v for v in env),
                                    now=now)
                    self.assert_refused(out, reason)
                    if (reason, setup) in exact:
                        self.assertEqual(out['findings'], exact[(reason, setup)])
                    self.assertEqual(dump(root), before)
        self.assertEqual(sum(1 for c in cases if (c[0], c[1]) in exact), 2)

    def test_neither_name_set(self):
        """TASK-068 AC4 and TASK-068 AC9: with neither name set and the working folder the store's root, a store with
        no lease row gives "skip", "enforce_nothing", and one with a lease row "skip", "refuse"; nothing is stored."""
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            before = dump(root)
            out = self.hook(root, read_input('made-up/a.txt'), (None, None), folder=root)
            self.assertEqual((out['outcome'], out['reason'], out['findings']), ('skip', 'enforce_nothing', []))
            self.assertEqual(dump(root), before)
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            before = dump(root)
            out = self.hook(root, read_input('made-up/a.txt'), (None, None), folder=root)
            self.assert_refused(out, 'lease_row_without_session')
            self.assertEqual(dump(root), before)

    def test_uncovered_and_refused_paths(self):
        """TASK-068 AC4 and TASK-068 AC9: an input for Grep gives "skip", "uncovered"; a file_path holding NUL and one
        of 4097 characters give "lost", reason "path"; nothing is stored."""
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            before = dump(root)
            out = self.hook(root, read_input('made-up/a.txt', tool='Grep'), ('s-1', root))
            self.assertEqual((out['outcome'], out['reason'], out['findings']), ('skip', 'uncovered', []))
            for path in ('made-up\x00a', 'x' * 4097):
                with self.subTest(path=len(path)):
                    out = self.hook(root, read_input(path), ('s-1', root))
                    self.assertEqual((out['outcome'], out['reason']), ('lost', 'path'))
                    self.assertTrue(out['findings'][0].startswith('path:'))
            self.assertEqual(dump(root), before)

    def test_a_held_write_lock_loses_the_read(self):
        """TASK-068 AC4 and TASK-068 AC9: while another connection holds BEGIN IMMEDIATE, judge's read-only lookup
        still reads, and add_reads, reached through a stand-in of writer.add_reads that forwards with a timeout of 0.2
        seconds, gives "lost", reason "unreadable"; after the holder's ROLLBACK the store's tables are unchanged."""
        import sqlite3
        from unittest import mock
        real = writer.add_reads
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            before = dump(root)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('BEGIN IMMEDIATE')
                con.execute('UPDATE store SET counter = counter')
                with mock.patch.object(writer, 'add_reads', lambda r, s, p, n: real(r, s, p, n, timeout=0.2)):
                    out = self.hook(root, read_input('made-up/a.txt'), ('s-1', root))
                con.execute('ROLLBACK')
            finally:
                con.close()
            self.assertEqual((out['outcome'], out['reason']), ('lost', 'unreadable'))
            self.assertTrue(out['findings'][0].startswith('unreadable:'))
            self.assertEqual(dump(root), before)


class MadeUpStr(str):
    """A made-up subclass of str (TASK-073 AC5)."""


class ReadHookSubclassFiles(unittest.TestCase):
    """TASK-073 AC5 (c) on real files: a session id of a subclass of str, with the real judge and add_reads."""

    def test_a_str_subclass_session_id_stores_nothing(self):
        """TASK-073 AC5: on a store made by tied_store, the session id MadeUpStr('s-1') with the real judge and
        add_reads gives "lost", reason "argument", findings ["argument: ValueError"], and the store's dump is
        unchanged; the same call with the plain str 's-1' on a second fresh store gives "recorded" and exactly one
        added line of the dump, starting 'INSERT INTO "reads"', so the unchanged dump is not vacuous."""
        import collections
        from aieos_bootstrap import claude_code_read_hook as hook
        for sid, expect in ((MadeUpStr('s-1'), ('lost', 'argument', ['argument: ValueError'])),
                            ('s-1', ('recorded', None, []))):
            with self.subTest(kind=type(sid).__name__):
                with tempfile.TemporaryDirectory() as root:
                    tied_store(root)
                    before = dump(root)
                    out = hook.run(read_input('made-up/a.txt'), {hook.SESSION_VAR: sid, hook.ROOT_VAR: root}, None, T0)
                    self.assertEqual((out['outcome'], out['reason'], out['findings']), expect)
                    added = collections.Counter(dump(root)) - collections.Counter(before)
                    if type(sid) is str:
                        self.assertEqual(sum(added.values()), 1, added)
                        self.assertTrue(next(iter(added)).startswith('INSERT INTO "reads"'), added)
                    else:
                        self.assertEqual(dump(root), before)


SV_TASK = 'TASK-070'
SV_EPOCH = 'epoch-of-the-tied-store-69'
SV_EV = 'ev-violation-1'
SV_HIDDEN = 'release: the lease is held with another token (not shown)'


def sv_observation(subject=SV_TASK):
    return {'record_id': 'obs-1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
            'recorder': REC, 'subject': subject, 'evidence_type': 'write_outside_write_set', 'outcome': 'blocking',
            'blocking_kind': 'violation', 'refers_to': 'src/outside.py'}


def sv_store(root):
    """A store with session s-1 holding one unexpired lease on SV_TASK; returns the lease."""
    writer.open_store(root, SV_EPOCH)
    writer.start_session(root, 's-1', 'agent-1', T0)
    return writer.grant_lease(root, SV_TASK, 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1)).value


def sv_events(root):
    """The log's events, after checking that records.check_log gives no finding."""
    path = writer.log_path(root)
    if not os.path.isfile(path):
        return []
    log = records.check_log(read(path))
    assert log.findings() == [], log.findings()
    return [x.event for x in log.lines]


def sv_holds_token(value, epochs):
    if isinstance(value, dict):
        if 'epoch' in value and 'counter' in value:
            return True
        return any(sv_holds_token(k, epochs) or sv_holds_token(v, epochs) for k, v in value.items())
    if isinstance(value, (list, tuple)):
        return any(sv_holds_token(v, epochs) for v in value)
    if isinstance(value, str):
        return ('epoch' in value and 'counter' in value) or any(e in value for e in epochs)
    return False


def sv_files(root):
    return sorted(os.path.relpath(os.path.join(h, n), root).replace(os.sep, '/') for h, _, ns in os.walk(root)
                  for n in ns)


class SessionViolationFiles(unittest.TestCase):
    """TASK-070's rule R4 on real files: the violation path tied by the live lease, end to end."""

    NOW = T0 + datetime.timedelta(minutes=1)

    def call(self, root, sid='s-1', subject=SV_TASK, now=None, **kw):
        from aieos_bootstrap import session_violation
        return session_violation.session_violation(root, sid, sv_observation(subject), SV_EV, REC, now or self.NOW, **kw)

    def test_the_tied_call_and_its_repeat(self):
        """TASK-070 AC4: the tied call gives "done" and 'STOP: violation'; the log ends with violation.detected and
        decision.execution under the lease's task and token; no lease is held; the result holds no token; the same call
        again gives "lease" with "no_lease_row:" and leaves the log unchanged."""
        with tempfile.TemporaryDirectory() as root:
            lease = sv_store(root)
            r = self.call(root)
            self.assertEqual((r['result'], r['decision']), ('done', 'STOP: violation'))
            self.assertEqual(r['released'], {'task_id': SV_TASK, 'expires_at': lease['expires_at']})
            events = sv_events(root)
            self.assertEqual([e['type'] for e in events], ['violation.detected', 'decision.execution'])
            for e in events:
                self.assertEqual((e['task_id'], e['fencing_token']), (SV_TASK, lease['fencing_token']))
            self.assertEqual((events[1]['payload']['decision'], events[1]['payload']['refers_to']),
                             ('STOP: violation', SV_EV))
            self.assertEqual(writer.held_leases(root), [])
            self.assertFalse(sv_holds_token(r, (SV_EPOCH,)))
            log = read(writer.log_path(root))
            again = self.call(root)
            self.assertEqual((again['result'], again['reason']), ('refused', 'lease'))
            self.assertTrue(again['findings'][0].startswith('no_lease_row:'), again['findings'])
            self.assertEqual(read(writer.log_path(root)), log)
            self.assertEqual(sv_files(root), ['.aieos/events.jsonl', '.aieos/local/state.sqlite'])

    def test_the_lookups_refusals(self):
        """TASK-070 AC4: a now at or after expires_at gives "leases:"; an ended session s-2 gives "ended:" while s-1
        holds its lease; an unknown session id gives "session:"; each leaves the log empty and the lease kept."""
        with tempfile.TemporaryDirectory() as root:
            lease = sv_store(root)
            writer.start_session(root, 's-2', 'agent-2', T0)
            writer.end_session(root, 's-2', T0)
            for kw, prefix in (({'now': lease['expires_at']}, 'leases:'), ({'sid': 's-2'}, 'ended:'),
                               ({'sid': 's-9'}, 'session:')):
                with self.subTest(case=prefix):
                    r = self.call(root, **kw)
                    self.assertEqual((r['result'], r['reason']), ('refused', 'lease'))
                    self.assertTrue(r['findings'][0].startswith(prefix), r['findings'])
                    self.assertEqual(sv_events(root), [])
                    self.assertEqual(writer.held_leases(root), [lease])

    def test_another_tasks_observation(self):
        """TASK-070 AC4: an observation for another task gives "argument"; the log is unchanged and the lease kept."""
        with tempfile.TemporaryDirectory() as root:
            lease = sv_store(root)
            r = self.call(root, subject='TASK-071')
            self.assertEqual((r['result'], r['reason']), ('refused', 'argument'))
            self.assertEqual(sv_events(root), [])
            self.assertEqual(writer.held_leases(root), [lease])

    def test_the_race_with_a_new_holder(self):
        """TASK-070 AC4: a lookup stand-in giving a lease read before it was released and granted again to s-2 gives
        "core" with core's reason "fence"; one record.added is appended, no violation.detected; the second lease is
        kept."""
        with tempfile.TemporaryDirectory() as root:
            sv_store(root)
            old = writer.session_lease(root, 's-1', self.NOW)
            self.assertEqual(writer.release_lease_token(root, SV_TASK, old.value['fencing_token']).result, 'done')
            writer.start_session(root, 's-2', 'agent-2', T0)
            second = writer.grant_lease(root, SV_TASK, 'READY', 'agent-2', 's-2', T0,
                                        T0 + datetime.timedelta(hours=1)).value
            r = self.call(root, lookup=lambda root_, sid, now: old)
            self.assertEqual((r['result'], r['reason'], r['core']['reason']), ('refused', 'core', 'fence'))
            events = sv_events(root)
            self.assertEqual([e['type'] for e in events], ['record.added'])
            self.assertEqual(events[0]['payload']['evidence_type'], 'refused_submission')
            self.assertEqual(writer.held_leases(root), [second])
            self.assertFalse(sv_holds_token(r, (SV_EPOCH,)))

    def test_the_partial_outcome(self):
        """TASK-070 AC4: an append stand-in that releases the lease after the first append gives "core", decision None;
        the log holds violation.detected and the fence's record.added and no decision.execution."""
        with tempfile.TemporaryDirectory() as root:
            lease = sv_store(root)
            count = []

            def append(*args, **kwargs):
                w = writer.append_event(*args, **kwargs)
                if not count:
                    writer.release_lease_token(root, SV_TASK, lease['fencing_token'])
                count.append(1)
                return w
            r = self.call(root, append=append)
            self.assertEqual((r['result'], r['reason'], r['decision']), ('refused', 'core', None))
            self.assertEqual(r['core']['appended'], [SV_EV])
            self.assertEqual([e['type'] for e in sv_events(root)], ['violation.detected', 'record.added'])
            self.assertEqual(writer.held_leases(root), [])

    def test_the_release_token_race(self):
        """TASK-070 AC4: a release stand-in that releases the lease and grants the task again to s-2 before the release
        gives "done", 'STOP: violation', released None, the second lease kept, and the fixed finding in core's
        findings; the result holds no token."""
        with tempfile.TemporaryDirectory() as root:
            lease = sv_store(root)
            second = []

            def release(root_, task_id, token):
                writer.release_lease_token(root_, task_id, token)
                writer.start_session(root_, 's-2', 'agent-2', T0)
                second.append(writer.grant_lease(root_, task_id, 'READY', 'agent-2', 's-2', T0,
                                                 T0 + datetime.timedelta(hours=1)).value)
                return writer.release_lease_token(root_, task_id, token)
            r = self.call(root, release=release)
            self.assertEqual((r['result'], r['decision'], r['released']), ('done', 'STOP: violation', None))
            self.assertIn(SV_HIDDEN, r['core']['findings'])
            self.assertEqual(writer.held_leases(root), second)
            self.assertNotEqual(second[0]['fencing_token'], lease['fencing_token'])
            self.assertFalse(sv_holds_token(r, (SV_EPOCH,)))
            self.assertEqual([e['type'] for e in sv_events(root)], ['violation.detected', 'decision.execution'])


def pretool_input():
    """The bytes of a PreToolUse input for a Write call, with a made-up path."""
    import json
    return json.dumps({'session_id': 'made-up-input-session', 'tool_name': 'Write', 'tool_use_id': 'toolu_made-up',
                       'tool_input': {'file_path': 'C:\\made-up\\a.py', 'content': 'x'}}).encode('utf-8')


class PretoolHookFiles(unittest.TestCase):
    """TASK-072's step 1 on real files: the tie through real stores made by writer functions, ending before the
    contract is read; nothing is appended or released."""

    def run_hook(self, root, env, folder=None, now=T0, leases=True):
        from aieos_bootstrap import claude_code_pretool_hook as hook
        names = {}
        for name, value in zip((hook.SESSION_VAR, hook.ROOT_VAR), env):
            if value is not None:
                names[name] = value
        names[hook.BASE_VAR] = C40
        before = (writer.held_leases(root) if leases and os.path.isfile(writer.store_path(root)) else None, dump(root),
                  sv_events(root))
        out = hook.run(pretool_input(), names, folder, now)
        after = (writer.held_leases(root) if leases and os.path.isfile(writer.store_path(root)) else None, dump(root),
                 sv_events(root))
        self.assertEqual(after, before)
        return out

    def test_enforce_nothing_on_real_folders(self):
        """TASK-072 AC1: with neither name set, an empty folder with no store upward and a store with no lease row
        each give exit 0, "allow", reason "enforce_nothing"; nothing is appended."""
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self.run_hook(root, (None, None), folder=root),
                             {'exit_code': 0, 'outcome': 'allow', 'reason': 'enforce_nothing', 'findings': []})
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            self.assertEqual(self.run_hook(root, (None, None), folder=root),
                             {'exit_code': 0, 'outcome': 'allow', 'reason': 'enforce_nothing', 'findings': []})

    def test_each_reachable_store_refusal(self):
        """TASK-072 AC1: each store refusal reachable with a real store (argument, root_without_session,
        session_without_root, root, no_store, session, ended, leases twice, no_lease_row, lease_row_without_session,
        tables, unreadable) gives exit 2, "refuse", reason "store" and that word as the one finding; nothing is
        appended or released. search, link and entry are left to stand-ins (tests here make no folder or link)."""
        import sqlite3

        def other_lease(root):
            tied_store(root)
            writer.start_session(root, 's-2', 'agent-2', T0)
            writer.grant_lease(root, 'TASK-002', 'READY', 'agent-2', 's-2', T0, T0 + datetime.timedelta(hours=1))

        def ended(root):
            other_lease(root)
            writer.end_session(root, 's-1', T0)

        def two_leases(root):
            tied_store(root)
            writer.grant_lease(root, 'TASK-002', 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1))

        def three_tables(root):
            tied_store(root)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('DROP TABLE reads')
            finally:
                con.close()
        missing = os.path.join(os.path.abspath(os.sep), 'made-up-missing-root-72')
        cases = [('argument', tied_store, ('s-1', 'made-up-relative-root'), None, T0),
                 ('root_without_session', tied_store, (None, 'R'), None, T0),
                 ('session_without_root', tied_store, ('s-1', None), None, T0),
                 ('root', tied_store, ('s-1', missing), None, T0),
                 ('no_store', lambda r: None, ('s-1', 'R'), None, T0),
                 ('session', other_lease, ('s-9', 'R'), None, T0),
                 ('ended', ended, ('s-1', 'R'), None, T0),
                 ('leases', tied_store, ('s-1', 'R'), None, T0 + datetime.timedelta(hours=2)),
                 ('leases', two_leases, ('s-1', 'R'), None, T0),
                 ('no_lease_row', lambda r: writer.open_store(r, 'epoch-1'), ('s-1', 'R'), None, T0),
                 ('lease_row_without_session', tied_store, (None, None), 'R', T0),
                 ('tables', three_tables, ('s-1', 'R'), None, T0)]
        for reason, setup, env, folder, now in cases:
            with self.subTest(reason=reason, setup=setup):
                with tempfile.TemporaryDirectory() as root:
                    setup(root)
                    out = self.run_hook(root, tuple(root if v == 'R' else v for v in env),
                                        folder=root if folder == 'R' else folder, now=now,
                                        leases=reason != 'tables')
                    self.assertEqual(out, {'exit_code': 2, 'outcome': 'refuse', 'reason': 'store',
                                           'findings': [reason]})

    def test_a_locked_store_is_refused(self):
        """TASK-072 AC1: while another connection holds an exclusive lock the store lookup gives "unreadable" after its
        wait, and run gives reason "store" with that word; nothing is appended or released."""
        import sqlite3
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            con = sqlite3.connect(writer.store_path(root), isolation_level=None)
            try:
                con.execute('BEGIN EXCLUSIVE')
                from aieos_bootstrap import claude_code_pretool_hook as hook
                out = hook.run(pretool_input(), {hook.SESSION_VAR: 's-1', hook.ROOT_VAR: root, hook.BASE_VAR: C40},
                               None, T0)
                con.execute('ROLLBACK')
            finally:
                con.close()
            self.assertEqual(out, {'exit_code': 2, 'outcome': 'refuse', 'reason': 'store', 'findings': ['unreadable']})
            self.assertEqual(len(writer.held_leases(root)), 1)
            self.assertEqual(sv_events(root), [])

    def test_a_session_id_out_of_form_on_a_real_tie(self):
        """TASK-072 AC1: a real live tie whose session id is out of form ("a b") gives "store: session id form";
        nothing is appended or released."""
        with tempfile.TemporaryDirectory() as root:
            tied_store(root, sid='a b')
            out = self.run_hook(root, ('a b', root))
            self.assertEqual(out, {'exit_code': 2, 'outcome': 'refuse', 'reason': 'store',
                                   'findings': ['store: session id form']})


class RunEndToEnd(unittest.TestCase):
    """TASK-098 AC6 (the init end-to-end test carried from TASK-095, t95x-S1 F3): init, import and run through cli.main
    over a temporary folder with the real writer and launcher, only the Git reader, the base read and the read of the
    project's own rules stood in. The import leg runs on a Windows or a POSIX root (import_task takes both since
    TASK-104; TASK-097's limit is closed)."""

    POLICY = ('## 3. The rules\n\n```yaml\nrisk_rules:\n'
              '  - match: { paths: ["docs/**", "*.md"] }\n    risk: low\n'
              '  - match: { paths: ["src/**", "tests/**"] }\n    risk: medium\n'
              '```\n')

    class Out:
        def __init__(self):
            self.writes = []

        def write(self, text):
            self.writes.append(text)

    def call(self, root, argv):
        from unittest import mock
        from aieos_bootstrap import cli, gitread, project_rules, scope_reconcile

        def no_rules(repo, commit, run=None):
            return project_rules.rules_text('')

        def fake_read(*args, **kwargs):
            return {'exit': 0, 'out': (C40 + '\n').encode('ascii'), 'err': b'', 'error': None}

        def fake_base(repo, parent, read=None):
            return {'policy_blob': H64[:40], 'policy': self.POLICY, 'workflow_blob': H64[:40], 'workflow': 'made-up'}

        out = self.Out()
        with mock.patch.object(gitread, 'run', fake_read), mock.patch.object(scope_reconcile, 'read_base', fake_base), \
                mock.patch.object(project_rules, 'read', no_rules):
            rc = cli.main(argv + ['--root', root], out, {}, lambda: T0)
        return rc, ''.join(out.writes)

    def check_the_log_and_files(self, root, tasks):
        """The log passes records.check_log; each task's contract file holds the bytes its task.drafted hash names."""
        import hashlib
        log = read(writer.log_path(root))
        report = records.check_log(log)
        self.assertEqual(report.findings(), [])
        drafted = {x.event['task_id']: x.event['payload']['contract_hash'] for x in report.lines
                   if x.event['type'] == 'task.drafted'}
        self.assertEqual(sorted(drafted), sorted(tasks))
        for task in tasks:
            data = read(os.path.join(root, writer.STATE_DIR, 'tasks', task + '.yaml'))
            self.assertEqual(hashlib.sha256(data).hexdigest(), drafted[task], task)
        return report

    def init_and_runs(self, root):
        rc, out = self.call(root, ['init'])
        self.assertEqual(rc, 0, out)
        for folder in ('intent/requirements', 'intent/specs', 'intent/architecture', 'intent/decisions',
                       'intent/conventions', 'changes', 'tasks', 'handoffs', 'genesis', 'conformance', 'plan',
                       'local'):
            self.assertTrue(os.path.isdir(os.path.join(root, writer.STATE_DIR, *folder.split('/'))), folder)
        rc, out = self.call(root, ['run', 'TASK-2', 'a made-up intent', '--class', 'decision_agent', '--by', 'D-1',
                                   '--write', 'docs/a.md'])
        self.assertEqual(rc, 0, out)
        lines = out.splitlines()
        self.assertEqual(lines[0].split()[:2], ['intent:', 'INT-001'])
        self.assertEqual(lines[1].split()[1::2], ['%s/tasks/TASK-2.yaml' % writer.STATE_DIR, 'single'])
        self.assertEqual(lines[1].split()[4], 'low')
        rc, out = self.call(root, ['run', 'TASK-3', 'another made-up intent', '--class', 'human_authority', '--by',
                                   'A made-up person'])
        self.assertEqual(rc, 0, out)
        lines = out.splitlines()
        self.assertEqual(lines[0].split()[:2], ['intent:', 'INT-002'])
        self.assertEqual(lines[1].split()[1::2], ['%s/tasks/TASK-3.yaml' % writer.STATE_DIR, 'drafting'])
        self.assertEqual(lines[1].split()[4], 'none')

    def test_init_then_run(self):
        """TASK-098 AC6: init makes the twelve folders; run makes a single task and a drafting task, each contract
        file's bytes matching its task.drafted hash, the claims INT-001 and INT-002 in the log, which check_log
        passes."""
        with tempfile.TemporaryDirectory() as root:
            self.init_and_runs(root)
            report = self.check_the_log_and_files(root, ['TASK-2', 'TASK-3'])
            claims = [x.event['payload']['subject'] for x in report.lines if x.event['type'] == 'record.added']
            self.assertEqual(claims, ['INT-001', 'INT-002'])

    def test_init_import_then_run(self):
        """TASK-098 AC6: on a temporary root (Windows or POSIX), init, then import, then run: the contract files match
        their task.drafted hashes and the log passes check_log."""
        with tempfile.TemporaryDirectory() as root:
            rc, out = self.call(root, ['init'])
            self.assertEqual(rc, 0, out)
            rc, out = self.call(root, ['import', 'TASK-1'])
            self.assertEqual(rc, 0, out)
            rc, out = self.call(root, ['run', 'TASK-2', 'a made-up intent', '--class', 'decision_agent', '--by', 'D-1',
                                       '--write', 'docs/a.md'])
            self.assertEqual(rc, 0, out)
            self.check_the_log_and_files(root, ['TASK-1', 'TASK-2'])

    def test_the_same_intent_under_another_name(self):
        """TASK-098 AC6: after init and a run of an intent by D-1, the same intent by D-2 under another task is
        refused "intent" through the real writer: the tasks folder is unchanged and the log is byte-equal."""
        with tempfile.TemporaryDirectory() as root:
            self.init_and_runs(root)
            tasks = os.path.join(root, writer.STATE_DIR, 'tasks')
            before_files, before_log = sorted(os.listdir(tasks)), read(writer.log_path(root))
            rc, out = self.call(root, ['run', 'TASK-4', 'a made-up intent', '--class', 'decision_agent', '--by', 'D-2',
                                       '--write', 'docs/a.md'])
            self.assertEqual(rc, 1, out)
            self.assertIn('refused intent', out)
            self.assertEqual(sorted(os.listdir(tasks)), before_files)
            self.assertEqual(read(writer.log_path(root)), before_log)

    def test_run_with_no_layout(self):
        """TASK-098 AC6: run on a folder with no layout is refused "layout", with nothing appended and no
        project-state directory made."""
        with tempfile.TemporaryDirectory() as root:
            rc, out = self.call(root, ['run', 'TASK-2', 'a made-up intent', '--class', 'decision_agent', '--by', 'D-1',
                                       '--write', 'docs/a.md'])
            self.assertEqual(rc, 1, out)
            self.assertIn('finding: run: refused layout\n', out)
            self.assertFalse(os.path.lexists(os.path.join(root, writer.STATE_DIR)))


class TASK339StoreCheck(unittest.TestCase):
    """Task TASK-339 AC1 and AC2: run and import through cli.main over a temporary folder with a real local store;
    the Git reader, the base read and the read of the project's own rules are stood in, and three tests replace one
    more name of writer each: STORE_NAME, read_sessions and read_log."""

    POLICY = RunEndToEnd.POLICY
    Out = RunEndToEnd.Out
    call = RunEndToEnd.call
    RUN = ['run', 'TASK-2', 'a made-up intent', '--class', 'decision_agent', '--by', 'D-1', '--write', 'docs/a.md']
    IMPORT = ['import', 'TASK-1']

    def make_store(self, root, case):
        """Make the case's unusable store and give the store's file name: for "a folder" the name of a new folder."""
        path = writer.store_path(root)
        if case == 'a folder':
            return os.path.basename(tempfile.mkdtemp(dir=os.path.dirname(path)))
        if case == 'no database':
            with open(path, 'ab') as f:
                f.write(b'this is no database, and it is longer than one header' * 4)
        else:
            writer.open_store(root, 'e0')
            con = sqlite3.connect(path)
            try:
                con.execute('DROP TABLE log_watermark' if case == 'no table' else 'CREATE TABLE extra (x)')
                con.commit()
            finally:
                con.close()
        return writer.STORE_NAME

    def test_an_unusable_store_refuses_before_the_contract(self):
        """task TASK-339 AC1 and AC2: run and import refuse "log" over a store the check cannot read, with no
        contract file and no line in the log."""
        cases = (('no table', 'tables'), ('a table too many', 'tables'), ('no database', 'unreadable'),
                 ('a folder', 'link'))
        for case, reason in cases:
            for argv in (self.RUN, self.IMPORT):
                with self.subTest(case=case, command=argv[0]), tempfile.TemporaryDirectory() as root:
                    self.assertEqual(self.call(root, ['init'])[0], 0)
                    name = self.make_store(root, case)
                    with mock.patch.object(writer, 'STORE_NAME', name):
                        rc, out = self.call(root, argv)
                    self.assertEqual(rc, 1, out)
                    self.assertIn('refused log', out)
                    self.assertIn('log: the local store: %s' % reason, out)
                    self.assertEqual(os.listdir(os.path.join(root, writer.STATE_DIR, 'tasks')), [])
                    self.assertEqual(writer.read_log(root), b'')

    def test_an_answer_that_is_no_store_result_refuses(self):
        """task TASK-339 AC1 and AC2: an answer of read_sessions that is not a StoreResult refuses "log", with no
        contract file and no line in the log."""
        for argv in (self.RUN, self.IMPORT):
            with self.subTest(command=argv[0]), tempfile.TemporaryDirectory() as root:
                self.assertEqual(self.call(root, ['init'])[0], 0)
                with mock.patch.object(writer, 'read_sessions', return_value=None) as check:
                    rc, out = self.call(root, argv)
                self.assertEqual((rc, check.call_count), (1, 1), out)
                self.assertIn('refused log', out)
                self.assertIn('read_sessions gave an answer that is not a StoreResult', out)
                self.assertEqual(os.listdir(os.path.join(root, writer.STATE_DIR, 'tasks')), [])
                self.assertEqual(writer.read_log(root), b'')

    def test_a_good_store_and_no_store_go_through(self):
        """task TASK-339 AC1 and AC2: over a good store run and import are done and the store's row is unchanged;
        over no store they are done and no store is made."""
        for stored in (True, False):
            with self.subTest(stored=stored), tempfile.TemporaryDirectory() as root:
                self.assertEqual(self.call(root, ['init'])[0], 0)
                if stored:
                    writer.open_store(root, 'e0')
                    before = read(writer.store_path(root))
                for argv in (self.IMPORT, self.RUN):
                    rc, out = self.call(root, argv)
                    self.assertEqual(rc, 0, out)
                if stored:
                    self.assertEqual(read(writer.store_path(root)), before)
                else:
                    self.assertFalse(os.path.lexists(writer.store_path(root)))

    def test_a_root_the_check_does_not_take_is_left_to_the_write_step(self):
        """task TASK-339 AC1 and AC2: for a root folder that does not exist, with a log reader that reads it as empty,
        the refusal is the write step's own, not the check's "log"."""
        with tempfile.TemporaryDirectory() as holder:
            root = os.path.join(holder, 'absent')
            self.assertEqual(writer.read_sessions(root, 'TASK-1').reason, 'root')
            for argv in (self.RUN, self.IMPORT):
                with self.subTest(command=argv[0]), mock.patch.object(writer, 'read_log', lambda r: b''):
                    rc, out = self.call(root, argv)
                    self.assertEqual(rc, 1, out)
                    self.assertIn('write: write_contract gave refused root', out)


class SubmissionThenHandoffFiles(unittest.TestCase):

    def test_an_end_after_a_submission_is_done_and_the_handoff_holds_the_commit(self):
        """TASK-111 AC3: over a real temporary store: a session is granted a lease, makes a handoff claim, submits a
        commit (submit.submit with a stand-in for the git read only), which releases the lease; launcher.end then takes
        the "gone" path and gives "done"; handoff_file.write with the grant's token writes the handoff file whose
        front matter holds the submitted commit."""
        task = 'TASK-111'
        sub = '3' * 40
        with tempfile.TemporaryDirectory() as root:
            store = writer.open_store(root)
            self.assertEqual(writer.start_session(root, 's-1', 'agent-1', T0).result, 'done')
            self.assertEqual(writer.append_event(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64},
                                                 'ev-1', T0, REC, task_id=task).result, 'appended')
            lease = writer.grant_lease(root, task, 'READY', 'agent-1', 's-1', T0, T0 + datetime.timedelta(hours=1)).value
            token = lease['fencing_token']
            claim = {'record_id': 'mcp-claim/done-1', 'fact_kind': 'claim', 'source_class': 'agent_declared',
                     'recorder': 'aieos mcp_server, session s-1', 'subject': task, 'session': 's-1', 'text': 'did it',
                     'refers_to': 'handoffs/%s-s-1.md#done/1' % task}
            self.assertEqual(writer.append_event(root, 'record.added', claim, 'ev-claim',
                                                 T0 + datetime.timedelta(minutes=1), REC, task_id=task,
                                                 fencing_token=token).result, 'appended')
            message = 'Work\n\nbody\n\nAIEOS-Task: %s\nAIEOS-Fence: %s:%d\n' % (task, store['epoch'], token['counter'])
            commit_bytes = ('tree %s\nauthor A 1 +0000\ncommitter A 1 +0000\n\n%s' % ('4' * 40, message)
                            ).encode('utf-8')

            def read(repo, args, *rest):
                out = b'commit\n' if args[1] == '-t' else commit_bytes
                return {'exit': 0, 'out': out, 'err': b'', 'error': None}

            sent = submit.submit(root, root, sub, task, 'ev-sub', REC, T0 + datetime.timedelta(minutes=2), read=read)
            self.assertEqual((sent['result'], sent['findings']), ('submitted', []))
            self.assertIsNone(writer.held_lease(root, task))
            # the recorder must hold the session id (read_set_record._gone_findings refuses otherwise), as the real callers
            # and test_launcher_end.py build it
            # launcher.end takes only a Windows root (launcher._WINDOWS_ROOT); the temporary folder of a Linux runner is
            # /tmp/..., so the pattern is replaced here by one that takes an absolute POSIX path too (a replacement in
            # this test only; nothing in src changes)
            with mock.patch.object(launcher, '_WINDOWS_ROOT', re.compile(r'(?:[A-Za-z]:[/\\]|/).*', re.DOTALL)):
                ended = launcher.end(root, task, 's-1', token, T0 + datetime.timedelta(minutes=3), [], [],
                                     'aieos-launcher (integration) s-1')
            self.assertEqual((ended['result'], ended['reason'], ended['path']), ('done', None, 'gone'))
            # the record by observe_gone (the real one), with the reason of a gone session
            self.assertEqual(ended['record']['result'], 'written')
            self.assertIn(read_set_record.GONE_WHY[1], json.dumps(ended['record'], sort_keys=True))
            # adapter.end's release refusal ("none": the submission released the lease) is no error
            self.assertEqual((ended['end']['result'], ended['end']['released']), ('done', None))
            self.assertEqual([f for f in ended['end']['findings'] if f.startswith('release: nothing released (')],
                             ['release: nothing released (none)'])
            got = handoff_file.write(root, task, 's-1', None, fencing_token=token)
            self.assertEqual((got['result'], got['findings']), ('written', []))
            with open(os.path.join(root, writer.STATE_DIR, 'handoffs', '%s-s-1.md' % task), 'rb') as f:
                text = f.read().decode('utf-8')
            self.assertIn('commit: "%s"\n' % sub, text)
            self.assertIn('  - "did it"\n', text)


class GuardedAppendFiles(unittest.TestCase):
    """TASK-161 on real files and two connections."""

    def draft(self, root, event_id, expected=None):
        return writer.append_event(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64}, event_id, T0,
                                   REC, task_id='TASK-161', expected_log_sha256=expected)

    def assert_locked_out(self, root):
        """A submission with a wrong token, which would write a fence record, raises and writes nothing."""
        before = writer.read_log(root)
        with mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.2):
            with self.assertRaises(sqlite3.OperationalError) as caught:
                writer.append_event(root, 'task.submitted', {'commit': C40, 'compensating': False}, 'ev-bad', T0, REC,
                                    task_id='TASK-161', fencing_token={'epoch': 'made-up', 'counter': 9})
        self.assertIs(type(caught.exception), sqlite3.OperationalError)
        self.assertIn('database is locked', str(caught.exception))
        self.assertEqual(writer.read_log(root), before)

    def test_a_reserved_a_pending_and_an_exclusive_lock(self):
        """TASK-161 AC6 and TASK-161 AC7: while another connection holds a RESERVED, a PENDING (a commit that waits for
        a reader) or an EXCLUSIVE lock the append raises "database is locked" and writes nothing; afterwards it
        appends."""
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            self.draft(root, 'ev-1')
            path = writer.store_path(root)
            holder = sqlite3.connect(path, isolation_level=None, timeout=0)
            reader = sqlite3.connect(path, isolation_level=None, timeout=0)
            try:
                holder.execute('BEGIN IMMEDIATE')
                self.assert_locked_out(root)
                holder.execute('ROLLBACK')
                reader.execute('BEGIN')
                reader.execute('SELECT epoch FROM store').fetchall()
                holder.execute('BEGIN IMMEDIATE')
                holder.execute('UPDATE store SET counter = counter')
                with self.assertRaises(sqlite3.OperationalError):
                    holder.execute('COMMIT')
                reader.execute('ROLLBACK')
                self.assert_locked_out(root)
                holder.execute('ROLLBACK')
                holder.execute('BEGIN EXCLUSIVE')
                with mock.patch.object(writer, 'APPEND_LOCK_TIMEOUT', 0.2):
                    with self.assertRaises(sqlite3.OperationalError):
                        self.draft(root, 'ev-2')
                holder.execute('ROLLBACK')
            finally:
                reader.close()
                holder.close()
            self.assertEqual(self.draft(root, 'ev-2').result, 'appended')
            self.assertEqual(sorted(os.listdir(os.path.dirname(path))), ['state.sqlite'])

    def test_a_log_changed_between_the_read_and_the_append(self):
        """TASK-161 AC4 and TASK-161 AC7: a caller reads the log; another append lands; the guarded append is "changed"
        and writes nothing; a new read gives an append, and a second guarded append follows it."""
        import hashlib
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root, 'epoch-1')
            self.draft(root, 'ev-1')
            seen = hashlib.sha256(writer.read_log(root)).hexdigest()
            self.draft(root, 'ev-other')
            before = writer.read_log(root)
            self.assertEqual(self.draft(root, 'ev-mine', expected=seen).reason, 'changed')
            self.assertEqual(writer.read_log(root), before)
            one = self.draft(root, 'ev-mine', expected=hashlib.sha256(before).hexdigest())
            two = self.draft(root, 'ev-next', expected=hashlib.sha256(before + one.line).hexdigest())
            self.assertEqual((one.result, two.result), ('appended', 'appended'))
            self.assertEqual(writer.read_log(root), before + one.line + two.line)
            self.assertEqual(records.check_log(writer.read_log(root)).findings(), [])

    def test_a_relative_root(self):
        """TASK-161 AC3 and TASK-161 AC7: with a relative root and a present store the guarded append appends, and it
        takes the lock of that store (a held lock on the absolute path stops it)."""
        import hashlib
        with tempfile.TemporaryDirectory(dir=os.curdir) as folder:
            root = os.path.relpath(folder)
            self.assertFalse(os.path.isabs(root))
            writer.open_store(root, 'epoch-1')
            r = self.draft(root, 'ev-1', expected=hashlib.sha256(b'').hexdigest())
            self.assertEqual(r.result, 'appended')
            self.assertEqual(writer.read_log(root), r.line)
            con = sqlite3.connect(os.path.abspath(writer.store_path(root)), isolation_level=None)
            try:
                con.execute('BEGIN IMMEDIATE')
                self.assert_locked_out(root)
                con.execute('ROLLBACK')
            finally:
                con.close()


class EvaluateCommandChainFiles(unittest.TestCase):
    """TASK-162 AC14: the real chain of evaluate_command over a temporary root with a store: real read_ci_data,
    eval_inputs, manifest, writer.append_event and evaluate_task. Stood in: the Git reads, the contract reader, the
    file reader and the source loader. The sources below are stand-in values, not policy: each of the twelve has a
    fixture value, intent_versions included, where the real loader leaves an open gap (DEF-0156)."""

    TASK = 'TASK-162'
    BASE = 'a' * 40
    COMMIT = '3' * 40
    CONTRACT_COMMIT = '4' * 40
    TEXT = 'task: TASK-162\nowner_kept_act: false\n'
    SHA = hashlib.sha256(TEXT.encode('utf-8')).hexdigest()
    CHECKOUT = 'Fetch the pushed commit, its history and main (no third-party action, no token)'
    DETECT = 'G0 task detection (the contract commit on main)'
    MAPPED = [DETECT, 'G0 scope (V0)', 'G1 build', 'lint (pyflakes 4.0.3, pinned by version and hash)']

    def ci_text(self):
        stamp = '2026-11-26T00:00:00.0000000Z'
        log = ''.join('checks\t%s\t%s %s\n' % (step, stamp, message) for step, message in (
            (self.CHECKOUT, '  SHA: ' + self.COMMIT),
            (self.DETECT, '##[endgroup]'),
            (self.DETECT, 'G0 detect: task TASK-162 contract commit %s base %s' % (self.CONTRACT_COMMIT, self.BASE)),
            (self.DETECT, 'G0 contract sha256 ' + self.SHA)))
        api = {'id': 100, 'run_attempt': 1, 'head_sha': self.COMMIT, 'event': 'push',
               'head_branch': 'task/' + self.TASK, 'status': 'completed', 'conclusion': 'success',
               'path': '.github/workflows/aieos-checks.yml'}
        steps = [{'name': name, 'conclusion': 'success'} for name in [self.CHECKOUT] + self.MAPPED]
        view = {'databaseId': 100, 'attempt': 1, 'headSha': self.COMMIT, 'event': 'push',
                'headBranch': 'task/' + self.TASK, 'status': 'completed', 'conclusion': 'success',
                'jobs': [{'steps': steps}]}
        return json.dumps({'run-100-1.api.json': json.dumps(api), 'run-100-1.view.json': json.dumps(view),
                           'run-100-1.log': log})

    def contract(self):
        return {'task': self.TASK, 'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': 'false',
                'input_state': {'base_commit': self.BASE},
                'verification_plan': [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G1', 'check': 'build'},
                                      {'gate': 'G2', 'check': 'lint'}],
                'autonomy': {'max_level': 'L1', 'budgets': {'retries': '1'}}}

    def loaded(self):
        sources = {
            'intent_versions': {'SPEC-001': 'v2'},
            'owner_kept_rules': [{'id': 'OPS-002', 'match': ['docs/pre-genesis/measurement-protocol.md']}],
            'articles': [{'id': 'INV-002', 'scope': ['src/**'], 'evidence_required': ['ai_review']}],
            'default_profiles': {'medium': [{'dimension': 'functional', 'evidence_types': ['unit_test']}]},
            'requirement_profiles': [], 'evidence_comparison': {'weakens': False}, 'delegation': True,
            'auto_accept': {}, 'level_version': 'v1', 'ruleset_version': 'v1', 'policy_version': 'v2',
            'risk_rules': [{'match': ['src/**', 'tests/**'], 'class': 'medium'}]}
        return {'result': 'present', 'sources': sources, 'changed_paths': ['src/x.py'],
                'provenance': [{'path': 'stand-in', 'commit': self.BASE},
                               {'contract': self.SHA, 'commit': self.COMMIT}], 'findings': []}

    def git(self, fail_diff):
        message = 'Work\n\nThe body.\n\nAIEOS-Task: TASK-162\n'
        commits = {self.BASE: ([], 'Records\n\nThe body.\n', ['docs/a.md']),
                   self.COMMIT: ([self.BASE], message, ['src/x.py'])}

        # TASK-192: the evaluation reads the trees of the commits for the file modes (regular files)
        trees, objects = snapshots([(c, (p[0] if p else None), paths) for c, (p, _, paths) in commits.items()])

        def read(repo, args, *rest):
            if args[0] == 'cat-file' and args[-1] in objects:
                held = objects[args[-1]]
                out = b'tree\n' if args[1] == '-t' else _raw_tree(held) if args[1] == 'tree' else held
                return {'exit': 0, 'out': out, 'err': b'', 'error': None}
            parents, text, paths = commits[args[-1]]
            if args[0] == 'cat-file':
                head = 'tree %s\n' % trees[args[-1]] + ''.join('parent %s\n' % p for p in parents)
                head += 'author T <t> 1700000000 +0000\ncommitter T <t> 1700000000 +0000\n\n'
                out = b'commit\n' if args[1] == '-t' else (head + text).encode('utf-8')
                return {'exit': 0, 'out': out, 'err': b'', 'error': None}
            if fail_diff:
                return {'exit': 1, 'out': b'', 'err': b'', 'error': None}
            return {'exit': 0, 'out': b''.join(p.encode('utf-8') + b'\0' for p in paths), 'err': b'', 'error': None}
        return read

    def prepare(self, root):
        writer.open_store(root)
        self.assertEqual(writer.start_session(root, 's-1', 'agent-1', T0).result, 'done')
        for event_type, payload, event_id in (
                ('task.drafted', {'contract_version': 'v1', 'contract_hash': self.SHA}, 'ev-1'),
                ('task.approved', {'contract_version': 'v1', 'contract_hash': self.SHA, 'approval_record': 'rec-a'},
                 'ev-2')):
            self.assertEqual(writer.append_event(root, event_type, payload, event_id, T0, REC,
                                                 task_id=self.TASK).result, 'appended')
        lease = writer.grant_lease(root, self.TASK, 'READY', 'agent-1', 's-1', T0,
                                   T0 + datetime.timedelta(hours=1)).value
        self.assertEqual(writer.append_event(root, 'task.submitted', {'commit': self.COMMIT, 'compensating': False},
                                             'ev-3', T0, REC, task_id=self.TASK,
                                             fencing_token=lease['fencing_token']).result, 'appended')

    def run_command(self, root, fail_diff):
        def read_file(repo, commit, path, seam=None):
            if path.startswith('docs/'):
                return {'blob': 'c' * 40, 'text': self.TEXT}, None
            return None, ['%s is missing' % path]

        fetched = []

        def stand_in(run_id):  # TASK-201: no test reads a run; the saved CI data names no job id or step number
            fetched.append(run_id)
            return {'result': 'refused', 'reason': 'connect', 'run': None, 'jobs': None}

        with mock.patch.object(base_inputs, 'contract_at', lambda *a: ((self.contract(), self.SHA), None)), \
                mock.patch.object(base_files, 'read_file', read_file), \
                mock.patch.object(evaluation_sources, 'load_sources', lambda *a: self.loaded()):
            answer = evaluate_command.evaluate(root, root, self.TASK, self.ci_text(), REC,
                                               T0 + datetime.timedelta(minutes=5), read=self.git(fail_diff),
                                               fetch=stand_in)
        self.assertEqual(fetched, [])
        return answer

    def test_a_refused_decision_leaves_the_records_and_a_rerun_adds_none_again(self):
        """TASK-162 AC14: a first run refused at step 8 by a failing Git read leaves the CI records and the manifest
        record; a second run appends none of them again and records the decision."""
        with tempfile.TemporaryDirectory() as root:
            self.prepare(root)
            first = self.run_command(root, True)
            self.assertEqual((first['result'], first['reason']), ('refused', 'evaluate'), first['findings'])
            self.assertTrue(first['findings'][0].startswith('evaluate: refused git'), first['findings'])
            after_first = records.check_log(read(writer.log_path(root)))
            self.assertEqual(after_first.findings(), [])
            added = [x.event for x in after_first.lines if x.event['type'] == 'record.added']
            self.assertEqual([e['payload']['record_id'] for e in added], first['appended'])
            self.assertGreater(len(added), 1)
            self.assertEqual(added[-1]['payload']['evidence_type'], 'evaluation_manifest')
            self.assertEqual(added[-1]['payload']['refers_to'], first['manifest_sha256'])
            self.assertEqual(hashlib.sha256(first['manifest'].encode('utf-8')).hexdigest(), first['manifest_sha256'])

            second = self.run_command(root, False)
            self.assertEqual((second['result'], second['reason'], second['appended']), ('evaluated', None, []),
                             second['findings'])
            self.assertIsNotNone(second['decision'])
            self.assertEqual(second['manifest_sha256'], first['manifest_sha256'])
            lines = records.check_log(read(writer.log_path(root))).lines
            self.assertEqual(len(lines), len(after_first.lines) + 1)
            self.assertEqual((lines[-1].event['type'], lines[-1].event['event_id']),
                             ('decision.acceptance', second['event_id']))


class ViolationFiles(unittest.TestCase):
    """TASK-181 AC6's test on real files: the violation path over the writer's own functions, with violation.record's
    default append and release."""

    def test_a_violation_recorded_stopped_and_fenced(self):
        """TASK-181 AC6 (DEF-0067 AC8 and DEF-0069 AC7, "the real writer's files not tested"; DEF-0067 D13): over a
        fresh temporary folder that is never the repository root (replay.py's F-a), the real writer appends
        violation.detected and the STOP: violation decision under the lease's token and releases it; a repeat under the
        old token while another lease is held gives duplicates and keeps that lease; a new event under the old token is
        refused by the fence and recorded."""
        task, hook = 'TASK-181', 'a hook (test)'

        def observation(rid):
            return dict(sv_observation(task), record_id=rid, recorder=hook)

        def after(minutes):
            return T0 + datetime.timedelta(minutes=minutes)

        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
        with tempfile.TemporaryDirectory() as root:
            real = os.path.realpath(root)
            self.assertFalse(real == repo or real.startswith(repo + os.sep))
            writer.open_store(root)
            for session in ('s-1', 's-2'):
                self.assertEqual(writer.start_session(root, session, 'agent-1', T0).result, 'done')
            drafted = writer.append_event(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64},
                                          'drafted-1', T0, REC, task_id=task)
            self.assertEqual(drafted.result, 'appended')
            first = writer.grant_lease(root, task, 'READY', 'agent-1', 's-1', T0, after(60)).value
            token = first['fencing_token']

            r = violation.record(root, task, dict(token), observation('obs-1'), 'violation-1', hook, after(1))
            self.assertEqual((r['result'], r['reason'], r['appended'], r['duplicate']),
                             ('done', None, ['violation-1', 'violation-1/decision'], []))
            self.assertEqual(r['released']['fencing_token'], token)
            self.assertIsNone(writer.held_lease(root, task))
            report = records.check_log(writer.read_log(root))
            self.assertEqual(report.findings(), [])
            events = [line.event for line in report.lines]
            self.assertEqual([(e['type'], e.get('fencing_token')) for e in events[-2:]],
                             [('violation.detected', token), ('decision.execution', token)])
            self.assertEqual((events[-1]['payload']['decision'], events[-1]['payload']['refers_to']),
                             ('STOP: violation', 'violation-1'))

            second = writer.grant_lease(root, task, 'READY', 'agent-1', 's-2', after(2), after(60)).value
            log = writer.read_log(root)
            again = violation.record(root, task, dict(token), observation('obs-1'), 'violation-1', hook, after(1))
            self.assertEqual((again['result'], again['appended'], again['duplicate'], again['released']),
                             ('done', [], ['violation-1', 'violation-1/decision'], None))
            self.assertEqual(writer.read_log(root), log)
            self.assertEqual(writer.held_lease(root, task), second)

            fenced = violation.record(root, task, dict(token), observation('obs-2'), 'violation-2', hook, after(3))
            self.assertEqual((fenced['result'], fenced['reason'], fenced['appended']), ('refused', 'fence', []))
            self.assertEqual(writer.held_lease(root, task), second)
            report = records.check_log(writer.read_log(root))
            self.assertEqual(report.findings(), [])
            added = [line.event for line in report.lines][len(events):]
            self.assertEqual([(e['type'], e['payload'].get('evidence_type'), e['payload'].get('refers_to'))
                              for e in added], [('record.added', 'refused_submission', 'violation-2')])
            self.assertTrue(os.path.isfile(writer.log_path(root)))


class TASK290RealStoreFiles(unittest.TestCase):
    """Task TASK-290 over a real store in a temporary folder: submit with the writer's own append, record, release and
    held; only the Git read is a stand-in (moved here from tests/unit/test_submit.py, whose rules refuse tempfile)."""

    NOW = datetime.datetime(2026, 10, 12, 9, 30, 0, tzinfo=UTC)
    TASK = 'TASK-025'
    COMMIT = 'a' * 40

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        writer.open_store(self.root, 'e0')
        self.assertEqual(writer.start_session(self.root, 's-1', 'agent-1', self.NOW).result, 'done')
        lease = writer.grant_lease(self.root, self.TASK, 'READY', 'agent-1', 's-1', self.NOW,
                                   self.NOW + datetime.timedelta(hours=1))
        self.assertEqual(lease.value['fencing_token'], {'epoch': 'e0', 'counter': 1})

    def tearDown(self):
        self._tmp.cleanup()

    def submit_at(self, now, fence='e0:1'):
        message = 'Subject line\n\nBody text.\n\nAIEOS-Task: TASK-025\nAIEOS-Fence: %s\n' % fence
        raw = ('tree %s\nauthor Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n%s'
               % ('b' * 40, message)).encode('utf-8')

        def read(repo, args, *rest):
            out = b'commit\n' if args[1] == '-t' else raw
            return {'exit': 0, 'out': out, 'err': b'', 'error': None}

        return submit.submit(self.root, self.root, self.COMMIT, self.TASK, 'ev-1', 'worker', now, read=read)

    def types(self):
        return [json.loads(x.decode('utf-8'))['type'] for x in writer.read_log(self.root).split(b'\n') if x]

    def test_the_row_then_the_event(self):
        """TASK-290: a submission under the held lease records its row and appends its event, and the lease is
        released; held_submissions gives the row."""
        r = self.submit_at(self.NOW)
        self.assertEqual((r['result'], r['findings']), ('submitted', []))
        self.assertEqual(writer.held_submissions(self.root),
                         [{'commit': self.COMMIT, 'task_id': self.TASK,
                           'fencing_token': {'epoch': 'e0', 'counter': 1}}])
        self.assertEqual(self.types(), ['task.submitted'])
        self.assertIsNone(writer.held_lease(self.root, self.TASK))

    def test_a_wrong_token_is_fenced_and_recorded_with_no_row(self):
        """TASK-290: a commit whose token is not the held lease's records no row; the writer's fence refuses it and
        records the refusal as before; the lease stays."""
        r = self.submit_at(self.NOW, fence='e0:2')
        self.assertEqual((r['result'], r['reason']), ('refused', 'fence'))
        self.assertIn('store: the refusal record was appended', r['findings'])
        self.assertEqual(writer.held_submissions(self.root), [])
        self.assertEqual(self.types(), ['record.added'])
        self.assertIsNotNone(writer.held_lease(self.root, self.TASK))

    def test_the_lease_is_checked_before_the_row(self):
        """TASK-301: a wrong token is refused "lease" also when the store holds a conflicting row of the commit."""
        other = writer.grant_lease(self.root, 'TASK-026', 'READY', 'agent-1', 's-1', self.NOW,
                                   self.NOW + datetime.timedelta(hours=1)).value
        self.assertEqual(writer.record_submission(self.root, self.COMMIT, 'TASK-026', other['fencing_token'],
                                                  self.NOW).reason, 'recorded')
        r = writer.record_submission(self.root, self.COMMIT, self.TASK, {'epoch': 'e0', 'counter': 9}, self.NOW)
        self.assertEqual((r.result, r.reason), ('refused', 'lease'))

    def test_an_expired_lease_records_no_row(self):
        """TASK-290: at the lease's expiry no row is recorded and the append's fence refuses the submission."""
        r = self.submit_at(self.NOW + datetime.timedelta(hours=1))
        self.assertEqual((r['result'], r['reason']), ('refused', 'fence'))
        self.assertEqual(writer.held_submissions(self.root), [])

    def test_a_conflicting_row_refuses_before_the_append(self):
        """TASK-290: a commit whose row the store holds under another task is refused, reason "submission", under a
        held lease of its own task, with nothing appended and the lease kept."""
        other = writer.grant_lease(self.root, 'TASK-026', 'READY', 'agent-1', 's-1', self.NOW,
                                   self.NOW + datetime.timedelta(hours=1)).value
        self.assertEqual(writer.record_submission(self.root, self.COMMIT, 'TASK-026', other['fencing_token'],
                                                  self.NOW).reason, 'recorded')
        r = self.submit_at(self.NOW)
        self.assertEqual((r['result'], r['reason']), ('refused', 'submission'))
        self.assertEqual(writer.read_log(self.root), b'')
        self.assertIsNotNone(writer.held_lease(self.root, self.TASK))


class TASK300WatermarkFiles(unittest.TestCase):
    """Task TASK-300 (DEF-0213): the hole of specification 1 revision 7 end to end, over real files: a task.submitted
    line without its row past the watermark, then an append by the core, then recovery."""

    COMMIT = b'tree ' + b'b' * 40 + b'\nauthor T <t> 1700000000 +0000\ncommitter T <t> 1700000000 +0000\n\nInitial\n'

    def test_a_line_without_its_row_stays_past_the_watermark(self):
        """TASK-300 AC3 and TASK-300 AC6: recovery adopts the first log, a foreign line and a later append leave the
        watermark before the foreign line, a second recovery does not move it either, and a cut below it, on a copy
        of the store holding the cut log, is refused."""
        def read(repo, args, *rest):
            return {'exit': 0, 'out': self.COMMIT, 'err': b'', 'error': None}

        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            lease = writer.held_leases(root)[0]
            first = {'record_id': 'r0', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                     'recorder': REC, 'subject': 'a first subject'}
            self.assertEqual(writer.append_event(root, 'record.added', first, 'ev-first', T0, REC).result, 'appended')
            second = dict(first, record_id='r0b', subject='a second subject')
            r = writer.append_event(root, 'record.added', second, 'ev-second', T0, REC)
            self.assertEqual(r.result, 'appended')
            self.assertIsNone(writer.read_watermark(root))
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual(r['result'], 'recovered', r['findings'])
            self.assertEqual(len([f for f in r['findings'] if f.startswith('step 0: the store held no watermark')]), 1)
            before = writer.read_log(root)
            mark = {'length': len(before), 'sha256': hashlib.sha256(before).hexdigest()}
            self.assertEqual(writer.read_watermark(root), mark)
            foreign = eventlog.append(before, 'task.submitted', {'commit': 'c' * 40, 'compensating': False},
                                      'ev-foreign', T0, task_id=lease['task_id'],
                                      fencing_token=lease['fencing_token'], lease=lease, recorder=REC,
                                      record_id='r-foreign')
            with open(writer.log_path(root), 'ab') as f:
                f.write(foreign.line)
            record = {'record_id': 'r1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                      'recorder': REC, 'subject': 'a subject'}
            self.assertEqual(writer.append_event(root, 'record.added', record, 'ev-after', T0, REC).result, 'appended')
            self.assertEqual(writer.read_watermark(root), mark)
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual(r['result'], 'recovered', r['findings'])
            self.assertEqual([f for f in r['findings'] if f.startswith('step 0: ')], [])
            self.assertEqual(writer.read_watermark(root), mark)
            for name, kept in (('one byte short', before[:-1]),
                               ('at a line boundary', before[:before.index(b'\n') + 1])):
                with self.subTest(cut=name), tempfile.TemporaryDirectory() as cut:
                    writer.open_store(cut)
                    source = sqlite3.connect(writer.store_path(root))
                    target = sqlite3.connect(writer.store_path(cut))
                    try:
                        source.backup(target)
                    finally:
                        target.close()
                        source.close()
                    with open(writer.log_path(cut), 'ab') as f:
                        f.write(kept)
                    self.assertEqual(writer.read_watermark(cut), mark)
                    r = startup.recover(cut, cut, REC, T0, head='a' * 40, read=read)
                    self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
                    self.assertEqual(r['findings'][-1], startup._REFUSED_WATERMARK)

    def test_the_command_takes_a_cut_log_as_it_stands(self):
        """TASK-369 AC5: over real files. A cut log refuses the start; readopt shows the state and writes nothing;
        another SHA-256 and a log changed between the core's read and its append write nothing; the SHA-256 shown
        adopts the log, and the next start goes on."""
        def read(repo, args, *rest):
            return {'exit': 0, 'out': self.COMMIT, 'err': b'', 'error': None}

        def call(root, *argv):
            sink = io.StringIO()
            code = cli.main(['readopt', '--root', root, '--json'] + list(argv), sink, {}, lambda: T0)
            return code, json.loads(sink.getvalue())

        def copy(log, to):
            writer.open_store(to)
            source, target = sqlite3.connect(writer.store_path(whole)), sqlite3.connect(writer.store_path(to))
            try:
                source.backup(target)
            finally:
                target.close()
                source.close()
            with open(writer.log_path(to), 'ab') as f:
                f.write(log)

        def late(given):
            log = writer.read_log(given)
            with open(writer.log_path(given), 'ab') as f:
                f.write(full[len(cut):])
            return log

        with tempfile.TemporaryDirectory() as whole, tempfile.TemporaryDirectory() as root, \
                tempfile.TemporaryDirectory() as other:
            tied_store(whole)
            for n in (0, 1):
                record = {'record_id': 'r%d' % n, 'fact_kind': 'observation', 'recorder': REC,
                          'source_class': 'deterministic_tool_local', 'subject': 'subject %d' % n}
                r = writer.append_event(whole, 'record.added', record, 'ev-%d' % n, T0, REC)
                self.assertEqual(r.result, 'appended')
            r = startup.recover(whole, whole, REC, T0, head='a' * 40, read=read)
            self.assertEqual(r['result'], 'recovered', r['findings'])
            self.assertEqual(call(whole)[1]['state'], 'covered')
            full, mark = writer.read_log(whole), writer.read_watermark(whole)
            cut = full[:full.index(b'\n') + 1]
            copy(cut, root)
            copy(cut, other)
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual((r['result'], r['reason']), ('refused', 'log'))
            with open(writer.store_path(root), 'rb') as f:
                store = f.read()
            code, shown = call(root)
            self.assertEqual((code, shown), (0, {'state': 'not_covered', 'count': 0, 'length': len(cut),
                                                 'sha256': hashlib.sha256(cut).hexdigest()}))
            with open(writer.store_path(root), 'rb') as f:
                self.assertEqual(f.read(), store)
            self.assertEqual((writer.read_log(root), writer.read_watermark(root)), (cut, mark))
            self.assertEqual(call(root, '--adopt', 'f' * 64)[0], 1)
            self.assertEqual((writer.read_log(root), writer.read_watermark(root)), (cut, mark))
            r = startup.readopt(other, REC, T0, read_log=late, expected=shown['sha256'])
            self.assertEqual((r['result'], r['reason']), ('refused', 'changed'))
            self.assertEqual((writer.read_log(other), writer.read_watermark(other)), (full, mark))
            code, answer = call(root, '--adopt', shown['sha256'])
            self.assertEqual((code, answer['result'], answer['count']), (0, 'done', 0))
            after = writer.read_log(root)
            self.assertTrue(after.startswith(cut))
            added = json.loads(after[len(cut):].decode('utf-8'))
            self.assertEqual((added['type'], added['payload']['recorder']), ('record.added', 'aieos cli readopt'))
            self.assertEqual(writer.read_watermark(root),
                             {'length': len(after), 'sha256': hashlib.sha256(after).hexdigest()})
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual(r['result'], 'recovered', r['findings'])

    def test_a_start_with_no_store(self):
        """TASK-301: over real files with no local store one finding says so, nothing is released or expired and no
        store is created."""
        def read(repo, args, *rest):
            return {'exit': 0, 'out': self.COMMIT, 'err': b'', 'error': None}

        with tempfile.TemporaryDirectory() as root:
            first = {'record_id': 'r0', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                     'recorder': REC, 'subject': 'a first subject'}
            self.assertEqual(writer.append_event(root, 'record.added', first, 'ev-first', T0, REC).result, 'appended')
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual((r['result'], r['released'], r['expired']), ('recovered', [], []), r['findings'])
            self.assertEqual(r['findings'], [startup._NO_STORE])
            self.assertFalse(os.path.exists(writer.store_path(root)))

    def test_a_start_with_no_store_releases_no_lease_of_a_submission(self):
        """DEF-0232 (4) (TASK-303): a task.submitted line and its trailer commit over real files with no local store
        give no release, since the real store holds no lease, where a stand-in store could give one. DEF-0238 (10):
        with no lease at all the no-release assertion holds by construction; it discriminates only against a
        recovery that is given a lease the store does not hold (m24 of TASK-303), and the test says no more."""
        token = {'epoch': 'store-1', 'counter': 3}
        lease = {'task_id': 'TASK-009', 'fencing_token': token, 'expires_at': T0 + datetime.timedelta(hours=1)}
        raw = ('tree %s\nauthor T <t> 1700000000 +0000\ncommitter T <t> 1700000000 +0000\n\nWork\n\nBody.\n\n'
               'AIEOS-Task: TASK-009\nAIEOS-Fence: store-1:3\n' % ('b' * 40)).encode('utf-8')

        def read(repo, args, *rest):
            return {'exit': 0, 'out': raw, 'err': b'', 'error': None}

        with tempfile.TemporaryDirectory() as root:
            first = {'record_id': 'r0', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                     'recorder': REC, 'subject': 'a first subject'}
            self.assertEqual(writer.append_event(root, 'record.added', first, 'ev-first', T0, REC).result, 'appended')
            line = eventlog.append(writer.read_log(root), 'task.submitted', {'commit': 'a' * 40, 'compensating': False},
                                   'ev-sub', T0, task_id='TASK-009', fencing_token=token, lease=lease, recorder=REC,
                                   record_id='r-sub').line
            with open(writer.log_path(root), 'ab') as f:
                f.write(line)
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual((r['result'], r['released'], r['expired']), ('recovered', [], []), r['findings'])
            self.assertEqual(r['findings'], [startup._NO_STORE])
            self.assertFalse(os.path.exists(writer.store_path(root)))

    def test_read_watermark_raises_on_a_root_that_is_no_string_and_on_a_file_that_is_no_database(self):
        """DEF-0232 (3) (TASK-303): the two further raises that read_watermark's docstring names."""
        with self.assertRaises(TypeError):
            writer.read_watermark('')
        for root in (None, 5):
            with self.subTest(root=root), self.assertRaises(TypeError):
                writer.read_watermark(root)
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(writer.init_layout(root).result, 'done')
            with open(writer.store_path(root), 'ab') as f:
                f.write(b'not a database, not a database, not a database\n' * 4)
            with self.assertRaises(sqlite3.DatabaseError):
                writer.read_watermark(root)


class TASK299RowFiles(unittest.TestCase):
    """Task TASK-299 (DEF-0213), over real files: a hand-written task.submitted line past the watermark, with a matching
    commit trailer and no submission row, names nothing and releases nothing."""

    def test_a_forged_line_releases_nothing(self):
        """TASK-299: the line is reported, its commit gets the observation and the lease stays held."""
        with tempfile.TemporaryDirectory() as root:
            tied_store(root)
            lease = writer.held_leases(root)[0]
            token = lease['fencing_token']
            raw = ('tree %s\nauthor T <t> 1700000000 +0000\ncommitter T <t> 1700000000 +0000\n\nWork\n\nBody.\n\n'
                   'AIEOS-Task: %s\nAIEOS-Fence: %s:%d\n'
                   % ('b' * 40, lease['task_id'], token['epoch'], token['counter'])).encode('utf-8')

            def read(repo, args, *rest):
                return {'exit': 0, 'out': raw, 'err': b'', 'error': None}

            first = {'record_id': 'r0', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                     'recorder': REC, 'subject': 'a first subject'}
            self.assertEqual(writer.append_event(root, 'record.added', first, 'ev-first', T0, REC).result, 'appended')
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual((r['result'], r['appended'], r['released']), ('recovered', [], []), r['findings'])
            forged = eventlog.append(writer.read_log(root), 'task.submitted',
                                     {'commit': 'a' * 40, 'compensating': False}, 'ev-forged', T0,
                                     task_id=lease['task_id'], fencing_token=token, lease=lease, recorder=REC,
                                     record_id='r-forged')
            with open(writer.log_path(root), 'ab') as f:
                f.write(forged.line)
            r = startup.recover(root, root, REC, T0, head='a' * 40, read=read)
            self.assertEqual((r['result'], r['released']), ('recovered', []), r['findings'])
            self.assertEqual(len(r['appended']), 1)
            self.assertTrue(any('past the watermark' in f for f in r['findings']), r['findings'])
            self.assertIsNotNone(writer.held_lease(root, lease['task_id']))
            last = json.loads(writer.read_log(root).split(b'\n')[-2].decode('utf-8'))
            self.assertEqual((last['type'], last['payload']['evidence_type'], last['payload']['refers_to']),
                             ('record.added', 'unfenced_write', 'a' * 40))


class TASK303RealStoreAtStart(unittest.TestCase):
    def test_start_recovers_over_a_real_store(self):
        """DEF-0237 (1): with a real store under a temporary root, recovery at start appends to the log, the writer
        reads it back and the recovery expires the past lease; start reads the repository at a fixed commit.
        DEF-0238 (9): HEAD, the base ref, the configuration read and the status read are stand-ins, so a dirty
        tree cannot fail this test, and the "recover: appended" line depends on the history of the repository at
        f216376e."""
        repo = str(pathlib.Path(__file__).resolve().parents[2])
        commit = 'f216376e75a25945d9056d195e7282b589457a0b'
        heads = [['rev-parse', '--verify', '--end-of-options', ref] for ref in ('HEAD', 'refs/heads/main')]
        clean = [list(gitread.CONFIG_LIST), list(gitread.STATUS_HEAD) + [':(exclude)' + writer.STATE_DIR]]

        def read(where, args, timeout=30):
            if list(args) in heads:
                return {'exit': 0, 'out': (commit + '\n').encode('ascii'), 'err': b'', 'error': None}
            if list(args) in clean:
                return {'exit': 0, 'out': b'', 'err': b'', 'error': None}
            return gitread.run(where, args, timeout)

        now = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=UTC)
        past = now - datetime.timedelta(hours=2)
        reconciled = {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': [],
                      'reconcile': {'result': 'reconciled', 'reason': None, 'findings': [], 'appended': [],
                                    'duplicate': [], 'already': [], 'uncovered': []}}
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            self.assertEqual(writer.start_session(root, 's0', 'h', past).result, 'done')
            self.assertEqual(writer.grant_lease(root, 'TASK-088', 'READY', 'h', 's0', past,
                                                now - datetime.timedelta(hours=1)).result, 'done')
            out = launcher.start(root, repo, 'TASK-088', 'integration', 'agent-1', REC, now,
                                 now + datetime.timedelta(hours=1), read=read, trigger=lambda *a, **k: reconciled,
                                 read_declaration=lambda *a, **k: {'result': 'absent', 'max_risk': None,
                                                                  'findings': []})
            self.assertNotIn(out['reason'], ('recover', 'head', 'base', 'root'), out['findings'])
            self.assertEqual((out['result'], out['reason']), ('refused', 'view'), out['findings'])
            self.assertIn('state: the log holds no task.approved of TASK-088', out['findings'])
            self.assertEqual(out['head_commit'], commit)
            lines = [f for f in out['findings'] if f.startswith('recover: ')]
            self.assertTrue(any(f.startswith('recover: appended 103: ') for f in lines), lines)
            self.assertIn('recover: expired 1: TASK-088', lines)
            self.assertEqual(records.check_log(writer.read_log(root)).findings(), [])
            self.assertEqual(writer.read_log(root).count(b'\n'), 103)
            self.assertEqual(writer.held_leases(root), [])


HERE = pathlib.Path(__file__).resolve()
REPO = str(HERE.parents[2])
ROOT = str(HERE.parents[2] / 'no-such-launcher-root')
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)
LATER = NOW + datetime.timedelta(hours=1)
FENCING = {'epoch': 'e1', 'counter': 1}
LEASE = {'task_id': TASK, 'fencing_token': FENCING, 'expires_at': LATER}
HEAD_ARGS = ['rev-parse', '--verify', '--end-of-options', 'HEAD']
BASE_ARGS = ['rev-parse', '--verify', '--end-of-options', 'refs/heads/main']
STATUS_ARGS = list(gitread.STATUS_HEAD) + [':(exclude)' + writer.STATE_DIR]
CONFIG_ARGS = list(gitread.CONFIG_LIST)

S_TEXT = '\u0110\u1eb7c t\u1ea3 \u2014 m\u1ed9t d\xf2ng\n'
S_HASH = hashlib.sha256(S_TEXT.encode('utf-8')).hexdigest()
RC_TEXT = pathlib.Path(resume_check.__file__).read_bytes().decode('utf-8')  # the installed one (TASK-385)
CONSTITUTION = '\n'.join([
    '# A stand-in constitution', '', '## 1. The articles', '',
    '### INV-001 \xb7 architecture \xb7 One', '',
    '- Severity: blocking. Scope: the core\'s source tree. Applicability: implementation. Enforcement: x.', ''])
POLICY = '\n'.join(['# A stand-in policy', '', '## 3. The rules', '', '```yaml', 'policy_version: v9', '',
                    'risk_rules:', '  - match: { paths: ["src/**"] }', '    risk: medium', '```']) + '\n'


def contract(base, depends, risk='high'):
    lines = ['task: %s' % TASK, 'contract_version: v1', 'task_type: implementation', 'traces_to:',
             '  - docs/specs/s.md#1', 'input_state:', '  base_commit: %s' % base,
             '  depends_on: [%s]' % ', '.join(depends), '  intent_versions:', '    docs/specs/s.md: %s' % S_HASH,
             'write_set:', '  paths:', '    - src/aieos_bootstrap/mod.py', 'read_set:', '  paths:',
             '    - src/aieos_bootstrap/mod.py', '  interfaces: []', 'constitution: [INV-001]', 'acceptance_criteria:',
             '  - AC1: >-', '      One.', 'risk: %s' % risk, 'autonomy:', '  budgets: {tokens: 600k, retries: 2}']
    return '\n'.join(lines) + '\n'


def raw_tree(text):
    """The cat-file tree bytes of a tree held as its cat-file -p text (TASK-284)."""
    raw = b''
    for line in text.split(b'\n')[:-1]:
        head, name = line.split(b'\t', 1)
        mode, _, oid = head.split(b' ')
        raw += mode.lstrip(b'0') + b' ' + name + b'\x00' + bytes.fromhex(oid.decode('ascii'))
    return raw


def gid(kind, data):
    return hashlib.sha1(b'%s %d\x00' % (kind.encode('ascii'), len(data)) + data, usedforsecurity=False).hexdigest()


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


class Repo:
    """A stand-in for gitread.run over commits held in memory, ids being Git's own hashes; it answers the HEAD form
    with its head, the config form (TASK-110) with its config answer (clean, b'', by default; a value or a callable
    when set), the status form (TASK-109) with its status answer (clean, b'', by default; a value or a callable
    when set) and records its calls as (repo, args, timeout)."""

    def __init__(self):
        self.objects, self.files, self.parents, self.calls = {}, {}, {}, []
        self.head = None
        self.config = b''
        self.status = b''

    def _put(self, kind, data):
        oid = gid(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def _tree(self, node):
        entries = []
        for name in sorted(node):
            value = node[name]
            if isinstance(value, dict):
                entries.append(('040000', 'tree', self._tree(value), name))
            else:
                entries.append(('100644', 'blob', self._put('blob', value.encode('utf-8')), name))
        return self._put('tree', ''.join('%s %s %s\t%s\n' % e for e in entries).encode('utf-8'))

    def commit(self, files, parents=(), message='m'):
        tree = {}
        for path, text in files.items():
            node = tree
            names = path.split('/')
            for name in names[:-1]:
                node = node.setdefault(name, {})
            node[names[-1]] = text
        head = 'tree %s\n' % self._tree(tree) + ''.join('parent %s\n' % p for p in parents)
        data = (head + 'author A B 1 +0000\ncommitter A B 1 +0000\n\n%s\n' % message).encode('ascii')
        oid = self._put('commit', data)
        self.files[oid] = dict(files)
        self.parents[oid] = list(parents)
        return oid

    def _changed(self, oid):
        mine = self.files[oid]
        theirs = self.files[self.parents[oid][0]] if self.parents[oid] else {}
        return sorted(p for p in set(mine) | set(theirs) if mine.get(p) != theirs.get(p))

    def __call__(self, repo, args, timeout=30):
        self.calls.append((repo, list(args), timeout))
        if list(args) == HEAD_ARGS or list(args) == BASE_ARGS:
            return ok((self.head + '\n').encode('ascii'))
        if list(args) == CONFIG_ARGS:
            return self.config(repo, args, timeout) if callable(self.config) else ok(self.config)
        if list(args) == STATUS_ARGS:
            return self.status(repo, args, timeout) if callable(self.status) else ok(self.status)
        oid = args[-1]
        if oid not in self.objects:
            return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}
        if args[0] == 'rev-parse':
            return ok((oid + '\n').encode('ascii'))
        if args[0] == 'rev-list':
            return ok((' '.join([oid] + self.parents.get(oid, [])) + '\n').encode('ascii'))
        if args[0] == 'diff-tree':
            return ok(b''.join(p.encode('utf-8') + b'\x00' for p in self._changed(oid)))
        if args[1] == '-t':
            return ok((self.objects[oid][0] + '\n').encode('ascii'))
        if args[1] == 'tree':
            return ok(raw_tree(self.objects[oid][1]))
        return ok(self.objects[oid][1])


def world(extra=None, depends=(), risk='high'):
    """base (one source file) and head (adds the contract, the intent file, the constitution, the policy and a
    stand-in resume_check.py with non-ASCII text); the repo's head is head."""
    repo = Repo()
    base = repo.commit({'src/aieos_bootstrap/mod.py': 'X = 1\n'}, message='base')
    tree = {'src/aieos_bootstrap/mod.py': 'X = 1\n', 'docs/specs/s.md': S_TEXT,
            'docs/pre-genesis/constitution.md': CONSTITUTION, 'docs/specs/risk-rules-gov-aieos.md': POLICY,
            'src/aieos_bootstrap/resume_check.py': RC_TEXT, 'docs/tasks/%s.yaml' % TASK: contract(base, depends, risk)}
    tree.update(extra or {})
    repo.head = repo.commit(tree, [base], 'head')
    return repo


class Log:
    """An event log kept as bytes, every line decided by eventlog.append."""

    def __init__(self):
        self.data = b''
        self.n = 0

    def add(self, event_type, payload, task_id=TASK):
        self.n += 1
        r = eventlog.append(self.data, event_type, payload, 'ev-%d' % self.n, NOW, task_id=task_id)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        self.data += r.line
        return self

    def approve(self, contract_hash='a' * 64, task_id=TASK):
        return self.add('task.approved', {'contract_version': 'v1', 'contract_hash': contract_hash,
                                          'approval_record': 'r'}, task_id)


def approved_log(repo):
    """A log holding the task's task.approved with the contract hash git_inputs gives at the repo's head."""
    given, found = resume_inputs.git_inputs(REPO, repo.head, TASK, b'', repo)
    if found is not None:
        raise AssertionError(found)
    del repo.calls[:]
    return Log().approve(given['contract_hash'])


POLICY_PATH = reconcile_values.POLICY_PATH
MATRIX_PATH = reconcile_values.MATRIX_PATH
FENCE = '`' * 3
EVAL_POLICY = '\n'.join([
    '# p', '', '## 3. The sources', '', FENCE + 'yaml', 'owner_kept_rules: []', 'articles:', '  - id: INV-001',
    '    scope: [src/**]', '    evidence_required: [ai_review]', 'default_profiles: gap',
    'requirement_profiles: []', 'delegation: false', 'auto_accept: gap', FENCE, ''])
WITH = {POLICY_PATH: EVAL_POLICY, MATRIX_PATH: '# m\n'}


class TASK315RealStoreTrigger(unittest.TestCase):
    """TASK-315 AC2 and AC3 on a real store: a temporary folder, writer.open_store and the real writer's log
    file. start runs the real stale trigger (trigger=None) over a repository held in memory (read=) and that
    log file; recovery and the declaration read are stand-ins, except in the test of a log cut inside its last line
    at the real recover, which runs the real recover (TASK-316, DEF-0251 (viii)). The helpers above are copied from
    tests/unit/test_launcher_stale.py, not imported (a test module imports no other test module)."""

    RECOVERED = {'result': 'recovered', 'reason': None, 'findings': [], 'appended': [], 'released': [],
                 'expired': [], 'left_out': []}
    ABSENT = {'result': 'absent', 'max_risk': None, 'findings': []}

    def start(self, root, mem):
        return launcher.start(root, REPO, TASK, 'integration', 'agent-1', REC, NOW, LATER, read=mem,
                              recover=lambda *a, **k: dict(self.RECOVERED),
                              read_declaration=lambda *a, **k: dict(self.ABSENT))

    def test_a_log_cut_inside_its_last_line_is_refused_and_its_bytes_are_the_same_after(self):
        """TASK-315 AC2 (REPRO A6F2): a log file whose last line is cut is refused with reason
        "stale_trigger" and the trigger's findings, and the file's bytes are the same after start."""
        mem = world(WITH)
        torn = approved_log(mem).data[:-7]
        self.assertTrue(torn and not torn.endswith(b'\n'))
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            with open(writer.log_path(root), 'ab') as f:
                f.write(torn)
            before = read(writer.log_path(root))
            self.assertEqual(before, torn)
            out = self.start(root, mem)
            self.assertEqual((out['result'], out['reason']), ('refused', 'stale_trigger'), out['findings'])
            self.assertEqual(out['findings'][0], "stale_trigger: result 'refused', step 'values'")
            self.assertTrue(out['findings'][1].startswith('stale_trigger: log: line 1: '), out['findings'])
            self.assertEqual(read(writer.log_path(root)), before)

    def test_a_log_cut_inside_its_last_line_stops_at_the_real_recover_before_the_trigger(self):
        """TASK-315 AC2 through the real start with the REAL recover (no recover stand-in; the review point R2 p4):
        startup.recover reads the log before the trigger does and refuses with reason "log" on recovery.reconcile's
        "log: " findings (startup.py :480-:482); launcher.start maps that refusal to reason "recover" with the first
        finding "recover: result 'refused', reason 'log'" (launcher.py :894-:895), before step 3b4 runs, so no
        stale_trigger finding exists and a spy on the trigger is never called (DEF-0251 (x), kills m6); the finding
        of the torn line is pinned (DEF-0251 (ix), kills m5); the log bytes are the same after start and no lease is
        held."""
        mem = world(WITH)
        torn = approved_log(mem).data[:-7]
        self.assertTrue(torn and not torn.endswith(b'\n'))
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            with open(writer.log_path(root), 'ab') as f:
                f.write(torn)
            before = read(writer.log_path(root))
            self.assertEqual(before, torn)
            tables = dump(root)  # the store's tables before start: no session row and no lease may be added
            calls = []  # a spy on the trigger (DEF-0251 (x)): a start refused at recover never calls it
            out = launcher.start(root, REPO, TASK, 'integration', 'agent-1', REC, NOW, LATER, read=mem,
                                 read_declaration=lambda *a, **k: dict(self.ABSENT),
                                 trigger=lambda *a, **k: calls.append(a))
            self.assertEqual((out['result'], out['reason']), ('refused', 'recover'), out['findings'])
            self.assertEqual(out['findings'][0], "recover: result 'refused', reason 'log'")
            self.assertTrue(any(f.startswith('recover: log: ') for f in out['findings']), out['findings'])
            self.assertIn('recover: log: 2:lf: the log does not end with LF', out['findings'], out['findings'])
            self.assertFalse(any(f.startswith('stale_trigger') for f in out['findings']), out['findings'])
            self.assertEqual(calls, [])
            self.assertEqual((out['environment'], out['fencing_token']), (None, None))
            self.assertEqual(dump(root), tables)  # a torn log adopts no watermark (startup.py :459-:461)
            self.assertEqual(writer.held_leases(root), [])
            self.assertEqual(read(writer.log_path(root)), before)

    def test_a_stale_record_is_appended_by_the_real_writer(self):
        """TASK-315 AC3 (REPRO A1): a DONE task whose record names an intent that no matrix row gives a
        version makes the trigger append one evidence.stale event through the real writer; the line adds no
        finding of check_log, and start is not refused by the trigger (a later step, the view, refuses it)."""
        mem = world(WITH)
        commit = mem.parents[mem.head][0]
        log = Log()
        rec = {'record_id': 'r-1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
               'recorder': 'ci', 'subject': TASK, 'commit': commit, 'intent_versions': {'docs/specs/s.md': 'v1'},
               'gate': 'G2', 'outcome': 'pass'}
        decision = {'record_id': 'dec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
                    'recorder': 'aieos-core', 'subject': TASK, 'decision': 'ACCEPT', 'evaluated_commit': commit}
        for event_type, payload, event_id, fence, lease in (
                ('record.added', rec, 'rec-1', None, None),
                ('task.submitted', {'commit': commit, 'compensating': False}, 'sub-1', FENCING, LEASE),
                ('decision.acceptance', decision, 'acc-1', None, None),
                ('task.done', {'decision_record': 'dec-1'}, 'done-1', None, None)):
            got = eventlog.append(log.data, event_type, payload, event_id, NOW, task_id=TASK, fencing_token=fence,
                                  lease=lease)
            self.assertEqual(got.result, 'appended', got.findings)
            log.data += got.line
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            with open(writer.log_path(root), 'ab') as f:
                f.write(log.data)
            out = self.start(root, mem)
            self.assertEqual((out['result'], out['reason']), ('refused', 'view'), out['findings'])
            self.assertEqual(out['findings'][0], 'stale_trigger: reconciled, 1 appended; uncovered by kind: '
                                                 'intent_current 1, no rule result 1, rule 3 1')
            after = read(writer.log_path(root))
            self.assertTrue(after.startswith(log.data))
            tail = after[len(log.data):]
            self.assertEqual(tail.count(b'\n'), 1)
            self.assertTrue(tail.endswith(b'\n'))
            self.assertEqual(json.loads(tail.decode('utf-8'))['type'], 'evidence.stale')
            self.assertEqual(records.check_log(after).findings(), records.check_log(log.data).findings())


class TASK385AnotherProject(unittest.TestCase):
    """TASK-385 AC5: a made-up project of texts, held in memory (read=), that holds none of gov-AIEOS's files, and a
    real store in a temporary folder. start runs whole, with its real recovery, stale trigger, readers, Resume Check,
    record, lease and log; the declaration is read by the real reader through the same read. No AI and no session of a
    model is started."""

    RULES = ('policy_version: v1\nrisk_rules:\n  - match: { paths: ["docs/**"] }\n    risk: low\n'
             '  - match: { paths: ["app/**"] }\n    risk: medium\n'
             'parts: []\n'
             'adapters:\n  - adapter: claude-code\n    tier: T3\n    configuration: {runtime: claude-code, '
             'platform: windows-native, version: 1.0, settings: sha256:abc}\n    capabilities: {}\n'
             '    assurance: {preventive: none, runtime: none, posthoc: none}\n    max_risk: low\n')
    ARTICLES = ('version: v1\nconstitution:\n  - id: INV-001\n    category: correctness\n'
                '    rule: "Each page is true"\n    check: judgment\n    evidence_required: [human_review]\n'
                '    severity: blocking\n    scope: { paths: ["docs/**"] }\n')
    BLOCK = ARTICLES.partition('constitution:\n')[2][:-1]
    NO_ARTICLE = 'version: v1\nconstitution: []\n'

    def made_up(self, articles, path='docs/page.md', more=()):
        mem = Repo()
        base = mem.commit({'docs/idea.md': S_TEXT, 'docs/page.md': 'x\n'}, message='base')
        text = contract(base, (), 'low').replace('src/aieos_bootstrap/mod.py', path)
        text = text.replace('docs/specs/s.md', 'docs/idea.md').replace('constitution: [INV-001]', 'constitution: []')
        tree = {'docs/idea.md': S_TEXT, 'docs/page.md': 'x\n', writer.STATE_DIR + '/project.yaml': self.RULES,
                writer.STATE_DIR + '/tasks/%s.yaml' % TASK: text}
        if articles is not None:
            tree[project_constitution.CONSTITUTION_FILE] = articles
        tree.update(more)
        mem.head = mem.commit(tree, [base], 'head')
        return mem

    def start(self, root, mem):
        """start over a new store that holds the approval of the contract."""
        writer.open_store(root)
        with open(writer.log_path(root), 'ab') as f:
            f.write(approved_log(mem).data)
        return launcher.start(root, REPO, TASK, 'claude-code', 'agent-1', REC, NOW, LATER, read=mem,
                              read_declaration=lambda repo, head, name: launcher.adapter_declaration.read_declaration(
                                  repo, head, name, mem))

    def test_a_start_is_granted_with_its_lease(self):
        """TASK-385 AC5: with rules and a constitution of its own the start goes on and holds its lease; the record in
        the log names the installed resume_check.py by its hash, and the Work Order's inputs give the article's lines;
        with two lines that state no article the start goes on too."""
        mine = hashlib.sha256(read(resume_check.__file__)).hexdigest()
        for articles, blocks in ((self.ARTICLES, {'INV-001': self.BLOCK}), (self.NO_ARTICLE, {})):
            mem = self.made_up(articles)
            with tempfile.TemporaryDirectory() as root:
                out = self.start(root, mem)
                self.assertEqual((out['result'], out['decision']), ('granted', 'CONTINUE'), out['findings'])
                self.assertEqual([(r['task_id'], r['fencing_token']) for r in writer.held_leases(root)],
                                 [(TASK, out['fencing_token'])])
                log = writer.read_log(root)
                self.assertEqual(records.check_log(log).findings(), [])
                self.assertIn('"%s"' % mine, log.decode('utf-8'))
                value, found = base_inputs.work_order_inputs(REPO, mem.head, TASK, out['session_id'], log, mem)
                self.assertIsNone(found, found)
                self.assertEqual(value['articles'], blocks)

    def test_what_stops_a_start(self):
        """TASK-385 AC2, AC3 and AC4 through the whole start: no constitution, one out of the form, a write path that is
        not one file and another resume_check.py in the project each give "refused" with a finding that names it, and no
        lease; a task above the declared risk is not granted."""
        check = 'src/aieos_bootstrap/resume_check.py'
        own = project_constitution.CONSTITUTION_FILE
        for mem, reason, words in (
                (self.made_up(None), 'stale_trigger', own + ' is missing; '),
                (self.made_up('version: v1\n'), 'stale_trigger', own + ': '),
                (self.made_up(self.ARTICLES, 'd*/x.py'), 'inputs', "'d*/x.py' is not the path of one file"),
                (self.made_up(self.ARTICLES, 'docs/../app/x.py'), 'inputs', 'is not the path of one file'),
                (self.made_up(self.ARTICLES, more={check: 'X = 1\n'}), 'inputs', check + ' in this project is not'),
                (self.made_up(self.ARTICLES, 'app/x.py'), 'decision', 'STOP: runtime insufficient')):
            with tempfile.TemporaryDirectory() as root:
                out = self.start(root, mem)
                self.assertEqual((out['result'], out['reason']),
                                 ('not granted' if reason == 'decision' else 'refused', reason), out['findings'])
                self.assertTrue(any(words in f for f in out['findings']), (words, out['findings']))
                self.assertIsNone(out['fencing_token'])
                self.assertEqual(writer.held_leases(root), [])


class Whole(Repo):
    """Repo with the listing against the empty tree, and with a symbolic link and a submodule: a text that is a Link
    or a Sub stands for one."""

    class Link(str):
        entry = ('120000', 'blob')

    class Sub(str):
        entry = ('160000', 'commit')

    def _tree(self, node):
        entries = []
        for name in sorted(node):
            value = node[name]
            if isinstance(value, dict):
                entries.append(('040000', 'tree', self._tree(value), name))
                continue
            mode, kind = getattr(value, 'entry', ('100644', 'blob'))
            entries.append((mode, kind, value if kind == 'commit' else self._put('blob', value.encode('utf-8')), name))
        return self._put('tree', ''.join('%s %s %s\t%s\n' % e for e in entries).encode('utf-8'))

    def __call__(self, repo, args, timeout=30):
        if args[0] == 'diff-tree' and args[-2] == hashlib.sha1(b'tree 0\x00', usedforsecurity=False).hexdigest():
            self.calls.append((repo, list(args), timeout))
            return ok(b''.join(p.encode('utf-8') + b'\x00' for p in sorted(self.files[args[-1]])))
        return Repo.__call__(self, repo, args, timeout)


class TASK388SomebodyElsesProject(TASK385AnotherProject):
    """TASK-388 AC8: the project of TASK385AnotherProject with what a project of somebody else can hold. The tests of
    that class run again over it."""

    ODD = {'old copy/README.md': 'x\n', 'app/trang th\u01b0.html': 'x\n', 'app/"q".txt': 'x\n', 'README.md': 'a\n',
           'app/link': Whole.Link('../README.md'), 'vendor/lib': Whole.Sub('c' * 40), 'main.py': 'A = 1\n',
           'lib/main.py': 'B = 1\n'}
    RULES = TASK385AnotherProject.RULES.replace('["docs/**"]', '["docs/**", "*.md"]').replace(
        '["app/**"]', '["app/**", "lib/**", "main.py"]')

    def made_up(self, articles, path='docs/page.md', more=(), odd=None, reads=None):
        odd = self.ODD if odd is None else odd
        mem = Whole()
        first = dict({'docs/idea.md': S_TEXT, 'docs/page.md': 'x\n'}, **odd)
        base = mem.commit(first, message='base')
        text, listed = contract(base, (), 'low'), 'read_set:\n  paths:\n    - '
        text = text.replace(listed + 'src/aieos_bootstrap/mod.py', listed + (reads or path))
        text = text.replace('src/aieos_bootstrap/mod.py', path)
        text = text.replace('docs/specs/s.md', 'docs/idea.md').replace('constitution: [INV-001]', 'constitution: []')
        tree = dict(first, **{writer.STATE_DIR + '/project.yaml': self.RULES,
                              writer.STATE_DIR + '/tasks/%s.yaml' % TASK: text})
        if articles is not None:
            tree[project_constitution.CONSTITUTION_FILE] = articles
        tree.update(more)
        mem.head = mem.commit(tree, [base], 'head')
        return mem

    def granted(self, root, mem, out):
        """The files that the Work Order of a granted start gives."""
        self.assertEqual((out['result'], out['decision']), ('granted', 'CONTINUE'), out['findings'])
        value, found = base_inputs.work_order_inputs(REPO, mem.head, TASK, out['session_id'], writer.read_log(root),
                                                     mem)
        self.assertIsNone(found, found)
        return sorted(value['files'])

    def test_a_file_at_the_root(self):
        """TASK-388 AC2, AC4 and AC8: README.md at the root is worked on with the class of the project's own rule,
        low, and the Work Order holds that one file and not the one of the same name below a folder; with README.md in
        the read-set too the Work Order is refused, since that could stand for a file behind the link; main.py gets
        medium and not critical, so a runtime without a measurement is still not leased it."""
        mem = self.made_up(self.ARTICLES, 'README.md', reads='docs/idea.md')
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self.granted(root, mem, self.start(root, mem)), ['README.md', 'docs/idea.md'])
        mem = self.made_up(self.ARTICLES, 'README.md')
        with tempfile.TemporaryDirectory() as root:
            out = self.start(root, mem)
            value, found = base_inputs.work_order_inputs(REPO, mem.head, TASK, out['session_id'],
                                                         writer.read_log(root), mem)
            self.assertIsNone(value)
            self.assertTrue(found[0].startswith('app/link: '), found)
        with tempfile.TemporaryDirectory() as root:
            out = self.start(root, self.made_up(self.ARTICLES, 'main.py'))
            self.assertEqual((out['result'], out['reason']), ('not granted', 'decision'), out['findings'])
            self.assertIn(b'max_risk low is below the task risk medium', writer.read_log(root))

    def test_a_changed_file_below_an_odd_folder(self):
        """TASK-388 AC1 and AC8: a start is granted also when a commit after the contract's base changed a file below a
        folder whose own name holds a space, and added one below a folder with letters outside ASCII."""
        mem = self.made_up(self.ARTICLES, more={'old copy/README.md': 'y\n', 't\u00e0i li\u1ec7u/a.md': 'x\n'})
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self.granted(root, mem, self.start(root, mem)), ['docs/page.md'])

    def test_what_still_stops_a_start(self):
        """TASK-388 AC1, AC3 and AC4: a write path that is a folder, a link, a submodule or below one, or that no rule
        covers, gives "refused" with a finding that names it, no lease and no record; with the odd names, the link and
        the submodule in a project that holds gov-AIEOS's own policy file the inputs of the check are refused."""
        mem = self.made_up(self.ARTICLES, odd=dict(self.ODD, **{scope_reconcile.POLICY_PATH: 'x\n'}))
        value, found = resume_inputs.git_inputs(REPO, mem.head, TASK, b'', mem)
        self.assertIsNone(value)
        self.assertIn('listing of ', found[0])
        for mem, words in ((self.made_up(self.ARTICLES, 'app'), "'app' is not the path of a file"),
                           (self.made_up(self.ARTICLES, 'app/link'), 'app/link is a symbolic link'),
                           (self.made_up(self.ARTICLES, 'app/link/x.md'), 'app/link is a symbolic link'),
                           (self.made_up(self.ARTICLES, 'vendor/lib/x.md'), 'vendor/lib is a submodule'),
                           (self.made_up(self.ARTICLES, 'other.py'), "covers the write path 'other.py'"),
                           (self.made_up(self.ARTICLES, 'docs/page.md/x.md'), 'docs/page.md is a blob, not a tree')):
            with tempfile.TemporaryDirectory() as root:
                out = self.start(root, mem)
                self.assertEqual(out['result'], 'refused', out['findings'])
                self.assertTrue(any(words in f for f in out['findings']), (words, out['findings']))
                self.assertEqual(writer.held_leases(root), [])
                self.assertNotIn(b'decision.execution', writer.read_log(root))

    def test_the_store_command_and_a_start(self):
        """TASK-388 AC5 and AC8: aieos init, then aieos store, in an empty folder make what a start needs; a second
        aieos store changes nothing; without init, and with a store that is damaged, it refuses and leaves all as it
        is."""
        def say(root, *argv):
            out = io.StringIO()
            return cli.main(list(argv) + ['--root', root], out, {}, lambda: NOW), out.getvalue()
        mem = self.made_up(self.ARTICLES)
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(say(root, 'store')[0], 1)
            self.assertEqual(os.listdir(root), [])
            self.assertEqual(say(root, 'init')[0], 0)
            code, text = say(root, 'store')
            self.assertEqual((code, text.split('\n')[0]), (0, 'store: made'))
            before = read(writer.store_path(root))
            code, text = say(root, 'store')
            self.assertEqual((code, text.split('\n')[0]), (0, 'store: it was there already'))
            self.assertEqual(read(writer.store_path(root)), before)
            self.assertEqual(self.granted(root, mem, self.start(root, mem)), ['docs/page.md'])
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(say(root, 'init')[0], 0)
            with mock.patch.object(writer, '_SCHEMA', ()):
                self.assertEqual(say(root, 'store')[0], 1)
            before = read(writer.store_path(root))
            code, text = say(root, 'store')
            self.assertEqual((code, text.startswith('finding: store: a step raised ')), (1, True), text)
            self.assertEqual(read(writer.store_path(root)), before)


class DoneRealWriterFiles(unittest.TestCase):
    """TASK-312 AC2, the real-writer level of aieos done (moved here from tests/unit, where the CI's rule refuses
    tempfile and open): cli.main over a temporary root with the real writer, a store made by writer.open_store and a
    log in which the task is ACCEPTED, built with eventlog.append and written by an append-mode open. The clock is a
    stand-in, so is cli._landed (TASK-334: these roots are no Git repository; it answers True only for the accepted
    commit and records what it was asked), and so is the log read in the test of a root without a store; in the test
    of a changed log, the real log read is wrapped so that it adds an outside line after its first call."""

    TASK = 'TASK-501'
    FENCE = {'epoch': 'e0', 'counter': 1}

    def accepted_log(self):
        decision = {'record_id': 'dec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
                    'recorder': REC, 'subject': self.TASK, 'decision': 'ACCEPT', 'evaluated_commit': C40,
                    'next_task_state': 'ACCEPTED'}
        lease = {'task_id': self.TASK, 'fencing_token': self.FENCE, 'expires_at': T0 + datetime.timedelta(hours=1)}
        log = b''
        for kind, payload, event_id, token, held in (
                ('task.approved', {'contract_version': 'v1', 'contract_hash': H64, 'approval_record': 'appr-1'},
                 'ev-1', None, None),
                ('task.submitted', {'commit': C40, 'compensating': False}, 'ev-2', self.FENCE, lease),
                ('decision.acceptance', decision, 'ev-3', None, None)):
            r = eventlog.append(log, kind, payload, event_id, T0, task_id=self.TASK, fencing_token=token, lease=held)
            self.assertEqual(r.result, 'appended', r.findings)
            log += r.line
        return log

    def prepare(self, root):
        """A store, then the accepted log written to the writer's log path by an append-mode open."""
        writer.open_store(root, 'epoch-1')
        with open(writer.log_path(root), 'ab') as f:
            f.write(self.accepted_log())

    def go(self, root, environ=None):
        from aieos_bootstrap import cli
        out = RunEndToEnd.Out()
        self.asked = []

        def landed(root, commit):
            self.asked.append(commit)
            return True if commit == C40 else 'landed: not the accepted commit'

        with mock.patch.object(cli, '_landed', landed):
            rc = cli.main(['done', self.TASK, '--root', root], out, {} if environ is None else environ, lambda: T0)
        return rc, ''.join(out.writes)

    def test_the_first_run_appends_one_task_done(self):
        """TASK-312 AC2 (m3): on a root with a store and a log in which the task is ACCEPTED, the command
        exits 0 and appends one task.done event with the derived id, the acceptance's record id and no
        fencing token."""
        with tempfile.TemporaryDirectory() as root:
            self.prepare(root)
            before = read(writer.log_path(root))
            self.assertEqual(self.go(root), (0, 'done TASK-501: done\n'))
            self.assertEqual(self.asked, [C40])
            after = read(writer.log_path(root))
            self.assertTrue(after.startswith(before))
            lines = after[len(before):].decode('utf-8').splitlines()
            self.assertEqual(len(lines), 1)
            event = json.loads(lines[0])
            want = hashlib.sha256('\n'.join(('task-done-event', self.TASK, 'dec-1')).encode('utf-8')).hexdigest()
            self.assertEqual((event['type'], event['task_id'], event['payload'], event['event_id']),
                             ('task.done', self.TASK, {'decision_record': 'dec-1'}, want))
            self.assertNotIn('fencing_token', event)

    def test_a_second_run_is_a_duplicate_and_writes_nothing(self):
        """TASK-312 AC2: a second run gives exit 0 and duplicate, and the log bytes are unchanged."""
        with tempfile.TemporaryDirectory() as root:
            self.prepare(root)
            self.assertEqual(self.go(root)[0], 0)
            once = read(writer.log_path(root))
            self.assertEqual(self.go(root), (0, 'done TASK-501: duplicate\n'))
            self.assertEqual(self.asked, [])
            self.assertEqual(read(writer.log_path(root)), once)

    def test_inside_a_runtime_the_log_is_unchanged(self):
        """TASK-312 AC2 (m1): inside a runtime the command exits 1 with its one finding, and the log bytes are
        unchanged (this test does not look at the root's other files)."""
        from aieos_bootstrap import cli
        with tempfile.TemporaryDirectory() as root:
            self.prepare(root)
            before = read(writer.log_path(root))
            got = self.go(root, {'AIEOS_SESSION_ID': 's'})
            self.assertEqual(got, (1, 'finding: %s\n' % cli.DONE_RUNTIME_REFUSAL))
            self.assertEqual(self.asked, [])
            self.assertEqual(read(writer.log_path(root)), before)

    def test_a_root_without_a_store_is_refused(self):
        """TASK-312 AC2 (m2): the guard needs a store: on a root without one (the log read is stood in at
        writer.read_log) the command exits 1 with the reason nostore and the writer's finding, and no file
        is made in the root."""
        with tempfile.TemporaryDirectory() as root:
            with mock.patch.object(writer, 'read_log', lambda *args, **kwargs: self.accepted_log()):
                code, out = self.go(root)
            self.assertEqual(self.asked, [C40])
            self.assertEqual(code, 1)
            lines = out.splitlines()
            self.assertEqual(lines[0], 'finding: done: refused nostore')
            self.assertEqual(len(lines), 2)
            self.assertTrue(lines[1].startswith('finding: nostore'), lines)
            self.assertEqual(os.listdir(root), [])

    def test_a_log_changed_after_the_read_is_refused(self):
        """TASK-312 AC2 (m2): the guard is the writer's own, unpatched: a line added to the log by an append-mode open
        after the command's read and before the writer's comparison gives exit 1 with the reason changed, and the log
        is then the bytes read plus that line, with no task.done."""
        real = writer.read_log
        with tempfile.TemporaryDirectory() as root:
            self.prepare(root)
            before = read(writer.log_path(root))
            outside = eventlog.append(before, 'task.approved', {'contract_version': 'v1', 'contract_hash': H64,
                                                              'approval_record': 'appr-9'}, 'ev-9', T0,
                                    task_id='TASK-502')
            self.assertEqual(outside.result, 'appended', outside.findings)
            calls = []

            def read_then_change(*args, **kwargs):
                data = real(*args, **kwargs)
                if not calls:
                    with open(writer.log_path(root), 'ab') as f:
                        f.write(outside.line)
                calls.append(1)
                return data

            with mock.patch.object(writer, 'read_log', read_then_change):
                code, out = self.go(root)
            self.assertEqual(self.asked, [C40])
            self.assertEqual(calls, [1])
            self.assertEqual(code, 1)
            lines = out.splitlines()
            self.assertEqual(lines[0], 'finding: done: refused changed')
            self.assertEqual(len(lines), 2)
            self.assertTrue(lines[1].startswith('finding: changed'), lines)
            self.assertEqual(read(writer.log_path(root)), before + outside.line)


class TASK368TheSessionsLease(unittest.TestCase):
    TASK, LATER = 'TASK-100', T0 + datetime.timedelta(hours=1)

    def args(self, root, state, record_id):
        """Inputs that agree with the log, and a stand-in check whose record gives CONTINUE."""
        seq = records.check_log(writer.read_log(root)).lines[-1].event['seq']
        inputs = {'task_id': self.TASK, 'log_seq': seq, 'task_state': state, 'approved_contract_hash': H64}
        record = {'record_id': record_id, 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
                  'recorder': REC, 'subject': self.TASK, 'decision': 'CONTINUE', 'uncovered': [], 'state_effect': []}
        return inputs, mock.Mock(return_value=record)

    def test_a_second_session_gets_no_token_and_the_first_keeps_its_lease(self):
        """TASK-368 AC3: over the real log and store, adapter.start of a second session on a task that another session
        holds is refused by the core with "lease" before the check, and gives no fencing token; the lease and the log
        are unchanged, and execute for the session that holds the lease keeps it."""
        with tempfile.TemporaryDirectory() as root:
            writer.open_store(root)
            contract = {'contract_version': 'v1', 'contract_hash': H64}
            for kind, payload in (('drafted', contract), ('approved', dict(contract, approval_record='a-1'))):
                done = writer.append_event(root, 'task.' + kind, payload, kind + '-1', T0, REC, task_id=self.TASK)
                self.assertEqual(done.result, 'appended', done.findings)
            inputs, check = self.args(root, 'READY', 'rec-1')
            first = adapter.start(root, self.TASK, 's-A', 'agent A', inputs, H64, self.LATER, REC, T0, check=check)
            held, log = writer.held_lease(root, self.TASK), writer.read_log(root)
            self.assertEqual((first['result'], first['fencing_token']), ('done', held['fencing_token']))
            inputs, check = self.args(root, 'IN_PROGRESS', 'rec-2')
            second = adapter.start(root, self.TASK, 's-B', 'agent B', inputs, H64, self.LATER, REC, T0, check=check)
            self.assertEqual((second['result'], second['reason'], second['core']['reason'], second['fencing_token']),
                             ('refused', 'core', 'lease', None))
            check.assert_not_called()
            self.assertEqual((writer.held_lease(root, self.TASK), writer.read_log(root)), (held, log))
            request = {'holder': 'agent A', 'session_id': 's-A', 'expires_at': self.LATER}
            again = execution.execute(root, self.TASK, inputs, H64, request, REC, T0, check=check)
            self.assertEqual((again['result'], again['lease'], again['released']), ('decided', held, None))


if __name__ == '__main__':
    unittest.main()
