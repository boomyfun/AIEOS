"""Unit tests of the command main-run (task TASK-349). main_run.record is a stand-in: no test reads the network, runs Git
or writes a file."""
import io
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli
from aieos_bootstrap import main_run

ARGV = ['main-run', '7', '--root', 'r', '--repo', 'p']


def answer(result='done', **changes):
    out = {key: [] for key in main_run.RESULT_KEYS}
    out['result'] = result
    out.update(changes)
    return out


class MainRun(unittest.TestCase):

    def call(self, argv, record=None, environ=None):
        sink = io.StringIO()
        with mock.patch.object(main_run, 'record', return_value=record) as stand_in:
            code = cli.main(argv, sink, environ or {}, cli._clock)
        return code, sink.getvalue(), stand_in

    def test_the_arguments_given_to_record(self):
        """TASK-349 AC5: the root, the absolute repository, the run id as an int and the recorder."""
        code, out, stand_in = self.call(ARGV, answer(appended=['e1'], passed=['INV-001'], unjudged=['INV-002']))
        self.assertEqual(code, 0)
        self.assertEqual(stand_in.call_args[0][:4],
                         ('r', str(pathlib.Path('p').absolute()), 7, 'aieos cli main-run'))
        self.assertEqual(out, 'appended: e1\npassed: INV-001\nunjudged: INV-002\n')

    def test_an_unrecorded_failure_exits_1(self):
        """TASK-349 AC5: a failed article that was not recorded is printed and gives exit 1."""
        code, out, _ = self.call(ARGV, answer(unrecorded=['SEC-002: why']))
        self.assertEqual((code, out), (1, 'failed, not recorded: SEC-002: why\n'))

    def test_a_refusal_exits_1(self):
        """TASK-349 AC5: a refused run gives exit 1 and its finding."""
        code, out, _ = self.call(ARGV, answer('refused', findings=['no']))
        self.assertEqual((code, out), (1, 'finding: no\n'))

    def test_json(self):
        """TASK-349 AC5: --json prints the answer as one line."""
        want = answer(duplicate=['e1'], already=['INV-001'])
        code, out, _ = self.call(ARGV + ['--json'], want)
        self.assertEqual((code, json.loads(out)), (0, want))

    def test_inside_a_runtime(self):
        """TASK-349 AC5: refused inside a runtime, before the run is read."""
        code, out, stand_in = self.call(ARGV, answer(), {'AIEOS_SESSION_ID': 's'})
        self.assertEqual((code, out), (1, 'finding: %s\n' % cli.MAIN_RUN_RUNTIME_REFUSAL))
        stand_in.assert_not_called()

    def test_an_answer_out_of_form(self):
        """TASK-349 AC5: an answer out of form is one finding."""
        for bad in (None, {}, answer('other'), answer(appended='e1'), answer(passed=[1])):
            with self.subTest(bad=bad):
                code, out, _ = self.call(ARGV, bad)
                self.assertEqual((code, out), (1, 'finding: %s\n' % cli.MAIN_RUN_OUT_OF_FORM))

    def test_a_raise(self):
        """TASK-349 AC5: a raise gives one finding."""
        sink = io.StringIO()
        with mock.patch.object(main_run, 'record', side_effect=RuntimeError):
            code = cli.main(ARGV, sink, {}, cli._clock)
        self.assertEqual((code, sink.getvalue()), (1, 'finding: main-run: a step raised RuntimeError\n'))

    def test_usage_errors(self):
        """TASK-349 AC5: a run id that is not 1 to 20 digits without a leading zero, or a missing flag, is a usage
        error."""
        for argv in (['main-run'], ['main-run', '07', '--root', 'r', '--repo', 'p'],
                     ['main-run', 'x', '--root', 'r', '--repo', 'p'],
                     ['main-run', '1' * 21, '--root', 'r', '--repo', 'p'], ['main-run', '7', '--root', 'r'],
                     ['main-run', '7', '--repo', 'p']):
            with self.subTest(argv=argv):
                code, out, stand_in = self.call(argv, answer())
                self.assertEqual((code, out), (2, cli.USAGE))
                stand_in.assert_not_called()
        self.assertEqual(self.call(['main-run', '1' * 20] + ARGV[2:], answer())[0], 0)

    def test_the_usage_names_the_command(self):
        """TASK-349 AC5: the usage holds the line of main-run."""
        self.assertIn('cli main-run <run id> --root <path> --repo <path> [--json]\n', cli.USAGE)


if __name__ == '__main__':
    unittest.main()
