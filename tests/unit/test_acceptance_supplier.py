"""Unit tests of the supplier of acceptances (task TASK-241; DEF-0176; specification 2 revision 24, section 10 point 11):
derived_facts' acceptances and the derived-channel check between the kept records and the governor (evaluation._channel,
evaluation._lowered), over records and events made up for the test; no file, process or network. Each test names its
criteria."""
import unittest

from aieos_bootstrap import derived_facts
from aieos_bootstrap import evaluation
from aieos_bootstrap import records

TASK = 'TASK-900'
CONTRACT = b'task: TASK-900\nverification_plan:\n  - {gate: G1, check: build}\n'
COMMIT = 'a' * 40
HASH = 'b' * 64
SHA = 'c' * 64
TOKEN = {'epoch': 'e1', 'counter': 1}


def acceptance(ref='D-2', digest=HASH, subject=TASK):
    return {'record_id': 'held-acceptance-%s-%s' % (digest, ref), 'fact_kind': 'authority',
            'source_class': 'decision_agent', 'recorder': 'made up', 'subject': subject, 'commit': COMMIT,
            'approval_binding': {'kind': 'acceptance', 'hash': digest}, 'decision_ref': ref,
            'held_acceptance': {'task_content_hash': digest}}


def held(ref='D-2'):
    return {'record_id': 'held-decision-%s-%s' % (ref, SHA), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': TASK,
            'evidence_type': 'held_decision',
            'held_decision': {'decision_id': ref, 'file_sha256': SHA, 'model': 'm', 'session': 's', 'line': 1}}


def event(kind, payload, task=TASK, **more):
    return dict({'type': kind, 'task_id': task, 'payload': payload}, **more)


def added(payload, **more):
    return event('record.added', payload, **more)


def log(*extra):
    return [event('task.submitted', {'commit': COMMIT})] + list(extra)


def facts_of(events):
    got = derived_facts.derived_facts(events, TASK, [])
    return got['facts']['acceptances'], got['findings']


class TheFact(unittest.TestCase):
    def test_a_well_formed_record_of_the_task_gives_its_id(self):
        """AC2: the record_id of a well-formed held_acceptance record of the task with no token."""
        record = acceptance()
        self.assertEqual(records.check_record(record), [])
        self.assertEqual(facts_of(log(added(record))), ([record['record_id']], []))

    def test_the_form_with_open_items_counts_as_the_form_without(self):
        """TASK-370 AC5: a record of either form of the value gives its id; one whose open_items is empty gives none."""
        for more, given in (({}, 1), ({'open_items': {'DEF-1': 'why'}}, 1), ({'open_items': {}}, 0)):
            record = dict(acceptance(), held_acceptance=dict({'task_content_hash': HASH}, **more))
            self.assertEqual(facts_of(log(added(record)))[0], [record['record_id']] * given, more)

    def test_what_gives_nothing(self):
        """AC2: a token, a record not well formed, another subject, another task's envelope, another event type."""
        record = acceptance()
        for events, words in (([added(record, fencing_token=TOKEN)], 'fencing token'),
                              ([added(dict(record, outcome='pass'))], 'not a well formed record'),
                              ([added(acceptance(subject='TASK-901'))], 'not a well formed record'),
                              ([added(record, task='TASK-901')], None),
                              ([event('violation.detected', record)], None)):
            got, findings = facts_of(log(*events))
            self.assertEqual(got, [], events)
            if words:
                self.assertTrue(any(words in f for f in findings), (events, findings))

    def test_a_record_id_held_more_than_once_resolves_nothing(self):
        """AC3: a second record event of any record type, any task and any form with the same record_id."""
        record = acceptance()
        rid = record['record_id']
        for second in (added(dict(record, decision_ref='D-3')), added({'record_id': rid}, task='TASK-901'),
                       event('violation.detected', {'record_id': rid}), event('decision.acceptance', {'record_id': rid}),
                       event('decision.execution', {'record_id': rid})):
            for events in ([added(record), second], [second, added(record)]):
                got, findings = facts_of(log(*events))
                self.assertEqual(got, [], events)
                self.assertTrue(any('more than once' in f for f in findings), (events, findings))


class TheChannel(unittest.TestCase):
    def judge(self, events, payloads, kept=None):
        return evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads) if kept is None else kept)

    def test_with_a_held_decision_the_acceptance_keeps_its_class(self):
        """AC4, AC5: the record keeps decision_agent and its keys, with the finding of an advisory standing."""
        record, decision = acceptance(), held()
        judged, notes = self.judge(log(added(decision), added(record)), [decision, record])
        self.assertEqual(judged[1], record, notes)
        self.assertEqual(len([n for n in notes if 'advisory' in n]), 1, notes)

    def test_what_is_lowered_and_loses_the_key(self):
        """AC4, AC6: no held decision, a token, a commit that was not submitted, a repeated id: the copy the governor reads
        is agent_declared and has no held_acceptance."""
        record, decision = acceptance(), held()
        cases = (([added(record)], log),
                 ([added(decision), added(record, fencing_token=TOKEN)], log),
                 ([added(decision), added(record)], lambda *extra: list(extra)),
                 ([added(decision), added(record), added(record, task='TASK-901')], log))
        for events, make in cases:
            payloads = [e['payload'] for e in events if e['task_id'] == TASK]
            judged, notes = self.judge(make(*events), payloads)
            copy = judged[len(judged) - 1]
            self.assertEqual(copy['source_class'], 'agent_declared', notes)
            self.assertNotIn('held_acceptance', copy)
            self.assertEqual(copy['approval_binding'], record['approval_binding'])

    def test_an_extra_record_resolves_nothing(self):
        """AC4: the same record given in extra_records, with no envelope, is lowered."""
        record, decision = acceptance(), held()
        judged, notes = self.judge(log(added(decision), added(record)), [decision], [decision, record])
        self.assertEqual(judged[1]['source_class'], 'agent_declared', notes)

    def test_another_record_gains_nothing_by_an_acceptance(self):
        """AC4: a decision_agent record with the same binding and decision but without the key is lowered."""
        record, decision = acceptance(), held()
        other = {k: v for k, v in record.items() if k != 'held_acceptance'}
        other['record_id'] = 'r-other'
        judged, notes = self.judge(log(added(decision), added(record), added(other)), [decision, record, other])
        self.assertEqual([r['source_class'] for r in judged],
                         ['deterministic_tool_local', 'decision_agent', 'agent_declared'], notes)


if __name__ == '__main__':
    unittest.main()
