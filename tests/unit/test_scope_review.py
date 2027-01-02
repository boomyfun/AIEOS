"""The claims of scope drift and the scope review (DEF-0030; specification 4 section 7 item 2), over a stand-in for
Git that holds its commits in memory and a log held in memory. The contract, the policy and the workflow it uses are
made from docs/tasks/TASK-353.yaml, docs/specs/risk-rules-gov-aieos.md and .github/workflows/aieos-checks.yml of the
repository. The log stand-in compares the expected log hash itself."""
import datetime
import hashlib
import io
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli
from aieos_bootstrap import eventlog
from aieos_bootstrap import gitread
from aieos_bootstrap import launcher
from aieos_bootstrap import records
from aieos_bootstrap import scope_review
from aieos_bootstrap import writer

PROJECT = pathlib.Path(__file__).resolve().parents[2]
REPO = str(PROJECT)
NOW = datetime.datetime(2026, 12, 26, tzinfo=datetime.timezone.utc)
CONTRACT = (PROJECT / 'docs/tasks/TASK-353.yaml').read_bytes().replace(b'\r\n', b'\n').replace(
    b'task: TASK-353\n', b'task: TASK-1\n').replace(
    b'    - src/aieos_bootstrap/records.py\n    - tests/unit/test_records_scope_review.py\n', b'    - src/a.py\n', 1)
BASE_FILES = {path: (PROJECT / path).read_bytes().replace(b'\r\n', b'\n')
              for path in ('docs/specs/risk-rules-gov-aieos.md', '.github/workflows/aieos-checks.yml')}
BASE_FILES['docs/tasks/TASK-1.yaml'] = CONTRACT


def answer(out=b'', code=0):
    return {'exit': code, 'out': out, 'err': b'', 'error': None}


def object_id(kind, data):
    """The id Git gives the object; the hash names content here and protects nothing."""
    return hashlib.sha1(kind.encode('ascii') + b' %d\0' % len(data) + data, usedforsecurity=False).hexdigest()


class Git:
    """Commits in memory, a line with side commits and merges, answered from the arguments gitread.run is given; the
    form of a call is not checked."""

    def __init__(self):
        self.objects, self.files, self.parents, self.tip = {}, {}, {}, None
        self.first = self.commit('first', BASE_FILES)

    def put(self, kind, data):
        oid = object_id(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def tree(self, files):
        names = {}
        for path, data in files.items():
            head, _, rest = path.partition('/')
            if rest:
                names.setdefault(head, {})[rest] = data
            else:
                names[head] = data
        out = b''
        for name in sorted(names):
            entry = names[name]
            if type(entry) is dict:
                out += b'40000 %s\0' % name.encode('utf-8') + bytes.fromhex(self.tree(entry))
            else:
                out += b'100644 %s\0' % name.encode('utf-8') + bytes.fromhex(self.put('blob', entry))
        return self.put('tree', out)

    def commit(self, message, changes, second=None):
        files = dict(self.files.get(self.tip, {}))
        files.update(changes)
        lines = ['tree %s' % self.tree(files)] + (['parent %s' % self.tip] if self.tip else [])
        lines += ['parent %s' % second] if second else []
        lines += ['author a <a> %d +0000' % len(self.objects), 'committer a <a> %d +0000' % len(self.objects), '',
                  message, '']
        oid = self.put('commit', '\n'.join(lines).encode('utf-8'))
        self.files[oid], self.parents[oid], self.tip = files, self.tip, oid
        return oid

    def listing(self, oid):
        kind, data = self.objects[oid]
        out, pos = [], 0
        while pos < len(data):
            space, nul = data.index(b' ', pos), data.index(b'\0', pos)
            mode, child = data[pos:space].decode('ascii'), data[nul + 1:nul + 21].hex()
            out.append('%s %s %s\t%s\n' % (mode.rjust(6, '0'), self.objects[child][0], child,
                                           data[space + 1:nul].decode('utf-8')))
            pos = nul + 21
        return ''.join(out).encode('utf-8')

    def run(self, repo, args, timeout=30):
        if args[0] == 'rev-parse':
            return answer(('%s\n' % (args[3] if args[3] in self.objects else self.tip)).encode('ascii'))
        if args[0] == 'diff-tree':
            commit = args[-1]
            old = self.files.get(args[-2] if args[-2] in self.files else self.parents[commit], {})
            new = self.files[commit]
            changed = sorted(p for p in set(old) | set(new) if old.get(p) != new.get(p))
            return answer(''.join(p + '\0' for p in changed).encode('utf-8'))
        if args[0] == 'cat-file' and args[2] in self.objects:
            kind, data = self.objects[args[2]]
            if args[1] == '-t':
                return answer(kind.encode('ascii') + b'\n')
            if args[1] == '-p' and kind == 'tree':
                return answer(self.listing(args[2]))
            return answer(data)
        return answer(code=128)


class Base(unittest.TestCase):
    def setUp(self):
        self.git = Git()
        self.first = self.git.first
        self.data = b''

    def commit(self, message, path=None, data=b'x\n'):
        return self.git.commit(message, {} if path is None else {path: data})

    def read_log(self, root):
        return self.data

    def append(self, root, event_type, payload, event_id, appended_at, recorder, expected_log_sha256=None):
        if expected_log_sha256 not in (None, hashlib.sha256(self.data).hexdigest()):
            return eventlog.append(b'', 'no.such', {}, event_id, appended_at, recorder=recorder)
        done = eventlog.append(self.data, event_type, payload, event_id, appended_at, recorder=recorder)
        if done.result == 'appended':
            self.data += done.line
        return done

    def claims(self):
        return scope_review.claims_at(REPO, self.data, read=self.git.run)

    def review(self, commit, decision='D-1', append=None):
        return scope_review.review(REPO, REPO, commit, decision, NOW, read=self.git.run, read_log=self.read_log,
                                   append=append or self.append)

    def events(self):
        return [json.loads(x) for x in self.data.decode('utf-8').split('\n') if x]

    def held(self):
        return [e['payload'] for e in self.events() if e['type'] == 'record.added']

    def by_hand(self, commit, **changes):
        record = {'record_id': 'scope-review-' + commit, 'fact_kind': 'authority', 'source_class': 'decision_agent',
                  'recorder': 'hand', 'subject': commit, 'commit': commit,
                  'approval_binding': {'kind': 'scope_review', 'hash': scope_review.claims_hash([])},
                  'decision_ref': 'D-1', 'held_scope_review': {'from': None, 'to': commit, 'claims': []}}
        record.update(changes)
        self.assertEqual(records.check_record(record), [])
        self.assertEqual(self.append(REPO, 'record.added', record, 'b' * 64, NOW, 'hand').result, 'appended')


class Computation(Base):
    def test_nothing_is_judged_without_a_review(self):
        self.commit('loose', 'src/a.py')
        got = self.claims()
        self.assertEqual((got['reason'], got['line'], got['claims']), (scope_review.NO_REVIEW, None, []))

    def test_the_first_review_only_sets_the_start(self):
        self.commit('loose', 'src/a.py')
        tip = self.commit('more', 'src/b.py')
        out = self.review(tip)
        self.assertEqual((out['result'], out['claims'], len(out['appended'])), ('reviewed', [], 1))
        record = self.held()[0]
        self.assertEqual(record['held_scope_review'], {'from': None, 'to': tip, 'claims': []})
        self.assertEqual(records.check_record(record), [])
        got = self.claims()
        self.assertEqual((got['reason'], got['line'], got['claims']), (None, [], []))

    def test_claims_after_a_review(self):
        self.review(self.first)
        loose = self.commit('loose', 'src/a.py', b'1\n')
        inside = self.commit('in the write set\n\nAIEOS-Task: TASK-1', 'src/a.py', b'2\n')
        outside = self.commit('outside it\n\nAIEOS-Task: TASK-1', 'src/b.py', b'3\n')
        self.commit('empty')
        got = self.claims()
        self.assertEqual([(c['commit'], c['why']) for c in got['claims']],
                         [(loose, 'no task'), (outside, 'outside the write set')])
        self.assertEqual((got['unapproved'], got['left'], len(got['line'])), (1, 0, 4))
        self.assertNotIn(inside, [c['commit'] for c in got['claims']])

    def test_a_write_path_without_a_folder_is_the_file_at_the_root(self):
        """TASK-401 AC2: under the write set a.py a commit of the task that changes a.py at the root is no claim, and
        one that changes that name in a folder or in other letters is one, outside the write set."""
        self.review(self.commit('a', 'docs/tasks/TASK-1.yaml', CONTRACT.replace(b'    - src/a.py\n', b'    - a.py\n')))
        commits = [self.commit('x\n\nAIEOS-Task: TASK-1', path) for path in ('a.py', 'src/a.py', 'A.py')]
        self.assertEqual([(c['commit'], c['paths'], c['why']) for c in self.claims()['claims']],
                         [(commits[1], ['src/a.py'], 'outside the write set'),
                          (commits[2], ['A.py'], 'outside the write set')])

    def test_an_approval_of_another_version_gives_no_contract(self):
        self.review(self.first)
        inside = self.commit('in the write set\n\nAIEOS-Task: TASK-1', 'src/a.py')
        approved = {'type': 'task.approved', 'task_id': 'TASK-1', 'payload': {'contract_hash': 'e' * 64}}
        claim, committed = scope_review.judge(self.git.run, REPO, inside, [approved])
        self.assertEqual((claim['why'], committed), ('no contract', False))
        approved['payload']['contract_hash'] = hashlib.sha256(CONTRACT).hexdigest()
        self.assertEqual(scope_review.judge(self.git.run, REPO, inside, [approved]), (None, False))

    def test_a_record_with_another_hash_never_counts(self):
        tip = self.commit('loose', 'src/a.py')
        self.by_hand(tip, approval_binding={'kind': 'scope_review', 'hash': 'a' * 64})
        self.assertEqual(self.claims()['reason'], scope_review.NO_REVIEW)

    def test_a_refers_to_that_differs_never_counts(self):
        self.review(self.first)
        loose = self.commit('loose', 'src/a.py')
        self.by_hand(loose, refers_to='c' * 64,
                     approval_binding={'kind': 'scope_review', 'hash': scope_review.claims_hash([loose])},
                     held_scope_review={'from': self.first, 'to': loose, 'claims': [loose]})
        self.assertEqual(self.claims()['start'], self.first)

    def test_a_start_that_left_the_line(self):
        gone = self.commit('will leave', 'src/a.py')
        self.review(gone)
        self.git.tip = self.first
        got = self.claims()
        self.assertEqual((got['reason'], got['line'], got['start']), (scope_review.NOT_ON_LINE, None, gone))


class Review(Base):
    def test_without_a_decision_nothing_is_written(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        before = self.data
        out = self.review(tip, None)
        self.assertEqual((out['result'], [c['commit'] for c in out['claims']]), ('listed', [tip]))
        self.assertEqual(self.data, before)

    def test_a_review_closes_its_claims(self):
        self.review(self.first)
        one = self.commit('loose', 'src/a.py', b'1\n')
        two = self.commit('outside\n\nAIEOS-Task: TASK-1', 'src/b.py', b'2\n')
        out = self.review(two, 'D-2')
        self.assertEqual((out['result'], len(out['appended'])), ('reviewed', 2))
        record = self.held()[-1]
        self.assertEqual(record['held_scope_review'], {'from': self.first, 'to': two, 'claims': [one, two]})
        self.assertEqual(record['refers_to'], scope_review.event_id(two))
        self.assertEqual(record['approval_binding']['hash'],
                         hashlib.sha256(('%s\n%s\n' % (one, two)).encode('ascii')).hexdigest())
        drift = [e for e in self.events() if e['type'] == 'drift.detected']
        self.assertEqual(drift[0]['payload'], {'paths': ['src/a.py', 'src/b.py'], 'entities': ['TASK-1']})
        self.assertEqual(self.claims()['claims'], [])

    def test_a_run_that_stopped_between_the_lines_can_be_repeated(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        calls = []

        def once(root, event_type, *args, **keywords):
            calls.append(event_type)
            if event_type == 'record.added':
                raise OSError('stopped')
            return self.append(root, event_type, *args, **keywords)

        out = self.review(tip, 'D-2', append=once)
        self.assertEqual((out['result'], calls), ('refused', ['drift.detected', 'record.added']))
        self.assertEqual((out['appended'], out['findings']),
                         ([scope_review.event_id(tip)], ['append: a step raised OSError']))
        self.assertEqual([c['commit'] for c in out['claims']], [tip])
        again = self.review(tip, 'D-2')
        self.assertEqual((again['result'], len(again['appended']), len(again['duplicate'])), ('reviewed', 1, 1))

    def test_what_is_refused(self):
        self.review(self.first)
        one = self.commit('loose', 'src/a.py', b'1\n')
        two = self.commit('more', 'src/a.py', b'2\n')
        self.assertEqual(self.review(self.first)['reason'], 'reviewed')
        self.assertEqual(self.review('d' * 40)['reason'], 'line')
        self.assertEqual(self.review('xyz')['reason'], 'argument')
        self.assertEqual(self.review(two, 'no id')['reason'], 'argument')
        self.assertEqual(self.review(two)['result'], 'reviewed')
        self.assertEqual(self.review(one)['reason'], 'range')

    def test_no_more_than_the_judged_bound(self):
        self.review(self.first)
        one = self.commit('loose', 'src/a.py', b'1\n')
        two = self.commit('more', 'src/a.py', b'2\n')
        with mock.patch.object(scope_review, 'MAX_JUDGED', 1):
            got = self.claims()
            self.assertEqual(([c['commit'] for c in got['claims']], got['left']), ([one], 1))
            self.assertEqual(self.review(two)['reason'], 'range')


class Edges(Base):
    def without(self, commit, path):
        """A runner that fails to read one blob of a commit's tree, or the commit itself when path is None."""
        oid = commit if path is None else object_id('blob', self.git.files[commit][path])

        def run(repo, args, timeout=30):
            return answer(code=128) if oid in args else self.git.run(repo, args, timeout)
        return run

    def test_a_commit_of_non_task_paths_only_is_no_claim(self):
        self.review(self.first)
        note = self.commit('a note', 'docs/History/note.md')
        self.assertEqual(scope_review.judge(self.git.run, REPO, note, []), (None, False))

    def test_what_cannot_be_read_is_a_claim_that_says_so(self):
        loose = self.commit('loose', 'src/a.py')
        claim, committed = scope_review.judge(self.without(loose, None), REPO, loose, [])
        self.assertEqual((claim['why'], committed), ('the commit cannot be read', False))
        claim, committed = scope_review.judge(self.without(self.first, 'docs/specs/risk-rules-gov-aieos.md'), REPO,
                                              loose, [])
        self.assertEqual(claim['why'], 'the policy or the workflow at its parent cannot be read')
        self.assertEqual(claim['paths'], ['src/a.py'])

    def test_changes_that_cannot_be_read_and_a_trailer_out_of_form(self):
        loose = self.commit('loose', 'src/a.py', b'1\n')

        def run(repo, args, timeout=30):
            return answer(code=128) if args[0] == 'diff-tree' else self.git.run(repo, args, timeout)
        self.assertEqual(scope_review.judge(run, REPO, loose, [])[0]['why'], 'its changes cannot be read')
        junk = self.commit('junk\n\nAIEOS-Task: TASK-1\nAIEOS-Task: other', 'src/a.py', b'2\n')
        self.assertEqual(scope_review.judge(self.git.run, REPO, junk, [])[0]['why'], 'a task trailer out of form')
        exempt = self.commit('a note\n\nAIEOS-Task: other', 'docs/History/note.md')
        self.assertEqual(scope_review.judge(self.git.run, REPO, exempt, []), (None, False))

    def test_a_start_beyond_the_read_bound(self):
        self.review(self.first)
        self.commit('loose', 'src/a.py', b'1\n')
        self.commit('more', 'src/a.py', b'2\n')
        with mock.patch.object(scope_review, 'MAX_LINE', 2):
            self.assertEqual(self.claims()['reason'], scope_review.NOT_ON_LINE)

    def merged(self):
        """(a first-parent commit, a merge of it and a side commit whose contract no longer holds src/a.py)."""
        start = self.git.tip
        side = self.commit('side', 'docs/tasks/TASK-1.yaml', CONTRACT.replace(b'    - src/a.py\n', b'    - src/c.py\n'))
        self.git.tip = start
        main = self.commit('main', 'docs/History/note.md')
        merge = self.git.commit('a merge\n\nAIEOS-Task: TASK-1', {'src/a.py': b'1\n'}, second=side)
        return main, merge

    def test_a_merge_is_judged_against_its_first_parent(self):
        main, merge = self.merged()
        calls = []

        def run(repo, args, timeout=30):
            calls.append(args)
            return self.git.run(repo, args, timeout)
        self.assertEqual(scope_review.judge(run, REPO, merge, []), (None, True))
        self.assertEqual([a for a in calls if a[0] == 'diff-tree'], [gitread.DIFF_PARENT + [main, merge]])

    def test_a_commit_that_widens_its_own_contract_is_judged_at_its_parent(self):
        wider = CONTRACT.replace(b'    - src/a.py\n',
                                 b'    - src/a.py\n    - src/b.py\n    - docs/tasks/TASK-1.yaml\n', 1)
        commit = self.git.commit('wider\n\nAIEOS-Task: TASK-1',
                                 {'docs/tasks/TASK-1.yaml': wider, 'src/b.py': b'1\n'})
        claim = scope_review.judge(self.git.run, REPO, commit, [])[0]
        self.assertEqual((claim['why'], claim['paths']),
                         ('outside the write set', ['docs/tasks/TASK-1.yaml', 'src/b.py']))

    def test_the_workflow_is_read_at_the_parent(self):
        workflow = '.github/workflows/aieos-checks.yml'
        self.git.commit('a workflow out of form', {workflow: b'x\n'})
        back = self.git.commit('put back', {workflow: BASE_FILES[workflow], 'docs/History/note.md': b'x\n'})
        claim = scope_review.judge(self.git.run, REPO, back, [])[0]
        self.assertEqual(claim['paths'], [workflow, 'docs/History/note.md'])

    def test_the_later_of_two_approvals_counts(self):
        self.review(self.first)
        inside = self.commit('in the write set\n\nAIEOS-Task: TASK-1', 'src/a.py')
        this, other = ({'type': 'task.approved', 'task_id': 'TASK-1', 'payload': {'contract_hash': value}}
                       for value in (hashlib.sha256(CONTRACT).hexdigest(), 'e' * 64))
        self.assertEqual(scope_review.judge(self.git.run, REPO, inside, [other, this]), (None, False))
        self.assertEqual(scope_review.judge(self.git.run, REPO, inside, [this, other])[0]['why'], 'no contract')

    def test_the_line_follows_the_first_parent_of_a_merge(self):
        self.review(self.first)
        main, merge = self.merged()
        self.assertEqual(self.claims()['line'], [main, merge])

    def test_a_trailer_in_a_one_paragraph_message_names_no_task(self):
        alone = self.commit('AIEOS-Task: TASK-1', 'src/a.py', b'1\n')
        claim = scope_review.judge(self.git.run, REPO, alone, [])[0]
        self.assertEqual((claim['why'], claim['tasks']), ('no task', []))
        named = self.commit('a change\n\nAIEOS-Task: TASK-1', 'src/a.py', b'2\n')
        self.assertEqual(scope_review.judge(self.git.run, REPO, named, []), (None, True))

    def test_a_record_out_of_form_never_counts(self):
        self.review(self.first)
        line = [e for e in self.events() if e['type'] == 'record.added'][0]
        record = dict(line['payload'])
        del record['decision_ref']
        self.assertNotEqual(records.check_record(record), [])
        self.assertEqual(scope_review.reviews([dict(line, payload=record)]), [])

    def test_a_review_of_an_earlier_commit_leaves_the_later_ones_open(self):
        self.review(self.first)
        one = self.commit('loose', 'src/a.py', b'1\n')
        two = self.commit('more', 'src/a.py', b'2\n')
        out = self.review(one, 'D-2')
        self.assertEqual([c['commit'] for c in out['claims']], [one])
        self.assertEqual([c['commit'] for c in self.claims()['claims']], [two])

    def test_why_a_contract_gives_nothing(self):
        both = self.commit('two tasks\n\nAIEOS-Task: TASK-1\nAIEOS-Task: TASK-2', 'src/a.py', b'1\n')
        self.assertEqual(scope_review.judge(self.git.run, REPO, both, [])[0]['why'], 'several trailers')
        self.git.commit('a write set that names a folder', {'docs/tasks/TASK-2.yaml': CONTRACT.replace(
            b'task: TASK-1\n', b'task: TASK-2\n').replace(b'    - src/a.py\n', b'    - src/\n')})
        judged = self.commit('in it\n\nAIEOS-Task: TASK-2', 'src/a.py', b'2\n')
        self.assertEqual(scope_review.judge(self.git.run, REPO, judged, [])[0]['why'],
                         'write set cannot be evaluated')

    def test_a_review_after_a_lost_commit_only_sets_the_start(self):
        gone = self.commit('will leave', 'src/a.py')
        self.review(gone)
        self.git.tip = self.first
        tip = self.commit('another', 'src/b.py')
        out = self.review(tip, 'D-2')
        self.assertEqual((out['result'], out['claims'], len(out['appended'])), ('reviewed', [], 1))
        self.assertEqual(self.held()[-1]['held_scope_review'], {'from': None, 'to': tip, 'claims': []})

    def test_a_line_that_cannot_be_read_is_refused(self):
        self.review(self.first)
        middle = self.commit('middle', 'src/a.py', b'1\n')
        tip = self.commit('tip', 'src/a.py', b'2\n')
        before = self.data
        out = scope_review.review(REPO, REPO, tip, 'D-2', NOW, read=self.without(middle, None), read_log=self.read_log,
                                  append=self.append)
        self.assertEqual((out['result'], out['reason']), ('refused', 'line'))
        self.assertEqual(out['findings'], ['line: a commit of the line cannot be read'])
        self.assertEqual(self.data, before)

    def test_a_line_of_another_writer_between_the_appends_is_refused(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')

        def busy(root, event_type, payload, identifier, appended_at, recorder, expected_log_sha256=None):
            if event_type == 'record.added':
                foreign = eventlog.append(self.data, 'drift.detected', {'paths': ['x'], 'entities': []}, 'f' * 64, NOW,
                                          recorder='other')
                self.data += foreign.line
            return self.append(root, event_type, payload, identifier, appended_at, recorder, expected_log_sha256)

        out = self.review(tip, 'D-2', append=busy)
        self.assertEqual((out['result'], out['reason'], len(out['appended'])), ('refused', 'append', 1))
        self.assertEqual(len(self.held()), 1)

    def test_a_line_of_another_writer_after_a_duplicate_is_refused(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')

        def stopped(root, event_type, *args, **keywords):
            if event_type == 'record.added':
                raise OSError('stopped')
            return self.append(root, event_type, *args, **keywords)

        def busy(root, event_type, payload, identifier, appended_at, recorder, expected_log_sha256=None):
            if event_type == 'record.added':
                self.data += eventlog.append(self.data, 'drift.detected', {'paths': ['x'], 'entities': []}, 'f' * 64, NOW,
                                             recorder='other').line
            return self.append(root, event_type, payload, identifier, appended_at, recorder, expected_log_sha256)

        self.review(tip, 'D-2', append=stopped)
        out = self.review(tip, 'D-2', append=busy)
        self.assertEqual((out['result'], out['reason'], out['appended'], len(out['duplicate'])),
                         ('refused', 'append', [], 1))
        self.assertEqual(len(self.held()), 1)

    def test_a_record_on_a_line_with_a_token_never_counts(self):
        self.review(self.first)
        line = [e for e in self.events() if e['type'] == 'record.added'][0]
        self.assertEqual(len(scope_review.reviews([line])), 1)
        self.assertEqual(scope_review.reviews([dict(line, fencing_token=1)]), [])
        self.assertEqual(scope_review.reviews([dict(line, task_id='TASK-1')]), [])


class Surfaces(Base):
    def test_json_and_the_decision_through_the_command(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        with mock.patch.object(gitread, 'run', self.git.run), mock.patch.object(writer, 'read_log', self.read_log), \
                mock.patch.object(writer, 'append_event', self.append):
            code, out = cli._scope_review(tip, REPO, REPO, 'D-2', True, {}, lambda: NOW)
        got = json.loads(out)
        self.assertEqual((code, got['result'], len(got['appended'])), (0, 'reviewed', 2))
        self.assertEqual(sorted(got), sorted(scope_review.REVIEW_KEYS))
        self.assertEqual(self.held()[-1]['decision_ref'], 'D-2')

    def test_the_start_shows_twenty_claims_at_most(self):
        self.review(self.first)
        for number in range(21):
            self.commit('loose %d' % number, 'src/a.py', b'%d\n' % number)
        lines = launcher._scope_lines(self.data, REPO, self.git.run)
        self.assertEqual((len(lines), lines[0].split(',')[0]), (21, 'scope: 21 open claim(s)'))

    def test_main_runs_the_command_and_names_what_a_refusal_appended(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        argv = ['scope-review', tip, '--root', REPO, '--repo', REPO, '--by', 'D-2']

        def stopped(root, event_type, *args, **keywords):
            if event_type == 'record.added':
                return eventlog.append(b'', 'no.such', {}, 'a' * 64, NOW, recorder='x')
            return self.append(root, event_type, *args, **keywords)

        out = io.StringIO()
        with mock.patch.object(gitread, 'run', self.git.run), mock.patch.object(writer, 'read_log', self.read_log), \
                mock.patch.object(writer, 'append_event', stopped):
            code = cli.main(argv, out, {}, lambda: NOW)
        self.assertEqual(code, 1)
        self.assertIn('appended before the refusal: %s' % scope_review.event_id(tip), out.getvalue())
        self.data = b''
        out = io.StringIO()
        with mock.patch.object(gitread, 'run', self.git.run), mock.patch.object(writer, 'read_log', self.read_log):
            code = cli.main(argv[:-2], out, {}, lambda: NOW)
        self.assertEqual((code, out.getvalue().splitlines()[-1]), (0, 'listed %s: nothing judged' % tip))

    def test_the_command(self):
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        argv = ['scope-review', tip, '--root', REPO, '--repo', REPO]
        with mock.patch.object(gitread, 'run', self.git.run), mock.patch.object(writer, 'read_log', self.read_log):
            code, out = cli._scope_review(tip, REPO, REPO, None, False, {}, lambda: NOW)
        self.assertEqual(code, 0)
        self.assertIn('claim: %s (no task): src/a.py\n' % tip, out)
        self.assertIn('listed %s: 1 claim(s), 0 commit(s) not judged' % tip, out)
        self.assertEqual(cli._parse(argv)[:2], ('scope-review', tip))
        self.assertEqual(cli._parse(argv + ['--by', 'D-2'])[5], 'D-2')
        self.assertIsNone(cli._parse(argv + ['--by', 'no id']))
        self.assertIsNone(cli._parse(argv + ['--class', 'human_authority']))
        self.assertIsNone(cli._parse(['scope-review', 'main', '--root', REPO, '--repo', REPO]))
        self.assertIsNone(cli._parse(argv[:4]))
        code, out = cli._scope_review(tip, REPO, REPO, 'D-2', False, {'AIEOS_ROOT': ''}, lambda: NOW)
        self.assertEqual((code, out), (1, 'finding: %s\n' % cli.SCOPE_REVIEW_RUNTIME_REFUSAL))

    def test_the_start_lines(self):
        self.assertEqual(launcher._scope_lines(self.data, REPO, self.git.run),
                         ['scope: nothing judged: no scope review'])
        self.review(self.first)
        tip = self.commit('loose', 'src/a.py')
        self.assertEqual(launcher._scope_lines(self.data, REPO, self.git.run), [
            'scope: 1 open claim(s), 0 commit(s) not judged, 0 held by a committed contract with no approval in this '
            'log', 'scope: claim %s (no task): src/a.py' % tip])
        self.assertEqual(launcher._scope_lines(None, REPO, self.git.run), ['scope: a step raised TypeError'])


if __name__ == '__main__':
    unittest.main()
