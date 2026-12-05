"""Integration tests of the text of the step "conformance set hash (every push)" of the workflow
.github/workflows/aieos-checks.yml (task TASK-222, DEF-0169). They compare text only: they do not show that the step runs
or refuses on GitHub; that rests on the trial of the unchanged block and on the reading of the exact diff (DM A66). Each
test names its criteria in its own docstring."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'conformance set hash (every push)'
BEFORE = 'OPS-002 owner-kept paths'
AFTER = 'INV-010 replay'


def steps():
    """The steps of the job as (name, text) in file order."""
    text = (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')
    out = []
    for part in re.split(r'(?m)^      - name: ', text)[1:]:
        name, _, rest = part.partition('\n')
        out.append((name, rest))
    return out


def step_text():
    found = [text for n, text in steps() if n == NAME]
    assert len(found) == 1, '%s: %d steps' % (NAME, len(found))
    return found[0]


def code_lines():
    """The lines of the step's run block with their indentation removed, blank lines and comment lines left out."""
    m = re.search(r'(?m)^        run: \|\n((?:          .*\n|\n)*)', step_text())
    lines = [ln[10:] for ln in m.group(1).split('\n') if ln.startswith('          ')]
    return [ln for ln in lines if ln.strip() and not ln.strip().startswith('#')]


class SetHashStep(unittest.TestCase):

    def test_it_stands_once_between_the_owner_kept_step_and_the_replay_step(self):
        """TASK-222 AC1: the step stands once, directly after the owner-kept paths step and directly before the replay
        step."""
        names = [n for n, _ in steps()]
        self.assertEqual(names.count(NAME), 1)
        i = names.index(NAME)
        self.assertEqual(names[i - 1], BEFORE)
        self.assertEqual(names[i + 1], AFTER)

    def test_it_has_no_condition_and_ignores_no_failure(self):
        """TASK-222 AC1: the step's keys are working-directory, shell and run, so it has no `if` and no key lets its
        failure be ignored."""
        keys = re.findall(r'(?m)^        ([A-Za-z_-]+):', step_text())
        self.assertEqual(keys, ['working-directory', 'shell', 'run'])
        self.assertIn('        working-directory: work\n', step_text())
        self.assertIn('        shell: python3 {0}\n', step_text())

    def test_it_imports_the_standard_library_only(self):
        """TASK-222 AC2: the step imports hashlib, json, os, re and subprocess and nothing else, and names nothing of the
        package under test."""
        imports = [ln for ln in code_lines() if ln.lstrip().startswith(('import ', 'from '))]
        self.assertEqual(imports, ['import hashlib', 'import json', 'import os', 'import re', 'import subprocess'])
        self.assertNotIn('aieos', '\n'.join(code_lines()))

    def test_it_reads_both_files_from_the_pushed_commit_and_compares_them(self):
        """TASK-222 AC1: the lines that name the two files, check the checkout, read both blobs, compare and report
        success stand once each."""
        lines = [ln.strip() for ln in code_lines()]
        for line in ("SCENARIOS = 'docs/pre-genesis/conformance-scenarios-initial.md'",
                     "SET = 'tests/conformance/set.py'",
                     "done = subprocess.run(['git', 'cat-file', 'blob', commit + ':' + path], capture_output=True)",
                     "if not head or head != os.environ.get('GITHUB_SHA'):",
                     "data = blob(head, SET)",
                     "got = hashlib.sha256(blob(head, SCENARIOS)).hexdigest()",
                     "if got != bound:",
                     "print('conformance set hash: equal, ' + got)"):
            with self.subTest(line=line):
                self.assertEqual(lines.count(line), 1)
        self.assertEqual(lines[-1], "print('conformance set hash: equal, ' + got)")

    def test_every_refusal_calls_fail_and_fail_ends_with_1(self):
        """TASK-222 AC1: the line after every `if` and after `except` of the block calls fail, and fail prints one
        ::error line and raises SystemExit(1)."""
        lines = [ln.strip() for ln in code_lines()]
        guards = [i for i, ln in enumerate(lines) if ln.startswith(('if ', 'except '))]
        self.assertEqual(len(guards), 6)
        for i in guards:
            with self.subTest(guard=lines[i]):
                self.assertTrue(lines[i + 1].startswith('fail('), lines[i + 1])
        block = code_lines()
        at = block.index('def fail(why):')
        self.assertEqual(block[at + 1:at + 3],
                         ["    print('::error::conformance set hash: ' + why)", '    raise SystemExit(1)'])


if __name__ == '__main__':
    unittest.main()
