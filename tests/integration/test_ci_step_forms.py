"""Integration tests of the text of step forms of the workflow .github/workflows/aieos-checks.yml: the two pip install
lines, the step that compares the two evaluator lists and the base-tests step (task TASK-185), the Collect step, and the
G0 detect step's two outputs and the order of all steps (task TASK-371, DEF-0162 point (v)). They
compare text only: they do not show that a line is reached, that the lists step refuses a given file when it runs, or
that a job fails on GitHub; that follows from the form of the step and from the reading of the exact diff (DM A66).
A push that changes the workflow and this file together is not refused by them.
Each test names its criteria in its own docstring."""

import hashlib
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
DETECT_NAME = 'G0 task detection (the contract commit on main)'
CHECKING = [  # the steps that only check; they run before every step that runs code of the pushed commit
    'Fetch the pushed commit, its history and main (no third-party action, no token)',
    DETECT_NAME,
    'Collect the pushed commits and their changed paths',
    "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)",
    "SEC-002 pattern rules (every commit's added lines)",
    'SEC-003 record (changes under .github/)',
    PATHS_NAME,
    LISTS_NAME,
    OWNER_NAME,
    'conformance set hash (every push)',
    'G0 scope (V0)',
    'conformance base run (V1; the runner, its inputs and any governor from the base)',
    'deterministic_rule (INV-001, INV-002, INV-004)',
    'INV-001 verdict',
    'INV-002 verdict',
    'INV-004 verdict',
    'OPS-003 pattern rules',
    'static_security_analysis (bandit, every package pinned by version and hash)',
    'lint (pyflakes 4.0.3, pinned by version and hash)',
]
RUNNING = [  # the steps that run code of the pushed commit
    'INV-010 replay',
    'real git file modes (every push)',
    "conformance candidate run (advisory; the base inputs with the head's governor files)",
    'G1 build',
    'unit_test',
    'integration_test',
    'property_test',
    BASE_NAME,
]
DETECT_SHA256 = 'f392afa148fdefc1338b47aa0ebb2e74c75f78b404408a49716828575d825ed1'
OUTPUT_LINES = [
    'def output(task, base):',
    "    if os.environ.get('GITHUB_OUTPUT'):",
    "        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='ascii') as handle:",
    "            handle.write('task=%s\\nbase=%s\\n' % (task, base))",
]
NO_TASK_LINES = [
    'def detect():',
    "    ahead = git('rev-list', 'HEAD', '--not', 'refs/remotes/origin/main').decode().split()",
    '    ids = set(trailer(x) for x in ahead) - {None}',
    '    if not ids:',
    "        json.dump({'task': None}, open('../task.json', 'w'))",
    "        open('../range-base.txt', 'w').write('')",
    "        output('none', '')",
]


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


def form_lines(text):
    """The lines of a step outside its run block, wherever they stand, with the indentation of its keys removed: its
    keys, their values and the entries of its env."""
    form = re.sub(r'(?m)^        run: \|\n(?:          .*\n|\n)*', '        run: |\n', text)
    return [ln[8:] for ln in form.split('\n') if ln.strip()]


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

    def test_its_two_values_come_from_the_outputs_of_detect_and_nothing_else_is_set(self):
        """TASK-371 AC1 (DEF-0162 point (v)): the lines outside the script are exactly these, so TASK and BASE_COMMIT are
        the two outputs of the step with the id g0, a fixed value such as none differs, and so does a further env key;
        the script begins with the lines that read the two, so no line before them gives one another value."""
        self.assertEqual(form_lines(step(BASE_NAME)), [
            'if: ${{ !cancelled() }}', 'working-directory: work', 'env:', '  TASK: ${{ steps.g0.outputs.task }}',
            '  BASE_COMMIT: ${{ steps.g0.outputs.base }}', 'timeout-minutes: 8', 'run: |'])
        self.assertEqual(code_lines(step(BASE_NAME))[:4], [
            'set -eu', 'if [ "${TASK:-}" = none ]; then echo "GOV-003 base tests: no task"; exit 0; fi',
            'BASE=${BASE_COMMIT:-}',
            'if [ "${#BASE}" != 40 ]; then echo "GOV-003 base tests: no base commit from G0 detect"; exit 1; fi'])


class DetectStep(unittest.TestCase):

    def test_it_has_the_id_g0_and_runs_detect(self):
        """TASK-371 AC2 (DEF-0162 point (v)): the lines outside the script are exactly these, with the id g0 that the
        base-tests step names and the one argument detect; no other step has that id; the last line of the script runs
        the function of that argument."""
        self.assertEqual(form_lines(step(DETECT_NAME)), [
            'id: g0', 'if: ${{ !cancelled() }}', 'working-directory: work', 'shell: python3 {0}', 'env:',
            '  AIEOS_ARGS: detect', 'run: |'])
        self.assertEqual([n for n, text in steps() if 'id: g0' in form_lines(text)], [DETECT_NAME])
        self.assertEqual(code_lines(step(DETECT_NAME))[-2:], [
            "    args = sys.argv[1:] or os.environ.get('AIEOS_ARGS', '').split()",
            "    sys.exit({'detect': detect, 'scope': scope}[args[0]]())"])

    def test_it_writes_none_only_without_a_task_and_else_the_task_and_its_base(self):
        """TASK-371 AC3 (DEF-0162 point (v)): one function writes the two outputs; it is called twice, with none and an
        empty base where no pushed commit outside main names a task, and at the end of detect with the task and the
        parent of its contract commit; those two names are bound once in detect. Last, the whole text of the step after the
        line of its name, comments included, has the SHA-256 DETECT_SHA256: any other change of it, in trailer(), in git()
        or by a second definition or binding of a name, differs too."""
        lines = [ln for ln in code_lines(step(DETECT_NAME)) if not ln.strip().startswith('#')]
        self.assertEqual(lines[lines.index(OUTPUT_LINES[0]):][:len(OUTPUT_LINES)], OUTPUT_LINES)
        self.assertEqual(sum('GITHUB_OUTPUT' in ln for ln in lines), 2)
        body = lines[lines.index('def detect():'):lines.index('def scope():')]
        self.assertEqual(body[:len(NO_TASK_LINES)], NO_TASK_LINES)
        self.assertEqual([ln.strip() for ln in lines if re.search(r'\boutput\b', ln)],
                         [OUTPUT_LINES[0], "output('none', '')", 'output(tid, parents[0])'])
        self.assertEqual(body[-2:], ['    output(tid, parents[0])', '    return 0'])
        self.assertEqual([ln.strip() for ln in body if re.search(r'\b(tid|parents)\s*=[^=]', ln)],
                         ['tid = ids.pop()', "parents = git('log', '-1', '--format=%P', c).decode().split()"])
        self.assertEqual(hashlib.sha256(step(DETECT_NAME).encode('utf-8')).hexdigest(), DETECT_SHA256)


class OrderOfTheSteps(unittest.TestCase):

    def test_the_steps_are_these_in_this_order(self):
        """TASK-371 AC4 (DEF-0162 point (v)): the workflow has one job, and its steps are exactly these in this order,
        each with a name: a step added, removed, renamed or moved differs, so no step that runs code of the pushed
        commit stands before one that only checks. After the line jobs: one line alone, that of the job, stands less than
        four spaces in, so a second job with a quoted name differs too; and no line outside comments that is less than six
        spaces in has the word defaults, a key that could give the steps another shell. The line steps: stands once
        with the first step right after it. The workflow holds no character but the line feed, those from space to tilde
        and the letter U+00E9, which one comment has: a lone carriage return or another line end, which these tests would not
        see as one, is refused. The job's condition, its other keys and the trigger of the workflow are not compared."""
        self.assertEqual(re.findall(r'[^\n -~\xe9]', workflow()), [])
        self.assertEqual(workflow().count('\n    steps:\n      - name: '), 1)
        self.assertEqual(re.findall(r'(?m)^ {0,3}[^ #\n].*$', workflow().partition('\njobs:\n')[2]), ['  checks:'])
        self.assertEqual([ln for ln in re.findall(r'(?m)^ {0,5}[^ #\n].*$', workflow()) if 'defaults' in ln], [])
        self.assertEqual([n for n, _ in steps()], CHECKING + RUNNING)
        self.assertEqual(len(re.findall(r'(?m)^      -', workflow())), len(CHECKING + RUNNING))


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
