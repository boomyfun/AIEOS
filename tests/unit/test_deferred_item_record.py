"""Unit tests of aieos_bootstrap.deferred_item_record (task TASK-252; DEF-0158), over a log held in memory whose appends
are decided by eventlog.append; no test writes a file, reads one, starts a process or reads a clock. Each test names its
criteria."""

import datetime
import hashlib
import json
import unittest

from aieos_bootstrap import deferred_item_record
from aieos_bootstrap import deferred_items
from aieos_bootstrap import eventlog
from aieos_bootstrap import records
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 8, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/deferred-record-root-252'
COMMIT = 'c' * 40
OPEN = {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8', 'blocks_release': True,
        'paths': ['src/a.py']}
LIMIT = {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1', 'paths': []}
DROP = {'action': 'dropped', 'why': 'w'}
CLOSE = {'action': 'closed', 'evidence': 'proof'}


def proof(record_id='proof', outcome='pass', commit=COMMIT, source='deterministic_tool_external_ci'):
    return {'record_id': record_id, 'fact_kind': 'observation', 'source_class': source, 'recorder': 'ci, made up',
            'subject': 'TASK-1', 'outcome': outcome, 'commit': commit}


class Store:
    """The log in memory; ``append`` is writer.append_event's shape, decided by eventlog.append."""

    def __init__(self, *payloads):
        self.log = b''
        self.calls = []
        for number, payload in enumerate(payloads, 1):
            task = payload['subject'] if payload['subject'].startswith('TASK-') else None
            name = 'e%d' % number
            r = eventlog.append(self.log, 'record.added', payload, name, NOW, task_id=task, recorder='made up')
            assert r.result == 'appended', (r.reason, r.findings)
            self.log += r.line

    def read_log(self, root):
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, **keywords):
        self.calls.append((root, event_type, payload, event_id, appended_at, recorder, keywords))
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return writer.WriteResult(r)

    def record(self, value, item='DEF-1', commit=None):
        return deferred_item_record.record(ROOT, item, value, NOW, commit=commit, read_log=self.read_log,
                                           append=self.append)

    def items(self):
        events = [json.loads(line) for line in self.log.splitlines()]
        return deferred_items.read_items(events)


class Record(unittest.TestCase):
    def refused(self, store, reason, value, item='DEF-1', commit=None):
        before = store.log
        answer = store.record(value, item, commit)
        self.assertEqual((answer['result'], answer['reason']), ('refused', reason), answer['findings'])
        self.assertTrue(answer['findings'])
        self.assertEqual(store.log, before)
        return answer

    def test_an_opening_is_appended_with_no_task_no_token_and_the_log_guard(self):
        """TASK-252 AC1: the record, the event id, the recorder, the guard, no task id and no fencing token."""
        store = Store(proof())
        before = store.log
        answer = store.record(OPEN)
        self.assertEqual((answer['result'], answer['reason'], answer['findings']), ('done', None, []))
        self.assertEqual(set(answer), set(deferred_item_record.RESULT_KEYS))
        (root, kind, payload, event_id, now, recorder, keywords), = store.calls
        self.assertEqual((root, kind, now, recorder), (ROOT, 'record.added', NOW, deferred_item_record.RECORDER))
        self.assertEqual(keywords, {'expected_log_sha256': hashlib.sha256(before).hexdigest()})
        self.assertEqual(records.check_record(payload), [])
        self.assertEqual(payload['record_id'], 'deferred-DEF-1-opened')
        self.assertEqual(payload['deferred_item'], OPEN)
        self.assertNotIn('commit', payload)
        self.assertEqual(event_id, hashlib.sha256(b'deferred-item-event\ndeferred-DEF-1-opened').hexdigest())
        self.assertEqual((answer['record_id'], answer['event_id']), (payload['record_id'], event_id))
        self.assertEqual(store.items()['items']['DEF-1']['state'], 'open')

    def test_a_limit_a_drop_and_a_closing(self):
        """TASK-252 AC2: each action leaves the item in its state."""
        store = Store(proof())
        self.assertEqual(store.record(LIMIT, 'DEF-2')['result'], 'done')
        self.assertEqual(store.record(OPEN, 'DEF-3')['result'], 'done')
        self.assertEqual(store.record(DROP, 'DEF-3')['result'], 'done')
        self.assertEqual(store.record(OPEN, 'DEF-4')['result'], 'done')
        answer = store.record(CLOSE, 'DEF-4', COMMIT)
        self.assertEqual(answer['result'], 'done', answer['findings'])
        self.assertEqual(answer['record_id'], 'deferred-DEF-4-ended')
        self.assertEqual({k: v['state'] for k, v in store.items()['items'].items()},
                         {'DEF-2': 'accepted_limit', 'DEF-3': 'dropped', 'DEF-4': 'closed'})
        self.assertEqual(store.items()['findings'], [])

    def test_an_id_that_has_an_opening_takes_no_second_one(self):
        """TASK-252 AC3: opened or limit after either kind is refused as repeated, and so is a second end."""
        store = Store()
        store.record(OPEN)
        self.refused(store, 'repeated', OPEN)
        self.refused(store, 'repeated', LIMIT)
        store.record(DROP)
        self.refused(store, 'repeated', DROP)
        other = Store()
        other.record(LIMIT)
        self.refused(other, 'repeated', OPEN)

    def test_an_end_of_an_item_that_is_not_open(self):
        """TASK-252 AC3: a drop or a closing of an unknown id or of an accepted limit is refused for the state."""
        store = Store(proof())
        self.refused(store, 'state', DROP)
        self.refused(store, 'state', CLOSE, commit=COMMIT)
        store.record(LIMIT)
        self.refused(store, 'state', DROP)
        self.refused(store, 'state', CLOSE, commit=COMMIT)

    def test_a_closing_whose_evidence_does_not_hold(self):
        """TASK-252 AC4: no such record, another commit, a failing outcome, a claimed class, two records of one id."""
        for evidence in ((), (proof(commit='d' * 40),), (proof(outcome='fail'),), (proof(source='agent_declared'),),
                         (proof(), proof())):
            store = Store(*evidence)
            store.record(OPEN)
            self.refused(store, 'state', CLOSE, commit=COMMIT)
            self.assertEqual(store.items()['items']['DEF-1']['state'], 'open')

    def test_a_record_the_checker_refuses(self):
        """TASK-252 AC5: a missing field, a wrong item id, an unknown action, a value that is no object, a commit on an
        opening and a closing with no commit."""
        store = Store(proof())
        missing = {k: v for k, v in OPEN.items() if k != 'why'}
        for value, item, commit in ((missing, 'DEF-1', None), (OPEN, 'DEF-x', None), (OPEN, 7, None),
                                    (dict(OPEN, action='reopened'), 'DEF-1', None), (None, 'DEF-1', None),
                                    (OPEN, 'DEF-1', COMMIT), (CLOSE, 'DEF-1', None),
                                    (dict(DROP, why=''), 'DEF-1', None)):
            self.refused(store, 'form', value, item, commit)

    def test_a_log_that_cannot_be_used(self):
        """TASK-252 AC5: a log with a finding, or a read that gives no bytes, is refused and nothing is appended."""
        for log in (b'{}\n', None):
            answer = deferred_item_record.record(ROOT, 'DEF-1', OPEN, NOW, read_log=lambda root: log, append=None)
            self.assertEqual((answer['result'], answer['reason']), ('refused', 'log'), repr(log))

    def test_an_append_that_is_not_done(self):
        """TASK-252 AC6: a refusal of the writer and an answer that is no WriteResult are the reason append."""
        class Changed:
            result, reason, seq, line, findings = 'refused', 'changed', None, None, ('changed: made up',)
        for got, word in ((writer.WriteResult(Changed()), 'refused changed'), ('x', 'not a WriteResult')):
            answer = deferred_item_record.record(ROOT, 'DEF-1', OPEN, NOW, read_log=lambda root: b'',
                                                 append=lambda *a, **k: got)
            self.assertEqual((answer['result'], answer['reason']), ('refused', 'append'))
            self.assertIn(word, ' '.join(answer['findings']))


if __name__ == '__main__':
    unittest.main()
