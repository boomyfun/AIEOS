"""Unit tests of the granted reading of one drafting task (task TASK-374; specification 2 section 7.1; decision matrix
row A106): adapter_declaration.holds_grant and granted_reading. The read of the policy file is a stand-in; the cases of
launcher.start stand in tests/unit/test_launcher.py. Each test names its criterion in its own docstring."""

import ast
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import adapter_declaration
from aieos_bootstrap import claude_code_shell_allow as shell_allow

HERE = pathlib.Path(__file__).resolve()
GRANT = 'granted_work: [drafting]\n'
ITEM = ('  - adapter: unit\n    tier: T3\n    configuration: {runtime: unit, platform: windows-native, version: 1.0, '
        'settings: sha256:abc}\n    capabilities: {}\n    assurance: {preventive: none, runtime: none, posthoc: none}\n'
        '    max_risk: low\n')
SECOND = ITEM.replace('adapter: unit', 'adapter: other')
LIST = 'adapters:\n' + ITEM
NOTE = '# granted_work: the owner\'s decisions A74 and A106\n'
NAMES = ['docs/proposals/INT-007-concept.md']
OLD = ['docs/proposals/INT-007-%s.md' % part for part in ('requirement', 'specifications', 'tasks')]  # until TASK-378
SHOWN = ('declaration: granted reading: critical for this task alone, the drafting of INT-007 (granted_work in the '
         'policy file)')
GRANTED = {'before the list': GRANT + LIST, 'after the list': LIST + GRANT,
           'a comment that names it': NOTE + LIST + GRANT, 'before another key': LIST + GRANT + 'shell_allow:\n',
           'a blank line and a comment after it': LIST + GRANT + '\n  # end\n'}
NOT_GRANTED = {
    'absent': LIST, 'only a comment': NOTE + LIST, 'twice': GRANT + LIST + GRANT,
    'a trailing space': LIST + 'granted_work: [drafting] \n',
    'a comment on the line': LIST + 'granted_work: [drafting] # A106\n',
    'a space before the colon': LIST + 'granted_work : [drafting]\n', 'no space': LIST + 'granted_work:[drafting]\n',
    'two spaces': LIST + 'granted_work:  [drafting]\n', 'spaces in the list': LIST + 'granted_work: [ drafting ]\n',
    'capitals': LIST + 'Granted_Work: [drafting]\n', 'a hyphen': LIST + 'granted-work: [drafting]\n',
    'quotes': LIST + '"granted_work": [drafting]\n', 'a quoted name': LIST + 'granted_work: ["drafting"]\n',
    'no list': LIST + 'granted_work: drafting\n', 'an empty list': LIST + 'granted_work: []\n',
    'another name': LIST + 'granted_work: [software]\n',
    'a further name': LIST + 'granted_work: [drafting, software]\n',
    'a block list': LIST + 'granted_work:\n  - drafting\n', 'indented': '  granted_work: [drafting]\n' + LIST,
    'a second in another spelling': LIST + GRANT + 'granted-work: []\n',
    'a second with a space': LIST + GRANT + 'granted_work : [drafting]\n',
    'a second in capitals': LIST + GRANT + 'GRANTED_WORK: []\n',
    'a longer key beside it': LIST + GRANT + 'granted_work_note: x\n',
    'inside the list': 'adapters:\n' + ITEM + GRANT + SECOND,
    'before an indented line': GRANT + '  more\n' + LIST}


class Pure(unittest.TestCase):
    def test_the_one_form_is_a_grant(self):
        """TASK-374 AC1: the exact line is a grant before the list, after it, beside a comment that names it."""
        for name, text in GRANTED.items():
            with self.subTest(name=name):
                self.assertIs(adapter_declaration.holds_grant(text), True)
                self.assertEqual(adapter_declaration.declared_max_risk(text, 'unit')['max_risk'], 'low')

    def test_everything_else_is_no_grant(self):
        """TASK-374 AC1: an absent, repeated, misspelled, misplaced or widened line, and a text that is no str, are no
        grant; the declaration of each of these texts still reads low."""
        for name, text in NOT_GRANTED.items():
            with self.subTest(name=name):
                self.assertIs(adapter_declaration.holds_grant(text), False)
                self.assertEqual(adapter_declaration.declared_max_risk(text, 'unit')['max_risk'], 'low')
        for text in (None, 7, GRANT.encode('ascii'), [GRANT], ''):
            self.assertIs(adapter_declaration.holds_grant(text), False)

    def test_the_text_is_read_by_lines(self):
        """TASK-374 AC1: the stated limits: the exact line counts after a line "---" and between two brackets; a second
        line led by a blank outside ASCII and then # is a comment, and one with a letter outside ASCII is no mention."""
        for text in (LIST + '---\n' + GRANT, 'x: {a: 1,\n' + GRANT + '}\n' + LIST,
                     LIST + GRANT + '\u00a0# granted_work: []\n', LIST + GRANT + 'gr\u0430nted_work: []\n'):
            self.assertIs(adapter_declaration.holds_grant(text), True)

    def test_a_line_inside_an_item_breaks_the_declaration(self):
        """TASK-374 AC1: a grant written as a key of an item gives the declaration's own error, so no lease."""
        text = LIST + '    granted_work: [drafting]\n'
        self.assertEqual(adapter_declaration.declared_max_risk(text, 'unit')['result'], 'error')
        self.assertIs(adapter_declaration.holds_grant(text), False)

    def contract(self, **over):
        return dict({'task_type': 'drafting', 'write_set': {'paths': list(NAMES)}}, **over)

    def read(self, contract, answer):
        with mock.patch.object(shell_allow, 'read_policy_text', side_effect=answer) as seen:
            got = adapter_declaration.granted_reading('R', 'B', contract, 'run')
        self.assertEqual(sorted(got), ['findings', 'max_risk'])
        return got, [c.args for c in seen.call_args_list]

    def present(self, text):
        return lambda *a: {'result': 'present', 'text': text, 'findings': []}

    def test_the_contract_of_aieos_run_is_the_one_read(self):
        """TASK-374 AC2 as TASK-378 AC4 changes it: the contract with the one name reads the policy file once at the
        base and gives critical with its line."""
        got, seen = self.read(self.contract(), self.present(LIST + GRANT))
        self.assertEqual((got['max_risk'], ['declaration: ' + f for f in got['findings']]), ('critical', [SHOWN]))
        self.assertEqual(seen, [('R', 'B', 'run')])

    def test_the_three_names_of_before_read_low(self):
        """TASK-378 AC4 (beside TASK-374 AC2): a contract with the three names that `aieos run` gave until then,
        TASK-376's for one, whole, in part or beside the concept, gives None with no line and no read of the policy
        file."""
        for paths in (OLD, OLD[::-1], OLD[:1], OLD[1:], OLD + NAMES, OLD[:2] + NAMES):
            got, seen = self.read(self.contract(write_set={'paths': list(paths)}), self.present(LIST + GRANT))
            self.assertEqual((got, seen), ({'max_risk': None, 'findings': []}, []), paths)

    def test_another_contract_reads_nothing(self):
        """TASK-374 AC2: another task type, another set of names (a wildcard, a second id, no name, a further or a
        repeated name, a folder below, the two names of aieos import) or a contract out of form gives None with no
        line and no read of the policy file."""
        sets = [NAMES + ['docs/a.md'], NAMES * 2, NAMES * 3, NAMES + ['docs/proposals/INT-008-concept.md'],
                ['docs/proposals/*.md'], ['docs/proposals/*'], [], None, 'x', NAMES[0], [None], NAMES + [None],
                ['docs/proposals/INT-*-concept.md'], ['docs/proposals/x/INT-007-concept.md'],
                ['docs/proposals/ARCH-001.md'], ['docs/proposals/ARCH-001.md', 'docs/proposals/CHG-001.md'],
                [n + '\n' for n in NAMES], [n.replace('INT-007', 'INT-\u0660') for n in NAMES],
                ['docs/proposals/INT-007-Concept.md'], ['docs/proposals/INT-007-concept.md '],
                ['docs/proposals/INT--concept.md']]
        given = [self.contract(write_set={'paths': s}) for s in sets]
        given += [self.contract(task_type=t) for t in ('implementation', 'Drafting', 'drafting ', None, ['drafting'])]
        given += [self.contract(write_set=w) for w in (None, [], {}, list(NAMES))] + [None, [], 'x', {}]
        for contract in given:
            with self.subTest(contract=repr(contract)):
                got, seen = self.read(contract, self.present(LIST + GRANT))
                self.assertEqual((got, seen), ({'max_risk': None, 'findings': []}, []))

    def test_a_policy_file_that_cannot_be_read_is_no_grant(self):
        """TASK-374 AC2: an absent or refused file, an answer out of form, a text with no grant and a raise give None
        with one line."""
        for answer in (lambda *a: {'result': 'absent', 'text': '', 'findings': []},
                       lambda *a: {'result': 'refused', 'text': LIST + GRANT, 'findings': ['x']},
                       lambda *a: {'result': 'present'}, lambda *a: None, self.present(LIST), OSError('x')):
            got, _ = self.read(self.contract(), answer)
            self.assertIsNone(got['max_risk'])
            self.assertEqual(len(got['findings']), 1)
            self.assertTrue(got['findings'][0].startswith('no granted reading: '))


class Naming(unittest.TestCase):
    def test_every_test_names_its_criterion(self):
        """TASK-374 AC5: every test of this module names "TASK-374 AC" in its own docstring."""
        tree = ast.parse(HERE.read_bytes().decode('utf-8'))
        tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
        self.assertGreater(len(tests), 5)
        for node in tests:
            self.assertIn('TASK-374 AC', ast.get_docstring(node) or '', node.name)


if __name__ == '__main__':
    unittest.main()
