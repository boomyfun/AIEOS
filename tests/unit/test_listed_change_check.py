"""Tests of listed_change_check.safe (task TASK-258, AC1 to AC5)."""
import ast
import io
import types
import unittest
from pathlib import Path

from aieos_bootstrap import listed_change_check as lcc, metrics_report

ROOT = Path(__file__).resolve().parents[2]
BASE = '''import ast
import json
import re
from pathlib import Path
from aieos_bootstrap import records

ROOT = Path(__file__).resolve().parents[2]
_X = re.compile('a')
LIMIT = 3


def helper(x):
    return records.check_log(x)


def caller(x):
    return helper(x)


class Log:
    def __init__(self):
        self.lines = []

    def add(self, x):
        self.lines.append(x)

    def count(self):
        return len(self.lines)
'''


def changed(extra):
    """The base text with the statements of extra added at the end."""
    return BASE + '\n\n' + extra + '\n'


class Interface(unittest.TestCase):
    def test_the_return_type_is_a_bool_and_unchanged_text_is_safe(self):
        self.assertIs(lcc.safe(BASE, BASE), True)
        self.assertIs(lcc.safe(BASE, changed('X = 1')), True)

    def test_arguments_of_another_type_and_text_that_does_not_parse_give_false(self):
        for base, new in ((None, BASE), (BASE, None), (b'x = 1', BASE), (BASE, b'x = 1'), (1, 2), (BASE, 'def (:'),
                          ('def (:', BASE), (BASE, BASE + 'x = = 1')):
            self.assertIs(lcc.safe(base, new), False)

    def test_a_str_subclass_is_not_a_str(self):
        class S(str):
            pass
        self.assertIs(lcc.safe(S(BASE), BASE), False)
        self.assertIs(lcc.safe(BASE, S(BASE)), False)

    def test_deep_nesting_gives_false_and_does_not_raise(self):
        self.assertIs(lcc.safe(BASE, BASE + 'x = ' + '(' * 400 + '1' + ')' * 400 + '\n'), False)
        self.assertIs(lcc.safe(BASE, BASE + 'x = ' + '-' * 5000 + '1\n'), False)
        self.assertIs(lcc.safe(BASE, BASE + 'def f():\n    return ' + '-' * 5000 + '1\n'), False)


class Imports(unittest.TestCase):
    def test_an_added_removed_changed_or_reordered_import_is_refused(self):
        self.assertIs(lcc.safe(BASE, 'import os\n' + BASE), False)
        self.assertIs(lcc.safe(BASE, BASE.replace('import json\n', '')), False)
        self.assertIs(lcc.safe(BASE, BASE.replace('import json\n', 'import json as j\n')), False)
        self.assertIs(lcc.safe(BASE, BASE.replace('import ast\nimport json\n', 'import json\nimport ast\n')), False)

    def test_an_import_in_a_function_is_refused(self):
        self.assertIs(lcc.safe(BASE, changed('def f():\n    import os\n    return os')), False)
        self.assertIs(lcc.safe(BASE, changed('def f():\n    from os import path\n    return path')), False)

    def test_a_base_that_imports_a_module_outside_the_whitelist_is_not_open(self):
        for mod in ('pickle', 'operator', 'warnings', 'sys', 'os', 'subprocess', 'importlib', 'builtins', 'gc', 'inspect',
                    'ctypes'):
            text = 'import %s\n\nX = 1\n' % mod
            self.assertIs(lcc.safe(text, text), False, mod)
        text = 'from unittest import mock\n\nX = 1\n'
        self.assertIs(lcc.safe(text, text), False)


class Grammar(unittest.TestCase):
    def refused(self, extra, base=BASE):
        self.assertIs(lcc.safe(base, base + '\n\n' + extra + '\n'), False, extra)

    def test_forbidden_names_and_dunders_are_refused(self):
        for src in ('def f(x):\n    return getattr(x, "a")', 'def f(x):\n    return vars(x)', 'def f():\n    return globals()',
                    'def f():\n    return locals()', 'def f(x):\n    return eval(x)', 'def f(x):\n    exec(x)',
                    'def f(x):\n    return compile(x, "a", "exec")', 'def f(x):\n    return open(x)',
                    'def f(x):\n    setattr(x, "a", 1)', 'def f(x):\n    delattr(x, "a")', 'def f(x):\n    return type(x)',
                    'def f(x):\n    return x.__class__', 'def f(x):\n    return x.__dict__',
                    'def f():\n    return __import__("os")', 'def f():\n    return __builtins__',
                    'def f(x):\n    return input(x)', 'def f():\n    breakpoint()', 'def f(x):\n    return memoryview(x)',
                    'def f(x):\n    return x.patch', 'def f(x):\n    return mock(x)', 'def f(x):\n    return monkeypatch(x)',
                    'def f(x):\n    return MagicMock(x)'):
            self.refused(src)

    def test_decorators_annotations_and_default_calls_are_refused(self):
        for src in ('@staticmethod\ndef f():\n    pass', 'def f(a: int):\n    pass', 'def f() -> int:\n    return 1',
                    'x: int = 1', 'def f(a=records.check_log(b"")):\n    pass', 'def f(a=helper(1)):\n    pass',
                    'def f():\n    global X\n    X = 1', 'def f():\n    def g():\n        nonlocal x\n    return g',
                    'f = lambda a=helper(1): a', 'class C(metaclass=type):\n    pass', 'class C(Log):\n    pass',
                    '@staticmethod\nclass C:\n    pass', 'class C:\n    x = helper(1)'):
            self.refused(src)

    def test_module_level_code_other_than_definitions_and_constants_is_refused(self):
        for src in ('X = re.compile("b")', 'X = helper(1)', 'X = [helper(1)]', 'helper(1)', 'if LIMIT:\n    X = 1',
                    'for i in (1, 2):\n    X = i', 'try:\n    X = 1\nexcept Exception:\n    pass', 'with open("a") as f:\n    pass',
                    'X = Y = helper(1)', 'x, y = 1, 2'):
            self.refused(src)

    def test_a_new_constant_a_new_def_and_a_new_class_are_safe(self):
        for src in ('Y = 4', 'Z = (1, 2, "a")', 'W = {"a": 1}', 'def g(a, b=1):\n    return a + b',
                    'class D(Exception):\n    """doc"""', 'class T(object):\n    A = 1\n\n    def m(self):\n        self.x = 1'):
            self.assertIs(lcc.safe(BASE, changed(src)), True, src)

    def test_a_negative_constant_and_a_pass_body_are_not_in_the_grammar(self):
        self.refused('X = -1')
        self.refused('class D(Exception):\n    pass')

    def test_re_compile_is_a_seeded_pair_and_other_re_calls_are_not(self):
        self.assertIs(lcc.safe(BASE, changed('def f():\n    return re.compile("a")')), True)
        self.refused('def f():\n    return re.sub("a", "b", "c")')

    def test_attribute_chains_cannot_reach_modules_or_builtins(self):
        for src in ('def f():\n    return (0 for _ in ()).gi_frame.f_globals.get("records").SOME_LIST.append(1)',
                    'def f():\n    e = (0 for _ in ()).gi_frame.f_builtins.get("exec")\n    return e("1")',
                    'def f():\n    return Path("a").parser.sys.modules.pop("x")', 'def f(x):\n    return x.anything'):
            self.refused(src)

    def test_the_builtins_that_import_or_read_input_are_refused_and_isinstance_cannot_be_bound(self):
        for src in ('def f():\n    return help("antigravity")', 'def f():\n    return license()', 'def f():\n    exit()',
                    'def f():\n    credits()', 'def f():\n    copyright()', 'def f():\n    quit()', 'isinstance = 1',
                    'def f(isinstance):\n    return isinstance', 'def f():\n    isinstance = 1\n    return isinstance'):
            self.refused(src)

    def test_defaults_are_constants_or_tuples_of_constants(self):
        self.assertIs(lcc.safe(BASE, changed('def f(a=(1, 2), b=None):\n    return a')), True)
        for src in ('def f(a=[1]):\n    return a', 'def f(a=-1):\n    return a', 'def f(a={}):\n    return a',
                    'def f():\n    return (lambda a={}: a)'):
            self.refused(src)

    def test_a_module_value_is_read_but_not_bound_to_a_name(self):
        base = BASE.replace('from aieos_bootstrap import records', 'from aieos_bootstrap import metrics_report, records')
        self.assertIs(lcc.safe(base, base + '\n\ndef f():\n    return metrics_report.METRIC_NAMES\n'), True)
        self.assertIs(lcc.safe(base, base + '\n\ndef f():\n    x = metrics_report.METRIC_NAMES\n    return x\n'), False)

    def test_e2_e3_e6_reach_nothing_through_a_module_outside_the_whitelist(self):
        for mod, use in (('pickle', 'pickle.loads(b"x")'), ('operator', 'operator.attrgetter("a")(1)'),
                         ('warnings', 'warnings.sys.modules.pop("x")')):
            base = 'import %s\n\nX = 1\n' % mod
            self.assertIs(lcc.safe(base, base + '\n\ndef f():\n    return %s\n' % use), False, mod)

    def test_the_escapes_of_the_review_of_design_v2_are_refused(self):
        for src in (
                'x: records.check_log(b"").update({}) = None',                           # E1 annotation
                'def f():\n    d = records.SOME\n    d["x"] = 1',                        # E4 alias of a module attribute
                'def f():\n    records.SOME.clear()',                                    # E5 mutating call on a module attribute
                'def f():\n    records.SOME.update({})',                                  # E5 with a whitelisted method name
                'def f():\n    records.SOME_LIST.append(1)',                             # G-c
                'def f():\n    json.encoder.ESCAPE_DCT.update({})',                       # chain of depth 3
                'def f():\n    m = records\n    return m',                               # aliasing a module
                'def f():\n    self = records\n    self.f = 1',                           # G-b
                'def f(self):\n    self.x = 1',                                           # self outside a method
                'class C:\n    def m(self):\n        self = 1',                          # rebinding self
                'class C:\n    def m(this, self):\n        pass',                         # self as another parameter
                'def f():\n    return [records]'):                                       # a bare module in a display
            self.refused(src)

    def test_other_escapes_through_whitelisted_modules_are_refused(self):
        for src in ('def f(x):\n    return json.dump(x, None)', 'def f(x):\n    return json.JSONEncoder',
                    'def f():\n    return re.sub("a", "b", "c")', 'def f():\n    return ast.literal_eval("1")',
                    'def f():\n    return records.build()', 'def f():\n    return ast.Import',
                    'def f(x):\n    return isinstance(x, records.LogReport)'):
            self.refused(src)

    def test_the_ast_classes_are_read_only_as_the_second_argument_of_isinstance(self):
        self.assertIs(lcc.safe(BASE, changed('def f(n):\n    return isinstance(n, ast.Import)')), True)
        self.assertIs(lcc.safe(BASE, changed('def f(n):\n    return isinstance(n, (ast.Import, ast.ImportFrom))')), True)
        self.assertIs(lcc.safe(BASE, changed('def f(n):\n    return isinstance(ast.Import, n)')), False)
        self.assertIs(lcc.safe(BASE, changed('def f(n):\n    return ast.Import')), False)


class AliasRule(unittest.TestCase):
    def test_an_ast_class_in_isinstance_inside_an_assign_is_not_an_alias(self):
        ok = 'def f(t):\n    names = {n.id for n in ast.walk(t) if isinstance(n, ast.Name)}\n    return names'
        self.assertIs(lcc.safe(BASE, changed(ok)), True)

    def test_the_dangerous_neighbours_of_that_form_are_refused(self):
        for src in ('def f(t):\n    x = ast.Name\n    return x',
                    'def f(a):\n    x = (isinstance(a, ast.Name), ast.Import)\n    return x',
                    'def f(a):\n    x = isinstance(a, ast.walk)\n    return x',
                    'def f(a):\n    x = isinstance(ast.Name, a)\n    return x'):
            self.assertIs(lcc.safe(BASE, changed(src)), False, src)


class WritingCalls(unittest.TestCase):
    def refused(self, extra):
        self.assertIs(lcc.safe(BASE, changed(extra)), False, extra)

    def test_method_names_that_write_are_refused_and_are_not_in_the_whitelist(self):
        for name in ('write_text', 'write_bytes', 'open', 'unlink', 'mkdir', 'rmdir', 'rename', 'replace', 'touch', 'chmod',
                     'symlink_to', 'hardlink_to', 'write', 'writelines', 'truncate'):
            self.assertNotIn(name, lcc._METHODS)
            self.refused('def f(x):\n    return x.%s("a")' % name)

    def test_the_review_cases_for_receivers_are_refused(self):
        for src in ('def f(x):\n    return Path(x).write_text("")', 'class C:\n    def m(self):\n        self.p.write_text("")',
                    'def f(obj, fp):\n    return json.dump(obj, fp)', 'def f(x, y):\n    return (x or y).write_text("")',
                    'def f(b):\n    return records.check_log(b).write("")',
                    'def f():\n    p = pathlib.Path("a")\n    p.write_text("")'):
            self.refused(src)

    def test_the_base_forms_of_the_listed_files_are_safe_when_added(self):
        self.assertIs(lcc.safe(BASE, changed('class D:\n    def __init__(self):\n        self.lines = []\n\n'
                                              '    def add(self, x):\n        self.lines.append(x)')), True)
        self.assertIs(lcc.safe(BASE, changed('def f(match):\n    return (match.group(7) or "0")[:6].ljust(6, "0")')), True)
        self.assertIs(lcc.safe(BASE, changed('def g(x):\n    return Path(x).resolve()')), True)
        self.assertIs(lcc.safe(BASE, changed('def g(x):\n    return records.check_log(x).findings()')), True)

    def test_a_seeded_pair_is_safe_and_a_pair_that_is_not_seeded_is_refused(self):
        self.assertIs(lcc.safe(BASE, changed('def g(x):\n    return records.check_log(x)')), True)
        self.assertIs(lcc.safe(BASE, changed('def g(x):\n    return records.other(x)')), False)
        self.assertIs(lcc.safe(BASE, changed('def g(x):\n    return re.match("a", x)')), False)


class Shadowing(unittest.TestCase):
    def test_a_new_def_that_shadows_an_import_read_by_an_inherited_statement_is_refused(self):
        self.assertIs(lcc.safe(BASE, changed('def Path(x):\n    return x')), False)
        self.assertIs(lcc.safe(BASE, changed('def records(x):\n    return x')), False)
        self.assertIs(lcc.safe(BASE, changed('re = 1')), False)

    def test_a_def_inserted_before_the_inherited_call_that_reads_it_is_refused(self):
        new = BASE.replace('ROOT = Path', 'def Path(x):\n    return x\n\n\nROOT = Path')
        self.assertNotEqual(new, BASE)
        self.assertIs(lcc.safe(BASE, new), False)

    def test_a_new_binding_of_a_name_that_an_inherited_statement_reads_is_refused(self):
        self.assertIs(lcc.safe(BASE, changed('def len(x):\n    return 0')), False)
        self.assertIs(lcc.safe(BASE, changed('def caller2(x):\n    return x\n\n\ndef len2(x):\n    return 0')), True)

    def test_rewriting_a_helper_that_the_base_already_bound_is_safe(self):
        new = BASE.replace('    return records.check_log(x)', '    return records.check_log(x or b"")')
        self.assertIs(lcc.safe(BASE, new), True)

    def test_a_function_local_name_is_not_a_binding_of_the_module_but_an_import_name_stays_refused(self):
        self.assertIs(lcc.safe(BASE, changed('def f():\n    item = 1\n    return item')), True)
        self.assertIs(lcc.safe(BASE, changed('def f():\n    Path = 1\n    return Path')), False)

    def test_the_inherited_statements_must_keep_their_order(self):
        new = BASE.replace('def helper(x):\n    return records.check_log(x)\n\n\ndef caller(x):\n    return helper(x)\n',
                           'def caller(x):\n    return helper(x)\n\n\ndef helper(x):\n    return records.check_log(x)\n')
        self.assertNotEqual(new, BASE)
        self.assertIs(lcc.safe(BASE, new), False)


class Removal(unittest.TestCase):
    def test_removing_a_def_that_a_remaining_statement_reads_is_refused(self):
        new = BASE.replace('def helper(x):\n    return records.check_log(x)\n\n\n', '')
        self.assertNotEqual(new, BASE)
        self.assertIs(lcc.safe(BASE, new), False)

    def test_removing_a_def_that_nothing_reads_is_safe(self):
        new = BASE.replace('\n\ndef caller(x):\n    return helper(x)\n', '')
        self.assertNotEqual(new, BASE)
        self.assertIs(lcc.safe(BASE, new), True)

    def test_removing_a_binding_of_a_builtin_name_is_refused(self):
        base = BASE + '\n\ndef len(x):\n    return 0\n'
        self.assertIs(lcc.safe(base, BASE), False)

    def test_removing_a_class_member_that_nothing_reads_is_safe_and_one_that_is_read_is_refused(self):
        new = BASE.replace('    def count(self):\n        return len(self.lines)\n', '')
        self.assertNotEqual(new, BASE)
        self.assertIs(lcc.safe(BASE, new), True)
        base = BASE.replace('        return len(self.lines)\n', '        return self.add(1)\n')
        new = base.replace('    def add(self, x):\n        self.lines.append(x)\n\n', '')
        self.assertNotEqual(new, base)
        self.assertIs(lcc.safe(base, new), False)


class SeedMisses(unittest.TestCase):
    """AC5 (f): adding the statement `_unused = 0` at the end of every def and every method of the two current listed files is safe."""
    FILES = ('src/aieos_bootstrap/metrics_report.py', 'tests/unit/test_metrics_report.py')
    # An exception is named here with the rule that refuses it, and is a dunder, a forbidden name or an annotation; any other is a seed miss.
    EXCEPTIONS = {}

    def targets(self, tree):
        for s in tree.body:
            if type(s) is ast.FunctionDef:
                yield s.name, s
            elif type(s) is ast.ClassDef:
                for m in s.body:
                    if type(m) is ast.FunctionDef:
                        yield s.name + '.' + m.name, m

    def test_every_def_and_method_of_the_two_files_accepts_an_added_statement(self):
        misses = []
        for rel in self.FILES:
            text = (ROOT / rel).read_text(encoding='utf-8')
            lines = text.split('\n')
            for name, node in self.targets(ast.parse(text)):
                indent = ' ' * node.body[0].col_offset
                new = '\n'.join(lines[:node.end_lineno] + [indent + '_unused = 0'] + lines[node.end_lineno:])
                if not lcc.safe(text, new) and (rel, name) not in self.EXCEPTIONS:
                    misses.append((rel, name))
        self.assertEqual(misses, [])


class Whitelists(unittest.TestCase):
    def test_the_whitelists_are_frozensets_of_the_documented_shape(self):
        for const in (lcc._PAIRS, lcc._VALUE_PAIRS, lcc._AST_CLASSES, lcc._METHODS, lcc._FORBIDDEN, lcc._ALLOWED_IMPORTS, lcc._ATTRS,
                      lcc._NO_BIND):
            self.assertIs(type(const), frozenset)
        for pair in lcc._PAIRS | lcc._VALUE_PAIRS | lcc._AST_CLASSES:
            self.assertEqual(len(pair), 2)

    def test_the_attribute_names_do_not_reach_frames_modules_or_builtins(self):
        reaching = {'gi_frame', 'gi_code', 'cr_frame', 'ag_frame', 'f_globals', 'f_builtins', 'f_locals', 'f_back', 'tb_frame', 'tb_next',
                    'parser', '_flavour', 'sys', 'modules', 'builtins'}
        self.assertEqual(lcc._ATTRS & reaching, set())
        self.assertEqual(lcc._ATTRS & lcc._FORBIDDEN, set())
        self.assertEqual(lcc._METHODS & lcc._FORBIDDEN, set())

    def test_the_builtin_names_are_a_fixed_frozenset_that_holds_the_common_ones(self):
        self.assertIs(type(lcc._BUILTINS), frozenset)
        for name in ('len', 'open', 'print', 'str', 'dict', 'Exception', 'ValueError', 'isinstance', 'sorted', 'None'):
            self.assertIn(name, lcc._BUILTINS)

    def test_the_module_imports_only_ast(self):
        tree = ast.parse(Path(lcc.__file__).read_text(encoding='utf-8'))
        imports = [s for s in tree.body if isinstance(s, (ast.Import, ast.ImportFrom))]
        self.assertEqual([a.name for s in imports for a in s.names], ['ast'])


class TASK278Gaps(unittest.TestCase):
    """TASK-278 (DEF-0200): the behaviours of listed_change_check.safe that no test covered. Each test names its AC and the
    point of DEF-0200 it answers; where the module has a stated limit, the test pins the present behaviour and says so."""

    def safe(self, extra, base=BASE):
        return lcc.safe(base, base + '\n\n' + extra + '\n')

    def test_ac1_nested_displays_of_constants(self):
        """TASK-278 AC1, DEF-0200 point 'nested displays of constants'."""
        for src in ('Y = ((1, 2), [3, (4,)])', 'Z = {"a": (1, [2, {3}]), "b": {"c": 1}}'):
            self.assertIs(self.safe(src), True, src)
        for src in ('Y = ((1, helper(2)),)', 'Y = [1, [2, records.check_log(b"")]]', 'Y = {"a": [1, x]}'):
            self.assertIs(self.safe(src), False, src)

    def test_ac2_unittest_testcase_is_a_base_that_is_safe(self):
        """TASK-278 AC2, DEF-0200 point 'unittest.TestCase as a base positively'."""
        base = 'import unittest\n\nX = 1\n'
        ok = 'class T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1, 1)'
        self.assertIs(self.safe(ok, base), True)
        self.assertIs(self.safe('class T(unittest.Mock):\n    def m(self):\n        return 1', base), False)

    def test_ac3_an_augassign_with_a_module_attribute_as_value_or_target_is_refused_and_a_plain_one_is_safe(self):
        """TASK-278 AC3, DEF-0200 point 'an AugAssign alias'. The first refusal (x += records.SOME) is decided by the
        no-alias rule of an AugAssign, which runs first, and would still be refused without that rule, by the value-pair
        whitelist (records.SOME is not in _VALUE_PAIRS); the second (records.A += 1) is decided by the target rule (an
        attribute store is allowed only on self). The input that the no-alias rule alone decides is tested by the TASK-279
        test that follows."""
        self.assertIs(self.safe('def f():\n    x = 0\n    x += 1\n    return x'), True)
        self.assertIs(self.safe('def f():\n    x = 0\n    x += records.SOME\n    return x'), False)
        self.assertIs(self.safe('def f():\n    records.A += 1'), False)

    def test_ac3_an_augassign_of_a_read_module_value_is_refused_by_the_no_alias_rule(self):
        """TASK-279 AC1, DEF-0200 point 'an AugAssign alias' (departure (d1) of the acceptance of TASK-278): the value pair
        metrics_report.METRIC_NAMES may be read, so only the no-alias rule of an AugAssign refuses binding it by +=."""
        base = BASE.replace('from aieos_bootstrap import records', 'from aieos_bootstrap import metrics_report, records')
        self.assertNotEqual(base, BASE)
        self.assertIs(self.safe('def f():\n    return metrics_report.METRIC_NAMES', base), True)
        self.assertIs(self.safe('def f():\n    x = ()\n    x += (1,)\n    return x', base), True)
        self.assertIs(self.safe('def f():\n    x = ()\n    x += metrics_report.METRIC_NAMES\n    return x', base), False)

    def test_ac4_the_names_of_try_handlers_are_judged(self):
        """TASK-278 AC4, DEF-0200 point 'try-handler names'."""
        self.assertIs(self.safe('def f():\n    try:\n        return 1\n    except ValueError as err:\n        return 0'), True)
        for src in ('def f():\n    try:\n        return 1\n    except ValueError as records:\n        return 0',
                    'def f():\n    try:\n        return 1\n    except ValueError as getattr:\n        return 0',
                    'def f():\n    try:\n        return 1\n    except ValueError as __err__:\n        return 0',
                    'def f():\n    try:\n        return 1\n    except getattr:\n        return 0'):
            self.assertIs(self.safe(src), False, src)

    def test_ac5_the_targets_of_with_as_are_judged(self):
        """TASK-278 AC5, DEF-0200 point 'with-as targets'."""
        self.assertIs(self.safe('def f(x):\n    with x as y:\n        return y'), True)
        for src in ('def f(x):\n    with x as records:\n        return 1', 'def f(x):\n    with x as getattr:\n        return 1',
                    'def f(x):\n    with x as __y__:\n        return 1', 'def f(x, y):\n    with x as y.z:\n        return 1'):
            self.assertIs(self.safe(src), False, src)

    def test_ac6_del_is_judged_like_an_assignment_target(self):
        """TASK-278 AC6, DEF-0200 point 'del'."""
        for src in ('def f(x):\n    del x', 'def f():\n    a = [1]\n    del a[0]',
                    'class D:\n    def m(self):\n        self.a = 1\n        del self.a'):
            self.assertIs(self.safe(src), True, src)
        for src in ('def f():\n    del records', 'def f(x):\n    del x.a', 'def f():\n    del getattr'):
            self.assertIs(self.safe(src), False, src)

    def test_ac7_keyword_only_and_lambda_keyword_defaults_are_constants(self):
        """TASK-278 AC7, DEF-0200 point 'keyword-only and lambda keyword defaults'."""
        self.assertIs(self.safe('def f(*, a=1):\n    return a'), True)
        self.assertIs(self.safe('def f():\n    return (lambda *, a=1: a)'), True)
        self.assertIs(self.safe('def f(*, a=helper(1)):\n    return a'), False)
        self.assertIs(self.safe('def f(*, a=[1]):\n    return a'), False)
        self.assertIs(self.safe('def f():\n    return (lambda *, a={}: a)'), False)

    def test_ac8_dict_unpacking_is_refused_at_module_level_and_judged_inside_a_function(self):
        """TASK-278 AC8, DEF-0200 point 'dict ** unpacking'. This is intended behaviour, not a limit. In the ast a ** entry
        of a dict display has the key None; at module level _const_display accepts a dict display only when no key is None,
        so the Assign is refused; inside a function _Judge.expr judges every key that is not None and every value, the
        unpacked operand included, like any other expression."""
        self.assertIs(self.safe('Y = {**{"a": 1}}'), False)
        self.assertIs(self.safe('def f():\n    return {**{"a": 1}}'), True)
        self.assertIs(self.safe('def f(x):\n    return {**vars(x)}'), False)

    def test_ac9_pep_695_type_parameters_are_refused(self):
        """TASK-278 AC9, DEF-0200 point 'PEP 695 type parameters' (a text that does not parse, before Python 3.12, also gives False)."""
        self.assertIs(self.safe('def f[T](x):\n    return x'), False)
        self.assertIs(self.safe('class C[T]:\n    def m(self):\n        return 1'), False)

    def test_ac10_isinstance_with_three_arguments_or_keywords_is_not_the_form(self):
        """TASK-278 AC10, DEF-0200 point 'isinstance with three arguments or with keywords'."""
        self.assertIs(self.safe('def f(x):\n    return isinstance(x, ast.Import)'), True)
        for src in ('def f(x):\n    return isinstance(x, ast.Import, 1)', 'def f(x):\n    return isinstance(x, ast.Import, flag=1)',
                    'def f(x):\n    return isinstance(x, classinfo=ast.Import)'):
            self.assertIs(self.safe(src), False, src)

    def test_ac11_a_class_body_cannot_bind_a_name_that_an_import_binds(self):
        """TASK-278 AC11, DEF-0200 point 'class-body names equal to import names'."""
        self.assertIs(self.safe('class D:\n    A = 1'), True)
        for src in ('class D:\n    records = 1', 'class D:\n    Path = 1', 'class D:\n    def records(self):\n        return 1'):
            self.assertIs(self.safe(src), False, src)

    def test_ac12_removing_a_top_level_constant_or_a_whole_class(self):
        """TASK-278 AC12, DEF-0200 point 'removal of a top-level constant or of a whole class'."""
        self.assertIs(lcc.safe(BASE, BASE.replace('LIMIT = 3\n', '')), True)
        read = BASE + '\n\ndef lim():\n    return LIMIT\n'
        self.assertIs(lcc.safe(read, read.replace('LIMIT = 3\n', '')), False)
        no_class = BASE[:BASE.index('class Log:')].rstrip() + '\n'
        self.assertIs(lcc.safe(BASE, no_class), True)
        used = BASE + '\n\ndef make():\n    return Log()\n'
        self.assertIs(lcc.safe(used, used[:used.index('class Log:')] + used[used.index('def make'):]), False)

    def test_ac13_the_names_of_defs_dunder_or_forbidden(self):
        """TASK-278 AC13, DEF-0200 point 'dunder or forbidden names of defs inside a class body'. A def at module level or
        inside a function is refused by such a name. The third assertion pins limit (6) of docs/runs/TASK-258-acceptance.md,
        an accepted limit, and does not approve it: a method of such a name is not refused by its name."""
        self.assertIs(self.safe('def getattr(x):\n    return 1'), False)
        self.assertIs(self.safe('def f():\n    def getattr():\n        return 1\n    return 1'), False)
        self.assertIs(self.safe('class D:\n    def getattr(self):\n        return 1\n\n    def __class__(self):\n        return 1'),
                      True)

    def test_ac14_the_shared_state_limit_is_pinned(self):
        """TASK-278 AC14, DEF-0200 point 'the shared-state limit of AC4 (iii)': an object that a whitelisted function
        returns can be changed in place by a whitelisted method; this is a stated limit of the module and the test pins the
        present behaviour (True), it does not approve it."""
        for call in ('d.update({"a": 1})', 'd.pop("a")', 'd.setdefault("a", 1)'):
            self.assertIs(self.safe('def f():\n    d = json.loads("{}")\n    %s\n    return d' % call), True, call)

    def test_ac15_an_unvetted_base_is_not_judged_again(self):
        """TASK-278 AC15, DEF-0200 point 'an unvetted base'. It pins limit (1) of docs/runs/TASK-258-acceptance.md, by
        design, and does not approve it: a base statement that the grammar would refuse is inherited and not judged again,
        while a new or changed statement is judged in full."""
        unvetted = BASE + '\n\nX = helper(1)\n\n\ndef risky(x):\n    return eval(x)\n'
        self.assertIs(lcc.safe(unvetted, unvetted), True)
        self.assertIs(lcc.safe(unvetted, unvetted + '\nY = 2\n'), True)
        self.assertIs(lcc.safe(unvetted, unvetted + '\n\ndef g(x):\n    return eval(x)\n'), False)

    def test_ac16_six_uses_of_unbound_os_gc_inspect_ctypes_and_subprocess_are_refused_and_a_bare_use_is_not(self):
        """TASK-278 AC16, DEF-0200 point 'os, gc, inspect, ctypes and subprocess used in a changed body of a base that does
        not import them'. It asserts six uses only: five calls whose method name is not in _METHODS (os.getcwd, gc.collect,
        inspect.stack, ctypes.CDLL and subprocess.run) and one call on an attribute read whose attribute name is not in
        _ATTRS (os.environ) are refused. It does not assert that every call or attribute read on these names is refused
        (departure (d1) of docs/runs/TASK-279-acceptance.md). The last assertion (TASK-279 AC2) pins the present behaviour
        and does not approve it: a bare use of such a name, which the base does not bind, is not refused."""
        for use in ('os.getcwd()', 'os.environ.get("a")', 'gc.collect()', 'inspect.stack()', 'ctypes.CDLL(None)',
                    'subprocess.run(["x"])'):
            self.assertIs(self.safe('def f():\n    return %s' % use), False, use)

        self.assertIs(self.safe('def f():\n    return os'), True)

    def test_receiver_a_read_module_value_is_safe_and_a_whitelisted_method_on_a_receiver_holding_it_is_refused(self):
        """TASK-280 AC1, DEF-0200 point 'the receiver finding': reading R2 of the module allows a method call only on a
        receiver that holds no import-bound name except as the callee of a pair call (_Judge.receiver_ok). The value pair
        metrics_report.METRIC_NAMES may be read, but a whitelisted method (append, startswith) called on a receiver that
        holds it is refused: the read itself, a BoolOp that holds it, or a Subscript of it."""
        base = BASE.replace('from aieos_bootstrap import records', 'from aieos_bootstrap import metrics_report, records')
        self.assertNotEqual(base, BASE)
        self.assertIs(self.safe('def f():\n    return metrics_report.METRIC_NAMES', base), True)
        for src in ('def f():\n    metrics_report.METRIC_NAMES.append(1)',
                    'def f(x):\n    return (x or metrics_report.METRIC_NAMES).append(1)',
                    'def f():\n    return metrics_report.METRIC_NAMES[0].startswith("a")'):
            self.assertIs(self.safe(src, base), False, src)

    def test_ac17_the_two_names_state_the_positive_control_and_the_refusal(self):
        """TASK-278 AC17, DEF-0200 point 'the two incomplete names': the two tests are named for what they assert."""
        text = Path(__file__).read_text(encoding='utf-8')
        for old, new in (('test_a_pair_that_is_not_seeded_is_refused',
                          'test_a_seeded_pair_is_safe_and_a_pair_that_is_not_seeded_is_refused'),
                         ('test_removing_a_class_member_that_is_read_is_refused',
                          'test_removing_a_class_member_that_nothing_reads_is_safe_and_one_that_is_read_is_refused')):
            self.assertNotIn('def ' + old + '(', text)
            self.assertIn('def ' + new + '(', text)


class TASK305Gaps(unittest.TestCase):
    def test_every_value_pair_is_immutable_through_and_through(self):
        """TASK-305 AC1, DEF-0209 points 1 to 4, DEF-0240 (6): the current value of each value pair is a constant of an
        immutable type or a tuple or frozenset of such values (see the Limits of listed_change_check.py)."""
        def frozen(v):
            return type(v) in (str, bytes, int, float, complex, bool, type(None), type(Ellipsis)) or (
                type(v) in (tuple, frozenset) and all(frozen(x) for x in v))

        modules = {'metrics_report': metrics_report}
        self.assertTrue(lcc._VALUE_PAIRS)
        for module, name in lcc._VALUE_PAIRS:
            self.assertTrue(frozen(getattr(modules[module], name)), (module, name))

    def test_a_value_pair_name_is_rebound_only_to_a_tuple_of_constants(self):
        """TASK-305 AC1: a changed top-level statement may bind a value pair's name only to a tuple display of constants."""
        base = BASE + '\n\nMETRIC_NAMES = ("a", "b")\n'
        for src in ('METRIC_NAMES = ["a"]', 'METRIC_NAMES = ("a", ["b"])', 'def METRIC_NAMES():\n    return 1',
                    'class METRIC_NAMES(object):\n    names = []'):
            self.assertIs(lcc.safe(base, BASE + '\n\n' + src + '\n'), False, src)
        self.assertIs(lcc.safe(base, BASE + '\n\nMETRIC_NAMES = ("c", ("d",))\n'), True)
        self.assertIs(lcc.safe(base, BASE + '\n\nMETRIC_NAMES = ("c", "d")\n'), True)

    def test_a_call_of_unittest_main_in_a_changed_statement_is_refused(self):
        """TASK-305 AC1, DEF-0209 point 5: unittest.main(...).module holds a module object."""
        base = BASE.replace('import re\n', 'import re\nimport unittest\n')
        self.assertNotEqual(base, BASE)
        for src in ('def f():\n    return unittest.main(exit=False).module',
                    'def f():\n    x = unittest.main(exit=False)\n    return x.module', 'def f():\n    unittest.main()'):
            self.assertIs(lcc.safe(base, base + '\n\n' + src + '\n'), False, src)
        self.assertIs(lcc.safe(base, base + '\n\nclass T(unittest.TestCase):\n    def test_a(self):\n        self.assertEqual(1, 1)\n'), True)

    def test_the_result_of_unittest_main_holds_the_module(self):
        """DEF-0240 (5): the result of unittest.main holds the module it was given in .module (Reading R2 says so)."""
        m = types.ModuleType('m')
        runner = unittest.TextTestRunner(stream=io.StringIO())
        result = unittest.main(module=m, argv=['prog'], exit=False, testRunner=runner)
        self.assertIs(result.module, m)


if __name__ == '__main__':
    unittest.main()
