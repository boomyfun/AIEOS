"""Unit tests of the flow of deferred items (tasks TASK-268, TASK-271 and TASK-273; DEF-0158; specification 7
revision 29 section 3, "The flow limit"): deferred_flow.flow over event lists made up for the test. No test runs Git
or uses the clock, and only the purity test reads a file: the source of the module."""

import ast
import copy
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import deferred_flow, deferred_items, records

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'deferred_flow.py'
KEYS = {'accepted_tasks', 'batch', 'max_rise', 'last_complete', 'so_far', 'exceeded'}


def record(item, end, value, **kw):
    r = {'record_id': 'deferred-%s-%s' % (item, end), 'fact_kind': 'claim', 'source_class': 'agent_declared',
         'recorder': 'the core, made up', 'subject': item, 'deferred_item': value}
    r.update(kw)
    return r


def opening(item):
    return record(item, 'opened', {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
                                   'blocks_release': False, 'paths': ['src/a.py']})


def limit(item):
    return record(item, 'opened', {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1',
                                   'paths': ['src/a.py']})


def drop(item):
    return record(item, 'ended', {'action': 'dropped', 'why': 'w'})


def closing(item):
    return record(item, 'ended', {'action': 'closed', 'evidence': 'proof'}, commit='c' * 40)


def proof():
    return {'record_id': 'proof', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
            'recorder': 'ci, made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': 'c' * 40}


def accepted(task, state='ACCEPTED'):
    return {'type': 'decision.acceptance', 'task_id': task, 'payload': {'next_task_state': state}}


def log(*parts):
    """Events in order: a mapping is a record (event type record.added), a str is an accepted task id."""
    out = []
    for n, part in enumerate(parts, 1):
        event = accepted(part) if isinstance(part, str) else {'type': 'record.added', 'payload': part}
        event['event_id'] = 'e-%d' % n
        out.append(event)
    return out


class TASK268Arguments(unittest.TestCase):
    def test_the_arguments_are_checked(self):
        """TASK-268 AC1: events that are not a list of dicts, a batch or a max_rise that is not an int in its range,
        and a bool, raise ValueError."""
        for bad in (None, (), 'x', [1], [{}, None]):
            with self.assertRaises(ValueError):
                deferred_flow.flow(bad, 5, 0)
        for bad in (True, False, 0, 1001, 1.0, '5', None, -1):
            with self.assertRaises(ValueError):
                deferred_flow.flow([], bad, 0)
        for bad in (True, False, -1, 100001, 1.5, '0', None):
            with self.assertRaises(ValueError):
                deferred_flow.flow([], 5, bad)
        self.assertEqual(set(deferred_flow.flow([], 1, 0)), KEYS)
        self.assertEqual(set(deferred_flow.flow([], 1000, 100000)), KEYS)


class TASK268Accepted(unittest.TestCase):
    def test_no_acceptance_gives_nothing(self):
        """TASK-268 AC4: with no acceptance, accepted_tasks is 0, last_complete and so_far are None and nothing is
        exceeded."""
        out = deferred_flow.flow(log(opening('DEF-1')), 2, 0)
        self.assertEqual(out, {'accepted_tasks': 0, 'batch': 2, 'max_rise': 0, 'last_complete': None, 'so_far': None,
                               'exceeded': False})

    def test_only_an_accepted_state_counts_once_per_task(self):
        """TASK-268 AC2: only next_task_state ACCEPTED counts, once per task id; another state, a task id that is not a
        non-empty str, a second acceptance of one task, an event_id that an earlier event has and a payload that is
        not a dict do not add."""
        events = log('T1')
        events += [dict(accepted('T2', 'REWORK'), event_id='x1'), dict(accepted('T3', 'IN_REVIEW'), event_id='x2'),
                   dict(accepted('T4', 'REJECTED'), event_id='x3'), dict(accepted(5), event_id='x4'),
                   dict(accepted(''), event_id='x5'), dict(accepted('T1'), event_id='x6'),
                   dict(accepted('T8'), event_id='e-1'), dict(accepted('T1', 'REWORK'), event_id='x7'),
                   {'type': 'decision.acceptance', 'task_id': 'T9', 'payload': 'ACCEPTED', 'event_id': 'x8'}]
        self.assertEqual(deferred_flow.flow(events, 5, 0)['accepted_tasks'], 1)
        events.append(dict(accepted('T2'), event_id='x9'))
        self.assertEqual(deferred_flow.flow(events, 5, 0)['accepted_tasks'], 2)


class TASK268Rise(unittest.TestCase):
    def test_a_first_batch_that_ends_with_an_item_open_has_a_rise(self):
        """TASK-268 AC3: the first batch starts at the start of the log: two items open at its last acceptance give
        a rise of 2; the limit is exceeded when the rise is greater than max_rise and not when it is equal."""
        events = log(opening('DEF-1'), opening('DEF-2'), 'T1', 'T2')
        out = deferred_flow.flow(events, 2, 0)
        self.assertEqual(out['last_complete'], {'accepted_tasks': 2, 'start': 0, 'end': 2, 'rise': 2})
        self.assertIsNone(out['so_far'])
        self.assertTrue(out['exceeded'])
        self.assertFalse(deferred_flow.flow(events, 2, 2)['exceeded'])
        self.assertTrue(deferred_flow.flow(events, 2, 1)['exceeded'])

    def test_an_item_opened_and_closed_inside_a_batch_is_not_in_the_rise(self):
        """TASK-268 AC3: an item opened and closed (its evidence holding) before the batch's last acceptance adds
        nothing."""
        events = log(opening('DEF-1'), proof(), closing('DEF-1'), 'T1', 'T2')
        self.assertEqual(deferred_flow.flow(events, 2, 0)['last_complete'],
                         {'accepted_tasks': 2, 'start': 0, 'end': 0, 'rise': 0})

    def test_a_drop_never_lowers_the_rise_and_a_limit_is_in_no_number(self):
        """TASK-268 AC3: an item dropped after the previous batch's last acceptance counts in the end, so the rise is
        the same as when it stays open; an accepted limit is in no number."""
        kept = log(opening('DEF-1'), 'T1', 'T2', opening('DEF-2'), limit('DEF-3'), 'T3', 'T4')
        dropped = log(opening('DEF-1'), 'T1', 'T2', opening('DEF-2'), limit('DEF-3'), drop('DEF-1'), 'T3', 'T4')
        for events in (kept, dropped):
            out = deferred_flow.flow(events, 2, 0)
            self.assertEqual(out['accepted_tasks'], 4)
            self.assertEqual(out['last_complete'], {'accepted_tasks': 2, 'start': 1, 'end': 2, 'rise': 1})

    def test_a_closing_whose_evidence_comes_later_is_not_a_drop_of_the_batch(self):
        """TASK-268 AC3: an item that reads as dropped at the previous batch's last acceptance (its closing's
        evidence is not yet in the log) and as closed at this batch's (the evidence came later) is not counted as a
        drop of this batch: the rise is 0 and not -1."""
        events = log(opening('DEF-1'), closing('DEF-1'), drop('DEF-1'), 'T1', proof(), 'T2')
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})

    def test_a_drop_in_an_earlier_batch_is_not_counted_again(self):
        """TASK-268 AC3: an item dropped in the first batch counts in that batch's end and not in a later batch's: the
        rise of the first batch is 1 and that of the second is 0."""
        first = log(opening('DEF-1'), drop('DEF-1'), 'T1', 'T2')
        self.assertEqual(deferred_flow.flow(first, 2, 0)['last_complete'],
                         {'accepted_tasks': 2, 'start': 0, 'end': 1, 'rise': 1})
        second = log(opening('DEF-1'), drop('DEF-1'), 'T1', 'T2', 'T3', 'T4')
        self.assertEqual(deferred_flow.flow(second, 2, 0)['last_complete'],
                         {'accepted_tasks': 2, 'start': 0, 'end': 0, 'rise': 0})

    def test_only_the_last_complete_batch_is_reported_and_the_rest_is_so_far(self):
        """TASK-268 AC4: with several complete batches only the last is reported; the incomplete batch is so_far and
        never makes the limit exceeded."""
        events = log(opening('DEF-1'), 'T1', 'T2', 'T3', 'T4', opening('DEF-2'), opening('DEF-3'), 'T5')
        out = deferred_flow.flow(events, 2, 0)
        self.assertEqual(out['accepted_tasks'], 5)
        self.assertEqual(out['last_complete'], {'accepted_tasks': 2, 'start': 1, 'end': 1, 'rise': 0})
        self.assertEqual(out['so_far'], {'accepted_tasks': 1, 'start': 1, 'end': 3, 'rise': 2})
        self.assertFalse(out['exceeded'])
        one = deferred_flow.flow(log(opening('DEF-1'), 'T1'), 5, 0)
        self.assertIsNone(one['last_complete'])
        self.assertEqual(one['so_far'], {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})
        self.assertFalse(one['exceeded'])


class TASK271Rise(unittest.TestCase):
    def test_an_item_closed_at_one_boundary_and_dropped_at_the_next_is_a_rise_of_one(self):
        """TASK-271 (DEF-0202; specification 7 revision 28): an item that reads as closed at the previous batch's last
        acceptance and as dropped at this one's, because a second record takes the record_id that its closing names as
        evidence, counts as a rise of 1 although its drop record lies before the previous boundary. The log is one that
        the recorder never writes (the closing and the drop share the record_id deferred-<item>-ended, which the
        recorder writes once for one item)."""
        events = log(opening('DEF-1'), proof(), closing('DEF-1'), drop('DEF-1'), 'T1', proof(), 'T2')
        self.assertEqual(deferred_items.read_items(events[:5])['items']['DEF-1']['state'], 'closed')
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'dropped')
        self.assertEqual(deferred_flow.flow(events[:5], 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})

    def test_a_closing_with_its_evidence_in_the_batch_and_a_drop_the_reader_refuses_adds_nothing(self):
        """TASK-271 (DEF-0202; specification 7 revision 28): an item opened in the batch, closed with its evidence
        holding and then dropped by a record that the item reader refuses (the item is not open) is not counted as
        dropped: the end is 0 and the rise is 0. The log is one that the recorder never writes (the closing and the
        drop share the record_id deferred-<item>-ended that the record rule requires, which the recorder writes once
        for one item)."""
        events = log('T1', opening('DEF-1'), proof(), closing('DEF-1'), drop('DEF-1'), 'T2')
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'closed')

    def test_a_negative_rise_is_kept_and_never_exceeds(self):
        """TASK-271 (DEF-0202; limit (c) of docs/runs/TASK-268-acceptance.md): an item open at the batch's start and
        closed inside it gives a rise of -1, which is not clamped to 0 and not compared by its absolute value: the
        limit is not exceeded."""
        events = log(opening('DEF-1'), 'T1', proof(), closing('DEF-1'), 'T2')
        out = deferred_flow.flow(events, 1, 0)
        self.assertEqual(out['last_complete'], {'accepted_tasks': 1, 'start': 1, 'end': 0, 'rise': -1})
        self.assertFalse(out['exceeded'])

    def test_an_item_opened_and_dropped_inside_one_batch_adds_one(self):
        """TASK-271 (DEF-0202; specification 7 revision 28): an item opened and dropped between two acceptances is a
        rise of 1: it did not read as dropped at the previous boundary (at T1, the previous boundary, no item had read
        as dropped)."""
        events = log('T1', opening('DEF-1'), drop('DEF-1'), 'T2')
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'dropped')


class TASK273Rise(unittest.TestCase):
    def test_an_item_closed_at_one_boundary_and_open_at_the_next_is_a_rise_of_one(self):
        """TASK-273 (DEF-0205 (f); specification 7 revision 29, the third case): an item that read as closed at the
        previous batch's last acceptance and reads as open at this one, because a second record takes the record_id
        that its closing names as evidence, is in the number of open items at this boundary: start 0, end 1, rise 1,
        with no drop at all. The second proof is a record that a writer of the log other than the deferred recorder can
        add: specification 2 section 6.2 says a record_id is unique, and nothing checks it."""
        events = log(opening('DEF-1'), proof(), closing('DEF-1'), 'T1', proof(), 'T2')
        self.assertEqual(deferred_items.read_items(events[:4])['items']['DEF-1']['state'], 'closed')
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'open')
        self.assertEqual(deferred_flow.flow(events[:4], 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})

    def test_a_refused_record_that_repeats_the_evidence_id_makes_the_item_open(self):
        """TASK-273 (DEF-0205 (g); a limit of specification 2 section 6.2): a record.added whose payload repeats the
        record_id of the closing's evidence and is refused by the record checker (a required key is missing) still
        takes that record_id, because the held list of the item reader is built from every event of the four record
        payload types without the checker: the closing no longer holds, the item reads open and is in the end. The
        same log without that record is the control: the item reads closed and the end is 0."""
        refused = proof()
        del refused['fact_kind']
        self.assertTrue(records.check_record(refused))
        events = log(opening('DEF-1'), proof(), refused, closing('DEF-1'), 'T1')
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'open')
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})
        control = log(opening('DEF-1'), proof(), closing('DEF-1'), 'T1')
        self.assertEqual(deferred_items.read_items(control)['items']['DEF-1']['state'], 'closed')
        self.assertEqual(deferred_flow.flow(control, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})


class TASK275Rise(unittest.TestCase):
    def test_a_violation_event_that_repeats_the_evidence_id_makes_the_item_open(self):
        """TASK-275 (DEF-0207 (T1)): a violation.detected event after T1 whose payload repeats the record_id of the
        closing's evidence is held by the item reader (it is one of the four record payload types), so the closing no
        longer holds: the item reads closed at T1 and open at T2, and the batch that ends at T2 has start 0, end 1 and
        rise 1. The log up to T1 is the control: the item reads closed and the end is 0."""
        base = log(opening('DEF-1'), proof(), closing('DEF-1'), 'T1')
        events = base + [{'type': 'violation.detected', 'payload': proof(), 'event_id': 'e-5'},
                         dict(accepted('T2'), event_id='e-6')]
        self.assertEqual(deferred_items.read_items(base)['items']['DEF-1']['state'], 'closed')
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'open')
        self.assertEqual(deferred_flow.flow(base, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})

    def test_a_refused_record_added_after_the_boundary_turns_closed_into_open(self):
        """TASK-275 (DEF-0207 (T2); limit (f) of docs/runs/TASK-273-acceptance.md): a record.added after T1 whose
        payload repeats the record_id of the closing's evidence and is refused by the record checker (a required key
        is missing) still takes that record_id, because the held list is built without the checker: the item reads
        closed at T1 and open at T2, and the batch that ends at T2 has start 0, end 1 and rise 1. The log up to T1 is
        the control: the item reads closed and the end is 0."""
        refused = proof()
        del refused['fact_kind']
        self.assertTrue(records.check_record(refused))
        events = log(opening('DEF-1'), proof(), closing('DEF-1'), 'T1', refused, 'T2')
        self.assertEqual(deferred_items.read_items(events[:4])['items']['DEF-1']['state'], 'closed')
        self.assertEqual(deferred_items.read_items(events)['items']['DEF-1']['state'], 'open')
        self.assertEqual(deferred_flow.flow(events[:4], 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 0, 'rise': 0})
        self.assertEqual(deferred_flow.flow(events, 1, 0)['last_complete'],
                         {'accepted_tasks': 1, 'start': 0, 'end': 1, 'rise': 1})


class TASK268Cost(unittest.TestCase):
    def test_at_most_three_prefixes_are_read_and_the_events_are_not_changed(self):
        """TASK-268 AC5: read_items is called at most three times, however many acceptances there are; the events
        given are not changed."""
        events = log(opening('DEF-1'), *['T%d' % n for n in range(1, 8)])
        before = copy.deepcopy(events)
        with mock.patch.object(deferred_items, 'read_items', wraps=deferred_items.read_items) as read:
            deferred_flow.flow(events, 2, 0)
        self.assertLessEqual(read.call_count, 3)
        self.assertEqual(events, before)


class TASK268Purity(unittest.TestCase):
    def test_the_module_imports_only_the_item_reader_and_uses_no_clock_file_or_environment(self):
        """TASK-268 AC5 and TASK-273 (DEF-0205 (i)): the module imports exactly aieos_bootstrap.deferred_items (an exact
        whitelist: one import) and names none of the names and attributes of the list in this code. The list is a
        denylist and not a proof of purity: it names only the names of this list; a name or attribute not in it (for
        example a frame, code or class attribute, object.__setattr__, read_text or a clock function not listed) is not
        seen. The list holds `records` (the module records, which holds the record checker that the module must not
        use). The test does not see assignments into the imported module, calls through the objects that read_items
        returns, or code run at import."""
        tree = ast.parse(SRC.read_bytes().decode('utf-8'))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported |= {'%s.%s' % (node.module, a.name) for a in node.names}
        self.assertEqual(imported, {'aieos_bootstrap.deferred_items'})
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree)
                                                                           if isinstance(n, ast.Attribute)}
        for forbidden in ('open', 'os', 'sys', 'time', 'datetime', 'subprocess', 'environ', 'getenv', 'print', 'exec',
                          'eval', '__import__', 'getattr', 'globals', '__builtins__', 'compile', 'input',
                          'breakpoint', 'vars', 'records', 'setattr', 'delattr', 'hasattr', 'dir', 'locals', 'exit',
                          'quit', 'help', '__dict__', '__class__', '__globals__', '__subclasses__', 'license',
                          'copyright', 'credits', '__loader__', '__spec__', '__getattribute__', 'replace', 'rename',
                          'mkdir', 'touch', 'sleep', 'kill', 'readline', 'readlines', 'write', 'get_data',
                          'time_ns', 'process_time', 'utcnow', 'urandom'):
            self.assertNotIn(forbidden, names)


if __name__ == '__main__':
    unittest.main()
