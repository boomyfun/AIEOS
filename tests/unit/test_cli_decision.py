"""Unit tests of the command decision record of cli.py (task TASK-204; specification 7 revision 20, section 3).
held_decision_record.record is replaced by a stand-in through mock.patch.object; standard output and the clock are
stand-ins; the only file read is this test module, given as --file; the roots are literal paths that name no folder."""

import datetime
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli, held_decision_record

HERE = str(pathlib.Path(__file__).resolve())
ROOT = 'C:/cli-root-204'
TASK = 'TASK-7'
NOW = datetime.datetime(2026, 12, 4, 8, 0, 0, tzinfo=datetime.timezone.utc)
ARGV = ['decision', 'record', TASK, '--root', ROOT, '--id', 'D-1', '--file', HERE, '--model', 'm',
        '--session', 's', '--line', '12']
DONE = {'result': 'done', 'reason': None, 'findings': [], 'record_id': 'held-decision-D-1-x', 'event_id': 'e'}


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)


class Stand:
    def __init__(self, answer=DONE):
        self.calls = []
        self.answer = answer

    def __call__(self, *args):
        self.calls.append(args)
        return self.answer


def run(argv=ARGV, environ=None, answer=DONE):
    stand, sink, calls = Stand(answer), Sink(), []
    with mock.patch.object(held_decision_record, 'record', stand):
        rc = cli.main(list(argv), sink, {} if environ is None else environ, lambda: calls.append(1) or NOW)
    return rc, ''.join(sink.writes), stand, calls


class Decision(unittest.TestCase):
    def test_a_well_formed_call(self):
        """AC4: record is called once with the root, task, id, the file's bytes, model, session, line and the clock."""
        rc, out, stand, _ = run()
        self.assertEqual((rc, out), (0, 'held D-1 for TASK-7: record held-decision-D-1-x\n'))
        self.assertEqual(stand.calls, [(ROOT, TASK, 'D-1', pathlib.Path(HERE).read_bytes(), 'm', 's', 12, NOW)])
        rc, out, _, _ = run(ARGV + ['--json'])
        self.assertEqual((rc, json.loads(out)), (0, {'result': 'done', 'record_id': 'held-decision-D-1-x',
                                                     'event_id': 'e'}))

    def test_usage_errors(self):
        """AC4: a fencing-token argument, another or missing flag, a bad id or line, no record word: exit 2, nothing
        called."""
        bad = [ARGV + ['--fencing-token', 'x'], ARGV + ['--class', 'decision_agent'], ARGV[:-2],
               ['decision', TASK] + ARGV[3:], ['decision', 'record', 'INT-1'] + ARGV[3:]]
        for flag, value in (('--id', 'D_1'), ('--line', '0'), ('--line', '-1'), ('--line', '1.5'),
                            ('--line', '1' * 19)):
            changed = list(ARGV)
            changed[changed.index(flag) + 1] = value
            bad.append(changed)
        for argv in bad:
            rc, out, stand, calls = run(argv)
            self.assertEqual((rc, out, stand.calls, calls), (2, cli.USAGE, [], []), argv)

    def test_inside_a_runtime_and_a_file_that_gives_no_bytes(self):
        """AC4: inside a runtime nothing is read or called; a missing file is refused."""
        for name in cli.RUNTIME_VARS:
            rc, out, stand, calls = run(environ={name: ''})
            self.assertEqual((rc, out, stand.calls, calls),
                             (1, 'finding: %s\n' % cli.DECISION_RUNTIME_REFUSAL, [], []), name)
        changed = list(ARGV)
        changed[changed.index('--file') + 1] = HERE + '.missing'
        rc, out, stand, _ = run(changed)
        self.assertEqual((rc, out, stand.calls), (1, 'finding: %s\n' % cli.DECISION_FILE_REFUSAL, []))
        with mock.patch.object(pathlib.Path, 'read_bytes', lambda self: b'x' * (cli.DECISION_FILE_CAP + 1)):
            rc, out, stand, calls = run()
        self.assertEqual((rc, out, stand.calls, calls), (1, 'finding: %s\n' % cli.DECISION_FILE_REFUSAL, [], []))
        with mock.patch.object(pathlib.Path, 'read_bytes', lambda self: b'x' * cli.DECISION_FILE_CAP):
            rc, _, stand, _ = run()
        self.assertEqual((rc, len(stand.calls)), (0, 1))

    def test_a_refusal_and_an_answer_out_of_form(self):
        """AC4: a refused answer prints its reason and findings with exit 1; an answer out of form is refused."""
        rc, out, _, _ = run(answer={'result': 'refused', 'reason': 'repeated', 'findings': ['repeated: x'],
                                    'record_id': None, 'event_id': None})
        self.assertEqual((rc, out), (1, 'finding: decision record: refused repeated\nfinding: repeated: x\n'))
        rc, out, _, _ = run(answer={'result': 'done'})
        self.assertEqual((rc, out), (1, 'finding: %s\n' % cli.DECISION_OUT_OF_FORM))

    def test_usage_names_the_command(self):
        """AC4: USAGE names decision record and COMMANDS holds decision."""
        self.assertIn('python -m aieos_bootstrap.cli decision record <task>', cli.USAGE)
        self.assertIn('decision', cli.COMMANDS)


if __name__ == '__main__':
    unittest.main()
