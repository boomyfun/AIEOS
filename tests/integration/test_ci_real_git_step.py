"""Integration tests of the text of the step "real git file modes (every push)" of the workflow
.github/workflows/aieos-checks.yml (task TASK-251, DEF-0166 point 3). They compare text only: they do not show
that the step runs or refuses on GitHub; that rests on the trial of the unchanged block and on the reading of the
exact diff (DM A66). Each test names its criteria in its own docstring."""

import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
NAME = 'real git file modes (every push)'
BEFORE = 'INV-010 replay'
AFTER = 'conformance candidate run (advisory; the base inputs with the head\'s governor files)'

CODE = r"""import os
import subprocess
import sys
import tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
from aieos_bootstrap import evaluation
from aieos_bootstrap import gitread
ENV = dict(os.environ, GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
WHO = b'author A <a> 1700000000 +0000\ncommitter A <a> 1700000000 +0000\n\nstep\n'
FOLDER = b'40000'
NOT_REGULAR = "the path %r of commit %s is not a regular file on the new side (mode %s)"
NOT_A_TREE = "object %s is read as a tree but its type is %r"
passed = []
def fail(why):
    print('::error::real git file modes: ' + why)
    raise SystemExit(1)
def git(repo, args, data=b''):
    done = subprocess.run(['git', '-C', repo] + args, input=data, capture_output=True, env=ENV)
    if done.returncode != 0:
        fail('git %s ended with %d' % (args[0], done.returncode))
    return done.stdout
def put(repo, kind, data):
    out = git(repo, ['hash-object', '-w', '--literally', '-t', kind, '--stdin'], data)
    return out.decode('ascii').strip()
def tree(repo, entries):
    ordered = sorted(entries, key=lambda e: e[1] + (b'/' if e[0] == FOLDER else b''))
    data = b''.join(mode + b' ' + name + b'\0' + bytes.fromhex(ident) for mode, name, ident in ordered)
    return put(repo, 'tree', data)
def commit(repo, root, parent=None):
    head = b'tree ' + root.encode('ascii') + b'\n'
    if parent is not None:
        head += b'parent ' + parent.encode('ascii') + b'\n'
    return put(repo, 'commit', head + WHO)
def check(repo, case, head, want_paths=None, want_words=None):
    try:
        got = evaluation._changed_paths(gitread.run, repo, [head])
    except evaluation._Stop as stop:
        text = ' '.join(stop.findings)
        if want_words is None or stop.reason != 'git' or want_words not in text:
            fail('%s: refused (%s): %s' % (case, stop.reason, text))
    else:
        if got != want_paths:
            fail('%s: listed %r' % (case, got))
    passed.append(case)
with tempfile.TemporaryDirectory() as repo:
    git(repo, ['init', '-q'])
    blob = put(repo, 'blob', b'x\n')
    odd = (b'100644', b'\xff\xfe', blob)
    base = commit(repo, tree(repo, [odd]))
    inner = tree(repo, [(b'100644', b'f', blob)])
    names = ['a b', 'back\\slash', 'café', 'quo"te', 'tab\tname']
    plain = [(b'100644', name.encode('utf-8'), blob) for name in names] + [(FOLDER, b'dir', inner), odd]
    check(repo, 'names that git quotes, and a folder', commit(repo, tree(repo, plain), base),
          want_paths=sorted(names + ['dir/f']))
    link = commit(repo, tree(repo, [(b'120000', b'link', blob), odd]), base)
    check(repo, 'a symlink', link, want_words=NOT_REGULAR % ('link', link, '120000'))
    sub = commit(repo, tree(repo, [(b'160000', b'sub', base), odd]), base)
    check(repo, 'a gitlink', sub, want_words=NOT_REGULAR % ('sub', sub, '160000'))
    other = commit(repo, inner)
    if git(repo, ['cat-file', 'tree', other]) != git(repo, ['cat-file', 'tree', inner]):
        fail('git no longer follows a commit id when it is asked for a tree')
    named = commit(repo, tree(repo, [(FOLDER, b'dir', other), odd]), base)
    check(repo, 'a folder entry that names a commit', named, want_words=NOT_A_TREE % (other, b'commit\n'))
    about = b'\ntype commit\ntag t\ntagger A <a> 1700000000 +0000\n\nt\n'
    tag = put(repo, 'tag', b'object ' + other.encode('ascii') + about)
    tagged = commit(repo, tree(repo, [(FOLDER, b'dir', tag), odd]), base)
    check(repo, 'a folder entry that names a tag', tagged, want_words=NOT_A_TREE % (tag, b'tag\n'))
if len(passed) != 5:
    fail('%d cases ran, not 5' % len(passed))
print('real git file modes: 5 cases as expected')"""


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


class RealGitStep(unittest.TestCase):

    def test_it_stands_once_between_the_replay_step_and_the_scope_step(self):
        """TASK-251 AC1: the step stands once, directly after the replay step and directly before the candidate run, and so
        after the step that compares the evaluator lists."""
        names = [n for n, _ in steps()]
        self.assertEqual(names.count(NAME), 1)
        i = names.index(NAME)
        self.assertEqual((names[i - 1], names[i + 1]), (BEFORE, AFTER))
        self.assertLess(names.index('GOV-003 evaluator lists equal'), i)

    def test_it_has_no_condition_and_ignores_no_failure(self):
        """TASK-251 AC1: the step's keys are working-directory, shell and run."""
        self.assertEqual(re.findall(r'(?m)^        ([A-Za-z_-]+):', step_text()), ['working-directory', 'shell', 'run'])
        self.assertIn('        working-directory: work\n', step_text())
        self.assertIn('        shell: python3 {0}\n', step_text())

    def test_its_code_is_exactly_the_reviewed_code(self):
        """TASK-251 AC2: every code line of the block, with its nesting, is the reviewed one."""
        self.assertEqual(code_lines(), CODE.split('\n'))

    def test_its_imports_are_the_named_ones(self):
        """TASK-251 AC2: the step imports four standard modules and the two modules under test, and nothing else."""
        imports = [ln for ln in code_lines() if ln.lstrip().startswith(('import ', 'from '))]
        self.assertEqual(imports, ['import os', 'import subprocess', 'import sys', 'import tempfile',
                                   'from aieos_bootstrap import evaluation', 'from aieos_bootstrap import gitread'])


if __name__ == '__main__':
    unittest.main()
