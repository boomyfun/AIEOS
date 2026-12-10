"""Unit tests of aieos_bootstrap.flow_limit (tasks TASK-269 AC1 to AC5, TASK-270 AC1 to AC5, TASK-272 AC1 to AC5 and
TASK-274 AC1 to AC5; specification 2 revision 30 section 7, the key deferred_flow). Git is a stand-in `run` passed as
the seam argument (no real Git and no process); the one file a test reads is the module's own source, found by
flow_limit.__file__ and parsed with ast. Each test names its criterion ("TASK-269 AC1" to "TASK-269 AC5", "TASK-270
AC1" to "TASK-270 AC5", "TASK-272 AC1" to "TASK-272 AC5", "TASK-274 AC1" to "TASK-274 AC5") in its own docstring."""

import ast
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
NBSP = '\u00a0'
IDEOGRAPHIC = '\u3000'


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


def read_answering(answer):
    """read_flow_limit when claude_code_shell_allow.read_policy_text answers `answer` (restored in every case)."""
    original = shell_allow.read_policy_text
    shell_allow.read_policy_text = lambda repo, base, run=None: answer
    try:
        return flow_limit.read_flow_limit(REPO, BASE)
    finally:
        shell_allow.read_policy_text = original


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
        """TASK-269 AC2: each of these texts gives error with both defaults and exactly the one finding, except the
        prefixed key, which is another key and gives default: a trailing space on the key line, an inline value, a
        second key line, a trailing comment or trailing spaces on a value, a wrong order, a missing, extra, repeated or
        unknown line, an empty block, one space or four spaces of indent, a CR, a tab or a character outside printable
        ASCII in a block line."""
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
        with both defaults and the finding "read: result shape"; if it raised, the finding names the exception's
        type."""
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


def constant_value(node):
    """True for a constant, a tuple of constants or re.compile of constants: the only values a module-level
    assignment of flow_limit may hold."""
    if isinstance(node, ast.Constant):
        return True
    if isinstance(node, ast.Tuple):
        return all(isinstance(e, ast.Constant) for e in node.elts)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'compile':
        return (isinstance(node.func.value, ast.Name) and node.func.value.id == 're'
                and all(isinstance(a, ast.Constant) for a in node.args) and not node.keywords)
    return False


class TASK269Purity(unittest.TestCase):
    def test_the_module_reads_no_file_starts_no_process_and_keeps_no_state(self):
        """TASK-269 AC5 and TASK-270 AC5: the source of the module (found by flow_limit.__file__) imports exactly re and
        aieos_bootstrap.claude_code_shell_allow; holds no global or nonlocal statement; has at module level only its
        docstring, imports, assignments of constants (a tuple of constants or re.compile of constants included) and
        defs; names none of the builtins and none of the attributes of the two lists below (a denylist: it names only
        the names of those two lists and is not a proof of purity; a name or an attribute that is not in them passes,
        for example attribute stores, mutable defaults, __builtins__, __class__, __globals__, a frame or code
        attribute, reaching through the imported module, time_ns, process_time, utcnow or urandom); and its grammar
        literal is the docstring's own text (read with ast.get_docstring, so that python -OO does not matter); the
        denylist is TASK-272 AC5 and is not widened by TASK-274."""
        source = pathlib.Path(flow_limit.__file__).read_text(encoding='utf-8')
        tree = ast.parse(source)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.update('%s.%s' % (node.module, alias.name) for alias in node.names)
        self.assertEqual(imports, {'re', 'aieos_bootstrap.claude_code_shell_allow'})
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, (ast.Global, ast.Nonlocal))])
        for index, node in enumerate(tree.body):
            docstring = index == 0 and isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            assignment = (isinstance(node, ast.Assign) and len(node.targets) == 1
                          and isinstance(node.targets[0], ast.Name) and constant_value(node.value))
            if not (docstring or assignment or isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef))):
                self.fail('module level statement at line %d' % node.lineno)
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        for forbidden in ('open', 'exec', 'eval', 'compile', '__import__', 'input', 'print', 'globals', 'getattr',
                          'setattr', 'delattr', 'vars', 'locals', 'dir', 'breakpoint', 'exit', 'quit'):
            self.assertNotIn(forbidden, names)
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for forbidden in ('open', 'environ', 'getenv', 'time', 'now', 'system', 'popen', 'run', 'Popen', 'read_text',
                          'read_bytes', 'getcwd', 'listdir', 'scandir', 'walk', 'getpid', 'check_output', 'check_call',
                          'call', 'getoutput', 'write_text', 'write_bytes', 'unlink', 'remove', 'monotonic',
                          'perf_counter', 'today', '__dict__'):
            self.assertNotIn(forbidden, attrs)
        doc = ast.get_docstring(tree, clean=False)
        self.assertEqual(doc.split('GRAMMAR BEGIN\n', 1)[1].split('\nGRAMMAR END', 1)[0], flow_limit.FLOW_GRAMMAR)

    def test_no_result_is_shared_between_calls(self):
        """TASK-270 AC5 and TASK-272 AC4: the functions keep no state: a result that is changed does not change the
        next result, for a set, an error, a default and a refused result alike."""
        first = parsed(key())
        first['findings'].append('x')
        first['batch'] = 99
        second = parsed(key())
        self.assertIsNot(first, second)
        self.assertEqual(triple(second), ('set', DEFAULTS, []))
        bad = parsed(None)
        bad['findings'].append('x')
        self.assertEqual(triple(parsed(None)), ('error', DEFAULTS, FINDING))
        default = parsed('')
        default['findings'].append('x')
        default['batch'] = 99
        self.assertEqual(triple(parsed('')), ('default', DEFAULTS, []))
        self.assertIsNot(parsed(''), parsed(''))
        refused = read_answering({'result': 'refused', 'text': '', 'findings': ['a']})
        refused['findings'].append('x')
        self.assertEqual(triple(read_answering({'result': 'refused', 'text': '', 'findings': ['a']})),
                         ('refused', DEFAULTS, ['a']))


class TASK270Shape(unittest.TestCase):
    def test_a_present_answer_needs_a_str_text_and_exactly_three_keys(self):
        """TASK-270 AC1: a present answer with no text, with a text that is not a str, or with a fourth key gives
        refused, both defaults and the one finding "read: result shape", and a good present answer is read."""
        refused = ('refused', DEFAULTS, ['read: result shape'])
        answers = ({'result': 'present', 'findings': []},
                   {'result': 'present', 'text': 5, 'findings': []},
                   {'result': 'present', 'text': b'deferred_flow:\n', 'findings': []},
                   {'result': 'present', 'text': None, 'findings': []},
                   {'result': 'present', 'text': '', 'findings': [], 'extra': 1})
        for answer in answers:
            with self.subTest(answer=answer):
                self.assertEqual(triple(read_answering(answer)), refused)
        good = {'result': 'present', 'text': key('9', '4'), 'findings': []}
        self.assertEqual(triple(read_answering(good)), ('set', (9, 4), []))

    def test_absent_and_refused_answers_keep_the_exact_key_set(self):
        """TASK-270 AC1: the exact key set holds for the absent and the refused answers too: a fourth key gives refused
        with "read: result shape"; the good answers give default and the read's own findings."""
        refused = ('refused', DEFAULTS, ['read: result shape'])
        self.assertEqual(triple(read_answering({'result': 'absent', 'text': '', 'findings': [], 'x': 1})), refused)
        self.assertEqual(triple(read_answering({'result': 'refused', 'text': '', 'findings': ['a'], 'x': 1})), refused)
        self.assertEqual(triple(read_answering({'result': 'absent', 'text': '', 'findings': []})),
                         ('default', DEFAULTS, []))
        got = read_answering({'result': 'refused', 'text': '', 'findings': ['bytes: control character']})
        self.assertEqual(triple(got), ('refused', DEFAULTS, ['bytes: control character']))

    def test_the_findings_of_a_refused_read(self):
        """TASK-270 AC4: a refused answer with no findings gives "read: refused"; with findings that are not all str
        the str ones are kept; a read that raises gives "entry: <type name>"; the out-of-form finding is never
        added."""
        self.assertEqual(triple(read_answering({'result': 'refused', 'text': '', 'findings': []})),
                         ('refused', DEFAULTS, ['read: refused']))
        self.assertEqual(triple(read_answering({'result': 'refused', 'text': '', 'findings': [5, 'a', None, 'b']})),
                         ('refused', DEFAULTS, ['a', 'b']))
        self.assertEqual(triple(read_answering({'result': 'refused', 'text': '', 'findings': [5, None]})),
                         ('refused', DEFAULTS, ['read: refused']))
        original = shell_allow.read_policy_text

        def raising(repo, base, run=None):
            raise KeyError('x')

        shell_allow.read_policy_text = raising
        try:
            self.assertEqual(triple(flow_limit.read_flow_limit(REPO, BASE)), ('refused', DEFAULTS, ['entry: KeyError']))
        finally:
            shell_allow.read_policy_text = original


class TASK270Forms(unittest.TestCase):
    def test_the_other_forms_of_the_key_are_out_of_form(self):
        """TASK-270 AC2: a line that names the key (g7) and is not the one exact key line gives error with both
        defaults and the one finding: a space before the colon, a quoted key, an indented key, a key led by a
        no-break space, a key line with a CR, a key with no colon, a nested key, a key inside a block scalar of another
        key and a line "  deferred_flow: 1" after a good block (the case 'after a good block')."""
        tail = '  batch: 7\n  max_rise: 0\n'
        cases = {
            'space before the colon': 'deferred_flow :\n' + tail,
            'double quotes': '"deferred_flow":\n' + tail,
            'single quotes': "'deferred_flow':\n" + tail,
            'indented': ' deferred_flow:\n' + tail,
            'led by a no-break space': NBSP + 'deferred_flow:\n' + tail,
            'carriage return': 'deferred_flow:\r\n' + tail,
            'no colon': 'deferred_flow\n' + tail,
            'nested': 'other:\n  deferred_flow:\n' + tail,
            'inside a block scalar': 'note: |\n  deferred_flow: 1\n',
            'after a good block': key() + '  deferred_flow: 1\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))

    def test_other_keys_and_comments_are_not_the_key(self):
        """TASK-270 AC2: a list item, a key that only starts or ends with the name, a comment line and a value that is
        the name ('x: deferred_flow') do not name the key: default with no finding."""
        for text in ('- deferred_flow:\n', 'deferred_flow_x:\n  batch: 5\n', 'my_deferred_flow:\n',
                     '# deferred_flow :\n', '  # "deferred_flow":\n', 'x: deferred_flow\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))

    def test_the_whitespace_rule(self):
        """TASK-270 AC3 and TASK-272 AC2: only ASCII spaces make a blank or a comment line; any other whitespace
        character is a line of its own: after the key line and before the next top-level line it belongs to the block
        and gives error (before batch, between the values and after a complete block alike), after another top-level
        key it is ignored (set), and with no key it changes nothing (default); a CR-only line and a tab-only line
        inside the block give error. The cases 'ideographic space line before batch', 'no-break space comment line' and
        'tab inside a block line' (a line of two spaces and a tab) are named by their labels; only the cases after a
        complete block give set under the old rule that ended the block at a whitespace-led line."""
        tail = '  batch: 5\n  max_rise: 0\n'
        errors = {
            'no-break space line before batch': 'deferred_flow:\n' + NBSP + '\n' + tail,
            'ideographic space line before batch': 'deferred_flow:\n' + IDEOGRAPHIC + '\n' + tail,
            'no-break space line between the values': 'deferred_flow:\n  batch: 5\n' + NBSP + '\n  max_rise: 0\n',
            'no-break space comment line': 'deferred_flow:\n' + NBSP + '# x\n' + tail,
            'carriage return line': 'deferred_flow:\n\r\n' + tail,
            'tab line': 'deferred_flow:\n\t\n' + tail,
            'tab inside a block line': 'deferred_flow:\n  \t\n' + tail,
            'no-break space line after a complete block': key() + NBSP + '\n',
            'ideographic space line after a complete block': key() + IDEOGRAPHIC + '\n',
            'tab line after a complete block': key() + '\t\n',
            'control character U+001F line after a complete block': key() + '\x1f\n',
            'third block line behind a no-break space line': key() + NBSP + '\n  x: 1\n',
        }
        for name, text in errors.items():
            with self.subTest(name=name):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))
        self.assertEqual(triple(parsed(key() + 'other: 1\n' + NBSP + '\n')), ('set', DEFAULTS, []))
        self.assertEqual(triple(parsed('policy_version: 1\n' + NBSP + '\n')), ('default', DEFAULTS, []))
        skipped = 'deferred_flow:\n   \n  # c\n  batch: 4\n    \n  max_rise: 2\n'
        self.assertEqual(triple(parsed(skipped)), ('set', (4, 2), []))


class TASK272Silent(unittest.TestCase):
    def test_the_yaml_forms_of_the_key_that_a_line_rule_sees_give_error(self):
        """TASK-272 AC1: a complex key, a tag, an anchor, a quoted key with an escape, a flow map led by the key or
        holding it after another entry on a line led by '{', a zero-width character inside the name (top level and
        indented), a letter outside ASCII at top level, a second document, the key after a document marker and the key
        on a marker line each give error with both defaults and the one finding."""
        tail = '  batch: 7\n  max_rise: 0\n'
        cases = {
            'complex key': '? deferred_flow\n: x\n' + tail,
            'complex key with quotes': '? "deferred_flow"\n' + tail,
            'tag': '!!str deferred_flow:\n' + tail,
            'anchor': '&a deferred_flow:\n' + tail,
            'escape in a double-quoted key': '"deferred\\x5fflow":\n' + tail,
            'flow map led by the key': '{deferred_flow: {batch: 7, max_rise: 0}}\n',
            'flow map opened alone': '{deferred_flow:\n' + tail,
            'flow map with the key after another entry': '{a: 1, deferred_flow: {batch: 7, max_rise: 0}}\n',
            'flow map on a marker line': '--- {deferred_flow: {batch: 7, max_rise: 0}}\n',
            'complex key on a marker line': '--- ? deferred_flow\n: x\n',
            'zero-width space at top level': 'deferred\u200b_flow:\n' + tail,
            'zero-width space indented': 'other:\n  deferred\u200b_flow: 1\n',
            'cyrillic look-alike at top level': 'deferred_fl\u043ew:\n' + tail,
            'key after a marker that is not first': 'policy_version: 1\n---\n' + key(),
            'key in a later document': '---\nx: 1\n---\n' + key(),
            'key before a marker': key() + '---\nx: 1\n',
            'marker with a comment': 'x: 1\n--- # two\n' + key(),
            'end marker': 'x: 1\n...\n' + key(),
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))

    def test_a_first_marker_and_other_keys_change_nothing(self):
        """TASK-272 AC1 and AC3: a document marker as the first line (also after comment and blank lines) changes
        nothing: set for a good key, default for none; other keys that look like the name stay default; a text with a
        marker and no key line is default."""
        self.assertEqual(triple(parsed('---\n' + key('7', '3'))), ('set', (7, 3), []))
        self.assertEqual(triple(parsed('# c\n\n--- \n' + key('7', '3'))), ('set', (7, 3), []))
        self.assertEqual(triple(parsed('---\nx: 1\n---\ny: 2\n')), ('default', DEFAULTS, []))
        for text in ('- deferred_flow:\n', 'deferred_flow_x:\n', 'my_deferred_flow:\n', 'x: deferred_flow\n',
                     'x: "a\\b"\n', '? other\n', '!!str other:\n', '&a other:\n', '{other: 1}\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))

    def test_the_forms_that_a_line_rule_cannot_see_stay_default(self):
        """TASK-272 AC1: the limits of the module are as stated: a key after another entry on a later line of a flow
        map written over several lines, a key after a verbatim tag that holds a colon, a look-alike letter in an
        indented key, and a key spelled through an alias are not seen and give default (a YAML reader may take the key
        there; the finding is advisory)."""
        for text in ('{a: 1,\n b: 2, deferred_flow: {batch: 7, max_rise: 0}}\n',
                     '!<tag:yaml.org,2002:str> deferred_flow:\n  batch: 7\n  max_rise: 0\n',
                     'other:\n  deferred_fl\u043ew: 1\n', 'a: &x deferred_flow\n*x : 1\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))


class TASK272Names(unittest.TestCase):
    def test_whitespace_and_quotes_inside_the_name_are_removed(self):
        """TASK-272 AC3 (limit (c) kept as stated): a key whose name holds a space or a quote inside it, or a space
        or a quote around it, names the key and gives error: the removal of whitespace and quotes pinned."""
        tail = '  batch: 7\n  max_rise: 0\n'
        for head in ('deferred _flow:', 'deferred_ flow:', '" deferred_flow":', "'deferred_flow ':", 'deferred"_flow":',
                     'd e f e r r e d _ f l o w:', "deferred_flow  :"):
            with self.subTest(head=head):
                self.assertEqual(triple(parsed(head + '\n' + tail)), ('error', DEFAULTS, FINDING))

    def test_a_plain_scalar_continuation_line_is_a_false_finding_and_nothing_else(self):
        """TASK-272 AC3: a plain-scalar continuation line that holds the name before a colon gives error with the
        defaults (a false finding, stated as a limit), and a continuation line that does not hold it changes nothing."""
        self.assertEqual(triple(parsed('note: a long\n  deferred_flow: more text\n')), ('error', DEFAULTS, FINDING))
        self.assertEqual(triple(parsed('note: a long\n  text: more\n')), ('default', DEFAULTS, []))

    def test_the_stated_false_findings(self):
        """TASK-272 AC3: the false findings stated as limits give error with both defaults and the one finding: a
        top-level key with a character outside ASCII, a double-quoted key with a backslash, a line led by '{'
        that holds the name inside a longer word, and a document marker after a complete block."""
        for text in ('café: 1\n', '"a\\tb": 1\n', '{a: my_deferred_flow_x}\n', key() + '...\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))


class TASK272Read(unittest.TestCase):
    def test_the_result_of_the_read_must_be_a_str_of_the_three(self):
        """TASK-272 AC4: an answer whose result is not a str but compares equal to one of the three gives refused with
        both defaults and the one finding "read: result shape", for present, absent and refused alike."""
        class Equal:
            def __init__(self, other):
                self.other = other

            def __eq__(self, other):
                return other == self.other

            __hash__ = None

        for value in ('present', 'absent', 'refused'):
            with self.subTest(value=value):
                answer = {'result': Equal(value), 'text': key(), 'findings': ['a']}
                self.assertEqual(triple(read_answering(answer)), ('refused', DEFAULTS, ['read: result shape']))

    def test_the_types_of_text_and_findings_of_an_absent_and_a_refused_answer(self):
        """TASK-272 AC4: an absent or a refused answer whose text is not a str, or whose findings are not a list,
        gives refused with both defaults and "read: result shape"; the good absent answer gives default."""
        refused = ('refused', DEFAULTS, ['read: result shape'])
        for result in ('absent', 'refused'):
            for bad in ({'text': 5, 'findings': []}, {'text': None, 'findings': []}, {'text': '', 'findings': 'x'},
                        {'text': '', 'findings': ('a',)}, {'text': b'', 'findings': []}):
                with self.subTest(result=result, bad=bad):
                    self.assertEqual(triple(read_answering(dict(bad, result=result))), refused)
        self.assertEqual(triple(read_answering({'result': 'absent', 'text': '', 'findings': []})),
                         ('default', DEFAULTS, []))

    def test_a_refused_answer_whose_text_names_the_key_out_of_form(self):
        """TASK-272 AC4: the text of a refused or an absent answer is never read: a refused answer whose text names
        the key out of form gives refused with its own finding and not the out-of-form finding; an absent answer with
        such a text gives default."""
        text = 'deferred_flow:\n  batch: 0\n  max_rise: 0\n'
        got = read_answering({'result': 'refused', 'text': text, 'findings': ['a']})
        self.assertEqual(triple(got), ('refused', DEFAULTS, ['a']))
        self.assertEqual(triple(read_answering({'result': 'absent', 'text': text, 'findings': []})),
                         ('default', DEFAULTS, []))

    def test_a_present_answer_is_read_whole_when_it_holds_the_new_forms(self):
        """TASK-272 AC1 and AC4: a present answer whose text holds a silent form gives error with both defaults and
        the one finding, and one with a good key behind a first marker gives set."""
        self.assertEqual(triple(read_answering({'result': 'present', 'text': '? deferred_flow\n', 'findings': []})),
                         ('error', DEFAULTS, FINDING))
        self.assertEqual(triple(read_answering({'result': 'present', 'text': '---\n' + key('8', '2'),
                                                'findings': []})), ('set', (8, 2), []))


class TASK274Marker(unittest.TestCase):
    def test_the_text_after_a_marker_is_not_a_top_level_line(self):
        """TASK-274 AC1 (DEF-0206 (d1); (g6) and (g7)): the clause of (g7) for a top-level line that holds a character
        outside ASCII does not apply to the text after a document marker: it gives default with no finding, as a bare
        marker does, and a good key after such a marker gives set; the old reading gave error."""
        for text in ('--- café\n', '... café\n', '--- deferred_flоw:\n', '---\n', '...\n', '--- \n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))
        for text in ('--- café\n', '--- deferred_flоw:\n'):
            with self.subTest(text=text, block=True):
                self.assertEqual(triple(parsed(text + key('7', '3'))), ('set', (7, 3), []))

    def test_the_clauses_that_name_the_key_still_apply_after_a_marker(self):
        """TASK-274 AC1: the clauses of (g7) that name the key, the brace clause and the double-quote clause with a
        backslash still apply to the text after a marker and give error with both defaults and the one finding, so
        the escape spelling of the key on a marker line is seen; `--- "a\\tb"` and `--- {a: my_deferred_flow_x}` are
        stated false findings (limit (c))."""
        for text in ('--- deferred_flow:\n', '... deferred_flow:\n', '--- {deferred_flow: 1}\n',
                     '--- "deferred\\x5fflow":\n', '--- "a\\tb"\n', '--- {a: my_deferred_flow_x}\n',
                     '--- ? deferred_flow\n', '--- !!str deferred_flow:\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))


class TASK274Silent(unittest.TestCase):
    def test_the_named_silent_forms_give_default(self):
        """TASK-274 AC2 (DEF-0206 (d2)): the forms that (g7) does not name stay silent and give default with no
        finding (the finding is advisory): an anchor or a tag before a flow map (also after a marker), an anchor or a
        shorthand tag that holds a colon, a complex key with a trailing comment, a double-quoted escape spelling that
        does not begin the line, a marker followed by a tab (direct call), a merge key, a key nested in a flow map
        after another key and a key given through an alias."""
        tail = '  batch: 7\n  max_rise: 0\n'
        cases = {
            'anchor before a flow map': '&a {deferred_flow: 1}\n',
            'tag before a flow map': '!!map {deferred_flow: 1}\n',
            'anchor before a flow map on a marker line': '--- &a {deferred_flow: 1}\n',
            'tag before a flow map on a marker line': '--- !!map {deferred_flow: 1}\n',
            'anchor that holds a colon': '&a:b deferred_flow:\n' + tail,
            'shorthand tag that holds a colon': '!e!x:y deferred_flow:\n' + tail,
            'complex key with a trailing comment': '? deferred_flow # c\n',
            'escape that does not begin the line': '!!str "deferred\\x5fflow":\n' + tail,
            'marker followed by a tab': '---\tdeferred_flow:\n' + tail,
            'merge key': '<<: *x\n',
            'key nested in a flow map after another key': 'x: {deferred_flow: 1}\n',
            'alias': 'a: &x deferred_flow\n*x : 1\n',
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(triple(parsed(text)), ('default', DEFAULTS, []))

    def test_the_stated_false_findings_of_the_list_give_error(self):
        """TASK-274 AC3 (DEF-0206 (h)): the false findings that the module states (limit (c)) give error with both
        defaults and the one finding: `deferred_flow:x` (a plain scalar in YAML), a key with doubled single quotes, a
        %YAML directive before the first marker, a colon-less top-level line with a character outside ASCII, and a
        repeated leading marker before the key."""
        for text in ('deferred_flow:x\n', "'deferred''_flow': 1\n", '%YAML 1.2\n---\n' + key(), '- café\n',
                     '---\n---\n' + key(), '&a' + NBSP + 'deferred_flow: 1\n', key() + NBSP + 'other: 1\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))


class TASK274Gaps(unittest.TestCase):
    def test_other_whitespace_led_lines_after_a_complete_block_give_error(self):
        """TASK-274 AC5 (DEF-0206 (m)): a line led by U+0085, U+001C, U+001D, U+001E or U+2028 after a complete block
        belongs to the block (str.isspace) and gives error with both defaults and the one finding, as the old rule
        gave set; the read path refuses them before the grammar, so they are reachable by a direct call only."""
        for char in ('\x85', '\x1c', '\x1d', '\x1e', ' '):
            with self.subTest(char=repr(char)):
                self.assertEqual(triple(parsed(key() + char + '\n')), ('error', DEFAULTS, FINDING))

    def test_an_indented_double_quoted_key_with_a_backslash_and_the_leading_brace_strip(self):
        """TASK-274 AC5 (DEF-0206 (m)): the double-quote clause applies to indented lines too; a name led by one or
        more braces names the key (the leading braces of the first clause are removed)."""
        for text in ('other:\n  "a\\tb": 1\n', '{deferred_flow: 1}\n', '{{deferred_flow: 1}}\n',
                     '"{deferred_flow": 1\n'):
            with self.subTest(text=text):
                self.assertEqual(triple(parsed(text)), ('error', DEFAULTS, FINDING))

    def test_a_str_subclass_as_the_result_of_the_read_gives_refused(self):
        """TASK-274 AC5 (DEF-0206 (m)): a result that is an instance of a str subclass is not a str of the three: the
        answer gives refused with both defaults and the one finding "read: result shape"."""
        class Name(str):
            pass

        answer = {'result': Name('present'), 'text': key(), 'findings': []}
        self.assertEqual(triple(read_answering(answer)), ('refused', DEFAULTS, ['read: result shape']))


if __name__ == '__main__':
    unittest.main()
