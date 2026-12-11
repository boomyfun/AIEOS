"""Property tests of aieos_runtime.claude_starter (task TASK-134, AC1, AC2, AC3, AC5 and AC6), standard library only,
with fixed seeds. For random values, an input out of form by construction never starts a process and the starter raises
StarterError; an input in form starts the process once, returns no value and passes an environment that is a subset of
the contract's lists, with the values of its sources; a stand-in file whose bytes differ from the pinned ones is
refused. For TASK-206, launch_outside takes or refuses random requested_model values before its clock, and a random
value in form is passed on unchanged by launch_outside's capture step, by the command, by capture_and_submit and into the
payload of submit.submit. The process function, the file functions, the environment and the callees of the TASK-206 tests
are stand-ins; no process starts and no file is read or written. Each test names its criteria in its own docstring."""

import datetime
import hashlib
import ntpath
import os
import pathlib
import random
import types
import unittest
from unittest import mock

from aieos_bootstrap import capture_submit
from aieos_bootstrap import cli
from aieos_bootstrap import launcher
from aieos_bootstrap import submit
from aieos_runtime import claude_starter

SEEDS = (1, 2, 3, 5, 8, 13, 21, 34)
ROUNDS = 25
EXE = claude_starter.EXE_PATH
MCP = claude_starter.MCP_FILE
SETTINGS = claude_starter.SETTINGS_FILE
GOOD_BYTES = {EXE: b'exe stand-in', MCP: b'mcp stand-in', SETTINGS: b'settings stand-in'}
HEXD = '0123456789abcdef'
SESSION_CHARS = 'abcxyzABCXYZ0189._-'
BAD_CHARS = ' /\\:*?"<>|\n\t\x00éß'
LAUNCHER_VARS = ('AIEOS_SESSION_ID', 'AIEOS_ROOT', 'AIEOS_BASE')
PROCESS_VARS = ('PATH', 'SYSTEMROOT', 'SYSTEMDRIVE', 'COMSPEC', 'PATHEXT', 'USERPROFILE', 'APPDATA', 'LOCALAPPDATA',
                'TEMP', 'TMP')
# TASK-211 and TASK-213: the fixed switches of the child environment
FIXED = {'CLAUDE_CODE_DISABLE_AUTO_MEMORY': '1', 'CLAUDE_CODE_DISABLE_ADVISOR_TOOL': '1', 'DISABLE_AUTOUPDATER': '1'}
# AC6: the variables that must never reach the runtime; a tuple of names, as in the unit tests (bandit B105)
REFUSED_VARS = ('API_KEY', 'GH_TOKEN', 'PYTHONPATH', 'HOME', 'ANTHROPIC_API_KEY')


class Timeout(Exception):
    pass


class Sub:
    DEVNULL = object()
    TimeoutExpired = Timeout

    def __init__(self):
        self.calls = []

    def run(self, args, **kwargs):
        self.calls.append((list(args), dict(kwargs)))
        return types.SimpleNamespace(returncode=0)


def fake_path(files):
    class FakePath:
        def __init__(self, text):
            self.text = str(text)

        @property
        def suffix(self):
            return ntpath.splitext(self.text)[1]

        @property
        def name(self):
            return ntpath.basename(self.text)

        def is_file(self):
            return self.text in files

        def exists(self):
            return self.text in files

        def is_absolute(self):
            return ntpath.isabs(self.text)

        def read_bytes(self):
            return files[self.text]

        def __str__(self):
            return self.text

        def __fspath__(self):
            return self.text
    return FakePath


def sha(data):
    return hashlib.sha256(data).hexdigest()


def launch(env, environ, files=None):
    """starter(env) with the stand-ins in place: (the process stand-in, the value returned, the exception or None)."""
    files = dict(GOOD_BYTES) if files is None else files
    sub = Sub()
    patches = [mock.patch.object(claude_starter, 'subprocess', sub),
               mock.patch.object(claude_starter, 'Path', fake_path(files)),
               mock.patch.dict(os.environ, environ, clear=True),
               mock.patch.object(claude_starter, 'EXE_SHA256', sha(GOOD_BYTES[EXE])),
               mock.patch.object(claude_starter, 'MCP_SHA256', sha(GOOD_BYTES[MCP])),
               mock.patch.object(claude_starter, 'SETTINGS_SHA256', sha(GOOD_BYTES[SETTINGS]))]
    for p in patches:
        p.start()
    try:
        return sub, claude_starter.starter(env), None
    except claude_starter.StarterError as e:
        return sub, None, e
    finally:
        for p in reversed(patches):
            p.stop()


def good_session(rng):
    return ''.join(rng.choice(SESSION_CHARS) for _ in range(rng.randrange(1, 129)))


def good_root(rng):
    return 'C:\\' + ''.join(rng.choice('abcxyz019_-') for _ in range(rng.randrange(1, 12)))


def good_base(rng):
    return ''.join(rng.choice(HEXD) for _ in range(40))


def good_env(rng):
    return {'AIEOS_SESSION_ID': good_session(rng), 'AIEOS_ROOT': good_root(rng), 'AIEOS_BASE': good_base(rng)}


def good_environ(rng):
    return {name: 'v%d-%s' % (rng.randrange(1000), name) for name in PROCESS_VARS if name == 'PATH' or rng.random() < 0.8}


def bad_value(rng, name):
    """A value out of form by construction for the variable."""
    kind = rng.randrange(4)
    if kind == 0:
        return rng.choice([None, 5, 3.5, b'x', ['a'], ('a',), {'a': 1}, True])
    if name == 'AIEOS_SESSION_ID':
        if kind == 1:
            return ''
        if kind == 2:
            return good_session(rng)[:5] + rng.choice(BAD_CHARS) + 'b'
        return 'a' * rng.randrange(129, 200)
    if name == 'AIEOS_ROOT':
        if kind == 1:
            return ''
        return rng.choice(['rel', 'a\\b', '.', '..\\x', 'x:y']) + rng.choice(['', 'q', '1'])
    if kind == 1:
        return ''.join(rng.choice(HEXD) for _ in range(rng.choice([0, 1, 39, 41, 64])))
    if kind == 2:
        s = list(good_base(rng))
        s[rng.randrange(40)] = rng.choice('ABCDEFGHxyz -')
        return ''.join(s)
    return good_base(rng) + rng.choice(['\n', ' ', 'a'])


class TASK132PropertiesInput(unittest.TestCase):
    def test_a_refused_input_never_starts_a_process(self):
        """TASK-134 AC1: for random env values with one of the three variables missing or out of form by
        construction, the starter raises StarterError, returns no value and starts no process."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                env = good_env(rng)
                name = rng.choice(LAUNCHER_VARS)
                if rng.random() < 0.3:
                    del env[name]
                else:
                    env[name] = bad_value(rng, name)
                sub, value, error = launch(env, good_environ(rng))
                self.assertIsInstance(error, claude_starter.StarterError, (seed, name, env))
                self.assertEqual((value, sub.calls), (None, []), (seed, name, env))

    def test_an_input_in_form_starts_once_and_returns_none(self):
        """TASK-134 AC1 and AC5: for random env values in form, the process starts once, the starter returns None
        and the working directory is the env's AIEOS_ROOT."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                env = good_env(rng)
                sub, value, error = launch(env, good_environ(rng))
                self.assertEqual((value, error, len(sub.calls)), (None, None, 1), (seed, env))
                self.assertEqual(sub.calls[0][1]['cwd'], env['AIEOS_ROOT'])


class TASK132PropertiesEnvironment(unittest.TestCase):
    def test_the_environment_passed_is_a_subset_of_the_lists(self):
        """TASK-134 AC6 and TASK-211 AC3: for random starter environments, with other names added (credentials
        included) and with the names of the fixed switches holding other values, the environment passed is a subset of
        the contract's lists and the fixed switches, holds the values of its sources and always holds each fixed switch
        with its own value."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                env = good_env(rng)
                environ = good_environ(rng)
                extra = {name: 'v' for name in REFUSED_VARS}
                extra['EXTRA_%d' % rng.randrange(100)] = 'x'
                extra.update({name: rng.choice(['0', '', 'false']) for name in FIXED if rng.random() < 0.5})
                sub, _, error = launch(env, dict(environ, **extra))
                self.assertIsNone(error)
                passed = sub.calls[0][1]['env']
                self.assertLessEqual(set(passed), set(LAUNCHER_VARS) | set(PROCESS_VARS) | set(FIXED))
                self.assertEqual({name: passed.get(name) for name in FIXED}, FIXED)
                for name in LAUNCHER_VARS:
                    self.assertEqual(passed[name], env[name])
                for name in PROCESS_VARS:
                    if name in environ:
                        self.assertEqual(passed[name], environ[name])
                    else:
                        self.assertNotIn(name, passed)

    def test_no_path_means_no_process(self):
        """TASK-134 AC6: for random starter environments without PATH, the starter raises StarterError and starts no
        process."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                environ = good_environ(rng)
                del environ['PATH']
                sub, value, error = launch(good_env(rng), environ)
                self.assertIsInstance(error, claude_starter.StarterError, seed)
                self.assertEqual((value, sub.calls), (None, []), seed)


class TASK132PropertiesFiles(unittest.TestCase):
    def test_bytes_that_differ_are_refused(self):
        """TASK-134 AC2 and AC3: for random one-byte changes and random other bytes of the executable, the MCP file
        or the settings file, the starter raises StarterError and starts no process."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                path = rng.choice([EXE, MCP, SETTINGS])
                data = bytearray(GOOD_BYTES[path])
                if rng.random() < 0.5:
                    data[rng.randrange(len(data))] ^= rng.randrange(1, 256)
                    changed = bytes(data)
                else:
                    changed = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 40)))
                if changed == GOOD_BYTES[path]:
                    continue
                files = dict(GOOD_BYTES)
                files[path] = changed
                sub, value, error = launch(good_env(rng), good_environ(rng), files)
                self.assertIsInstance(error, claude_starter.StarterError, (seed, path))
                self.assertEqual((value, sub.calls), (None, []), (seed, path))

    def test_the_argument_list_does_not_depend_on_the_env(self):
        """TASK-134 AC3: for random env values in form, the list passed to the process is the same eighteen elements."""
        first = None
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                sub, _, error = launch(good_env(rng), good_environ(rng))
                self.assertIsNone(error)
                args = sub.calls[0][0]
                self.assertEqual(len(args), 18)
                self.assertEqual(args[3:5], ['--model', claude_starter.MODEL])
                first = args if first is None else first
                self.assertEqual(args, first)


class TASK206PropertiesModel(unittest.TestCase):
    def test_the_launcher_takes_none_or_a_non_empty_str_only(self):
        """TASK-206 AC3: for random values with no capture step, launch_outside refuses with reason "argument" exactly
        when the value is neither None nor an exact non-empty str, before the clock; otherwise it goes on to the clock."""
        class Text(str):
            pass

        def clock():
            raise RuntimeError('stop here')

        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                word = ''.join(rng.choice(SESSION_CHARS) for _ in range(rng.randrange(1, 30)))
                value, good = rng.choice([(None, True), (word, True), ('', False), (Text(word), False),
                                          (rng.randrange(-5, 5), False), ([word], False), (word.encode(), False)])
                out = launcher.launch_outside('C:\\root-206', 'TASK-1', clock, lambda env: None, requested_model=value)
                self.assertEqual((out['result'], out['reason']), ('refused', 'clock' if good else 'argument'),
                                 (seed, value))


NOW = datetime.datetime(2026, 12, 4, 12, 0, 0, tzinfo=datetime.timezone.utc)
LAUNCH_ROOT = 'C:/launch-root-206'
LAUNCH_TASK = 'TASK-206'
HEAD = 'a' * 40
COMMIT = 'b' * 40
TOKEN = {'epoch': 'epoch-1', 'counter': 1}
# an absolute path on every platform (the CI runs Linux); nothing is read or written there
FS_ROOT = str(pathlib.Path(__file__).resolve().parents[2] / 'no-such-state-root')
# characters of a model value in form: ASCII, whitespace, non-ASCII and look-alike letters (no surrogate)
MODEL_CHARS = 'claudesonet-5.:/_ \t\n\u00e9\u00df\u03a9\u4e2d\u0441\uff43\u200b"\\'
MODEL_LIKE = ('claude-sonnet-5-5 ', ' claude-sonnet-5-5', 'CLAUDE-SONNET-5-5', '\u0441laude-sonnet-5-5', ' ', 'm\n')


def model_value(rng):
    """A random value in form (an exact non-empty str), look-alikes and long strings among them."""
    kind = rng.randrange(4)
    if kind == 0:
        return rng.choice(MODEL_LIKE)
    if kind == 1:
        return ''.join(rng.choice(MODEL_CHARS) for _ in range(rng.randrange(200, 4097)))
    return ''.join(rng.choice(MODEL_CHARS) for _ in range(rng.randrange(1, 40)))


def read_answer(out=b''):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def launch_to_the_step(value):
    """launch_outside with every callee a stand-in and the capture step replaced: the keywords the step was called with
    and the result."""
    environment = {'AIEOS_SESSION_ID': 'launch-abc', 'AIEOS_ROOT': LAUNCH_ROOT, 'AIEOS_BASE': HEAD}
    granted = {'result': 'granted', 'reason': None, 'findings': [], 'session_id': 'launch-abc', 'head_commit': HEAD,
               'decision': 'CONTINUE', 'fencing_token': dict(TOKEN), 'environment': environment, 'start': None, 'end': None}
    contract = (({'task': LAUNCH_TASK, 'write_set': {'paths': ['tests/unit/**']}, 'forbidden': ['docs/**']}, 'f' * 64),
                None)
    ended = {'result': 'done', 'reason': None, 'findings': [], 'path': 'fenced', 'record': None, 'removed': None,
             'end': None}
    written = {'result': 'written', 'reason': None, 'findings': [], 'path': None}
    stepped = {'result': 'done', 'reason': None, 'findings': [], 'commit': None, 'paths': []}
    with mock.patch.object(launcher.capture_submit, 'capture_and_submit', return_value=stepped) as step:
        out = launcher.launch_outside(
            LAUNCH_ROOT, LAUNCH_TASK, lambda: NOW, lambda env: None, begin=lambda *a, **k: granted,
            contract_at=lambda *a: contract, finish=lambda *a: ended, finish_outside=lambda *a: ended,
            write_handoff=lambda *a, **k: written, read=lambda *a: read_answer(),
            capture=lambda *a: {'result': 'done', 'commit': COMMIT}, restore=lambda *a: {'result': 'done'},
            requested_model=value)
    return [c.kwargs for c in step.call_args_list], out


class TASK206PropertiesPassThrough(unittest.TestCase):
    def test_the_capture_step_gets_the_value_given(self):
        """TASK-206 AC3: for random values in form, and for None, the capture step of launch_outside is called once, with
        requested_model equal to the value given, and with no such keyword for None."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                value = None if rng.random() < 0.2 else model_value(rng)
                keywords, out = launch_to_the_step(value)
                want = {} if value is None else {'requested_model': value}
                self.assertEqual((out['result'], keywords), ('done', [want]), (seed, value))

    def test_the_command_passes_the_value_only_with_capture_and_restore(self):
        """TASK-206 AC4: for random values and random presence of capture and restore, cli.main calls launch_outside with
        requested_model equal to the value given exactly when capture and restore are both given and the value is not None."""
        def one(*args):
            return None

        def two(*args):
            return None

        launched = {'result': 'done', 'reason': None, 'findings': [], 'session_id': 'launch-abc', 'start': None,
                    'run': 'returned', 'end': None, 'handoff': None}
        sink = types.SimpleNamespace(write=lambda text: None, flush=lambda: None)
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                value = None if rng.random() < 0.2 else model_value(rng)
                capture = one if rng.random() < 0.7 else None
                restore = two if rng.random() < 0.7 else None
                with mock.patch.object(launcher, 'launch_outside', return_value=launched) as stand:
                    cli.main(['launch', LAUNCH_TASK, '--root', LAUNCH_ROOT], sink, {}, lambda: NOW,
                             starter=lambda env: None, capture=capture, restore=restore, requested_model=value)
                want = {}
                if capture is not None and restore is not None:
                    want = {'capture': one, 'restore': two}
                    if value is not None:
                        want['requested_model'] = value
                self.assertEqual([c.kwargs for c in stand.call_args_list], [want], (seed, value, capture, restore))

    def test_the_value_reaches_the_submission_payload_unchanged(self):
        """TASK-206 AC3 and AC4: for random values in form, and for None, capture_and_submit gives its submit callee the
        value given, and submit.submit writes payload requested_model equal to it, with no such key for None."""
        email = 'a' + chr(64) + 'example.invalid'
        config = ('user.name\nA Name\0user.email\n' + email + '\0core.bare\nfalse\0').encode()
        answers = {'config': config, 'rev-parse': HEAD.encode() + b'\n', 'status': b' M tests/unit/mod.py\0'}
        message = 'AIEOS task submission %s\n\nbody\n\nAIEOS-Task: %s\nAIEOS-Fence: e1:3\n' % (LAUNCH_TASK, LAUNCH_TASK)
        commit = ('tree %s\nauthor a <a> 1 +0000\ncommitter a <a> 1 +0000\n\n%s' % ('c' * 40, message)).encode()
        done = types.SimpleNamespace(result='appended', reason=None, seq=1, line=b'x', findings=(), refusal=None)
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                value = None if rng.random() < 0.2 else model_value(rng)
                want = {} if value is None else {'requested_model': value}
                keywords, payloads = [], []

                def submit_fn(*args, **given):
                    keywords.append(given)
                    return {'result': 'submitted', 'reason': None, 'findings': []}

                out = capture_submit.capture_and_submit(
                    LAUNCH_ROOT, LAUNCH_ROOT, LAUNCH_TASK, dict(TOKEN), HEAD, ['tests/unit/**'], ['docs/**'], '.aieos',
                    lambda: NOW, 'made up', lambda repo, argv, timeout: read_answer(answers[argv[0]]),
                    lambda *a: {'result': 'done', 'commit': COMMIT}, lambda *a: {'result': 'done'},
                    submit_fn=submit_fn, requested_model=value)
                self.assertEqual((out['result'], keywords), ('done', [want]), (seed, value))

                def read(repo, argv):
                    return read_answer(b'commit\n' if argv[1] == '-t' else commit)

                def append(root, kind, payload, *args, **given):
                    payloads.append(dict(payload))
                    return done

                submit.submit(FS_ROOT, FS_ROOT, COMMIT, LAUNCH_TASK, 'ev-1', 'made up', NOW, read=read, append=append,
                              release=lambda *a: {'result': 'done', 'findings': []}, held=lambda *a: None, **want)
                self.assertEqual(payloads, [dict({'commit': COMMIT, 'compensating': False}, **want)], (seed, value))


class TASK132PropertiesThisFile(unittest.TestCase):
    def test_every_test_names_its_criteria(self):
        """TASK-134 AC9: every test of this module names "TASK-134 AC" in its own docstring."""
        for cls in (TASK132PropertiesInput, TASK132PropertiesEnvironment, TASK132PropertiesFiles):
            for name in dir(cls):
                if name.startswith('test_'):
                    self.assertIn('TASK-134 AC', getattr(cls, name).__doc__ or '', name)


if __name__ == '__main__':
    unittest.main()
