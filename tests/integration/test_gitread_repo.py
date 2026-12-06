"""Integration test of aieos_bootstrap.gitread over this repository's history (task TASK-024, rule R7, AC8): read
only, with the six pinned forms (the fifth added by TASK-109, the sixth by TASK-110), on fixed commits of main; it needs the repository's full history (a shallow clone
fails it). The results are data about accepted commits: they reopen nothing. Each test names its criteria in its own
docstring."""

import pathlib
import unittest

from aieos_bootstrap import gitread, launcher, scope_reconcile, writer

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
FIX = '2b7bf15269c57484e3306c6a6532d4cea6b5d3e2'
FIRST = '8cc5af058c1acd37b729ae7e44b6a2367a851043'
CONTRACT = 'badd0c97ffb1f35b37d78bebf4167e05b6207304'
DIFF = ['diff-tree', '--no-commit-id', '--name-only', '-r', '--no-renames', '--no-ext-diff', '--no-textconv', '-z',
        '--root']


class RepositoryHistory(unittest.TestCase):
    def test_commit_object_parses(self):
        """TASK-024 AC8, TASK-024 AC4 and TASK-024 AC12: cat-file -p of TASK-023's fix commit parses with its one parent
        and the trailer AIEOS-Task: TASK-023."""
        r = gitread.run(ROOT, ['cat-file', '-p', FIX])
        self.assertIsNone(r['error'])
        self.assertEqual(r['exit'], 0)
        p = gitread.parse_commit(r['out'])
        self.assertIsNone(p['error'])
        self.assertEqual(p['parents'], [FIRST])
        self.assertIn(['AIEOS-Task', 'TASK-023'], p['trailers'])

    def test_changed_paths(self):
        """TASK-024 AC8, TASK-024 AC5 and TASK-024 AC12: diff-tree of the fix commit gives exactly its four paths."""
        r = gitread.run(ROOT, DIFF + [FIX])
        self.assertEqual((r['exit'], r['error']), (0, None))
        self.assertEqual(gitread.parse_paths(r['out']), {'paths': [
            'src/aieos_bootstrap/stale.py', 'tests/integration/test_stale_records.py',
            'tests/property/test_stale_properties.py', 'tests/unit/test_stale.py'], 'error': None})

    def test_parents_and_type(self):
        """TASK-024 AC8, TASK-024 AC1 and TASK-024 AC12: rev-list --parents of TASK-023's first commit names commit C as
        its parent, and cat-file -t of it gives "commit"; rev-parse of HEAD gives one object id."""
        r = gitread.run(ROOT, ['rev-list', '--parents', '-n', '1', FIRST])
        self.assertEqual(r['exit'], 0)
        self.assertEqual(r['out'].decode('utf-8').split(), [FIRST, CONTRACT])
        r = gitread.run(ROOT, ['cat-file', '-t', FIRST])
        self.assertEqual((r['exit'], r['out']), (0, b'commit\n'))
        r = gitread.run(ROOT, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
        self.assertEqual(r['exit'], 0)
        self.assertIsNotNone(gitread.OBJECT_ID.fullmatch(r['out'].decode('utf-8').strip()))

    def test_the_raw_tree_form_gives_the_entries_of_the_text_form(self):
        """TASK-229 AC1 (DEF-0061 L2): cat-file tree of the fix commit's root tree gives raw bytes whose entries, read
        by scope_reconcile's parser, are the lines of cat-file -p of the same tree (mode, type, id, name), the mode of a
        tree entry being "40000" in the raw form and "040000" in the text."""
        tree = gitread.parse_commit(gitread.run(ROOT, ['cat-file', '-p', FIX])['out'])['tree']
        raw = gitread.run(ROOT, ['cat-file', 'tree', tree])
        text = gitread.run(ROOT, ['cat-file', '-p', tree])
        self.assertEqual((raw['exit'], raw['error'], text['exit'], text['error']), (0, None, 0, None))
        want = {}
        for line in text['out'].decode('utf-8').split('\n')[:-1]:
            head, name = line.split('\t')
            mode, kind, found = head.split(' ')
            want[name] = (mode, kind, found)
        self.assertEqual(scope_reconcile._listing(raw['out'], tree), want)
        self.assertIn(b'40000 ', raw['out'])
        self.assertNotIn(b'040000 ', raw['out'])

    def test_a_missing_branch_ref_gives_a_nonzero_exit(self):
        """TASK-024 AC8, TASK-024 AC1 and TASK-024 AC12: rev-parse of a well-formed refs/heads/ name that exists in no
        checkout is accepted by the form check, runs, and gives the exit code and the bytes of the wrapper's answer with
        no refusal error; git answers a non-zero exit and no object id."""
        r = gitread.run(ROOT, ['rev-parse', '--verify', '--end-of-options', 'refs/heads/no-such-branch-106'])
        self.assertIsNone(r['error'])
        self.assertNotEqual(r['exit'], 0)
        self.assertIsInstance(r['exit'], int)
        self.assertEqual(r['out'], b'')
        self.assertIsInstance(r['err'], bytes)

    def test_refused_forms_start_nothing(self):
        """TASK-024 AC8, TASK-024 AC1, TASK-024 AC3 and TASK-024 AC12: a write form and a fifth subcommand return the
        refusal result."""
        for args in (['commit', '-m', 'x'], ['log']):
            r = gitread.run(ROOT, args)
            self.assertEqual((r['exit'], r['out'], r['err']), (None, b'', b''))
            self.assertIn('subcommand', r['error'])

    def test_the_status_form_runs_on_this_clone(self):
        """TASK-024 AC8 and TASK-024 AC1, amended by TASK-109: the status form with the state directory left out is
        accepted, runs on this clone and gives exit 0, no error and bytes that the launcher's parser reads, whatever the
        clone holds, so CI's git accepts its options."""
        r = gitread.run(ROOT, list(gitread.STATUS_HEAD) + [':(exclude)' + writer.STATE_DIR])
        self.assertIsNone(r['error'])
        self.assertEqual(r['exit'], 0)
        self.assertIsInstance(r['out'], bytes)
        entries, found = launcher._root_entries(r['out'])
        self.assertIsNone(found)
        self.assertIsInstance(entries, list)

    def test_the_config_form_runs_on_this_clone(self):
        """TASK-024 AC8 and TASK-024 AC1, amended by TASK-110: the config form is accepted, runs on this clone and gives
        exit 0, no error and bytes that the launcher's parser reads, whatever the clone holds, so CI's git accepts the
        form; nothing of the answer is compared or shown."""
        r = gitread.run(ROOT, list(gitread.CONFIG_LIST))
        self.assertIsNone(r['error'], 'the config form gave an error')
        self.assertEqual(r['exit'], 0, 'the config form gave a non-zero exit')
        keys, found = launcher._config_keys(r['out'])
        self.assertIsNone(found, 'the parser found the answer out of form')


if __name__ == '__main__':
    unittest.main()
