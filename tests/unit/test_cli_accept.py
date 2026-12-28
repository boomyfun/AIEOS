"""Unit tests of aieos_bootstrap.cli's accept command (task TASK-242; DEF-0176; specification 7 section 3):
held_acceptance_record.record is replaced by a stand-in through mock.patch.object; standard output and the clock are
stand-ins. No test writes a file, reads one or starts a process. Each test names its criteria."""

import datetime
import io
import json
import unittest
from unittest import mock

from aieos_bootstrap import cli, held_acceptance_record

NOW = datetime.datetime(2026, 12, 7, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/cli-accept-root-242'
ARGV = ['accept', 'TASK-7', '--root', ROOT, '--by', 'D-9']
DONE = {'result': 'done', 'reason': None, 'findings': [], 'record_id': 'held-acceptance-x-D-9', 'event_id': 'e' * 64}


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
    with mock.patch.object(held_acceptance_record, 'record', stand):
        code = cli.main(list(argv), out, {} if environ is None else environ, clock)
    return code, out.getvalue(), stand, clock


class Accept(unittest.TestCase):
    def test_done(self):
        """AC8: one call with the root, the task, the decision id and the clock's time; the text and the JSON forms."""
        code, out, stand, clock = run()
        self.assertEqual((code, out), (0, 'recorded an acceptance of TASK-7 by D-9: record held-acceptance-x-D-9\n'))
        self.assertEqual((stand.calls, clock.calls), ([((ROOT, 'TASK-7', 'D-9', NOW), {'open_items': ()})], 1))
        code, out, _, _ = run(ARGV + ['--json'])
        self.assertEqual((code, json.loads(out)), (0, {'result': 'done', 'record_id': 'held-acceptance-x-D-9',
                                                       'event_id': 'e' * 64}))

    def test_refused_out_of_form_and_a_raise(self):
        """AC8: exit 1 with the reason and the findings, for an answer out of form and for a raise."""
        refused = dict(DONE, result='refused', reason='state', findings=['state: made up'], record_id=None, event_id=None)
        code, out, _, _ = run(answer=refused)
        self.assertEqual((code, out), (1, 'finding: accept: refused state\nfinding: state: made up\n'))
        for bad in ({}, dict(DONE, result='x'), dict(DONE, more=1), None):
            code, out, _, _ = run(answer=bad)
            self.assertEqual((code, out), (1, 'finding: %s\n' % cli.ACCEPT_OUT_OF_FORM), bad)
        code, out, _, _ = run(answer=ValueError())
        self.assertEqual((code, out), (1, 'finding: accept: a step raised ValueError\n'))

    def test_inside_a_runtime(self):
        """AC9: any runtime variable refuses before the clock and the recorder."""
        for name in cli.RUNTIME_VARS:
            code, out, stand, clock = run(environ={name: ''})
            self.assertEqual((code, out, stand.calls, clock.calls),
                             (1, 'finding: %s\n' % cli.ACCEPT_RUNTIME_REFUSAL, [], 0), name)

    def test_usage_errors(self):
        """AC9: a missing or repeated flag, another flag (--class and --fencing-token among them), a task or a decision id
        out of form give exit 2 and USAGE with nothing called."""
        for argv in (['accept'], ['accept', 'TASK-7', '--root', ROOT], ['accept', 'TASK-7', '--by', 'D-9'],
                     ['accept', 'task-7', '--root', ROOT, '--by', 'D-9'], ARGV + ['--by', 'D-1'], ARGV + ['--root', ROOT],
                     ARGV + ['--class', 'human_authority'], ARGV + ['--fencing-token', 't'], ARGV + ['extra'],
                     ['accept', 'TASK-7', '--root', ROOT, '--by', 'D_9'],
                     ['accept', 'TASK-7', '--root', ROOT, '--by', 'a person']):
            code, out, stand, clock = run(argv)
            self.assertEqual((code, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), argv)

    def test_the_reasons_for_open_items(self):
        """TASK-370 AC4: each --open is split at its first "=" and handed on in the order given, a repeated item too (the
        recorder refuses it); the recorder's refusal is exit 1 with its findings."""
        code, _, stand, _ = run(ARGV + ['--open', 'DEF-1=a = b', '--json', '--open', 'DEF-02=x', '--open', 'DEF-1=c'])
        self.assertEqual((code, stand.calls[0][1]),
                         (0, {'open_items': (('DEF-1', 'a = b'), ('DEF-02', 'x'), ('DEF-1', 'c'))}))
        refused = dict(DONE, result='refused', reason='open_items', findings=['open_items: made up'])
        code, out, _, _ = run(answer=refused)
        self.assertEqual((code, out), (1, 'finding: accept: refused open_items\nfinding: open_items: made up\n'))

    def test_a_reason_of_a_wrong_form(self):
        """TASK-370 AC4: no value, no "=", an item out of form, an empty reason, a reason that begins with "--", and --open
        with another command give exit 2 and USAGE with nothing called."""
        for value in ([], [''], ['DEF-1'], ['=why'], ['DEF-=why'], ['def-1=why'], ['TASK-1=why'], [' DEF-1=why'],
                      ['DEF-1 =why'], ['DEF-1\n=why'], ['DEF-1='], ['DEF-1=--why'], ['--DEF-1=why']):
            code, out, stand, clock = run(ARGV + ['--open'] + value)
            self.assertEqual((code, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), value)
        for argv in (['done', 'TASK-7', '--root', ROOT], ['status', '--root', ROOT],
                     ['approve', 'TASK-7', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-9']):
            self.assertEqual(run(argv + ['--open', 'DEF-1=why'])[:2], (2, cli.USAGE), argv)

    def test_usage_names_the_command(self):
        """AC9: the usage line and the commands."""
        self.assertIn('accept <task> --root <path> --by <decision id> [--open <item>=<reason>]... [--json]', cli.USAGE)
        self.assertIn('accept', cli.COMMANDS)


if __name__ == '__main__':
    unittest.main()
