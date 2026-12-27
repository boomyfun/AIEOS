"""Integration tests of the text of step forms of the workflow .github/workflows/aieos-checks.yml: the two pip install
lines, the step that compares the two evaluator lists and the base-tests step (task TASK-185), and the Collect step. They
compare text only: they do not show that a line is reached, that the lists step refuses a given file when it runs, or
that a job fails on GitHub; that follows from the form of the step and from the reading of the exact diff (DM A66).
Each test names its criteria in its own docstring."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
LISTS_NAME = 'GOV-003 evaluator lists equal'
PATHS_NAME = 'GOV-003 evaluator paths (reports an evaluator change)'
OWNER_NAME = 'OPS-002 owner-kept paths'
BASE_NAME = 'GOV-003 base tests (failing tests are reported only)'
INSTALL_LINE = ('"$A/venv/bin/pip" install --quiet --disable-pip-version-check --no-deps --require-hashes '
                '--only-binary :all: -r "$A/requirements.txt"')
FOUND_LINE = 'found = re.findall(r"^ +EVALUATOR = (\\[[^\\]]*\\])$", text, re.M)'
EQUAL_LINE = 'equal = len(values) == 2 and values[0] == values[1] and len(values[0]) > 0'
EXIT_LINE = 'raise SystemExit(0 if equal else 1)'


def workflow():
    return (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')


def steps():
    """The steps of the job as (name, text) in file order."""
    out = []
    for part in re.split(r'(?m)^      - name: ', workflow())[1:]:
        name, _, rest = part.partition('\n')
        out.append((name, rest))
    return out


def step(name):
    found = [text for n, text in steps() if n == name]
    assert len(found) == 1, '%s: %d steps' % (name, len(found))
    return found[0]


def code_lines(text):
    """The lines of a step's run block with their indentation removed, blank lines and comment lines left out."""
    m = re.search(r'(?m)^        run: \|\n((?:          .*\n|\n)*)', text)
    lines = [ln[10:] for ln in m.group(1).split('\n') if ln.startswith('          ')]
    return [ln for ln in lines if ln.strip() and not ln.startswith('#')]


class PipInstallLines(unittest.TestCase):

    def test_each_pip_install_line_disables_the_version_check(self):
        """TASK-185 AC1: outside comment lines the workflow holds exactly two lines that install with pip, those of the
        bandit and the lint step, and each is the one expected line, with the option that disables pip's own version
        check."""
        lines = [ln.strip() for ln in workflow().split('\n')
                 if not ln.strip().startswith('#') and re.search(r'\bpip3?\b.*\binstall\b', ln)]
        self.assertEqual(lines, [INSTALL_LINE, INSTALL_LINE])


class ListsStep(unittest.TestCase):

    def test_it_stands_after_the_evaluator_paths_step_and_before_the_owner_kept_step(self):
        """TASK-185 AC2: the step stands once, directly after the evaluator paths step and directly before the
        owner-kept paths step, so before the replay step and the test steps."""
        names = [n for n, _ in steps()]
        self.assertEqual(names.count(LISTS_NAME), 1)
        i = names.index(LISTS_NAME)
        self.assertEqual(names[i - 1], PATHS_NAME)
        self.assertEqual(names[i + 1], OWNER_NAME)
        self.assertLess(i, names.index('INV-010 replay'))
        self.assertLess(i, names.index('unit_test'))

    def test_its_keys_and_their_values_are_unchanged(self):
        """TASK-185 AC2: the step's keys are name, if, working-directory, shell and run, so no key lets its failure be
        ignored, and the lines of its condition, its folder and its shell are the ones it had."""
        text = step(LISTS_NAME)
        keys = re.findall(r'(?m)^        ([A-Za-z_-]+):', text)
        self.assertEqual(keys, ['if', 'working-directory', 'shell', 'run'])
        for line in ('if: ${{ !cancelled() }}', 'working-directory: work', 'shell: python3 {0}'):
            with self.subTest(line=line):
                self.assertIn('\n        %s\n' % line, '\n' + text)

    def test_the_condition_refuses_empty_lists_and_decides_the_exit(self):
        """TASK-185 AC3: the step's script finds the copies, requires two equal lists with at least one entry in one
        line, binds that name once, and ends with 0 only when it holds."""
        lines = code_lines(step(LISTS_NAME))
        self.assertEqual(lines.count(FOUND_LINE), 1)
        self.assertEqual([ln for ln in lines if re.match(r'equal\b\s*=', ln)], [EQUAL_LINE])
        self.assertEqual([ln for ln in lines if 'SystemExit' in ln], [EXIT_LINE])
        self.assertEqual(lines[-1], EXIT_LINE)


class BaseTestsStep(unittest.TestCase):

    def test_the_step_does_not_ignore_its_failure_and_has_its_limit(self):
        """TASK-185 AC4 and TASK-185 AC5: the step's keys are name, if, working-directory, env, timeout-minutes and run; no
        key lets its failure be ignored; its script begins with set -eu, so an unguarded command that fails ends it with
        an error; its limit is 8 minutes."""
        text = step(BASE_NAME)
        self.assertEqual(code_lines(text)[0], 'set -eu')
        self.assertEqual([ln for ln in code_lines(text) if re.match(r'\s*set\s', ln)], ['set -eu'])
        keys = re.findall(r'(?m)^        ([A-Za-z_-]+):', text)
        self.assertEqual(keys, ['if', 'working-directory', 'env', 'timeout-minutes', 'run'])
        self.assertIn('\n        timeout-minutes: 8\n', '\n' + text)

    def test_each_broken_run_line_exits_one(self):
        """TASK-185 AC4: the line for a missing base commit, the four setup-failure lines and the zero-tests line each
        exit with 1."""
        lines = code_lines(step(BASE_NAME))
        marks = ['no base commit from G0 detect', 'setup failed: worktree', 'setup failed: archive',
                 'setup failed: extract', 'setup failed: import', 'zero tests ran', 'group did not run: $g']
        for mark in marks:
            with self.subTest(mark=mark):
                found = [ln for ln in lines if 'echo "GOV-003 base tests: %s"' % mark in ln]
                self.assertEqual(len(found), 1)
                self.assertTrue(found[0].endswith('; exit 1; fi'), found[0])

    def test_no_task_and_failing_tests_still_exit_zero(self):
        """TASK-185 AC4: every exit is written as exit 0 or exit 1, the only lines that exit with 0 are the no-task line
        and the last line, and no line exits on the count of failing tests."""
        lines = code_lines(step(BASE_NAME))
        after = [rest for ln in lines for rest in re.findall(r'\bexit\b(.{0,2})', ln)]
        self.assertEqual([rest for rest in after if rest not in (' 0', ' 1')], [])
        zero = [ln for ln in lines if re.search(r'\bexit 0\b', ln)]
        self.assertEqual(len(zero), 2)
        self.assertIn('"${TASK:-}" = none', zero[0])
        self.assertEqual(zero[1], 'exit 0')
        self.assertEqual(lines[-1], 'exit 0')
        self.assertEqual([ln for ln in lines if '$FAILED' in ln and 'exit' in ln], [])

    def test_each_group_the_base_has_must_run(self):
        """TASK-218 AC2 (DEF-0162 points (a) and (b)): after the summed-count line, each of the three groups whose folder
        the base holds must have a summary line that counts at least one test, or the step ends with 1."""
        lines = [ln.strip() for ln in code_lines(step(BASE_NAME))]
        i = lines.index('[ -d "tests/$g" ] || continue')
        self.assertEqual(lines[i - 1], 'for g in unit integration property; do')
        self.assertEqual(lines[i + 1], "N=$(grep -E '^Ran [0-9]+ tests?' ../gov003_$g.log | awk '{s+=$2} END{print s+0}')")
        self.assertEqual(lines[i + 2],
                         'if [ "$N" = 0 ]; then echo "GOV-003 base tests: group did not run: $g"; exit 1; fi')
        self.assertEqual(lines[i + 3], 'done')
        self.assertGreater(i, lines.index('if [ "$RUN" = 0 ]; then echo "GOV-003 base tests: zero tests ran"; exit 1; fi'))


class CollectStep(unittest.TestCase):

    NAME = 'Collect the pushed commits and their changed paths'

    def test_with_no_usable_previous_tip_the_commits_main_does_not_hold_are_taken(self):
        """TASK-218 AC1 (DEF-0183): the branch for a new branch or an unusable previous tip lists the pushed commits that
        main does not hold, and takes the tip only when that list is empty."""
        lines = [ln.strip() for ln in code_lines(step(self.NAME))]
        i = lines.index('else')
        self.assertEqual(lines[i + 1], 'git rev-list --reverse refs/remotes/origin/main..HEAD > ../commits.txt')
        self.assertEqual(lines[i + 2], 'if [ ! -s ../commits.txt ]; then git rev-parse HEAD > ../commits.txt; fi')
        self.assertEqual(lines[i + 4], 'fi')
        self.assertEqual([ln for ln in lines if ln == 'git rev-parse HEAD > ../commits.txt'], [])


if __name__ == '__main__':
    unittest.main()
