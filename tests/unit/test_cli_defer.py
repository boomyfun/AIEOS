"""Unit tests of aieos_bootstrap.cli's defer entry (task TASK-263; DEF-0158; specification 7 section 3): the recorder of
deferred items and the log reader are replaced by stand-ins through mock.patch.object; standard output and the clock are
stand-ins. No test writes a file, reads one or starts a process. Each test names its criteria."""

import datetime
import io
import unittest
from unittest import mock

from aieos_bootstrap import cli, defer_command, deferred_item_record, writer

NOW = datetime.datetime(2026, 12, 9, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/cli-defer-root-263'
DROP = ['defer', 'drop', 'DEF-1', '--root', ROOT, '--why', 'w']
LIST = ['defer', 'list', '--root', ROOT]
DONE = {'result': 'done', 'reason': None, 'findings': [], 'record_id': 'deferred-DEF-1-ended', 'event_id': 'e' * 64}


class Stand:
    def __init__(self, answer):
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


def run(argv, environ=None, recorder=DONE, log=b''):
    """(exit code, output, recorder stand-in, reader stand-in, clock) of cli.main over the stand-ins."""
    record, read, clock, out = Stand(recorder), Stand(log), Clock(), io.StringIO()
    with mock.patch.object(deferred_item_record, 'record', record), mock.patch.object(writer, 'read_log', read):
        code = cli.main(argv, out, {} if environ is None else environ, clock)
    return code, out.getvalue(), record, read, clock


class TASK263Entry(unittest.TestCase):
    def test_a_writing_sub_command_reaches_the_recorder(self):
        """TASK-263 AC1: `defer drop` gives defer_command's answer: one clock read, one recorder call with the root, the
        item, the value of the key, the clock's time and no commit; exit 0 and defer_command's text."""
        code, out, record, read, clock = run(DROP)
        self.assertEqual((code, out), (0, 'recorded drop of DEF-1: record deferred-DEF-1-ended\n'))
        self.assertEqual((record.calls, read.calls, clock.calls),
                         ([((ROOT, 'DEF-1', {'action': 'dropped', 'why': 'w'}, NOW), {'commit': None})], [], 1))

    def test_list_reaches_the_reader_and_reads_no_clock(self):
        """TASK-263 AC1: `defer list` reads the log through writer.read_log once with the root and prints the three empty
        sections for an empty log; the clock and the recorder are not called."""
        code, out, record, read, clock = run(LIST)
        self.assertEqual((code, out), (0, 'open (0)\naccepted limits (0)\ndropped (0)\n'))
        self.assertEqual((record.calls, read.calls, clock.calls), ([], [((ROOT,), {})], 0))

    def test_a_wrong_form_gives_exit_2_and_defer_usage(self):
        """TASK-263 AC2: a defer line of a wrong form gives exit 2 and defer_command's usage text (not cli.USAGE), with
        the recorder, the reader and the clock not called."""
        for argv in (['defer'], ['defer', 'nope'], ['defer', 'list'], ['defer', 'drop', 'DEF-1'], DROP + ['--why', 'x']):
            code, out, record, read, clock = run(argv)
            self.assertEqual((code, out, record.calls, read.calls, clock.calls), (2, defer_command.USAGE, [], [], 0), argv)
        self.assertNotEqual(defer_command.USAGE, cli.USAGE)

    def test_inside_a_runtime(self):
        """TASK-263 AC2: with any runtime variable, even an empty one, a writing sub-command gives exit 1 and defer_command's
        refusal with nothing called, and `defer list` is given (it writes nothing)."""
        for name in cli.RUNTIME_VARS:
            code, out, record, _, clock = run(DROP, environ={name: ''})
            self.assertEqual((code, out, record.calls, clock.calls),
                             (1, 'finding: %s\n' % defer_command.RUNTIME_REFUSAL, [], 0), name)
            self.assertEqual(run(LIST, environ={name: ''})[0], 0, name)

    def test_a_raise_of_the_call_gives_exit_1(self):
        """TASK-263 AC3: an exception out of defer_command.run gives exit 1 and "cli: a step raised <type>"."""
        with mock.patch.object(defer_command, 'run', Stand(ValueError('x'))):
            out = io.StringIO()
            code = cli.main(list(DROP), out, {}, Clock())
        self.assertEqual((code, out.getvalue()), (1, 'finding: cli: a step raised ValueError\n'))

    def test_other_argv_are_not_taken_for_defer(self):
        """TASK-263 AC3: an argv that is not a list, a first word that only starts with defer and the other commands still
        give cli's own parse: exit 2 and cli.USAGE, with nothing called."""
        for argv in (('defer', 'list', '--root', ROOT), ['defers'], ['Defer', 'list', '--root', ROOT], [], None):
            code, out, record, read, clock = run(argv)
            self.assertEqual((code, out, record.calls, read.calls, clock.calls), (2, cli.USAGE, [], [], 0), argv)

    def test_usage_commands_and_docstring(self):
        """TASK-263 AC4: cli.USAGE names the five defer forms and the help line; COMMANDS holds defer before import and the
        pinned tail; the docstring names the entry."""
        for text in ('defer open <item> --root <path> --title <text> --why <text> --resume-when <text> --resolve-in <text> '
                     '--blocks-release <true|false> [--path <path>]... [--json]',
                     'defer limit <item> --root <path> --title <text> --why <text> --task <TASK-n> [--path <path>]... '
                     '[--json]',
                     'defer drop <item> --root <path> --why <text> [--json]',
                     'defer close <item> --root <path> --commit <sha> --evidence <record id> [--json]',
                     'defer list --root <path> [--detail] [--json]', 'defer <sub>'):
            self.assertIn(text, cli.USAGE)
        self.assertEqual(cli.COMMANDS.index('defer') + 1, cli.COMMANDS.index('import'))
        self.assertEqual(cli.COMMANDS[-3:], ('import', 'run', 'evaluate'))
        self.assertIn('defer (task TASK-263', ' '.join(cli.__doc__.split()))


class TASK266Entry(unittest.TestCase):
    def test_a_list_subclass_is_not_taken_for_defer(self):
        """TASK-266 AC1: a list subclass whose first word is defer takes cli's own parse: exit 2 and cli.USAGE, with
        the recorder, the reader and the clock not called; the same words as a plain list reach the reader."""
        class L(list):
            pass
        for words in (LIST, DROP):
            code, out, record, read, clock = run(L(words))
            self.assertEqual((code, out, record.calls, read.calls, clock.calls), (2, cli.USAGE, [], [], 0), words)
        code, out, record, read, clock = run(list(LIST))
        self.assertEqual((code, read.calls), (0, [((ROOT,), {})]))


if __name__ == '__main__':
    unittest.main()
