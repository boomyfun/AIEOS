"""Integration tests of the text of the task steps of .github/workflows/aieos-checks.yml on a push to main: eight steps
leave with "no task" only on a ref other than main. They compare text only: they do not show that a line is reached or
that a step passes on main; only a run on main shows that. Each test names its criteria in its own docstring (task
TASK-340)."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
SHELL = ('if [ "${GITHUB_REF:-}" != refs/heads/main ] && grep -q \'"task": null\' %s; then echo "%s: no task"; '
         'exit 0; fi')
SHELL_STEPS = (
    ('G1 build', '../task.json', 'G1 build'),
    ('unit_test', '../task.json', 'unit_test'),
    ('integration_test', '../task.json', 'integration_test'),
    ('property_test', '../task.json', 'property_test'),
    ('static_security_analysis (bandit, every package pinned by version and hash)', 'task.json',
     'static_security_analysis'),
    ('lint (pyflakes 4.0.3, pinned by version and hash)', 'task.json', 'lint'),
)
RULE_NAME = 'deterministic_rule (INV-001, INV-002, INV-004)'
OPS_NAME = 'OPS-003 pattern rules'
IF_KEY = 'if: ${{ !cancelled() }}'
WORK_KEY = 'working-directory: work'
RULE_START = [
    "def main():",
    "    t = json.load(open('../task.json'))",
    "    on_main = os.environ.get('GITHUB_REF') == 'refs/heads/main'",
    "    if t['task'] is None and not on_main:",
    "        print('deterministic_rule: no task')",
    "        return 0",
    "    if on_main:",
    "        print('deterministic_rule: a push to main names no changed path unless main was moved back')",
    "    findings = []",
]
OPS_START = [
    "def main():",
    "    t = json.load(open('../task.json'))",
    "    if t['task'] is None and os.environ.get('GITHUB_REF') != 'refs/heads/main':",
    "        print('OPS-003: no task')",
    "        return 0",
    "    findings = []",
]
END = ["if __name__ == '__main__':", "    sys.exit(main())"]


def step(name):
    wf = (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')
    found = [part.partition('\n')[2] for part in re.split(r'(?m)^      - name: ', wf)[1:]
             if part.partition('\n')[0] == name]
    assert len(found) == 1, '%s: %d steps' % (name, len(found))
    return found[0]


def run_lines(name):
    """The lines of the step's run block without its ten spaces of indentation, blank lines and comment lines left
    out; the indentation inside the block is kept."""
    block = step(name).partition('        run: |\n')[2]
    return [ln[10:] for ln in block.split('\n') if ln.strip() and not ln.strip().startswith('#')]


class StepKeys(unittest.TestCase):

    def test_the_keys_of_each_step_are_fixed(self):
        """TASK-340 AC1 and TASK-340 AC2: The key lines of each of the eight steps are exactly these: another
        condition, an environment, a time limit or a key that ignores a failure differs."""
        for name, path, _ in SHELL_STEPS:
            with self.subTest(step=name):
                want = [IF_KEY, WORK_KEY, 'run: |'] if path.startswith('../') else [IF_KEY, 'run: |']
                self.assertEqual(re.findall(r'(?m)^ {8}(\S.*)$', step(name)), want)
        for name, first in ((RULE_NAME, ['id: det']), (OPS_NAME, [])):
            with self.subTest(step=name):
                self.assertEqual(re.findall(r'(?m)^ {8}(\S.*)$', step(name)),
                                 first + [IF_KEY, WORK_KEY, 'shell: python3 {0}', 'run: |'])


class ShellSteps(unittest.TestCase):

    def test_each_leaves_without_a_task_only_off_main(self):
        """TASK-340 AC1 and TASK-340 AC2: Each step begins with the line that makes a failing command end it and the
        guard with the ref test before the grep, joined by "&&", with "!="; no later line names "no task", exit or
        true, or switches a shell option off."""
        for name, path, word in SHELL_STEPS:
            with self.subTest(step=name):
                lines = run_lines(name)
                self.assertEqual(lines[:2], ['set -euo pipefail', SHELL % (path, word)])
                self.assertEqual([ln for ln in lines[2:] if re.search(r'\bexit\b|\btrue\b|set \+|no task', ln)], [])


class PythonSteps(unittest.TestCase):

    def check(self, name, start, last_return):
        lines = run_lines(name)
        self.assertEqual(lines.count('def main():'), 1)
        body = lines[lines.index('def main():'):]
        self.assertEqual(body[:len(start)], start)
        self.assertEqual([ln for ln in body if re.search(r'\breturn\b|\bexit\b', ln)],
                         ['        return 0', last_return, END[1]])
        self.assertEqual(body[-2:], END)
        self.assertEqual(sum('no task' in ln for ln in lines), 1)

    def test_deterministic_rule_leaves_without_a_task_only_off_main(self):
        """TASK-340 AC1 and TASK-340 AC2: main() begins with these lines, indentation included, says on main that a
        push there names no changed path, and returns in two places only: at the guard, and at its end by its
        findings."""
        self.check(RULE_NAME, RULE_START, '    return 1 if findings or not files else 0')

    def test_ops_003_leaves_without_a_task_only_off_main(self):
        """TASK-340 AC1 and TASK-340 AC2: main() begins with these lines, indentation included, and returns in two
        places only: at the guard, and at its end by its findings."""
        self.check(OPS_NAME, OPS_START, '    return 1 if findings else 0')


if __name__ == '__main__':
    unittest.main()
