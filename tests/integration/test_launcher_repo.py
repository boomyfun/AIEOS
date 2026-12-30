"""Integration tests of aieos_bootstrap.launcher over this repository's history (TASK-086 AC11): start for TASK-088
with HEAD fixed at f216376e by a stand-in read that answers only the exact HEAD form, the exact base form
(refs/heads/main), the exact config form (TASK-110, b'') and the exact status form (TASK-109, clean) and forwards
every other call to gitread.run unchanged. In TASK086AC11Repository the log is a stand-in holding TASK-088's
task.approved; in TASK302RealRecovery it is an in-memory log that starts empty. Every store function that start is
given is a stand-in bound to the real function's signature; the others are the real functions (start's read_sessions,
session_leases, stored_reads and remove_reads, which are writer functions, and observe_gone, which is read_set_record's
real default and not a writer function, and, in TASK302RealRecovery, recover's held_leases, held_submissions,
watermark_state, set_watermark and release_lease_token, which are writer functions), which write nothing there only
because the root has no store. The repository must hold the full history, as
tests/integration/test_resume_log_inputs_repo.py needs. Each test names its criteria in its own docstring."""

import datetime
import inspect
import pathlib
import types
import unittest
from unittest import mock

from aieos_bootstrap import adapter, adapter_declaration, base_files, eventlog, gitread, launcher, resume_check
from aieos_bootstrap import resume_inputs, writer

REPO = str(pathlib.Path(__file__).resolve().parents[2])
ROOT = str(pathlib.Path(__file__).resolve().parents[2] / 'no-such-launcher-root')
COMMIT = 'f216376e75a25945d9056d195e7282b589457a0b'
TASK = 'TASK-088'
PINNED = 'e1578939404da0b61d56d9187521b92c923e7cb841acdf15d0afb7155605a135'
HEAD_ARGS = ['rev-parse', '--verify', '--end-of-options', 'HEAD']
BASE_ARGS = ['rev-parse', '--verify', '--end-of-options', 'refs/heads/main']
STATUS_ARGS = list(gitread.STATUS_HEAD) + [':(exclude)' + writer.STATE_DIR]
CONFIG_ARGS = list(gitread.CONFIG_LIST)
NOW = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)
LATER = NOW + datetime.timedelta(hours=1)
REC = 'aieos-launcher (integration)'


def setUpModule():
    """The resume_check.py at COMMIT is older than the installed one, so a start there is refused since TASK-385; here
    it stands for the installed file, which test_an_older_check_at_the_head_is_refused leaves out."""
    held, found = base_files.read_file(REPO, COMMIT, launcher.RESUME_CHECK)
    if found is not None:
        raise AssertionError(found)
    patch = mock.patch.object(launcher, '_installed', lambda: held['text'].encode('utf-8'))
    patch.start()
    unittest.addModuleCleanup(patch.stop)


class TASK385AnotherCheck(unittest.TestCase):
    def test_an_older_check_at_the_head_is_refused(self):
        """TASK-385 AC4: the real resume_check.py of f216376e is not the installed one, so its commit gives findings and
        no hash; the installed file against this repository's own is the unit tests' part."""
        with mock.patch.object(launcher, '_installed', pathlib.Path(resume_check.__file__).read_bytes):
            code, found = launcher._engine(REPO, COMMIT, None)
        self.assertEqual((code, len(found)), (None, 1))
        self.assertIn('is not the resume_check.py of the AIEOS that is running', found[0])
        self.assertEqual(launcher._engine(REPO, COMMIT, None), (PINNED, None))


def recovered(root, repo, recorder, now, **kwargs):
    """A stand-in for recovery at start that recovers and does nothing (TASK-302)."""
    return {'result': 'recovered', 'reason': None, 'findings': [], 'appended': [], 'released': [], 'expired': [],
            'left_out': []}


def triggered(root, repo, head, recorder, now, **kwargs):
    """A stand-in for the stale-evidence trigger at start that reconciles and does nothing (TASK-315)."""
    return {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': [],
            'reconcile': {'result': 'reconciled', 'reason': None, 'findings': [], 'appended': [], 'duplicate': [],
                          'already': [], 'uncovered': []}}


class Calls:
    """Stand-ins that record each call, bound to the real function's signature, and give a set answer."""

    def __init__(self, answers):
        self.calls = []
        self.answers = dict(answers)

    def make(self, name, real):
        def stand_in(*args, **kwargs):
            inspect.signature(real).bind(*args, **kwargs)
            self.calls.append((name, args, kwargs))
            a = self.answers.get(name)
            return a(*args, **kwargs) if callable(a) else a
        return stand_in

    def of(self, name):
        return [c for c in self.calls if c[0] == name]


class Intercept:
    """A read that answers only the exact HEAD form and the exact base form (refs/heads/main) with COMMIT, the exact
    config form (TASK-110) and the exact status form (TASK-109) with b'' and forwards every other call to gitread.run
    unchanged, recording the forwarded calls."""

    def __init__(self):
        self.forwarded = []

    def __call__(self, repo, args, timeout=30):
        if list(args) == HEAD_ARGS or list(args) == BASE_ARGS:
            return {'exit': 0, 'out': (COMMIT + '\n').encode('ascii'), 'err': b'', 'error': None}
        if list(args) == CONFIG_ARGS or list(args) == STATUS_ARGS:
            return {'exit': 0, 'out': b'', 'err': b'', 'error': None}
        self.forwarded.append((repo, list(args), timeout))
        return gitread.run(repo, args, timeout)


def absent(*args, **kwargs):
    """The stand-in of the declaration read (TASK-117 AC3): no declaration for the adapter at the base (the repository
    holds no policy file at the commit), the existing path to check 7."""
    return {'result': 'absent', 'max_risk': None, 'findings': []}


def written(*args, **kwargs):
    return writer.WriteResult(types.SimpleNamespace(result='appended', reason=None, seq=1, line=b'', findings=()))


def ended(*args, **kwargs):
    out = dict.fromkeys(adapter.RESULT_KEYS)
    out.update({'result': 'done', 'findings': []})
    return out


class TASK086AC11Repository(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        given, found = resume_inputs.git_inputs(REPO, COMMIT, TASK, b'')
        if found is not None:
            raise AssertionError(found)
        r = eventlog.append(b'', 'task.approved', {'contract_version': 'v1', 'contract_hash': given['contract_hash'],
                                                   'approval_record': 'r'}, 'appr-088', NOW, task_id=TASK)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        log = r.line
        cls.read = Intercept()
        cls.c = Calls({'read_log': lambda root: log, 'expire': [], 'held': None,
                       'start_session': writer.StoreResult('done'), 'append': written,
                       'grant': writer.StoreResult('done'), 'release': writer.StoreResult('done'),
                       'start': adapter.start, 'end': ended, 'read_declaration': absent})
        kw = {name: cls.c.make(name, real) for name, real in (
            ('read_log', writer.read_log), ('expire', writer.expire_leases), ('held', writer.held_lease),
            ('start_session', writer.start_session), ('append', writer.append_event), ('grant', writer.grant_lease),
            ('release', writer.release_lease_token), ('start', adapter.start), ('end', adapter.end),
            ('read_declaration', adapter_declaration.read_declaration))}
        cls.result = launcher.start(ROOT, REPO, TASK, 'integration', 'agent-1', REC, NOW, LATER, read=cls.read,
                                    recover=recovered, trigger=triggered, **kw)

    def record(self):
        return next(call[1][2] for call in self.c.of('append') if call[1][1] == 'decision.execution')

    def test_the_reads(self):
        """TASK-086 AC11: HEAD is f216376e; every other read is forwarded to gitread.run unchanged, rev-list,
        diff-tree and cat-file calls among them, and each passes gitread.form_error."""
        self.assertEqual(self.result['head_commit'], COMMIT, self.result['findings'])
        subs = {args[0] for _, args, _ in self.read.forwarded}
        for sub in ('rev-list', 'diff-tree', 'cat-file'):
            self.assertIn(sub, subs)
        self.assertNotIn(HEAD_ARGS, [args for _, args, _ in self.read.forwarded])
        for call in self.read.forwarded:
            self.assertIsNone(gitread.form_error(*call), call)

    def test_the_inputs_and_the_engine(self):
        """TASK-086 AC11: code_sha256 equals the CI's pinned Resume Check e1578939… (aieos-checks.yml :153); the
        inputs' keys equal resume_check.INPUT_KEYS."""
        args = self.c.of('start')[0][1]
        self.assertEqual(set(args[4]), set(resume_check.INPUT_KEYS))
        self.assertEqual(args[5], PINNED)

    def test_a_contract_that_is_not_the_approved_one_gives_check_0(self):
        """TASK-086 AC11: with a task.approved naming a contract hash other than the contract at COMMIT, the real Resume
        Check answers with its check 0 error (decision None and the error "check 0: the contract at HEAD is not the
        approved contract"); start gives "not granted" with reason "decision" and no fencing token, and no lease is
        granted. The error text is in the decision record passed to the append stand-in, not in start's answer."""
        r = eventlog.append(b'', 'task.approved', {'contract_version': 'v1', 'contract_hash': 'f' * 64,
                                                   'approval_record': 'r'}, 'appr-088', NOW, task_id=TASK)
        self.assertEqual(r.result, 'appended')
        c = Calls({'read_log': lambda root: r.line, 'expire': [], 'held': None,
                   'start_session': writer.StoreResult('done'), 'append': written,
                   'grant': writer.StoreResult('done'), 'release': writer.StoreResult('done'),
                   'start': adapter.start, 'end': ended, 'read_declaration': absent})
        kw = {name: c.make(name, real) for name, real in (
            ('read_log', writer.read_log), ('expire', writer.expire_leases), ('held', writer.held_lease),
            ('start_session', writer.start_session), ('append', writer.append_event), ('grant', writer.grant_lease),
            ('release', writer.release_lease_token), ('start', adapter.start), ('end', adapter.end),
            ('read_declaration', adapter_declaration.read_declaration))}
        out = launcher.start(ROOT, REPO, TASK, 'integration', 'agent-1', REC, NOW, LATER, read=Intercept(),
                             recover=recovered, trigger=triggered, **kw)
        record = next(call[1][2] for call in c.of('append') if call[1][1] == 'decision.execution')
        self.assertIsNone(record['decision'])
        self.assertEqual(record['error'], 'check 0: the contract at HEAD is not the approved contract')
        self.assertEqual((out['result'], out['reason']), ('not granted', 'decision'), out['findings'])
        self.assertIsNone(out['fencing_token'])
        self.assertIsNone(out['environment'])
        self.assertEqual(c.of('grant'), [])

    def test_the_decision(self):
        """TASK-086 AC11: the decision record's check 7 fired with "the runtime has no declaration"; its decision
        equals "STOP: scope invalid" (check 2); no lease is granted and adapter.end's stand-in is called once."""
        record = self.record()
        seven = next(c for c in record['checks'] if c['check'] == 7)
        self.assertEqual((seven['status'], seven['detail']), ('fired', 'the runtime has no declaration'))
        self.assertEqual(record['decision'], 'STOP: scope invalid')
        self.assertEqual(self.result['decision'], 'STOP: scope invalid')
        self.assertEqual(self.result['result'], 'not granted')
        self.assertIsNone(self.result['environment'])
        self.assertEqual(self.c.of('grant'), [])
        self.assertEqual(len(self.c.of('end')), 1)
        self.assertIsNone(self.c.of('end')[0][1][3])

    def test_the_declaration_is_read_at_the_head_with_the_repo(self):
        """TASK-086 AC11, as TASK-117 AC3 changes it: start has no tier argument; the declaration seam is called once
        with the repo path, the head commit that step "head" gave (f216376e) and the adapter name, and no run; the
        stand-in answers "absent", so the runtime's max_risk reaches the inputs as None and check 7 fires with "the
        runtime has no declaration" (the existing path); the tier is not a caller's."""
        calls = self.c.of('read_declaration')
        self.assertEqual(len(calls), 1)
        self.assertEqual((calls[0][1], calls[0][2]), ((REPO, COMMIT, 'integration'), {}))
        args = self.c.of('start')[0][1]
        self.assertEqual(args[4]['runtime'], {'adapter': 'integration', 'max_risk': None})


class TASK302RealRecovery(unittest.TestCase):
    def test_the_real_recovery_runs_inside_start(self):
        """TASK-086 AC11, as TASK-302 changes it: with recover left at its default, start runs the real recovery over
        this repository on a root with no store; the call is in form, so no refusal comes from the recovery step. The
        root is an existing folder of the tests that holds no state folder, the log is held in memory by stand-ins bound
        to the real signatures, and no file is written."""
        root = str(pathlib.Path(__file__).resolve().parent)
        state = pathlib.Path(root) / writer.STATE_DIR
        self.assertFalse(state.exists())
        log = [b'']

        def read_log(root):
            return log[0]

        def append(root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None):
            if event_type == 'decision.execution':
                return written()
            r = eventlog.append(log[0], event_type, payload, event_id, appended_at, task_id=task_id,
                                fencing_token=fencing_token, recorder=recorder)
            if r.result == 'appended':
                log[0] += r.line
            return writer.WriteResult(r)

        c = Calls({'read_log': read_log, 'expire': [], 'held': None, 'start_session': writer.StoreResult('done'),
                   'append': append, 'grant': writer.StoreResult('done'), 'release': writer.StoreResult('done'),
                   'start': adapter.start, 'end': ended, 'read_declaration': absent})
        kw = {name: c.make(name, real) for name, real in (
            ('read_log', writer.read_log), ('expire', writer.expire_leases), ('held', writer.held_lease),
            ('start_session', writer.start_session), ('append', writer.append_event), ('grant', writer.grant_lease),
            ('release', writer.release_lease_token), ('start', adapter.start), ('end', adapter.end),
            ('read_declaration', adapter_declaration.read_declaration))}
        out = launcher.start(root, REPO, TASK, 'integration', 'agent-1', REC, NOW, LATER, read=Intercept(), **kw)
        self.assertFalse(state.exists())
        self.assertEqual(out['head_commit'], COMMIT, out['findings'])
        self.assertNotIn(out['reason'], ('recover', 'head', 'base', 'root'), out['findings'])
        self.assertTrue(any(f.startswith('recover: ') for f in out['findings']), out['findings'])


class TASK163TraceRepository(unittest.TestCase):
    def test_a_traced_run_over_the_history(self):
        """TASK-163 AC4, AC5: run_task with a trace, HEAD stood in as f216376e and every other Git read forwarded,
        writes the file's SHA-256 at that commit into the contract; a path absent at that commit refuses with nothing
        written."""
        texts = []

        def write_contract(root, task_id, text):
            texts.append(text)
            return writer.StoreResult('done', value=writer.STATE_DIR + '/tasks/' + task_id + '.yaml')

        def go(trace):
            return launcher.run_task(REPO, 'TASK-999', 'Trace a made-up task.', 'decision_agent', 'D-1', (),
                                     lambda: NOW, read=Intercept(), read_log=lambda root: b'',
                                     write_contract=write_contract, append=written, trace=trace)

        out = go(['docs/pre-genesis/constitution.md'])
        self.assertEqual((out['result'], len(texts)), ('done', 1), out['findings'])
        self.assertIn('traces_to:\n  - docs/pre-genesis/constitution.md\ninput_state:\n', texts[0])
        self.assertIn('  intent_versions:\n    docs/pre-genesis/constitution.md: '
                      '9b396c3c0f31d3a3fbccf9433cf81eb820b6e0f0a3a7d099e2899043abfe1f5a\n', texts[0])
        out = go(['docs/pre-genesis/constitution.md', 'docs/no-such-file.md'])
        self.assertEqual((out['result'], out['reason'], len(texts)), ('refused', 'trace', 1))
        self.assertEqual(out['findings'][0], 'trace: docs/no-such-file.md was not read at the base')


if __name__ == '__main__':
    unittest.main()
