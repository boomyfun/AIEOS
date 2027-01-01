"""Unit tests of launcher.launch_outside and the command launch of cli.py (task TASK-094; specification 7 section 3
:34-35, sections 5 and 7). launch_outside's callees (begin, contract_at, finish, finish_outside, write_handoff), its
clock and its starter are stand-ins passed as keyword arguments, or patched through mock.patch.object for the
defaults, each restored after its test; the command's launch_outside is patched the same way. No process starts, no
runtime starts and no file is written; the only files read are the package's own launcher.py, cli.py and
handoff_file.py and this file, and aieos_runtime's claude_starter.py and task_capture.py (the lease test, TASK-225),
with pathlib's read_bytes, for the ast checks; the root is a literal Windows path that
names no folder. Stand-in defaults are sentinels, never a value a case passes (L-0033). Each test names its criteria in
its own docstring."""

import ast
import datetime
import inspect
import pathlib
import unittest
from collections import OrderedDict
from unittest import mock

from aieos_bootstrap import base_inputs, claude_code_channel, cli, gitread, handoff_file, launcher

HERE = pathlib.Path(__file__).resolve()
SRC = HERE.parents[2] / 'src' / 'aieos_bootstrap'
ROOT = 'C:/launch-root-94'
TASK = 'TASK-1'
NOW = datetime.datetime(2026, 10, 25, 12, 0, 0, tzinfo=datetime.timezone.utc)
SESSION = 'launch-abc'
HEAD = 'a' * 40
TOKEN = {'epoch': 'e1', 'counter': 1}
ENV = {'AIEOS_SESSION_ID': SESSION, 'AIEOS_ROOT': ROOT, 'AIEOS_BASE': HEAD}
PATHS = ['src/aieos_bootstrap/mod.py', 'tests/unit/**']
RECORDER = 'aieos cli launch for session ' + SESSION
GOOD = object()


def granted(**over):
    out = {'result': 'granted', 'reason': None, 'findings': ['gone_records: one line'], 'session_id': SESSION,
           'head_commit': HEAD, 'decision': 'CONTINUE', 'fencing_token': dict(TOKEN), 'environment': dict(ENV),
           'start': None, 'end': None}
    out.update(over)
    return out


def contract(paths=GOOD):
    return ({'task': TASK, 'write_set': {'paths': list(PATHS) if paths is GOOD else paths}}, 'f' * 64), None


def ended(result='done', reason=None, findings=('end: a line',)):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'path': 'fenced', 'record': None,
            'removed': None, 'end': None}


def handoff(result='written', reason=None, findings=()):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'path': None}


def read_answer(out=b'', exit=0, err=b'', error=None):
    """One answer of gitread.run in the existing mapping form."""
    return {'exit': exit, 'out': out, 'err': err, 'error': error}


def clean_reads():
    """The two answers of a clean root: an empty configuration list, then an empty status (TASK-127)."""
    return [read_answer(), read_answer()]


class World:
    """The stand-ins of launch_outside: each records its call in order and gives its answer, or raises. The read
    stand-in (TASK-127) records into its own list, reads, and not into calls; seq holds the callees and the reads in one
    order."""

    def __init__(self, begin=GOOD, contract_at=GOOD, finish=GOOD, finish_outside=GOOD, write_handoff=GOOD,
                 starter=None, clocks=GOOD, reads=GOOD):
        self.read_answers = clean_reads() if reads is GOOD else list(reads)
        self.reads = []
        self.seq = []
        self.answers = {'begin': granted() if begin is GOOD else begin,
                        'contract_at': contract() if contract_at is GOOD else contract_at,
                        'finish': ended() if finish is GOOD else finish,
                        'finish_outside': ended() if finish_outside is GOOD else finish_outside,
                        'write_handoff': handoff() if write_handoff is GOOD else write_handoff,
                        'starter': None if starter is None else starter}
        self.clocks = [NOW, NOW + datetime.timedelta(minutes=5)] if clocks is GOOD else list(clocks)
        self.calls = []
        self.begin_kwargs = []
        self.handoff_kwargs = []

    def read(self, *args):
        self.reads.append(args)
        self.seq.append('read')
        value = self.read_answers[min(len(self.reads), len(self.read_answers)) - 1]
        if isinstance(value, BaseException):
            raise value
        return value

    def _give(self, name, args):
        self.calls.append((name, args))
        self.seq.append(name)
        answer = self.answers[name]
        if isinstance(answer, BaseException):
            raise answer
        return answer

    def clock(self):
        self.calls.append(('clock', ()))
        value = self.clocks.pop(0) if len(self.clocks) > 1 else self.clocks[0]
        if isinstance(value, BaseException):
            raise value
        return value

    def begin(self, *args, **kwargs):
        self.begin_kwargs.append(kwargs)
        return self._give('begin', args)

    def contract_at(self, *args):
        return self._give('contract_at', args)

    def finish(self, *args):
        return self._give('finish', args)

    def finish_outside(self, *args):
        return self._give('finish_outside', args)

    def write_handoff(self, *args, **kwargs):
        self.handoff_kwargs.append(kwargs)
        return self._give('write_handoff', args)

    def starter(self, *args):
        return self._give('starter', args)

    def names(self):
        return [name for name, _ in self.calls]

    def args(self, name):
        return [args for n, args in self.calls if n == name]


def launch(world, **over):
    kw = {'begin': world.begin, 'contract_at': world.contract_at, 'finish': world.finish,
          'finish_outside': world.finish_outside, 'write_handoff': world.write_handoff, 'read': world.read}
    kw.update(over)
    return launcher.launch_outside(ROOT, TASK, world.clock, world.starter, **kw)


ORDER = ['clock', 'begin', 'contract_at', 'starter', 'clock', 'finish', 'write_handoff']


class TASK094AC1Composition(unittest.TestCase):
    def test_the_order_and_the_result(self):
        """TASK-094 AC1: a grant gives clock, begin, contract_at, starter, clock, finish and write_handoff once each in
        that order, no finish_outside, and "done" with exactly LAUNCH_KEYS, the callees' dicts and run "returned"."""
        world = World()
        out = launch(world)
        self.assertEqual(world.names(), ORDER)
        self.assertEqual(tuple(out), launcher.LAUNCH_KEYS)
        self.assertEqual((out['result'], out['reason'], out['session_id'], out['run']), ('done', None, SESSION,
                                                                                         'returned'))
        self.assertEqual((out['start'], out['end'], out['handoff']), (granted(), ended(), handoff()))
        self.assertEqual(out['findings'], ['gone_records: one line', 'end: a line', 'root after: clean'])

    def test_the_arguments(self):
        """TASK-094 AC1 (amended by TASK-111), as TASK-117 AC3 and TASK-118 AC1 change it: begin, contract_at,
        finish and write_handoff get the contract's arguments: no tier argument at all (the begin call has eight
        positional arguments; the runtime's tier comes from the declaration at the base; the adapter name is the
        launcher's LAUNCH_ADAPTER, 'claude-code'), the lease of LAUNCH_LEASE, the grant's head, the contract's paths,
        the allowlist [] and commit None, and write_handoff also the grant's token by the keyword fencing_token."""
        world = World()
        launch(world)
        later = NOW + datetime.timedelta(minutes=5)
        self.assertEqual(world.args('begin'), [(ROOT, ROOT, TASK, 'claude-code', 'aieos cli launch',
                                                'aieos cli launch', NOW, NOW + launcher.LAUNCH_LEASE)])
        self.assertEqual(world.begin_kwargs, [{'base': 'main'}])
        self.assertEqual(world.args('contract_at'), [(ROOT, HEAD, TASK)])
        self.assertEqual(world.args('finish'), [(ROOT, TASK, SESSION, TOKEN, later, PATHS, [], RECORDER)])
        self.assertEqual(world.args('write_handoff'), [(ROOT, TASK, SESSION, None)])
        self.assertEqual(world.handoff_kwargs, [{'fencing_token': TOKEN}])
        self.assertEqual(launcher.LAUNCH_LEASE, datetime.timedelta(hours=2, minutes=15))

    def test_the_lease_covers_the_session_and_the_capture(self):
        """TASK-094 AC1 (the lease, as TASK-225 changes it for DEF-0151): after the runtime starter's time bound, the
        capture step's time up to the submission's append, 720 seconds with every call at its time limit, leaves at
        least 600 seconds of the lease. Each limit is read from its source."""
        capture_calls = 9  # task_capture._capture: git dir, HEAD, read-tree, update-index, write-tree, commit-tree,
        # update-ref, HEAD again, diff
        before_reads = 3  # capture_submit._before_capture: config, rev-parse HEAD, status
        submit_reads = 2  # submit._read_commit: cat-file -t and -p, with gitread.run's default time limit

        def run_timeouts(file_name):
            tree = ast.parse((SRC.parent / 'aieos_runtime' / file_name).read_bytes().decode('utf-8'))
            return [k.value.value for n in ast.walk(tree)
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == 'run'
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == 'subprocess'
                    for k in n.keywords if k.arg == 'timeout' and isinstance(k.value, ast.Constant)]

        session = run_timeouts('claude_starter.py')
        capture = run_timeouts('task_capture.py')
        self.assertEqual((len(session), len(capture)), (1, 1), (session, capture))
        reads = (before_reads * launcher.capture_submit._TIMEOUT
                 + submit_reads * inspect.signature(gitread.run).parameters['timeout'].default)
        to_append = capture_calls * capture[0] + reads + launcher.writer.APPEND_LOCK_TIMEOUT
        self.assertEqual(to_append, 720)
        spare = launcher.LAUNCH_LEASE.total_seconds() - session[0] - to_append
        self.assertGreaterEqual(spare, 600)

    def test_a_base_is_passed_to_begin_by_keyword(self):
        """TASK-094 AC1, as TASK-117 AC3 changes it: a non-default base reaches begin as the keyword base with the
        eight positional arguments unchanged; a base out of the strict rule gives "refused" with reason "argument" and
        neither the clock nor begin is called."""
        world = World()
        out = launch(world, base='release/1.2')
        self.assertEqual(out['result'], 'done')
        self.assertEqual(world.begin_kwargs, [{'base': 'release/1.2'}])
        self.assertEqual(len(world.args('begin')[0]), 8)
        for bad in ('', 'a..b', '-x', 'a/', 3, None, 'x' * 101):
            world = World()
            out = launch(world, base=bad)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), bad)
            self.assertTrue(out['findings'][0].startswith('argument: base '), out['findings'])
            self.assertEqual(world.calls, [], bad)

    def test_the_starter_gets_a_copy(self):
        """TASK-094 AC1: the starter is called once with a copy of the grant's environment, equal and not the same
        object."""
        answer = granted()
        world = World(begin=answer)
        launch(world)
        (args,) = world.args('starter')
        self.assertEqual(args, (ENV,))
        self.assertIsNot(args[0], answer['environment'])

    def test_the_callees_default_at_call_time(self):
        """TASK-094 AC1 (amended by TASK-127 AC1): with no callee given, the mock.patch.object stand-ins of
        launcher.start, launcher.end, launcher.end_outside, base_inputs.contract_at, handoff_file.write and
        gitread.run made after import are the ones called (the read stand-in twice, in its own list); the default
        base_inputs.unfiled_handoffs is not reached: writer.read_log raises first, because this root does not exist."""
        world = World()
        with mock.patch.object(launcher, 'start', world.begin), mock.patch.object(launcher, 'end', world.finish), \
                mock.patch.object(launcher, 'end_outside', world.finish_outside), \
                mock.patch.object(base_inputs, 'contract_at', world.contract_at), \
                mock.patch.object(handoff_file, 'write', world.write_handoff), \
                mock.patch.object(gitread, 'run', world.read):
            out = launcher.launch_outside(ROOT, TASK, world.clock, world.starter)
        self.assertEqual((out['result'], world.names(), len(world.reads)), ('done', ORDER, 2))

    def test_none_for_steps_not_reached(self):
        """TASK-094 AC1: a step not reached leaves its key None: a start not granted gives run, end and handoff
        None."""
        out = launch(World(begin=granted(result='not granted', reason='decision')))
        self.assertEqual((out['run'], out['end'], out['handoff'], out['session_id']), (None, None, None, None))


class TASK094AC2Failures(unittest.TestCase):
    def test_wrong_arguments(self):
        """TASK-094 AC2 (amended by TASK-127 AC1): a root not an absolute Windows path, a task_id out of form, a clock or
        a starter not callable, or a callee (the keyword read included) neither None nor callable gives "argument" with
        nothing called."""
        world = World()
        cases = [dict(root='relative/root'), dict(root=3), dict(task_id='task-1'), dict(clock=None),
                 dict(starter='x'), dict(begin=3), dict(write_handoff='w'), dict(read=3)]
        for case in cases:
            args = {'root': ROOT, 'task_id': TASK, 'clock': world.clock, 'starter': world.starter}
            callees = {}
            for k, v in case.items():
                (args if k in args else callees)[k] = v
            out = launcher.launch_outside(args['root'], args['task_id'], args['clock'], args['starter'], **callees)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), case)
        self.assertEqual(world.calls, [])

    def test_a_bad_clock(self):
        """TASK-094 AC2: a raising clock, a naive time or one with microseconds gives "clock" with nothing else
        called."""
        for value in (RuntimeError('c'), NOW.replace(tzinfo=None), NOW.replace(microsecond=5)):
            world = World(clocks=[value])
            out = launch(world)
            self.assertEqual((out['reason'], world.names()), ('clock', ['clock']), value)

    def test_start_not_granted(self):
        """TASK-094 AC2: begin giving "not granted", "refused", a non-dict or a raise gives that outcome with reason
        "start", "start" None for the non-dict and the raise, and no other callee called."""
        cases = [(granted(result='not granted', reason='decision'), 'not granted', True),
                 (granted(result='refused', reason='head'), 'refused', True),
                 (['granted'], 'refused', False), (RuntimeError('b'), 'refused', False)]
        for answer, result, kept in cases:
            world = World(begin=answer)
            out = launch(world)
            self.assertEqual((out['result'], out['reason'], world.names()), (result, 'start', ['clock', 'begin']))
            self.assertEqual(out['start'] is not None, kept)

    def test_a_granted_answer_out_of_form(self):
        """TASK-094 AC2: a granted answer whose session_id, fencing_token, head_commit or environment is out of form
        gives reason "start", no starter, and one finish_outside call when session_id is a str."""
        cases = [granted(fencing_token=None), granted(head_commit='x'), granted(environment={'AIEOS_ROOT': ROOT}),
                 granted(environment=dict(ENV, AIEOS_BASE=3))]
        for answer in cases:
            world = World(begin=answer)
            out = launch(world)
            self.assertEqual((out['reason'], world.names()), ('start', ['clock', 'begin', 'clock', 'finish_outside',
                                                                        'write_handoff']))
            self.assertEqual(world.args('finish_outside')[0][1:2], (SESSION,))
        world = World(begin=granted(session_id=3))
        out = launch(world)
        self.assertEqual((out['reason'], world.names()), ('start', ['clock', 'begin']))

    def test_contract_failures(self):
        """TASK-094 AC2: contract_at findings, a raise, an answer out of form, an empty paths list, or a path outside
        _LAUNCH_PATH or with an empty segment give reason "contract", no starter, no finish and one finish_outside."""
        cases = [(None, ['no file']), RuntimeError('r'), 'x', contract(paths=[]), contract(paths=['a b']),
                 contract(paths=['x//y']), contract(paths=['/x']), contract(paths='src/a.py'), contract(paths=[3]),
                 (contract()[0], ['x'])]
        for answer in cases:
            world = World(contract_at=answer)
            out = launch(world)
            self.assertEqual((out['reason'], world.names()), ('contract', ['clock', 'begin', 'contract_at', 'clock',
                                                                           'finish_outside', 'write_handoff']),
                             answer)
            self.assertEqual(world.args('finish_outside'), [(ROOT, SESSION, NOW + datetime.timedelta(minutes=5),
                                                             RECORDER)])

    def test_a_raising_starter(self):
        """TASK-094 AC2: a starter raising an Exception gives "run" with finish and write_handoff still called."""
        world = World(starter=ValueError('s'))
        out = launch(world)
        self.assertEqual((out['reason'], out['run'], world.names()), ('run', 'raised ValueError', ORDER))
        self.assertIn('run: the starter raised ValueError', out['findings'])

    def test_a_keyboard_interrupt(self):
        """TASK-094 AC2: a starter raising KeyboardInterrupt has finish and write_handoff called, then the
        KeyboardInterrupt re-raised."""
        world = World(starter=KeyboardInterrupt())
        with self.assertRaises(KeyboardInterrupt):
            launch(world)
        self.assertEqual(world.names(), ORDER)

    def test_finish_refused_before_any_release(self):
        """TASK-094 AC2: finish refused with reason "argument" or "record" is followed by one finish_outside call,
        whose answer is in "end"."""
        for reason in ('argument', 'record'):
            outside = ended(findings=('outside: a line',))
            world = World(finish=ended('refused', reason, ('record: not present',)), finish_outside=outside)
            out = launch(world)
            self.assertEqual(world.names(), ORDER[:-1] + ['finish_outside', 'write_handoff'])
            self.assertEqual((out['end'], out['reason']), (outside, 'end'))
            self.assertIn('record: not present', out['findings'])

    def test_finish_held_or_lease_rows(self):
        """TASK-094 AC2: finish refused "held" or "lease_rows" is followed by no finish_outside and no write_handoff,
        with reason "end" and the "handoff: not written" finding."""
        for reason in ('held', 'lease_rows'):
            world = World(finish=ended('refused', reason))
            out = launch(world)
            self.assertEqual(world.names(), ORDER[:-1])
            self.assertEqual((out['reason'], out['handoff']), ('end', None))
            self.assertIn("handoff: not written, the session's end was not done", out['findings'])

    def test_an_end_not_done(self):
        """TASK-094 AC2: a raising finish or a non-dict answer gives "end" None, reason "end" and no write_handoff."""
        for answer in (RuntimeError('f'), ['done']):
            world = World(finish=answer)
            out = launch(world)
            self.assertEqual((out['reason'], out['end'], world.names()), ('end', None, ORDER[:-1]))

    def test_handoff_failures(self):
        """TASK-094 AC2: write_handoff "refused", a raise or a non-dict gives reason "handoff"."""
        for answer, kept in ((handoff('refused', 'claims'), True), (RuntimeError('h'), False), ('written', False)):
            out = launch(World(write_handoff=answer))
            self.assertEqual((out['result'], out['reason'], out['handoff'] is not None), ('refused', 'handoff', kept))

    def test_a_bad_second_clock(self):
        """TASK-094 AC2: a raising second clock read gives a "clock:" finding and the first time for the end; no
        Exception escapes."""
        world = World(clocks=[NOW, RuntimeError('c2'), NOW])
        out = launch(world)
        self.assertEqual(world.args('finish')[0][4], NOW)
        self.assertIn('clock: the clock raised RuntimeError', out['findings'])

    def test_what_launch_outside_names(self):
        """TASK-094 AC2: by ast, launch_outside and the names beginning _launch name no open, exec, eval, compile,
        __import__, subprocess, os, sys or time."""
        tree = ast.parse((SRC / 'launcher.py').read_bytes().decode('utf-8'))
        mine = [n for n in tree.body if isinstance(n, ast.FunctionDef)
                and (n.name == 'launch_outside' or n.name.startswith('_launch'))]
        self.assertGreater(len(mine), 5)
        names = {x.id for n in mine for x in ast.walk(n) if isinstance(x, ast.Name)}
        self.assertEqual(names & {'open', 'exec', 'eval', 'compile', '__import__', 'subprocess', 'os', 'sys',
                                  'time'}, set())


class TASK094AC3Handoff(unittest.TestCase):
    def test_the_handoff_docstring(self):
        """TASK-094 AC3: handoff_file's docstring holds "calls write after the launcher", not "nothing calls write
        but its tests", and no project-state directory name."""
        doc = ' '.join(handoff_file.__doc__.split())
        self.assertIn('calls write after the launcher', doc)
        self.assertNotIn('nothing calls write but its tests', doc)
        self.assertNotIn('.' + 'aieos', doc)


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)

    def flush(self):
        pass


class Clock:
    def __init__(self):
        self.calls = 0

    def __call__(self):
        self.calls += 1
        return NOW


def answer(result='done', reason=None, findings=GOOD, session_id=SESSION, start=GOOD, run='returned', end=GOOD,
           handoff_answer=GOOD):
    return {'result': result, 'reason': reason, 'findings': ['f'] if findings is GOOD else findings,
            'session_id': session_id, 'start': granted() if start is GOOD else start, 'run': run,
            'end': ended() if end is GOOD else end, 'handoff': handoff() if handoff_answer is GOOD else handoff_answer}


class Stand:
    """launcher.launch_outside as a stand-in: gives its answer, or raises, and records each call."""

    def __init__(self, given=GOOD, raises=None):
        self.answer = answer() if given is GOOD else given
        self.raises = raises
        self.calls = []

    def __call__(self, root, task_id, clock, starter):
        self.calls.append((root, task_id, clock, starter))
        if self.raises is not None:
            raise self.raises
        return self.answer


def starter(environment):
    return None


def run(argv, given=GOOD, raises=None, environ=None, with_starter=True):
    sink, clock = Sink(), Clock()
    stand = Stand(given, raises)
    kw = {'starter': starter} if with_starter else {}
    with mock.patch.object(launcher, 'launch_outside', stand):
        rc = cli.main(argv, sink, {} if environ is None else environ, clock, **kw)
    return rc, ''.join(sink.writes), stand, clock


def cmd(*flags):
    return ['launch', TASK, '--root', ROOT] + list(flags)


TEXT = 'session: launch-abc\nrun: returned\nend: done\nhandoff: written\nfinding: f\n'
JSON = '{"findings": ["f"], "session_id": "launch-abc"}\n'


class SubDict(dict):
    pass


class TASK094AC4Command(unittest.TestCase):
    def test_no_starter(self):
        """TASK-094 AC4: with no starter (main's default) "launch TASK-1 --root R" gives exit 1 and the one finding
        NO_STARTER, with neither the clock nor launch_outside called."""
        rc, out, stand, clock = run(cmd(), with_starter=False)
        self.assertEqual((rc, out, stand.calls, clock.calls), (1, 'finding: %s\n' % cli.NO_STARTER, [], 0))

    def test_one_call_with_a_starter(self):
        """TASK-094 AC4: with a starter, one launch_outside call with the root, the task, the clock and the
        starter."""
        for argv in (cmd(), cmd('--json'), ['launch', TASK, '--json', '--root', ROOT]):
            rc, _, stand, clock = run(argv)
            self.assertEqual((rc, stand.calls), (0, [(ROOT, TASK, clock, starter)]), argv)

    def test_usage_errors(self):
        """TASK-094 AC4: "launch", "launch --root R", "launch TASK-1", "launch task-1 --root R", "launch TASK-1 --root
        R extra" and "launch TASK-1 --root R --json --json" give exit 2 and USAGE with nothing called, inside a
        runtime too."""
        bad = (['launch'], ['launch', '--root', ROOT], ['launch', TASK], ['launch', 'task-1', '--root', ROOT],
               cmd('extra'), cmd('--json', '--json'))
        for environ in ({}, {'AIEOS_ROOT': 'x'}):
            for argv in bad:
                rc, out, stand, clock = run(argv, environ=environ)
                self.assertEqual((rc, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), (argv, environ))

    def test_refused_inside_a_runtime(self):
        """TASK-094 AC4: an environ holding any one of the three RUNTIME_VARS, '' included, gives exit 1 and
        LAUNCH_RUNTIME_REFUSAL with nothing called, starter given or not."""
        line = 'finding: %s\n' % cli.LAUNCH_RUNTIME_REFUSAL
        for name in cli.RUNTIME_VARS:
            for value in ('x', ''):
                for with_starter in (True, False):
                    rc, out, stand, clock = run(cmd(), environ={name: value}, with_starter=with_starter)
                    self.assertEqual((rc, out, stand.calls, clock.calls), (1, line, [], 0), (name, value))

    def test_done_lines(self):
        """TASK-094 AC4: "done" gives exit 0 and the four lines, then one "finding:" line per finding."""
        self.assertEqual(run(cmd())[:2], (0, TEXT))

    def test_the_json_line(self):
        """TASK-094 AC4: under --json "done" gives exactly '{"findings": [...], "session_id": "..."}'."""
        self.assertEqual(run(cmd('--json'))[:2], (0, JSON))

    def test_refused_and_not_granted(self):
        """TASK-094 AC4: "not granted" and "refused" give exit 1 and "finding: launch: <result> <reason>" then the
        findings, among them a refused end and a refused handoff."""
        cases = [(answer('not granted', 'start', ['start: not granted decision'], None, start=None, run=None,
                         end=None, handoff_answer=None), 'not granted start'),
                 (answer('refused', 'end', ['end: refused held'], end=ended('refused', 'held'), handoff_answer=None),
                  'refused end'),
                 (answer('refused', 'handoff', ['h'], handoff_answer=handoff('refused', 'claims')), 'refused handoff')]
        for given, head in cases:
            rc, out, _, _ = run(cmd(), given=given)
            lines = ['finding: launch: %s' % head] + ['finding: %s' % f for f in given['findings']]
            self.assertEqual((rc, out), (1, ''.join(line + '\n' for line in lines)))

    def test_answers_out_of_form(self):
        """TASK-094 AC4: each answer out of form gives exit 1 and the out-of-form finding."""
        good = answer()
        bad = [None, 'done', [good], SubDict(good), OrderedDict(good), dict(good, extra=1),
               {k: v for k, v in good.items() if k != 'run'}, dict(good, result='other'), dict(good, reason='r'),
               dict(good, session_id=None), dict(good, start=granted(result='refused')), dict(good, run='raised X'),
               dict(good, end=ended('refused', 'end')), dict(good, handoff=handoff('refused')),
               dict(good, start=['x']), dict(good, end='done'), dict(good, run='other'),
               answer('refused', 'other'), answer('refused', 3), dict(good, findings=[3]), dict(good, findings=('f',)),
               answer('refused', 'end', ['e'], end=ended('refused', 'held'), handoff_answer='written'),
               answer('refused', 'start', ['s'], None, start='granted', run=None, end=None, handoff_answer=None)]
        for given in bad:
            with self.subTest(given=given):
                rc, out, _, _ = run(cmd(), given=given)
                self.assertEqual((rc, out), (1, 'finding: %s\n' % cli.LAUNCH_OUT_OF_FORM))

    def test_a_raising_launch_outside(self):
        """TASK-094 AC4: a raising launch_outside gives "launch: a step raised <type>"."""
        rc, out, _, _ = run(cmd(), raises=MemoryError())
        self.assertEqual((rc, out), (1, 'finding: launch: a step raised MemoryError\n'))

    def test_a_raising_render(self):
        """TASK-094 AC4: a raising _render_launch (patched) gives exit 1 and "cli: a step raised <type>"."""
        with mock.patch.object(cli, '_render_launch', mock.Mock(side_effect=ValueError('render'))):
            rc, out, _, _ = run(cmd())
        self.assertEqual((rc, out), (1, 'finding: cli: a step raised ValueError\n'))


def used_names(node):
    return ({n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
            | {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)})


def function(name, file_name):
    tree = ast.parse((SRC / file_name).read_bytes().decode('utf-8'))
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name][0]


class TASK094AC5Modules(unittest.TestCase):
    def test_the_path_pattern(self):
        """TASK-094 AC5: launcher._LAUNCH_PATH's pattern equals claude_code_channel._PATTERN's."""
        self.assertEqual(launcher._LAUNCH_PATH.pattern, claude_code_channel._PATTERN.pattern)

    def test_the_command_functions(self):
        """TASK-094 AC5: by ast, cli.py's _launch, _render_launch and _launch_in_form name no writer, held_leases or
        handoff_file."""
        for name in ('_launch', '_render_launch', '_launch_in_form'):
            self.assertFalse(used_names(function(name, 'cli.py')) & {'writer', 'held_leases', 'handoff_file'}, name)

    def test_this_test_file(self):
        """TASK-094 AC5: this file imports no tempfile, sqlite3, shutil or subprocess, names no open, roots only the
        literal 'C:/launch-root-94', and has no one-argument .replace() and no .replace(target=...)."""
        tree = ast.parse(HERE.read_bytes().decode('utf-8'))
        imported = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                imported.update(a.name.split('.')[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                imported.add((n.module or '').split('.')[0])
        self.assertEqual(imported & {'tempfile', 'sqlite3', 'shutil', 'subprocess'}, set())
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == 'open'])
        roots = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and len(n.value) > 3 and n.value.startswith('C:/')]
        self.assertEqual(set(roots), {ROOT})
        replaces = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == 'replace' and (len(n.args) == 1 or [k.arg for k in n.keywords] == ['target'])]
        self.assertEqual(replaces, [])


def doc(file_name):
    return ' '.join(ast.get_docstring(ast.parse((SRC / file_name).read_bytes().decode('utf-8'))).split())


class TASK094AC6Docs(unittest.TestCase):
    def test_the_launcher_docstring(self):
        """TASK-094 AC6, as TASK-117 AC3 and TASK-188 AC3 change it: launcher.py's docstring holds the paragraph's
        phrases, the step "declaration" among them; the
        phrase "max_risk None" is re-pinned by name: it is replaced by "declaration" (the begin call no longer starts
        with a tier of None; the runtime's tier comes from the declaration at the base) and the docstring no longer
        says "max_risk None"."""
        text = doc('launcher.py')
        for phrase in ('launch_outside', 'TASK-094', 'no starter', 'the tier the one step "declaration" gave',
                       "reads the caller's clock", 'end_outside'):
            self.assertIn(phrase, text)
        self.assertNotIn('max_risk None', text)

    def test_the_cli_docstring_and_usage(self):
        """TASK-094 AC6, as TASK-096 AC6, TASK-097 AC6 and TASK-098 AC6 widen it: cli.py's docstring holds "aieos
        launch", "TASK-094", "no runtime starter", "COMMANDS, tasks, end, status, init, launch, approve, edit, reject,
        import, run or evaluate" (as TASK-162 AC11 changes it) and "end and init call it after the parse", and not "COMMANDS, tasks, end, status or init",
        "COMMANDS, tasks, end, status, init or launch", "COMMANDS, tasks, end, status, init, launch, approve, edit or
        reject", "COMMANDS, tasks, end, status, init, launch, approve, edit, reject or import" nor "comes with a later
        task"; USAGE names launch."""
        text = doc('cli.py')
        for phrase in ('aieos launch', 'TASK-094', 'no runtime starter',
                       'COMMANDS, tasks, end, status, init, launch, approve, edit, reject, import, run or evaluate',
                       'end and init call it after the parse'):
            self.assertIn(phrase, text)
        for phrase in ('COMMANDS, tasks, end, status or init', 'COMMANDS, tasks, end, status, init or launch',
                       'COMMANDS, tasks, end, status, init, launch, approve, edit or reject',
                       'COMMANDS, tasks, end, status, init, launch, approve, edit, reject or import',
                       'comes with a later task'):
            self.assertNotIn(phrase, text)
        self.assertIn('launch <task> --root <path> [--json]', cli.USAGE)

    def test_every_test_names_its_criteria(self):
        """TASK-094 AC6: every test function of this module names "TASK-094 AC" in its own docstring, more than 20
        in all."""
        tree = ast.parse(HERE.read_bytes().decode('utf-8'))
        tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
        self.assertGreater(len(tests), 20)
        for node in tests:
            self.assertIn('TASK-094 AC', ast.get_docstring(node) or '', node.name)


class TASK111Token(unittest.TestCase):
    def test_the_token_goes_by_keyword(self):
        """TASK-094 AC1 (amended by TASK-111): write_handoff gets the same four positional arguments as before and the
        grant's token as the keyword fencing_token."""
        world = World()
        launch(world)
        self.assertEqual(world.args('write_handoff'), [(ROOT, TASK, SESSION, None)])
        self.assertEqual(world.handoff_kwargs, [{'fencing_token': TOKEN}])

    def test_the_finish_outside_branch_passes_the_token_too(self):
        """TASK-094 AC1 (amended by TASK-111): after a grant whose contract cannot be read, the end is finish_outside
        and write_handoff still gets the grant's token, as it is (a token that is not a mapping included)."""
        world = World(contract_at=RuntimeError('c'))
        out = launch(world)
        self.assertIn('finish_outside', world.names())
        self.assertEqual(world.handoff_kwargs, [{'fencing_token': TOKEN}])
        self.assertEqual(out['reason'], 'contract')
        junk = str(7)
        world = World(begin=granted(fencing_token=junk))
        launch(world)
        self.assertEqual(world.handoff_kwargs, [{'fencing_token': junk}])

    def test_no_handoff_is_asked_for_without_a_grant(self):
        """TASK-094 AC2 (amended by TASK-111): a refusal at the start, a start that is not a mapping, a bad first
        clock and an argument refusal each call no write_handoff."""
        world = World(begin=granted(result='refused', reason='base'))
        launch(world)
        self.assertEqual(world.handoff_kwargs, [])
        world = World(begin='not a mapping')
        launch(world)
        self.assertEqual(world.handoff_kwargs, [])
        world = World(clocks=[RuntimeError('c1')])
        launch(world)
        self.assertEqual(world.handoff_kwargs, [])
        world = World()
        launch(world, base='bad base!')
        self.assertEqual(world.handoff_kwargs, [])

    def test_a_handoffs_findings_join_the_launch_findings(self):
        """TASK-094 AC2 (amended by TASK-111): the findings of a handoff "written" or "none" (str items only) join the
        launch's findings and the launch stays "done"; a refused handoff keeps reason "handoff" and its findings."""
        for result in ('written', 'none'):
            with self.subTest(result=result):
                out = launch(World(write_handoff=handoff(result, findings=('lookup: a finding', 7))))
                self.assertEqual((out['result'], out['reason']), ('done', None))
                self.assertIn('lookup: a finding', out['findings'])
                self.assertNotIn(7, out['findings'])
        out = launch(World(write_handoff=handoff('refused', 'claims', findings=('lookup: a finding',))))
        self.assertEqual((out['result'], out['reason']), ('refused', 'handoff'))
        self.assertIn('handoff: refused claims', out['findings'])
        self.assertIn('lookup: a finding', out['findings'])


STATE_DIR = launcher.writer.STATE_DIR
FOUND_UNDER = 'contract: a write-set path is under the project-state directory'
FOUND_COVER = 'contract: a write-set path may cover the project-state directory'
CONTRACT_ORDER = ['clock', 'begin', 'contract_at', 'clock', 'finish_outside', 'write_handoff']


def base_run_path_ok(path):
    """The behaviour of launcher._run_path_ok at base_commit 0b784006, restated."""
    if not (isinstance(path, str) and launcher._RUN_PATH.fullmatch(path) is not None) or path == '-':
        return False
    if path.startswith(('/', './')) or path.endswith('/'):
        return False
    parts = path.split('/')
    if any(p in ('', '.', '..') or p.endswith(('.', ' ')) for p in parts):
        return False
    return parts[0].lower() != STATE_DIR.lower()


class TASK125StateDir(unittest.TestCase):
    def test_a_path_under_the_state_directory_is_refused(self):
        """TASK-094 AC2 (amended by TASK-125 AC1): a write set with a path whose first segment is the state directory,
        in any letter case, gives reason "contract", the new finding, no starter and the contract-failure calls."""
        for first in (STATE_DIR, STATE_DIR.upper(), STATE_DIR.title(), STATE_DIR[:2] + STATE_DIR[2:].upper()):
            for path in (first + '/tasks/x.yaml', first):
                world = World(contract_at=contract(paths=['src/a.py', path]))
                out = launch(world)
                self.assertEqual((out['result'], out['reason'], world.names()), ('refused', 'contract', CONTRACT_ORDER),
                                 path)
                self.assertIn(FOUND_UNDER, out['findings'], path)
                self.assertNotIn('starter', world.names())
                self.assertEqual(world.args('finish_outside'), [(ROOT, SESSION, NOW + datetime.timedelta(minutes=5),
                                                                 RECORDER)])

    def test_a_first_segment_holding_a_star_is_refused(self):
        """TASK-094 AC2 (amended by TASK-125 AC1): a path whose first segment holds "*" gives the same answer with the
        finding that it may cover the state directory."""
        for paths in (['*/x'], ['**'], ['.a*/tasks/x.yaml'], ['*.md'], ['src/a.py', '*/x']):
            world = World(contract_at=contract(paths=paths))
            out = launch(world)
            self.assertEqual((out['result'], out['reason'], world.names()), ('refused', 'contract', CONTRACT_ORDER),
                             paths)
            self.assertIn(FOUND_COVER, out['findings'], paths)
            self.assertNotIn('starter', world.names())

    def test_other_write_sets_give_what_they_gave(self):
        """TASK-094 AC2 (amended by TASK-125 AC1): write sets with no first segment equal to the state directory and no
        "*" in a first segment give (the same list, None), unchanged."""
        sets = [PATHS, ['docs/x.md'], ['src/aieos_bootstrap/mod.py', 'tests/unit/**'], ['x/' + STATE_DIR + '/y'],
                [STATE_DIR + 'x/y'], [STATE_DIR[:-1] + '/y'], ['src/a*/b.py'], ['tests/**/x.py']]
        for paths in sets:
            self.assertEqual(launcher._launch_write_set(contract(paths=list(paths))), (list(paths), None), paths)

    def test_the_helper_and_the_run_path_parity(self):
        """TASK-094 AC2 (amended by TASK-125 AC2): _under_state_dir is true for the first segment equal to the state
        directory in any letter case and false otherwise, and _run_path_ok answers as at base for a list of inputs."""
        for path in (STATE_DIR, STATE_DIR + '/x', STATE_DIR.upper() + '/x', STATE_DIR.title() + '/a/b'):
            self.assertTrue(launcher._under_state_dir(path), path)
        for path in ('src/a.py', 'a/' + STATE_DIR + '/x', STATE_DIR + 'x/y', STATE_DIR[:-1] + '/y', ''):
            self.assertFalse(launcher._under_state_dir(path), path)
        inputs = ['src/a.py', STATE_DIR, STATE_DIR + '/x', STATE_DIR.upper() + '/x', 'a/' + STATE_DIR + '/x',
                  STATE_DIR + 'x/y', STATE_DIR[:-1] + '/y', '*', 'a/*', '/x', './x', 'x/', 'x//y', 'a/../b', 'a/b.',
                  'a/b ', '-', '', 3, None]
        for path in inputs:
            self.assertEqual(launcher._run_path_ok(path), base_run_path_ok(path), path)


FOUND_PATTERN = 'contract: a write-set path is outside the pattern rule'
FORMS = ('./x', 'a/./b', '../x', 'a/../b', 'src/../' + STATE_DIR + '/x', './' + STATE_DIR + '/x', STATE_DIR + './x',
         'a/b./c', 'x.')


class TASK126SegmentForms(unittest.TestCase):
    def test_the_segment_forms_are_refused(self):
        """TASK-094 AC2 (amended by TASK-126 AC1): a write set with a path that starts with "./", has a segment "." or
        ".." or has a segment that ends with "." gives reason "contract", the pattern-rule finding, no starter and the
        contract-failure calls."""
        for path in FORMS:
            world = World(contract_at=contract(paths=['src/a.py', path]))
            out = launch(world)
            self.assertEqual((out['result'], out['reason'], world.names()), ('refused', 'contract', CONTRACT_ORDER),
                             path)
            self.assertIn(FOUND_PATTERN, out['findings'], path)
            self.assertNotIn('starter', world.names())

    def test_other_write_sets_give_what_they_gave(self):
        """TASK-094 AC2 (amended by TASK-126 AC1): write sets with none of the new forms give what they gave: the same
        list and None for the allowed ones, and the same single finding for the refused ones."""
        for paths in (PATHS, ['docs/x.md'], ['docs/**', 'src/*.py'], [STATE_DIR + 'x/y'], ['x/' + STATE_DIR + '/y'],
                      ['src/a*/b.py'], ['tests/**/x.py'], ['a-b/c_d.e', 'f/g.h/i.j']):
            self.assertEqual(launcher._launch_write_set(contract(paths=list(paths))), (list(paths), None), paths)
        for paths, finding in ((['a b'], FOUND_PATTERN), (['/x'], FOUND_PATTERN), (['x/'], FOUND_PATTERN),
                               (['x//y'], FOUND_PATTERN), (['*/x'], FOUND_COVER), (['**'], FOUND_COVER),
                               ([STATE_DIR + '/x'], FOUND_UNDER), ([STATE_DIR.upper()], FOUND_UNDER)):
            self.assertEqual(launcher._launch_write_set(contract(paths=list(paths))), (None, [finding]), paths)

    def test_the_order_of_the_checks(self):
        """TASK-094 AC2 (amended by TASK-126 AC2): the pattern rule and the segment forms come first, then a first
        segment holding "*", then the first-segment test of the state directory."""
        cases = ((['a b*/x'], FOUND_PATTERN), (['*/../x'], FOUND_PATTERN), (['*./x'], FOUND_PATTERN),
                 (['./' + STATE_DIR + '/x'], FOUND_PATTERN), ([STATE_DIR + '/./x'], FOUND_PATTERN),
                 (['*/x'], FOUND_COVER), ([STATE_DIR.upper() + '/x'], FOUND_UNDER))
        for paths, finding in cases:
            self.assertEqual(launcher._launch_write_set(contract(paths=list(paths))), (None, [finding]), paths)

    def test_the_helper_and_the_run_path_parity(self):
        """TASK-094 AC2 (amended by TASK-126 AC3): _segment_forms_ok is true for a path with no refused form and false
        for each refused form, it is named three times in launcher.py (its definition and its two uses), and
        _run_path_ok answers as at base for a list of inputs that holds the new forms."""
        for path in ('src/a.py', 'a.b/c', 'docs/**', STATE_DIR + 'x/y', 'a/' + STATE_DIR + '/x', 'a-b/c_d.e'):
            self.assertTrue(launcher._segment_forms_ok(path), path)
        for path in ('', '/x', 'x/', 'x//y', '.', '..', 'a/b ') + FORMS:
            self.assertFalse(launcher._segment_forms_ok(path), path)
        text = (SRC / 'launcher.py').read_bytes().decode('utf-8')
        self.assertEqual(text.count('_segment_forms_ok('), 3)
        inputs = ['src/a.py', STATE_DIR, STATE_DIR + '/x', STATE_DIR.upper() + '/x', 'a/' + STATE_DIR + '/x',
                  STATE_DIR + 'x/y', STATE_DIR[:-1] + '/y', '*', 'a/*', '/x', 'x/', 'x//y', 'a/b ', '-', '', 3,
                  None, 'a.b/c', 'docs/**', STATE_DIR.title() + '/x', STATE_DIR[:2] + STATE_DIR[2:].upper() + '/x'] + list(FORMS)
        for path in inputs:
            self.assertEqual(launcher._run_path_ok(path), base_run_path_ok(path), path)

    def test_the_docstring_limit(self):
        """TASK-094 AC6 (amended by TASK-126 AC5): launcher.py's docstring says since which task the segment forms are
        refused and that a "*" after the first segment is still allowed, and no longer says that only the first
        segment is checked."""
        text = doc('launcher.py')
        for phrase in ('Since task TASK-126', 'segment forms', 'after the first segment'):
            self.assertIn(phrase, text)
        self.assertNotIn('only the first segment is checked', text)


READ_FORMS = [list(gitread.CONFIG_LIST), list(gitread.STATUS_HEAD) + [':(exclude)' + STATE_DIR]]


class BadAnswer(dict):
    """An answer of the read whose own method raises."""

    def get(self, *args):
        raise RuntimeError('an own method')


def dirty_reads():
    """The (name, the answers of the reads) pairs that leave the root not clean."""
    return [('an untracked line', [read_answer(), read_answer(b'?? new.txt\0')]),
            ('a tracked edit', [read_answer(), read_answer(b' M src/a.py\0')]),
            ('a filter key', [read_answer(b'filter.x.clean\nf\0')]),
            ('core.worktree', [read_answer(b'core.worktree\nC:/x\0')]),
            ('exit 128', [read_answer(exit=128)]),
            ('an error', [read_answer(exit=None, error='timeout')]),
            ('a non-bytes out', [read_answer(out='text')]),
            ('a non-mapping answer', ['not a mapping']),
            ('a status out of form', [read_answer(), read_answer(b'?? x')]),
            ('a read that raises', [RuntimeError('r')]),
            ('an answer whose own methods raise', [BadAnswer()])]


class TASK127AfterRead(unittest.TestCase):
    def test_the_keyword_and_the_reasons(self):
        """TASK-094 AC1 (amended by TASK-127 AC1, TASK-148 AC5, TASK-206, TASK-329 and TASK-348): launch_outside has the keywords
        read, capture, restore, requested_model, work_order and handoff_gaps, default None, after base; LAUNCH_REASONS keeps its seven
        values, then "root after", "capture" and "work order"; a read neither None nor callable gives "refused" with
        reason "argument", a finding naming read, and no callee and no read called."""
        params = list(inspect.signature(launcher.launch_outside).parameters.values())
        self.assertEqual([p.name for p in params][-7:],
                         ['base', 'read', 'capture', 'restore', 'requested_model', 'work_order', 'handoff_gaps'])
        self.assertEqual([p.default for p in params][-6:], [None, None, None, None, None, None])
        self.assertEqual(launcher.LAUNCH_REASONS, ('argument', 'clock', 'start', 'contract', 'run', 'end', 'handoff',
                                                   'root after', 'capture', 'work order'))
        for bad in (3, 'x', [], {}):
            world = World()
            out = launch(world, read=bad)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), bad)
            self.assertIn('argument: read is neither None nor callable', out['findings'])
            self.assertEqual((world.calls, world.reads), ([], []), bad)

    def test_read_is_not_passed_to_begin(self):
        """TASK-094 AC1 (amended by TASK-127 AC1): begin gets its eight positional arguments and the one keyword base
        and no read; by ast the call of begin in launch_outside has the one keyword base."""
        world = World()
        launch(world)
        self.assertEqual((len(world.args('begin')[0]), world.begin_kwargs), (8, [{'base': 'main'}]))
        calls = [n for n in ast.walk(function('launch_outside', 'launcher.py')) if isinstance(n, ast.Call)
                 and isinstance(n.func, ast.Name) and n.func.id == 'begin']
        self.assertEqual([[k.arg for k in c.keywords] for c in calls], [['base']])

    def test_a_clean_root(self):
        """TASK-094 AC2 (amended by TASK-127 AC2): a clean root gives "done", the finding "root after: clean" after the
        end's findings, the same callee calls as before, and exactly two reads: the configuration form, then the status
        form with the state directory excluded."""
        world = World()
        out = launch(world)
        self.assertEqual((out['result'], out['reason'], world.names()), ('done', None, ORDER))
        self.assertEqual(out['findings'], ['gone_records: one line', 'end: a line', 'root after: clean'])
        self.assertEqual(world.reads, [(ROOT, READ_FORMS[0], launcher.TIMEOUT), (ROOT, READ_FORMS[1],
                                                                                 launcher.TIMEOUT)])

    def test_the_read_is_after_the_end_and_before_the_handoff(self):
        """TASK-094 AC2 (amended by TASK-127 AC2): in one sequence the end comes first (finish, or finish then
        finish_outside), then the configuration read and the status read, then write_handoff."""
        world = World()
        launch(world)
        self.assertEqual(world.seq[world.seq.index('finish'):], ['finish', 'read', 'read', 'write_handoff'])
        world = World(finish=ended('refused', 'argument', ('record: not present',)))
        launch(world)
        self.assertEqual(world.seq[world.seq.index('finish'):], ['finish', 'finish_outside', 'read', 'read',
                                                                 'write_handoff'])

    def test_a_root_that_is_not_clean(self):
        """TASK-094 AC2 (amended by TASK-127 AC3): each of an untracked line, a tracked edit, a configuration key
        filter.x or core.worktree, exit 128, an error, an answer out of form, a read that raises and an answer whose own
        methods raise gives "refused", reason "root after", findings that begin "root after:" (none is the clean one),
        and the end and the handoff made as before and returned."""
        for name, reads in dirty_reads():
            with self.subTest(case=name):
                world = World(reads=reads)
                out = launch(world)
                self.assertEqual((out['result'], out['reason'], world.names()), ('refused', 'root after', ORDER), name)
                self.assertTrue([f for f in out['findings'] if f.startswith('root after:')], name)
                self.assertNotIn('root after: clean', out['findings'], name)
                self.assertIn('end: a line', out['findings'], name)
                self.assertEqual((out['end'], out['handoff']), (ended(), handoff()), name)

    def test_a_configuration_key_is_refused_before_the_status_read(self):
        """TASK-094 AC2 (amended by TASK-127 AC3): a configuration key filter.x or core.worktree gives the finding of the
        key and one read only: the status is not read, although a second answer, a clean status, is given."""
        for key in (b'filter.x.clean\nf\0', b'core.worktree\nC:/x\0'):
            world = World(reads=[read_answer(key), read_answer()])
            out = launch(world)
            self.assertEqual((out['result'], out['reason'], len(world.reads)), ('refused', 'root after', 1), key)
            self.assertIn('root after: root: configuration names filter driver or work tree keys: 1', out['findings'], key)

    def test_an_exception_of_the_read_is_named(self):
        """TASK-094 AC2 (amended by TASK-127 AC3): a read that raises, and an answer whose own methods raise, give a
        "root after:" finding that names the exception type; nothing is raised out of launch_outside."""
        for reads in ([RuntimeError('r')], [BadAnswer()]):
            out = launch(World(reads=reads))
            self.assertTrue([f for f in out['findings'] if f.startswith('root after:') and 'RuntimeError' in f], reads)

    def test_an_earlier_reason_is_kept(self):
        """TASK-094 AC2 (amended by TASK-127 AC3): a starter that raised keeps "run", an end that was not done keeps
        "end", a granted answer out of form keeps "start" and a contract failure keeps "contract"; each still adds the
        root-after finding and makes both reads."""
        dirty = [read_answer(), read_answer(b'?? new.txt\0')]
        cases = [(dict(starter=ValueError('s')), 'run'), (dict(finish=ended('refused', 'held')), 'end'),
                 (dict(begin=granted(fencing_token=None)), 'start'), (dict(contract_at=RuntimeError('c')), 'contract')]
        for over, reason in cases:
            world = World(reads=dirty, **over)
            out = launch(world)
            self.assertEqual((out['result'], out['reason']), ('refused', reason), over)
            self.assertTrue([f for f in out['findings'] if f.startswith('root after:')], over)
            self.assertEqual(len(world.reads), 2, over)

    def test_the_paths_on_which_the_read_is_made(self):
        """TASK-094 AC4 (amended by TASK-127 AC4): the two reads are made on the normal path, on the path in which the
        starter raised, on the unreadable-write-set path and on the path of a granted answer out of form with a str
        session id."""
        for over in (dict(), dict(starter=ValueError('s')), dict(contract_at=RuntimeError('c')),
                     dict(begin=granted(fencing_token=None))):
            world = World(**over)
            launch(world)
            self.assertEqual(len(world.reads), 2, over)

    def test_the_paths_on_which_no_read_is_made(self):
        """TASK-094 AC4 (amended by TASK-127 AC4): no read is made when begin does not grant (not granted, refused, a
        non-dict, a raise), when an argument is refused, when the clock is bad before the start, and when the granted
        answer is out of form with a session id that is not a str."""
        for over in (dict(begin=granted(result='not granted', reason='decision')),
                     dict(begin=granted(result='refused', reason='head')), dict(begin=['granted']),
                     dict(begin=RuntimeError('b')), dict(clocks=[RuntimeError('c')]),
                     dict(clocks=[NOW.replace(tzinfo=None)]), dict(begin=granted(session_id=3))):
            world = World(**over)
            launch(world)
            self.assertEqual(world.reads, [], over)
        world = World()
        launch(world, base='bad base!')
        self.assertEqual((world.calls, world.reads), ([], []))

    def test_the_limits_are_in_the_docstring(self):
        """TASK-094 AC6 (amended by TASK-127 AC7): launch_outside's docstring states the root-after read and its limits
        in plain words, and uses none of the three effect labels (OPS-003; A30)."""
        text = ' '.join(ast.get_docstring(function('launch_outside', 'launcher.py')).split())
        for phrase in ('the root after the session', 'a change made and undone within the session is not seen',
                       'a change after the read is not seen', 'advisory and no event is written',
                       'aieos end after a crash makes no read', 'every limit of the step root applies again',
                       'no handoff is written'):
            self.assertIn(phrase, text)
        for word in ('MEASURED', 'ENFORCED', 'GUARANTEED'):  # OPS-003; A30: the labels are named here only to check that they are absent
            self.assertNotIn(word, text)

    def test_purity_by_ast(self):
        """TASK-094 AC6 (amended by TASK-127 AC6): no string constant of launcher.py holds the state directory's name or
        is exactly valid, accepted or approved, and _launch_finish names _root."""
        tree = ast.parse((SRC / 'launcher.py').read_bytes().decode('utf-8'))
        strs = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        self.assertEqual([s for s in strs if STATE_DIR.lower() in s.lower()], [])
        self.assertEqual(set(strs) & {'valid', 'accepted', 'approved'}, set())
        self.assertIn('_root', used_names(function('_launch_finish', 'launcher.py')))


class TASK128StatementPaths(unittest.TestCase):
    """The statement owner_kept_act false (decision_agent) and the owner-kept paths (TASK-128 Part A; DEF-0116)."""

    NEW_REFUSED = ['AIEOS-concept.md', 'aieos-concept.md', 'AIEOS-CONCEPT.MD',
                   'docs/pre-genesis/decision-matrix.md', 'DOCS/PRE-GENESIS/Decision-Matrix.md',
                   'docs/pre-genesis/constitution.md', 'Docs/Pre-Genesis/CONSTITUTION.md',
                   'CLAUDE.md', 'claude.md', 'Claude.Md',
                   '.claude', '.CLAUDE', '.claude/settings.json', '.Claude/settings.local.json', '.claude/hooks/x.py',
                   'x/.claude/settings.json']
    OLD_REFUSED = ['.github/workflows/x.yml', '.GITHUB/x', 'docs/pre-genesis/measurement-protocol.md',
                   'docs/pre-genesis/measurements', 'docs/pre-genesis/measurements/m1.md']
    OLD_TEXT = ('argument: owner_kept_act false is refused for a write path under .github/, the measurement protocol '
                'or the measurements folder')

    def test_the_new_paths_are_refused(self):
        """TASK-094 AC1 (amended by TASK-128 AC1): the statement false with decision_agent is refused with a finding
        that begins argument: for each of AIEOS-concept.md, the decision matrix, the constitution, CLAUDE.md and
        the .claude folder, compared without regard to case, alone or among other write paths."""
        for path in self.NEW_REFUSED:
            for write in ([path], ['src/aieos_bootstrap/mod.py', path]):
                found = launcher._run_statement_findings('decision_agent', write, 'false')
                self.assertEqual(len(found), 1, (path, write, found))
                self.assertTrue(found[0].startswith('argument:'), (path, found))
                self.assertIn('owner_kept_act false is refused', found[0], (path, found))
                self.assertNotEqual(found[0], self.OLD_TEXT, (path, found))

    def test_the_three_existing_refusals_keep_their_text(self):
        """TASK-094 AC1 (amended by TASK-128 AC1): the refusals for .github/, the measurement protocol and the
        measurements folder give the finding text they gave before, unchanged."""
        for path in self.OLD_REFUSED:
            self.assertEqual(launcher._run_statement_findings('decision_agent', [path], 'false'), [self.OLD_TEXT], path)

    def test_paths_that_only_contain_the_names_are_not_refused(self):
        """TASK-094 AC1 (amended by TASK-128 AC1): a path that merely contains one of the names, or whose name only
        starts like one, is not refused by the new rule."""
        for path in ['docs/notes/claude.md.txt', 'notes/.claude-notes.md', 'src/claude.md', 'docs/aieos-concept.md',
                     'docs/pre-genesis/decision-matrix.md.bak', 'docs/pre-genesis/constitution.md.old',
                     '.claudex', '.claude-notes/a.md', 'claude.mdx', 'aieos-concept.md.txt']:
            self.assertEqual(launcher._run_statement_findings('decision_agent', [path], 'false'), [], path)

    def test_no_statement_and_other_sources_are_unchanged(self):
        """TASK-094 AC1 (amended by TASK-128 AC1): with the statement None the answer is [] for every path, the
        argument rules of the statement itself are unchanged (not the text false; not decision_agent)."""
        for path in self.NEW_REFUSED + self.OLD_REFUSED:
            self.assertEqual(launcher._run_statement_findings('decision_agent', [path], None), [], path)
        self.assertEqual(launcher._run_statement_findings('decision_agent', ['docs/a.md'], 'false'), [])
        self.assertEqual(launcher._run_statement_findings('decision_agent', ['docs/a.md'], 'true'),
                         ['argument: owner_kept_act is not None or the text false'])
        self.assertEqual(launcher._run_statement_findings('human_authority', ['docs/a.md'], 'false'),
                         ['argument: owner_kept_act false is accepted only with source_class decision_agent'])

    def test_the_forms_that_are_not_normalised(self):
        """TASK-094 AC1 (amended by TASK-128 AC2): a write path written with a leading ./, with a backslash or with a
        trailing slash is not normalised by this function: the function gives today's answer for each, which the
        test pins (./CLAUDE.md, CLAUDE.md/ and a backslash path are not refused by it; .claude/ is, by its part
        .claude)."""
        for path in ['./CLAUDE.md', './claude.md', 'CLAUDE.md/', '.claude\\settings.json', '.\\claude.md']:
            self.assertEqual(launcher._run_statement_findings('decision_agent', [path], 'false'), [], path)
        found = launcher._run_statement_findings('decision_agent', ['.claude/'], 'false')
        self.assertEqual(len(found), 1, found)
        self.assertTrue(found[0].startswith('argument:'), found)

    def test_the_docstring_states_the_limit(self):
        """TASK-094 AC6 (amended by TASK-128 AC2): the docstring of _run_statement_findings names the forms that are
        not normalised and that the files of a kept act are told by path."""
        doc = launcher._run_statement_findings.__doc__
        for word in ('./', 'backslash', 'trailing slash', 'by path'):
            self.assertIn(word, doc, word)


FORBIDDEN = ['docs/**', '.github/**']
STEP_NAME = 'step'


def capture_stand_in(*args):
    return {'result': 'done', 'commit': 'b' * 40}


def restore_stand_in(*args):
    return {'result': 'done'}


def contract_forbidden(forbidden=GOOD, key=True):
    """contract_at's answer with the forbidden key (TASK-148 AC4); key False leaves the key out."""
    value = {'task': TASK, 'write_set': {'paths': list(PATHS)}}
    if key:
        value['forbidden'] = list(FORBIDDEN) if forbidden is GOOD else forbidden
    return (value, 'f' * 64), None


def step_answer(result='done', reason=None, findings=('step: a line',)):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'commit': None, 'paths': []}


class StandKw:
    """launcher.launch_outside as a stand-in that also takes keywords: records the positional arguments and the keywords."""

    def __init__(self):
        self.calls = []

    def __call__(self, root, task_id, clock, starter, **kwargs):
        self.calls.append(((root, task_id, clock, starter), kwargs))
        return answer()


class TASK148Cli(unittest.TestCase):
    def main_with(self, **over):
        sink, clock, stand = Sink(), Clock(), StandKw()
        with mock.patch.object(launcher, 'launch_outside', stand):
            rc = cli.main(cmd(), sink, {}, clock, starter=starter, **over)
        return rc, stand, clock

    def test_the_keywords_go_through_only_when_both_are_given(self):
        """TASK-094 AC4, as TASK-148 AC6 and TASK-206 change it: main, _run and _launch have the keywords capture, restore and requested_model (and main and _run stdin), after
        starter, default None (main and _run also stdin after restore, default None, as TASK-162 AC11 adds it); launch_outside is called with them as keywords only when both are not None, and the
        four-argument call stays as it was otherwise (a lone one is not passed on: launch_outside's own argument check
        is for a caller that passes a lone one)."""
        for name, tail in (('main', ['starter', 'capture', 'restore', 'stdin', 'requested_model', 'work_order']),
                           ('_run', ['starter', 'capture', 'restore', 'stdin', 'requested_model', 'work_order']),
                           ('_launch', ['starter', 'capture', 'restore', 'requested_model', 'work_order'])):
            params = list(inspect.signature(getattr(cli, name)).parameters.values())
            self.assertEqual([p.name for p in params][-len(tail):], tail, name)
            self.assertEqual([p.default for p in params][1 - len(tail):], [None] * (len(tail) - 1), name)

        def one(*args):
            return None

        def two(*args):
            return None
        rc, stand, clock = self.main_with()
        self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter), {})]))
        rc, stand, clock = self.main_with(capture=one, restore=two)
        self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter), {'capture': one, 'restore': two})]))
        for over in ({'capture': one}, {'restore': two}):
            rc, stand, clock = self.main_with(**over)
            self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter), {})]), over)

    def test_the_requested_model_goes_through_only_with_capture_and_restore(self):
        """TASK-094 AC4, as TASK-206 AC3 adds: with capture and restore, launch_outside gets requested_model when one is given;
        without them it is not passed."""
        def one(*args):
            return None

        def two(*args):
            return None
        rc, stand, clock = self.main_with(capture=one, restore=two, requested_model='m1')
        self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter),
                                                  {'capture': one, 'restore': two, 'requested_model': 'm1'})]))
        rc, stand, clock = self.main_with(requested_model='m1')
        self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter), {})]))

    def test_aieos_runtime_is_named_only_in_the_entry_block_in_one_statement(self):
        """TASK-094 AC2, as TASK-148 AC6 changes it: by ast cli.py names aieos_runtime only in the entry block, in ONE
        import statement that imports claude_starter and task_capture, and nowhere else."""
        tree = ast.parse((SRC / 'cli.py').read_bytes().decode('utf-8'))
        entry = tree.body[-1]
        self.assertIsInstance(entry, ast.If)
        inside = [n for n in ast.walk(entry) if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertEqual(len(inside), 1)
        self.assertEqual((inside[0].module, [a.name for a in inside[0].names]),
                         ('aieos_runtime', ['claude_starter', 'task_capture']))
        outside = [n for top in tree.body[:-1] for n in ast.walk(top)
                   if (isinstance(n, ast.ImportFrom) and (n.module or '').startswith('aieos_runtime'))
                   or (isinstance(n, ast.Import) and any(a.name.startswith('aieos_runtime') for a in n.names))]
        self.assertEqual(outside, [])
        self.assertEqual([n.id for top in tree.body[:-1] for n in ast.walk(top)
                          if isinstance(n, ast.Name) and n.id in ('claude_starter', 'task_capture')], [])


class StopLaunch(BaseException):
    """A test-defined BaseException that is not an Exception."""


def step_patch(world, answer):
    """capture_submit.capture_and_submit replaced by a stand-in that records its call in the world and answers."""
    def stand_in(*args, **kwargs):
        world.calls.append((STEP_NAME, args))
        world.seq.append(STEP_NAME)
        if isinstance(answer, BaseException):
            raise answer
        return answer
    return mock.patch.object(launcher.capture_submit, 'capture_and_submit', side_effect=stand_in)


STEP_ORDER = ['clock', 'begin', 'contract_at', 'starter', STEP_NAME, 'clock', 'finish', 'write_handoff']


class TASK148LauncherCapture(unittest.TestCase):
    def run_with(self, answer, world=None, **over):
        world = World(contract_at=contract_forbidden()) if world is None else world
        kw = {'capture': capture_stand_in, 'restore': restore_stand_in}
        kw.update(over)
        with step_patch(world, answer) as patched:
            out = launch(world, **kw)
        return world, out, patched

    def test_the_order_and_the_arguments(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6633 M3, D-6737 (i), (v)): with both callables and a returned run the order is clock,
        begin, contract_at, starter, the step, clock, finish and write_handoff; the step gets the root twice, the task,
        the grant's token and head, the write set and the forbidden list of the same contract answer, the
        project-state directory's name, the clock, the recorder, the read and the two callees; contract_at is called
        once; a done answer gives "done" and its findings join the launch's."""
        world, out, patched = self.run_with(step_answer())
        self.assertEqual(world.names(), STEP_ORDER)
        self.assertEqual(world.args(STEP_NAME), [(ROOT, ROOT, TASK, TOKEN, HEAD, PATHS, FORBIDDEN, launcher.writer.STATE_DIR,
                                                  world.clock, RECORDER, world.read, capture_stand_in,
                                                  restore_stand_in)])
        self.assertEqual(len(world.args('contract_at')), 1)
        self.assertEqual((out['result'], out['reason'], out['run']), ('done', None, 'returned'))
        self.assertEqual(out['findings'], ['gone_records: one line', 'capture: done None', 'step: a line', 'end: a line',
                                           'root after: clean'])

    def test_none_and_done_change_nothing(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: the answers "none" and "done" add their findings only; the result stays "done"."""
        for result in ('none', 'done'):
            world, out, _ = self.run_with(step_answer(result))
            self.assertEqual((out['result'], out['reason']), ('done', None), result)
            self.assertIn('capture: %s None' % result, out['findings'])

    def test_both_keywords_none_is_todays_launch(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: with capture and restore None the step is not called and the order is today's ORDER."""
        world = World(contract_at=contract_forbidden())
        with step_patch(world, step_answer()) as patched:
            out = launch(world)
        self.assertEqual(world.names(), ORDER)
        patched.assert_not_called()
        self.assertEqual(out['result'], 'done')

    def test_a_lone_or_bad_callable_is_an_argument_refusal(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: a lone capture, a lone restore, or a non-callable one gives "refused" with reason "argument"
        before the clock and begin are called."""
        for over in ({'capture': capture_stand_in}, {'restore': restore_stand_in},
                     {'capture': 3, 'restore': restore_stand_in}, {'capture': capture_stand_in, 'restore': 'x'}):
            world = World(contract_at=contract_forbidden())
            with step_patch(world, step_answer()) as patched:
                out = launch(world, **over)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), over)
            self.assertEqual(world.calls, [], over)
            patched.assert_not_called()

    def test_the_requested_model_reaches_the_step_only_when_given(self):
        """TASK-094 AC1, as TASK-206 AC2 adds: the step gets requested_model exactly when launch_outside was given one."""
        for over, want in (({}, {}), ({'requested_model': 'm1'}, {'requested_model': 'm1'})):
            _, out, patched = self.run_with(step_answer(), **over)
            self.assertEqual((out['result'], patched.call_args.kwargs), ('done', want), over)

    def test_a_requested_model_out_of_form_is_an_argument_refusal(self):
        """TASK-094 AC1, as TASK-206 AC2 adds: an empty str, a number or a str subclass gives "refused" with reason "argument" before the clock and
        begin are called."""
        class Text(str):
            pass
        for value in ('', 3, Text('m1')):
            world = World(contract_at=contract_forbidden())
            with step_patch(world, step_answer()) as patched:
                out = launch(world, capture=capture_stand_in, restore=restore_stand_in, requested_model=value)
            self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), value)
            self.assertIn('argument: requested_model is neither None nor a non-empty string', out['findings'])
            self.assertEqual(world.calls, [], value)
            patched.assert_not_called()

    def test_the_step_runs_only_after_a_returned_run(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: a starter that raises gives reason "run" and the step is not called; the end is made."""
        world = World(contract_at=contract_forbidden(), starter=RuntimeError('x'))
        world, out, patched = self.run_with(step_answer(), world=world)
        patched.assert_not_called()
        self.assertEqual((out['result'], out['reason']), ('refused', 'run'))
        self.assertIn('finish', world.names())

    def test_a_refused_answer_gives_the_reason_capture(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: a "refused" answer gives the launch result "refused" with reason "capture"; the end and the
        handoff are still made."""
        world, out, _ = self.run_with(step_answer('refused', 'scope'))
        self.assertEqual((out['result'], out['reason']), ('refused', 'capture'))
        self.assertEqual(world.names(), STEP_ORDER)
        self.assertIn('capture: refused scope', out['findings'])

    def test_an_exception_or_a_bad_answer_gives_the_reason_capture(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6633 M3): an Exception of the step, or an answer that is not a mapping with a known result,
        is a finding and the reason "capture"; the end and the handoff are made."""
        for answer in (RuntimeError('x'), 'x', {'result': 'maybe'}, None):
            world, out, _ = self.run_with(answer)
            self.assertEqual((out['result'], out['reason']), ('refused', 'capture'), answer)
            self.assertEqual(world.names(), STEP_ORDER, answer)
        world, out, _ = self.run_with(RuntimeError('x'))
        self.assertIn('capture: a step raised RuntimeError', out['findings'])

    def test_a_base_exception_runs_the_end_and_is_re_raised(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6633 M3): a test-defined BaseException raised by the step is not caught there: finish and
        write_handoff are called and the BaseException is re-raised after them."""
        world = World(contract_at=contract_forbidden())
        with step_patch(world, StopLaunch('stop')):
            with self.assertRaises(StopLaunch):
                launch(world, capture=capture_stand_in, restore=restore_stand_in)
        self.assertEqual(world.names(), STEP_ORDER)

    def test_a_base_exception_of_the_capture_callee_runs_the_end(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it (D-6752 C2 (b)): the BaseException is raised by the capture CALLEE
        inside the REAL capture_and_submit (no stand-in for the step: the world's read gives the configuration, HEAD
        and the status in order); it escapes the step, finish and write_handoff are called, and it is re-raised after
        them."""
        config = ('user.name\nA Name\0user.email\n' + 'a' + chr(64) + 'example.invalid' + '\0').encode()
        reads = [read_answer(config), read_answer(HEAD.encode() + b'\n'),
                 read_answer(b' M src/aieos_bootstrap/mod.py\0'), read_answer(), read_answer()]
        seen = []

        def capture_raises(*args):
            seen.append(args)
            raise StopLaunch('stop')
        world = World(contract_at=contract_forbidden(), reads=reads)
        with self.assertRaises(StopLaunch):
            launch(world, capture=capture_raises, restore=restore_stand_in)
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][1], 'refs/heads/task/' + TASK)
        self.assertEqual(world.names(), ['clock', 'begin', 'contract_at', 'starter', 'clock', 'finish', 'write_handoff'])

    def test_the_forbidden_list_of_the_contract_answer(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6737, D-6739): the forbidden list passed is the contract answer's own; a contract with no
        forbidden key, an empty list or a list holding a non-str gives None to the step (which refuses it with reason
        "scope"); the contract step's own refusals are unchanged: a contract with no usable write set gives the reason
        "contract" and no step."""
        for forbidden, key, expected in (([], True, None), (['a', 3], True, None), ('docs/**', True, None),
                                         (GOOD, False, None), (['x/**'], True, ['x/**'])):
            world = World(contract_at=contract_forbidden(forbidden, key))
            world, out, _ = self.run_with(step_answer(), world=world)
            self.assertEqual(world.args(STEP_NAME)[0][6], expected, (forbidden, key))
        world = World(contract_at=(None, ['no contract']))
        world, out, patched = self.run_with(step_answer(), world=world)
        patched.assert_not_called()
        self.assertEqual((out['result'], out['reason']), ('refused', 'contract'))

    def test_the_root_after_the_step(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6633 M6, D-6617 C4): after a done step a clean root read gives "root after: clean" and
        "done"; a dirty read after it gives reason "root after" and "refused"."""
        world, out, _ = self.run_with(step_answer())
        self.assertIn('root after: clean', out['findings'])
        self.assertEqual(out['result'], 'done')
        world = World(contract_at=contract_forbidden(), reads=[read_answer(), read_answer(b' M a.py\0')])
        world, out, _ = self.run_with(step_answer(), world=world)
        self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))

    def test_the_end_goes_by_the_gone_path(self):
        """TASK-094 AC1, as TASK-148 AC4 changes it: (D-6633 M4): with finish set to launcher.end, its store callees faked so that
        session_leases gives no unexpired row (the submission released the lease), a done step gives an end by the
        "gone" path with the result "done", the handoff is called and the launch result is "done"."""
        done = launcher.writer.StoreResult('done', None, [], [])
        leases = launcher.writer.StoreResult('done', None, [], {'ended': False, 'leases': []})
        seen = []

        def finish(*args):
            return launcher.end(*args, session_leases=lambda *a: leases, stored_reads=lambda *a: done,
                                remove_reads=lambda *a: done,
                                observe_gone=lambda *a: seen.append(a) or {'result': 'written', 'findings': []})
        world = World(contract_at=contract_forbidden())
        with mock.patch.object(launcher.adapter, 'end', return_value={'result': 'done', 'findings': []}):
            world, out, _ = self.run_with(step_answer(), world=world, finish=finish)
        self.assertEqual((out['result'], out['reason']), ('done', None))
        self.assertEqual(out['end']['path'], 'gone')
        self.assertEqual(len(seen), 1)
        self.assertIn('write_handoff', world.names())


def contract_with(paths, forbidden):
    """contract_at's answer with the given write-set paths and forbidden list (TASK-227)."""
    return ({'task': TASK, 'write_set': {'paths': list(paths)}, 'forbidden': list(forbidden)}, 'f' * 64), None


def inside_world(status, contract_at=GOOD):
    """A world whose root after the session answers the clean configuration and then the given status bytes."""
    return World(contract_at=contract_forbidden() if contract_at is GOOD else contract_at,
                 reads=[read_answer(), read_answer(status)])


class TASK227RootAfterInside(unittest.TestCase):
    def test_changes_only_inside_the_write_set_do_not_refuse(self):
        """TASK-227 AC1, TASK-094 AC2 (DEF-0147): a root after the session whose entries are a modification, an
        untracked file and a deletion, each path inside the write set and outside the forbidden list, gives "done" with
        no reason, the finding "root after: only paths of the write set changed: 3" and one finding per path; the end
        and the handoff are made as before and there are exactly two reads."""
        status = (b' M src/aieos_bootstrap/mod.py\0?? tests/unit/new.py\0 D tests/unit/old.py\0')
        world = inside_world(status)
        out = launch(world)
        self.assertEqual((out['result'], out['reason'], world.names()), ('done', None, ORDER))
        self.assertEqual(out['findings'], ['gone_records: one line', 'end: a line',
                                           'root after: only paths of the write set changed: 3',
                                           "root after: 'src/aieos_bootstrap/mod.py'",
                                           "root after: 'tests/unit/new.py'", "root after: 'tests/unit/old.py'"])
        self.assertNotIn('root after: clean', out['findings'])
        self.assertEqual(len(world.reads), 2)
        self.assertEqual((out['end'], out['handoff']), (ended(), handoff()))

    def test_every_other_answer_keeps_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): a path outside the write set, one change among inside ones, a staged
        entry, a forbidden path, an entry of another kind, a path that is not UTF-8 and a status out of form each give
        "refused" with reason "root after" and the findings of the root check (the count line, or the form finding)."""
        wide = contract_with(['docs/**'], ['docs/secret/**'])
        cases = [('outside', b' M other.py\0', GOOD),
                 ('one outside among inside', b' M src/aieos_bootstrap/mod.py\0 M other.py\0', GOOD),
                 ('staged', b'M  src/aieos_bootstrap/mod.py\0', GOOD),
                 ('staged and new', b'A  tests/unit/new.py\0', GOOD),
                 ('another kind', b' T src/aieos_bootstrap/mod.py\0', GOOD),
                 ('both columns', b'MM src/aieos_bootstrap/mod.py\0', GOOD),
                 ('forbidden inside the write set', b' M docs/secret/a.md\0', wide),
                 ('not UTF-8', b' M src/aieos_bootstrap/\xff.py\0', GOOD),
                 ('out of form', b' M src/aieos_bootstrap/mod.py', GOOD),
                 ('not well formed', b' M tests/unit/a b.py\0', GOOD)]
        for name, status, contract_at in cases:
            with self.subTest(case=name):
                world = inside_world(status, contract_at)
                out = launch(world)
                self.assertEqual((out['result'], out['reason'], world.names()), ('refused', 'root after', ORDER), name)
                self.assertTrue([f for f in out['findings'] if f.startswith('root after:')], name)
                self.assertFalse([f for f in out['findings'] if f.startswith('root after: only paths')], name)
                self.assertEqual((out['end'], out['handoff']), (ended(), handoff()), name)
        out = launch(inside_world(b' M other.py\0'))
        self.assertIn('root after: root: 1 entries (changes against HEAD in the index or the working tree, or '
                      'untracked files)', out['findings'])

    def test_no_usable_forbidden_list_keeps_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): a contract with no forbidden key, an empty list or a list that holds
        a non-str gives the refusal for a change inside the write set, as the capture step refuses such a contract."""
        status = b' M src/aieos_bootstrap/mod.py\0'
        for forbidden, key in ((GOOD, False), ([], True), (['a', 3], True), ('docs/**', True)):
            with self.subTest(forbidden=forbidden, key=key):
                out = launch(inside_world(status, contract_forbidden(forbidden, key)))
                self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))
        out = launch(inside_world(status, contract()))
        self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))

    def test_a_configuration_refusal_and_a_failed_read_keep_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): a configuration key, a failed status read and a read that raises give
        the refusal; only the configuration refusal stops before the status read."""
        for reads in ([read_answer(b'filter.x.clean\nf\0'), read_answer(b' M src/aieos_bootstrap/mod.py\0')],
                      [read_answer(), read_answer(exit=128)], [RuntimeError('r')]):
            with self.subTest(reads=len(reads)):
                world = World(contract_at=contract_forbidden(), reads=reads)
                out = launch(world)
                self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))

    def test_the_findings_are_bounded(self):
        """TASK-227 AC1, TASK-094 AC2 (DEF-0147): thirty inside paths give the count 30 and the first twenty paths, in
        the order of the status."""
        status = b''.join(b'?? tests/unit/f%02d.py\0' % i for i in range(30))
        out = launch(inside_world(status))
        self.assertEqual((out['result'], out['reason']), ('done', None))
        mine = [f for f in out['findings'] if f.startswith('root after:')]
        self.assertEqual(mine[0], 'root after: only paths of the write set changed: 30')
        self.assertEqual(mine[1:], ["root after: 'tests/unit/f%02d.py'" % i for i in range(20)])

    def test_the_capture_path_gives_the_same(self):
        """TASK-227 AC1 and AC2, TASK-094 AC1 (DEF-0147): with capture and restore given and a done step, a root after
        that still holds a change inside the write set gives "done" and the finding; one outside gives "refused" with
        reason "root after"."""
        cases = ((b' M src/aieos_bootstrap/mod.py\0', ('done', None)), (b' M a.py\0', ('refused', 'root after')))
        for status, want in cases:
            world = inside_world(status)
            with step_patch(world, step_answer()):
                out = launch(world, capture=capture_stand_in, restore=restore_stand_in)
            self.assertEqual((out['result'], out['reason']), want, status)

    def test_a_pattern_that_is_not_well_formed_keeps_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): a forbidden list that holds a pattern that is not well formed gives
        the refusal for a change inside the write set, as the capture step refuses such a list."""
        for forbidden in (['docs/a b/**'], ['docs/secret/**', 'docs/a b/**'], ['docs/***']):
            with self.subTest(forbidden=forbidden):
                world = inside_world(b' M docs/x.md\0', contract_with(['docs/**'], forbidden))
                out = launch(world)
                self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))
                self.assertFalse([f for f in out['findings'] if f.startswith('root after: only paths')])

    def test_a_long_path_is_cut_at_eighty(self):
        """TASK-227 AC1, TASK-094 AC2 (DEF-0147): an inside path of 85 characters gives "done" and its finding with
        the path cut to its first 80 characters."""
        path = 'tests/unit/' + 'a' * 71 + '.py'
        self.assertEqual(len(path), 85)
        out = launch(inside_world(b'?? ' + path.encode('ascii') + b'\0'))
        self.assertEqual((out['result'], out['reason']), ('done', None))
        mine = [f for f in out['findings'] if f.startswith('root after:')]
        self.assertEqual(mine, ['root after: only paths of the write set changed: 1', 'root after: %r' % path[:80]])

    def test_a_contract_that_cannot_be_read_keeps_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): a contract that cannot be read gives reason "contract" and, for
        a change at a path of the usual write set, the findings of the root check and no "only paths" finding."""
        status = b' M src/aieos_bootstrap/mod.py\0'
        world = World(contract_at=RuntimeError('c'), reads=[read_answer(), read_answer(status)])
        out = launch(world)
        self.assertEqual((out['result'], out['reason']), ('refused', 'contract'))
        self.assertEqual(len(world.reads), 2)
        self.assertIn('root after: root: 1 entries (changes against HEAD in the index or the working tree, or '
                      'untracked files)', out['findings'])
        self.assertFalse([f for f in out['findings'] if f.startswith('root after: only paths')])

    def test_a_failure_of_the_pattern_test_keeps_the_refusal(self):
        """TASK-227 AC2, TASK-094 AC2 (DEF-0147): if the pattern test raises, launch_outside raises nothing and a
        change inside the write set gives the refusal, as for any failure of the check."""
        world = inside_world(b' M src/aieos_bootstrap/mod.py\0')
        with mock.patch.object(launcher.capture_submit.conformance, 'pattern_ok', side_effect=AttributeError('x')):
            out = launch(world)
        self.assertEqual((out['result'], out['reason']), ('refused', 'root after'))
        self.assertFalse([f for f in out['findings'] if f.startswith('root after: only paths')])

    def test_root_gives_its_answer_with_or_without_keep(self):
        """TASK-227 AC3, TASK-094 AC2 (DEF-0147): _root gives the same pair with and without the keep list; the keep
        list gets the status bytes once when the status was read in form (also out of form) and nothing when it was
        not read or the read gave no answer."""
        def reader(answers):
            given = iter(answers)
            return lambda *args: next(given)
        cases = [([read_answer(), read_answer(b' M a.py\0')], [b' M a.py\0']),
                 ([read_answer(), read_answer(b' M a')], [b' M a']),
                 ([read_answer(), read_answer()], [b'']),
                 ([read_answer(b'filter.x.clean\nf\0')], []),
                 ([read_answer(), read_answer(exit=128)], [])]
        for answers, kept in cases:
            with self.subTest(kept=kept):
                bare = launcher._root(reader(answers), ROOT)
                keep = []
                self.assertEqual(launcher._root(reader(answers), ROOT, keep), bare)
                self.assertEqual(keep, kept)

    def test_the_docstring_states_the_rule(self):
        """TASK-227 AC4, TASK-094 AC6 (DEF-0147): launch_outside's docstring states the inside-the-write-set finding
        and that a staged entry, an outside path, a forbidden path and a contract with no forbidden list keep the
        refusal; the two keywords None sentence no longer says DEF-0147 stays true."""
        text = ' '.join(ast.get_docstring(function('launch_outside', 'launcher.py')).split())
        for phrase in ('root after: only paths of the write set changed', 'a staged or other entry',
                       'a path outside the write set', 'a forbidden path', 'no usable forbidden list keep the refusal'):
            self.assertIn(phrase, text)
        self.assertNotIn('DEF-0147 stays true', text)


def work_order_stand_in(world, given=('x' * 10, False), spoil=False):
    """A work_order stand-in that records its call in the world and gives ``given``, or raises it."""
    def work_order(environment, now):
        world.calls.append(('work_order', (dict(environment), now)))
        world.seq.append('work_order')
        if spoil:
            environment.clear()
        if isinstance(given, BaseException):
            raise given
        return given
    return work_order


class TASK329WorkOrder(unittest.TestCase):
    def refused(self, given, finding):
        world = World()
        out = launch(world, work_order=work_order_stand_in(world, given))
        self.assertEqual((out['result'], out['reason'], out['run']), ('refused', 'work order', None))
        self.assertEqual(world.names(), ['clock', 'begin', 'contract_at', 'work_order', 'clock', 'finish',
                                         'write_handoff'])
        self.assertIn(finding, out['findings'])
        return out

    def test_a_pass_runs_the_starter(self):
        """TASK-094 AC1, as TASK-329 AC4 adds: work_order is called once, after contract_at and before the starter, with
        a copy of the granted environment and the launch's time; a text at the bound gives "done" and one finding with
        the number of bytes (TASK-398 AC5)."""
        world = World()
        out = launch(world, work_order=work_order_stand_in(world, ('x' * 49000, False), spoil=True))
        self.assertEqual(world.names(), ['clock', 'begin', 'contract_at', 'work_order', 'starter', 'clock', 'finish',
                                         'write_handoff'])
        self.assertEqual(world.args('work_order'), [(ENV, NOW)])
        self.assertEqual(world.args('starter'), [(ENV,)])
        self.assertEqual((out['result'], out['reason']), ('done', None))
        self.assertIn('work order: 49000 bytes', out['findings'])

    def test_a_long_text_is_refused(self):
        """TASK-094 AC1, as TASK-329 AC4 adds: one byte over the bound gives "refused" with reason "work order",
        no starter, the end and the handoff made, and no finding holds the text. TASK-398 AC5: the bytes of UTF-8 are
        counted and not the characters, also where a text holds half a pair."""
        out = self.refused(('x' * 49001, False), 'work order: 49001 bytes, over the bound')
        self.refused((chr(0x1EBF) * 16334, False), 'work order: 49002 bytes, over the bound')
        self.refused(('x' * 48999 + chr(0xD800), False), 'work order: 49002 bytes, over the bound')
        self.assertFalse([f for f in out['findings'] if 'xxxx' in f])

    def test_an_error_a_wrong_answer_and_a_raise_are_refused(self):
        """TASK-094 AC1, as TASK-329 AC4 adds: an error answer shows its text cut to 300 characters; an answer out of
        form and a raise are refused."""
        self.refused(('e' * 400, True), 'work order: an error: ' + 'e' * 300)
        for given in (None, ('x',), ('x', 1), (b'x', False), ['x', False], ('x', False, 3)):
            self.refused(given, 'work order: an answer out of form')
        self.refused(RuntimeError('r'), 'work order: a step raised RuntimeError')

    def test_a_base_exception_ends_the_session(self):
        """TASK-094 AC1, as TASK-329 AC4 adds: a BaseException from work_order is raised again after the end and the
        handoff, and the starter is not called."""
        world = World()
        with self.assertRaises(StopLaunch):
            launch(world, work_order=work_order_stand_in(world, StopLaunch()))
        self.assertEqual(world.names(), ['clock', 'begin', 'contract_at', 'work_order', 'clock', 'finish',
                                         'write_handoff'])

    def test_the_capture_step_is_not_made_after_a_refusal(self):
        """TASK-094 AC1, as TASK-329 AC4 adds: with capture and restore, a refused Work Order makes no capture step."""
        world = World(contract_at=contract_forbidden())
        with mock.patch.object(launcher.capture_submit, 'capture_and_submit') as step:
            out = launch(world, work_order=work_order_stand_in(world, ('x' * 49001, False)),
                         capture=capture_stand_in, restore=restore_stand_in)
        self.assertEqual((out['reason'], step.call_args_list), ('work order', []))

    def test_the_argument_and_a_refused_contract(self):
        """TASK-094 AC2, as TASK-329 AC4 adds: a work_order neither None nor callable is refused before the clock; with
        a contract that is refused it is not called."""
        for bad in (3, 'x', [], {}):
            world = World()
            out = launch(world, work_order=bad)
            self.assertEqual((out['reason'], world.calls), ('argument', []), bad)
            self.assertIn('argument: work_order is neither None nor callable', out['findings'])
        world = World(contract_at=(None, ['no contract']))
        out = launch(world, work_order=work_order_stand_in(world))
        self.assertEqual((out['reason'], world.args('work_order')), ('contract', []))

    def test_the_bound(self):
        """TASK-094 AC1, as TASK-329 AC6 adds: the bound is 49000 bytes."""
        self.assertEqual(launcher.LAUNCH_WORK_ORDER_MAX, 49000)

    def test_the_command_hands_it_on(self):
        """TASK-094 AC4, as TASK-329 AC5 adds: launch_outside gets work_order whenever main is given one, with or
        without capture and restore."""
        def one(*args):
            return None

        def two(*args):
            return None

        def three(*args):
            return None
        for over, want in (({'work_order': three}, {'work_order': three}),
                           ({'capture': one, 'work_order': three}, {'work_order': three}),
                           ({'capture': one, 'restore': two, 'requested_model': 'm1', 'work_order': three},
                            {'capture': one, 'restore': two, 'requested_model': 'm1', 'work_order': three})):
            sink, clock, stand = Sink(), Clock(), StandKw()
            with mock.patch.object(launcher, 'launch_outside', stand):
                rc = cli.main(cmd(), sink, {}, clock, starter=starter, **over)
            self.assertEqual((rc, stand.calls), (0, [((ROOT, TASK, clock, starter), want)]))


class TASK348HandoffGaps(unittest.TestCase):
    def test_the_gaps_are_findings_and_change_nothing_else(self):
        """TASK-094 AC1 (TASK-348 AC5): after a grant the callee gets the root, the grant's head, the task and the log's bytes; its
        texts are findings; the result and the reason are as without it; a raising callee gives one finding."""
        base = launch(World())
        seen = []
        world = World()
        with mock.patch.object(launcher.writer, 'read_log', lambda root: b'log'):
            out = launch(world, handoff_gaps=lambda *a: seen.append(a) or ['handoff: x'])
            raised = launch(World(), handoff_gaps=lambda *a: 1 / 0)
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0], (ROOT, HEAD, TASK, b'log'))
        self.assertIn('handoff: x', out['findings'])
        self.assertEqual((out['result'], out['reason']), (base['result'], base['reason']))
        self.assertIn('handoff: the check of the handoffs raised ZeroDivisionError', raised['findings'])
        self.assertEqual((raised['result'], raised['reason']), (base['result'], base['reason']))

    def test_with_no_callee_given_the_base_check_is_called(self):
        """TASK-094 AC1 (TASK-348 AC5): with contract_at and handoff_gaps None, as the entry line leaves them,
        base_inputs.contract_at and base_inputs.unfiled_handoffs are looked up at the call and both are called."""
        world = World()
        seen = []
        kw = {'begin': world.begin, 'finish': world.finish, 'finish_outside': world.finish_outside,
              'write_handoff': world.write_handoff, 'read': world.read}
        with mock.patch.object(launcher.base_inputs, 'contract_at', world.contract_at), \
                mock.patch.object(launcher.base_inputs, 'unfiled_handoffs', lambda *a: seen.append(a) or ['handoff: y']), \
                mock.patch.object(launcher.writer, 'read_log', lambda root: b'log'):
            out = launcher.launch_outside(ROOT, TASK, world.clock, world.starter, **kw)
        self.assertEqual((len(seen), len(world.args('contract_at'))), (1, 1))
        self.assertIn('handoff: y', out['findings'])


if __name__ == '__main__':
    unittest.main()
