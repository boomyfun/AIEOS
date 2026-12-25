"""Unit tests of the replay of a decision.acceptance record of an older governor (task TASK-345; DEF-0137):
--historical-governor, its start gate and the two paths of _replay_acceptance. Every Git answer is a stand-in; no test runs
Git, starts a process or writes a file. The World of test_decision_replay_acceptance holds the record: its ruleset_version
names OLD, the hash of the governor at its policy_ref, and the governor at the checked commit is another one, NEW."""

import ast
import hashlib
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import decision_replay
from test_decision_replay_acceptance import OTHER_GOVERNOR, PIN, ROOT, World, with_manifest

OLD = PIN
NEW = hashlib.sha256(OTHER_GOVERNOR.encode('utf-8')).hexdigest()
SRC = pathlib.Path(ROOT) / 'src' / 'aieos_bootstrap'
KEY = next(iter(decision_replay.HISTORICAL_GOVERNORS))
COPY_NAME = 'aieos_bootstrap.engines.g_' + KEY
COPY_TEXT = (SRC / 'engines' / ('g_%s.py' % KEY)).read_bytes().decode('utf-8').replace('\r\n', '\n')
ENGINE_TEXT = '# a stand-in engine\n'
ENGINE_SHA = hashlib.sha256(ENGINE_TEXT.encode('utf-8')).hexdigest()
ACCEPTANCE_LINE = '{"payload":{"record_id":"a"},"seq":1,"task_id":"TASK-100","type":"decision.acceptance"}\n'
EXECUTION_LINE = '{"payload":{"record_id":"e"},"seq":2,"task_id":"TASK-100","type":"decision.execution"}\n'
NO_HASH = 'record: ruleset_version is not "governor-sha256:" and the governor pin'


class Older:
    """A stand-in older governor: it counts its calls and, with change, answers as no governor of the tree would."""

    def __init__(self, change=None):
        self.change, self.derived, self.evaluated = change, 0, 0

    def derive_inputs(self, values):
        from aieos_bootstrap import governor
        self.derived += 1
        return governor.derive_inputs(values)

    def evaluate(self, request, inputs, records):
        from aieos_bootstrap import governor
        self.evaluated += 1
        record = governor.evaluate(request, inputs, records)
        if self.change is not None:
            record.update(self.change)
        return record


class Report:
    lines = []

    def findings(self):
        return []


class Engine:
    __file__ = str(SRC / 'resume_check.py')


def clean_read(repo, args, timeout):
    out = {'config': b'core.bare\nfalse\0', 'status': b''}.get(args[0], b'a' * 40 + b'\n')
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def older_world(**more):
    keywords = dict(with_manifest(), **more)
    return World(governor_checked=OTHER_GOVERNOR, **keywords)


def replay(world, governors, pin=NEW):
    return decision_replay._replay_acceptance(ROOT, world.log, world.index, pin, world.checked, world.git, governors)


def entry(argv, log=ACCEPTANCE_LINE + EXECUTION_LINE, copy_text=COPY_TEXT, watch=False):
    """(exit code, lines, the mock of _replay_acceptance) of main over one event log, the file reads stubbed."""
    def read_file(repo, commit, path, read=None):
        if path == decision_replay.ENGINE_PATH:
            return ({'blob': 'b', 'text': ENGINE_TEXT}, None)
        return ({'blob': 'b', 'text': copy_text if path.endswith('g_%s.py' % KEY) else log}, None)
    lines = []
    with mock.patch.object(decision_replay.base_files, 'list_paths', return_value=(['x/events.jsonl'], None)), \
            mock.patch.object(decision_replay.base_files, 'read_file', side_effect=read_file), \
            mock.patch.object(decision_replay.records, 'check_log', return_value=Report()), \
            mock.patch.object(decision_replay, '_form_findings', return_value=[]), \
            mock.patch.object(decision_replay, 'replay_detail', lambda *a, **k: ([], [])), \
            mock.patch.object(decision_replay, '_replay_acceptance', return_value=[]) as accepted:
        code = decision_replay.main(argv, read=clean_read, out=lines.append, engine=Engine(), watch=watch)
    return code, lines, accepted


def argv(*governors):
    words = [ROOT, '--governor-pin', NEW]
    for value in governors:
        words += ['--historical-governor', value]
    return words + [ENGINE_SHA]


class TheRecord(unittest.TestCase):

    def test_a_record_of_a_flagged_governor_replays_through_its_copy(self):
        """TASK-345 AC3 and AC5: the sources, the manifest check and the ruleset check take the record's hash, the present
        gate takes the pin, and derive_inputs and evaluate are the copy's: derive_inputs twice, evaluate once."""
        older = Older()
        self.assertEqual(replay(older_world(), {OLD: older}), [])
        self.assertEqual((older.derived, older.evaluated), (2, 1))

    def test_the_answer_of_the_copy_is_the_one_compared(self):
        """TASK-345 AC5: a copy that answers differently fails the record, so evaluate is not the module governor's."""
        found = replay(older_world(), {OLD: Older({'table_row': 99})})
        self.assertEqual(found, ['record: the recomputed record differs from the logged one at: table_row'])

    def test_without_the_flag_the_older_record_fails_as_before(self):
        """TASK-345 AC3: with no governors, or with another hash, the record fails with the present finding and the
        stand-in is not called."""
        other = Older()
        for governors in (None, {}, {'0' * 64: other}):
            with self.subTest(governors=governors):
                self.assertEqual(replay(older_world(), governors), [NO_HASH])
        self.assertEqual((other.derived, other.evaluated), (0, 0))

    def test_the_present_gate_is_given_the_pin_on_the_historical_path(self):
        """TASK-345 AC3: a governor at the checked commit that is not the pin fails, though it is the record's own."""
        world = World(**with_manifest())
        self.assertEqual(replay(world, {OLD: Older()}),
                         ['governor: the governor at the checked commit is not the pinned one; it is not imported'])

    def test_a_record_of_the_pin_takes_the_present_calls(self):
        """TASK-345 AC3: a flag value equal to the pin changes no call: the copy is not used and the two calls have no new
        argument."""
        from aieos_bootstrap import evaluation
        older = Older()
        world = World(**with_manifest())
        with mock.patch.object(decision_replay, '_prepare_acceptance', wraps=decision_replay._prepare_acceptance) as prepare, \
                mock.patch.object(evaluation, 'evaluate_task', wraps=evaluation.evaluate_task) as evaluate:
            self.assertEqual(replay(world, {OLD: older}, pin=OLD), [])
        self.assertEqual((older.derived, older.evaluated), (0, 0))
        self.assertEqual((len(prepare.call_args.args), prepare.call_args.kwargs), (6, {}))
        self.assertEqual(set(evaluate.call_args.kwargs), {'read', 'read_log', 'append'})

    def test_a_line_that_cannot_be_read_takes_the_present_path(self):
        """TASK-345 AC3: _older_governor gives None for a line that it cannot read."""
        for log in (b'', b'not json\n', b'[1]\n', b'{"payload":1}\n'):
            with self.subTest(log=log):
                self.assertIsNone(decision_replay._older_governor(log, 0, NEW, {OLD: Older()}))


class TheFlag(unittest.TestCase):

    def test_the_forms_of_the_flag(self):
        """TASK-345 AC2: a value that is not 64 lowercase hex, one given twice, one not in the table, and the flag with no
        --governor-pin are each a FAIL line and exit 1."""
        cases = (
            (argv('g' * 64), 'FAIL: --historical-governor is followed by 64 lowercase hex characters'),
            (argv(KEY, KEY), 'FAIL: --historical-governor is given twice for one value'),
            (argv('0' * 64), 'FAIL: --historical-governor %s is not in the historical governor table' % ('0' * 64)),
            ([ROOT, '--historical-governor', KEY, ENGINE_SHA], 'FAIL: --historical-governor is given only with --governor-pin'),
        )
        for words, line in cases:
            with self.subTest(line=line):
                code, lines, accepted = entry(words)
                self.assertEqual((code, lines), (1, [line]))

    def test_a_passing_gate_gives_the_copy_to_the_acceptance_replay(self):
        """TASK-345 AC1 and AC2: the copy reached through HISTORICAL_GOVERNORS is what the acceptance replay gets."""
        code, lines, accepted = entry(argv(KEY))
        self.assertEqual(code, 0, lines)
        governors = accepted.call_args.args[6]
        self.assertEqual({k: v.__name__ for k, v in governors.items()}, {KEY: COPY_NAME})

    def test_a_failed_gate_fails_every_acceptance_line_and_no_execution_line(self):
        """TASK-345 AC2: the finding names the governor; the acceptance replay is not run; execution lines are replayed."""
        code, lines, accepted = entry(argv(KEY), copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        want = 'historical governor %s: the copy at the checked commit does not hash to the value' % KEY[:12]
        self.assertIn('FAIL a x/events.jsonl:1: ' + want, lines)
        self.assertIn('REPLAYED e x/events.jsonl:2 ok', lines)
        self.assertNotIn('FAIL: ' + want, lines)
        accepted.assert_not_called()

    def test_a_failed_gate_that_no_line_printed_is_told_once(self):
        """TASK-345 AC2: with no acceptance line the finding is one "FAIL: " line and the exit code is 1."""
        code, lines, accepted = entry(argv(KEY), log=EXECUTION_LINE, copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        self.assertEqual(len([l for l in lines if l.startswith('FAIL: historical governor ')]), 1, lines)
        self.assertIn('failed: 1,', lines[-1])

    def test_the_command_line_load_is_watched(self):
        """TASK-345 AC2: under watch the copy is loaded by _load_watched_copy, whose finding names the governor."""
        with mock.patch.object(decision_replay, '_load_watched_copy', return_value=(None, 'MARK')) as load:
            code, lines, accepted = entry(argv(KEY), watch=True)
        self.assertEqual(code, 1, lines)
        self.assertEqual(load.call_args.args[1:3], (KEY, COPY_NAME))
        self.assertEqual(load.call_args.args[4], 'historical governor ' + KEY[:12])
        self.assertIn('FAIL a x/events.jsonl:1: MARK', lines)

    def test_a_failed_engine_gate_runs_no_governor_gate(self):
        """TASK-345 AC2: the governor gate runs only after the engine gate passed."""
        with mock.patch.object(decision_replay, '_historical_gate') as gate:
            code, lines, accepted = entry([ROOT, '--governor-pin', NEW, '--historical-governor', KEY])
        self.assertEqual(code, 1, lines)
        gate.assert_not_called()

    def test_a_flag_value_equal_to_the_pin_is_gated_and_loaded(self):
        """TASK-345 AC3: a flag value equal to --governor-pin is not dropped: its copy must pass the gate, and is loaded."""
        words = [ROOT, '--governor-pin', KEY, '--historical-governor', KEY, ENGINE_SHA]
        code, lines, accepted = entry(words)
        self.assertEqual(code, 0, lines)
        self.assertEqual({k: v.__name__ for k, v in accepted.call_args.args[6].items()}, {KEY: COPY_NAME})
        code, lines, accepted = entry(words, copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        self.assertTrue(any(l.startswith('FAIL a x/events.jsonl:1: historical governor ') for l in lines), lines)
        accepted.assert_not_called()

    def test_the_watched_load_of_an_engine_copy_is_named_as_before(self):
        """TASK-345 AC2: for --historical-engine the watched load still names the copy with the fixed words of its findings."""
        value = next(iter(decision_replay.HISTORICAL))
        with mock.patch.object(decision_replay.base_files, 'read_file', return_value=({'text': 'x'}, None)), \
                mock.patch.object(decision_replay, '_sha', return_value=value), \
                mock.patch.object(decision_replay, '_load_watched_copy', return_value=(None, 'MARK')) as load:
            found = decision_replay._historical_gate(ROOT, 'a' * 40, [value], None, True)
        self.assertEqual(found, ({}, ['MARK']))
        self.assertEqual(load.call_args.args[4], 'historical engine')


class TheSources(unittest.TestCase):

    def test_only_the_replay_passes_gov_and_it_assigns_no_attribute(self):
        """TASK-345 AC4: over src, only decision_replay.py gives evaluate_task a gov argument (by name or by a ** mapping),
        and it assigns no attribute of evaluation or governor."""
        passing = set()
        for path in sorted((SRC.parent).rglob('*.py')):
            tree = ast.parse(path.read_bytes().decode('utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and ast.unparse(node.func).split('.')[-1] == 'evaluate_task':
                    self.assertLess(len(node.args), 12, path.name)
                    if any(k.arg in (None, 'gov') for k in node.keywords):
                        passing.add(path.name)
                if path.name == 'decision_replay.py' and isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                    self.assertNotIn(ast.unparse(node.value), ('evaluation', 'governor'))
        self.assertEqual(passing, {'decision_replay.py'})

    def test_the_docstrings_name_the_loader(self):
        """TASK-345 AC4 and AC7: evaluation says who passes gov; decision_replay states the flag, the older governors and
        the limits."""
        from aieos_bootstrap import evaluation
        self.assertIn('only decision_replay.py passes it', ' '.join(evaluation.evaluate_task.__doc__.split()))
        doc = ' '.join(decision_replay.__doc__.split())
        for words in ('--historical-governor <sha256>', 'every other module is the checked tree\'s',
                      'decision_replay_texts takes no copy', 'The CI gives no --historical-governor'):
            with self.subTest(words=words):
                self.assertIn(words, doc)
        self.assertTrue(any('--historical-governor' in limit for limit in decision_replay.LIMITS))


if __name__ == '__main__':
    unittest.main()
