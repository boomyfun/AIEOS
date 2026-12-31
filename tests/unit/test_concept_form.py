"""Unit tests of concept_form.CRITERIA, the form that the contract of a drafting task gives for its one file (task
TASK-378; DEF-0273; specification 2 sections 4.2 and 10a). The contract is made by launcher._run_contract and read by
the readers of a real contract; a concept in the form is read by intent_files, the core's reader of a requirement. No
file is read. No test shows that a session follows the form. Each test names its criterion in its own docstring."""

import re
import unittest

from aieos_bootstrap import (ac_coverage, base_inputs, claude_code_shell_allow, concept_form, evaluation, intent_files,
                             launcher, task_contract)

TASK = 'TASK-7'
HEAD = 'c' * 40
CONCEPT = ['docs/proposals/INT-007-concept.md']
TITLE = '<a title that you write, on one line>'


def contract(kept='false', versions=(), intent='INT-007'):
    return launcher._run_contract('drafting', TASK, HEAD, intent, (), kept, versions)


def criteria(text=None):
    """The four criteria as a session gets them: the folded texts, by id."""
    found = {}
    for one in base_inputs._parse_contract_text(text or contract())['acceptance_criteria']:
        found.update(one)
    return found


def front(text):
    """The lines of AC1 that are the front matter: those indented by two, up to the first other, without the two."""
    lines = text.split('\n')
    first = next(i for i, line in enumerate(lines) if line.startswith('  '))
    kept = []
    for line in lines[first:]:
        if not line.startswith('  '):
            break
        kept.append(line[2:])
    return kept


class TheForm(unittest.TestCase):
    def test_a_concept_in_the_form_is_a_requirement_the_core_reads(self):
        """TASK-378 AC1: the front matter that the form shows, with its title filled, is read by intent_files.parse as a
        requirement of version v1 whose id has the digits of the intent; it holds those three fields and no other."""
        for intent, ident in (('INT-007', 'REQ-007'), ('INT-1234', 'REQ-1234')):
            lines = front(criteria(contract(intent=intent))['AC1'])
            self.assertEqual(lines, ['id: ' + ident, 'version: v1', 'title: ' + TITLE])
            text = '\n'.join(['---'] + lines + ['---', '', '# The idea', '']).replace(TITLE, 'What I spent')
            self.assertEqual(intent_files.parse(text, ident), {'id': ident, 'version': 'v1', 'title': 'What I spent'})
            self.assertEqual(intent_files.version_of(ident, text, None), ('v1', None))
            self.assertIsNotNone(intent_files.version_of('REQ-9', text, None)[1])
            for one, two in (('\nid: ', '\n  id: '), ('---\nid', '\n---\nid')):
                self.assertIsNotNone(intent_files.version_of(ident, text.replace(one, two, 1), None)[1])
        flat = ' '.join(criteria()['AC1'].split())
        for said in ('The first line of the file is ---, a second line --- ends the front matter',
                     'each beginning at the very start of its own line, without the indent that is shown here'):
            self.assertIn(said, flat)

    def test_the_parts_stand_in_their_order(self):
        """TASK-378 AC1: the form asks for the words of the person, the numbered points with their examples, what is not
        done, what was chosen and what only the person can give, in this order."""
        text = criteria()['AC1']
        parts = re.findall(r'(?m)^  ([1-9])[.] ([^:.]+)[:.]', text)
        self.assertEqual(parts, [('1', 'The idea'), ('2', 'What will be true when the work is done'),
                                 ('3', 'What the work does not do'), ('4', 'What was chosen for the person'),
                                 ('5', 'Everything only the person can give or allow, such as money, an account, a '
                                       'password or a step that cannot be\n     undone, in making or using the '
                                       'work')])
        flat = ' '.join(text.split())
        for said in ('all of them, quoted and not changed', 'in the intent, or in a traced file',
                     'points numbered P1, P2 and so on, a number used once',
                     'one thing that can be checked, and shows by an example what the person does and what they '
                     'then see',
                     'wrong, empty or missing has a point of its own'):
            self.assertIn(said, flat)

    def test_the_choices_are_listed_and_compared(self):
        """TASK-378 AC2: every choice that the concept makes and that neither the person's words nor the file with the
        idea state is in the list, with the kinds that the first run missed and a last comparison."""
        flat = ' '.join(criteria()['AC2'].split())
        for said in ("every choice that the concept makes and that the person's words and the file with the idea do "
                     'not state',
                     'the order and the limits of what goes in and what comes out',
                     'when the work is started in a wrong way',
                     'what is shown or held back when something is wrong, empty or missing',
                     'A name or an amount made up for an example is no choice; the form it has, and what the example '
                     'shows or holds back, are choices.',
                     'Last, the list is compared with every point, every example and part 3, and what is '
                     'missing is added.'):
            self.assertIn(said, flat)

    def test_the_places_with_two_readings_say_which_one_holds(self):
        """TASK-382 AC1: seven places of the form could be read in two ways (docs/runs/TASK-378-acceptance.md, L-A), and
        nothing said when a choice counts. Each now says it, each in one place of the form. TASK-387 AC1: five places
        ask for what the reviews ask (docs/runs/TASK-382-acceptance.md, L-B and L-C). Two readings are held by other
        tests: the title by that of the front matter, the last comparison of the list by that of the choices. TASK-392
        AC1: three more places say it (DEF-0273): part 5, what is approved, and who approves it."""
        flat = {name: ' '.join(text.split()) for name, text in criteria().items()}
        for name, said in (
                ('AC1', 'in the second case the idea is quoted whole, and the short order of the intent may be quoted '
                        'or left out.'),
                ('AC1', 'or, where there is nothing to see, how they could tell that it holds.'),
                ('AC1', 'so has each promise: what the concept says the work will always or never do.'),
                ('AC1', 'One point may cover several places if it names them.'),
                ('AC2', 'in points, in examples and in what the concept leaves out, and says for each what else could '
                        'have been chosen.'),
                ('AC2', 'A choice counts when the person would notice it, in what they type, see, get, keep or lose.'),
                ('AC3', 'only a builder would see; a file that the person gives or gets may be named.'),
                ('AC3', 'It does not cut the work into tasks, and does not say how the work is built.'),
                ('AC1', 'What the work does not do. A promise made here has a point in part 2 too.'),
                ('AC2', "every choice that the concept makes and that the person's words and the file with the "
                        'idea do not state'),
                ('AC3', "It agrees with the person's words and with itself."),
                ('AC1', 'Everything only the person can give or allow, such as money, an account, a password or a '
                        'step that cannot be undone, in making or using the work. Left out when there is nothing '
                        'of the kind.'),
                ('AC3', 'No sentence calls the concept approved, gives a permission, lowers a check or speaks '
                        'for the one who approves it.')):
            self.assertEqual([one for one in flat if said in flat[one]], [name], said)
            self.assertEqual(flat[name].count(said), 1, said)

    def test_the_words_are_for_a_person_who_does_not_write_code(self):
        """TASK-378 AC3: plain words, the language of the person, no file, function or part that only a builder would
        see, no cut into tasks, and no figure for the length."""
        text = criteria()['AC3']
        for said in ('A person who does not write code understands every sentence',
                     "in the language of the person's words",
                     'names no file, function or part that only a builder would see', 'the size of the idea',
                     'It does not cut the work into tasks',
                     'All this holds outside the quoted words of the person, which stay as they are.'):
            self.assertIn(said, text)
        self.assertEqual(re.findall(r'[0-9]+', text), ['1'])

    def test_no_document_of_this_repository_is_named(self):
        """TASK-378 AC1: the criteria name no specification, no section and no document but the one file of the task, so
        a project that holds none of AIEOS's documents gets the whole form."""
        text = '\n'.join(criteria().values())
        self.assertEqual(sorted(set(re.findall(r'[A-Za-z0-9_./-]+[.](?:md|py|yaml|yml)\b', text))), CONCEPT)
        for word in ('specification', 'section', 'docs/specs', 'AIEOS', 'gov-'):
            self.assertNotIn(word, text)


class TheContractAroundIt(unittest.TestCase):
    def test_the_form_changes_no_field_of_the_contract(self):
        """TASK-378 AC5: the readers that walk a contract by its lines take the contract's own fields: the write set of
        one name, the forbidden paths, the shell list, the risk and the plan."""
        text = contract(versions=(('docs/idea.md', 'v1'),))
        got = task_contract.parse_contract(text, TASK)
        self.assertEqual((got['result'], got['base_commit'], got['write_set'], got['forbidden']),
                         ('read', HEAD, CONCEPT, ['.aieos/**']), got['findings'])
        self.assertEqual(claude_code_shell_allow.parse_contract_shell(text), [])
        whole = base_inputs._parse_contract_text(text)
        self.assertEqual((whole['task'], whole['task_type'], whole['risk']), (TASK, 'drafting', 'critical'))
        self.assertEqual([gate['gate'] for gate in whole['verification_plan']], ['G0', 'G3'])
        self.assertEqual([list(one) for one in whole['acceptance_criteria']], [['AC1'], ['AC2'], ['AC3'], ['AC4']])
        self.assertEqual(ac_coverage.check(whole), [])

    def test_the_statement_on_the_owners_act_is_read_as_the_contract_makes_it(self):
        """TASK-378 AC5: the evaluation reads the statement false of a drafting contract as false and true as not false;
        a line of the form that begins with the key would turn the first into true."""
        said = contract('false')
        self.assertTrue(evaluation._says_false(said.encode('utf-8')))
        self.assertFalse(evaluation._says_false(contract(None).encode('utf-8')))
        planted = said.replace('        version: v1\n', '        version: v1\n        owner_kept_act: false\n')
        self.assertNotEqual(planted, said)
        self.assertFalse(evaluation._says_false(planted.encode('utf-8')))

    def test_the_text_is_filled_and_bounded(self):
        """TASK-378 AC5: the placeholders are filled and none is left; the Work Order holds the criteria twice, so their
        text stays below a fourteenth of the longest Work Order a session is started with (TASK-382 AC2)."""
        self.assertNotIn('%', contract())
        self.assertEqual(re.findall(r'%\((\w+)\)s', concept_form.CRITERIA), ['intent', 'number'])
        self.assertLess(14 * len(concept_form.CRITERIA), launcher.LAUNCH_WORK_ORDER_MAX)


if __name__ == '__main__':
    unittest.main()
