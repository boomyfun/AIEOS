"""Integration tests of the text of workflow lines that TASK-351 changed: the reading of path names, the refusal of a
quoted one, the merge-base test, the cut of the added lines and the judged-file condition of "pass". They compare text
only: they do not show that a line is reached or what git, grep or awk do with it. That was shown by scratch runs on
Windows at the code commit, and a later change of these lines needs a new one. Each test names its criteria in its own
docstring."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
HELPER = "['git', '-c', 'core.quotepath=false'] + list(a)"
SCOPE = [
    "for p in sorted(touched):",
    "    if p.startswith('\"'):",
    "        print('G0 FAIL: a path name that git quotes', p)",
    "        bad += 1",
    "    elif matches(p, t['forbidden']):",
]
MERGE_BASE = [
    'A=1',
    'if [ -z "$RB" ] && [ "$BEFORE" != "$Z" ] && git cat-file -e "${BEFORE}^{commit}" 2>/dev/null; then',
    '  A=0',
    '  git merge-base --is-ancestor "$BEFORE" HEAD || A=$?',
    '  [ "$A" -le 1 ]',
    'fi',
]
READS = [
    'git -c core.quotepath=false diff --no-renames --name-only "$P" "$C" > "../c/$C.names"',
    'if grep -q \'^"\' "../c/$C.names"; then LOST=1; fi',
    'git diff --no-renames --text --no-ext-diff --no-textconv -U0 "$P" "$C" > "../c/$C.diff" || LOST=1',
    'LC_ALL=C awk \'/^diff /{h=0; next} /^@@/{h=1; next} h && /^\\+/\' "../c/$C.diff" > "../c/$C.added" || LOST=1',
    'git -c core.quotepath=false diff --no-renames --name-status "$P" "$C" | sed "s/^/${C:0:12} /" >> '
    '../changed-paths.txt',
]


def workflow():
    return (ROOT / '.github' / 'workflows' / 'aieos-checks.yml').read_bytes().decode('utf-8')


def step(name):
    found = [part.partition('\n')[2] for part in re.split(r'(?m)^      - name: ', workflow())[1:]
             if part.partition('\n')[0] == name]
    assert len(found) == 1, '%s: %d steps' % (name, len(found))
    return found[0]


def stripped(name):
    return [ln.strip() for ln in step(name).split('\n')]


class Helpers(unittest.TestCase):

    def test_the_six_helpers_run_git_with_the_option(self):
        """TASK-351 AC1 and TASK-351 AC4: the workflow holds six helpers written "def git(*a):", each with
        core.quotepath=false on the line after, and no line runs ['git'] + list(a). The helper of the step "real git file
        modes" has another form and is not covered; that step reads a temporary repository of its own."""
        lines = [ln.strip() for ln in workflow().split('\n')]
        defs = [i for i, ln in enumerate(lines) if ln == 'def git(*a):']
        self.assertEqual(len(defs), 6)
        for at in defs:
            with self.subTest(line=at + 1):
                self.assertIn(HELPER, lines[at + 1])
        self.assertEqual(sum("['git'] + list(a)" in ln for ln in lines), 0)


class Refusals(unittest.TestCase):

    def test_both_copies_of_g0_scope_count_a_quoted_name(self):
        """TASK-351 AC1 and TASK-351 AC4: each copy of G0 scope counts a failure for a name that begins with a double
        quote, before it looks at the contract's patterns."""
        for name in ('G0 task detection (the contract commit on main)', 'G0 scope (V0)'):
            dedented = [ln[14:] for ln in step(name).split('\n')]
            with self.subTest(copy=name):
                self.assertEqual(sum(dedented[i:i + len(SCOPE)] == SCOPE for i in range(len(dedented))), 1)

    def test_the_rule_gives_a_finding_that_names_no_article(self):
        """TASK-351 AC1 and TASK-351 AC4: deterministic_rule gives a finding for a quoted changed path and for a
        quoted tracked file, and writes "pass" only for an article with a judged file in its own scope."""
        lines = stripped('deterministic_rule (INV-001, INV-002, INV-004)')
        at = lines.index('for p in changed:')
        self.assertEqual(lines[at + 1:at + 3], ["if p.startswith('\"'):",
                                                "findings.append('%s: a path name that git quotes' % p)"])
        self.assertEqual(lines.count("findings.extend('%s: a path name that git quotes' % p for p in files if "
                                     "p.startswith('\"'))"), 1)
        at = lines.index('elif not seen and any(p.startswith(scope) for p in files):')
        self.assertEqual(lines[at + 1], "out[art] = 'pass'")
        self.assertEqual(sum(ln == "out[art] = 'pass'" for ln in lines), 1)


class CollectStep(unittest.TestCase):

    def test_merge_base_is_read_by_its_exit_code(self):
        """TASK-351 AC1 and TASK-351 AC4: the collect step keeps the exit code of git merge-base, fails on any other
        than 0 and 1, and takes the range only for 0."""
        lines = [ln[10:] for ln in step('Collect the pushed commits and their changed paths').split('\n')]
        at = lines.index(MERGE_BASE[0])
        self.assertEqual(lines[at:at + len(MERGE_BASE)], MERGE_BASE)
        self.assertEqual(lines.count('elif [ "$A" = 0 ]; then'), 1)
        self.assertEqual(sum('merge-base' in ln and not ln.lstrip().startswith('#') for ln in lines), 1)

    def test_the_names_and_added_lines_are_read_by_these_lines(self):
        """TASK-351 AC1 and TASK-351 AC4: the five lines that list the names, refuse a quoted one and cut the added
        lines stand together, as named."""
        lines = stripped('Collect the pushed commits and their changed paths')
        at = lines.index(READS[0])
        self.assertEqual(lines[at:at + len(READS)], READS)


if __name__ == '__main__':
    unittest.main()
