"""Integration tests of the text of the verdict steps of .github/workflows/aieos-checks.yml: INV-001, INV-002 and
INV-004 each have a step, the collect step fails when a diff or the cut of its added lines fails, and SEC-002 runs
only after it succeeded. They compare text only: deterministic_rule refuses, in a file under tests, the calls that
would run the step's Python. What that Python does was shown by scratch runs at the code commit, and a later
change of these lines or of the text of a finding needs a new one (tasks TASK-350 and TASK-351).
Each test names its criteria in its own docstring."""

import hashlib
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
TABLE_SHA256 = '47fddc5dc0ff82e2eee8ea3f7fa1db8a415ea47262bbdc7954c71067f72043d8'
COLLECT_SHA256 = 'ecf6104f45426ab8e2552c45d889fec92a4cb01a7f98a7894705d1737481a640'
COLLECT_NAME = 'Collect the pushed commits and their changed paths'
SEC_NAME = "SEC-002 pattern rules (every commit's added lines)"
RULE_NAME = 'deterministic_rule (INV-001, INV-002, INV-004)'
ARTICLES = (('INV-001', 'inv001'), ('INV-002', 'inv002'), ('INV-004', 'inv004'))
ADDED = [
    r'''            git diff --no-renames --text --no-ext-diff --no-textconv -U0 "$P" "$C" > "../c/$C.diff" || LOST=1''',
    r'''            LC_ALL=C awk '/^diff /{h=0; next} /^@@/{h=1; next} h && /^\+/' "../c/$C.diff" > "../c/$C.added" || LOST=1''',
]
WRITE = [
    "              for f in findings:",
    "                  print('deterministic_rule FAIL:', f)",
    "              print('deterministic_rule: files %d, changed paths %d, findings %d' % (len(files), len(changed), len(findings)))",
    "              if files and os.environ.get('GITHUB_OUTPUT'):",
    "                  with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='ascii') as handle:",
    "                      for name, word in sorted(verdicts(findings, files).items()):",
    r"                          handle.write('%s=%s\n' % (name.lower().replace('-', ''), word))",
    "              return 1 if findings or not files else 0",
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

    def test_a_failing_diff_fails_the_step(self):
        """TASK-350 AC1 and TASK-350 AC3: each commit's diff is written to a file and the added lines are cut from that
        file; a failure of either is kept and fails the step at its end; the step has the id that SEC-002 asks for. The
        whole step is compared by its SHA-256, so that no line of it moves or is added unseen."""
        self.assertEqual(hashlib.sha256(step(COLLECT_NAME).encode('utf-8')).hexdigest(), COLLECT_SHA256)
        self.assertEqual(keys(COLLECT_NAME), ['id: collect', 'if: ${{ !cancelled() }}', 'working-directory: work',
                                              'run: |'])
        lines = step(COLLECT_NAME).split('\n')
        at = [i for i, ln in enumerate(lines) if ln.strip().startswith('git diff --no-renames --text')]
        self.assertEqual(len(at), 1)
        self.assertEqual(lines[at[0]:at[0] + 2], ADDED)
        self.assertIn('          set -euo pipefail', lines)
        self.assertEqual([ln.strip() for ln in lines if ln.strip().startswith('set ')], ['set -euo pipefail'])
        self.assertEqual([ln.strip() for ln in lines if 'LOST' in ln and 'c/$C' not in ln],
                         ['LOST=0', '[ "$LOST" = 0 ]'])
        self.assertEqual([ln for ln in lines if ln.strip()][-1].strip(), '[ "$LOST" = 0 ]')

    def test_sec_002_runs_only_after_it(self):
        """TASK-350 AC1 and TASK-350 AC3: SEC-002 is skipped when the collect step did not succeed."""
        self.assertEqual(keys(SEC_NAME), ["if: ${{ !cancelled() && steps.collect.outcome == 'success' }}",
                                          'working-directory: work', 'run: |'])


class RuleStep(unittest.TestCase):

    def test_the_table_and_the_write_are_the_named_lines(self):
        """TASK-350 AC2 and TASK-350 AC3: the step has the id det; the lines that say which article a finding belongs to
        and when an article passes are exactly the named ones (compared by their SHA-256, for they hold the names of the
        state directory); what it writes to GITHUB_OUTPUT stands after the findings and the count are printed."""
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
