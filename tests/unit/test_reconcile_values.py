"""Unit tests of aieos_bootstrap.reconcile_values (task TASK-283). The readers the module calls,
base_files.read_file, base_inputs.contract_at and evaluation_policy.read_evaluation_policy, are
replaced through the module's own names by stand-ins that answer from tables; records.check_log,
base_inputs.components_of and intent_map.map_intent_versions run for real, on logs built with
eventlog.append. The end-to-end test runs reconcile.reconcile with a Git stand-in and a stand-in
writer, both copied in small from the reconcile unit tests, because a test module does not import
another one. No git starts; the only file read is the module's own source, by the purity test.
Each test names the criteria it stands for in its own docstring."""

import ast
import datetime
import hashlib
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import governor
from aieos_bootstrap import eventlog
from aieos_bootstrap import reconcile
from aieos_bootstrap import reconcile_values as rv

REPO = str(pathlib.Path(__file__).resolve().parents[2])
SRC = pathlib.Path(rv.__file__)
STATE_ROOT = REPO + '/no-such-state-root'
COMMIT = 'a' * 40
TREE = 'b' * 40
POLICY = 'docs/specs/evaluation-policy-gov-aieos.md'
MATRIX = 'docs/pre-genesis/decision-matrix.md'
ARTICLES = [{'id': 'SEC-001', 'scope': ['**']}, {'id': 'INV-001', 'scope': ['src/**']}]
PRESENT = {'result': 'present', 'sources': {'articles': ARTICLES}, 'findings': []}
TASK = 'TASK-101'
TASK2 = 'TASK-102'
REC = 'aieos-core'
NOW = datetime.datetime(2026, 12, 11, 10, 0, 0, tzinfo=datetime.timezone.utc)
FENCE = {'epoch': 'e0', 'counter': 1}
H1 = datetime.timedelta(hours=1)
MSG = 'Work\n\nThe body.\n'
LEFT_OUT = 'task id: not TASK- and three digits, the form stale.stale takes'


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def digest(*parts):
    return hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()


def cid(n):
    return '%040x' % n


def no_read(repo, args, timeout=30):
    raise AssertionError('the stand-in readers make no read')


def row(path, n, text):
    """A decision-matrix row that names revision n of path by the SHA-256 of text (intent_map's form (b))."""
    return '| X1 | `%s` revision %d (SHA-256 %s) |\n' % (path, n, sha(text))


class Readers:
    """Stand-ins for base_files.read_file (files by path) and base_inputs.contract_at (contracts by task id)."""

    def __init__(self, files, contracts, at=COMMIT):
        self.at = at
        self.files = files
        self.contracts = contracts
        self.calls = []

    def read_file(self, repo, commit, path, read=None):
        """The files stand at the commit self.at alone. A file under the state directory whose folder holds nothing is
        reported missing by that folder; base_files' finding names the first part of the path that is missing."""
        self.calls.append(path)
        if commit == self.at and path in self.files:
            return {'blob': TREE, 'text': self.files[path]}, None
        folder = path.rsplit('/', 1)[0]
        held = self.files if commit == self.at else {}
        if path.startswith('.aieos/') and not any(x.startswith(folder + '/') for x in held):
            return None, ['%s is missing' % folder]
        return None, ['%s is missing' % path]

    def contract_at(self, repo, commit, task_id, read=None):
        self.calls.append(task_id)
        if task_id in self.contracts:
            return (self.contracts[task_id], 'f' * 64), None
        return None, ['no file for ' + task_id]


class Repo:
    """A stand-in for gitread.run over a table {commit: (parents, paths)}, copied in small from the
    reconcile unit tests."""

    def __init__(self, table):
        self.table = table

    def __call__(self, repo, args, *rest):
        parents, paths = self.table[args[-1]]
        if args[0] == 'cat-file':
            head = 'tree %s\n' % TREE + ''.join('parent %s\n' % p for p in parents)
            head += 'author Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n'
            return {'exit': 0, 'out': (head + MSG).encode('utf-8'), 'err': b'', 'error': None}
        out = b''.join(p.encode('utf-8') + b'\0' for p in paths)
        return {'exit': 0, 'out': out, 'err': b'', 'error': None}


class Log:
    """A stand-in writer, copied in small from the reconcile unit tests: read_log gives the bytes;
    append decides with eventlog.append and keeps the line."""

    def __init__(self):
        self.log = b''
        self.appends = []

    def read_log(self, root):
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None,
               fencing_token=None):
        self.appends.append((event_type, event_id, task_id))
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id,
                            fencing_token=fencing_token, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return r

    def add(self, event_type, payload, event_id, task_id, fencing_token=None, lease=None):
        r = eventlog.append(self.log, event_type, payload, event_id, NOW, task_id=task_id,
                            fencing_token=fencing_token, lease=lease)
        if r.result != 'appended':
            raise AssertionError((r.result, r.findings))
        self.log += r.line
        return self


def record(task, commit, versions=None):
    """A G2 observation of task at commit, in the reconcile unit tests' form."""
    return {'record_id': 'r-' + task, 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_external_ci', 'recorder': 'ci', 'subject': task,
            'commit': commit, 'intent_versions': versions or {'SPEC-001': 'v1'}, 'gate': 'G2',
            'outcome': 'pass'}


def done_task(log, task, commit, versions=None):
    """A task with a record, a submission, an accepting decision and task.done, all for commit."""
    log.add('record.added', record(task, commit, versions), 'rec-' + task, task)
    log.add('task.submitted', {'commit': commit, 'compensating': False}, 'sub-' + task, task,
            fencing_token=FENCE, lease={'task_id': task, 'fencing_token': FENCE, 'expires_at': NOW + H1})
    decision = {'record_id': 'dec-' + task, 'fact_kind': 'interpretation',
                'source_class': 'deterministic_tool_local', 'recorder': REC, 'subject': task,
                'decision': 'ACCEPT', 'evaluated_commit': commit}
    log.add('decision.acceptance', decision, 'acc-' + task, task)
    log.add('task.done', {'decision_record': 'dec-' + task}, 'done-' + task, task)
    return log


def one_done():
    return done_task(Log(), TASK, cid(2)).log


def contract(paths=(), interfaces=(), schemas=(), versions=None, task=TASK):
    c = {'task': task, 'read_set': {'paths': list(paths), 'interfaces': list(interfaces),
                                    'schemas': list(schemas)}}
    if versions is not None:
        c['input_state'] = {'intent_versions': versions}
    return c


def files(**more):
    out = {POLICY: 'policy', MATRIX: 'matrix\n'}
    out.update(more)
    return out


def produce(log, table, contracts, policy=PRESENT, commit=COMMIT, **kw):
    """values_at with the stand-in readers; policy is the policy reader's answer."""
    readers = Readers(table, contracts, at=commit)
    with mock.patch.object(rv.base_files, 'read_file', readers.read_file), \
            mock.patch.object(rv.base_inputs, 'contract_at', readers.contract_at), \
            mock.patch.object(rv.evaluation_policy, 'read_evaluation_policy', return_value=policy):
        return rv.values_at(REPO, commit, log, read=no_read, **kw), readers


class V1Arguments(unittest.TestCase):

    def test_each_wrong_argument_is_refused_before_any_read(self):
        """TASK-283 AC1: each wrong argument gives "refused", values None, uncovered [] and an
        "argument: " finding; no file or contract is read and the log is not checked."""
        good = dict(repo=REPO, commit=COMMIT, log=b'', read=None, max_tasks=5)
        bad = [('repo', ''), ('repo', 5), ('commit', 'A' * 40), ('commit', 'a' * 39), ('log', 'x'),
               ('read', 5), ('max_tasks', 0), ('max_tasks', 10001), ('max_tasks', True),
               ('max_tasks', 1.0)]
        readers = Readers(files(), {TASK: contract()})
        for name, value in bad:
            with mock.patch.object(rv.base_files, 'read_file', readers.read_file), \
                    mock.patch.object(rv.base_inputs, 'contract_at', readers.contract_at), \
                    mock.patch.object(rv.records, 'check_log') as check:
                got = rv.values_at(**dict(good, **{name: value}))
            check.assert_not_called()
            self.assertEqual((got['result'], got['values'], got['uncovered']), ('refused', None, []), name)
            self.assertTrue(got['findings'] and got['findings'][0].startswith('argument: '), (name, got))
        self.assertEqual(readers.calls, [])


class V2Log(unittest.TestCase):

    def test_a_damaged_log_is_refused(self):
        """TASK-283 AC2: a log in which records.check_log finds anything refuses the call, with
        "log: line n: " findings, and nothing is read."""
        got, readers = produce(b'x\n', files(), {})
        self.assertEqual((got['result'], got['values'], got['uncovered']), ('refused', None, []))
        self.assertTrue(got['findings'][0].startswith('log: line 1: '), got)
        self.assertEqual(readers.calls, [])

    def test_the_done_ids_come_from_task_done(self):
        """TASK-283 AC2: the tasks are the task ids of the task.done events, sorted; a task with a
        record but no task.done is not read."""
        log = done_task(done_task(Log(), TASK2, cid(2)), TASK, cid(2))
        log.add('record.added', record('TASK-103', cid(2)), 'rec-TASK-103', 'TASK-103')
        contracts = {t: contract(task=t) for t in (TASK, TASK2, 'TASK-103')}
        got, readers = produce(log.log, files(), contracts)
        self.assertEqual(got['result'], 'present', got)
        self.assertEqual(list(got['values']['tasks']), [TASK, TASK2])
        self.assertNotIn('TASK-103', readers.calls)

    def test_more_done_tasks_than_max_tasks_are_refused(self):
        """TASK-283 AC2: more DONE tasks than max_tasks refuses the call before any file is read."""
        log = done_task(done_task(Log(), TASK, cid(2)), TASK2, cid(2))
        got, readers = produce(log.log, files(), {}, max_tasks=1)
        self.assertEqual(got['result'], 'refused')
        self.assertEqual(got['findings'], ['log: 2 DONE tasks, more than max_tasks 1'])
        self.assertEqual(readers.calls, [])

    def test_a_task_id_stale_does_not_take_is_left_out(self):
        """TASK-283 AC2: a DONE task whose id is not TASK- and three digits is left out of values with
        one uncovered entry, and its contract is not read."""
        lines = [mock.Mock(event={'type': 'task.done', 'task_id': t}, duplicate_of=None)
                 for t in ('TASK-1000', TASK)]
        report = mock.Mock(lines=lines)
        report.findings.return_value = []
        with mock.patch.object(rv.records, 'check_log', return_value=report):
            got, readers = produce(b'', files(), {TASK: contract(), 'TASK-1000': contract()})
        self.assertEqual(list(got['values']['tasks']), [TASK])
        self.assertEqual(got['uncovered'], [{'ref': 'TASK-1000', 'detail': LEFT_OUT}])
        self.assertNotIn('TASK-1000', readers.calls)


class V3Articles(unittest.TestCase):

    def test_the_policy_s_articles_are_given(self):
        """TASK-283 AC3: values articles is the list that the policy reader gives."""
        got, _ = produce(one_done(), files(), {TASK: contract()})
        self.assertEqual((got['result'], got['values']['articles'], got['findings']), ('present', ARTICLES, []))

    def test_a_missing_refused_or_gap_policy_refuses_the_call(self):
        """TASK-283 AC3: a policy file that is missing, a refusal of the policy reader and an articles
        gap each refuse the whole call; none gives an empty list."""
        refused = {'result': 'refused', 'sources': {'articles': None},
                   'findings': [{'reason': 'line', 'line': 3, 'detail': 'd'}]}
        gap = {'result': 'present', 'sources': {'articles': None}, 'findings': []}
        cases = [('missing', {MATRIX: 'm'}, PRESENT), ('refused', files(), refused), ('gap', files(), gap)]
        for name, table, policy in cases:
            got, _ = produce(one_done(), table, {TASK: contract()}, policy=policy)
            self.assertEqual((got['result'], got['values'], got['uncovered']), ('refused', None, []), name)
            self.assertTrue(got['findings'][0].startswith('articles: '), (name, got))


OWN = rv.project_constitution.CONSTITUTION_FILE
OWN_TEXT = ('version: v1\nconstitution:\n  - id: SEC-1\n    category: security\n    rule: "x"\n'
            '    check: deterministic\n    severity: blocking\n  - id: INV-2\n'
            '    category: security\n    rule: "x"\n    check: deterministic\n    severity: blocking\n'
            '    scope: { paths: ["docs/**"] }\n')


class V3OwnArticles(unittest.TestCase):

    def test_a_project_s_own_articles_are_given_and_the_policy_is_not_read(self):
        """TASK-385 AC2: with a constitution of its own a project's articles are that file's, one without a scope for
        every path, whatever the evaluation policy holds; a file that states none gives an empty list."""
        refused = {'result': 'refused', 'sources': {'articles': None},
                   'findings': [{'reason': 'line', 'line': 3, 'detail': 'd'}]}
        for text, want in ((OWN_TEXT, [{'id': 'SEC-1', 'scope': ['**']}, {'id': 'INV-2', 'scope': ['docs/**']}]),
                           ('version: v1\nconstitution: []\n', [])):
            got, readers = produce(one_done(), {OWN: text}, {TASK: contract()}, policy=refused)
            self.assertEqual((got['result'], got['findings']), ('present', []))
            self.assertEqual(got['values']['articles'], want)
            self.assertNotIn(POLICY, readers.calls)

    def test_a_name_of_many_stars_goes_to_the_drift_check_as_one(self):
        """TASK-385 AC1, AC2: a name in a scope with more than three "*" is given as "*", which meets every path that
        the written one meets; three, "**" and a name without a "*" stay as they are written."""
        for written, want in (('docs/*a*a*a*b', 'docs/*'), ('*a*b*c*.md', '*'), ('**/x*x*x*x*/a.md', '**/*/a.md'),
                              ('docs/*a*a*b', 'docs/*a*a*b'), ('*a*b*.md', '*a*b*.md'), ('docs/**', 'docs/**'),
                              ('**/docs/*.md', '**/docs/*.md'), ('README.md', 'README.md')):
            got, _ = produce(one_done(), {OWN: OWN_TEXT.replace('docs/**', written)}, {TASK: contract()})
            self.assertEqual(got['values']['articles'][1], {'id': 'INV-2', 'scope': [want]}, written)
            met = [p for p in ('docs/1a2a3a4b', 'docs/aaab', '1a2b3c4.md', 'd/abc.md', 'xxxx/a.md', 'd/x1x2x3x4/a.md',
                               'docs/a.md', 'd/docs/b.md', 'README.md') if governor.matches(written, p)]
            self.assertTrue(met, written)
            self.assertEqual([p for p in met if not governor.matches(want, p)], [], written)

    def test_a_refused_constitution_refuses_the_call(self):
        """TASK-385 AC2: a constitution.yaml out of the form refuses the call, though the evaluation policy is there."""
        got, _ = produce(one_done(), files(**{OWN: 'version: v1\n'}), {TASK: contract()})
        self.assertEqual((got['result'], got['values'], len(got['findings'])), ('refused', None, 1))
        self.assertTrue(got['findings'][0].startswith('articles: %s: ' % OWN), got)

    def test_neither_place_says_what_to_write(self):
        """TASK-385 AC2: with no constitution in either place and no evaluation policy the finding names the file and
        the lines to write; with the fixed constitution there it names the policy that is missing, as before."""
        got, _ = produce(one_done(), {}, {TASK: contract()})
        fixed = rv.scope_reconcile.CONSTITUTION_PATH
        self.assertEqual(got['findings'], ['articles: ' + rv.project_constitution.neither([fixed + ' is missing'])])
        got, _ = produce(one_done(), {fixed: 'x'}, {TASK: contract()})
        self.assertEqual(got['findings'], ['articles: %s is missing' % POLICY])

    def test_a_project_without_a_decision_matrix(self):
        """TASK-385 AC2: with a constitution of its own and no matrix an id has its version and a path is uncovered
        "no_row"; the matrix itself is no uncovered entry, so a start does not stop at it; a matrix that was not read
        stays one."""
        table = {OWN: OWN_TEXT, 'docs/a.md': 'intent',
                 '.aieos/intent/requirements/REQ-1.md': '---\nid: REQ-1\nversion: v2\ntitle: T\n---\n'}
        c = contract(versions={'REQ-1': 'v1', 'docs/a.md': 'old'})
        got, _ = produce(one_done(), table, {TASK: c})
        self.assertEqual(got['values']['tasks'][TASK]['intent_current'], {'REQ-1': 'v2'})
        self.assertEqual(got['uncovered'], [{'ref': TASK, 'detail': 'intent_current, docs/a.md: no_row'}])
        uncovered = set()
        with mock.patch.object(rv.base_files, 'read_file', return_value=(None, [MATRIX + ' is a symbolic link'])):
            self.assertIsNone(rv._matrix(REPO, COMMIT, no_read, uncovered, True))
        self.assertEqual(len(uncovered), 1)


class V4ReadSet(unittest.TestCase):

    def test_path_and_interface_entries(self):
        """TASK-283 AC4: a path entry gets patterns [path], an interface entry the path of its
        component, and read_set_estimate is True."""
        c = contract(paths=['src/x.py'], interfaces=['aieos_bootstrap.stale.stale'])
        got, _ = produce(one_done(), files(), {TASK: c})
        facts = got['values']['tasks'][TASK]
        iface = {'entry': 'aieos_bootstrap.stale.stale', 'kind': 'interface',
                 'patterns': ['src/aieos_bootstrap/stale.py']}
        self.assertEqual(facts['read_set'], [{'entry': 'src/x.py', 'kind': 'path', 'patterns': ['src/x.py']},
                                             iface])
        self.assertIs(facts['read_set_estimate'], True)

    def test_a_schema_gives_none_patterns(self):
        """TASK-283 AC4: a schema entry gets patterns None; with a schema, components_of refuses, so every
        interface entry gets patterns None too."""
        c = contract(interfaces=['aieos_bootstrap.stale.stale'], schemas=['S-1'])
        got, _ = produce(one_done(), files(), {TASK: c})
        self.assertEqual(got['values']['tasks'][TASK]['read_set'], [
            {'entry': 'aieos_bootstrap.stale.stale', 'kind': 'interface', 'patterns': None},
            {'entry': 'S-1', 'kind': 'schema', 'patterns': None}])

    def test_a_read_set_out_of_form_leaves_the_task_out(self):
        """TASK-283 AC4: a read_set, or a list in it, out of form leaves the task out of values with one
        uncovered entry."""
        for bad in ('text', {'paths': 'x'}, {'paths': [1]}, {'paths': [], 'schemas': 5}, {'interfaces': [2]}):
            got, _ = produce(one_done(), files(), {TASK: {'task': TASK, 'read_set': bad}})
            self.assertEqual(got['values']['tasks'], {}, bad)
            self.assertEqual(len(got['uncovered']), 1, bad)
            self.assertEqual(got['uncovered'][0]['ref'], TASK, bad)
            self.assertTrue(got['uncovered'][0]['detail'].startswith('contract: read_set'), bad)


class V5IntentCurrent(unittest.TestCase):

    def test_a_named_hash_gives_its_version_and_the_others_are_uncovered(self):
        """TASK-283 AC5: an entity whose current hash a decision-matrix row names gets that revision; an
        unmapped entity and an absent file are each left out with one uncovered entry, and neither drops
        the others."""
        table = files(**{MATRIX: row('docs/a.md', 3, 'intent'), 'docs/a.md': 'intent', 'docs/b.md': 'other'})
        c = contract(versions={'docs/a.md': 'old', 'docs/b.md': 'old', 'docs/c.md': 'old'})
        got, _ = produce(one_done(), table, {TASK: c})
        self.assertEqual(got['values']['tasks'][TASK]['intent_current'], {'docs/a.md': 'v3'})
        self.assertEqual(got['uncovered'], [
            {'ref': TASK, 'detail': 'intent_current, docs/b.md: no_row'},
            {'ref': TASK, 'detail': 'intent_current, docs/c.md: docs/c.md is missing'}])

    def test_an_id_key_gets_the_version_of_its_file_and_the_others_are_uncovered(self):
        """TASK-357 AC2: an id key gets the version in its file, with no matrix row; an absent and a refused file are
        each left out with one uncovered entry, the absent one ending " is missing" and the refused one not."""
        good = '---\nid: REQ-1\nversion: v2\ntitle: T\n---\n'
        table = files(**{'.aieos/intent/requirements/REQ-1.md': good,
                         '.aieos/intent/decisions/ADR-1.md': good, 'docs/a.md': 'intent'})
        table[MATRIX] = row('docs/a.md', 3, 'intent')
        c = contract(versions={'REQ-1': 'v1', 'ADR-1': 'v1', 'SPEC-9': 'v1', 'docs/a.md': 'old'})
        got, _ = produce(one_done(), table, {TASK: c})
        self.assertEqual(got['values']['tasks'][TASK]['intent_current'], {'REQ-1': 'v2', 'docs/a.md': 'v3'})
        details = [u['detail'] for u in got['uncovered']]
        self.assertEqual(len(details), 2)
        self.assertEqual(details[0], 'intent_current, ADR-1: .aieos/intent/decisions/ADR-1.md: its id is not ADR-1')
        self.assertEqual(details[1], 'intent_current, SPEC-9: .aieos/intent/specs is missing')
        # a start refuses for the refused file and not for the absent one (stale_trigger, step "values")
        from aieos_bootstrap import stale_trigger
        self.assertEqual(stale_trigger._intent_failures(got['uncovered']), details[:1])

    def test_a_specification_key_needs_the_requirements_it_names(self):
        """TASK-357 AC2: a specification whose named requirement is absent or refused is left out with one uncovered
        entry, and both refuse a start (stale_trigger, step "values")."""
        spec = '---\nid: SPEC-1\nversion: v1\ntitle: S\ntraces_to: [REQ-1]\n---\n'
        key, req = '.aieos/intent/specs/SPEC-1.md', '.aieos/intent/requirements/REQ-1.md'
        good = '---\nid: REQ-1\nversion: v2\ntitle: T\n---\n'
        from aieos_bootstrap import stale_trigger
        for named, want in ((good, {'SPEC-1': 'v1'}), (None, {}), ('no front matter\n', {})):
            table = files(**{key: spec} if named is None else {key: spec, req: named})
            got, _ = produce(one_done(), table, {TASK: contract(versions={'SPEC-1': 'v1'})})
            self.assertEqual(got['values']['tasks'][TASK]['intent_current'], want)
            details = [u['detail'] for u in got['uncovered']]
            self.assertEqual(len(details), 0 if want else 1, details)
            self.assertEqual(stale_trigger._intent_failures(got['uncovered']), details)

    def test_an_unreadable_matrix_leaves_intent_current_empty(self):
        """TASK-283 AC5: when the decision matrix cannot be read, one entry with ref intent_current is
        given and the task's intent_current is empty."""
        c = contract(versions={'docs/a.md': 'old'})
        got, _ = produce(one_done(), {POLICY: 'p', 'docs/a.md': 'x'}, {TASK: c})
        self.assertEqual(got['values']['tasks'][TASK]['intent_current'], {})
        self.assertEqual(got['uncovered'], [{'ref': 'intent_current',
                                             'detail': 'decision matrix: %s is missing' % MATRIX}])

    def test_no_input_state_or_no_intent_versions_gives_an_empty_map(self):
        """TASK-283 AC5: a contract with no input_state, or no intent_versions in it, gets an empty
        intent_current and no uncovered entry."""
        bare = contract()
        empty = contract()
        empty['input_state'] = {}
        for c in (bare, empty):
            got, _ = produce(one_done(), files(), {TASK: c})
            self.assertEqual(got['values']['tasks'][TASK]['intent_current'], {})
            self.assertEqual(got['uncovered'], [])

    def test_an_input_state_out_of_form_leaves_the_task_out(self):
        """TASK-283 AC5: an input_state, or its intent_versions, out of form leaves the task out of
        values with one uncovered entry."""
        for bad in ('x', {'intent_versions': ['docs/a.md']}):
            c = contract()
            c['input_state'] = bad
            got, _ = produce(one_done(), files(), {TASK: c})
            self.assertEqual(got['values']['tasks'], {}, bad)
            self.assertEqual(len(got['uncovered']), 1, bad)
            self.assertTrue(got['uncovered'][0]['detail'].startswith('contract: input_state'), bad)


class V6Contract(unittest.TestCase):

    def test_a_refused_contract_leaves_the_task_out_and_the_others_stay(self):
        """TASK-283 AC6: a task whose contract is refused is left out with one uncovered entry; the other
        tasks stay."""
        log = done_task(done_task(Log(), TASK, cid(2)), TASK2, cid(2))
        got, _ = produce(log.log, files(), {TASK2: contract(task=TASK2)})
        self.assertEqual(list(got['values']['tasks']), [TASK2])
        self.assertEqual(got['uncovered'], [{'ref': TASK, 'detail': 'contract_at: no file for ' + TASK}])


class V7EndToEnd(unittest.TestCase):

    def test_the_values_give_both_stale_reasons_and_no_violation(self):
        """TASK-283 AC7: the values pass reconcile's argument check; a base commit after the accepted
        commit that changes a read-set path gives an evidence.stale event with reason commit; a changed
        intent file whose new hash a row names as the next revision gives reason intent_version; with
        rule_results [] there is no violation.detected and every applicable article is uncovered
        "no rule result"."""
        log = done_task(Log(), TASK, cid(2), {'docs/a.md': 'v1'})
        table = {cid(1): ([], ['docs/a.md']), cid(2): ([cid(1)], ['src/x.py']), cid(3): ([cid(2)], ['src/y.py'])}
        texts = files(**{MATRIX: row('docs/a.md', 2, 'new'), 'docs/a.md': 'new'})
        c = contract(paths=['src/y.py'], versions={'docs/a.md': sha('old')})
        got, _ = produce(log.log, texts, {TASK: c}, commit=cid(3))
        self.assertEqual(got['result'], 'present', got)
        res = reconcile.reconcile(STATE_ROOT, REPO, cid(3), got['values'], [], REC, NOW, read=Repo(table),
                                  read_log=log.read_log, append=log.append)
        self.assertEqual(res['result'], 'reconciled', res)
        self.assertEqual(res['appended'], [digest('evidence.stale', TASK, cid(3), 'commit'),
                                           digest('evidence.stale', TASK, cid(3), 'intent_version')])
        self.assertEqual([a[0] for a in log.appends], ['evidence.stale', 'evidence.stale'])
        unc = {(u['ref'], u['detail']) for u in res['uncovered']}
        self.assertTrue({('SEC-001', 'no rule result'), ('INV-001', 'no rule result')} <= unc, unc)


class V8Purity(unittest.TestCase):

    def test_a_raising_read_gives_a_refusal(self):
        """TASK-283 AC8: a read that raises, under the real base_files reader, gives "refused" and
        never raises."""
        calls = []

        def read(repo, args, timeout=30):
            calls.append(list(args))
            raise RuntimeError('no git here')
        got = rv.values_at(REPO, COMMIT, one_done(), read=read)
        self.assertEqual((got['result'], got['values'], got['uncovered']), ('refused', None, []))
        self.assertTrue(got['findings'][0].startswith('articles: '), got)
        self.assertTrue(got['findings'][0].endswith('raised RuntimeError'), got)
        self.assertEqual(len(calls), 1)

    def test_an_unexpected_exception_is_a_refusal(self):
        """TASK-283 AC8: an exception inside a step gives "refused" with "values_at: an unexpected
        <type>"."""
        with mock.patch.object(rv.records, 'check_log', side_effect=RuntimeError('x')):
            got = rv.values_at(REPO, COMMIT, b'')
        self.assertEqual((got['result'], got['findings']), ('refused', ['values_at: an unexpected RuntimeError']))

    def test_the_imports_and_names(self):
        """TASK-283 AC8: the module imports exactly hashlib, re and, from aieos_bootstrap, base_files,
        base_inputs, evaluation_policy, gitread, intent_files (as TASK-357 adds), intent_map and records, and
        project_constitution, project_rules and scope_reconcile (as TASK-385 adds); it names no open, exec, eval,
        compile or __import__, and no state directory."""
        text = SRC.read_text(encoding='utf-8')
        names = set()
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.module, 'aieos_bootstrap')
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.Name):
                self.assertNotIn(node.id, ('open', 'exec', 'eval', 'compile', '__import__'))
        self.assertEqual(names, {'hashlib', 're', 'base_files', 'base_inputs', 'evaluation_policy', 'gitread',
                                 'intent_files', 'intent_map', 'project_constitution', 'project_rules', 'records',
                                 'scope_reconcile'})
        self.assertNotIn('.aieos', text)


if __name__ == '__main__':
    unittest.main()
