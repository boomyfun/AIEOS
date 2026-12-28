"""Integration test of the delegated acceptance (task TASK-242; DEF-0176): the recorder of held decisions and the recorder
of acceptances over a real event log kept in memory and appended by eventlog.append, then the derived-channel check as the
evaluation applies it and the governor over what they wrote. No file is opened and no process starts; the head and the
contract are made up. Each test names its criteria."""

import datetime
import hashlib
import json
import unittest

from aieos_bootstrap import deferred_item_record
from aieos_bootstrap import evaluation
from aieos_bootstrap import eventlog
from aieos_bootstrap import governor
from aieos_bootstrap import held_acceptance_record
from aieos_bootstrap import held_decision_record
from aieos_bootstrap import records
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 7, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/acceptance-root-242'
TASK = 'TASK-7'
COMMIT = 'a' * 40
CONTRACT = b'task: TASK-7\nverification_plan:\n  - {gate: G1, check: build}\n'
CONTRACT_HASH = hashlib.sha256(CONTRACT).hexdigest()
DIGEST = hashlib.sha256(CONTRACT + b'\n' + COMMIT.encode()).hexdigest()
VERSIONS = {'SPEC-001': 'v1'}
INPUTS = {'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False, 'weakens_evidence': False,
          'delegation_in_force': True, 'auto_accept': False, 'verification_plan': ['G0', 'G1'],
          'evidence_profile': [{'dimension': 'functional', 'evidence_types': ['build']}], 'applicable_articles': [],
          'policy_version': 'v2', 'level_version': 'v1', 'ruleset_version': 'v1'}


def request(state):
    return {'task_id': TASK, 'task_content_hash': DIGEST, 'evaluated_commit': COMMIT, 'intent_versions': dict(VERSIONS),
            'task_state': state, 'changed_paths': ['src/x.py'], 'retry_count': {'used': 0, 'limit': 2}}


def gates():
    return [{'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
             'recorder': 'external CI', 'subject': TASK, 'commit': COMMIT, 'intent_versions': dict(VERSIONS),
             'outcome': 'pass', 'gate': gate, 'evidence_type': kind, 'dimension': dimension}
            for rid, gate, kind, dimension in (('g0', 'G0', 'scope_check', 'scope'), ('g1', 'G1', 'build', 'functional'))]


def line(seq, kind, payload, **more):
    event = dict({'event_id': 'e%d' % seq, 'type': kind, 'appended_at': '2026-12-07T07:00:00Z', 'seq': seq,
                  'task_id': TASK, 'payload': payload}, **more)
    return json.dumps(event, separators=(',', ':')).encode('utf-8') + b'\n'


class Memory:
    """The event log as bytes in memory; append decides with eventlog.append, as the real writer does, and refuses when
    the log is not the one whose SHA-256 the caller gave."""

    def __init__(self, log):
        self.log = log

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
        return [item.event for item in report.lines if item.duplicate_of is None]

    def test_a_recorded_acceptance_moves_the_task_to_accepted_through_the_governor(self):
        """AC7: with the held decision and the acceptance in the log, the records the evaluation would give the governor
        move the task from IN_REVIEW to ACCEPTED, resting on AI; without the held decision they do not; a second
        acceptance is refused."""
        first = governor.evaluate(request('VERIFYING'), dict(INPUTS), gates())
        self.assertEqual(first['next_task_state'], 'IN_REVIEW')
        memory = Memory(line(1, 'task.approved', {'contract_version': 'v1', 'contract_hash': CONTRACT_HASH,
                                                  'approval_record': 'x'})
                        + line(2, 'task.submitted', {'commit': COMMIT, 'compensating': False},
                               fencing_token={'epoch': 'e1', 'counter': 1})
                        + line(3, 'decision.acceptance', first))
        done = held_decision_record.record(ROOT, TASK, 'D-1', b'made up', 'm', 's', 3, NOW, memory.read_log,
                                           memory.append)
        self.assertEqual(done['result'], 'done', done)
        args = dict(read=lambda *a: {'exit': 0, 'out': b'd' * 40 + b'\n', 'err': b'', 'error': None},
                    read_log=memory.read_log, append=memory.append,
                    contract_at=lambda *a: (({'owner_kept_act': 'false', 'write_set': {'paths': ['src/**']}},
                                              CONTRACT_HASH), None))
        got = held_acceptance_record.record(ROOT, TASK, 'D-1', NOW, **args)
        self.assertEqual(got['result'], 'done', got)
        events = self.events(memory)
        self.assertNotIn('fencing_token', events[-1])
        payloads = [e['payload'] for e in events if e['type'] == 'record.added']
        judged, notes = evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads))
        self.assertEqual(len([n for n in notes if 'advisory' in n]), 1, notes)
        out = governor.evaluate(request('IN_REVIEW'), dict(INPUTS), gates() + judged)
        self.assertEqual((out['next_task_state'], out['approval_record']), ('ACCEPTED', got['record_id']), out)
        self.assertTrue(out['rests_on_ai']['approval'])
        without = [e for e in events if 'held_decision' not in e['payload']]
        judged, _ = evaluation._channel(without, TASK, CONTRACT, [payloads[-1]], [payloads[-1]])
        out = governor.evaluate(request('IN_REVIEW'), dict(INPUTS), gates() + judged)
        self.assertEqual(out['next_task_state'], 'IN_REVIEW')
        again = held_acceptance_record.record(ROOT, TASK, 'D-1', NOW, **args)
        self.assertEqual((again['result'], again['reason']), ('refused', 'repeated'), again)

    def test_an_open_item_that_the_task_touches_needs_its_reason(self):
        """TASK-370 AC5: over the same log with an open item opened by its own recorder, the acceptance is refused with the
        log unchanged until the reason is given; the record with the reason moves the task to ACCEPTED."""
        first = governor.evaluate(request('VERIFYING'), dict(INPUTS), gates())
        memory = Memory(line(1, 'task.approved', {'contract_version': 'v1', 'contract_hash': CONTRACT_HASH,
                                                  'approval_record': 'x'})
                        + line(2, 'task.submitted', {'commit': COMMIT, 'compensating': False},
                               fencing_token={'epoch': 'e1', 'counter': 1})
                        + line(3, 'decision.acceptance', first))
        done = held_decision_record.record(ROOT, TASK, 'D-1', b'made up', 'm', 's', 3, NOW, memory.read_log,
                                           memory.append)
        self.assertEqual(done['result'], 'done', done)
        opened = deferred_item_record.record(
            ROOT, 'DEF-4', {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
                            'blocks_release': False, 'paths': ['src/x.py']}, NOW, read_log=memory.read_log,
            append=memory.append)
        self.assertEqual(opened['result'], 'done', opened)
        before = memory.log
        args = dict(read=lambda *a: {'exit': 0, 'out': b'd' * 40 + b'\n', 'err': b'', 'error': None},
                    read_log=memory.read_log, append=memory.append,
                    contract_at=lambda *a: (({'owner_kept_act': 'false', 'write_set': {'paths': ['src/**']}},
                                             CONTRACT_HASH), None))
        got = held_acceptance_record.record(ROOT, TASK, 'D-1', NOW, **args)
        self.assertEqual((got['result'], got['reason'], memory.log == before), ('refused', 'open_items', True), got)
        got = held_acceptance_record.record(ROOT, TASK, 'D-1', NOW, open_items=(('DEF-4', 'later'),), **args)
        self.assertEqual(got['result'], 'done', got)
        events = self.events(memory)
        self.assertEqual(events[-1]['payload']['held_acceptance']['open_items'], {'DEF-4': 'later'})
        payloads = [e['payload'] for e in events if e['type'] == 'record.added' and e.get('task_id') == TASK]
        judged, _ = evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads))
        out = governor.evaluate(request('IN_REVIEW'), dict(INPUTS), gates() + judged)
        self.assertEqual((out['next_task_state'], out['approval_record']), ('ACCEPTED', got['record_id']), out)


if __name__ == '__main__':
    unittest.main()
