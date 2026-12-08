"""Unit tests of aieos_bootstrap.deferred_items (tasks TASK-246 and TASK-248; specification 2 revision 28, section
6.2), over events made up for the test. Each test names its criteria in its own docstring."""

import unittest

from aieos_bootstrap import deferred_items

COMMIT = 'c' * 40
OTHER = 'd' * 40


def opening(item='DEF-1', blocking=False):
    value = {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
             'blocks_release': blocking, 'paths': []}
    return record(item, 'opened', value)


def limit(item='DEF-1'):
    return record(item, 'opened', {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1', 'paths': []})


def closing(item='DEF-1', evidence='proof', commit=COMMIT):
    return record(item, 'ended', {'action': 'closed', 'evidence': evidence}, commit=commit)


def drop(item='DEF-1'):
    return record(item, 'ended', {'action': 'dropped', 'why': 'w'})


def record(item, end, value, **kw):
    r = {'record_id': 'deferred-%s-%s' % (item, end), 'fact_kind': 'claim', 'source_class': 'agent_declared',
         'recorder': 'the core, made up', 'subject': item, 'deferred_item': value}
    r.update(kw)
    return r


def proof(record_id='proof', outcome='pass', commit=COMMIT, source='deterministic_tool_external_ci'):
    return {'record_id': record_id, 'fact_kind': 'observation', 'source_class': source, 'recorder': 'ci, made up',
            'subject': 'TASK-1', 'outcome': outcome, 'commit': commit}


def log(*payloads):
    return [{'event_id': 'e-%d' % n, 'type': 'record.added', 'payload': p} for n, p in enumerate(payloads, 1)]


def state(answer, item='DEF-1'):
    return answer['items'][item]['state']


class DeferredItems(unittest.TestCase):
    def test_empty_log(self):
        """AC1: a log without items gives no item, no finding and every number 0."""
        for events in ([], log(proof())):
            answer = deferred_items.read_items(events)
            self.assertEqual((answer['items'], answer['findings']), ({}, []))
            self.assertEqual(answer['counts'], dict.fromkeys(deferred_items.COUNTS, 0))

    def test_states_and_counts(self):
        """AC1, AC6: an open item, an accepted limit, a closed and a dropped item, with their numbers."""
        answer = deferred_items.read_items(log(
            opening('DEF-1', True), limit('DEF-2'), proof(), opening('DEF-3', True), closing('DEF-3'),
            opening('DEF-4', True), drop('DEF-4'), opening('DEF-5')))
        self.assertEqual(answer['findings'], [])
        self.assertEqual({k: v['state'] for k, v in answer['items'].items()},
                         {'DEF-1': 'open', 'DEF-2': 'accepted_limit', 'DEF-3': 'closed', 'DEF-4': 'dropped',
                          'DEF-5': 'open'})
        self.assertEqual(answer['counts'], {'opened': 4, 'closed': 1, 'dropped': 1, 'accepted_limits': 1, 'open': 2,
                                            'open_blocking': 1, 'blocking_dropped': 1})
        self.assertEqual(answer['items']['DEF-1']['opening']['blocks_release'], True)

    def test_a_later_opening_changes_nothing(self):
        """AC2: a second opening of an id is a finding; a limit does not overrule an open item, nor the reverse."""
        second = dict(limit(), record_id='deferred-DEF-1-opened')
        answer = deferred_items.read_items(log(opening(blocking=True), second))
        self.assertEqual((state(answer), len(answer['findings']), answer['counts']['open_blocking']), ('open', 1, 1))
        answer = deferred_items.read_items(log(limit(), opening(blocking=True)))
        self.assertEqual((state(answer), len(answer['findings'])), ('accepted_limit', 1))

    def test_ends_that_change_nothing(self):
        """AC3: an end without an opening or before it, a later end and an end of an accepted limit are findings."""
        self.assertEqual(len(deferred_items.read_items(log(drop()))['findings']), 1)
        answer = deferred_items.read_items(log(drop(), opening()))
        self.assertEqual((state(answer), len(answer['findings'])), ('open', 1))
        answer = deferred_items.read_items(log(opening(), drop(), proof(), closing()))
        self.assertEqual((state(answer), len(answer['findings'])), ('dropped', 1))
        for end in (drop(), closing()):
            answer = deferred_items.read_items(log(limit(), proof(), end))
            self.assertEqual((state(answer), len(answer['findings'])), ('accepted_limit', 1))

    def test_evidence_that_holds(self):
        """AC4: a pass record of either deterministic class at the closing commit closes, wherever it is in the log."""
        for source in deferred_items.EVIDENCE_SOURCES:
            for events in (log(opening(), proof(source=source), closing()),
                           log(opening(), closing(), proof(source=source))):
                answer = deferred_items.read_items(events)
                self.assertEqual((state(answer), answer['findings']), ('closed', []), source)

    def test_evidence_that_does_not_hold(self):
        """AC4: no record, two records, another outcome, commit or class: the item stays open with a finding."""
        cases = [[], [proof(), proof()], [proof(outcome='fail')], [proof(commit=OTHER)],
                 [proof(source='agent_declared')], [proof(source='decision_agent')], [proof(record_id='else')]]
        for held in cases:
            answer = deferred_items.read_items(log(opening(blocking=True), *held, closing()))
            self.assertEqual((state(answer), len(answer['findings']), answer['counts']['open_blocking']),
                             ('open', 1, 1), held)

    def test_a_later_repeat_of_the_evidence_reopens_with_a_finding(self):
        """AC4: the evidence is read over the whole log, so a later second record of its id shows the item open."""
        answer = deferred_items.read_items(log(opening(), proof(), closing(), proof()))
        self.assertEqual((state(answer), len(answer['findings'])), ('open', 1))

    def test_a_drop_after_a_closing_that_does_not_hold(self):
        """AC3: a closing that does not hold ends nothing, so a later drop still ends the item."""
        answer = deferred_items.read_items(log(opening(), closing(), drop()))
        self.assertEqual((state(answer), len(answer['findings'])), ('dropped', 1))

    def test_records_that_do_not_count(self):
        """AC5: a record with a fencing token on its event, added by another event type or refused by the checker is a
        finding and changes nothing."""
        tokened = log(opening())
        tokened[0]['fencing_token'] = {'epoch': 1, 'counter': 1}
        other_type = log(opening())
        other_type[0]['type'] = 'violation.detected'
        refused = log(dict(opening(), fact_kind='authority'))
        for events in (tokened, other_type, refused):
            answer = deferred_items.read_items(events)
            self.assertEqual((answer['items'], len(answer['findings'])), ({}, 1), events)

    def test_evidence_added_by_another_event_type_does_not_hold(self):
        """TASK-248 AC1: a pass record that is not added by record.added closes nothing."""
        for kind in ('violation.detected', 'decision.acceptance', 'decision.execution'):
            events = log(opening(), proof(), closing())
            events[1]['type'] = kind
            answer = deferred_items.read_items(events)
            self.assertEqual((state(answer), len(answer['findings'])), ('open', 1), kind)

    def test_evidence_that_the_record_checker_refuses_does_not_hold(self):
        """TASK-248 AC2: a record the checker finds something in closes nothing, whatever its outcome and class."""
        for broken in (dict(proof(), fact_kind='rumour'), dict(proof(), extra=1), dict(proof(), recorder=''),
                       {k: v for k, v in proof().items() if k != 'subject'},
                       {k: v for k, v in proof().items() if k != 'source_class'}):
            answer = deferred_items.read_items(log(opening(), broken, closing()))
            self.assertEqual((state(answer), len(answer['findings'])), ('open', 1), broken)

    def test_evidence_of_an_event_with_a_fencing_token_holds(self):
        """TASK-248 AC3: the evidence may come from a task's own run, whose event has a fencing token."""
        events = log(opening(), proof(), closing())
        events[1]['fencing_token'] = {'epoch': 1, 'counter': 1}
        answer = deferred_items.read_items(events)
        self.assertEqual((state(answer), answer['findings']), ('closed', []))

    def test_events_without_a_string_event_id_are_each_read(self):
        """TASK-248 AC4: an event with no event_id, or one that is not a string, is read; nothing raises."""
        for bad in (None, 7, ['x'], {'a': 1}):
            events = log(opening(), proof(), closing())
            for event in events:
                if bad is None:
                    del event['event_id']
                else:
                    event['event_id'] = bad
            answer = deferred_items.read_items(events)
            self.assertEqual((state(answer), answer['findings']), ('closed', []), bad)

    def test_an_event_type_that_is_not_a_string_raises_nothing(self):
        """TASK-248 AC4: an event whose type is not a string is no evidence and no item record."""
        events = log(opening(), proof(), closing())
        events[1]['type'] = ['record.added']
        answer = deferred_items.read_items(events)
        self.assertEqual((state(answer), len(answer['findings'])), ('open', 1))

    def test_a_record_id_that_is_not_a_string_matches_nothing(self):
        """TASK-248 AC4: the evidence is named by a string, and a number with the same text is not it."""
        answer = deferred_items.read_items(log(opening(), proof(record_id=1), closing(evidence='1')))
        self.assertEqual((state(answer), len(answer['findings'])), ('open', 1))
        answer = deferred_items.read_items(log(opening(), proof(record_id=1), proof(record_id='1'),
                                               closing(evidence='1')))
        self.assertEqual((state(answer), answer['findings']), ('closed', []))

    def test_a_repeated_event_is_read_once(self):
        """AC5: an event whose event_id an earlier one has is passed over."""
        events = log(opening(), proof(), closing())
        answer = deferred_items.read_items(events + events)
        self.assertEqual((state(answer), answer['findings']), ('closed', []))


if __name__ == '__main__':
    unittest.main()
