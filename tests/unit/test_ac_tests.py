"""Unit tests of aieos_bootstrap.ac_tests (task TASK-022, its rules R1 to R6, task TASK-178 AC1 and AC3, and R7 for
DEF-0161's kept entries); every
rule has at least one passing case and one failing case. Each test names the criteria it stands for in its own
docstring."""

import ast
import copy
import hashlib
import pathlib
import sys
import unittest
import warnings
from unittest import mock

from aieos_bootstrap import ac_tests, records

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap'
T = 'TASK-099'
P = 'tests/unit/test_x.py'


def contract(acs=('AC1', 'AC2'), g2=None, const=('INV-001',)):
    """A well-formed contract whose G2 tests gate names every AC by default."""
    g2 = list(acs) if g2 is None else list(g2)
    return {'acceptance_criteria': [{a: 'text of ' + a} for a in acs],
            'verification_plan': [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G2', 'check': 'tests', 'args': g2},
                                  {'gate': 'G3', 'check': 'constitution', 'args': list(const)}],
            'constitution': list(const)}


def src(*bodies):
    return '\n\n'.join(bodies) + '\n'


def fn(name, doc=None):
    return 'def %s():\n%s    pass\n' % (name, '    """%s"""\n' % doc if doc is not None else '')


def run(c=None, tests=None, ws=None, task=T):
    c = contract() if c is None else c
    tests = {P: src(fn('test_a', 'AC1'), fn('test_b', 'AC2'))} if tests is None else tests
    ws = {task: [P]} if ws is None else ws
    return ac_tests.listing(task, c, tests, ws)


def kinds(out):
    return [(f['kind'], f['ref']) for f in out['findings']]


class R1Malformed(unittest.TestCase):

    def test_well_formed_gives_no_malformed(self):
        """TASK-022 AC1: a well-formed input gives no malformed finding."""
        self.assertEqual(run()['findings'], [])

    def test_each_malformed_form(self):
        """TASK-022 AC1: each malformed form gives exactly one malformed finding, named in the order of the inputs."""
        bad_contract = contract()
        del bad_contract['constitution']
        cases = [
            ('TASK-99', contract(), {P: ''}, {}, 'task_id'),
            (T, ['not', 'a', 'mapping'], {P: ''}, {}, 'contract'),
            (T, bad_contract, {P: ''}, {}, 'contract'),
            (T, contract(), [], {}, 'tests'),
            (T, contract(), {'': ''}, {}, 'tests'),
            (T, contract(), {'tests\\unit\\x.py': ''}, {}, 'tests'),
            (T, contract(), {'/tests/x.py': ''}, {}, 'tests'),
            (T, contract(), {P: b'def x(): pass'}, {}, P),
            (T, contract(), {P: ''}, [], 'write_sets'),
            (T, contract(), {P: ''}, {'TASK-1': [P]}, 'write_sets'),
            (T, contract(), {P: ''}, {T: P}, T),
            (T, contract(), {P: ''}, {T: ['']}, T),
        ]
        for task, c, tests, ws, ref in cases:
            with self.subTest(ref=ref, task=task):
                out = ac_tests.listing(task, c, tests, ws)
                self.assertEqual(out['named'], {})
                self.assertEqual(out['ambiguous'], [])
                self.assertEqual([f['kind'] for f in out['findings']], ['malformed'])
                self.assertEqual(out['findings'][0]['ref'], ref)

    def test_a_source_that_does_not_parse(self):
        """TASK-022 AC1: a source that does not parse, a null byte or nesting too deep for the parser, gives one
        malformed finding naming the first such path in sorted order, and no exception escapes."""
        deep = 'x = ' + '(' * 100000 + ')' * 100000 + '\n'
        for bad in ('def (:\n', 'x = 1\x00\n', deep):
            with self.subTest(bad=bad[:12]):
                out = ac_tests.listing(T, contract(), {'tests/b.py': bad, 'tests/a.py': 'x = 1\n'}, {})
                self.assertEqual(kinds(out), [('malformed', 'tests/b.py')])
        out = ac_tests.listing(T, contract(), {'tests/b.py': 'def (:\n', 'tests/a.py': 'def (:\n'}, {})
        self.assertEqual(kinds(out), [('malformed', 'tests/a.py')])

    def test_a_path_form_before_any_source(self):
        """TASK-022 AC1: every test path's form is checked before any source, so a bad path form at a late path is
        reported before an earlier source that does not parse."""
        out = ac_tests.listing(T, contract(), {'tests/a.py': 'def (:\n', 'tests/z\\x.py': ''}, {})
        self.assertEqual(kinds(out), [('malformed', 'tests')])


class R2Naming(unittest.TestCase):

    def test_qualified_in_another_tasks_file(self):
        """TASK-022 AC2: a qualified mention counts for its task in any file, also one the task's write set does not
        list."""
        tests = {P: src(fn('test_a', 'TASK-099 AC1 and TASK-099 AC2'))}
        out = run(tests=tests, ws={'TASK-098': [P]})
        self.assertEqual(out['named'], {'AC1': [P + '::test_a'], 'AC2': [P + '::test_a']})
        self.assertEqual(out['findings'], [])

    def test_several_qualified_and_the_in_place_of_form(self):
        """TASK-022 AC2: a docstring naming several qualified criteria, in the "(in place of ...)" form too, counts
        for each task and criterion it names, and for no other."""
        doc = 'TASK-099 AC2 (in place of TASK-098 AC1): x'
        tests = {P: src(fn('test_a', doc))}
        out99 = run(tests=tests)
        self.assertEqual(out99['named'], {'AC1': [], 'AC2': [P + '::test_a']})
        self.assertEqual(kinds(out99), [('untested', 'AC1')])
        out98 = run(tests=tests, task='TASK-098', ws={})
        self.assertEqual(out98['named'], {'AC1': [P + '::test_a'], 'AC2': []})

    def test_bare_in_own_file_counts(self):
        """TASK-022 AC2: a bare mention in a file that only the task's write set lists counts, from the docstring or a
        name part ac<digits>."""
        tests = {P: src(fn('test_a', 'AC1: the input'), fn('test_ac2_the_output'))}
        out = run(tests=tests)
        self.assertEqual(out['named'], {'AC1': [P + '::test_a'], 'AC2': [P + '::test_ac2_the_output']})
        self.assertEqual(out['findings'], [])

    def test_bare_does_not_count_beside_a_task_id_or_elsewhere(self):
        """TASK-022 AC2: a bare mention does not count beside a task id, nor in a file the task's write set does not
        list; a name part such as "acx" or "ac1x2" names nothing."""
        tests = {P: src(fn('test_a', 'TASK-098 decision; AC1'), fn('test_acx'), fn('test_ac1x2'))}
        self.assertEqual(run(tests=tests)['named'], {'AC1': [], 'AC2': []})
        tests = {P: src(fn('test_a', 'AC1'), fn('test_b', 'AC2'))}
        self.assertEqual(run(tests=tests, ws={'TASK-098': [P]})['named'], {'AC1': [], 'AC2': []})

    def test_module_class_docstrings_and_comments_do_not_count(self):
        """TASK-022 AC2: module docstrings, class docstrings and comments do not name criteria; a method directly in
        a top-level class is a test, a nested function and a non-test function are not."""
        text = ('"""TASK-099 AC1 AC2"""\n\n\nclass Case:\n    """TASK-099 AC1 AC2"""\n\n'
                '    def test_m(self):\n        # TASK-099 AC1\n        pass\n\n'
                '    def test_n(self):\n        """TASK-099 AC2"""\n\n        def test_inner():\n'
                '            """TASK-099 AC1"""\n\n\ndef helper():\n    """TASK-099 AC1"""\n')
        out = run(tests={P: text})
        self.assertEqual(out['named'], {'AC1': [], 'AC2': [P + '::Case.test_n']})

    def test_a_bare_criterion_beside_a_qualified_one_does_not_count(self):
        """TASK-022 AC2: a bare criterion beside a qualified mention of the same task in one docstring does not count,
        even in the task's own file; only the qualified one does."""
        out = run(tests={P: src(fn('test_a', 'TASK-099 AC1 and AC2'))})
        self.assertEqual(out['named'], {'AC1': [P + '::test_a'], 'AC2': []})
        self.assertEqual(kinds(out), [('untested', 'AC2')])

    def test_an_over_long_or_lower_case_task_id_is_not_one(self):
        """TASK-022 AC2: "TASK-" with four digits or in lower case is not a task id, so a bare criterion beside it still
        counts in the task's own file."""
        out = run(tests={P: src(fn('test_a', 'TASK-0221 and AC1'), fn('test_b', 'task-099 and AC2'))})
        self.assertEqual(out['named'], {'AC1': [P + '::test_a'], 'AC2': [P + '::test_b']})
        self.assertEqual(out['findings'], [])

    def test_a_write_set_path_in_another_form_matches_no_test(self):
        """TASK-022 AC1 and TASK-022 AC2: a write-set path with backslash separators is not a malformed input, and it
        matches no test, so a bare criterion in the test file counts for nobody."""
        out = run(ws={T: ['tests\\unit\\test_x.py']})
        self.assertEqual(out['named'], {'AC1': [], 'AC2': []})
        self.assertEqual([f['kind'] for f in out['findings']], ['untested', 'untested'])

    def test_a_path_in_two_write_sets_is_ambiguous(self):
        """TASK-022 AC2: a bare mention in a file that two tasks' write sets list counts for neither, and the test is
        listed as ambiguous for each; a qualified mention there still counts."""
        tests = {P: src(fn('test_a', 'AC1'), fn('test_b', 'TASK-099 AC2'))}
        ws = {T: [P], 'TASK-098': [P]}
        out = run(tests=tests, ws=ws)
        self.assertEqual(out['named'], {'AC1': [], 'AC2': [P + '::test_b']})
        self.assertEqual(out['ambiguous'], [P + '::test_a'])
        self.assertEqual(run(tests=tests, ws=ws, task='TASK-098', c=contract())['ambiguous'], [P + '::test_a'])


def named(text):
    """The AC1 tests the listing names for a module text of one task's test file."""
    return run(c=contract(acs=('AC1',)), tests={P: text})['named']['AC1']


TOP = 'def test_a():\n    """AC1"""\n'
CASE = 'class Case:\n    def test_m(self):\n        """AC1"""\n'


class LastBinding(unittest.TestCase):

    def test_only_the_last_definition_counts(self):
        """TASK-178 AC1: of two definitions of a name in one scope only the last counts, at module level, in a class
        body and for two classes of one name."""
        self.assertEqual(named(TOP), [P + '::test_a'])
        self.assertEqual(named(TOP + 'def test_a():\n    pass\n'), [])
        self.assertEqual(named('def test_a():\n    pass\n' + TOP), [P + '::test_a'])
        self.assertEqual(named(CASE + '    def test_m(self):\n        pass\n'), [])
        self.assertEqual(named(CASE + 'class Case:\n    def test_n(self):\n        pass\n'), [])
        self.assertEqual(named('class Case:\n    def test_m(self):\n        pass\n' + CASE), [P + '::Case.test_m'])
        self.assertEqual(named(TOP + 'class test_a:\n    pass\n'), [])
        self.assertEqual(named(CASE + 'def Case():\n    pass\n'), [])
        self.assertEqual(named('def Case():\n    pass\n' + CASE), [P + '::Case.test_m'])

    def test_every_later_binding_discards_the_test(self):
        """TASK-178 AC1: a later binding of the name that is not a direct definition discards the earlier test."""
        later = ('test_a = None', 'test_a += 1', 'test_a: int = 1', 'del test_a', '(test_a := 1)',
                 '[(test_a := x) for x in ()]', 'x = test_a = 1', 'a, (b, *test_a) = c', 'import test_a',
                 'import os as test_a', 'import test_a.b', 'from os import path as test_a', 'from os import test_a',
                 'from os import *', 'for test_a in ():\n    pass', 'with x as test_a:\n    pass',
                 'try:\n    pass\nexcept Exception as test_a:\n    pass', 'match x:\n    case test_a:\n        pass',
                 'match x:\n    case [*test_a]:\n        pass', 'match x:\n    case {1: 2, **test_a}:\n        pass',
                 'match x:\n    case 1 as test_a:\n        pass', 'if x:\n    test_a = 1', 'if x:\n    def test_a():\n        """AC1"""',
                 'while x:\n    class test_a:\n        pass', 'try:\n    from os import *\nfinally:\n    pass',
                 '@(test_a := x)\ndef other():\n    pass', 'def other(a=(test_a := 1)):\n    pass',
                 'async def test_a():\n    pass')
        for text in later:
            with self.subTest(later=text):
                self.assertEqual(named(TOP + text + '\n'), [])
        for text in ('test_a = None', 'del test_a', 'import test_a', 'if x:\n    test_a = 1'):
            body = ''.join('    ' + line + '\n' for line in text.split('\n'))
            with self.subTest(in_class=text):
                self.assertEqual(named('class Case:\n    def test_a(self):\n        """AC1"""\n' + body), [])
        for text in ('Case = None', 'del Case', 'import Case', 'if x:\n    class Case:\n        pass'):
            with self.subTest(class_name=text):
                self.assertEqual(named(CASE + text + '\n'), [])

    @unittest.skipUnless(sys.version_info >= (3, 12), 'a type alias statement needs Python 3.12')
    def test_a_later_type_alias_discards_the_test(self):
        """TASK-178 AC1: a later type alias statement of the name discards the earlier test, in a module and a class."""
        self.assertEqual(named(TOP + 'type test_a = int\n'), [])
        self.assertEqual(named(CASE + '    type test_m = int\n'), [])
        self.assertEqual(named(CASE + 'type Case = int\n'), [])

    def test_a_binding_of_another_scope_or_before_keeps_the_test(self):
        """TASK-178 AC1: a binding inside a function, class or lambda body, a comprehension's own target, a name only
        read, an annotation without a value and a binding before the definition leave the test counted."""
        keep = ('def helper():\n    test_a = 1', 'class Other:\n    test_a = 1', 'x = lambda: (test_a := 1)',
                'x = [test_a for test_a in ()]', 'x = test_a', 'test_a.y = 1', 'test_a: int', 'x = lambda test_a: 1',
                'def helper(test_a):\n    pass')
        for text in keep:
            with self.subTest(later=text):
                self.assertEqual(named(TOP + text + '\n'), [P + '::test_a'])
        for text in ('test_a = None', 'del test_a', 'from os import *'):
            with self.subTest(before=text):
                self.assertEqual(named(text + '\n' + TOP), [P + '::test_a'])
        self.assertEqual(named('@(test_a := x)\n' + TOP), [P + '::test_a'])
        self.assertEqual(named(CASE + 'test_m = None\n'), [P + '::Case.test_m'])

    def test_the_docstring_states_the_rule_and_what_it_does_not_follow(self):
        """TASK-178 AC1: the module docstring states the last-binding rule and the run-time bindings it does not
        follow."""
        doc = ' '.join(ac_tests.__doc__.split())
        for part in ('Only the last binding of a name counts', 'A star import at module level discards',
                     'Not followed: a binding made at run time'):
            self.assertIn(part, doc)


# TASK-184: a class that counts, and texts after which it no longer does.
CLEAN = 'class Case:\n    def test_m(self):\n        """AC1"""\n'
FORMS = ('setattr', 'delattr', 'globals', 'vars', 'locals', 'exec', 'eval', '__dict__', '__setattr__', '__delattr__',
         '__bases__', '__mro__', '__subclasses__', '__builtins__', 'builtins', '__import__', 'import_module',
         '__init_subclass__', '_getframe', 'currentframe', 'f_locals', 'f_globals', 'f_back')


class Unsettled(unittest.TestCase):

    def test_a_class_nothing_can_reach_counts(self):
        """TASK-184 AC1: a class counts with a subclass, other names, attribute stores not named test* or __code__,
        getattr on a name not imported, a patch of no test name, imports of unittest and unittest's skip decorators."""
        counted = [P + '::Case.test_m']
        for text in ('', 'class Sub(Case):\n    pass\n', 'x = 1\nx.y = 1\no.code = 1\ngetattr(x, "test_a")\n',
                     'import os\nx = os.sep\n', 'import sys\nx = sys.path\n', 'import unittest\nimport unittest.mock\n',
                     'import unittest as unittest\n', 'import unittest.mock as m\n',
                     'patch.object(t, "other")\n', 'x.object(t, "other")\n', 'mock.patch("a.b")\n'):
            with self.subTest(after=text):
                self.assertEqual(named(CLEAN + text), counted)
        for text in ('@unittest.skip("r")\n', '@unittest.skipIf(x, "r")\n', '@unittest.skipUnless(x, "r")\n',
                     '@unittest.expectedFailure\n'):
            with self.subTest(decorator=text):
                self.assertEqual(named('import unittest\n' + text + CLEAN), counted)

    def test_a_use_of_the_class_name_discards_it(self):
        """TASK-184 AC1: any use of the class's name other than as a base, in its module or its own body, discards its
        tests."""
        for text in ('Case.test_m = None\n', 'del Case.test_m\n', 'x = Case\n', 'def f():\n    Case.helper()\n',
                     'type(Case)\n', 'x = [Case]\n', 'class Sub(helpers.strip(Case)):\n    pass\n',
                     'class Sub(Case[int]):\n    pass\n'):
            with self.subTest(after=text):
                self.assertEqual(named(CLEAN + text), [])
        self.assertEqual(named(CLEAN + '        Case.x\n'), [])

    def test_a_store_of_a_test_attribute_discards_every_class(self):
        """TASK-184 AC2: an assignment, augmented assignment or del of an attribute named __code__ or test* anywhere
        discards the module's classes, through an object, a type or __class__ too."""
        for text in ('obj.test_m = None\n', 'del obj.test_m\n', 'obj.test_m += 1\n', 'obj.tests: int = 1\n',
                     'def f(o):\n    o.__code__ = x\n', 'del o.__code__\n',
                     'def f(o):\n    type(o).test_m = None\n', 'def f(o):\n    o.__class__.test_n = 1\n',
                     'obj.test_m: int\n'):
            with self.subTest(after=text):
                self.assertEqual(named(CLEAN + text), [])

    def test_each_form_discards_every_class(self):
        """TASK-184 AC3: each listed name, as a name, an attribute or an imported name, an attribute modules, modules
        from sys, getattr on an imported module or with a listed string, a patch of a test name and another binding of
        unittest discard the module's classes."""
        texts = []
        for form in FORMS:
            texts += ['x = %s\n' % form, 'x.%s\n' % form, 'from m import %s as y\n' % form,
                      'from m import y as %s\n' % form]
        texts += ['def __init_subclass__(c):\n    pass\n', 'import builtins\n', 'from builtins import max\n',
                  'import sys\nsys.modules\n', 'import sys as s\ns.modules\n', 'from sys import modules\n',
                  'import os\ngetattr(os, "x")\n', 'import os\ngetattr(os.path, "x")\n',
                  'from os import path\nx = path\ngetattr(path, "x")\n', 'x.modules = 1\n',
                  'import sys\nm = sys\nm.modules\n', 'getattr(object, "__setattr__")(t, "a", 1)\n',
                  'getattr(type, "__delattr__")\n', 'getattr(m, "modules")\n', 'patch.object(t, "test_b", None)\n',
                  'mock.patch.multiple(t, test_b=None)\n', 'unittest.mock.patch.object(t, "test_b")\n',
                  'from m import x as unittest\n', 'from m import unittest\n', 'import m as unittest\n',
                  'import unittest.mock as unittest\n', 'import unittest.mock as x\nunittest = x\n',
                  'unittest = x\n', 'if x:\n    unittest = x\n', 'def unittest():\n    pass\n',
                  'unittest.TestCase = x\n', 'del unittest.mock.x\n',
                  'try:\n    import unittest\nexcept Exception:\n    pass\n', 'import os\nhelper.getattr(os, "x")\n',
                  'import os\ngetattr(os[0], "x")\n', 'import os\ngetattr(os(), "x")\n', 'if x:\n    import unittest\n',
                  'with x:\n    import unittest\n']
        for text in texts:
            with self.subTest(after=text):
                self.assertEqual(named(CLEAN + text), [])
        self.assertEqual(named('from sys import *\n' + CLEAN), [])

    def test_a_patch_under_any_name_discards_every_class(self):
        """TASK-184 AC3: a call of an attribute object or multiple with a test name anywhere in its arguments discards
        the module's classes, also where the class is reached without its name; without such a name it does not."""
        for call in ('p.object(type(t), "test_m", None)', 'patch.object(*(type(t), "test_m"))',
                     'patch.multiple(type(t), **{"test_m": None})', 'patch.object(type(t), ["test_m"][0], None)',
                     'patch.object(type(t), attribute="test_m")', 'x.multiple(type(t), test_m=None)'):
            with self.subTest(call=call):
                self.assertEqual(named(CLEAN + 'def f(t):\n    %s\n' % call), [])
        for call in ('patch.object(type(t), "other")', 'patch.object(type(t), "a_test")', 'patch.object(type(t), t)',
                     'x.thing(type(t), "test_m")', 'object(type(t), "test_m")'):
            with self.subTest(call=call):
                self.assertEqual(named(CLEAN + 'def f(t):\n    %s\n' % call), [P + '::Case.test_m'])

    def test_a_keyword_or_another_decorator_discards_the_class(self):
        """TASK-184 AC4: a class statement with a keyword, or with a decorator other than unittest's skips, discards
        the class."""
        body = '\n    def test_m(self):\n        """AC1"""\n'
        for text in ('class Case(metaclass=M):' + body, 'class Case(x=1):' + body, '@dec\nclass Case:' + body,
                     '@unittest.mock.patch("x")\nclass Case:' + body, '@skip("r")\nclass Case:' + body,
                     '@other.skip("r")\nclass Case:' + body):
            with self.subTest(text=text):
                self.assertEqual(named(text), [])

    def test_only_settled_bases_count(self):
        """TASK-184 AC4: a class counts when each base is unittest.<Name> or an earlier plain class of the module with
        such bases, bound once; any other base discards it, and a keyword anywhere discards every class."""
        body = '\n    def test_m(self):\n        """AC1"""\n'
        base = 'class B(unittest.TestCase):\n    pass\n'
        for text in ('class Case(unittest.TestCase):' + body, base + 'class Case(B):' + body,
                     'class A:\n    pass\nclass B(A):\n    pass\nclass Case(B, unittest.TestCase):' + body,
                     'from os import *\n' + base + 'class Case(B):' + body):
            with self.subTest(counted=text):
                self.assertEqual(named('import unittest\n' + text), [P + '::Case.test_m'])
        for text in ('from h import Base\nclass Case(Base):' + body, 'class Case(object):' + body,
                     'class Case(h.Base):' + body, 'class Case(unittest.case.TestCase):' + body,
                     'class Case(f()):' + body, 'class Case(unittest.TestCase[int]):' + body,
                     'class Case(Base):' + body, 'class Case(Case):' + body,
                     'class Case(B):' + body + base, 'from h import X\nclass B(X):\n    pass\nclass Case(B):' + body,
                     '@dec\n' + base + 'class Case(B):' + body, base + 'class Case(B):' + body + 'B = 1\n',
                     base + 'from h import *\nclass Case(B):' + body,
                     'class K(metaclass=M):\n    pass\nclass Case:' + body,
                     'class Case:' + body + 'def f():\n    class K(x=1):\n        pass\n'):
            with self.subTest(discarded=text):
                self.assertEqual(named('import unittest\n' + text), [])

    def test_a_decorated_test_method_is_not_counted(self):
        """TASK-184 AC4: a test method with a decorator other than unittest's skips is not counted; a skipped one, one
        beside a decorated helper and a decorated module-level test count."""
        method = 'class Case:\n    %s\n    def test_m(self):\n        """AC1"""\n'
        for decorator in ('@dec', '@staticmethod', '@mock.patch("x")', '@skip("r")', '@other.skip("r")'):
            with self.subTest(decorator=decorator):
                self.assertEqual(named(method % decorator), [])
        for decorator in ('@unittest.skip("r")', '@unittest.skipIf(x, "r")', '@unittest.expectedFailure'):
            with self.subTest(decorator=decorator):
                self.assertEqual(named('import unittest\n' + method % decorator), [P + '::Case.test_m'])
        self.assertEqual(named(CLEAN + '\n    @property\n    def x(self):\n        pass\n'), [P + '::Case.test_m'])
        self.assertEqual(named('@dec\n' + TOP), [P + '::test_a'])
        two = method % '@dec' + '\n    def test_n(self):\n        """AC1"""\n'
        self.assertEqual(named(two), [P + '::Case.test_n'])

    def test_a_string_naming_a_module_discards_its_classes(self):
        """TASK-184 AC5: a string of a test file, with no "/" and not ending ".py", one of whose dot-separated parts is
        a module's file name, counts none of that module's classes."""
        for text in ('x = "test_x"\n', 'x = "tests.unit.test_x"\n', 'x = "test_x.Case.test_m"\n'):
            with self.subTest(text=text):
                out = run(c=contract(acs=('AC1',)), tests={P: CLEAN, 'tests/unit/test_y.py': text})
                self.assertEqual(out['named']['AC1'], [])
                self.assertEqual(named(CLEAN + text), [])
        for text in ('x = "test_x.py"\n', 'x = "unit/test_x"\n', 'x = "test_xy"\n', 'x = "see test_x"\n',
                     'x = b"test_x"\n'):
            with self.subTest(text=text):
                out = run(c=contract(acs=('AC1',)), tests={P: CLEAN, 'tests/unit/test_y.py': text})
                self.assertEqual(out['named']['AC1'], [P + '::Case.test_m'])

    def test_a_module_a_test_file_imports_counts_no_class(self):
        """TASK-184 AC5: a module imported by a test file of the mapping, itself included, counts no class; its
        module-level tests count still."""
        for other in ('import test_x\n', 'from test_x import Case\n', 'from unit import test_x\n',
                      'import unit.test_x\n'):
            with self.subTest(other=other):
                out = run(c=contract(acs=('AC1',)), tests={P: CLEAN, 'tests/unit/test_y.py': other})
                self.assertEqual(out['named']['AC1'], [])
        self.assertEqual(named(CLEAN + 'import test_x\n'), [])
        self.assertEqual(named(TOP + 'x.test_b = 1\nimport test_x\n'), [P + '::test_a'])

    def test_the_docstring_states_the_new_rule(self):
        """TASK-184 AC6: the module docstring states the rule and no longer says an outside store still counts."""
        doc = ' '.join(ac_tests.__doc__.split())
        for part in ('A top-level class\'s tests count only when the text of its module', 'neither unittest.<Name> nor',
                     'its name is used anywhere in its module', 'expectedFailure written as unittest.<name>',
                     'A function named test* in a class with any other decorator', 'a class statement with a keyword',
                     '__subclasses__', 'f_back', 'an attribute named modules', 'whose second argument is the string',
                     'patch.object and patch.multiple under any name', 'any of whose arguments or keyword values',
                     '__code__ or whose name starts with "test"', 'an import anywhere in the module that binds',
                     'a top-level statement other than an import', 'imports it by its file name', 'dot-separated parts',
                     'Module-level test functions are not touched', 'a decorator\'s returned object',
                     'held in a variable', 'ctypes',
                     'A skipped test still counts', 'a global statement inside a function', 'a code object changed',
                     'gc, importlib.reload', 'on a module-level test function', 'computed at run time',
                     'a star import that rebinds'):
            self.assertIn(part, doc)
        self.assertNotIn('after which the listing still counts the method', doc)


class R3Untested(unittest.TestCase):

    def test_untested_in_plan_order_once_each(self):
        """TASK-022 AC3: each untested criterion of the G2 tests gate gives one finding, in plan and args order, once,
        even when named in two gates."""
        c = contract(acs=('AC1', 'AC2', 'AC3'), g2=('AC3', 'AC1', 'AC3'))
        c['verification_plan'].append({'gate': 'G2', 'check': 'tests', 'args': ['AC1', 'AC2']})
        out = run(c=c, tests={P: src(fn('test_x', 'unrelated'))})
        self.assertEqual(kinds(out), [('untested', 'AC3'), ('untested', 'AC1'), ('untested', 'AC2')])

    def test_criteria_outside_the_g2_tests_gate_give_none(self):
        """TASK-022 AC3: a criterion that only a G3 gate or a G2 gate with another check names gives no untested
        finding; an article in the G2 args gives none either."""
        c = contract(acs=('AC1', 'AC2'), g2=('AC1', 'INV-001'))
        c['verification_plan'].append({'gate': 'G2', 'check': 'lint', 'args': ['AC2']})
        out = run(c=c, tests={P: src(fn('test_a', 'AC1'))})
        self.assertEqual(out['findings'], [])


class R4Result(unittest.TestCase):

    def test_keys_and_sorting(self):
        """TASK-022 AC4: the result has exactly the keys named, ambiguous and findings; named follows the order of the
        criteria and lists sorted test keys; each finding has exactly kind, ref and detail."""
        tests = {'tests/b.py': src(fn('test_z', 'TASK-099 AC1')), 'tests/a.py': src(fn('test_y', 'TASK-099 AC1'))}
        out = run(c=contract(acs=('AC2', 'AC1')), tests=tests, ws={})
        self.assertEqual(set(out), {'named', 'ambiguous', 'findings'})
        self.assertEqual(list(out['named']), ['AC2', 'AC1'])
        self.assertEqual(out['named']['AC1'], ['tests/a.py::test_y', 'tests/b.py::test_z'])
        self.assertEqual([set(f) for f in out['findings']], [{'kind', 'ref', 'detail'}])

    def test_purity(self):
        """TASK-022 AC4: the input is not changed, and a second call gives an equal result."""
        c, tests, ws = contract(), {P: src(fn('test_a', 'AC1'))}, {T: [P], 'TASK-098': [P, 'x.py']}
        before = copy.deepcopy((c, tests, ws))
        first = ac_tests.listing(T, c, tests, ws)
        self.assertEqual((c, tests, ws), before)
        self.assertEqual(ac_tests.listing(T, c, tests, ws), first)
        self.assertNotEqual(first, run())


class R5Record(unittest.TestCase):

    def test_none_for_no_findings(self):
        """TASK-022 AC5: no findings give no record."""
        self.assertIsNone(ac_tests.listing_record(T, 'v1', [], 'r', 'deterministic_tool_local'))

    def test_the_record(self):
        """TASK-022 AC5: the record's keys, values and id, and records.check_record finds nothing in it."""
        findings = run(tests={P: ''})['findings']
        self.assertTrue(findings)
        for sc in ('deterministic_tool_local', 'deterministic_tool_external_ci'):
            rec = ac_tests.listing_record(T, 'v2', findings, 'the core', sc)
            self.assertEqual(rec, {
                'record_id': hashlib.sha256(b'ac-tests\nTASK-099\nv2').hexdigest(), 'fact_kind': 'observation',
                'source_class': sc, 'recorder': 'the core', 'subject': T, 'evidence_type': 'ac_tests',
                'outcome': 'blocking', 'blocking_kind': 'other'})
            self.assertEqual(records.check_record(rec), [])

    def test_each_value_error(self):
        """TASK-022 AC5: each argument out of its form raises ValueError."""
        f = [{'kind': 'untested', 'ref': 'AC1', 'detail': 'x'}]
        good = (T, 'v1', f, 'r', 'deterministic_tool_local')
        for i, bad in ((0, 'TASK-1'), (1, '1'), (2, 'x'), (3, ''), (4, 'agent_declared')):
            args = list(good)
            args[i] = bad
            with self.subTest(i=i):
                with self.assertRaises(ValueError):
                    ac_tests.listing_record(*args)

    def test_an_element_that_is_not_a_finding_is_refused(self):
        """TASK-178 AC3: an element of findings that is not a finding raises ValueError, alone or beside a good one; an
        empty list still gives None and a good list the record."""
        good = {'kind': 'untested', 'ref': 'AC1', 'detail': 'x'}
        bad = ('x', None, ['kind', 'ref', 'detail'], {}, {'kind': 'untested', 'ref': 'AC1'},
               dict(good, extra=1), dict(good, kind='other'), dict(good, kind=None), dict(good, ref=''),
               dict(good, ref=1), dict(good, detail=''), dict(good, detail=None))
        for element in bad:
            for findings in ([element], [good, element]):
                with self.subTest(findings=findings):
                    with self.assertRaises(ValueError):
                        ac_tests.listing_record(T, 'v1', findings, 'r', 'deterministic_tool_local')
        self.assertIsNone(ac_tests.listing_record(T, 'v1', [], 'r', 'deterministic_tool_local'))
        for kind in ac_tests.KINDS:
            self.assertIsNotNone(ac_tests.listing_record(T, 'v1', [dict(good, kind=kind)], 'r',
                                                         'deterministic_tool_local'))


class R6ModuleText(unittest.TestCase):

    def test_imports_and_calls(self):
        """TASK-022 AC6 and TASK-231 AC5: the module imports only ast, hashlib, re, sys and warnings (DEF-0186: the
        parse runs with warnings ignored, and a kept entry is keyed by two settings of the process) and
        aieos_bootstrap's records and ac_coverage, and calls no open, write, clock, process, exec, eval, compile or
        __import__."""
        tree = ast.parse((SRC / 'ac_tests.py').read_bytes().decode('utf-8'))
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imports |= {node.module + '.' + a.name for a in node.names}
        self.assertEqual(imports, {'ast', 'hashlib', 're', 'sys', 'warnings', 'aieos_bootstrap.records',
                                   'aieos_bootstrap.ac_coverage'})
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for bad in ('open', 'exec', 'eval', 'compile', '__import__', 'input', 'print'):
            self.assertNotIn(bad, names)
        for bad in ('write', 'read', 'time', 'environ', 'system', 'popen', 'remove', 'unlink', 'getenv'):
            self.assertNotIn(bad, attrs)
        self.assertIn('compile', attrs)  # only as re.compile, the module-level patterns
        self.assertEqual({n.value.id for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == 'compile'},
                         {'re'})
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, ast.Assert)])

    def test_docstring_states_the_limits(self):
        """TASK-022 AC6 and TASK-231 AC5: the docstring states line 73's limit and leaves DEF-0042 points 7 and 8 open,
        and the DEF-0186 sentences; the package lists the module."""
        doc = ast.get_docstring(ast.parse((SRC / 'ac_tests.py').read_bytes().decode('utf-8')))
        self.assertIn('a name-based mapping shows that a test claims an AC, not that it tests it', doc)
        self.assertIn('DEF-0042 points 7 and 8', doc)
        self.assertIn('decides no acceptance', doc)
        flat = ' '.join(doc.split())
        for phrase in ('A text that does not parse is not kept', 'with every warning ignored',
                       'reaches the caller instead of making the text malformed',
                       'keyed by the text and by the int-digit limit and the recursion limit',
                       'never whether a text parses'):
            self.assertIn(phrase, flat)  # TASK-231 AC5: the DEF-0186 sentences of the module docstring
        init = (SRC / '__init__.py').read_bytes().decode('utf-8')
        self.assertIn("'ac_tests'", init)

    def test_the_docstrings_of_the_parse_and_the_entry_state_the_new_rules(self):
        """TASK-231 AC5: the docstrings of _parse and _entry say that every warning is ignored, that a failure of the
        process's state is not caught, that a kept entry is keyed by the two limits and that a text that does not
        parse is not kept."""
        tree = ast.parse((SRC / 'ac_tests.py').read_bytes().decode('utf-8'))
        docs = {n.name: ' '.join(ast.get_docstring(n).split()) for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name in ('_parse', '_entry', '_state')}
        self.assertEqual(sorted(docs), ['_entry', '_parse', '_state'])
        for phrase in ('every warning ignored', 'is not caught and reaches the caller'):
            self.assertIn(phrase, docs['_parse'])
        for phrase in ('the key (text, the int-digit limit, the recursion limit)',
                       'A text that does not parse is not kept',
                       'not kept when the state read after the parse differs from the key'):
            self.assertIn(phrase, docs['_entry'])
        self.assertIn('keyed as a precaution', docs['_state'])


class R7KeptEntries(unittest.TestCase):
    """DEF-0161: a later listing over the same texts does not parse or walk them again."""

    def setUp(self):
        ac_tests._SEEN.clear()
        self.addCleanup(ac_tests._SEEN.clear)

    def test_each_text_is_parsed_once_and_the_results_are_the_same(self):
        """TASK-022 AC1 and TASK-022 AC4, for DEF-0161's cost: two listings over the same texts parse each distinct
        text once; the second gives what a listing with nothing kept gives, for another task too."""
        tests = {'tests/unit/test_x.py': src(fn('test_a', 'TASK-099 AC1')),
                 'tests/unit/test_y.py': src(fn('test_b', 'TASK-098 AC2')),
                 'tests/unit/test_z.py': src(fn('test_b', 'TASK-098 AC2'))}
        ws = {T: ['tests/unit/test_x.py'], 'TASK-098': ['tests/unit/test_y.py']}
        with mock.patch.object(ac_tests.ast, 'parse', wraps=ast.parse) as parse:
            first = ac_tests.listing(T, contract(), tests, ws)
            with mock.patch.object(ac_tests.ast, 'walk', wraps=ast.walk) as walk:
                second = ac_tests.listing('TASK-098', contract(), tests, ws)
        self.assertEqual(parse.call_count, 2)  # two distinct texts among the three files
        self.assertEqual(walk.call_count, 0)  # the second listing walks no tree again
        self.assertEqual(second['named']['AC2'], ['tests/unit/test_y.py::test_b', 'tests/unit/test_z.py::test_b'])
        ac_tests._SEEN.clear()
        self.assertEqual(ac_tests.listing('TASK-098', contract(), tests, ws), second)
        ac_tests._SEEN.clear()
        self.assertEqual(ac_tests.listing(T, contract(), tests, ws), first)

    def test_a_text_that_does_not_parse_is_not_kept(self):
        """TASK-231 AC1, for DEF-0186: a text that does not parse is parsed at each listing and gives the same malformed
        finding each time, and nothing of it is kept; a changed text is parsed anew."""
        tests = {P: 'def (:\n'}
        with mock.patch.object(ac_tests.ast, 'parse', wraps=ast.parse) as parse:
            first = ac_tests.listing(T, contract(), tests, {})
            second = ac_tests.listing(T, contract(), tests, {})
            changed = ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        self.assertEqual(first, second)
        self.assertEqual(kinds(first), [('malformed', P)])
        self.assertEqual(parse.call_count, 3)
        self.assertEqual([key[0] for key in ac_tests._SEEN], [src(fn('test_a', 'TASK-099 AC1'))])
        self.assertEqual(changed['named']['AC1'], [P + '::test_a'])

    def test_a_text_that_parses_is_not_made_malformed_by_a_warnings_filter(self):
        """TASK-231 AC2, for DEF-0186: a warnings filter set to error does not turn a text that parses (an invalid
        escape sequence only warns) into a malformed one, and a listing outside the filter parses it as well."""
        text = 'def test_a():\n    """TASK-099 AC1"""\n    x = "\\d"\n'
        with warnings.catch_warnings():
            warnings.simplefilter('error')
            with self.assertRaises(SyntaxError):
                ast.parse(text)  # the premise: this filter makes the plain parse fail on this text
            inside = ac_tests.listing(T, contract(), {P: text}, {})
        ac_tests._SEEN.clear()  # the outside listing parses the text itself, it is not answered from the inside one
        with mock.patch.object(ac_tests.ast, 'parse', wraps=ast.parse) as parse:
            outside = ac_tests.listing(T, contract(), {P: text}, {})
        self.assertEqual(parse.call_count, 1)
        self.assertEqual(inside, outside)
        self.assertEqual(inside['named']['AC1'], [P + '::test_a'])
        self.assertEqual(kinds(inside), [('untested', 'AC2')])

    def test_a_failure_of_the_process_state_is_not_taken_for_a_malformed_text_and_is_not_kept(self):
        """TASK-231 AC3, for DEF-0186: a RecursionError or a MemoryError of ast.parse reaches the caller, nothing of the
        text is kept, and the next listing over the same text gives its real answer."""
        text = src(fn('test_a', 'TASK-099 AC1'))
        for error in (RecursionError, MemoryError):
            with self.subTest(error=error.__name__):
                with mock.patch.object(ac_tests.ast, 'parse', side_effect=error):
                    with self.assertRaises(error):
                        ac_tests.listing(T, contract(), {P: text}, {})
                self.assertEqual(ac_tests._SEEN, {})
                self.assertEqual(ac_tests.listing(T, contract(), {P: text}, {})['named']['AC1'], [P + '::test_a'])
                ac_tests._SEEN.clear()

    def test_a_null_byte_and_a_bad_indent_are_malformed(self):
        """TASK-231 AC3, for DEF-0186: the failures that belong to the text (a null byte, which is a SyntaxError on
        Python 3.12 and later and a ValueError before; an IndentationError; a TabError) still make it malformed."""
        null_byte = SyntaxError if sys.version_info >= (3, 12) else ValueError
        for text, error in (('x = 1\x00\n', null_byte), ('def f():\nx = 1\n', IndentationError),
                            ('if 1:\n\tx = 1\n        y = 2\n', TabError)):
            with self.subTest(text=text):
                with self.assertRaises(error) as raised:
                    ast.parse(text)  # the premise: the plain parse fails with this class (a null byte: 3.12 and later)
                self.assertIs(type(raised.exception), error)
                self.assertEqual(kinds(ac_tests.listing(T, contract(), {P: text}, {})), [('malformed', P)])

    def test_a_value_error_of_the_parse_is_malformed_and_not_kept(self):
        """TASK-231 AC3, for DEF-0186: a ValueError of ast.parse (the arm a null byte reaches on Python before 3.12)
        makes the text malformed, and nothing is kept."""
        with mock.patch.object(ac_tests.ast, 'parse', side_effect=ValueError('stand-in')):
            out = ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        self.assertEqual(kinds(out), [('malformed', P)])
        self.assertEqual(ac_tests._SEEN, {})

    def test_the_filters_are_unchanged_after_a_listing_and_ignore_during_the_parse(self):
        """TASK-231 AC2, for DEF-0186: a listing leaves warnings.filters as it found them, and the first filter in force
        while ast.parse runs is the one that ignores every warning."""
        seen = []
        real = ast.parse

        def parse(text):
            seen.append(warnings.filters[0])
            return real(text)
        before = list(warnings.filters)
        with mock.patch.object(ac_tests.ast, 'parse', side_effect=parse):
            ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        self.assertEqual(warnings.filters, before)
        self.assertEqual(seen, [('ignore', None, Warning, None, 0)])
        with warnings.catch_warnings():  # a filter of the caller survives a listing
            warnings.simplefilter('error', DeprecationWarning)
            held = list(warnings.filters)
            ac_tests._SEEN.clear()
            ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
            self.assertEqual(warnings.filters, held)

    @unittest.skipUnless(hasattr(sys, 'set_int_max_str_digits'), 'the int-digit limit needs Python 3.11 or 3.10.7')
    def test_a_kept_success_answers_only_in_the_state_that_made_it(self):
        """TASK-231 AC4, for DEF-0186: a text with a 5000-digit literal is malformed at the limit 4300, parses with the
        limit at 0 and is kept under that state; once the limit is restored the next listing is malformed, as a
        listing with nothing kept is; and a changed recursion limit is another state."""
        text = 'def test_a():\n    """TASK-099 AC1"""\n    x = ' + '1' * 5000 + '\n'
        saved = sys.get_int_max_str_digits()
        try:
            sys.set_int_max_str_digits(4300)
            self.assertEqual(kinds(ac_tests.listing(T, contract(), {P: text}, {})), [('malformed', P)])  # the premise
            sys.set_int_max_str_digits(0)
            inside = ac_tests.listing(T, contract(), {P: text}, {})
            sys.set_int_max_str_digits(4300)
            after = ac_tests.listing(T, contract(), {P: text}, {})
        finally:
            sys.set_int_max_str_digits(saved)
        self.assertEqual(inside['named']['AC1'], [P + '::test_a'])
        self.assertEqual(kinds(after), [('malformed', P)])
        self.assertEqual([key[1] for key in ac_tests._SEEN], [0])
        limit = sys.getrecursionlimit()
        small = src(fn('test_a', 'TASK-099 AC1'))
        ac_tests._SEEN.clear()
        with mock.patch.object(ac_tests.ast, 'parse', wraps=ast.parse) as parse:
            ac_tests.listing(T, contract(), {P: small}, {})
            sys.setrecursionlimit(limit + 10)
            try:
                ac_tests.listing(T, contract(), {P: small}, {})
            finally:
                sys.setrecursionlimit(limit)
            ac_tests.listing(T, contract(), {P: small}, {})
        self.assertEqual(parse.call_count, 2)

    @unittest.skipUnless(hasattr(sys, 'set_int_max_str_digits'), 'the int-digit limit needs Python 3.11 or 3.10.7')
    def test_a_success_is_not_kept_when_the_limit_changed_during_the_parse(self):
        """TASK-231 AC4, for DEF-0186: a limit changed while ast.parse runs (a stand-in that wraps the real parse and
        sets the int-digit limit to 0 during the call) leaves nothing kept for the text, and the limit is restored."""
        real = ast.parse
        saved = sys.get_int_max_str_digits()

        def parse(text):
            sys.set_int_max_str_digits(0 if saved else 5000)
            return real(text)
        try:
            with mock.patch.object(ac_tests.ast, 'parse', side_effect=parse):
                out = ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        finally:
            sys.set_int_max_str_digits(saved)
        self.assertEqual(out['named']['AC1'], [P + '::test_a'])
        self.assertEqual(ac_tests._SEEN, {})
        self.assertEqual(sys.get_int_max_str_digits(), saved)

    def test_a_success_is_not_kept_when_the_recursion_limit_changed_during_the_parse(self):
        """TASK-231 AC4, for DEF-0186: a recursion limit raised by 10 while ast.parse runs (a stand-in that wraps the
        real parse) leaves nothing kept for the text, and the limit is restored."""
        real = ast.parse
        limit = sys.getrecursionlimit()

        def parse(text):
            sys.setrecursionlimit(limit + 10)
            return real(text)
        try:
            with mock.patch.object(ac_tests.ast, 'parse', side_effect=parse):
                out = ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        finally:
            sys.setrecursionlimit(limit)
        self.assertEqual(out['named']['AC1'], [P + '::test_a'])
        self.assertEqual(ac_tests._SEEN, {})
        self.assertEqual(sys.getrecursionlimit(), limit)

    def test_the_state_key_has_no_int_digit_limit_where_the_interpreter_has_none(self):
        """TASK-231 AC4, for DEF-0186: where sys has no get_int_max_str_digits the key holds None for it and a listing
        still works."""
        with mock.patch.object(ac_tests, 'sys', mock.Mock(spec=['getrecursionlimit'], getrecursionlimit=lambda: 1000)):
            self.assertEqual(ac_tests._state(), (None, 1000))
            out = ac_tests.listing(T, contract(), {P: src(fn('test_a', 'TASK-099 AC1'))}, {})
        self.assertEqual(out['named']['AC1'], [P + '::test_a'])
        self.assertEqual([key[1:] for key in ac_tests._SEEN], [(None, 1000)])

    def test_the_kept_entries_are_dropped_past_the_limit(self):
        """TASK-022 AC6, for DEF-0161's cost: past the limit every entry is dropped, so a later listing parses the
        texts again, and the results stay the same."""
        texts = {'tests/unit/test_%d.py' % i: src(fn('test_a', 'TASK-099 AC1 %d' % i)) for i in range(4)}
        want = ac_tests.listing(T, contract(), texts, {})
        ac_tests._SEEN.clear()
        with mock.patch.object(ac_tests, '_CACHE', 2):
            with mock.patch.object(ac_tests.ast, 'parse', wraps=ast.parse) as parse:
                got = ac_tests.listing(T, contract(), texts, {})
                again = ac_tests.listing(T, contract(), texts, {})
            self.assertLessEqual(len(ac_tests._SEEN), 2)
        self.assertEqual(parse.call_count, 8)
        self.assertEqual((got, again), (want, want))

    def test_a_str_subclass_is_not_answered_from_a_kept_text(self):
        """TASK-231 AC1, for DEF-0161's cost and DEF-0186: a str subclass that compares equal to a kept text is parsed
        by its own content, and is not kept."""
        kept = src(fn('test_a', 'TASK-099 AC1'))

        class Alike(str):
            def __eq__(self, other):
                return True

            def __hash__(self):
                return hash(kept)
        ac_tests.listing(T, contract(), {P: kept}, {})
        out = ac_tests.listing(T, contract(), {P: Alike(src(fn('test_a', 'TASK-099 AC2')))}, {})
        self.assertEqual((out['named']['AC1'], out['named']['AC2']), ([], [P + '::test_a']))
        self.assertEqual([key[0] for key in ac_tests._SEEN], [kept])


if __name__ == '__main__':
    unittest.main()
