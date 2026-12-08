"""Property test of the intent items of the Work Order (TASK-254 AC4): over seeded random objectives and intent
entries, a Work Order is made exactly when the entries are keyed by the ids the objective names, and it then holds one
item per id with the hash of the entry's canonical form, and that form as content when the item is not a reference.
Standard library only; no file is read or written."""

import hashlib
import json
import random
import unittest

from aieos_bootstrap import context_compiler

LAYERS = ['constitution', 'components', 'traced', 'files', 'handoff']
IDS = ['INT-1', 'INT-002', 'INT-30']
WORDS = ['make', 'so', '(', ')', ',', 'é', 'INT-', 'XINT-9']
CHARS = 'abcé€ '
CASES = 300


def text(rng):
    return ''.join(rng.choice(CHARS) for _ in range(rng.randint(0, 30)))


def inputs(rng, objective):
    """Small well-formed inputs with random criteria, traced texts and budgets."""
    traces = ['spec#%d' % i for i in range(rng.randint(0, 3))]
    contract = {'task': 'TASK-900', 'contract_version': 'v1', 'objective': objective, 'traces_to': traces,
                'write_set': {'paths': ['src/a.py']}, 'read_set': {'paths': []},
                'acceptance_criteria': [{'AC%d' % n: text(rng)} for n in range(1, rng.randint(1, 4))]}
    small = rng.random() < 0.5
    return {
        'task': 'TASK-900', 'session_id': 's-1', 'base': 'a' * 40, 'contract': contract, 'contract_hash': 'f' * 64,
        'resume_record': {'decision': 'CONTINUE', 'subject': 'TASK-900', 'contract_hash': 'f' * 64,
                          'contract_version': 'v1',
                          'constitution': {'applicable': [], 'violated': [], 'no_result': []}},
        'articles': {}, 'components': [], 'interfaces': [], 'adrs': {}, 'traced': {t: text(rng) for t in traces},
        'files': {}, 'derived_read_set': [], 'last_handoff': None,
        'budgets': {n: rng.randint(1, 200) if small else 10 ** 6 for n in LAYERS}}


class TASK254AC4Properties(unittest.TestCase):
    def test_one_item_per_named_id(self):
        """TASK-254 AC4: a Work Order exactly when the keys are the named ids; then one item per id, whole or by
        reference."""
        rng = random.Random(254)
        made = refused = whole = referred = 0
        for _ in range(CASES):
            named = set(rng.sample(IDS, rng.randint(0, 3)))
            words = sorted(named) + rng.sample(WORDS, rng.randint(0, 4))
            rng.shuffle(words)
            inp = inputs(rng, ' '.join(words))
            given = set(named) if rng.random() < 0.7 else set(rng.sample(IDS, rng.randint(0, 3)))
            inp['intents'] = {i: {'source_class': 'human_authority', 'recorder': text(rng), 'text': text(rng)}
                              for i in given}
            wo, found = context_compiler.build_work_order(inp)
            if given != named:
                self.assertIsNone(wo)
                self.assertTrue(found)
                refused += 1
                continue
            made += 1
            self.assertIsNone(found, found)
            items = {i['ref']: i for x in wo['layers'] if x['name'] == 'traced' for i in x['items']}
            self.assertEqual({r for r in items if r.startswith('intent:')}, {'intent:' + i for i in named})
            for i in named:
                item = items['intent:' + i]
                full = json.dumps(dict(inp['intents'][i], intent=i), sort_keys=True, separators=(',', ':'),
                                  ensure_ascii=False)
                self.assertEqual(item['hash'], hashlib.sha256(full.encode('utf-8')).hexdigest())
                if 'content' in item:
                    self.assertEqual(item['content'], full)
                    whole += 1
                else:
                    referred += 1
        for count in (made, refused, whole, referred):
            self.assertGreater(count, 0)


if __name__ == '__main__':
    unittest.main()
