"""Integration tests of the text of the verdict steps of .github/workflows/aieos-checks.yml: INV-001, INV-002 and
INV-004 each have a step, the collect step stops when it cannot read, and SEC-002 runs only after it. They compare text
only: deterministic_rule refuses, in a file under tests, the calls that would run the step's Python. What that Python
does was shown by scratch runs at the code commit, and a later change of these lines needs a new one (task TASK-350).
Each test names its criteria in its own docstring."""

import hashlib
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
TABLE_SHA256 = 'b03e6028f7bbc10c7603c3da91d86715e393c79337a360cf95529a0917396d0e'
COLLECT_NAME = 'Collect the pushed commits and their changed paths'
SEC_NAME = "SEC-002 pattern rules (every commit's added lines)"
RULE_NAME = 'deterministic_rule (INV-001, INV-002, INV-004)'
ARTICLES = (('INV-001', 'inv001'), ('INV-002', 'inv002'), ('INV-004', 'inv004'))
ADDED = [
    r'''            git diff --no-renames -U0 "$P" "$C" > "../c/$C.diff"''',
    r'''            { grep -E '^\+' "../c/$C.diff" | grep -vE '^\+\+\+ ' || true; } > "../c/$C.added"''',
]
WRITE = [
    "              if files and os.environ.get('GITHUB_OUTPUT'):",
    "                  with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='ascii') as handle:",
    "                      for name, word in sorted(verdicts(findings).items()):",
    r"                          handle.write('%s=%s\n' % (name.lower().replace('-', ''), word))",
    "              for f in findings:",
    "                  print('deterministic_rule FAIL:', f)",
]


def workflow():
    return (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')


def steps():
    """The workflow's steps in order: (name, the text after the name line)."""
    parts = re.split(r'(?m)^      - name: ', workflow())[1:]
    return [(part.partition('\n')[0], part.partition('\n')[2]) for part in parts]


def step(name):
    found = [body for found_name, body in steps() if found_name == name]
    assert len(found) == 1, '%s: %d steps' % (name, len(found))
    return found[0]


def keys(name):
    return re.findall(r'(?m)^ {8}(\S.*)$', step(name))


def verdict_step(article, key):
    return ("        if: ${{ !cancelled() && steps.det.outputs.%s != '' }}\n"
            "        env:\n"
            "          VERDICT: ${{ steps.det.outputs.%s }}\n"
            "        run: |\n"
            '          echo "%s verdict: $VERDICT"\n'
            '          [ "$VERDICT" = pass ]\n\n' % (key, key, article))


class CollectStep(unittest.TestCase):

    def test_a_failing_diff_stops_the_step(self):
        """TASK-350 AC1 and TASK-350 AC3: each commit's diff is written to a file by a line of its own, so that a failing
        git diff ends the step; the step has the id that SEC-002 asks for."""
        self.assertEqual(keys(COLLECT_NAME)[0], 'id: collect')
        lines = step(COLLECT_NAME).split('\n')
        at = [i for i, ln in enumerate(lines) if ln.strip().startswith('git diff --no-renames -U0')]
        self.assertEqual(len(at), 1)
        self.assertEqual(lines[at[0]:at[0] + 2], ADDED)
        self.assertIn('          set -euo pipefail', lines)

    def test_sec_002_runs_only_after_it(self):
        """TASK-350 AC1 and TASK-350 AC3: SEC-002 is skipped when the collect step did not succeed."""
        self.assertEqual(keys(SEC_NAME)[0], "if: ${{ !cancelled() && steps.collect.outcome == 'success' }}")


class RuleStep(unittest.TestCase):

    def test_the_table_and_the_write_are_the_named_lines(self):
        """TASK-350 AC2 and TASK-350 AC3: the step has the id det; the lines that say which article a finding belongs to
        and when an article passes are exactly the named ones (compared by their SHA-256, for they hold the names of the
        state directory); what it writes to GITHUB_OUTPUT stands directly before the findings are printed."""
        self.assertEqual(keys(RULE_NAME)[0], 'id: det')
        body = step(RULE_NAME)
        start = body.index('          # AIEOS CI: the verdict of one article')
        end = body.index('          def main():\n')
        self.assertEqual(hashlib.sha256(body[start:end].encode('utf-8')).hexdigest(), TABLE_SHA256)
        lines = body.split('\n')
        at = lines.index(WRITE[0])
        self.assertEqual(lines[at:at + len(WRITE)], WRITE)
        self.assertEqual(sum('GITHUB_OUTPUT' in ln for ln in lines), 2)


class VerdictSteps(unittest.TestCase):

    def test_each_article_has_its_step_directly_after_the_rule(self):
        """TASK-350 AC1 and TASK-350 AC3: three steps follow deterministic_rule, one for each article; each runs only
        when there is a value and ends 0 only for "pass"."""
        names = [name for name, _ in steps()]
        first = names.index(RULE_NAME) + 1
        self.assertEqual(names[first:first + 3], ['%s verdict' % article for article, _ in ARTICLES])
        for article, key in ARTICLES:
            with self.subTest(article=article):
                self.assertEqual(step('%s verdict' % article), verdict_step(article, key))


if __name__ == '__main__':
    unittest.main()
