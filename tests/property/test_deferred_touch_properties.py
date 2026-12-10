"""Property tests of aieos_bootstrap.deferred_touch (task TASK-282; DEF-0201; specification 7
revision 27, section 3): over seeded random logs of openings, closings, drops and accepted limits,
touched() lists exactly the open items one of whose paths meets a pattern, in the log's order of
the openings, each with the keys of its opening and only the paths that met a pattern, in the
opening's order. Standard library only; no file is read or written."""

import random
import unittest

from aieos_bootstrap import deferred_touch, resume_check

CASES = 300
POOL = ['src/a.py', 'src/b/c.py', 'docs/d.md', 'x.py', 'src/*.py', '**', 'tests/t.py', 'src/b/']
PATTERNS = ['src/a.py', 'src/**', 'docs/*.md', 'x.py', 'tests', 'other/**', 'src/b']
KINDS = ['open', 'open', 'closed', 'dropped', 'limit']


def record(item, end, value, **kw):
    r = {'record_id': 'deferred-%s-%s' % (item, end), 'fact_kind': 'claim', 'source_class': 'agent_declared',
         'recorder': 'the core, made up', 'subject': item, 'deferred_item': value}
    r.update(kw)
    return r


def random_log(rng):
    """The events of a random log, and each item as (id, kind, the value of its opening) in the order of
    the openings; the ends come after every opening and the one closing evidence, in a random order."""
    items, openings, ends = [], [], []
    for i in ['DEF-%d' % n for n in rng.sample(range(1, 30), rng.randint(0, 6))]:
        kind = rng.choice(KINDS)
        paths = rng.sample(POOL, rng.randint(1, 3))
        if kind == 'limit':
            value = {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1', 'paths': paths}
        else:
            value = {'action': 'opened', 'title': 'T' + i, 'why': 'w', 'resume_when': 'r',
                     'resolve_in': rng.choice(['M8', 'TASK-9']), 'blocks_release': rng.random() < 0.5,
                     'paths': paths}
        openings.append(record(i, 'opened', value))
        if kind == 'closed':
            ends.append(record(i, 'ended', {'action': 'closed', 'evidence': 'proof'}, commit='c' * 40))
        elif kind == 'dropped':
            ends.append(record(i, 'ended', {'action': 'dropped', 'why': 'w'}))
        items.append((i, kind, value))
    proof = {'record_id': 'proof', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
             'recorder': 'ci, made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': 'c' * 40}
    rng.shuffle(ends)
    payloads = openings + [proof] + ends
    events = [{'event_id': 'e-%d' % n, 'type': 'record.added', 'payload': p}
              for n, p in enumerate(payloads, 1)]
    return events, items


class TASK282Touched(unittest.TestCase):
    def test_only_open_items_in_the_order_of_the_openings_with_the_met_paths(self):
        """TASK-282 AC1 (DEF-0201): over seeded random logs and write sets, touched() gives exactly the
        open items one of whose paths meets a pattern (never a closed, a dropped or an accepted-limit
        item), in the log's order of the openings, each with its id, title, resolve_in and
        blocks_release and the paths that met a pattern in the opening's order; some cases list an item
        and some list none."""
        rng = random.Random(282)
        some = none = 0
        for _ in range(CASES):
            events, items = random_log(rng)
            patterns = rng.sample(PATTERNS, rng.randint(0, 3))
            expected = []
            for i, kind, value in items:
                met = [p for p in value['paths'] if any(resume_check.matches(q, p) for q in patterns)]
                if kind == 'open' and met:
                    expected.append({'id': i, 'title': value['title'], 'resolve_in': value['resolve_in'],
                                     'blocks_release': value['blocks_release'], 'paths': met})
            found = deferred_touch.touched(events, patterns)
            self.assertEqual(found, expected)
            some += bool(found)
            none += not found
        self.assertGreater(some, 0)
        self.assertGreater(none, 0)


if __name__ == '__main__':
    unittest.main()
