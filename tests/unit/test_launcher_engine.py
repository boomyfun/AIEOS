"""Unit tests of the name of the check at a start (task TASK-385): launcher._engine gives the hash of the installed
resume_check.py, and says what a project that holds the same path must hold there. The file of the package is read with
pathlib's read_bytes; the project's file comes from a stand-in of base_files.read_file; no test runs Git or writes a
file."""

import hashlib
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_files, launcher, resume_check

FILE = launcher.RESUME_CHECK
REAL = pathlib.Path(resume_check.__file__).read_bytes()
HASH = hashlib.sha256(REAL).hexdigest()


class TASK385AC4Engine(unittest.TestCase):
    def engine(self, answer):
        with mock.patch.object(base_files, 'read_file', mock.Mock(return_value=answer)) as reader:
            got = launcher._engine('repo', 'c' * 40, 'run')
        reader.assert_called_once_with('repo', 'c' * 40, FILE, 'run')
        return got

    def test_a_project_without_the_path(self):
        """TASK-385 AC4: with the path or a folder above it missing, or a file in the place of such a folder, the hash
        is that of the installed file, byte for byte. TASK-398 AC4: so it is where such a folder is a symbolic link or a
        submodule. What lies behind it is a stand-in's finding here, and who judges is not looked at."""
        self.assertEqual(launcher._installed(), REAL)
        for found in (['src is missing'], ['src/aieos_bootstrap is missing'], [FILE + ' is missing'],
                      ['src is a blob, not a tree'], ['src/aieos_bootstrap is a blob, not a tree'],
                      ['src is a symbolic link'], ['src is a submodule'],
                      ['src/aieos_bootstrap is a symbolic link'], ['src/aieos_bootstrap is a submodule']):
            self.assertEqual(self.engine((None, found)), (HASH, None), found)

    def test_a_project_that_holds_the_same_file(self):
        """TASK-385 AC4: gov-AIEOS's case: the same bytes at the commit give the same hash."""
        self.assertEqual(self.engine(({'blob': 'b' * 40, 'text': REAL.decode('utf-8')}, None)), (HASH, None))

    def test_a_project_that_holds_another_file_there(self):
        """TASK-385 AC4: any other text at the path, by one character too, gives findings that name it and no hash."""
        for text in ('', 'X = 1\n', REAL.decode('utf-8') + '\n', REAL.decode('utf-8')[:-1]):
            code, found = self.engine(({'blob': 'b' * 40, 'text': text}, None))
            self.assertEqual((code, len(found)), (None, 1))
            self.assertTrue(found[0].startswith(FILE + ' in this project is not the resume_check.py'), found)

    def test_a_path_that_was_not_read_is_not_a_missing_one(self):
        """TASK-385 AC4: every other finding of the reader gives findings and no hash; TASK-398 AC4: a link or a
        submodule at the path itself among them."""
        for why in ('cat-file -p exited with 128', FILE + ' is a symbolic link', FILE + ' is a submodule',
                    FILE + ' does not decode as UTF-8', 'docs is missing'):
            self.assertEqual(self.engine((None, [why])), (None, ['%s: %s' % (FILE, why)]))

    def test_an_installed_file_that_is_not_read(self):
        """TASK-385 AC4: when the installed file cannot be read, findings and no hash, and nothing is raised."""
        with mock.patch.object(launcher, '_installed', side_effect=OSError('x')):
            code, found = launcher._engine('repo', 'c' * 40, 'run')
        self.assertEqual((code, found), (None, ['the installed resume_check.py was not read: OSError']))


if __name__ == '__main__':
    unittest.main()
