"""Assertion check of a changed test file, per function and per position (DEF-0047 F4).

The line checker used for TASK-020 compared assertion lines by content and by their net count, so an assertion removed
in one test passed when an equal line stood elsewhere, or when another assertion was added. This module compares, for
each function, method and class body, the ordered list of its entries: assert statements; calls of an attribute whose
name starts with "assert" or is "fail" or "skipTest"; raises of SkipTest or AssertionError; and calls, by name,
self.name or cls.name, of a function or method defined in the same file whose own body holds one of those. It reports
every removed, changed or added entry, a removed function, a changed decorator and a name defined twice, whose later
definitions are compared as name#2 and so on. Run with two file paths, old then new, it prints the findings; with no
argument it runs its own tests. It reads the two files as text and writes nothing.

Limits: an entry left unchanged but made unreachable (a return before it, a loop or data it depends on changed, a
condition around it) is not seen; the arguments of an entry are compared as syntax, not by value; a helper is followed
one level only, and a helper from another file or called through another object is not counted. Other forms, such as a
raise of another exception or an assertion function imported from elsewhere, are not counted. A name defined twice is
reported even when the two texts are equal."""
import ast
import difflib
import pathlib
import re
import sys
import unittest


def _is_assertion(node):
    if isinstance(node, ast.Assert):
        return True
    if isinstance(node, ast.Raise):
        raised = node.exc.func if isinstance(node.exc, ast.Call) else node.exc
        return (isinstance(raised, ast.Name) and raised.id in ('SkipTest', 'AssertionError')
                or isinstance(raised, ast.Attribute) and raised.attr in ('SkipTest', 'AssertionError'))
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and (node.func.attr.startswith('assert') or node.func.attr in ('fail', 'skipTest')))


def _called_name(node):
    """The name of a call by name, self.name or cls.name; None for any other node."""
    if not isinstance(node, ast.Call):
        return None
    if isinstance(node.func, ast.Name):
        return node.func.id
    if (isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)
            and node.func.value.id in ('self', 'cls')):
        return node.func.attr
    return None


def _own_assertions(function, helpers=frozenset()):
    """The entries of a function or class body in source order, those of functions and classes defined inside it left
    out; helpers names the functions whose calls are entries too."""
    out = []

    def walk(node):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            if _is_assertion(child) or _called_name(child) in helpers:
                out.append(ast.dump(child))
            walk(child)

    walk(function)
    return out


def helper_names(text):
    """The names of the functions and methods of a source text whose own body holds an assertion form (one level: a
    function that only calls such a function is not named)."""
    return {node.name for node in ast.walk(ast.parse(text))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and _own_assertions(node)}


def functions(text, helpers=frozenset()):
    """{qualified name: (entries, decorators)} and the names defined more than once, of a source text. Statements at
    module level that are not inside any function are kept under the name "<module>"."""
    found, seen, twice = {}, {}, []

    def visit(node, prefix):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = prefix + child.name
                seen[name] = seen.get(name, 0) + 1
                if seen[name] > 1:
                    twice.append(name)
                    name = '%s#%d' % (name, seen[name])
                decorators = [ast.dump(d) for d in child.decorator_list]
                found[name] = (_own_assertions(child, helpers), decorators)
                visit(child, name + '.')
            else:
                visit(child, prefix)

    tree = ast.parse(text)
    visit(tree, '')
    found['<module>'] = (_own_assertions(tree, helpers), [])
    return found, sorted(set(twice))


def findings(old_text, new_text):
    """The findings of a change from old_text to new_text; an empty list when no entry, decorator or function of the old
    text is removed or changed, none is added and no name is defined twice. A helper of either text counts in both."""
    helpers = helper_names(old_text) | helper_names(new_text)
    old, old_twice = functions(old_text, helpers)
    new, new_twice = functions(new_text, helpers)
    out = ['%s: defined more than once' % n for n in sorted(set(old_twice) | set(new_twice))]
    for name in sorted(set(old) | set(new)):
        if name not in new:
            out.append('%s: removed (%d assertions)' % (name, len(old[name][0])))
            continue
        if name not in old:
            out.append('%s: added (%d assertions)' % (name, len(new[name][0])))
            continue
        if old[name][1] != new[name][1]:
            out.append('%s: decorators changed' % name)
        before, after = old[name][0], new[name][0]
        for tag, i, j, k, m in difflib.SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
            if tag in ('delete', 'replace'):
                out.extend('%s: assertion %d removed or changed' % (name, n + 1) for n in range(i, j))
            if tag in ('insert', 'replace'):
                out.extend('%s: new assertion at %d' % (name, n + 1) for n in range(k, m))
    return out


# The assertion pattern, the pass condition and the listed lines of TASK-020's line checker (AC9 of that task), kept to
# show what it missed: it passed when the count of assertion calls was not lower; a missing base line was only listed.
OLD_PATTERN = re.compile(r'\bself\.assert\w+\(|\bassert\b')


def old_method_passes(old_text, new_text):
    count = lambda text: sum(len(OLD_PATTERN.findall(line)) for line in text.split('\n'))
    return count(new_text) >= count(old_text)


def gone_lines(old_text, new_text):
    new = new_text.split('\n')
    return [line for line in old_text.split('\n') if OLD_PATTERN.search(line) and line not in new]


BASE = '''import unittest


class T(unittest.TestCase):
    def test_a(self):
        value = 1
        self.assertEqual(value, 1)

    def test_b(self):
        value = 1
        self.assertTrue(value)
'''
# The removed assertion of test_a stands as an equal line in test_b: no base line is missing and the count is kept.
HIDDEN = BASE.replace('''        self.assertEqual(value, 1)

    def test_b''', '''
    def test_b''').replace('''        self.assertTrue(value)
''', '''        self.assertTrue(value)
        self.assertEqual(value, 1)
''')
# The removed assertion of test_a is offset by another assertion added in test_b: the count is kept.
OFFSET = BASE.replace('        self.assertEqual(value, 1)\n', '').replace(
    '        self.assertTrue(value)\n', '        self.assertTrue(value)\n        self.assertIsNotNone(value)\n')


class AssertionPositionTest(unittest.TestCase):
    def test_an_unchanged_text_gives_no_finding(self):
        self.assertEqual(findings(BASE, BASE), [])

    def test_a_changed_assertion_is_found(self):
        changed = BASE.replace('self.assertTrue(value)', 'self.assertFalse(value)')
        self.assertEqual(findings(BASE, changed), ['T.test_b: assertion 1 removed or changed',
                                                   'T.test_b: new assertion at 1'])

    def test_a_removal_hidden_by_an_equal_line_elsewhere_is_found(self):
        self.assertTrue(old_method_passes(BASE, HIDDEN))
        self.assertEqual(gone_lines(BASE, HIDDEN), [])
        self.assertEqual(findings(BASE, HIDDEN), ['T.test_a: assertion 1 removed or changed',
                                                  'T.test_b: new assertion at 2'])

    def test_a_removal_offset_by_an_added_assertion_is_found(self):
        self.assertTrue(old_method_passes(BASE, OFFSET))
        self.assertEqual(gone_lines(BASE, OFFSET), ['        self.assertEqual(value, 1)'])
        self.assertEqual(findings(BASE, OFFSET), ['T.test_a: assertion 1 removed or changed',
                                                  'T.test_b: new assertion at 2'])

    def test_a_removed_test_and_a_skip_are_found(self):
        removed = BASE[:BASE.index('    def test_b')]
        self.assertEqual(findings(BASE, removed), ['T.test_b: removed (1 assertions)'])
        skipped = BASE.replace('    def test_b', '    @unittest.skip("x")\n    def test_b')
        self.assertEqual(findings(BASE, skipped), ['T.test_b: decorators changed'])
        for line in ("self.skipTest('x')", "raise unittest.SkipTest('x')"):
            inside = BASE.replace('        self.assertEqual', '        %s\n        self.assertEqual' % line)
            self.assertEqual(findings(BASE, inside), ['T.test_a: new assertion at 1'], line)

    def test_a_second_definition_of_a_test_is_found(self):
        twice = BASE + '\n    def test_b(self):\n        pass\n'
        self.assertIn('T.test_b: defined more than once', findings(BASE, twice))
        removed = twice.replace('        self.assertTrue(value)\n', '')
        self.assertEqual(findings(twice, removed), ['T.test_b: defined more than once',
                                                    'T.test_b: assertion 1 removed or changed'])

    def test_an_assertion_in_a_class_body_is_found(self):
        with_assert = BASE.replace('class T(unittest.TestCase):\n', 'class T(unittest.TestCase):\n    assert True\n')
        self.assertEqual(findings(with_assert, BASE), ['T: assertion 1 removed or changed'])

    def test_a_removed_raise_of_assertion_error_is_found(self):
        raising = BASE.replace('        self.assertEqual(value, 1)\n',
                               "        if value != 1:\n            raise AssertionError('value')\n")
        passing = BASE.replace('        self.assertEqual(value, 1)\n', '        if value != 1:\n            pass\n')
        self.assertEqual(findings(raising, passing), ['T.test_a: assertion 1 removed or changed'])

    def test_a_removed_call_of_a_helper_of_the_file_is_found(self):
        helper = '\n\ndef check(value):\n    assert value\n'
        calling = BASE.replace('        self.assertTrue(value)\n', '        check(value)\n') + helper
        dropped = calling.replace('        check(value)\n', '        value\n')
        self.assertEqual(findings(calling, dropped), ['T.test_b: assertion 1 removed or changed'])
        method = BASE.replace('        self.assertTrue(value)\n', '        self.check(value)\n')
        method += '\n    def check(self, value):\n        self.assertTrue(value)\n'
        self.assertEqual(findings(method, method.replace('        self.check(value)\n', '        value\n')),
                         ['T.test_b: assertion 1 removed or changed'])

    def test_a_call_of_a_function_without_entries_gives_no_finding(self):
        touching = BASE.replace('        self.assertEqual', '        touch(value)\n        self.assertEqual')
        touching += '\n\ndef touch(value):\n    return value\n'
        self.assertEqual(findings(touching, touching.replace('        touch(value)\n', '')), [])


if __name__ == '__main__':
    if len(sys.argv) == 3:
        for line in findings(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'),
                             pathlib.Path(sys.argv[2]).read_text(encoding='utf-8')):
            print(line)
    else:
        unittest.main()
