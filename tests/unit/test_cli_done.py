"""Unit tests of aieos_bootstrap.cli's done command (task TASK-312; DEF-0119; specification 7 revision 33 section 3).
The tests replace done.done by a stand-in through mock.patch.object; standard output and the clock are
stand-ins, and they write no file, read none and start no process. The command through the real writer is
tested in tests/integration/test_writer_files.py (class DoneRealWriterFiles, TASK-312 AC2). Each test names
its criteria."""

import datetime
import io
import json
import unittest
from unittest import mock

from aieos_bootstrap import cli, done

NOW = datetime.datetime(2026, 12, 18, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/cli-done-root-311'
TASK = 'TASK-501'
ARGV = ['done', TASK, '--root', ROOT]
DONE = {'result': 'done', 'reason': None, 'findings': [], 'appended': None}


class Stand:
    def __init__(self, answer=DONE):
        self.calls = []
        self.answer = answer

    def __call__(self, *args, **keywords):
        self.calls.append((args, keywords))
        if isinstance(self.answer, BaseException):
            raise self.answer
        return self.answer


class Clock:
    def __init__(self):
        self.calls = 0

    def __call__(self):
        self.calls += 1
        return NOW


def run(argv=ARGV, answer=DONE, environ=None):
    stand, clock, out = Stand(answer), Clock(), io.StringIO()
    with mock.patch.object(done, 'done', stand):
        code = cli.main(list(argv), out, {} if environ is None else environ, clock)
    return code, out.getvalue(), stand, clock


class Command(unittest.TestCase):
    def test_done_and_duplicate(self):
        """TASK-312 AC2 (m6): one call with the root, the task, no event id, the recorder and the clock's time; the text
        and the JSON forms of done and of duplicate, exit 0."""
        self.assertEqual(cli.DONE_RECORDER, 'aieos cli done')
        code, out, stand, clock = run()
        self.assertEqual((code, out), (0, 'done TASK-501: done\n'))
        self.assertEqual((stand.calls, clock.calls), ([((ROOT, TASK, None, 'aieos cli done', NOW), {})], 1))
        code, out, _, _ = run(ARGV + ['--json'])
        self.assertEqual((code, json.loads(out)), (0, {'result': 'done', 'task': TASK}))
        code, out, stand, _ = run(answer=dict(DONE, result='duplicate'))
        self.assertEqual((code, out, len(stand.calls)), (0, 'done TASK-501: duplicate\n', 1))
        code, out, _, _ = run(ARGV + ['--json'], dict(DONE, result='duplicate'))
        self.assertEqual((code, json.loads(out)), (0, {'result': 'duplicate', 'task': TASK}))

    def test_a_refusal_is_exit_1(self):
        """TASK-312 AC2 (m4): every refused answer gives exit 1 with its reason and its findings, in both forms."""
        refused = dict(DONE, result='refused', reason='state', findings=['state: made up'])
        code, out, _, _ = run(answer=refused)
        self.assertEqual((code, out), (1, 'finding: done: refused state\nfinding: state: made up\n'))
        code, out, _, _ = run(ARGV + ['--json'], refused)
        self.assertEqual((code, json.loads(out)), (1, {'findings': ['done: refused state', 'state: made up']}))
        for reason in ('argument', 'log', 'record', 'store', 'nostore', 'changed', 'fence', 'conflict'):
            code, out, _, _ = run(answer=dict(refused, reason=reason, findings=['%s: made up' % reason]))
            self.assertEqual((code, out), (1, 'finding: done: refused %s\nfinding: %s: made up\n' % (reason, reason)),
                             reason)

    def test_out_of_form_and_a_raise(self):
        """TASK-312 AC2: an answer out of form and a raise of the callee give exit 1 and one finding."""
        for bad in ({}, dict(DONE, result='x'), dict(DONE, more=1), dict(DONE, findings='s'), dict(DONE, reason=5),
                    dict(DONE, findings=[1]), None, 'text'):
            code, out, _, _ = run(answer=bad)
            self.assertEqual((code, out), (1, 'finding: %s\n' % cli.DONE_OUT_OF_FORM), bad)
        code, out, _, _ = run(answer=ValueError())
        self.assertEqual((code, out), (1, 'finding: done: a step raised ValueError\n'))

    def test_inside_a_runtime(self):
        """TASK-312 AC2 (m1): any runtime variable refuses before the clock and the callee."""
        for name in cli.RUNTIME_VARS:
            code, out, stand, clock = run(environ={name: ''})
            self.assertEqual((code, out, stand.calls, clock.calls),
                             (1, 'finding: %s\n' % cli.DONE_RUNTIME_REFUSAL, [], 0), name)

    def test_usage_errors(self):
        """TASK-312 AC2 (m5): a missing task or root, a repeated flag, any other flag (--fencing-token, --by and
        --class among them), an extra word and a task out of form give exit 2 and USAGE, with neither the callee nor
        the clock called."""
        for argv in (['done'], ['done', TASK], ['done', 'task-501', '--root', ROOT], ARGV + ['--root', ROOT],
                     ARGV + ['--json', '--json'], ARGV + ['--by', 'D-9'], ARGV + ['--class', 'human_authority'],
                     ARGV + ['--fencing-token', 't'], ARGV + ['extra'], ARGV + ['--note', 'n']):
            code, out, stand, clock = run(argv)
            self.assertEqual((code, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), argv)

    def test_usage_names_the_command(self):
        """TASK-312 AC2: the usage line, the help line and the place of done in the commands."""
        self.assertIn('done <task> --root <path> [--json]', cli.USAGE)
        self.assertIn('  done <task>    record that an accepted task is done', cli.USAGE)
        self.assertEqual(cli.COMMANDS.index('done'), cli.COMMANDS.index('accept') + 1)


if __name__ == '__main__':
    unittest.main()
