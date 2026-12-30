"""Unit tests of aieos_bootstrap.launcher.start with the real stale-evidence trigger (task TASK-315 AC2, AC3, AC4):
stale_trigger.run_trigger, reconcile_values.values_at and reconcile.reconcile run unchanged over a repository held in
memory and a log whose lines eventlog.append decides; start's other callees are recording stand-ins. The helpers are
rebuilt here in tests/unit/test_launcher.py's form, not imported from it (the CI refuses an import of another test
module). No test runs Git or writes a file."""

import datetime
import hashlib
import inspect
import pathlib
import types
import unittest
from unittest import mock

from aieos_bootstrap import adapter, adapter_declaration, eventlog, gitread, launcher, reconcile_values
from aieos_bootstrap import resume_check, resume_inputs, stale, stale_trigger, startup, writer

HERE = pathlib.Path(__file__).resolve()
REPO = str(HERE.parents[2])
ROOT = str(HERE.parents[2] / 'no-such-launcher-root')
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)
LATER = NOW + datetime.timedelta(hours=1)
REC = 'aieos-launcher (unit)'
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


class Calls:
    """Stand-ins that record each call, bound to the real function's signature, and give a set answer."""

    def __init__(self, answers=None):
        self.calls = []
        self.answers = dict(answers or {})

    def make(self, name, real):
        def stand_in(*args, **kwargs):
            inspect.signature(real).bind(*args, **kwargs)
            self.calls.append((name, args, kwargs))
            a = self.answers.get(name)
            if isinstance(a, BaseException):
                raise a
            return a(*args, **kwargs) if callable(a) else a
        return stand_in

    def names(self):
        return [c[0] for c in self.calls]

    def of(self, name):
        return [c for c in self.calls if c[0] == name]


def written(*args, **kwargs):
    return writer.WriteResult(types.SimpleNamespace(result='appended', reason=None, seq=1, line=b'', findings=()))


def store(result='done', reason=None, value=None):
    return writer.StoreResult(result, reason, ['a finding'] if result != 'done' else [], value)


def ended(result='done'):
    out = dict.fromkeys(adapter.RESULT_KEYS)
    out.update({'result': result, 'reason': None if result == 'done' else 'session',
                'findings': [] if result == 'done' else ['an end finding']})
    return out


STORE = (('read_log', writer.read_log), ('expire', writer.expire_leases), ('held', writer.held_lease),
         ('start_session', writer.start_session), ('append', writer.append_event), ('grant', writer.grant_lease),
         ('release', writer.release_lease_token), ('end_session', writer.end_session),
         ('release_lease_token', writer.release_lease_token), ('recover', startup.recover),
         ('trigger', stale_trigger.run_trigger))
RECOVERED = {'result': 'recovered', 'reason': None, 'findings': [], 'appended': [], 'released': [],
             'expired': [], 'left_out': []}


def calls_for(repo, log, **answers):
    base = {'read': repo, 'read_log': lambda root: log.data, 'expire': [], 'held': None, 'start_session': store(),
            'append': written, 'grant': store(value=LEASE), 'release': store(), 'end_session': store(value=[]),
            'release_lease_token': store(), 'recover': RECOVERED}
    base.update(answers)
    return Calls(base)


def declared(max_risk):
    """The answer a test gives for adapter_declaration.read_declaration (TASK-117 AC3): absent for None, else low with
    the tier the test names. A test-only seam: the real read never gives a tier above low, the Resume Check still
    compares any tier."""
    if max_risk is None:
        return {'result': 'absent', 'max_risk': None, 'findings': []}
    return {'result': 'low', 'max_risk': max_risk, 'findings': []}


def absent_declaration(repo, base, adapter_name, run=None):
    """A stand-in for the declaration read that finds no declaration (TASK-117 AC3)."""
    return declared(None)


def launch(c, max_risk='critical', stub=(), **over):
    """launcher.start with every store function and the read a recording stand-in; the names in stub also replace
    adapter.start ('start') and adapter.end ('end'). TASK-117 AC3: launcher.start has no max_risk argument; max_risk
    here is the tier the recording stand-in of read_declaration answers (declared(max_risk)), unless the test put its
    own answer under 'read_declaration' in c. TASK-090's step is given a read_sessions stand-in that records
    nothing and lists no session, unless the test gives its own, and per-session stand-ins that record any call into a
    list; that list must stay empty, so launch raises AssertionError after start returns otherwise (TASK-090 AC7)."""
    kw = {name: c.make(name, real) for name, real in STORE}
    kw['read'] = c.make('read', gitread.run)
    c.answers.setdefault('read_declaration', declared(max_risk))
    kw['read_declaration'] = c.make('read_declaration', adapter_declaration.read_declaration)
    if 'start' in stub:
        kw['start'] = c.make('start', adapter.start)
    if 'end' in stub:
        kw['end'] = c.make('end', adapter.end)
    stray = []
    kw['read_sessions'] = lambda root, task_id: store(value=[])
    for name in ('session_leases', 'stored_reads', 'remove_reads', 'observe_gone'):
        kw[name] = lambda *a, name=name, **k: stray.append(name)
    args = dict(root=ROOT, repo=REPO, task_id=TASK, adapter_name='unit', holder='agent-1', recorder=REC, now=NOW,
                expires_at=LATER)
    args.update(kw)
    args.update(over)
    r = launcher.start(**args)
    if stray:
        raise AssertionError('a per-session callee was called with no session listed: %r' % (stray,))
    return r


class Base(unittest.TestCase):
    def assert_form(self, r):
        self.assertEqual(tuple(r), launcher.START_KEYS)
        self.assertTrue(all(isinstance(f, str) for f in r['findings']))

    def closed(self, r, result='refused'):
        self.assert_form(r)
        self.assertEqual(r['result'], result)
        self.assertTrue(r['findings'])
        self.assertIsNone(r['environment'])
        self.assertIsNone(r['fencing_token'])


POLICY_PATH = reconcile_values.POLICY_PATH
MATRIX_PATH = reconcile_values.MATRIX_PATH
FENCE = '`' * 3
EVAL_POLICY = '\n'.join([
    '# p', '', '## 3. The sources', '', FENCE + 'yaml', 'owner_kept_rules: []', 'articles:', '  - id: INV-001',
    '    scope: [src/**]', '    evidence_required: [ai_review]', 'default_profiles: gap',
    'requirement_profiles: []', 'delegation: false', 'auto_accept: gap', FENCE, ''])
WITH = {POLICY_PATH: EVAL_POLICY, MATRIX_PATH: '# m\n'}
KEPT = 'stale_trigger: reconciled, 0 appended; uncovered by kind: no rule result 1'
REFUSED = "stale_trigger: result 'refused', step 'values'"
NO_MATRIX = 'stale_trigger: decision matrix: docs/pre-genesis/decision-matrix.md is missing'
NO_POLICY = 'stale_trigger: articles: docs/specs/evaluation-policy-gov-aieos.md is missing'
REVERIFY_NONE = 'reverify: due 0, failed 0'


class TASK315RealTrigger(Base):
    """TASK-315 AC2, AC3 and AC4 through launcher.start with the real trigger (trigger=None)."""

    def go(self, extra=None, read_log=None):
        repo = world(extra)
        answers = {} if read_log is None else {'read_log': read_log}
        c = calls_for(repo, approved_log(repo), **answers)
        return c, launch(c, stub=('start', 'end'), trigger=None)

    def test_a_log_cut_inside_its_last_line_is_refused_and_not_repaired(self):
        """TASK-315 AC2 (kills m10): over a policy and a matrix that reconcile, a log cut inside its last line is
        refused with reason "stale_trigger" and the trigger's findings, and nothing is appended."""
        repo = world(WITH)
        torn = approved_log(repo).data[:-7]
        self.assertTrue(torn and not torn.endswith(b'\n'))
        reads = []

        def read_log(root):
            reads.append(root)
            return torn
        c = calls_for(repo, Log(), read_log=read_log)
        r = launch(c, stub=('start', 'end'), trigger=None)
        self.closed(r)
        self.assertEqual(r['reason'], 'stale_trigger')
        self.assertEqual(r['findings'][0], REFUSED)
        self.assertTrue(r['findings'][1].startswith('stale_trigger: log: line 1: '), r['findings'])
        self.assertTrue(reads)
        self.assertEqual((c.of('append'), c.of('start_session')), ([], []))

    def test_an_empty_log_goes_past_the_trigger(self):
        """TASK-315 AC2, the control of m10: the same start over an empty log is not refused by the trigger."""
        c, r = self.go(WITH, read_log=lambda root: b'')
        self.assertEqual((r['result'], r['reason']), ('refused', 'view'))
        self.assertEqual(r['findings'][0], KEPT)
        self.assertEqual(c.of('append'), [])

    def test_a_policy_and_a_matrix_reconcile_and_the_start_goes_on(self):
        """TASK-315 AC4, the control of the refusals: with an accepted policy and a matrix the real trigger reconciles,
        appends nothing, and start goes on to adapter.start (a stand-in that gives None here)."""
        c, r = self.go(WITH)
        self.assertEqual((r['result'], r['reason']), ('refused', 'start'))
        self.assertEqual(r['findings'][0], KEPT)
        self.assertEqual(c.of('append'), [])
        self.assertEqual(len(c.of('start')), 1)
        self.assertEqual(r['findings'][1], REVERIFY_NONE)

    def test_a_matrix_that_is_not_there_refuses_the_start(self):
        """TASK-315 AC4, case (a), through the real start: an accepted policy and no decision matrix at the head."""
        c, r = self.go({POLICY_PATH: EVAL_POLICY})
        self.closed(r)
        self.assertEqual(r['reason'], 'stale_trigger')
        self.assertEqual(r['findings'], [REFUSED, 'stale_trigger: ' + stale_trigger.INTENT_FINDING, NO_MATRIX])
        self.assertEqual((c.of('append'), c.of('start_session')), ([], []))

    def test_a_policy_that_is_not_there_refuses_the_start(self):
        """TASK-315 KNOWN LIMIT (i): no evaluation policy at the head refuses every start."""
        c, r = self.go()
        self.closed(r)
        self.assertEqual(r['reason'], 'stale_trigger')
        self.assertEqual(r['findings'], [REFUSED, NO_POLICY])
        self.assertEqual((c.of('append'), c.of('start_session')), ([], []))

    def test_a_record_naming_an_intent_with_no_current_version_appends_one_stale_event(self):
        """TASK-315 AC3, through the real start: a DONE task whose record names an intent that no matrix row gives a
        version appends one evidence.stale event, and start is not refused by the trigger."""
        repo = world(WITH)
        commit = repo.parents[repo.head][0]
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
        c = calls_for(repo, log)
        r = launch(c, stub=('start', 'end'), trigger=None)
        self.assertEqual((r['result'], r['reason']), ('refused', 'view'))
        self.assertEqual(r['findings'][0], 'stale_trigger: reconciled, 1 appended; uncovered by kind: '
                                           'intent_current 1, no rule result 1, rule 3 1')
        self.assertEqual([call[1][1] for call in c.of('append')], ['evidence.stale'])
        self.assertEqual(r['findings'][1], REVERIFY_NONE)


OTHER = 'TASK-099'
OTHER_LEASE = {'task_id': OTHER, 'fencing_token': FENCING, 'expires_at': LATER}
TRIGGER_AT = 'd' * 40
CURRENT = {'docs/specs/s.md': 'v2'}
TRIGGER_VALUES = {'articles': [], 'tasks': {OTHER: {'intent_current': CURRENT, 'read_set': [],
                                                    'read_set_estimate': True}}}
TRIGGER_KEPT = 'stale_trigger: reconciled, 0 appended; uncovered by kind: none'
NO_VALUES = 'reverify: the trigger gave no values mapping'
AFTER_LOG = ('view', 'held', 'state', 'inputs', 'start')
ABSENT = object()


def reconciled(values):
    """A stand-in trigger that reconciles, appends nothing and gives values under the key "values" (no key for
    ABSENT)."""
    answer = {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': [],
              'reconcile': {'result': 'reconciled', 'reason': None, 'findings': [], 'appended': [], 'duplicate': [],
                            'already': [], 'uncovered': []}}
    if values is not ABSENT:
        answer['values'] = values
    return lambda root, repo, head, recorder, now, **kwargs: dict(answer)


def refusing(root, repo, head, recorder, now, **kwargs):
    """A stand-in trigger that refuses, so that start is refused at the step "stale_trigger" (TASK-315)."""
    return {'result': 'refused', 'step': 'values', 'findings': ['f'], 'values_uncovered': [], 'reconcile': None,
            'values': None}


def done_log(repo, ids=('r-1',), outcome=None):
    """The approved log of the repo, then OTHER made DONE as reconcile reads it (the events of the last test of
    TASK315RealTrigger), one evidence.stale event of OTHER at TRIGGER_AT that lists ids and, when outcome is given,
    one record.added of OTHER that answers r-1 with that outcome."""
    data = approved_log(repo).data
    commit = repo.parents[repo.head][0]
    rec = {'record_id': 'r-1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
           'recorder': 'ci', 'subject': OTHER, 'commit': commit, 'intent_versions': {'docs/specs/s.md': 'v1'},
           'gate': 'G2', 'outcome': 'pass'}
    decision = {'record_id': 'dec-9', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
                'recorder': 'aieos-core', 'subject': OTHER, 'decision': 'ACCEPT', 'evaluated_commit': commit}
    stale_id = stale._event_id(OTHER, TRIGGER_AT, 'commit')
    events = [('record.added', rec, 'rec-9', None, None),
              ('task.submitted', {'commit': commit, 'compensating': False}, 'sub-9', FENCING, OTHER_LEASE),
              ('decision.acceptance', decision, 'acc-9', None, None),
              ('task.done', {'decision_record': 'dec-9'}, 'done-9', None, None),
              ('evidence.stale', {'records': list(ids), 'reason': 'commit'}, stale_id, None, None)]
    if outcome is not None:
        answer = dict(rec, record_id='a-1', commit=TRIGGER_AT, intent_versions=dict(CURRENT), outcome=outcome,
                      refers_to='r-1')
        events.append(('record.added', answer, 'ans-9', None, None))
    for event_type, payload, event_id, fence, lease in events:
        got = eventlog.append(data, event_type, payload, event_id, NOW, task_id=OTHER, fencing_token=fence,
                              lease=lease)
        if got.result != 'appended':
            raise AssertionError(got.findings)
        data += got.line
    return data


class TASK339CountLine(Base):
    """Task TASK-339 AC4: the count line of step 3b4 through launcher.start with a stand-in trigger."""

    def line(self, *details):
        answer = {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': [],
                  'reconcile': {'appended': [], 'uncovered': [{'ref': 'TASK-001', 'detail': d} for d in details]}}
        repo = world()
        c = calls_for(repo, approved_log(repo), trigger=answer)
        r = launch(c, stub=('start', 'end'))
        head = 'stale_trigger: reconciled, 0 appended; uncovered by kind: '
        self.assertTrue(r['findings'][0].startswith(head), r['findings'])
        return r['findings'][0][len(head):]

    def test_many_ambiguous_ids_do_not_hide_another_kind(self):
        """task TASK-339 AC4: twenty records with ambiguous ids are one kind, so the stale entry is still shown."""
        details = ['decision record dec-%02d is ambiguous: its matches differ on evaluated_commit' % i
                   for i in range(20)]
        self.assertEqual(self.line(*(details + ['stale event not appended: x'])),
                         'decision record is ambiguous: its matches differ on evaluated_commit 20, '
                         'stale event not appended 1')

    def test_each_record_detail_is_one_kind_without_its_id(self):
        """task TASK-339 AC4: each of the four details counts without the id, whatever the id holds."""
        ends = ('not in the log', 'is not an ACCEPT decision', 'has no evaluated_commit',
                'is ambiguous: its matches differ on evaluated_commit')
        for end in ends:
            with self.subTest(end=end):
                self.assertEqual(self.line('decision record a,b:c %s' % end, 'decision record d\ne %s' % end),
                                 'decision record %s 2' % end)

    def test_more_than_twenty_kinds_are_counted(self):
        """task TASK-339 AC4: the line shows twenty kinds and says how many it leaves out, and nothing at twenty."""
        kinds = ['kind %02d' % i for i in range(22)]
        shown = ', '.join('%s 1' % k for k in kinds[:20])
        self.assertEqual(self.line(*kinds[:20]), shown)
        self.assertEqual(self.line(*kinds[:21]), shown + ', and 1 more kinds')
        self.assertEqual(self.line(*kinds), shown + ', and 2 more kinds')


class TASK321Reverify(Base):
    """TASK-321 AC6 (D7, D8): the step "reverify" of launcher.start, after "log" and before "view", over the log
    bytes of the step "log" and the "values" of a stand-in trigger's answer; it never refuses a start and appends
    nothing."""

    def go(self, ids=('r-1',), outcome=None, values=TRIGGER_VALUES, trigger=None, **answers):
        repo = world(WITH)
        data = done_log(repo, ids, outcome)
        answers.setdefault('read_log', lambda root: data)
        c = calls_for(repo, Log(), **answers)
        return c, launch(c, stub=('start', 'end'), trigger=trigger or reconciled(values))

    def lines(self, r):
        return [f for f in r['findings'] if f.startswith('reverify: ')]

    def test_a_due_entry_is_kept_after_the_trigger_line_and_the_start_goes_on(self):
        """The count line and the entry line follow the trigger's line; the log is read once; nothing is appended."""
        c, r = self.go()
        self.assert_form(r)
        self.assertIn(r['reason'], AFTER_LOG)
        due = 'reverify: due %s r-1 (commit)' % OTHER
        self.assertEqual(r['findings'][:3], [TRIGGER_KEPT, 'reverify: due 1, failed 0', due])
        self.assertEqual(len(c.of('read_log')), 1)
        self.assertEqual(c.of('append'), [])

    def test_a_failed_answer_is_kept_and_a_passing_one_ends_due(self):
        """A fail answer ends due and is listed; a pass answer ends due and is not listed."""
        c, r = self.go(outcome='fail')
        self.assertIn(r['reason'], AFTER_LOG)
        failed = 'reverify: failed %s a-1 answers r-1' % OTHER
        self.assertEqual(self.lines(r), ['reverify: due 0, failed 1', failed])
        c, r = self.go(outcome='pass')
        self.assertEqual(self.lines(r), [REVERIFY_NONE])

    def test_at_most_twenty_entry_lines_are_kept(self):
        """21 due ids give the count line and the first 20 entry lines."""
        ids = ['r-%02d' % n for n in range(1, 22)]
        c, r = self.go(ids=ids)
        self.assertEqual(launcher.REVERIFY_SHOWN, 20)
        expected = ['reverify: due 21, failed 0'] + ['reverify: due %s %s (commit)' % (OTHER, i) for i in ids[:20]]
        self.assertEqual(self.lines(r), expected)

    def test_a_raise_keeps_one_line_and_the_start_goes_on(self):
        """Kills M9: a raise inside the step keeps one line and the start is not refused at the step."""
        with mock.patch.object(launcher.reverify, 'due', side_effect=RuntimeError('x')):
            c, r = self.go()
        self.assertIn(r['reason'], AFTER_LOG)
        self.assertEqual(r['findings'][:2], [TRIGGER_KEPT, 'reverify: a step raised RuntimeError'])
        self.assertEqual(self.lines(r), ['reverify: a step raised RuntimeError'])

    def test_values_out_of_form_keep_one_line_and_the_start_goes_on(self):
        """No values mapping, or values that reverify.due refuses, keep one line, and the start goes on."""
        raised = 'reverify: a step raised ValueError'
        for values, line in ((None, NO_VALUES), ([], NO_VALUES), ('x', NO_VALUES), (ABSENT, NO_VALUES),
                             ({'tasks': []}, raised)):
            with self.subTest(values=values):
                c, r = self.go(values=values)
                self.assertIn(r['reason'], AFTER_LOG)
                self.assertEqual(r['findings'][:2], [TRIGGER_KEPT, line])
                self.assertEqual(self.lines(r), [line])

    def test_a_start_refused_before_the_log_read_has_no_reverify_line(self):
        """A start refused at the trigger, the declaration or the log read never reaches the step."""
        refused = {'result': 'refused', 'max_risk': None, 'findings': ['d']}
        cases = (({'read_declaration': refused}, None, 'declaration'),
                 ({'read_log': lambda root: 'text'}, None, 'log'),
                 ({}, refusing, 'stale_trigger'))
        for answers, trigger, reason in cases:
            with self.subTest(reason=reason):
                c, r = self.go(trigger=trigger, **answers)
                self.assertEqual(r['reason'], reason)
                self.assertEqual(self.lines(r), [])


class TASK321StaleAnswerAtTheSameHead(Base):
    """TASK-321 AC11 (task TASK-338; DEF-0058 P3), with the real trigger: a stale record added to a DONE task after a
    start whose trigger appended the task's evidence.stale event at the head is not listed at that head. The later
    starts, through launcher.start, leave the event out, count it as uncovered and are not refused at the step
    "stale_trigger"; at a moved head stale_trigger.run_trigger, called directly, appends an event that lists it. The
    writer stand-in decides each append by eventlog.append on the same log held in memory."""

    def test_a_stale_answer_after_a_run_is_counted_and_later_starts_at_that_head_go_on(self):
        """TASK-321 AC11 (task TASK-338): a start appends; a stale answer follows; two later starts are not refused at
        the trigger and append nothing; a moved head appends one event that lists the record."""
        repo = world(WITH)
        commit = repo.parents[repo.head][0]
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

        def append(root, event_type, payload, event_id, appended_at, recorder, task_id=None, **kwargs):
            got = eventlog.append(log.data, event_type, payload, event_id, appended_at, task_id=task_id)
            if got.result == 'appended':
                log.data += got.line
            return writer.WriteResult(got)
        stale_id = stale._event_id(TASK, repo.head, 'intent_version')
        c = calls_for(repo, log, append=append)
        r = launch(c, stub=('start', 'end'), trigger=None)
        self.assertEqual((r['result'], r['reason']), ('refused', 'view'))
        self.assertEqual(r['findings'][0], 'stale_trigger: reconciled, 1 appended; uncovered by kind: '
                                           'intent_current 1, no rule result 1, rule 3 1')
        self.assertEqual(log.data.count(b'"type":"evidence.stale"'), 1)
        self.assertEqual(log.data.count(stale_id.encode('ascii')), 1)
        answer = dict(rec, record_id='a-1', commit=repo.head, refers_to='r-1')
        got = eventlog.append(log.data, 'record.added', answer, 'ans-1', NOW, task_id=TASK)
        self.assertEqual(got.result, 'appended', got.findings)
        log.data += got.line
        kept = log.data
        for run in (1, 2):
            with self.subTest(run=run):
                c = calls_for(repo, log, append=append)
                r = launch(c, stub=('start', 'end'), trigger=None)
                self.assertEqual((r['result'], r['reason']), ('refused', 'view'))
                self.assertEqual(r['findings'][0], 'stale_trigger: reconciled, 0 appended; uncovered by kind: '
                                                   'intent_current 1, no rule result 1, rule 3 1, '
                                                   'stale event not appended 1')
                self.assertEqual(c.of('append'), [])
                self.assertEqual(log.data, kept)
        moved = repo.commit(dict(repo.files[repo.head], **{'docs/n.md': 'n\n'}), [repo.head], 'moved')
        out = stale_trigger.run_trigger(ROOT, REPO, moved, REC, NOW, read=repo, read_log=lambda root: log.data,
                                        append=append)
        self.assertEqual((out['result'], out['step']), ('reconciled', None), out['findings'])
        self.assertEqual(out['reconcile']['appended'], [stale._event_id(TASK, moved, 'intent_version')])
        self.assertEqual(log.data.count(b'"type":"evidence.stale"'), 2)
        self.assertIn(b'"records":["a-1"]', log.data.splitlines()[-1])
