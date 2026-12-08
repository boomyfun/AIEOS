"""Property tests of aieos_bootstrap.deferred_item_record (task TASK-252; DEF-0158): over random sequences of actions on
a log held in memory, a record is appended exactly when a small model of the item states allows it, and the reader of
deferred items then gives the model's states with no finding. Fixed seeds; no file, process or clock."""

import datetime
import json
import random
import unittest

from aieos_bootstrap import deferred_item_record
from aieos_bootstrap import deferred_items
from aieos_bootstrap import eventlog
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 8, 8, 0, 0, tzinfo=datetime.timezone.utc)
COMMIT = 'c' * 40
ITEMS = ('DEF-1', 'DEF-2', 'DEF-3')
PROOF = {'record_id': 'proof', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
         'recorder': 'made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': COMMIT}


def value_of(action, rng):
    if action == 'opened':
        return {'action': action, 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
                'blocks_release': rng.random() < 0.5, 'paths': []}
    if action == 'accepted_limit':
        return {'action': action, 'title': 't', 'why': 'w', 'task': 'TASK-1', 'paths': []}
    if action == 'dropped':
        return {'action': action, 'why': 'w'}
    return {'action': action, 'evidence': rng.choice(['proof', 'no-such-record'])}


class RandomSequences(unittest.TestCase):
    def test_a_record_is_appended_exactly_when_the_model_allows_it(self):
        """TASK-252 AC7: 8 seeds of 60 actions."""
        for seed in range(8):
            rng = random.Random(seed)
            box = [eventlog.append(b'', 'record.added', PROOF, 'e0', NOW, task_id='TASK-1', recorder='made up').line]
            model = {}

            def append(root, event_type, payload, event_id, appended_at, recorder, **keywords):
                r = eventlog.append(b''.join(box), event_type, payload, event_id, appended_at, recorder=recorder)
                if r.result == 'appended':
                    box.append(r.line)
                return writer.WriteResult(r)

            for step in range(60):
                item = rng.choice(ITEMS)
                action = rng.choice(['opened', 'accepted_limit', 'closed', 'dropped'])
                value = value_of(action, rng)
                before = len(box)
                answer = deferred_item_record.record('C:/root-252', item, value, NOW,
                                                     commit=COMMIT if action == 'closed' else None,
                                                     read_log=lambda root: b''.join(box), append=append)
                if action in ('opened', 'accepted_limit'):
                    allowed = item not in model
                else:
                    allowed = model.get(item) == 'open' and value.get('evidence', 'proof') == 'proof'
                self.assertEqual(answer['result'] == 'done', allowed, (seed, step, action, answer))
                self.assertEqual(len(box) - before, 1 if allowed else 0)
                if allowed:
                    model[item] = deferred_item_record.STATES[action]
                read = deferred_items.read_items([json.loads(line) for line in box])
                self.assertEqual({k: v['state'] for k, v in read['items'].items()}, model)
                self.assertEqual(read['findings'], [])


if __name__ == '__main__':
    unittest.main()
