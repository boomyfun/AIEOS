"""Unit tests of aieos_bootstrap.flow_limit (task TASK-269 AC1 to AC5; specification 2 revision 29 section 7, the key
deferred_flow). Git is a stand-in `run` passed as the seam argument (no real Git and no process); the one file a test
reads is the module's own source, by inspect.getsource, parsed with ast. Each test names its criterion
("TASK-269 AC1" to "TASK-269 AC5") in its own docstring."""

import ast
import inspect
import pathlib
import unittest

from aieos_bootstrap import claude_code_shell_allow as shell_allow, flow_limit

REPO = str(pathlib.Path(__file__).resolve().parents[2])
BASE = '1' * 40
TREE = '2' * 40
ATREE = '3' * 40
BLOB = '4' * 40
OTHER = '5' * 40
COMMIT = ('tree ' + TREE + '\nauthor a <a@b.c> 1 +0000\ncommitter a <a@b.c> 1 +0000\n\nmessage\n').encode('ascii')
DEFAULTS = (5, 0)
FINDING = ['deferred_flow: out of form']


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


class World:
    """A stand-in `run`: a commit whose tree holds (or not) a state folder holding (or not) the policy file."""

    def __init__(self, policy=b'', aieos=True, entry=True, override=None):
        root = ('040000 tree %s\t.aieos\n' % ATREE) if aieos else ('100644 blob %s\tREADME.md\n' % OTHER)
        state = ('100644 blob %s\tproject.yaml\n' % BLOB) if entry else ('100644 blob %s\tother.yaml\n' % OTHER)
        self.objects = {BASE: COMMIT, TREE: root.encode('ascii'), ATREE: state.encode('ascii'), BLOB: policy}
        self.override = override
        self.calls = []

    def __call__(self, repo, args, timeout=30):
        self.calls.append((repo, list(args), timeout))
        if self.override is not None:
            given = self.override(repo, args, timeout)
            if given is not None:
                return given
        return ok(self.objects[args[2]])


def key(batch='5', max_rise='0', top=()):
    return '\n'.join(list(top) + ['deferred_flow:', '  batch: ' + batch, '  max_rise: ' + max_rise]) + '\n'


def parsed(text):
    return flow_limit.parse_flow_limit(text)


def triple(out):
    return (out['result'], (out['batch'], out['max_rise']), list(out['findings']))


class TASK269Arguments(unittest.TestCase):
    def test_the_result_has_exactly_four_keys_and_nothing_raises(self):
        """TASK-269 AC1: both functions give a mapping with exactly result, batch, max_rise and findings; a text that is
        not a str gives error with both defaults and the one finding; a bad repo or base gives refused with both
        defaults and at least one finding, and no exception reaches the caller."""
        self.assertEqual(flow_limit.RESULT_KEYS, ('result', 'batch', 'max_rise', 'findings'))
        for text in (None, 5, b'deferred_flow:\n', ['deferred_flow:'], {}):
            with self.subTest(text=text):
                out = parsed(text)
                self.assertEqual(set(out), set(flow_limit.RESULT_KEYS))
                self.assertEqual(triple(out), ('error', DEFAULTS, FINDING))
        for repo, base in ((None, BASE), (REPO, None), (5, BASE), (REPO, 'x'), (REPO, '')):
            with self.subTest(repo=repo, base=base):
                out = flow_limit.read_flow_limit(repo, base, World())
                self.assertEqual(set(out), set(flow_limit.RESULT_KEYS))
                self.assertEqual((out['result'], (out['batch'], out['max_rise'])), ('refused', DEFAULTS))
                self.assertTrue(out['findings'])

    def test_a_seam_that_raises_gives_refused_and_no_exception(self):
        """TASK-269 AC1 and AC4: a run seam that raises gives refused, both defaults and the read's finding, and no
        out-of-form finding; the constants are those of specification 2."""
        def boom(repo, args, timeout):
            raise RuntimeError('x')

        out = flow_limit.read_flow_limit(REPO, BASE, World(override=boom))
        self.assertEqual(triple(out), ('refused', DEFAULTS, ['git: run raised RuntimeError']))
        self.assertEqual((flow_limit.DEFAULT_BATCH, flow_limit.DEFAULT_MAX_RISE), DEFAULTS)


class TASK269Form(unittest.TestCase):
    def test_the_fixed_form_is_read(self):
        """TASK-269 AC2: the key in the fixed form gives set with its two values and no finding, wherever the block
        stands among other top-level keys."""
        self.assertEqual(triple(parsed(key('7', '3'))), ('set', (7, 3), []))
        self.assertEqual(triple(parsed(key('7', '3', top=['policy_version: 1', 'adapters:', '  - adapter: x']))),
                         ('set', (7, 3), []))
        self.assertEqual(triple(parsed(key('7', '3') + 'other: 1\n')), ('set', (7, 3), []))

    def test_comment_and_blank_lines_are_skipped_inside_the_block(self):
        """TASK-269 AC2: a comment line (also one at column 0) and a blank line inside the block are skipped and do not
        end it."""
        text = 'deferred_flow:\n# a note\n  batch: 4\n\n  # another\n  max_rise: 2\n'
        self.assertEqual(triple(parsed(text)), ('set', (4, 2), []))

    def test_every_other_shape_is_out_of_form_with_one_finding(self):
        """TASK-269 AC2: a trailing space on the key line, an inline value, a second key line, a trailing comment or
        trailing spaces on a value, a wrong order, a missing, extra or unknown line, an empty block, and a CR or a tab
        in a block line each give error with both defaults and exactly the one finding."""
        cases = {
            'trailing space on the key': 'deferred_flow: \n  batch: 5\n  max_rise: 0\n',
            'inline value': 'deferred_flow: {batch: 5, max_rise: 0}\n',
            'second key': key() + key(),
            'trailing comment': 'deferred_flow:\n  batch: 5 # x\n  max_rise: 0\n',
            'trailing spaces': 'deferred_flow:\n  batch: 5 \n  max_rise: 0\n',
            'wrong order': 'deferred_flow:\n  max_rise: 0\n  batch: 5\n',
            'missing line': 'deferred_flow:\n  batch: 5\n',
            'extra line': key() + '  extra: 1\n',
            'unknown key': 'deferred_flow:\n  batch: 5\n  limit: 0\n',
            'repeated key': 'deferred_flow:\n  batch: 5\n  batch: 6\n',
            'empty block': 'deferred_flow:\nother: 1\n',
            'one space': 'deferred_flow:\n batch: 5\n max_rise: 0\n',
            'four spaces': 'deferred_flow:\n    batch: 5\n    max_rise: 0\n',
            'carriage return': 'deferred_flow:\n  batch: 5\r\n  max_rise: 0\n',
            'tab': 'deferred_flow:\n  batch:\t5\n  max_rise: 0\n',
            'non-ASCII': 'deferred_flow:\n  batch: 5\n  max_rise: 0\u00e9\n',
            'prefixed key': 'deferred_flow_x:\n  batch: 5\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                out = parsed(text)
                if name == 'prefixed key':
                    self.assertEqual(triple(out), ('default', DEFAULTS, []))
                else:
                    self.assertEqual(triple(out), ('error', DEFAULTS, FINDING))


class TASK269Ranges(unittest.TestCase):
    def test_the_bounds_are_accepted(self):
        """TASK-269 AC3: batch 1 and 1000 and max_rise 0 and 100000 are in range."""
        for batch, max_rise in (('1', '0'), ('1000', '100000'), ('5', '0')):
            with self.subTest(batch=batch, max_rise=max_rise):
                self.assertEqual(triple(parsed(key(batch, max_rise))), ('set', (int(batch), int(max_rise)), []))

    def test_out_of_range_and_out_of_form_numbers_give_error(self):
        """TASK-269 AC3: batch 0 and 1001, max_rise 100001, a sign, a leading zero, a point, a word such as true or
        false, a quoted value and a number of seven digits each give error with both defaults and the one finding."""
        bad = ('0', '1001', '-1', '+5', '05', '5.0', 'true', 'false', '"5"', "'5'", '', '1000000',
               '99999999999999999999')
        for value in bad:
            with self.subTest(batch=value):
                self.assertEqual(triple(parsed(key(value, '0'))), ('error', DEFAULTS, FINDING))
        for value in ('100001', '-1', '+0', '00', '1.5', 'true', 'false', '"0"', '', '1000000'):
            with self.subTest(max_rise=value):
                self.assertEqual(triple(parsed(key('5', value))), ('error', DEFAULTS, FINDING))


class TASK269Defaults(unittest.TestCase):
    def test_no_key_and_empty_text_give_the_defaults_and_no_finding(self):
        """TASK-269 AC4: a text with no deferred_flow line, an empty text and a text of other keys give default,
        batch 5, max_rise 0 and no finding."""
        for text in ('', '\n', 'policy_version: 1\n', '# deferred_flow:\n', 'adapters:\n  - adapter: x\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))

    def test_reading_at_a_base(self):
        """TASK-269 AC4: a policy blob with the key gives set; with no key gives default; no state folder or no policy
        file gives default with no finding; the reads are git cat-file calls only, on the repo given."""
        world = World(policy=key('9', '4').encode('utf-8'))
        out = flow_limit.read_flow_limit(REPO, BASE, world)
        self.assertEqual(triple(out), ('set', (9, 4), []))
        self.assertEqual([c[1] for c in world.calls], [['cat-file', '-p', o] for o in (BASE, TREE, ATREE, BLOB)])
        self.assertTrue(all(c[0] == REPO for c in world.calls))
        self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE, World(policy=b'policy_version: 1\n'))),
                         ('default', DEFAULTS, []))
        self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE, World(aieos=False))), ('default', DEFAULTS, []))
        self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE, World(entry=False))), ('default', DEFAULTS, []))

    def test_an_out_of_form_key_read_at_a_base_gives_the_one_finding(self):
        """TASK-269 AC4: a policy blob whose key is out of form gives error, both defaults and exactly the one
        finding."""
        out = flow_limit.read_flow_limit(REPO, BASE, World(policy=key('0', '0').encode('utf-8')))
        self.assertEqual(triple(out), ('error', DEFAULTS, FINDING))

    def test_a_refused_base_read_passes_its_findings_and_adds_none(self):
        """TASK-269 AC4: a git error gives refused, both defaults and exactly the read's finding (no out-of-form
        finding); a policy blob that is not UTF-8 is a refusal of the read too."""
        cases = (({'exit': 1, 'out': b'', 'err': b'', 'error': None}, ['git: exit 1']),
                 ({'exit': 0}, ['git: result shape']))
        for answer, findings in cases:
            with self.subTest(findings=findings):
                out = flow_limit.read_flow_limit(REPO, BASE, World(override=lambda r, a, t, x=answer: x))
                self.assertEqual(triple(out), ('refused', DEFAULTS, findings))
        out = flow_limit.read_flow_limit(REPO, BASE, World(policy=b'\xff\xfe'))
        self.assertEqual((out['result'], (out['batch'], out['max_rise'])), ('refused', DEFAULTS))
        self.assertTrue(out['findings'])
        self.assertNotIn(FINDING[0], out['findings'])

    def test_a_malformed_answer_of_the_read_gives_refused(self):
        """TASK-269 AC4: if the base read returned a shape that is not its documented one, the reader gives refused
        with both defaults and the finding "read: result shape"; if it raised,
        the finding names the exception's type."""
        original = shell_allow.read_policy_text
        try:
            for answer in (None, 'x', {'result': 'present'}, {'result': 'maybe', 'text': '', 'findings': []},
                           {'result': 'present', 'text': '', 'findings': 'x'}):
                shell_allow.read_policy_text = lambda repo, base, run=None, a=answer: a
                with self.subTest(answer=answer):
                    self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE)),
                                     ('refused', DEFAULTS, ['read: result shape']))

            def raising(repo, base, run=None):
                raise KeyError('x')

            shell_allow.read_policy_text = raising
            self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE)), ('refused', DEFAULTS, ['entry: KeyError']))
        finally:
            shell_allow.read_policy_text = original


class TASK269Purity(unittest.TestCase):
    def test_the_module_reads_no_file_starts_no_process_and_keeps_no_state(self):
        """TASK-269 AC5: the module imports exactly re and aieos_bootstrap.claude_code_shell_allow, names no builtin
        that opens a file, runs code or reads input, no module attribute that reads a clock, an environment or a
        process, and its grammar literal is the docstring's own text."""
        source = inspect.getsource(flow_limit)
        tree = ast.parse(source)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.update('%s.%s' % (node.module, alias.name) for alias in node.names)
        self.assertEqual(imports, {'re', 'aieos_bootstrap.claude_code_shell_allow'})
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        for forbidden in ('open', 'exec', 'eval', 'compile', '__import__', 'input', 'print', 'globals', 'getattr'):
            self.assertNotIn(forbidden, names)
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for forbidden in ('open', 'environ', 'getenv', 'time', 'now', 'system', 'popen', 'run', 'Popen', 'read_text'):
            self.assertNotIn(forbidden, attrs)
        doc = flow_limit.__doc__
        self.assertIn(flow_limit.FLOW_GRAMMAR, doc)


if __name__ == '__main__':
    unittest.main()
