"""TASK-201 (draft for the trial of D-8553): the derived-channel check between evaluate_task's kept records and the governor,
tested on evaluation._channel with made-up records and events; no file, process or network."""
import unittest
from unittest import mock

from aieos_bootstrap import ci_read
from aieos_bootstrap import derived_channel
from aieos_bootstrap import evaluation
from aieos_bootstrap import governor
from aieos_bootstrap import records

TASK = 'TASK-900'
CONTRACT = b'task: TASK-900\nverification_plan:\n  - {gate: G1, check: build}\n'
COMMIT = 'a' * 40


def event(kind, payload, **more):
    return dict({'type': kind, 'task_id': TASK, 'payload': payload}, **more)


def gate_record():
    return {'record_id': 'g1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
            'recorder': 'made up', 'subject': TASK, 'gate': 'G1', 'outcome': 'pass', 'commit': COMMIT,
            'intent_versions': {'SPEC-001': 'v1'}, 'ci_run': {'run_id': '47', 'job_id': '91', 'step': '3'}}


def fetched(head):
    value = ci_read.fetch_value(47, {'result': 'read', 'reason': None, 'run': {
        'id': 47, 'head_sha': head, 'head_branch': 'task/' + TASK, 'event': 'push',
        'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed', 'conclusion': 'success'},
        'jobs': [{'id': 91, 'name': 'checks', 'conclusion': 'success',
                  'steps': [{'number': 3, 'name': 'G1 build', 'conclusion': 'success'}]}]})
    return {'record_id': ci_read.fetch_record_id(value), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': TASK,
            'evidence_type': 'ci_fetch', 'ci_fetch': value}


def local(rid, **more):
    return dict({'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                 'recorder': 'made up', 'subject': TASK, 'evidence_type': 'unit_test'}, **more)


REQUEST = {'task_id': TASK, 'task_content_hash': 'c' * 64, 'evaluated_commit': COMMIT, 'intent_versions': {'SPEC-001': 'v1'},
           'task_state': 'VERIFYING', 'changed_paths': ['src/x.py'], 'retry_count': {'used': 0, 'limit': 2}}
INPUTS = {'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False, 'weakens_evidence': False,
          'delegation_in_force': True, 'auto_accept': False, 'verification_plan': ['G0', 'G1'],
          'evidence_profile': [{'dimension': 'functional', 'evidence_types': ['build', 'lint', 'unit_test']}],
          'applicable_articles': [], 'policy_version': 'v2', 'level_version': 'v1', 'ruleset_version': 'v1'}


def judged_and_decided(records_of):
    """The records go through _channel with the log's answer for the build step, then to the governor."""
    payloads = records_of + [fetched(COMMIT)]
    events = [event('task.submitted', {'commit': COMMIT})] + [event('record.added', r) for r in payloads]
    judged, notes = evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads))
    return judged, notes, governor.evaluate(REQUEST, INPUTS, judged)


class AGateAndATypeInOneRecord(unittest.TestCase):
    """TASK-343 (DEF-0268), rule (E): a pass record with both keys counts for no gate and no type; a fail record keeps its class."""

    def record(self, rid, **more):
        return dict(gate_record(), record_id=rid, dimension='functional', **more)

    def test_the_step_and_the_facts_serve_the_same_record_with_one_of_the_keys(self):
        judged, notes, out = judged_and_decided([self.record('r-gate')])
        self.assertEqual(judged[0]['source_class'], 'deterministic_tool_external_ci', notes)
        self.assertEqual(out['missing_gates'], ['G0'], out)
        typed = self.record('r-type', evidence_type='build')
        del typed['gate']
        judged, notes, out = judged_and_decided([typed])
        self.assertEqual(judged[0]['source_class'], 'deterministic_tool_external_ci', notes)
        self.assertEqual(out['profile_used'][0]['missing_types'], ['lint', 'unit_test'], out)

    def test_a_pass_record_with_both_keys_meets_no_entry_and_passes_no_gate(self):
        both = [self.record('r-' + kind, evidence_type=kind) for kind in ('build', 'unit_test', 'lint')]
        for record in both:
            self.assertEqual(records.check_record(record), [])
        for given in [[one] for one in both] + [both]:
            judged, notes, out = judged_and_decided(given)
            self.assertEqual([r['source_class'] for r in judged[:-1]], ['agent_declared'] * len(given), notes)
            self.assertEqual(out['missing_gates'], ['G0', 'G1'], out)
            self.assertEqual(out['profile_used'][0]['missing_types'], ['build', 'lint', 'unit_test'], out)
            self.assertEqual(sum('both the key gate and the key evidence_type' in n for n in notes), len(given), notes)
        self.assertFalse(governor._candidate(judged_and_decided(both[:1])[0][0], 'build', INPUTS))

    def test_a_fail_record_with_both_keys_keeps_its_class(self):
        judged, notes, out = judged_and_decided([self.record('r-fail', evidence_type='build', outcome='fail')])
        self.assertEqual(judged[0]['source_class'], 'deterministic_tool_external_ci', notes)
        self.assertEqual(out['failed_gates'], ['G1'], out)


class TheExtraRecords(unittest.TestCase):
    def test_an_extra_record_never_takes_a_log_envelope(self):
        """An extra gate record that reuses the id of a decision event of the log, or of a log record left out as out of
        form, is lowered by rule (C); the same record taken from the log keeps its class."""
        record, answer = gate_record(), fetched(COMMIT)
        base = [event('task.submitted', {'commit': COMMIT}), event('record.added', answer)]
        for kind in ('decision.acceptance', 'record.added'):
            log = base + [event(kind, {'record_id': record['record_id']})]
            judged, notes = evaluation._channel(log, TASK, CONTRACT, [answer], [answer, record])
            self.assertEqual(judged[1]['source_class'], 'agent_declared', notes)
            self.assertTrue(any("'g1'" in n and '(C)' in n for n in notes), notes)
            judged, notes = evaluation._channel(log, TASK, CONTRACT, [answer, record], [answer, record])
            self.assertEqual(judged[1]['source_class'], 'deterministic_tool_external_ci', notes)

    def test_an_extra_record_with_the_id_of_a_kept_log_record_is_left_out(self):
        """So _channel never sees two kept records of one record_id, and one group's answer never replaces the other's."""
        record = gate_record()
        kept, left_out, hidden = evaluation._kept([record], [local(record['record_id'])])
        self.assertEqual((kept, hidden), ([record], []))
        self.assertTrue(any('repeated' in n for n in left_out), left_out)

    def test_a_record_with_no_answer_of_the_check_is_lowered(self):
        """Fail closed: a kept record for which the check gives no result counts as agent_declared."""
        one, two = local('r-1'), local('r-2')
        partial = {'results': [{'record_id': 'r-1', 'standing': 'deterministic_tool_local', 'reasons': []}], 'findings': []}
        with mock.patch.object(derived_channel, 'check_records', lambda *a: partial):
            judged, notes = evaluation._channel([], TASK, CONTRACT, [], [one, two])
        self.assertEqual([r['source_class'] for r in judged], ['deterministic_tool_local', 'agent_declared'])
        self.assertTrue(any('r-2' in n and 'gave no answer' in n for n in notes), notes)

    def test_a_fail_or_blocking_record_keeps_its_class(self):
        for outcome in ('fail', 'blocking'):
            record = local('r-' + outcome, outcome=outcome)
            judged, notes = evaluation._channel([], TASK, CONTRACT, [], [record])
            self.assertEqual(judged, [record])
            self.assertTrue(any('keeps its class' in n for n in notes), notes)

    def test_a_ci_fetch_record_is_not_lowered(self):
        """It is evidence of no requirement, so it keeps its form and gives no note."""
        record = local('ci-fetch-1-' + '0' * 64, evidence_type='ci_fetch',
                       ci_fetch={'run_id': '1', 'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None})
        judged, notes = evaluation._channel([], TASK, CONTRACT, [], [record])
        self.assertEqual(judged, [record])
        self.assertFalse(any(record['record_id'] in n and 'agent_declared' in n for n in notes), notes)

    def test_a_gate_record_keeps_its_class_only_with_an_answer_of_its_commit(self):
        """The logged answer's head commit binds the standing: an answer of the record's commit keeps the class, an answer
        of another commit lowers the record."""
        for head, standing in ((COMMIT, 'deterministic_tool_external_ci'), ('c' * 40, 'agent_declared')):
            record, answer = gate_record(), fetched(head)
            self.assertEqual(records.check_record(answer), [])
            events = [event('task.submitted', {'commit': COMMIT}), event('record.added', record),
                      event('record.added', answer)]
            payloads = [record, answer]
            judged, notes = evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads))
            self.assertEqual([r['source_class'] for r in judged], [standing, 'deterministic_tool_local'], notes)

    def test_a_review_record_is_lowered_for_want_of_a_held_decision(self):
        """A review record whose support is a decision_ref counts as agent_declared when the log holds no held_decision
        record of the task (D-8380)."""
        review = {'record_id': 'r-da', 'fact_kind': 'observation', 'source_class': 'decision_agent', 'recorder': 'made up',
                  'subject': TASK, 'commit': COMMIT, 'intent_versions': {'SPEC-001': 'v1'},
                  'evidence_type': 'decision_agent_review', 'dimension': 'GOV-004', 'outcome': 'pass',
                  'decision_ref': 'D-2', 'basis': 'b-1', 'stands_for': 'human_review'}
        self.assertEqual(records.check_record(review), [])
        events = [event('task.submitted', {'commit': COMMIT}), event('record.added', review)]
        judged, notes = evaluation._channel(events, TASK, CONTRACT, [review], [review])
        self.assertEqual([r['source_class'] for r in judged], ['agent_declared'])
        self.assertTrue(any('(A)' in n for n in notes), notes)

    def test_a_held_decision_keeps_a_review_record_and_is_not_lowered(self):
        """TASK-203: with a held_decision record of the task (no token), the decision_agent review keeps its class,
        the held_decision record is not lowered and a finding says the standing is advisory; a human_authority record
        with the same decision_ref is lowered, and so is the review when the held record carries a token."""
        sha = 'c' * 64
        held = {'record_id': 'held-decision-D-2-' + sha, 'fact_kind': 'observation',
                'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': TASK,
                'evidence_type': 'held_decision',
                'held_decision': {'decision_id': 'D-2', 'file_sha256': sha, 'model': 'm', 'session': 's', 'line': 1}}
        review = {'record_id': 'r-da', 'fact_kind': 'observation', 'source_class': 'decision_agent',
                  'recorder': 'made up', 'subject': TASK, 'commit': COMMIT, 'intent_versions': {'SPEC-001': 'v1'},
                  'evidence_type': 'decision_agent_review', 'dimension': 'GOV-004', 'outcome': 'pass',
                  'decision_ref': 'D-2', 'basis': 'b-1', 'stands_for': 'human_review'}
        owner = dict(review, record_id='r-owner', source_class='human_authority')
        for token, standing in ((None, 'decision_agent'), ({'epoch': 'e1', 'counter': 1}, 'agent_declared')):
            more = {} if token is None else {'fencing_token': token}
            events = [event('task.submitted', {'commit': COMMIT}), event('record.added', held, **more),
                      event('record.added', review), event('record.added', owner)]
            payloads = [held, review, owner]
            judged, notes = evaluation._channel(events, TASK, CONTRACT, payloads, list(payloads))
            self.assertEqual([r['source_class'] for r in judged],
                             ['deterministic_tool_local', standing, 'agent_declared'], notes)
            advisory = [n for n in notes if 'advisory' in n]
            self.assertEqual(len(advisory), 1 if token is None else 0, notes)
        contract_hash = 'd' * 64
        both = dict(review, approval_binding={'kind': 'contract', 'hash': contract_hash})
        self.assertEqual(records.check_record(both), [])
        events = [event('task.approved', {'contract_hash': contract_hash}), event('task.submitted', {'commit': COMMIT}),
                  event('record.added', held), event('record.added', both)]
        judged, notes = evaluation._channel(events, TASK, CONTRACT, [held, both], [held, both])
        self.assertEqual([r['source_class'] for r in judged], ['deterministic_tool_local', 'decision_agent'], notes)
        self.assertEqual(len([n for n in notes if 'advisory' in n]), 1, notes)

    def test_a_ci_fetch_key_on_a_record_of_the_ci_class_leaves_it_out(self):
        """The ci_fetch exemption of _channel grants nothing: a record that carries ci_fetch but states the external CI
        class, a gate and a pass is out of form, so it is left out before the check and satisfies no gate."""
        record = dict(gate_record(), ci_fetch=fetched(COMMIT)['ci_fetch'], evidence_type='ci_fetch')
        self.assertTrue(records.check_record(record))
        kept, left_out, hidden = evaluation._kept([record], [])
        self.assertEqual((kept, hidden), ([], []))
        self.assertTrue(any('6.2:ci_fetch' in n for n in left_out), left_out)

    def test_a_contract_the_reader_refuses_gives_a_finding_and_no_gate_facts(self):
        """With contract bytes the reader refuses, a gate record that the good plan keeps is lowered."""
        record, answer = gate_record(), fetched(COMMIT)
        events = [event('task.submitted', {'commit': COMMIT}), event('record.added', record),
                  event('record.added', answer)]
        judged, notes = evaluation._channel(events, TASK, b'\xff', [record, answer], [record, answer])
        self.assertEqual(judged[0]['source_class'], 'agent_declared', notes)
        self.assertTrue(notes[0].startswith('channel: the verification plan cannot be read'), notes)


if __name__ == '__main__':
    unittest.main()
