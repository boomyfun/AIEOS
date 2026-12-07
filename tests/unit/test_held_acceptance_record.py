"""Unit tests of aieos_bootstrap.held_acceptance_record (task TASK-242; DEF-0176), over a log, a head, a contract and an
append made up for the test; no test writes a file, reads one, starts a process or reads a clock. Each test names its
criteria."""

import datetime
import hashlib
import json
import unittest

from aieos_bootstrap import evaluation
from aieos_bootstrap import governor
from aieos_bootstrap import held_acceptance_record as H
from aieos_bootstrap import records
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 7, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/held-acceptance-root-242'
TASK = 'TASK-7'
HEAD = 'd' * 40
COMMIT = 'a' * 40
CONTRACT_HASH = 'e' * 64
DIGEST = 'b' * 64
SHA = 'c' * 64
TOKEN = {'epoch': 'e1', 'counter': 1}
CI = 'deterministic_tool_external_ci'
VERSIONS = {'SPEC-001': 'v1'}


def decision_record(state='VERIFYING', digest=DIGEST, **inputs):
    """A real acceptance decision of the governor: from VERIFYING with passing gates it holds the task in IN_REVIEW."""
    request = {'task_id': TASK, 'task_content_hash': digest, 'evaluated_commit': COMMIT, 'intent_versions': dict(VERSIONS),
               'task_state': state, 'changed_paths': ['src/x.py'], 'retry_count': {'used': 0, 'limit': 2}}
    given = {'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False, 'weakens_evidence': False,
             'delegation_in_force': True, 'auto_accept': False, 'verification_plan': ['G0', 'G1'],
             'evidence_profile': [{'dimension': 'functional', 'evidence_types': ['build']}], 'applicable_articles': [],
             'policy_version': 'v2', 'level_version': 'v1', 'ruleset_version': 'v1'}
    given.update(inputs)
    return governor.evaluate(request, given, gates())


def gates():
    return [{'record_id': rid, 'fact_kind': 'observation', 'source_class': CI, 'recorder': 'external CI', 'subject': TASK,
             'commit': COMMIT, 'intent_versions': dict(VERSIONS), 'outcome': 'pass', 'gate': gate, 'evidence_type': kind,
             'dimension': dimension}
            for rid, gate, kind, dimension in (('g0', 'G0', 'scope_check', 'scope'), ('g1', 'G1', 'build', 'functional'))]


def held(did='D-1', task=TASK):
    return {'record_id': 'held-decision-%s-%s' % (did, SHA), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': task,
            'evidence_type': 'held_decision',
            'held_decision': {'decision_id': did, 'file_sha256': SHA, 'model': 'm', 'session': 's', 'line': 1}}


def approved():
    return ('task.approved', {'contract_version': 'v1', 'contract_hash': CONTRACT_HASH, 'approval_record': 'x'}, {})


def submitted():
    return ('task.submitted', {'commit': COMMIT, 'compensating': False}, {'fencing_token': TOKEN})


def decided(payload=None):
    return ('decision.acceptance', decision_record() if payload is None else payload, {})


def added(payload, **more):
    return ('record.added', payload, more)


def log_of(items):
    lines = []
    for n, (kind, payload, more) in enumerate(items, 1):
        event = {'event_id': 'e%d' % n, 'type': kind, 'appended_at': '2026-12-07T07:00:00Z', 'seq': n,
                 'task_id': more.get('task', TASK), 'payload': payload}
        if 'fencing_token' in more:
            event['fencing_token'] = more['fencing_token']
        lines.append(json.dumps(event, separators=(',', ':')).encode('utf-8') + b'\n')
    return b''.join(lines)


def good():
    return [approved(), submitted(), decided(), added(held())]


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


def head_ok(repo, args, timeout):
    return {'exit': 0, 'out': (HEAD + '\n').encode(), 'err': b'', 'error': None}


def contract(owner_kept_act='false', digest=CONTRACT_HASH):
    def contract_at(root, head, task_id):
        value = {'contract_version': 'v1'}
        if owner_kept_act is not None:
            value['owner_kept_act'] = owner_kept_act
        return (value, digest), None
    return contract_at


def run(items=None, did='D-1', log=None, read=head_ok, contract_at=None, append=None):
    append = append or Append()
    data = log_of(good() if items is None else items) if log is None else log
    answer = H.record(ROOT, TASK, did, NOW, read=read, read_log=lambda root: data, append=append,
                      contract_at=contract_at or contract())
    return answer, append, data


class Done(unittest.TestCase):
    def test_the_decision_used_holds_the_task_in_review(self):
        """AC2: the made decision is the governor's own, a decision with next_task_state IN_REVIEW."""
        record = decision_record()
        self.assertEqual((record['next_task_state'], record['task_content_hash']), ('IN_REVIEW', DIGEST))
        self.assertIsNotNone(record['decision'])

    def test_appends_the_record_with_no_token_and_the_log_guard(self):
        """AC3: the payload, the event id, the recorder, the guard, no fencing token and no task change."""
        answer, append, log = run()
        self.assertEqual((answer['result'], answer['reason'], answer['findings']), ('done', None, []))
        self.assertEqual(set(answer), set(H.RESULT_KEYS))
        (args, keywords), = append.calls
        root, kind, payload, event_id, now, recorder = args
        self.assertEqual((root, kind, now, recorder), (ROOT, 'record.added', NOW, H.RECORDER % 'D-1'))
        self.assertEqual(keywords, {'task_id': TASK, 'expected_log_sha256': hashlib.sha256(log).hexdigest()})
        self.assertEqual(records.check_record(payload), [])
        self.assertEqual(payload, {
            'record_id': 'held-acceptance-%s-D-1' % DIGEST, 'fact_kind': 'authority', 'source_class': 'decision_agent',
            'recorder': H.RECORDER % 'D-1', 'subject': TASK, 'approval_binding': {'kind': 'acceptance', 'hash': DIGEST},
            'decision_ref': 'D-1', 'commit': COMMIT, 'held_acceptance': {'task_content_hash': DIGEST}})
        self.assertEqual(event_id, hashlib.sha256(('held-acceptance-event\n' + payload['record_id']).encode()).hexdigest())
        self.assertEqual((answer['record_id'], answer['event_id']), (payload['record_id'], event_id))


class Refusals(unittest.TestCase):
    def check(self, reason, **kw):
        answer, append, _ = run(**kw)
        self.assertEqual((answer['result'], answer['reason'], append.calls), ('refused', reason, []), (kw, answer))
        return answer

    def test_a_task_not_in_review(self):
        """AC2: no approval, no submission, no decision after the submission, an error record, another next state, and a
        task event, a violation or a blocking record after the decision."""
        error = {k: v for k, v in decision_record().items() if k in ('record_id', 'fact_kind', 'source_class', 'recorder',
                                                                     'subject')}
        error.update(decision=None, error='made up')
        violation = {'record_id': 'v1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                     'recorder': 'made up', 'subject': TASK, 'outcome': 'blocking', 'blocking_kind': 'other'}
        for items in ([submitted(), decided(), added(held())],
                      [approved(), decided(), added(held())],
                      [approved(), decided(), submitted(), added(held())],
                      [approved(), submitted(), added(held())],
                      good() + [decided(error)],
                      [approved(), submitted(), decided(dict(decision_record(), next_task_state='REWORK')), added(held())],
                      good() + [submitted()],
                      good() + [approved()],
                      good() + [added(violation)]):
            self.check('state', items=items)

    def test_a_violation_detected_after_the_decision(self):
        """TASK-244 AC1: a violation.detected event of the task after the decision refuses it as the state."""
        detected = {'record_id': 'v2', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                    'recorder': 'made up', 'subject': TASK, 'outcome': 'blocking', 'blocking_kind': 'violation'}
        answer = self.check('state', items=good() + [('violation.detected', detected, {})])
        self.assertIn('violation.detected', answer['findings'][0])

    def test_a_decision_without_or_with_a_malformed_hash_or_commit(self):
        """TASK-244 AC2: a decision with no content hash or no commit is refused as the state; a malformed one is
        refused by the record checker as the log."""
        for key in ('task_content_hash', 'evaluated_commit'):
            without = {k: v for k, v in decision_record().items() if k != key}
            self.check('state', items=[approved(), submitted(), decided(without), added(held())])
            for bad in ('x', 'A' * 64, None):
                self.check('log', items=[approved(), submitted(), decided(dict(decision_record(), **{key: bad})),
                                         added(held())])

    def test_a_task_event_the_evaluation_would_not_pass(self):
        """TASK-244 AC4: a task.* event other than task.submitted after the last approval, before the decision, is
        refused as the state, as the evaluation refuses the same log."""
        blocked = ('task.blocked', {'reason': 'made up', 'blocked_by': ['x']}, {})
        unblocked = ('task.unblocked', {'reason': 'made up'}, {})
        for items in ([approved(), submitted(), blocked, decided(), added(held())],
                      [approved(), blocked, unblocked, submitted(), decided(), added(held())]):
            answer = self.check('state', items=items)
            self.assertIn('task.blocked', answer['findings'][0])
            with self.assertRaises(evaluation._Stop) as stopped:
                evaluation._task_events(lambda root: log_of(items), ROOT, TASK)
            self.assertEqual(stopped.exception.reason, 'state')

    def test_the_head_and_the_contract(self):
        """AC4: a head not read, a contract not read or out of form, or another hash than the approved one."""
        self.check('head', read=lambda *a: {'exit': 1, 'out': b'', 'err': b'', 'error': None})
        for bad in (lambda *a: (None, ['made up']), lambda *a: None, lambda *a: (('x', CONTRACT_HASH), None)):
            self.check('contract', contract_at=bad)
        self.check('contract', contract_at=contract(digest='f' * 64))

    def test_owner_kept_act_not_false(self):
        """AC4: true, absent or another value is refused."""
        for value in ('true', None, 'False', False):
            self.check('owner_kept_act', contract_at=contract(owner_kept_act=value))

    def test_a_decision_the_log_does_not_hold_for_the_task(self):
        """AC5: an id not held, held for another task, held with a token or held twice."""
        base = [approved(), submitted(), decided()]
        for items in (base, base + [added(held('D-2'))], base + [added(held(task='TASK-8'), task='TASK-8')],
                      base + [added(held(), fencing_token=TOKEN)],
                      base + [added(held()), added(held(task='TASK-8'), task='TASK-8')]):
            self.check('decision', items=items)

    def test_a_record_id_already_in_the_log(self):
        """AC5: a second acceptance of the same content hash by the same decision is refused."""
        first = {'record_id': 'held-acceptance-%s-D-1' % DIGEST, 'fact_kind': 'observation',
                 'source_class': 'agent_declared', 'recorder': 'made up', 'subject': TASK}
        answer = self.check('repeated', items=good() + [added(first)])
        self.assertEqual(answer['record_id'], first['record_id'])

    def test_the_log_and_the_append(self):
        """AC6: a log with a finding or no bytes is refused; an append the writer refuses is reported."""
        self.check('log', log=b'{}\n')
        answer = H.record(ROOT, TASK, 'D-1', NOW, read=head_ok, read_log=lambda root: None, append=Append(),
                          contract_at=contract())
        self.assertEqual((answer['result'], answer['reason']), ('refused', 'log'))
        answer, _, _ = run(append=Append(_Refused()))
        self.assertEqual((answer['result'], answer['reason']), ('refused', 'append'))
        self.assertIn('changed: made up', answer['findings'])


if __name__ == '__main__':
    unittest.main()
