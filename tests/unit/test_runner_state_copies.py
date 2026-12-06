"""Drift guard of the state helpers that conformance test modules each carry (DEF-0036; DEF-0046 F2; DEF-0182).

The copies stay: the CI import rule refuses a module shared between test files and tests/ has no package file
(decision D-3599). This module fails when two copies of one name differ, when a listed module lacks its copy or
defines it twice, and when any other .py file under tests/, at any depth, binds one of the names, so a copy cannot
drift silently. A name counts when a statement at module level binds it, in any way that can be read without running
the code: def, async def, class, every name stored or deleted by an assignment, an augmented or annotated assignment
with a value, a for, with, walrus or comprehension target, an import, an except name, a match capture or a type alias,
also inside the bodies of module-level if, for, while, try, with and match statements; not inside a def, an async def,
a class or a lambda. It counts more than a copy needs, which can only make it fail, never pass wrongly. Forms that only
a run shows (exec, eval, setattr, globals(), vars(), locals(), __dict__, a star import) are not read here. A .py file
that does not parse or decode makes the guard fail; it is never skipped. It reads the files as text and writes
nothing."""
import ast
import copy
import pathlib
import sys
import unittest
from unittest import mock

TESTS = pathlib.Path(__file__).resolve().parents[1]
THREE = ('integration/test_governor_conformance.py', 'integration/test_runner_rc_run.py',
         'integration/test_runner_run.py')
FOUR = THREE + ('integration/test_runner_risk_run.py',)
SEVEN = FOUR + ('integration/test_runner_cb_run.py', 'property/test_runner_cb_properties.py',
                'unit/test_runner_cb.py')
COPIED = {
    'ADV_02_SHA256': SEVEN, 'CB_SET_SHA256': SEVEN, 'GOVERNOR_IDS': THREE, 'RC_STATE_IDS': THREE,
    'RISK_01_SHA256': FOUR, 'cb_record': SEVEN, 'cb_state': SEVEN, 'present_results': THREE, 'rc_state': THREE,
    'resume_check_record': THREE, 'risk_state': FOUR,
}
BODIES = ('body', 'orelse', 'finalbody', 'handlers', 'cases')
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _statements(body):
    """The statements of a module body and, inside module-level if, for, while, try, with and match statements (any
    nesting), the statements of their bodies, else parts, handlers and cases; def, async def and class bodies are not
    entered."""
    for node in body:
        yield node
        if isinstance(node, SCOPES):
            continue
        for field in ('body', 'orelse', 'finalbody'):
            yield from _statements(getattr(node, field, []))
        for handler in getattr(node, 'handlers', []):
            yield from _statements(handler.body)
        for case in getattr(node, 'cases', []):
            yield from _statements(case.body)


def _expression_names(node):
    """The names stored or deleted inside one tree, not entering a lambda, a def or a class (a walrus, a comprehension
    target, a type alias name, a match capture are found here)."""
    stack = [node]
    while stack:
        current = stack.pop()
        if isinstance(current, ast.Lambda):
            stack.append(current.args)
            continue
        if isinstance(current, SCOPES):
            continue
        if isinstance(current, ast.Name) and isinstance(current.ctx, (ast.Store, ast.Del)):
            yield current.id
        if type(current).__name__ in ('MatchAs', 'MatchStar'):
            if isinstance(current.name, str):
                yield current.name
        elif type(current).__name__ == 'MatchMapping' and isinstance(current.rest, str):
            yield current.rest
        stack.extend(ast.iter_child_nodes(current))


def _header(node):
    """The statement without its bodies, else parts, handlers and cases: its own targets and expressions."""
    shallow = copy.copy(node)
    for field in BODIES:
        if hasattr(shallow, field):
            setattr(shallow, field, [])
    return shallow


def _scope_names(node):
    """The names a def, an async def or a class binds in the module: its own name, the names its decorators, default
    values, annotations, bases and keywords bind (a walrus runs in the module), and the names its body declares global;
    the rest of its body is not entered."""
    pieces = list(node.decorator_list)
    if isinstance(node, ast.ClassDef):
        pieces += node.bases + node.keywords
    else:
        pieces += [node.args] + ([node.returns] if node.returns else [])
    names = [node.name] + [n for piece in pieces for n in _expression_names(piece)]
    return names + [n for sub in ast.walk(node) if isinstance(sub, ast.Global) for n in sub.names]


def _bindings(node):
    """(name, dump) for every name one statement binds by itself, not through the statements in its bodies."""
    if isinstance(node, SCOPES):
        return [(name, ast.dump(node)) for name in _scope_names(node)]
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return [((a.asname or a.name.split('.')[0]), ast.dump(node)) for a in node.names if a.name != '*']
    if isinstance(node, ast.AnnAssign) and node.value is None:
        return [(name, ast.dump(node)) for name in _expression_names(node.annotation)]
    shallow = _header(node)
    out = [(name, ast.dump(shallow)) for name in _expression_names(shallow)]
    for handler in getattr(node, 'handlers', []):
        if handler.name:
            out.append((handler.name, ast.dump(_header(handler))))
        out.extend((name, ast.dump(_header(handler))) for name in _expression_names(handler.type or ast.Pass()))
    for case in getattr(node, 'cases', []):
        names = list(_expression_names(case.pattern)) + list(_expression_names(case.guard or ast.Pass()))
        out.extend((name, ast.dump(case.pattern)) for name in names)
    return out


def definitions(text):
    """{name: [dump of each statement that binds it]} for the module-level statements of a source text and those in the
    bodies of module-level compound statements; line numbers do not enter a dump. An annotated assignment with no value
    binds no target, but a name bound inside its annotation (a walrus) still counts; a def, an async def and a class
    bind their name, the names bound in their decorators, defaults, annotations and bases, and the names their body
    declares global."""
    found = {}
    for node in _statements(ast.parse(text).body):
        for name, dump in _bindings(node):
            found.setdefault(name, []).append(dump)
    return found


def differences(sources):
    """The drift findings over {folder/module file name: source text}; an empty list when every copy agrees."""
    out = []
    parsed = {module: definitions(text) for module, text in sources.items()}
    for name, modules in sorted(COPIED.items()):
        dumps = []
        for module in modules:
            got = parsed.get(module, {}).get(name, [])
            if len(got) != 1:
                out.append('%s: %s defines it %d times' % (name, module, len(got)))
            dumps.extend(got)
        if len(set(dumps)) > 1:
            out.append('%s: the copies differ' % name)
        for module, found in sorted(parsed.items()):
            if name in found and module not in modules:
                out.append('%s: %s also defines it' % (name, module))
    return out


def tree_sources():
    """Every .py file under tests/, at any depth, by its path from tests/ ('unit/test_x.py'): a file that does not
    decode or parse makes the guard fail and is never skipped (DEF-0182)."""
    return {p.relative_to(TESTS).as_posix(): p.read_text(encoding='utf-8') for p in sorted(TESTS.rglob('*.py'))}


def names_of(text):
    return sorted(definitions(text))


class StandInFile:
    """A stand-in for a file of a tests folder: its path from the folder and its bytes; nothing is written to disk."""

    def __init__(self, rel, data):
        self.rel, self.data = rel, data

    def __lt__(self, other):
        return self.rel < other.rel

    def relative_to(self, root):
        return pathlib.PurePosixPath(self.rel)

    def read_text(self, encoding):
        return self.data.decode(encoding)


class StandInRoot:
    """A stand-in for the tests folder: rglob records the pattern it is given and answers the files whose name ends as
    the pattern does after its star."""

    def __init__(self, files):
        self.files, self.patterns = files, []

    def rglob(self, pattern):
        self.patterns.append(pattern)
        return [f for f in self.files if f.rel.endswith(pattern[1:])]


class StateHelperCopiesTest(unittest.TestCase):
    def test_the_copies_agree(self):
        self.assertEqual(differences(tree_sources()), [])

    def test_a_changed_copy_is_found(self):
        for module in SEVEN:
            sources = tree_sources()
            changed = sources[module].replace("return 'null'", "return 'none'", 1)
            self.assertNotEqual(changed, sources[module], module)
            sources[module] = changed
            self.assertTrue([f for f in differences(sources) if f.endswith(': the copies differ')], module)

    def test_a_missing_and_an_extra_copy_are_found(self):
        sources = tree_sources()
        sources['integration/test_runner_risk_run.py'] = ''
        sources['unit/test_extra.py'] = 'def cb_record():\n    return []\n'
        found = differences(sources)
        self.assertIn('risk_state: integration/test_runner_risk_run.py defines it 0 times', found)
        self.assertIn('cb_record: unit/test_extra.py also defines it', found)

    def test_a_annotated_assignment_counts_with_a_value_only(self):
        self.assertEqual(names_of("A: str = 'x'\nB: str\n"), ['A'])
        self.assertEqual(names_of('B: (y := 1)\n'), ['y'])

    def test_b_def_async_def_and_class_count(self):
        text = 'def a():\n    pass\nasync def b():\n    pass\nclass C:\n    pass\n'
        self.assertEqual(names_of(text), ['C', 'a', 'b'])

    def test_c_tuple_list_and_starred_targets_count(self):
        self.assertEqual(names_of('A, (B, *C) = 1, (2, 3)\n[D, E] = 4, 5\n'), ['A', 'B', 'C', 'D', 'E'])

    def test_d_chained_augmented_and_deleted_names_count(self):
        self.assertEqual(names_of('A = B = 1\nC += 1\ndel D\n'), ['A', 'B', 'C', 'D'])

    def test_e_bodies_of_if_try_and_with_are_entered(self):
        text = ("if x:\n    A = 1\nelse:\n    B = 2\ntry:\n    def C():\n        pass\nexcept E:\n    D = 3\nelse:\n"
                "    G = 5\nfinally:\n    F = 4\nwith open as f:\n    H = 6\n")
        self.assertEqual(names_of(text), ['A', 'B', 'C', 'D', 'F', 'G', 'H', 'f'])

    def test_f_bodies_of_for_while_and_async_forms_are_entered(self):
        text = ("for i in x:\n    A = 1\nelse:\n    B = 2\nwhile y:\n    C = 3\nelse:\n    D = 4\n"
                "async for j in z:\n    E = 5\nasync with w as k:\n    F = 6\n")
        self.assertEqual(names_of(text), ['A', 'B', 'C', 'D', 'E', 'F', 'i', 'j', 'k'])

    def test_g_nested_bodies_are_entered(self):
        self.assertEqual(names_of('if x:\n    for i in y:\n        try:\n            A = 1\n        finally:\n'
                                  '            B = 2\n'), ['A', 'B', 'i'])

    def test_h_loop_with_walrus_comprehension_and_import_names_count(self):
        text = "(a := 1)\nr = [q for q in s]\nimport os.path\nimport sys as t\nfrom m import n, o as p\n"
        self.assertEqual(names_of(text), ['a', 'n', 'os', 'p', 'q', 'r', 't'])

    def test_i_an_except_name_counts(self):
        self.assertEqual(names_of('try:\n    pass\nexcept E as exc:\n    pass\n'), ['exc'])

    @unittest.skipUnless(sys.version_info >= (3, 10), 'match needs Python 3.10')
    def test_j_a_match_statement_and_its_captures_count(self):
        text = ("match v:\n    case [A, *B]:\n        C = 1\n    case {'k': D, **E}:\n        pass\n"
                "    case F:\n        pass\n")
        self.assertEqual(names_of(text), ['A', 'B', 'C', 'D', 'E', 'F'])

    @unittest.skipUnless(sys.version_info >= (3, 11), 'except* needs Python 3.11')
    def test_k_an_except_star_body_and_name_count(self):
        self.assertEqual(names_of('try:\n    pass\nexcept* E as exc:\n    A = 1\n'), ['A', 'exc'])

    @unittest.skipUnless(sys.version_info >= (3, 12), 'type needs Python 3.12')
    def test_l_a_type_alias_counts(self):
        self.assertEqual(names_of('type A = int\n'), ['A'])

    def test_m_a_name_in_a_def_a_class_or_a_lambda_is_not_a_copy(self):
        text = ("def f():\n    cb_record = 1\n    def cb_state():\n        pass\nclass K:\n    rc_state = 1\n"
                "g = lambda: (z := 1)\n")
        self.assertEqual(names_of(text), ['K', 'f', 'g'])

    def test_s_a_walrus_in_a_default_a_decorator_an_annotation_a_base_or_a_lambda_default_counts(self):
        text = ("def f(a=(A := 1), *, b: (B := int) = 2) -> (C := int):\n    pass\n@(D := wrap)\nasync def g():\n"
                "    pass\nclass K((E := object), metaclass=(F := type)):\n    pass\nh = lambda x=(G := 1): x\n")
        self.assertEqual(names_of(text), ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'K', 'f', 'g', 'h'])

    def test_t_a_name_a_def_or_a_method_declares_global_counts(self):
        text = "def f():\n    global A, B\n    A = 1\nclass K:\n    def m(self):\n        global C\n"
        self.assertEqual(names_of(text), ['A', 'B', 'C', 'K', 'f'])

    def test_u_a_walrus_in_an_except_clause_counts(self):
        self.assertEqual(names_of('try:\n    pass\nexcept (w := E):\n    pass\n'), ['w'])

    @unittest.skipUnless(sys.version_info >= (3, 10), 'match needs Python 3.10')
    def test_v_a_walrus_in_a_case_guard_counts(self):
        self.assertEqual(names_of('match v:\n    case x if (g := 1):\n        pass\n'), ['g', 'x'])

    def test_w_a_name_is_counted_once_for_each_statement_that_binds_it(self):
        text = ("if x:\n    A = 1\ntry:\n    B = 1\nexcept E as C:\n    D = 1\nfinally:\n    F = 1\nwith o as W:\n"
                "    G = 1\nfor i in x:\n    H = 1\n")
        counts = {name: len(dumps) for name, dumps in definitions(text).items()}
        self.assertEqual(counts, dict.fromkeys(['A', 'B', 'C', 'D', 'F', 'W', 'G', 'i', 'H'], 1))
        self.assertEqual(len(definitions('A = 1\nif x:\n    A = 2\n')['A']), 2)

    def test_n_forms_that_only_a_run_shows_are_not_read(self):
        text = ("exec('A = 1')\nsetattr(m, 'B', 1)\nglobals()['C'] = 1\nvars()['D'] = 1\nm.__dict__['E'] = 1\n"
                "from m import *\n")
        self.assertEqual(names_of(text), [])

    def test_o_a_listed_module_with_an_async_an_emptied_or_an_annotated_copy_is_judged(self):
        sources = tree_sources()
        module = 'unit/test_runner_cb.py'
        original = sources[module]
        sources[module] = original + '\nasync def cb_record():\n    return 1\n'
        self.assertIn('cb_record: %s defines it 2 times' % module, differences(sources))
        sources[module] = ''
        self.assertIn('cb_record: %s defines it 0 times' % module, differences(sources))
        sources[module] = original.replace('ADV_02_SHA256 = ', 'ADV_02_SHA256: str = ', 1)
        self.assertNotEqual(sources[module], original)
        self.assertIn('ADV_02_SHA256: the copies differ', differences(sources))

    def test_p_places_are_read_by_tree_sources_at_any_depth(self):
        names = ('unit/test_a.py', 'unit/sub/helper.py', 'conftest.py', 'conformance/fixtures/data.py')
        root = StandInRoot([StandInFile(n, b'rc_state = 1\n') for n in names] +
                           [StandInFile('unit/notes.txt', b'rc_state = 1\n')])
        with mock.patch.dict(globals(), {'TESTS': root}):
            sources = tree_sources()
            found = differences(sources)
        self.assertEqual(root.patterns, ['*.py'])  # the one pattern tree_sources asks for leaves notes.txt out
        self.assertEqual(sorted(sources), ['conformance/fixtures/data.py', 'conftest.py', 'unit/sub/helper.py',
                                           'unit/test_a.py'])
        for module in sources:
            self.assertIn('rc_state: %s also defines it' % module, found)

    def test_q_the_real_tree_reaches_every_folder_of_tests(self):
        keys = tree_sources()
        for module in SEVEN + ('unit/test_runner_state_copies.py',):
            self.assertIn(module, keys)
        for depth in (0, 1, 2):
            self.assertTrue([k for k in keys if k.count('/') == depth], 'no file at depth %d' % depth)

    def test_r_a_file_that_does_not_parse_or_decode_fails_the_guard(self):
        root = StandInRoot([StandInFile('helper.py', b'def (:\n')])
        with mock.patch.dict(globals(), {'TESTS': root}):
            with self.assertRaises(SyntaxError):  # from ast.parse, in definitions()
                differences(tree_sources())
        root = StandInRoot([StandInFile('helper.py', b'x = 1\n\xff\xfe\n')])
        with mock.patch.dict(globals(), {'TESTS': root}):
            with self.assertRaises(UnicodeDecodeError):  # from bytes.decode with the encoding tree_sources passes
                tree_sources()


if __name__ == '__main__':
    unittest.main()
