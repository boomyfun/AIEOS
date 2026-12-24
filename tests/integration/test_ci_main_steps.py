"""Integration tests of the text of the task steps of .github/workflows/aieos-checks.yml on a push to main: eight steps
leave with "no task" only on a ref other than main. They compare text only: they do not show that a line is reached or
that a step passes on main; that follows from the form of each line and from the reading of the exact diff (DM A66).
Each test names its criteria in its own docstring (task TASK-340)."""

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
RULE_LINES = (
    "on_main = os.environ.get('GITHUB_REF') == 'refs/heads/main'",
    "if t['task'] is None and not on_main:",
    "print('deterministic_rule: no task')",
    "return 0",
    "if on_main:",
    "print('deterministic_rule: changed paths are not checked on a push to main')",
)
OPS_LINES = (
    "if t['task'] is None and os.environ.get('GITHUB_REF') != 'refs/heads/main':",
    "print('OPS-003: no task')",
    "return 0",
)


def step(name):
    wf = (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')
    found = [part.partition('\n')[2] for part in re.split(r'(?m)^      - name: ', wf)[1:]
             if part.partition('\n')[0] == name]
    assert len(found) == 1, '%s: %d steps' % (name, len(found))
    return found[0]


def stripped(text):
    return [ln.strip() for ln in text.split('\n') if ln.strip() and not ln.strip().startswith('#')]


class ShellSteps(unittest.TestCase):

    def test_each_leaves_without_a_task_only_off_main(self):
        """TASK-340 AC1 and TASK-340 AC2: The one line of each step that names "no task" is the guard with the ref
        test before the grep, joined by "&&", with "!=": turned round, or without the ref test, the line differs."""
        for name, path, word in SHELL_STEPS:
            with self.subTest(step=name):
                found = [ln for ln in stripped(step(name)) if 'no task' in ln]
                self.assertEqual(found, [SHELL % (path, word)])


class PythonSteps(unittest.TestCase):

    def test_deterministic_rule_runs_on_main_and_says_what_it_does_not_check(self):
        """TASK-340 AC1 and TASK-340 AC2: The guard stands in these lines in this order."""
        lines = stripped(step(RULE_NAME))
        i = lines.index(RULE_LINES[0])
        self.assertEqual(tuple(lines[i:i + len(RULE_LINES)]), RULE_LINES)
        self.assertEqual(sum('no task' in ln for ln in lines), 1)

    def test_ops_003_leaves_without_a_task_only_off_main(self):
        """TASK-340 AC1 and TASK-340 AC2: The guard stands in these lines in this order."""
        lines = stripped(step(OPS_NAME))
        i = lines.index(OPS_LINES[0])
        self.assertEqual(tuple(lines[i:i + len(OPS_LINES)]), OPS_LINES)
        self.assertEqual(sum('no task' in ln for ln in lines), 1)


if __name__ == '__main__':
    unittest.main()
