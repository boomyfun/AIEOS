"""Property test of the intent items of the Work Order (TASK-253 AC4): over seeded random objectives and intent
entries, a Work Order is made exactly when the entries are keyed by the ids the objective names, and it then holds one
item per id whose content gives back the entry. Standard library only; no file is read or written."""

import json
import random
import unittest

from aieos_bootstrap import context_compiler

import test_context_compiler_properties as compiler

IDS = ['INT-1', 'INT-002', 'INT-30']
WORDS = ['make', 'so', '(', ')', ',', 'é', 'INT-', 'XINT-9']
CASES = 300


class TASK253AC4Properties(unittest.TestCase):
    def test_one_item_per_named_id(self):
        """TASK-253 AC4: a Work Order exactly when the keys are the named ids; then one item per id, whole or by
        reference."""
        rng = random.Random(253)
        made = refused = 0
        for _ in range(CASES):
            inp = compiler.random_inputs(rng)
            named = set(rng.sample(IDS, rng.randint(0, 3)))
            words = sorted(named) + rng.sample(WORDS, rng.randint(0, 4))
            rng.shuffle(words)
            inp['contract']['objective'] = ' '.join(words)
            given = set(named) if rng.random() < 0.7 else set(rng.sample(IDS, rng.randint(0, 3)))
            inp['intents'] = {i: {'source_class': 'human', 'recorder': compiler.text(rng), 'text': compiler.text(rng)}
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
                self.assertEqual(item['hash'], compiler.sha(full))
                if 'content' in item:
                    self.assertEqual(item['content'], full)
        self.assertGreater(made, 0)
        self.assertGreater(refused, 0)


if __name__ == '__main__':
    unittest.main()
