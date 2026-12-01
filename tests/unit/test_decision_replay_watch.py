"""Unit tests of the command line's watched load of the engine in aieos_bootstrap.decision_replay (task TASK-187, AC1
to AC7; DEF-0138 item 7): the compiled bytes of the engine are hashed before they run. The engine is imported afresh
under patches that restore the interpreter's modules; no file is written and no process starts. Each test names its
criteria in its own docstring."""

import ast
import hashlib
import pathlib
import re
import sys
import unittest
from unittest import mock

import aieos_bootstrap
from aieos_bootstrap import decision_replay

ROOT = pathlib.Path(__file__).resolve().parents[2]
ENGINE = str(ROOT / 'src' / 'aieos_bootstrap' / 'resume_check.py')
NAME = 'aieos_bootstrap.resume_check'
TEXT = pathlib.Path(ENGINE).read_bytes()
SHA = hashlib.sha256(TEXT).hexdigest()
LINE = b'{"event_id":"e","payload":{"record_id":"r"},"seq":1,"task_id":"TASK-100","type":"decision.execution"}\n'


class Fresh:
    """The interpreter without the engine module, restored on exit."""

    def __enter__(self):
        self.patches = [mock.patch.dict(sys.modules), mock.patch.dict(aieos_bootstrap.__dict__)]
        for p in self.patches:
            p.__enter__()
        sys.modules.pop(NAME, None)
        aieos_bootstrap.__dict__.pop('resume_check', None)
        return self

    def __exit__(self, *exc):
        for p in reversed(self.patches):
            p.__exit__(*exc)
        return False


class Report:
    lines = []

    def findings(self):
        return []


def clean_read(repo, args, timeout):
    out = {'config': b'core.bare\nfalse\0', 'status': b''}.get(args[0], b'a' * 40 + b'\n')
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def entry(argv, watch, text=TEXT.decode('utf-8')):
    """main over one event log of two execution lines, with the file reads stubbed."""
    def read_file(repo, commit, path, read=None):
        log = (LINE + LINE.replace(b'"seq":1', b'"seq":2')).decode('ascii')
        return ({'blob': 'b', 'text': text if path == decision_replay.ENGINE_PATH else log}, None)
    lines = []
    with mock.patch.object(decision_replay.base_files, 'list_paths', return_value=(['x/events.jsonl'], None)), \
            mock.patch.object(decision_replay.base_files, 'read_file', side_effect=read_file), \
            mock.patch.object(decision_replay.records, 'check_log', return_value=Report()), \
            mock.patch.object(decision_replay, '_form_findings', return_value=[]), \
            mock.patch.object(decision_replay, 'replay_detail', lambda *a, **k: ([], [])):
        code = decision_replay.main(argv, read=clean_read, out=lines.append, watch=watch)
    return code, lines


class AC1CheckedBytes(unittest.TestCase):

    def test_the_checked_bytes_load_and_the_settings_come_back(self):
        """TASK-187 AC1: with the SHA-256 of the engine file's bytes, the watched load gives a freshly imported engine
        module, and the bytecode prefix and the bytecode writing setting are as before. Both are set to known values
        first, so that an earlier load in the same run cannot stand in for them."""
        with Fresh(), mock.patch.object(sys, 'pycache_prefix', 'prefix-before'), \
                mock.patch.object(sys, 'dont_write_bytecode', False):
            eng, why = decision_replay._load_watched(ENGINE, SHA)
            self.assertIsNone(why)
            self.assertEqual(eng.__name__, NAME)
            self.assertIs(sys.modules[NAME], eng)
            self.assertEqual((sys.pycache_prefix, sys.dont_write_bytecode), ('prefix-before', False))

    def test_cached_bytecode_is_set_aside_during_the_import(self):
        """TASK-187 AC1: while the engine is imported, the bytecode prefix is a path under the engine file itself, where
        nothing can be, and no bytecode is written."""
        seen = []

        def load():
            seen.append((sys.pycache_prefix, sys.dont_write_bytecode))
            return object()
        cache = pathlib.Path(ENGINE) / decision_replay.NO_CACHE
        with Fresh(), mock.patch.object(decision_replay, '_engine_module', side_effect=load):
            decision_replay._load_watched(ENGINE, SHA)
        self.assertEqual(seen, [(str(cache), True)])
        self.assertFalse(cache.exists())


class AC2OtherBytes(unittest.TestCase):

    def test_other_bytes_do_not_run(self):
        """TASK-187 AC2: with another SHA-256 expected, the compile is refused: no engine module, the fixed finding,
        and the module is not left imported."""
        with Fresh():
            eng, why = decision_replay._load_watched(ENGINE, hashlib.sha256(TEXT + b'#\n').hexdigest())
            self.assertIsNone(eng)
            self.assertEqual(why, 'engine: the engine was not loaded: RuntimeError')
            self.assertNotIn(NAME, sys.modules)

    def test_a_disarmed_hook_lets_later_compiles_pass(self):
        """TASK-187 AC2: after a refused load, the same engine file compiles again: the hook is disarmed."""
        with Fresh():
            refused = decision_replay._load_watched(ENGINE, '0' * 64)
        self.assertEqual(refused, (None, 'engine: the engine was not loaded: RuntimeError'))
        with Fresh():
            eng, why = decision_replay._load_watched(ENGINE, SHA)
            self.assertIsNone(why)
            self.assertEqual(eng.__name__, NAME)


class AC3FailClosed(unittest.TestCase):

    def test_an_engine_imported_before_is_refused(self):
        """TASK-187 AC3: with the engine already imported, the watched load refuses it and imports nothing."""
        with Fresh(), \
                mock.patch.object(decision_replay, '_engine_module', side_effect=AssertionError('imported')) as load:
            from aieos_bootstrap import resume_check
            self.assertIs(sys.modules[NAME], resume_check)
            eng, why = decision_replay._load_watched(ENGINE, SHA)
        self.assertEqual((eng, why), (None, 'engine: the engine was imported before its bytes could be checked'))
        load.assert_not_called()

    def test_an_engine_left_on_the_package_is_refused(self):
        """TASK-187 AC3: an engine that is an attribute of the package, though absent from the imported modules, is
        refused too."""
        with Fresh(), mock.patch.object(aieos_bootstrap, 'resume_check', object(), create=True), \
                mock.patch.object(decision_replay, '_engine_module', side_effect=AssertionError('imported')) as load:
            eng, why = decision_replay._load_watched(ENGINE, SHA)
        self.assertEqual((eng, why), (None, 'engine: the engine was imported before its bytes could be checked'))
        load.assert_not_called()

    def test_a_load_without_a_compile_is_refused(self):
        """TASK-187 AC3: a load that compiles no engine file (a stand-in import) gives a finding and no engine."""
        with Fresh(), mock.patch.object(decision_replay, '_engine_module', return_value=object()):
            eng, why = decision_replay._load_watched(ENGINE, SHA)
        self.assertEqual((eng, why),
                         (None, 'engine: the engine was loaded without its bytes being compiled and checked'))

    def test_a_second_compile_is_refused(self):
        """TASK-187 AC3: a load that compiles the engine file twice gives a finding and no engine."""
        real = decision_replay._engine_module

        def twice():
            real()
            sys.modules.pop(NAME)
            aieos_bootstrap.__dict__.pop('resume_check')
            return real()
        with Fresh(), mock.patch.object(decision_replay, '_engine_module', side_effect=twice):
            eng, why = decision_replay._load_watched(ENGINE, SHA)
        self.assertEqual((eng, why),
                         (None, 'engine: the engine was loaded without its bytes being compiled and checked'))

    def test_an_engine_path_that_is_not_a_file_is_refused(self):
        """TASK-187 AC3: when the engine path is not a file, the load is refused before any import."""
        with Fresh(), \
                mock.patch.object(decision_replay, '_engine_module', side_effect=AssertionError('imported')) as load:
            eng, why = decision_replay._load_watched(str(ROOT / 'src'), SHA)
        self.assertEqual((eng, why),
                         (None, 'engine: the engine path is not a file, so cached bytecode cannot be set aside'))
        load.assert_not_called()


class AC4TheEntry(unittest.TestCase):

    def test_the_command_line_loads_the_engine_watched_and_fails_every_record_on_a_finding(self):
        """TASK-187 AC4: main with watch loads the engine through the watched load, once for two records, with the
        engine file and the checked engine's SHA-256, and a finding of it fails each record with that finding."""
        with mock.patch.object(decision_replay, '_load_watched', return_value=(None, 'engine: MARK')) as load:
            code, lines = entry([str(ROOT), SHA], True)
        self.assertEqual(code, 1, lines)
        self.assertEqual(len([l for l in lines if l.startswith('FAIL ') and l.endswith('engine: MARK')]), 2, lines)
        load.assert_called_once()
        self.assertEqual(load.call_args.args[1], SHA)
        self.assertTrue(load.call_args.args[0].endswith('resume_check.py'))

    def test_a_refused_pin_loads_nothing_and_without_watch_nothing_is_watched(self):
        """TASK-187 AC4: an engine whose hash is no pin is not loaded, and main without watch does not use the watched
        load."""
        with mock.patch.object(decision_replay, '_load_watched', side_effect=AssertionError('loaded')) as load, \
                mock.patch.object(decision_replay, '_engine_module', return_value=object()):
            code, lines = entry([str(ROOT), '0' * 64], True)
            self.assertEqual(code, 1, lines)
            code, lines = entry([str(ROOT), SHA], False)
            self.assertEqual(code, 0, lines)
        load.assert_not_called()


class AC5CommandLine(unittest.TestCase):

    def test_the_command_line_passes_watch(self):
        """TASK-187 AC5: the module's __main__ block calls main with watch=True."""
        tree = ast.parse((ROOT / 'src' / 'aieos_bootstrap' / 'decision_replay.py').read_bytes().decode('utf-8'))
        calls = [ast.unparse(s.value) for n in tree.body
                 if isinstance(n, ast.If) and ast.unparse(n.test) == "__name__ == '__main__'"
                 for s in n.body if isinstance(s, ast.Expr)]
        self.assertIn('sys.exit(main(sys.argv[1:], watch=True))', calls)


class AC6Stated(unittest.TestCase):

    def test_the_docstring_states_the_watched_load(self):
        """TASK-187 AC6: the module docstring states the watched load (whitespace collapsed)."""
        doc = ' '.join(decision_replay.__doc__.split())
        for words in ('hashed as the interpreter compiles it', 'they do not run',
                      'cached bytecode is set aside', 'the bytes that run are the bytes that were hashed',
                      'watch covers only the command line', 'only the engine file', 'are not watched'):
            with self.subTest(words=words):
                self.assertIn(words, doc)


class AC7OwnTests(unittest.TestCase):

    def test_decision_replay_watch_tests_name_their_criteria(self):
        """TASK-187 AC7: every test function of this module names "TASK-187 ACn" in its own docstring and no other
        task's AC in qualified form."""
        tree = ast.parse(pathlib.Path(__file__).read_bytes().decode('utf-8'))
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test')]:
            doc = ' '.join((ast.get_docstring(fn) or '').split())
            with self.subTest(test=fn.name):
                self.assertTrue(re.findall(r'TASK-187 AC[0-9]+', doc))
                self.assertEqual(re.findall(r'TASK-(?!187 )[0-9]+ AC[0-9]+', doc), [])


if __name__ == '__main__':
    unittest.main()
