"""Integration tests of the text of the step "conformance set hash (every push)" of the workflow
.github/workflows/aieos-checks.yml (tasks TASK-222, DEF-0169, and TASK-247, DEF-0184). They compare text only:
they do not show that the step runs or refuses on GitHub; that rests on the trial of the unchanged block and on the
reading of the exact diff (DM A66). Each test names its criteria in its own docstring."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'conformance set hash (every push)'
BEFORE = 'OPS-002 owner-kept paths'
AFTER = 'INV-010 replay'

CODE = r"""import hashlib
import json
import os
import re
import subprocess
SCENARIOS = 'docs/pre-genesis/conformance-scenarios-initial.md'
SET = 'tests/conformance/set.py'
FIRST = b"DATA = r'''"
LAST = b"'''\n"
BOM = b'\xef\xbb\xbf'
def fail(why):
    print('::error::conformance set hash: ' + why)
    raise SystemExit(1)
def blob(commit, path):
    done = subprocess.run(['git', 'cat-file', 'blob', commit + ':' + path], capture_output=True)
    if done.returncode != 0:
        fail('%s is not in the pushed commit' % path)
    return done.stdout
def pairs(items):
    out = dict(items)
    if len(out) != len(items):
        fail('%s holds a duplicate key' % SET)
    return out
def not_integer(text):
    fail('%s holds a number that is not an integer: %s' % (SET, text))
def canon(value, indent=0):
    pad = ' ' * (indent + 2)
    if isinstance(value, dict):
        if not value:
            return '{}'
        items = (pad + canon(k) + ': ' + canon(value[k], indent + 2) for k in sorted(value))
        return '{\n' + ',\n'.join(items) + '\n' + ' ' * indent + '}'
    if isinstance(value, list):
        if not value:
            return '[]'
        return '[\n' + ',\n'.join(pad + canon(x, indent + 2) for x in value) + '\n' + ' ' * indent + ']'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if value is None:
        return 'null'
    if isinstance(value, int):
        return str(value)
    out = []
    for ch in value:
        if ch in '"\\':
            out.append('\\' + ch)
        elif ord(ch) < 0x20:
            out.append('\\u%04x' % ord(ch))
        else:
            out.append(ch)
    return '"' + ''.join(out) + '"'
head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
if not head or head != os.environ.get('GITHUB_SHA'):
    fail('the checkout is not the pushed commit')
data = blob(head, SET)
if not (len(data) >= len(FIRST) + len(LAST) and data.startswith(FIRST) and data.endswith(LAST)):
    fail('%s is not in the wrapped form' % SET)
text = data[len(FIRST):-len(LAST)]
if b"'''" in text:
    fail("%s holds ''' inside its data" % SET)
if text.startswith(BOM) or b'\r' in text:
    fail('%s holds a byte-order mark or a CR byte' % SET)
try:
    decoded = text.decode('utf-8')
    value = json.loads(decoded, object_pairs_hook=pairs, parse_float=not_integer, parse_constant=not_integer)
except ValueError:
    fail('%s does not hold UTF-8 JSON' % SET)
if canon(value) + '\n' != decoded:
    fail('%s is not in the canonical form' % SET)
bound = value.get('scenario_set_file_hash') if isinstance(value, dict) else None
if not (isinstance(bound, str) and re.fullmatch('[0-9a-f]{64}', bound)):
    fail('%s holds no scenario_set_file_hash of 64 lowercase hex digits' % SET)
got = hashlib.sha256(blob(head, SCENARIOS)).hexdigest()
if got != bound:
    fail('%s has SHA-256 %s, the set binds %s' % (SCENARIOS, got, bound))
print('conformance set hash: equal, ' + got)"""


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
    """The lines of the step's run block without the block's own indentation, blank lines and comment lines left out."""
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
        """TASK-222 AC2: the step imports hashlib, json, os, re and subprocess and nothing else, and names nothing
        of the package under test."""
        imports = [ln for ln in code_lines() if ln.lstrip().startswith(('import ', 'from '))]
        self.assertEqual(imports, ['import hashlib', 'import json', 'import os', 'import re', 'import subprocess'])
        self.assertNotIn('aieos', '\n'.join(code_lines()))

    def test_its_code_is_exactly_the_reviewed_code(self):
        """TASK-247 AC1: every code line of the block, with its nesting, is the reviewed one: no line is changed, added,
        removed or moved."""
        self.assertEqual(code_lines(), CODE.split('\n'))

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
        """TASK-222 AC1, TASK-247 AC1: outside canon, the line after every `if` and after `except` of the block calls
        fail, and fail prints one ::error line and raises SystemExit(1)."""
        block = code_lines()
        start = block.index('def canon(value, indent=0):')
        end = next(i for i in range(start + 1, len(block)) if not block[i].startswith(' '))
        lines = [ln.strip() for ln in block[:start] + block[end:]]
        guards = [i for i, ln in enumerate(lines) if ln.startswith(('if ', 'except '))]
        self.assertEqual(len(guards), 10)
        for i in guards:
            with self.subTest(guard=lines[i]):
                self.assertTrue(lines[i + 1].startswith('fail('), lines[i + 1])
        at = block.index('def fail(why):')
        self.assertEqual(block[at + 1:at + 3],
                         ["    print('::error::conformance set hash: ' + why)", '    raise SystemExit(1)'])


if __name__ == '__main__':
    unittest.main()
