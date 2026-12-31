"""Unit tests of aieos_bootstrap.store_command and of its command in cli.py (TASK-388 AC5). No store is made here: the
writer's function is a stand-in; the test with a real store stands in tests/integration/test_writer_files.py."""
import ast
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli, store_command, writer

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
SRC = pathlib.Path(store_command.__file__)


class Out:
    def __init__(self):
        self.text = ''

    def write(self, text):
        self.text += text


class TASK388AC5Store(unittest.TestCase):
    def test_the_answers(self):
        """TASK-388 AC5: a raise of the writer, a runtime and a folder without the project-state directory each give
        exit 1 and one finding; in the last two the writer is not called."""
        made = mock.Mock(side_effect=ValueError('x'))
        self.assertEqual(store_command.run(ROOT, False, {}, made), (1, 'finding: store: a step raised ValueError\n'))
        made.assert_called_once_with(ROOT)
        made = mock.Mock()
        doc = ' '.join(store_command.__doc__.split())
        self.assertIn('exactly created, findings and ignore, or, with exit 1, with findings alone.', doc)
        for name in store_command.RUNTIME_VARS:
            self.assertEqual(store_command.run(ROOT, True, {name: ''}, made),
                             (1, json.dumps({'findings': [store_command.RUNTIME_REFUSAL]}) + '\n'))
        for bare in (str(SRC.parent), ROOT + '/no such folder'):
            self.assertEqual(store_command.run(bare, False, {}, made), (1, 'finding: %s\n' % store_command.NO_LAYOUT))
        self.assertEqual(made.mock_calls, [])
        self.assertEqual(store_command.run(None, False, {}, made)[0], 1)

    def test_the_words_of_a_store(self):
        """TASK-388 AC5: the output says whether the store was made or was there, and gives the line for the ignore
        file, as text and as JSON."""
        for there, word in ((False, 'made'), (True, 'it was there already')):
            with mock.patch.object(store_command.os.path, 'exists', mock.Mock(return_value=there)):
                code, text = store_command.run(ROOT, False, {}, mock.Mock())
                self.assertEqual((code, text.split('\n')[0]), (0, 'store: ' + word))
                self.assertIn('"%s/%s/"' % (writer.STATE_DIR, writer.LOCAL_DIR), text)
                code, text = store_command.run(ROOT, True, {}, mock.Mock())
                self.assertEqual((code, json.loads(text)),
                                 (0, {'findings': [], 'created': not there, 'ignore': store_command.IGNORE}))

    def test_the_command(self):
        """TASK-388 AC5: aieos store takes --root and --json only, and gives what store_command.run gives."""
        for argv, as_json in ((['store', '--root', ROOT], False), (['store', '--json', '--root', ROOT], True)):
            out, stand = Out(), mock.Mock(return_value=(1, 'as given\n'))
            with mock.patch.object(store_command, 'run', stand):
                self.assertEqual(cli.main(argv, out, {'X': '1'}, None), 1)
            stand.assert_called_once_with(ROOT, as_json, {'X': '1'})
            self.assertEqual(out.text, 'as given\n')
        for argv in (['store'], ['store', 'S', '--root', ROOT], ['store', '--root', ROOT, '--by', 'D-1']):
            out = Out()
            self.assertEqual((cli.main(argv, out, {}, None), out.text), (2, cli.USAGE), argv)
        self.assertIn('cli store --root <path> [--json]', cli.USAGE)

    def test_the_names(self):
        """TASK-388 AC5: the module imports json, os and writer only, and holds the names of a runtime that cli.py
        holds."""
        names = set()
        for n in ast.walk(ast.parse(SRC.read_bytes().decode('utf-8'))):
            if isinstance(n, ast.Import):
                names |= {a.name for a in n.names}
            elif isinstance(n, ast.ImportFrom):
                names |= {'%s.%s' % (n.module, a.name) for a in n.names}
        self.assertEqual(names, {'json', 'os', 'aieos_bootstrap.writer'})
        self.assertEqual(store_command.RUNTIME_VARS, cli.RUNTIME_VARS)


if __name__ == '__main__':
    unittest.main()
