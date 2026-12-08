"""Unit tests of the intent items of the Work Order (TASK-253; DEF-0145): base_inputs reads, from the log, the intent
claims of the ids that the contract's objective names, and context_compiler puts one item per id in layer 3. The Git
answers and the logs are the stand-ins of test_base_inputs; no test runs Git or writes a file."""

import json
import unittest

from aieos_bootstrap import base_inputs, context_compiler

import test_base_inputs as base
import test_context_compiler as compiler

OBJECTIVE = '  Make the change that intent INT-002 states.\n'


def contract(objective=OBJECTIVE, extra=''):
    return base.CONTRACT.replace('  Read the inputs\n  at a commit.\n', objective) + extra


def claim(subject='INT-002', text='change line 7', recorder='the owner', source_class='human_authority', **over):
    out = {'record_id': 'intent/%s/%s/%s' % (subject, recorder, text), 'fact_kind': 'claim',
           'source_class': source_class, 'recorder': recorder, 'subject': subject, 'evidence_type': 'intent',
           'text': text}
    out.update(over)
    return out


def run(claims=(), text=None, repeat=False):
    text = contract() if text is None else text
    log = base.good_log(base.resume_record(contract_hash=base.contract_hash(text)), base.contract_hash(text))
    for k, payload in enumerate(claims):
        line = log.add('record.added', payload, 'intent-%d' % k, task_id=None)
        if repeat:
            log.repeat(line)
    files = dict(base.FILES, **{'docs/tasks/TASK-100.yaml': text})
    return base.call(files, log)[0]


def traced(work_order):
    return [x for x in work_order['layers'] if x['name'] == 'traced'][0]['items']


class TASK253AC1Reader(unittest.TestCase):
    def test_the_claim_of_a_named_id_is_read(self):
        """TASK-253 AC1: the claim of an id the objective names is given with its class, recorder and text; claims of
        other ids and of other kinds are left out."""
        others = [claim(evidence_type='note', record_id='r-note'),
                  claim(fact_kind='interpretation', record_id='r-interpretation')]
        for other in others:
            del other['text']
        value, found = run([claim(), claim('INT-003', 'other')] + others)
        self.assertIsNone(found, found)
        self.assertEqual(value['intents'],
                         {'INT-002': {'source_class': 'human_authority', 'recorder': 'the owner',
                                      'text': 'change line 7'}})

    def test_no_id_in_the_objective_gives_none(self):
        """TASK-253 AC1: with no id in the objective the intents are empty, whatever the log holds or the criteria
        name."""
        text = base.CONTRACT.replace('      Only one.\n', '      As INT-002 states.\n')
        value, found = run([claim()], text)
        self.assertIsNone(found, found)
        self.assertEqual(value['intents'], {})

    def test_an_id_with_no_claim_is_refused(self):
        """TASK-253 AC1: an id the objective names with no intent claim gives findings and no inputs."""
        value, found = run([claim('INT-003')])
        self.assertIsNone(value)
        self.assertEqual(found, ['intents: the log holds 0 differing intent claims of INT-002, not one'])

    def test_claims_that_differ_are_refused(self):
        """TASK-253 AC1: claims of one id that differ in the text, the recorder or the source class give findings."""
        for other in (claim(text='change line 8'), claim(recorder='another'), claim(source_class='agent_declared')):
            other['record_id'] += '/second'
            value, found = run([claim(), other])
            self.assertIsNone(value)
            self.assertEqual(found, ['intents: the log holds 2 differing intent claims of INT-002, not one'])

    def test_claims_that_agree_and_duplicate_lines_give_one(self):
        """TASK-253 AC1: two claims of one id with the same three values, and ignored duplicate lines, give one
        entry."""
        second = claim()
        second['record_id'] += '/second'
        value, found = run([claim(), second], repeat=True)
        self.assertIsNone(found, found)
        self.assertEqual(list(value['intents']), ['INT-002'])

    def test_a_claim_without_a_text_is_refused(self):
        """TASK-253 AC1: an intent claim of a named id that holds no text gives findings."""
        bare = claim()
        del bare['text']
        value, found = run([bare])
        self.assertIsNone(value)
        self.assertEqual(found, ['intents: a claim of INT-002 lacks a str source_class, recorder or text'])


class TASK253AC2Compiler(unittest.TestCase):
    def inputs(self, objective='make INT-002 and INT-010 so'):
        inp = compiler.inputs()
        inp['contract']['objective'] = objective
        inp['intents'] = {i: {'source_class': 'human', 'recorder': 'r', 'text': 'text of ' + i}
                          for i in ('INT-002', 'INT-010')}
        return inp

    def test_one_item_per_intent_in_layer_three(self):
        """TASK-253 AC2: each intent is an item "intent:<id>" of layer 3 whose content shows the claim."""
        wo, found = context_compiler.build_work_order(self.inputs())
        self.assertIsNone(found, found)
        items = {i['ref']: i['content'] for i in traced(wo)}
        self.assertEqual(json.loads(items['intent:INT-002']),
                         {'intent': 'INT-002', 'source_class': 'human', 'recorder': 'r', 'text': 'text of INT-002'})
        self.assertIn('intent:INT-010', items)

    def test_intents_must_match_the_objective(self):
        """TASK-253 AC2: an id named and not given, one given and not named, and an entry out of form give findings."""
        missing = self.inputs()
        del missing['intents']['INT-010']
        extra = self.inputs('make INT-002 so')
        shape = self.inputs()
        shape['intents']['INT-002'] = {'text': 't'}
        number = self.inputs()
        number['intents']['INT-002']['text'] = 5
        for inp in (missing, extra, shape, number):
            wo, found = context_compiler.build_work_order(inp)
            self.assertIsNone(wo)
            self.assertTrue(found[0].startswith('intents is not '), found)

    def test_the_key_may_be_absent(self):
        """TASK-253 AC2: inputs without intents give the Work Order of empty intents, and findings when the objective
        names an id."""
        wo, found = context_compiler.build_work_order(compiler.inputs())
        self.assertIsNone(found, found)
        empty = dict(compiler.inputs(), intents={})
        self.assertEqual(context_compiler.build_work_order(empty)[0], wo)
        named = self.inputs()
        del named['intents']
        wo, found = context_compiler.build_work_order(named)
        self.assertIsNone(wo)
        self.assertTrue(found[0].startswith('intents is not '), found)

    def test_from_the_log_to_the_work_order(self):
        """TASK-253 AC2: the inputs read from a log compile into a Work Order that carries the intent's text."""
        value, found = run([claim()])
        self.assertIsNone(found, found)
        wo, found = context_compiler.build_work_order(value)
        self.assertIsNone(found, found)
        self.assertIn('change line 7', [i for i in traced(wo) if i['ref'] == 'intent:INT-002'][0]['content'])

    def test_the_budget_may_make_it_a_reference(self):
        """TASK-253 AC2: over the layer's budget an intent item is a reference that keeps its hash."""
        inp = self.inputs()
        inp['budgets']['traced'] = 1
        wo, found = context_compiler.build_work_order(inp)
        self.assertIsNone(found, found)
        self.assertEqual(set([i for i in traced(wo) if i['ref'] == 'intent:INT-002'][0]), {'ref', 'hash'})


class TASK253AC3Pattern(unittest.TestCase):
    def test_both_modules_find_the_same_ids(self):
        """TASK-253 AC3: the reader and the compiler use the same pattern for an intent id."""
        self.assertEqual(base_inputs._INTENT.pattern, context_compiler._INTENT.pattern)
        self.assertEqual(base_inputs._INTENT.findall('INT-1, (INT-002) INT- XINT-3 INT-4a int-5'), ['INT-1', 'INT-002'])


if __name__ == '__main__':
    unittest.main()
