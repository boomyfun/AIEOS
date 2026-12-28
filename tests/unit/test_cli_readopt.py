"""Unit tests of the command readopt (task TASK-369; DEF-0235). startup.readopt_view and startup.readopt are stand-ins:
no test reads a log or a store, or writes a file."""
import io
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli
from aieos_bootstrap import startup

SHA = 'a' * 64
SHOW = ['readopt', '--root', 'r']
ADOPT = SHOW + ['--adopt', SHA]
ROOT = str(pathlib.Path('r').absolute())


def view(state, count=None):
    return {'state': state, 'count': count, 'length': 12, 'sha256': SHA}


def answer(result, reason=None, findings=(), count=None):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'count': count}


class Readopt(unittest.TestCase):

    def call(self, argv, shown=None, adopted=None, environ=None, clock=cli._clock):
        sink = io.StringIO()
        with mock.patch.object(startup, 'readopt_view', return_value=shown) as show, \
                mock.patch.object(startup, 'readopt', return_value=adopted) as adopt:
            code = cli.main(argv, sink, environ or {}, clock)
        return code, sink.getvalue(), show, adopt

    def test_the_display_of_each_state(self):
        """TASK-369 AC1: without --adopt the state, the length and the SHA-256 are printed, with the count when a
        re-adoption is possible; the core's re-adoption is not called."""
        for state, count, last in (('covered', None, 'sha256: %s\n' % SHA),
                                   ('held_back', 1, 'would adopt: 1 task.submitted line(s), not verified\n'),
                                   ('not_covered', 0, 'would adopt: 0 task.submitted line(s), not verified\n'),
                                   ('malformed', 2, 'would adopt: 2 task.submitted line(s), not verified\n')):
            with self.subTest(state=state):
                code, out, show, adopt = self.call(SHOW, view(state, count))
                self.assertEqual(code, 0)
                self.assertTrue(out.startswith('state: %s\nlog: 12 bytes\nsha256: %s\n'
                                               % (cli.READOPT_STATES[state], SHA)))
                self.assertTrue(out.endswith(last))
                show.assert_called_once_with(ROOT)
                adopt.assert_not_called()

    def test_the_display_refuses_what_cannot_be_adopted(self):
        """TASK-369 AC3: no store, no watermark row and a damaged log give exit 1, each with its own finding."""
        for state, words in (('no_store', 'the project has no store'),
                             ('no_row', 'the store holds no watermark row; the next start adopts the log, unless it '
                                        'is damaged'),
                             ('damaged', 'the log is damaged; it is mended by hand first')):
            with self.subTest(state=state):
                code, out, _, adopt = self.call(SHOW, view(state))
                self.assertEqual((code, out), (1, 'finding: readopt: refused: %s\n' % words))
                adopt.assert_not_called()

    def test_the_arguments_of_the_adoption(self):
        """TASK-369 AC2: with --adopt the core's re-adoption is called once with the absolute root, the recorder, the
        clock's time and the SHA-256 given; the display is not asked."""
        now = cli._clock()
        code, out, show, adopt = self.call(ADOPT, adopted=answer('done', count=1), clock=lambda: now)
        self.assertEqual((code, out), (0, 'adopted: 1 task.submitted line(s), not verified\n'))
        show.assert_not_called()
        self.assertEqual(adopt.call_count, 1)
        self.assertEqual(adopt.call_args[0], (ROOT, 'aieos cli readopt', now))
        self.assertEqual(adopt.call_args[1], {'expected': SHA})

    def test_nothing_to_adopt_exits_0(self):
        """TASK-369 AC2: "nothing" is exit 0 and says so."""
        code, out, _, _ = self.call(ADOPT, adopted=answer('nothing'))
        self.assertEqual((code, out), (0, 'nothing to adopt: %s\n' % cli.READOPT_STATES['covered']))

    def test_a_refusal_exits_1(self):
        """TASK-369 AC3: a refusal of the core gives exit 1, its reason and its findings."""
        code, out, _, _ = self.call(ADOPT, adopted=answer('refused', 'changed', ['log: why']))
        self.assertEqual((code, out), (1, 'finding: readopt: refused changed\nfinding: log: why\n'))

    def test_json(self):
        """TASK-369 AC1 and TASK-369 AC2: --json prints the core's answer as one line."""
        code, out, _, _ = self.call(SHOW + ['--json'], view('not_covered', 3))
        self.assertEqual((code, json.loads(out), out.count('\n')), (0, view('not_covered', 3), 1))
        code, out, _, _ = self.call(ADOPT + ['--json'], adopted=answer('done', count=3))
        self.assertEqual((code, json.loads(out), out.count('\n')), (0, answer('done', count=3), 1))

    def test_inside_a_runtime(self):
        """TASK-369 AC3: refused inside a runtime with --adopt and without, before the core is asked."""
        for argv in (SHOW, ADOPT):
            for name in cli.RUNTIME_VARS:
                with self.subTest(argv=argv, name=name):
                    code, out, show, adopt = self.call(argv, view('covered'), answer('nothing'), {name: 's'})
                    self.assertEqual((code, out), (1, 'finding: %s\n' % cli.READOPT_RUNTIME_REFUSAL))
                    show.assert_not_called()
                    adopt.assert_not_called()

    def test_an_answer_out_of_form(self):
        """TASK-369 AC3: an answer out of form is one finding and exit 1."""
        for bad in (None, {}, view('other'), dict(view('covered'), more=1)):
            with self.subTest(shown=bad):
                code, out, _, _ = self.call(SHOW, bad)
                self.assertEqual((code, out), (1, 'finding: %s\n' % cli.READOPT_OUT_OF_FORM))
        for bad in (None, {}, answer('other'), dict(answer('done', count=1), findings='x')):
            with self.subTest(adopted=bad):
                code, out, _, _ = self.call(ADOPT, adopted=bad)
                self.assertEqual((code, out), (1, 'finding: %s\n' % cli.READOPT_OUT_OF_FORM))

    def test_a_raise(self):
        """TASK-369 AC3: a raise of the core gives one finding and exit 1."""
        for argv, name in ((SHOW, 'readopt_view'), (ADOPT, 'readopt')):
            with self.subTest(name=name):
                sink = io.StringIO()
                with mock.patch.object(startup, name, side_effect=ValueError):
                    code = cli.main(argv, sink, {}, cli._clock)
                self.assertEqual((code, sink.getvalue()), (1, 'finding: readopt: a step raised ValueError\n'))

    def test_usage_errors(self):
        """TASK-369 AC3: a missing root, a value that is not 64 lowercase hex characters, a flag given twice or another
        flag is a usage error."""
        for argv in (['readopt'], ['readopt', 'x', '--root', 'r'], SHOW + ['--adopt'], SHOW + ['--adopt', 'a' * 63],
                     SHOW + ['--adopt', 'A' * 64], SHOW + ['--adopt', SHA + '\n'], ADOPT + ['--adopt', SHA],
                     SHOW + ['--repo', 'p'], SHOW + ['--by', 'D-1'], SHOW + ['--fencing-token', 'e:1'],
                     SHOW + ['--root', 'r'], SHOW + ['--json', '--json'], ['status', '--root', 'r', '--adopt', SHA],
                     ['scope-review', 'c' * 40, '--root', 'r', '--repo', 'p', '--adopt', SHA],
                     ['evaluate', 'TASK-1', '--root', 'r', '--repo', 'p', '--adopt', SHA]):
            with self.subTest(argv=argv):
                code, out, show, adopt = self.call(argv, view('covered'), answer('nothing'))
                self.assertEqual((code, out), (2, cli.USAGE))
                show.assert_not_called()
                adopt.assert_not_called()

    def test_the_usage_names_the_command(self):
        """TASK-369 AC1: the usage holds the line of readopt."""
        self.assertIn('cli readopt --root <path> [--adopt <SHA-256 of the log>] [--json]\n', cli.USAGE)


if __name__ == '__main__':
    unittest.main()
