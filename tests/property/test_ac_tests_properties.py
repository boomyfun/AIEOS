"""Property tests of aieos_bootstrap.ac_tests (task TASK-022, and task TASK-178 AC2: an oracle over structured data),
standard library only, with fixed seeds.

For random well-formed inputs: every criterion of the G2 tests gate is either named by a counting test or reported
untested, never both; adding a test whose docstring names every criterion qualified by the task leaves no untested
finding; the result does not depend on the order of the tests mapping; and a record is returned exactly when there
are findings, in the form of specification 2 section 6.2. Each test names its criteria in its own docstring."""

import random
import sys
import unittest

from aieos_bootstrap import ac_tests, records

SEEDS = (1, 2, 3, 5, 8, 13, 21, 34)
ROUNDS = 30
TASKS = ('TASK-097', 'TASK-098', 'TASK-099')


def random_input(rng):
    task = rng.choice(TASKS)
    acs = ['AC%d' % n for n in rng.sample(range(1, 15), rng.randint(0, 6))]
    g2 = rng.sample(acs, rng.randint(0, len(acs)))
    c = {'acceptance_criteria': [{a: 'text ' + a} for a in acs],
         'verification_plan': [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G2', 'check': 'tests', 'args': g2}],
         'constitution': ['INV-001']}
    paths = ['tests/unit/test_%d.py' % k for k in range(rng.randint(1, 4))]
    tests = {}
    for p in paths:
        funcs = []
        for k in range(rng.randint(0, 4)):
            words = []
            for _ in range(rng.randint(0, 3)):
                ac = 'AC%d' % rng.randint(1, 15)
                words.append(rng.choice([ac, rng.choice(TASKS) + ' ' + ac, 'TASK-096 ' + ac, 'note']))
            doc = ' '.join(words)
            name = 'test_%d' % k if rng.random() < 0.7 else 'test_ac%d_%d' % (rng.randint(1, 15), k)
            funcs.append('def %s():\n    """%s"""\n' % (name, doc) if doc else 'def %s():\n    pass\n' % name)
        tests[p] = '\n\n'.join(funcs) + '\n'
    ws = {t: rng.sample(paths, rng.randint(0, len(paths))) for t in TASKS}
    return task, c, tests, ws


def g2_of(c):
    out = []
    for gate in c['verification_plan']:
        if gate['gate'] == 'G2' and gate['check'] == 'tests':
            out += [a for a in gate.get('args', []) if a not in out]
    return out


NAMES = ('test_a', 'test_b', 'test_ac3_c', 'test_ac7', 'Case', 'Other', 'helper')
CLASSES = ('Case', 'Other', 'test_a', 'helper')
NAME_CRITERIA = {'test_ac3_c': 'AC3', 'test_ac7': 'AC7'}
BINDINGS = ('{0} = 1', 'del {0}', 'import {0}', 'from os import path as {0}', 'for {0} in ():\n    pass',
            'if x:\n    {0} = 1', '({0} := 1)', '{0} += 1', '{0}: int = 1', 'with x as {0}:\n    pass',
            'try:\n    pass\nexcept Exception as {0}:\n    pass', 'match x:\n    case {0}:\n        pass',
            'if x:\n    def {0}():\n        pass', 'while x:\n    class {0}:\n        pass',
            'class {0}:\n    pass', '@({0} := x)\ndef reads():\n    pass', 'def reads(a=({0} := 1)):\n    pass')
# A walrus in a comprehension is a syntax error in a class body, and a star import is one outside a module's scope.
MODULE_BINDINGS = ('[({0} := y) for y in ()]',)
STARS = ('from os import *', 'if x:\n    from os import *')
READS = ('x = {0}', '{0}.y = 1', 'def reads():\n    {0} = 1', 'x = [{0} for {0} in ()]', '{0}: int')


def random_tokens(rng):
    tokens = []
    for _ in range(rng.randint(0, 3)):
        ac = 'AC%d' % rng.randint(1, 8)
        tokens.append(rng.choice([('bare', ac), ('qualified', rng.choice(TASKS), ac),
                                  ('qualified', 'TASK-096', ac), ('task', rng.choice(TASKS)), ('note',)]))
    return tokens


def random_scope(rng, classes, bindings):
    """Statements of one scope as data: ('def', name, tokens, keyword), ('class', name, statements), ('bind', name,
    text) that discards its name, ('star', '*', text) that discards everything before it (a module's scope only, where
    classes is true) and ('read', name, text) that discards nothing."""
    out = []
    for _ in range(rng.randint(0, 7)):
        kinds = ['def', 'def', 'def', 'def', 'bind', 'bind', 'read'] + (['class', 'class', 'class'] if classes else [])
        kind = rng.choice(kinds + (['star'] if classes and rng.random() < 0.3 else []))
        if kind == 'def':
            out.append(('def', rng.choice(NAMES), random_tokens(rng), rng.choice(['def', 'def', 'async def'])))
        elif kind == 'class':
            out.append(('class', rng.choice(CLASSES), random_scope(rng, False, bindings)))
        elif kind == 'star':
            out.append(('star', '*', rng.choice(STARS)))
        else:
            name = rng.choice(NAMES)
            forms = READS if kind == 'read' else bindings + (MODULE_BINDINGS if classes else ())
            out.append((kind, name, rng.choice(forms).format(name)))
    return out


def words_of(token):
    if token[0] == 'task':
        return token[1] + ','
    return ' '.join(token[1:]) if token[0] != 'note' else 'note'


def render(statements, pad=''):
    lines = []
    for statement in statements:
        if statement[0] == 'def':
            words = ' '.join(words_of(token) for token in statement[2])
            lines.append(pad + '%s %s():' % (statement[3], statement[1]))
            lines.append(pad + ('    """%s"""' % words if words else '    pass'))
        elif statement[0] == 'class':
            lines.append(pad + 'class %s:' % statement[1])
            lines.append(pad + '    pass')
            lines.extend(render(statement[2], pad + '    '))
        else:
            lines.extend(pad + line for line in statement[2].split('\n'))
    return lines


def last_held(statements):
    held = {}
    for statement in statements:
        if statement[0] in ('def', 'class'):
            held[statement[1]] = statement
        elif statement[0] == 'bind':
            held.pop(statement[1], None)
        elif statement[0] == 'star':
            held.clear()
    return held


# TASK-184: the later bindings that put no ast.Name of their target into the module.
NAME_FREE = ('import {0}', 'from os import path as {0}', 'try:\n    pass\nexcept Exception as {0}:\n    pass',
             'match x:\n    case {0}:\n        pass', 'if x:\n    def {0}():\n        pass',
             'while x:\n    class {0}:\n        pass', 'class {0}:\n    pass')


def used_names(statements):
    """The names the data's bindings and reads use as names, in every scope."""
    out = set()
    for statement in statements:
        if statement[0] == 'class':
            out |= used_names(statement[2])
        elif statement[0] in ('bind', 'read') and statement[2] not in {f.format(statement[1]) for f in NAME_FREE}:
            out.add(statement[1])
    return out


def counted_tests(statements):
    """(key part, name, tokens) of the tests that count, read from the data."""
    out = []
    used = used_names(statements)
    for name, statement in last_held(statements).items():
        if statement[0] == 'def' and name.startswith('test'):
            out.append((name, name, statement[2]))
        elif statement[0] == 'class' and name not in used:
            for inner, found in last_held(statement[2]).items():
                if found[0] == 'def' and inner.startswith('test'):
                    out.append((name + '.' + inner, inner, found[2]))
    return out


def expected_result(task, contract, modules, write_sets):
    """The naming rules of the module's docstring, written again over the data."""
    acs = [next(iter(a)) for a in contract['acceptance_criteria']]
    named = {ac: set() for ac in acs}
    ambiguous = set()
    for path, statements in modules.items():
        owners = [t for t, paths in write_sets.items() if path in paths]
        for part, name, tokens in counted_tests(statements):
            key = path + '::' + part
            counted = {token[2] for token in tokens if token[0] == 'qualified' and token[1] == task}
            bare = {token[1] for token in tokens if token[0] == 'bare'}
            if name in NAME_CRITERIA:
                bare.add(NAME_CRITERIA[name])
            if bare and not any(token[0] in ('qualified', 'task') for token in tokens) and task in owners:
                if len(owners) == 1:
                    counted |= bare
                else:
                    ambiguous.add(key)
            for ac in counted:
                if ac in named:
                    named[ac].add(key)
    return ({ac: sorted(named[ac]) for ac in acs}, sorted(ambiguous),
            [ac for ac in g2_of(contract) if not named[ac]])


class LastBindingProperties(unittest.TestCase):

    def test_the_listing_equals_an_oracle_over_the_data(self):
        """TASK-178 AC2 and TASK-184 AC1: for random modules with repeated names, repeated classes and later bindings,
        the named, ambiguous and untested results equal those computed from the data the source was rendered from."""
        self.compare_with_the_oracle(BINDINGS)

    @unittest.skipUnless(sys.version_info >= (3, 12), 'a type alias statement needs Python 3.12')
    def test_the_listing_equals_the_oracle_with_type_aliases(self):
        """TASK-178 AC2 and TASK-184 AC1: the same comparison with a type alias statement among the later bindings."""
        self.compare_with_the_oracle(BINDINGS + ('type {0} = int',) * 6)

    def compare_with_the_oracle(self, bindings):
        seen = {'ambiguous': 0, 'named': 0, 'untested': 0, 'discarded': 0}
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS * 4):
                task = rng.choice(TASKS)
                acs = ['AC%d' % n for n in rng.sample(range(1, 9), rng.randint(1, 6))]
                c = {'acceptance_criteria': [{a: 'text ' + a} for a in acs],
                     'verification_plan': [{'gate': 'G0', 'check': 'scope'},
                                           {'gate': 'G2', 'check': 'tests',
                                            'args': rng.sample(acs, rng.randint(0, len(acs)))}],
                     'constitution': ['INV-001']}
                paths = ['tests/unit/test_%d.py' % k for k in range(rng.randint(1, 3))]
                modules = {p: random_scope(rng, True, bindings) for p in paths}
                tests = {p: '\n'.join(render(modules[p])) + '\n' for p in paths}
                ws = {t: rng.sample(paths, rng.randint(0, len(paths))) for t in TASKS}
                named, ambiguous, untested = expected_result(task, c, modules, ws)
                out = ac_tests.listing(task, c, tests, ws)
                self.assertEqual((out['named'], out['ambiguous'], [f['ref'] for f in out['findings']]),
                                 (named, ambiguous, untested), tests)
                self.assertEqual({f['kind'] for f in out['findings']} - {'untested'}, set())
                seen['ambiguous'] += bool(ambiguous)
                seen['named'] += any(named.values())
                seen['untested'] += bool(untested)
                seen['discarded'] += any(sum(s[0] == 'def' for s in m) > len(last_held(m)) for m in modules.values())
        self.assertTrue(all(seen.values()), seen)


class Properties(unittest.TestCase):

    def test_a_disturbed_class_is_untested(self):
        """TASK-184 AC8: over generated modules of classes, each disturbance of AC1 to AC5 discards exactly what the
        rules name, and none discards nothing."""
        path = 'tests/unit/test_m.py'
        c = {'acceptance_criteria': [{'AC1': 'text'}],
             'verification_plan': [{'gate': 'G2', 'check': 'tests', 'args': ['AC1']}], 'constitution': ['INV-001']}
        one = {'use': ('x = %s\n', '%s.y = 1\n', 'def f():\n    return %s\n', 'class S(h.f(%s)):\n    pass\n'),
               'class decorator': ('@dec\n',), 'method decorator': ('    @dec\n',), 'base': ('(object)', '(h.Base)')}
        every = {'store': ('o.test_q = 1\n', 'del o.test_q\n', 'def f(o):\n    type(o).test_q = None\n',
                           'o.__code__ = 1\n'),
                 'form': ('x = setattr\n', 'x.__dict__\n', 'from m import vars\n', 'x.modules\n', 'x.f_locals\n',
                          'import os\ngetattr(os, "a")\n', 'getattr(o, "__delattr__")\n',
                          'patch.object(o, "test_q")\n', 'unittest = 1\n', 'p.object(o, *("test_q",))\n',
                          'import unittest.mock as unittest\n'),
                 'keyword': ('class K(metaclass=M):\n    pass\n',)}
        other = {'imported': ('import test_m\n', 'from test_m import C0\n'),
                 'string': ('x = "test_m"\n', 'x = "unit.test_m.C0"\n')}
        kinds = ('none',) + tuple(one) + tuple(every) + tuple(other)
        seen = set()
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS * 3):
                classes = ['C%d' % k for k in range(rng.randint(1, 3))]
                methods = ('test_m', 'test_n')
                kept = {(name, m) for name in classes for m in methods}
                files, kind, tail = {}, rng.choice(kinds), ''
                x = rng.choice(classes)
                text = rng.choice((one.get(kind) or every.get(kind) or other.get(kind) or ('',)))
                if kind == 'use':
                    tail = text % x
                if kind == 'method decorator':
                    kept.discard((x, 'test_m'))
                elif kind in one:
                    kept -= {(x, m) for m in methods}
                elif kind in every:
                    tail, kept = text, set()
                elif kind in other:
                    files['tests/unit/test_other.py'], kept = text, set()
                body = ''
                for name in classes:
                    mine = name == x
                    body += text if mine and kind == 'class decorator' else ''
                    body += 'class %s%s:\n' % (name, text if mine and kind == 'base' else '')
                    for m in methods:
                        body += text if mine and kind == 'method decorator' and m == 'test_m' else ''
                        body += '    def %s(self):\n        """TASK-099 AC1"""\n' % m
                files[path] = body + tail
                out = ac_tests.listing('TASK-099', c, files, {})
                self.assertEqual(out['named']['AC1'], sorted('%s::%s.%s' % ((path,) + k) for k in kept), files)
                seen.add(kind)
        self.assertEqual(seen, set(kinds))

    def test_named_or_untested_never_both(self):
        """TASK-022 AC3 and TASK-022 AC12: each G2 tests criterion is named by a counting test or reported untested, never
        both, and nothing else is reported."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                task, c, tests, ws = random_input(rng)
                out = ac_tests.listing(task, c, tests, ws)
                untested = [f['ref'] for f in out['findings']]
                self.assertEqual({f['kind'] for f in out['findings']} - {'untested'}, set())
                for ac in g2_of(c):
                    self.assertNotEqual(bool(out['named'][ac]), ac in untested)
                self.assertEqual(sorted(untested), sorted(set(untested)))

    def test_a_qualified_test_for_every_criterion_leaves_none_untested(self):
        """TASK-022 AC2 and TASK-022 AC12: adding a test whose docstring names every criterion qualified by the task leaves no
        untested finding."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                task, c, tests, ws = random_input(rng)
                acs = [next(iter(a)) for a in c['acceptance_criteria']]
                doc = ' '.join('%s %s' % (task, a) for a in acs) or 'nothing'
                tests = dict(tests, **{'tests/unit/test_all.py': 'def test_all():\n    """%s"""\n' % doc})
                self.assertEqual(ac_tests.listing(task, c, tests, ws)['findings'], [])

    def test_order_of_the_tests_mapping_does_not_matter(self):
        """TASK-022 AC4 and TASK-022 AC12: the result does not depend on the order of the tests mapping or of the write sets."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                task, c, tests, ws = random_input(rng)
                items = list(tests.items())
                rng.shuffle(items)
                wsi = list(ws.items())
                rng.shuffle(wsi)
                self.assertEqual(ac_tests.listing(task, c, dict(items), dict(wsi)), ac_tests.listing(task, c, tests, ws))

    def test_a_record_exactly_when_there_are_findings(self):
        """TASK-022 AC5 and TASK-022 AC12: a record is returned exactly when there are findings, and check_record finds nothing
        in it."""
        for seed in SEEDS:
            rng = random.Random(seed)
            for _ in range(ROUNDS):
                task, c, tests, ws = random_input(rng)
                findings = ac_tests.listing(task, c, tests, ws)['findings']
                rec = ac_tests.listing_record(task, 'v1', findings, 'p', 'deterministic_tool_external_ci')
                self.assertEqual(rec is None, not findings)
                if rec is not None:
                    self.assertEqual(records.check_record(rec), [])


if __name__ == '__main__':
    unittest.main()
