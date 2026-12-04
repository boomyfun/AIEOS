"""Integration test of held decisions (task TASK-204; DEF-0171): the recorder over a real event log kept in memory and
appended by eventlog.append, and the facts and the check over what it wrote. No file is opened and no process starts;
the writer's own append, its store and its refusal of a project without one are tested by the writer's tests, not here.
Each test names its criteria."""

import datetime
import hashlib
import unittest

from aieos_bootstrap import derived_channel
from aieos_bootstrap import derived_facts
from aieos_bootstrap import eventlog
from aieos_bootstrap import held_decision_record
from aieos_bootstrap import records
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 4, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/held-decision-root-204'
TASK = 'TASK-7'


class Memory:
    """The event log as bytes in memory; append decides with eventlog.append, as the real writer does, and refuses when
    the log is not the one whose SHA-256 the caller gave."""

    def __init__(self):
        self.log = b''

    def read_log(self, root):
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None,
               expected_log_sha256=None):
        if expected_log_sha256 != hashlib.sha256(self.log).hexdigest():
            raise AssertionError('the recorder did not guard the append by the log it read')
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return writer.WriteResult(r)


class Flow(unittest.TestCase):
    def events(self, memory):
        report = records.check_log(memory.log)
        self.assertEqual(report.findings(), [])
        return [line.event for line in report.lines if line.duplicate_of is None]

    def test_a_held_decision_resolves_a_decision_agent_record_of_its_task(self):
        """AC2, AC5: the record is appended once with no token, a second call is refused as repeated, and the facts and
        the check keep a decision_agent record of the task by it, never a human_authority record nor a record of another
        task."""
        memory = Memory()
        args = (ROOT, TASK, 'D-1', b'made up', 'm', 's', 3, NOW, memory.read_log, memory.append)
        done = held_decision_record.record(*args)
        self.assertEqual(done['result'], 'done', done)
        events = self.events(memory)
        self.assertEqual(len(events), 1)
        self.assertNotIn('fencing_token', events[0])
        self.assertEqual((events[0]['type'], events[0]['task_id']), ('record.added', TASK))
        again = held_decision_record.record(*args)
        self.assertEqual((again['result'], again['reason']), ('refused', 'repeated'))
        self.assertEqual(len(self.events(memory)), 1)
        facts = derived_facts.derived_facts(self.events(memory), TASK, [])['facts']
        self.assertEqual(facts['held_decisions'], [{'task': TASK, 'decision_id': 'D-1'}])
        review = {'record_id': 'r1', 'source_class': 'decision_agent', 'subject': TASK, 'decision_ref': 'D-1'}
        owner = dict(review, record_id='r2', source_class='human_authority')
        other = dict(review, record_id='r3', subject='TASK-8')
        envelopes = [{'record_id': r, 'task_id': TASK} for r in ('r1', 'r2', 'r3')]
        got = derived_channel.check_records([review, owner, other], dict(facts, events=envelopes))['results']
        self.assertEqual([r['standing'] for r in got], ['decision_agent', 'agent_declared', 'agent_declared'])


if __name__ == '__main__':
    unittest.main()
