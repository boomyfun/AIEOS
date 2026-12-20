"""Unit tests of the historical-engine path of aieos_bootstrap.decision_replay (task TASK-291; DEF-0210; decision D-10443,
design A): the refusals of the flag (R3), the start gate (R4), the per-record path (R5) and the watched load of a copy
(R4 (vi)). Each test names its criteria in its own docstring. No test writes a file, runs Git or starts a process: the copy
is reached through decision_replay.HISTORICAL by its plain import, and every Git answer is a stand-in. The older engine is the
copy's text (COPY_TEXT); the present engine is ENGINE_TEXT, and only the entry's engine file stands for it, so the tests keep
passing when the present engine changes (A4)."""

import hashlib
import json
import pathlib
import sys
import unittest
from unittest import mock

import aieos_bootstrap
from aieos_bootstrap import decision_replay

ROOT = pathlib.Path(__file__).resolve().parents[2]
PIN = 'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76'
COPY_NAME = 'aieos_bootstrap.engines.e_' + PIN
COPY_FILE = ROOT / 'src' / 'aieos_bootstrap' / 'engines' / ('e_' + PIN + '.py')
# the copy's text, as base_files gives it: CRLF made LF, UTF-8. '' only while the copy does not exist (the base source of the V0
# run of the chain), so that this module still imports there; the tests that use it then fail, as they should.
COPY_TEXT = COPY_FILE.read_bytes().replace(b'\r\n', b'\n').decode('utf-8') if COPY_FILE.is_file() else ''
ENGINE_FILE = ROOT / 'src' / 'aieos_bootstrap' / 'resume_check.py'
ENGINE_TEXT = ENGINE_FILE.read_bytes().replace(b'\r\n', b'\n').decode('utf-8')
ENGINE_SHA = hashlib.sha256(ENGINE_TEXT.encode('utf-8')).hexdigest()
LOG = (ROOT / '.aieos' / 'events.jsonl').read_bytes().replace(b'\r\n', b'\n').split(b'\n')[:13]
LOG13 = b'\n'.join(LOG) + b'\n'
RECORD_PAYLOAD = json.loads(LOG[12].decode('utf-8'))['payload']
CHECKED = 'c' * 40
LINE = b'{"event_id":"e","payload":{"record_id":"r"},"seq":1,"task_id":"TASK-100","type":"decision.execution"}\n'


class Stand:
    """A stand-in copy: its check returns the logged payload, as the real engine does for the real record."""
    INPUT_KEYS = frozenset({'task_id'})

    def check(self, inputs, code_sha256):
        return json.loads(json.dumps(RECORD_PAYLOAD))


class Raises:
    """A copy that must not run."""
    INPUT_KEYS = frozenset({'task_id'})

    def check(self, inputs, code_sha256):
        raise AssertionError('the copy must not run')


class Report:
    lines = []

    def findings(self):
        return []


def clean_read(repo, args, timeout):
    out = {'config': b'core.bare\nfalse\0', 'status': b''}.get(args[0], b'a' * 40 + b'\n')
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def texts(differs=True, head_text=None):
    """The engine text of each commit: the older engine is the copy's text (COPY_TEXT) at the record's commit (head_text when
    given); the checked commit holds COPY_TEXT too, plus a stand-in line when differs."""
    def getter(repo, commit, read):
        if commit == CHECKED:
            return (COPY_TEXT + '# stand-in for the checked tree\n' if differs else COPY_TEXT), None
        return (head_text if head_text is not None else COPY_TEXT), None
    return getter


def builder_ok(repo, head, task_id, cut_log, runtime, read):
    return {'task_id': task_id}, None


def replay(historical=None, getter=None, pins=None, engine=None, checked=CHECKED, read=None):
    return decision_replay.replay_detail('/repo', LOG13, 12, [PIN] if pins is None else pins, checked_commit=checked,
                                         read=read, engine=engine or Stand(), engine_text=getter or texts(),
                                         build_inputs=builder_ok, historical=historical)


def entry(argv, watch):
    """main over one event log of two execution lines, with the file reads stubbed (as in test_decision_replay_watch)."""
    def read_file(repo, commit, path, read=None):
        log = (LINE + LINE.replace(b'"seq":1', b'"seq":2')).decode('ascii')
        return ({'blob': 'b', 'text': ENGINE_TEXT if path == decision_replay.ENGINE_PATH else log}, None)
    lines = []
    with mock.patch.object(decision_replay.base_files, 'list_paths', return_value=(['x/events.jsonl'], None)), \
            mock.patch.object(decision_replay.base_files, 'read_file', side_effect=read_file), \
            mock.patch.object(decision_replay.records, 'check_log', return_value=Report()), \
            mock.patch.object(decision_replay, '_form_findings', return_value=[]), \
            mock.patch.object(decision_replay, 'replay_detail', lambda *a, **k: ([], [])):
        code = decision_replay.main(argv, read=clean_read, out=lines.append, watch=watch)
    return code, lines


class Fresh:
    """The interpreter without the copy and without its package attribute, restored on exit."""

    def __enter__(self):
        self.patches = [mock.patch.dict(sys.modules), mock.patch.dict(aieos_bootstrap.__dict__)]
        pkg = sys.modules.get('aieos_bootstrap.engines')
        if pkg is not None:
            self.patches.append(mock.patch.dict(pkg.__dict__))
        for p in self.patches:
            p.__enter__()
        sys.modules.pop(COPY_NAME, None)
        if pkg is not None:
            pkg.__dict__.pop('e_' + PIN, None)
        return self

    def __exit__(self, *exc):
        for p in reversed(self.patches):
            p.__exit__(*exc)
        return False


class TheFlag(unittest.TestCase):

    def test_a_value_that_is_not_64_lowercase_hex_is_refused(self):
        """TASK-291 R3: --historical-engine followed by a value that is not 64 lowercase hex characters is a FAIL, exit 1."""
        lines = []
        code = decision_replay.main(['/repo', '--historical-engine', 'g' * 64], out=lines.append)
        self.assertEqual((code, lines), (1, ['FAIL: --historical-engine is followed by 64 lowercase hex characters']))

    def test_a_value_that_is_not_in_the_table_is_refused(self):
        """TASK-291 R3: a 64-hex value that is not a key of HISTORICAL is a FAIL, exit 1, before any read."""
        lines = []
        code = decision_replay.main(['/repo', '--historical-engine', '0' * 64], out=lines.append)
        self.assertEqual((code, lines), (1, ['FAIL: --historical-engine %s is not in the historical engine table' % ('0' * 64)]))

    def test_a_value_given_twice_is_refused(self):
        """TASK-291 R3: a value given twice is a FAIL, exit 1."""
        lines = []
        code = decision_replay.main(['/repo', '--historical-engine', PIN, '--historical-engine', PIN], out=lines.append)
        self.assertEqual((code, lines), (1, ['FAIL: --historical-engine is given twice for one value']))

    def test_a_flag_without_its_value_is_refused(self):
        """TASK-291 R3: --historical-engine at the end, without its value, is a FAIL, exit 1."""
        lines = []
        code = decision_replay.main(['/repo', '--historical-engine'], out=lines.append)
        self.assertEqual((code, lines), (1, ['FAIL: --historical-engine is followed by 64 lowercase hex characters']))


class TheFlagForm(unittest.TestCase):

    def test_the_hex_edge_cases_are_refused(self):
        """DEF-0222 (iii): upper case, 63 and 65 characters are not 64 lowercase hex characters."""
        for value in (PIN.upper(), PIN[:63], PIN + '0'):
            with self.subTest(value=value):
                lines = []
                code = decision_replay.main(['/repo', '--historical-engine', value], out=lines.append)
                self.assertEqual((code, lines), (1, ['FAIL: --historical-engine is followed by 64 lowercase hex characters']))


class TheStartGate(unittest.TestCase):

    def test_the_copy_file_must_be_the_repositorys_own_file(self):
        """TASK-291 R4: a copy path computed from the package that is not the repository's own e_<value>.py is a finding."""
        modules, findings = decision_replay._historical_gate('/elsewhere/repo', CHECKED, [PIN], None, False)
        self.assertEqual(modules, {})
        self.assertTrue(any("not the repository's" in f for f in findings), findings)

    def test_a_value_not_in_the_table_is_a_finding(self):
        """TASK-291 R4 (ii): a value that is not a key of HISTORICAL is a finding and gives no module."""
        modules, findings = decision_replay._historical_gate(str(ROOT), CHECKED, ['0' * 64], None, False)
        self.assertEqual(modules, {})
        self.assertTrue(any('not in the historical engine table' in f for f in findings), findings)

    def test_a_copy_whose_text_does_not_hash_to_the_value_is_a_finding(self):
        """TASK-291 R4 (iii): the copy's text at the checked commit must hash to the value; another text is a finding."""
        with mock.patch.object(decision_replay.base_files, 'read_file', return_value=({'text': COPY_TEXT + '#\n'}, None)):
            modules, findings = decision_replay._historical_gate(str(ROOT), CHECKED, [PIN], None, False)
        self.assertEqual(modules, {})
        self.assertTrue(any('does not hash to the value' in f for f in findings), findings)

    def test_a_passing_gate_gives_the_copy_module(self):
        """TASK-291 R4 (i)-(iii), without watch: a copy whose text hashes to the value gives its module, the copy."""
        with Fresh(), mock.patch.object(decision_replay.base_files, 'read_file', return_value=({'text': COPY_TEXT}, None)):
            modules, findings = decision_replay._historical_gate(str(ROOT), CHECKED, [PIN], None, False)
        self.assertEqual(findings, [])
        self.assertEqual(modules[PIN].__name__, COPY_NAME)

    def test_a_copy_missing_at_the_checked_commit_is_a_finding(self):
        """DEF-0222 (iii): a refused read of the copy at the checked commit is a finding and gives no module."""
        with mock.patch.object(decision_replay.base_files, 'read_file', return_value=(None, ['no such file'])):
            modules, findings = decision_replay._historical_gate(str(ROOT), CHECKED, [PIN], None, False)
        self.assertEqual(modules, {})
        self.assertEqual(findings, ['historical engine %s: no such file' % PIN[:12]])

    def test_a_watched_gate_loads_the_copy_through_the_watched_load(self):
        """DEF-0222 (ii): with watch, the copy is loaded by _load_watched_copy, and its finding leaves the copy out."""
        with mock.patch.object(decision_replay.base_files, 'read_file', return_value=({'text': COPY_TEXT}, None)), \
                mock.patch.object(decision_replay, '_load_watched_copy', return_value=(None, 'MARK')) as load:
            modules, findings = decision_replay._historical_gate(str(ROOT), CHECKED, [PIN], None, True)
        self.assertEqual((modules, findings), ({}, ['MARK']))
        self.assertEqual(load.call_args.args[1:3], (PIN, COPY_NAME))

    def test_the_entry_passes_watch_to_the_gate(self):
        """DEF-0222 (ii): the command line's watch reaches the start gate."""
        engine = Stand()
        engine.__file__ = str(ENGINE_FILE)

        def read_file(repo, commit, path, read=None):
            return ({'blob': 'b', 'text': ENGINE_TEXT}, None)
        with mock.patch.object(decision_replay.base_files, 'list_paths', return_value=([], None)), \
                mock.patch.object(decision_replay.base_files, 'read_file', side_effect=read_file), \
                mock.patch.object(decision_replay, '_historical_gate', return_value=({}, [])) as gate:
            decision_replay.main([str(ROOT), ENGINE_SHA, '--historical-engine', PIN], read=clean_read,
                                 out=lambda line: None, engine=engine, watch=True)
        self.assertIs(gate.call_args.args[4], True)

    def test_a_finding_of_the_gate_fails_every_record_of_the_entry(self):
        """TASK-291 R4: a finding of the start gate fails every decision record of the entry (fail closed)."""
        with mock.patch.object(decision_replay, '_historical_gate', return_value=({}, ['historical engine MARK: forced'])):
            code, lines = entry([str(ROOT), ENGINE_SHA, '--historical-engine', PIN], False)
        self.assertEqual(code, 1, lines)
        self.assertEqual(len([l for l in lines if l.startswith('FAIL ') and l.endswith('historical engine MARK: forced')]), 2, lines)


class TheWatch(unittest.TestCase):

    def test_the_copy_is_loaded_watched_and_seen_once(self):
        """TASK-291 R4 (vi): the copy's own load, watched, gives its module, which is then in sys.modules."""
        with Fresh():
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE), PIN, COPY_NAME, decision_replay.HISTORICAL[PIN])
            self.assertIsNone(why)
            self.assertIs(sys.modules[COPY_NAME], mod)
            self.assertEqual(mod.__name__, COPY_NAME)

    def test_other_bytes_of_the_copy_do_not_run(self):
        """TASK-291 R4 (vi): with another expected SHA-256 the copy's compile is refused: no module, the fixed finding, and
        the copy is not left imported."""
        with Fresh():
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE), '0' * 64, COPY_NAME, decision_replay.HISTORICAL[PIN])
            self.assertIsNone(mod)
            self.assertEqual(why, 'historical engine: the copy was not loaded: RuntimeError')
            self.assertNotIn(COPY_NAME, sys.modules)

    def test_a_second_compile_of_the_copy_is_refused(self):
        """TASK-291 R4 (vi), seen == 1: a load that compiles the copy file twice gives a finding and no module."""
        load = decision_replay.HISTORICAL[PIN]

        def twice():
            load()
            sys.modules.pop(COPY_NAME)
            sys.modules['aieos_bootstrap.engines'].__dict__.pop('e_' + PIN)
            return load()
        with Fresh():
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE), PIN, COPY_NAME, twice)
        self.assertIsNone(mod)
        self.assertEqual(why, 'historical engine: the copy was loaded without its bytes being compiled and checked')

    def test_a_copy_path_that_is_not_a_file_is_refused(self):
        """DEF-0222 (iii): a copy path that is not a file is refused before the load."""
        with Fresh():
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE) + '.absent', PIN, COPY_NAME,
                                                          decision_replay.HISTORICAL[PIN])
        self.assertIsNone(mod)
        self.assertEqual(why, 'historical engine: the copy path is not a file, so cached bytecode cannot be set aside')

    def test_an_import_error_of_the_load_is_a_finding(self):
        """DEF-0222 (iii): a load that raises an exception other than RuntimeError is a finding with its type."""
        def load():
            raise ImportError('no copy')
        with Fresh():
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE), PIN, COPY_NAME, load)
        self.assertIsNone(mod)
        self.assertEqual(why, 'historical engine: the copy was not loaded: ImportError')

    def test_a_copy_imported_before_is_refused(self):
        """TASK-291 R4 (vi): a copy already imported is refused before the load, as the engine is."""
        with Fresh():
            decision_replay.HISTORICAL[PIN]()
            mod, why = decision_replay._load_watched_copy(str(COPY_FILE), PIN, COPY_NAME, decision_replay.HISTORICAL[PIN])
        self.assertIsNone(mod)
        self.assertEqual(why, 'historical engine: the copy was imported before its bytes could be checked')


class TheRecordPath(unittest.TestCase):

    def test_the_copy_of_the_value_replays_the_record_when_the_checked_engine_differs(self):
        """TASK-291 R5 (i)-(v): a record whose code_sha256 is the value, with a copy given and the checked tree's engine
        differing, takes the historical path and has no finding; the present engine, which raises, is not run."""
        self.assertEqual(RECORD_PAYLOAD['engine_identity']['code_sha256'], PIN)
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True), engine=Raises())
        self.assertEqual(findings, [])

    def test_the_historical_path_needs_no_accepted_engine(self):
        """DEF-0222 (iii): on the historical path the record's code_sha256 need not be an accepted engine."""
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True), pins=[])
        self.assertEqual(findings, [])

    def test_a_checked_commit_that_is_not_a_commit_id_fails_the_historical_record(self):
        """DEF-0222 (iii): with a copy given and a checked commit that is no commit id, the record fails with that finding."""
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True), checked='main')
        self.assertEqual(findings, ['engine: the checked commit is not a commit id'])

    def test_a_refused_read_at_the_checked_commit_fails_the_historical_record(self):
        """DEF-0222 (iii): a refused read of the engine at the checked commit keeps the record off the historical path."""
        def getter(repo, commit, read):
            return (None, ['refused']) if commit == CHECKED else (COPY_TEXT, None)
        findings, notes = replay(historical={PIN: Stand()}, getter=getter)
        self.assertEqual(findings, ['engine at the checked commit: refused'])

    def test_a_refused_read_at_the_checked_commit_keeps_the_record_off_the_historical_path(self):
        """DEF-0238 (6) (TASK-313): with pins=[] a record on the historical path needs no accepted engine (DEF-0222
        (iii)), so the finding that its code_sha256 is not accepted shows that it took the present path."""
        def getter(repo, commit, read):
            return (None, ['refused']) if commit == CHECKED else (COPY_TEXT, None)
        findings, notes = replay(historical={PIN: Stand()}, getter=getter, pins=[])
        self.assertEqual(findings, ["engine: the record's code_sha256 is not an accepted engine (0 accepted)",
                                    'engine at the checked commit: refused'])

    def test_a_checked_commit_that_is_not_a_commit_id_keeps_the_record_off_the_historical_path(self):
        """DEF-0238 (6) (TASK-313): the same with a checked commit that is no commit id."""
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True), checked='main', pins=[])
        self.assertEqual(findings, ["engine: the record's code_sha256 is not an accepted engine (0 accepted)",
                                    'engine: the checked commit is not a commit id'])

    def test_without_a_checked_commit_the_head_read_gives_it(self):
        """DEF-0222 (iii): with no checked commit, HEAD is read and the engine at that commit decides the path."""
        def read(repo, args, timeout):
            return {'exit': 0, 'out': (CHECKED + '\n').encode('ascii'), 'err': b'', 'error': None}
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True), checked=None, read=read, engine=Raises())
        self.assertEqual(findings, [])

    def test_without_a_copy_the_record_fails_with_the_missing_loader_finding(self):
        """TASK-291 R5: with no copy for the value, a record whose checked engine differs fails with the missing-loader finding."""
        findings, notes = replay(historical=None, getter=texts(True))
        self.assertTrue(any('no historical-engine loader' in f for f in findings), findings)

    def test_a_copy_for_another_value_is_not_used(self):
        """TASK-291 R5 (iv): a copy given for a value other than the record's code_sha256 is not used."""
        findings, notes = replay(historical={'1' * 64: Stand()}, getter=texts(True))
        self.assertTrue(any('no historical-engine loader' in f for f in findings), findings)

    def test_an_engine_at_head_commit_that_does_not_hash_to_the_value_fails(self):
        """TASK-291 R5 (v): the engine text at head_commit must hash to the value; another text fails the record."""
        findings, notes = replay(historical={PIN: Stand()}, getter=texts(True, head_text=COPY_TEXT + '#\n'))
        self.assertTrue(any('engine: the SHA-256 of the engine at head_commit' in f for f in findings), findings)

    def test_the_present_path_is_unchanged_when_the_checked_engine_is_the_records(self):
        """TASK-291 R5: a record whose code_sha256 is the checked tree's engine takes the present path; the copy is not called."""
        findings, notes = replay(historical={PIN: Raises()}, getter=texts(False))
        self.assertEqual(findings, [])


class Whole(Stand):
    """A stand-in copy that holds the six names of DEF-0221 (TASK-309), each of the kind that the gate of DEF-0244 (v)
    needs (TASK-313): three functions, two strs, and Stand's INPUT_KEYS."""
    signature_form = staticmethod(lambda source, name: None)
    matches = staticmethod(lambda pattern, path: False)
    direct_imports = staticmethod(lambda source, roots, paths: None)
    UNPARSABLE = 'unparsable'
    UNANALYSED = 'unanalysed'


class Part(Stand):
    """A stand-in copy that lacks matches and holds the other names of the right kinds (TASK-309, TASK-313)."""
    signature_form = staticmethod(lambda source, name: None)
    direct_imports = staticmethod(lambda source, roots, paths: None)
    UNPARSABLE = 'unparsable'
    UNANALYSED = 'unanalysed'


def replay_default(historical, getter):
    """The replay with the default builder: no build_inputs is given (TASK-309)."""
    return decision_replay.replay_detail('/repo', LOG13, 12, [PIN], checked_commit=CHECKED, read=None, engine=Stand(),
                                         engine_text=getter, historical=historical)


class TheDefaultBuilder(unittest.TestCase):

    def test_a_copy_that_lacks_a_name_the_readers_need_fails_closed(self):
        """DEF-0221 (i) (TASK-309): with no builder given, a historical copy that lacks one of the six names fails
        with one finding that names each missing name in the table's order, and the readers are not called."""
        with mock.patch('aieos_bootstrap.resume_inputs.git_inputs') as git:
            findings, notes = replay_default({PIN: Stand()}, texts(True))
            self.assertEqual(findings, ['engine: the historical copy lacks signature_form, UNPARSABLE, matches, '
                                        'direct_imports, UNANALYSED, which the readers need (DEF-0221)'])
            self.assertEqual(notes, [])
            findings, notes = replay_default({PIN: Part()}, texts(True))
            self.assertEqual(findings, ['engine: the historical copy lacks matches, which the readers need (DEF-0221)'])
        git.assert_not_called()

    def test_a_copy_with_a_name_of_the_wrong_kind_fails_closed(self):
        """DEF-0244 (v) (TASK-313): a copy whose six names exist but one is None (not a function, a str or a
        collection) fails with one finding that names the wrong name, and the readers are not called; a missing
        name and a wrong one are told in the same finding."""
        names = ('signature_form', 'UNPARSABLE', 'matches', 'direct_imports', 'UNANALYSED', 'INPUT_KEYS')
        with mock.patch('aieos_bootstrap.resume_inputs.git_inputs') as git:
            for name in names:
                with self.subTest(name=name):
                    copy = Whole()
                    setattr(copy, name, None)
                    findings, notes = replay_default({PIN: copy}, texts(True))
                    self.assertEqual(findings, ['engine: the historical copy has the wrong kind of %s, which the '
                                                'readers need (DEF-0221)' % name])
                    self.assertEqual(notes, [])
            copy = Part()
            copy.signature_form = None
            findings, notes = replay_default({PIN: copy}, texts(True))
            self.assertEqual(findings, ['engine: the historical copy lacks matches; has the wrong kind of '
                                        'signature_form, which the readers need (DEF-0221)'])
        git.assert_not_called()

    def test_a_copy_with_a_name_of_another_wrong_kind_fails_closed(self):
        """DEF-0244 (v) (TASK-313), review point F2: a name that is not None but of the wrong kind is refused too: a
        str for a function, a function or a number for a str, a str, a number or a dict for the collection (DEF-0250
        (iv), TASK-316: the number kills the check 'not callable', the dict the check 'iterable and not str')."""
        cases = (('signature_form', 'text'), ('matches', 5), ('direct_imports', 'text'), ('UNPARSABLE', len),
                 ('UNANALYSED', len), ('INPUT_KEYS', 'abc'), ('INPUT_KEYS', 5), ('UNPARSABLE', 5), ('UNANALYSED', 5),
                 ('INPUT_KEYS', {'a': 1}))
        with mock.patch('aieos_bootstrap.resume_inputs.git_inputs') as git:
            for name, value in cases:
                with self.subTest(name=name, value=value):
                    copy = Whole()
                    setattr(copy, name, value)
                    findings, notes = replay_default({PIN: copy}, texts(True))
                    self.assertEqual(findings, ['engine: the historical copy has the wrong kind of %s, which the '
                                                'readers need (DEF-0221)' % name])
                    self.assertEqual(notes, [])
        git.assert_not_called()

    def test_the_readers_are_given_the_copy_on_the_historical_path_only(self):
        """DEF-0221 (i) (TASK-309): both readers get the copy as their engine on the historical path, and None on the
        present path."""
        copy = Whole()
        for historical, getter, expected in (({PIN: copy}, texts(True), copy), (None, texts(False), None)):
            with mock.patch('aieos_bootstrap.resume_inputs.git_inputs', return_value=({}, None)) as git, \
                    mock.patch('aieos_bootstrap.resume_log_inputs.log_inputs', return_value=(None, ['stop'])) as logs:
                findings, notes = replay_default(historical, getter)
            self.assertEqual(findings, ['inputs: log_inputs: stop'])
            self.assertIs(git.call_args.kwargs['engine'], expected)
            self.assertIs(logs.call_args.kwargs['engine'], expected)


class TheTable(unittest.TestCase):

    def test_the_table_maps_the_value_to_its_copy_and_the_copy_hashes_to_it(self):
        """TASK-291 R1, R2: HISTORICAL has the one key, and the copy's bytes hash to it (the copy's bytes are not compared with
        resume_check.py: rule 20 checks that at each commit, not this module)."""
        self.assertEqual(set(decision_replay.HISTORICAL), {PIN})
        self.assertEqual(hashlib.sha256(COPY_FILE.read_bytes()).hexdigest(), PIN)

    def test_each_value_of_the_table_loads_its_own_copy(self):
        """DEF-0222 (iv): the function of each key of HISTORICAL imports the module engines/e_<key>."""
        for key, load in decision_replay.HISTORICAL.items():
            with self.subTest(key=key[:12]), Fresh():
                self.assertEqual(load().__name__, 'aieos_bootstrap.engines.e_' + key)

    def test_the_docstring_states_the_historical_path_and_its_limit(self):
        """TASK-291 R7: the module docstring states the historical path, the flag, and that the copies are bound by hash to the flag list."""
        doc = ' '.join(decision_replay.__doc__.split())
        for words in ('historical path', 'bound by hash to the flag list', '--historical-engine'):
            with self.subTest(words=words):
                self.assertIn(words, doc)


if __name__ == '__main__':
    unittest.main()
