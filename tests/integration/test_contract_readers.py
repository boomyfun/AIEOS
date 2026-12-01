"""Integration tests of the readers of a task contract's text (task TASK-186, AC1 to AC3): G0's layout rules, which
live in the workflow as two copies of parse_contract, aieos_bootstrap.task_contract.parse_contract and
aieos_bootstrap.base_inputs._parse_contract_text. The workflow's text cannot be run here, so this module holds a copy
of G0's function and holds that copy to both workflow copies by their syntax trees. The copies are not one shared
reader. Read only; each test names its criteria in its own docstring."""

import ast
import pathlib
import random
import re
import textwrap
import unittest

from aieos_bootstrap import base_inputs
from aieos_bootstrap import task_contract as tc

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROPERTIES = ROOT / 'tests' / 'property' / 'test_task_contract_properties.py'
FIELDS = ('task', 'base_commit', 'write_set', 'forbidden')
BASE = 'f' * 40
SEGMENTS = ['src', 'tests', 'docs', 'a', 'b_c', 'x.py', 'y-z', '**', '*.md']
CASES = 50
COMMITTED_FLOOR = 178  # the contracts under docs/tasks when TASK-186 was written; a contract is not removed


def parse_contract(text):
    """The fields G0 needs, from the contract's fixed layout; anything unexpected fails (fail closed)."""
    out = {'task': None, 'base_commit': None, 'write_set': [], 'forbidden': []}
    section = sub = None
    for raw in text.split('\n'):
        if not raw.strip() or raw.lstrip().startswith('#'):
            continue
        indent = len(raw) - len(raw.lstrip(' '))
        line = raw.strip()
        if indent == 0:
            section, sub = line.split(':', 1)[0], None
            if section == 'task':
                out['task'] = line.split(':', 1)[1].strip()
            continue
        if section == 'input_state' and indent == 2 and line.startswith('base_commit:'):
            out['base_commit'] = line.split(':', 1)[1].strip()
        elif section == 'write_set' and indent == 2:
            sub = line.split(':', 1)[0]
        elif section == 'write_set' and sub == 'paths' and indent == 4 and line.startswith('- '):
            out['write_set'].append(line[2:].strip())
        elif section == 'forbidden' and indent == 2 and line.startswith('- '):
            out['forbidden'].append(line[2:].strip())
    for k in ('task', 'base_commit'):
        if not out[k]:
            raise SystemExit('G0 FAIL: contract field missing: ' + k)
    if not re.fullmatch(r'[0-9a-f]{40}', out['base_commit']):
        raise SystemExit('G0 FAIL: base_commit is not a full commit id')
    if not out['write_set'] or not out['forbidden']:
        raise SystemExit('G0 FAIL: contract write_set or forbidden empty or not found')
    return out


def items(rng):
    return ['/'.join(rng.choice(SEGMENTS) for _ in range(rng.randint(1, 3))) for _ in range(rng.randint(1, 5))]


def template(ws, fb, extra=''):
    return ('task: TASK-071\ninput_state:\n  base_commit: ' + BASE + '\nwrite_set:\n  paths:\n' +
            ''.join('    - %s\n' % i for i in ws) + 'forbidden:\n' + ''.join('  - %s\n' % i for i in fb) + extra)


def source(path):
    return pathlib.Path(path).read_bytes().decode('utf-8')


def named(text, name):
    """The syntax trees, as text, of the module-level definitions and assignments of text that bind name."""
    out = []
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            out.append(ast.dump(node))
        elif isinstance(node, ast.Assign) and [t.id for t in node.targets if isinstance(t, ast.Name)] == [name]:
            out.append(ast.dump(node))
    return out


def committed():
    """(group, task id, text) of every contract file in the tree, under docs/tasks and under the state folder."""
    out = []
    for folder in ('docs', '.aieos'):
        for path in sorted((ROOT / folder / 'tasks').glob('TASK-*.yaml')):
            out.append((folder, path.stem, source(path)))
    return out


def templates():
    rng = random.Random(71)
    return [('template', 'TASK-071', template(items(rng), items(rng))) for _ in range(CASES)]


def by_g0(text):
    """G0's four fields of text, or None where G0 fails."""
    try:
        k = parse_contract(text)
    except SystemExit:
        return None
    return tuple(k[f] for f in FIELDS)


class AC1TheHeldCopy(unittest.TestCase):

    def test_the_held_copy_equals_both_workflow_copies(self):
        """TASK-186 AC1: the workflow holds two copies of parse_contract, equal as text, and the syntax tree of each,
        docstring included, equals that of this module's parse_contract."""
        wf = source(ROOT / '.github' / 'workflows' / 'aieos-checks.yml')
        copies = [textwrap.dedent(m.group(0))
                  for m in re.finditer(r'^( *)def parse_contract\(text\):\n(?:\1    .*\n|\n)*', wf, re.M)]
        self.assertEqual(len(copies), 2)
        self.assertEqual(copies[0], copies[1])
        held = named(source(__file__), 'parse_contract')
        self.assertEqual(len(held), 1)
        for n, copy in enumerate(copies):
            with self.subTest(copy=n):
                self.assertEqual(named(copy, 'parse_contract'), held)

    def test_the_templates_are_the_property_modules(self):
        """TASK-186 AC1: BASE, SEGMENTS, CASES, items and template here have the syntax trees of the property module's,
        so the template texts compared below are the ones that module generates."""
        here, there = source(__file__), source(PROPERTIES)
        for name in ('BASE', 'SEGMENTS', 'CASES', 'items', 'template'):
            with self.subTest(name=name):
                found = named(there, name)
                self.assertEqual(len(found), 1)
                self.assertEqual(named(here, name), found)


class AC2TaskContract(unittest.TestCase):

    def test_task_contract_reads_g0s_fields(self):
        """TASK-186 AC2: over every committed contract and every template text, where task_contract gives "read", G0
        reads the same task, base_commit, write_set and forbidden, and where G0 fails task_contract does not read; it
        reads at least the committed contracts of the floor and every template text."""
        counts = {}
        for group, tid, text in committed() + templates():
            with self.subTest(group=group, task=tid):
                g0 = by_g0(text)
                r = tc.parse_contract(text, tid)
                if r['result'] == 'read':
                    self.assertEqual(g0, tuple(r[f] for f in FIELDS))
                    counts[group] = counts.get(group, 0) + 1
                if g0 is None:
                    self.assertNotEqual(r['result'], 'read')
        self.assertGreaterEqual(counts.get('docs', 0), COMMITTED_FLOOR)
        self.assertEqual(counts.get('template', 0), CASES)

    def test_where_the_readers_refuse(self):
        """TASK-186 AC2: texts G0 fails are not read by task_contract; G0 is the wider of the two: a stray top-level
        line is read by G0 and refused by task_contract."""
        good = template(['src/x.py'], ['docs/**'])
        both = [template([], ['docs/**']), template(['src/x.py'], []), good.replace(BASE, BASE[:39]),
                good.replace('task: TASK-071\n', ''), good.replace('  base_commit: ' + BASE + '\n', '')]
        for n, text in enumerate(both):
            with self.subTest(case=n):
                self.assertIsNone(by_g0(text))
                self.assertEqual(tc.parse_contract(text, 'TASK-071')['result'], 'unreadable')
        wider = good + 'Bad line\n'
        self.assertEqual(by_g0(wider), by_g0(good))
        self.assertEqual(tc.parse_contract(wider, 'TASK-071')['result'], 'unreadable')


class AC3BaseInputs(unittest.TestCase):

    def test_base_inputs_reads_g0s_fields_where_it_reads(self):
        """TASK-186 AC3: over every committed contract and every template text, base_inputs either reads the same four
        fields as G0 or stops with a first finding that starts with "contract:"; it reads at least one committed
        contract and at least one template text. It reads a narrower subset of YAML than G0."""
        counts = {}
        for group, tid, text in committed() + templates():
            with self.subTest(group=group, task=tid):
                try:
                    v = base_inputs._parse_contract_text(text)
                except base_inputs._Stop as stop:
                    self.assertTrue(stop.findings[0].startswith('contract:'), stop.findings[0])
                    continue
                self.assertEqual((v['task'], v['input_state']['base_commit'], v['write_set']['paths'],
                                  v['forbidden']), by_g0(text))
                counts[group] = counts.get(group, 0) + 1
        self.assertGreater(counts.get('docs', 0), 0)
        self.assertGreater(counts.get('template', 0), 0)


class AC8OwnTests(unittest.TestCase):

    def test_contract_readers_tests_name_their_criteria(self):
        """TASK-186 AC8: every test function of this module names "TASK-186 ACn" in its own docstring and no other
        task's AC in qualified form."""
        tree = ast.parse(source(__file__))
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test')]:
            doc = ' '.join((ast.get_docstring(fn) or '').split())
            with self.subTest(test=fn.name):
                self.assertTrue(re.findall(r'TASK-186 AC[0-9]+', doc))
                self.assertEqual(re.findall(r'TASK-(?!186 )[0-9]+ AC[0-9]+', doc), [])


if __name__ == '__main__':
    unittest.main()
