"""Unit tests of aieos_bootstrap.held_decision_record (task TASK-204; DEF-0171), over a log and an append stand-in made up
for the test; no test writes a file, reads one, starts a process or reads a clock. Each test names its criteria."""

import datetime
import hashlib
import json
import unittest

from aieos_bootstrap import held_decision_record
from aieos_bootstrap import records
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 4, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/held-decision-root-204'
TASK = 'TASK-7'
DATA = b'a decision file, made up'
SHA = hashlib.sha256(DATA).hexdigest()


def line(seq, payload, task=TASK, kind='record.added'):
    return json.dumps({'event_id': 'e%d' % seq, 'type': kind, 'appended_at': '2026-12-04T07:00:00Z', 'seq': seq,
                       'task_id': task, 'payload': payload}, separators=(',', ':')).encode('utf-8') + b'\n'


def held(did, task=TASK):
    return {'record_id': 'held-decision-%s-%s' % (did, SHA), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': task,
            'evidence_type': 'held_decision',
            'held_decision': {'decision_id': did, 'file_sha256': SHA, 'model': 'm', 'session': 's', 'line': 1}}


class _Appended:
    result, reason, seq, line, findings = 'appended', None, 1, b'x', ()


class _Refused:
    result, reason, seq, line, findings = 'refused', 'changed', None, None, ('changed: made up',)


class Append:
    def __init__(self, answer=None):
        self.calls = []
        self.answer = _Appended() if answer is None else answer

    def __call__(self, *args, **keywords):
        self.calls.append((args, keywords))
        return writer.WriteResult(self.answer)


def run(log=b'', did='D-1', model='m', session='s', number=7, append=None):
    append = append or Append()
    answer = held_decision_record.record(ROOT, TASK, did, DATA, model, session, number, NOW,
                                         read_log=lambda root: log, append=append)
    return answer, append


class Record(unittest.TestCase):
    def test_appends_the_record_with_no_token_and_the_log_guard(self):
        """AC2: the payload, the event id, the recorder, the guard, no fencing token and no task change."""
        log = line(1, {'record_id': 'x', 'fact_kind': 'observation', 'source_class': 'agent_declared',
                       'recorder': 'made up', 'subject': TASK})
        answer, append = run(log=log)
        self.assertEqual((answer['result'], answer['reason'], answer['findings']), ('done', None, []))
        self.assertEqual(set(answer), set(held_decision_record.RESULT_KEYS))
        (args, keywords), = append.calls
        root, kind, payload, event_id, now, recorder = args
        self.assertEqual((root, kind, now, recorder), (ROOT, 'record.added', NOW, held_decision_record.RECORDER))
        self.assertEqual(keywords, {'task_id': TASK, 'expected_log_sha256': hashlib.sha256(log).hexdigest()})
        self.assertEqual(records.check_record(payload), [])
        self.assertEqual(payload['record_id'], 'held-decision-D-1-' + SHA)
        self.assertEqual(payload['held_decision'],
                         {'decision_id': 'D-1', 'file_sha256': SHA, 'model': 'm', 'session': 's', 'line': 7})
        self.assertEqual(event_id, hashlib.sha256(('held-decision-event\n' + payload['record_id']).encode()).hexdigest())
        self.assertEqual((answer['record_id'], answer['event_id']), (payload['record_id'], event_id))

    def test_a_repeated_id_of_any_task_is_refused(self):
        """AC3: an id a record.added already holds, of this or another task, well formed or not, is refused."""
        for log in (line(1, held('D-1')), line(1, held('D-1', 'TASK-8'), 'TASK-8')):
            answer, append = run(log=log)
            self.assertEqual((answer['result'], answer['reason'], append.calls), ('refused', 'repeated', []), log)
        answer, append = run(log=line(1, dict(held('D-1'), outcome='pass')))
        self.assertEqual((answer['result'], answer['reason'], append.calls), ('refused', 'log', []))
        answer, _ = run(log=line(1, held('D-2')))
        self.assertEqual(answer['result'], 'done')

    def test_a_log_with_findings_or_no_bytes_is_refused(self):
        """AC3: a log with a finding, or a read that gives no bytes, is refused and nothing is appended."""
        for log in (b'{}\n', None):
            answer, append = run(log=log)
            self.assertEqual((answer['result'], answer['reason'], append.calls), ('refused', 'log', []), repr(log))

    def test_a_form_the_checker_refuses_is_refused(self):
        """AC3: a decision_id, model, session or line the checker refuses appends nothing."""
        for kw in ({'did': 'D_1'}, {'model': ''}, {'session': '\udcff'}, {'number': 0}):
            answer, append = run(**kw)
            self.assertEqual((answer['result'], answer['reason'], append.calls), ('refused', 'form', []), kw)

    def test_a_refused_append_is_reported(self):
        """AC3: an append the writer refuses (a log changed since it was read) gives reason append and its findings."""
        answer, _ = run(append=Append(_Refused()))
        self.assertEqual((answer['result'], answer['reason']), ('refused', 'append'))
        self.assertIn('changed: made up', answer['findings'])


if __name__ == '__main__':
    unittest.main()
