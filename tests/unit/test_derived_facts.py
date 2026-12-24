"""Unit tests of aieos_bootstrap.derived_facts (task TASK-199; decision D-8521), over events and answers made up for the test.
Each test names its criteria in its own docstring."""

import ast
import copy
import pathlib
import unittest

from aieos_bootstrap import ci_read
from aieos_bootstrap import derived_channel
from aieos_bootstrap import derived_facts
from aieos_bootstrap import records

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'derived_facts.py'
TASK = 'TASK-100'
COMMIT = 'a' * 40
HASH = 'b' * 64
PLAN = [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G1', 'check': 'build'},
        {'gate': 'G3', 'check': 'constitution', 'args': ['AC1']}, {'gate': 'G2', 'check': 'tests'}]
DETECT = 'G0 task detection (the contract commit on main)'
STEPS = [{'number': 1, 'name': DETECT, 'conclusion': 'success'},
         {'number': 3, 'name': 'G1 build', 'conclusion': 'success'},
         {'number': 4, 'name': 'G0 scope (V0)', 'conclusion': 'failure'},
         {'number': 5, 'name': 'lint (pyflakes 4.0.3, pinned by version and hash)', 'conclusion': 'success'},
         {'number': 6, 'name': 'OPS-003 pattern rules', 'conclusion': 'skipped'},
         {'number': 7, 'name': 'another step', 'conclusion': 'success'}]


def answer(steps=None, job='checks', result='read', **run):
    value = {'id': 47, 'head_sha': COMMIT, 'head_branch': 'task/' + TASK, 'event': 'push',
             'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed', 'conclusion': 'success'}
    value.update(run)
    if result == 'refused':
        return ci_read.fetch_value(47, {'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None})
    return ci_read.fetch_value(47, {'result': 'read', 'reason': None, 'run': value, 'jobs': [
        {'id': 91, 'name': job, 'conclusion': 'success', 'steps': copy.deepcopy(STEPS if steps is None else steps)}]})


def fetched(value, subject=TASK, rid=None):
    return {'record_id': rid or ci_read.fetch_record_id(value), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'the core, made up', 'subject': subject,
            'evidence_type': 'ci_fetch', 'ci_fetch': value}


def event(kind, payload, task=TASK, **kw):
    e = {'type': kind, 'task_id': task, 'payload': payload}
    e.update(kw)
    return e


def added(record, **kw):
    return event('record.added', record, **kw)


def base():
    return [event('task.approved', {'contract_hash': HASH}), event('task.submitted', {'commit': COMMIT})]


def build(events, plan=PLAN, task=TASK):
    got = derived_facts.derived_facts(events, task, plan)
    return got['facts'], got['findings']


def entry(gate, step, conclusion='success'):
    return {'task': TASK, 'commit': COMMIT, 'gate': gate, 'run_id': '47', 'job_id': '91', 'step': str(step),
            'conclusion': conclusion}


class Facts(unittest.TestCase):
    def test_the_thirteen_keys_and_the_entries_of_a_read_answer(self):
        """AC2, AC4: the thirteen keys; a read answer gives entries for the whole bindings only, for the steps with the binding's
        result (the failed G0 gives its failed step alone; G3 is incomplete and tests has no steps); the unsupplied lists are
        empty."""
        record = fetched(answer())
        self.assertEqual(records.check_record(record), [])
        facts, findings = build(base() + [added(record)])
        self.assertEqual(tuple(sorted(facts)), tuple(sorted(derived_facts.FACT_KEYS)))
        self.assertEqual(findings, [])
        self.assertEqual(facts['ci_runs'], [entry('G0', 4, 'failure'), entry('G1', 3), entry('build', 3), entry('lint', 5)])
        self.assertEqual(facts['core_records'], [record['record_id']])
        for key in ('leases', 'held_decisions', 'acceptances', 'change_requests', 'baselines', 'derivations',
                    'commit_models', 'bound_exceptions'):
            self.assertEqual(facts[key], [], key)

    def test_the_conditions_of_the_run_and_the_job(self):
        """AC4: another event, path or head branch, or a job of another name, gives no entry; the record stays the core's."""
        for kw in ({'event': 'pull_request'}, {'path': '.github/workflows/x.yml'}, {'head_branch': 'task/TASK-101'},
                   {'head_branch': 'main'}):
            facts, findings = build(base() + [added(fetched(answer(**kw)))])
            self.assertEqual((facts['ci_runs'], len(facts['core_records']), findings), ([], 1, []), kw)
        facts, _ = build(base() + [added(fetched(answer(job='native')))])
        self.assertEqual(facts['ci_runs'], [])

    def test_a_refused_answer_a_wrong_digest_a_bad_record_and_another_subject(self):
        """AC4, AC5: refused gives no entry but is a core record; a wrong digest (64 zeros), a record not well formed and a
        record of another subject or another task's envelope give no entry and no core record."""
        refused = fetched(answer(result='refused'))
        facts, findings = build(base() + [added(refused)])
        self.assertEqual((facts['ci_runs'], facts['core_records'], findings), ([], [refused['record_id']], []))
        wrong = fetched(answer(), rid='ci-fetch-47-' + '0' * 64)
        self.assertEqual(records.check_record(wrong), [])
        facts, findings = build(base() + [added(wrong)])
        self.assertEqual((facts['ci_runs'], facts['core_records'], len(findings)), ([], [], 1))
        bad = fetched(answer())
        bad['fact_kind'] = 'claim'
        facts, findings = build(base() + [added(bad)])
        self.assertEqual((facts['ci_runs'], facts['core_records'], len(findings)), ([], [], 1))
        for ev in (added(fetched(answer(), subject='TASK-101')), added(fetched(answer()), task='TASK-101')):
            facts, findings = build(base() + [ev])
            self.assertEqual((facts['ci_runs'], facts['core_records'], findings), ([], [], []), ev['task_id'])

    def test_two_answers_union_and_disagreement(self):
        """AC4: two answers give the union once, a null conclusion adding nothing; a job whose answers differ in a conclusion,
        a step name or the head commit gives nothing."""
        early = [dict(STEPS[0]), {'number': 3, 'name': 'G1 build', 'conclusion': None}]
        one = fetched(answer(steps=early))
        two = fetched(answer(run_attempt=2))
        facts, _ = build(base() + [added(one), added(two)])
        self.assertEqual(facts['ci_runs'], [entry('G0', 4, 'failure'), entry('G1', 3), entry('build', 3), entry('lint', 5)])
        for change in ([{'number': 3, 'name': 'G1 build', 'conclusion': 'failure'}],
                       [{'number': 3, 'name': 'another', 'conclusion': 'success'}]):
            facts, _ = build(base() + [added(two), added(fetched(answer(steps=change)))])
            self.assertEqual(facts['ci_runs'], [], change)
        facts, _ = build(base() + [added(two), added(fetched(answer(head_sha='c' * 40)))])
        self.assertEqual(facts['ci_runs'], [])

    def test_whole_gate(self):
        """AC4: a failed sibling step gives only the failed step; a missing step, a repeated step name or a skipped step gives
        nothing for the gate; two checks of one gate are judged together."""
        plan = [{'gate': 'G0', 'check': 'scope'}]
        both = [dict(STEPS[0]), {'number': 4, 'name': 'G0 scope (V0)', 'conclusion': 'success'}]
        facts, _ = build(base() + [added(fetched(answer(steps=both)))], plan)
        self.assertEqual(facts['ci_runs'], [entry('G0', 1), entry('G0', 4)])
        facts, _ = build(base() + [added(fetched(answer(steps=STEPS[:3])))], plan)
        self.assertEqual([e for e in facts['ci_runs'] if e['gate'] == 'G0'], [entry('G0', 4, 'failure')])
        for steps in (both[:1], both + [{'number': 9, 'name': DETECT, 'conclusion': 'success'}],
                      [dict(both[0]), {'number': 4, 'name': 'G0 scope (V0)', 'conclusion': 'skipped'}]):
            facts, _ = build(base() + [added(fetched(answer(steps=steps)))], plan)
            self.assertEqual(facts['ci_runs'], [], steps)
        facts, _ = build(base() + [added(fetched(answer(steps=both)))], plan + [{'gate': 'G0', 'check': 'build'}])
        self.assertEqual(facts['ci_runs'], [])
        facts, _ = build(base() + [added(fetched(answer(steps=both)))], plan + [{'gate': 'G0', 'check': 'tests'}])
        self.assertEqual(facts['ci_runs'], [])

    def test_approvals_and_submitted_commits_all_or_none(self):
        """AC3: approvals in order; a later task.approved without a contract_hash gives none; a task.submitted without a
        commit gives no submitted commit; another task's events are not read."""
        events = base() + [event('task.approved', {'contract_hash': 'c' * 64})]
        facts, findings = build(events)
        self.assertEqual([a['contract_hash'] for a in facts['approvals']], [HASH, 'c' * 64])
        self.assertEqual(facts['submitted_commits'], [{'task': TASK, 'commit': COMMIT}])
        facts, findings = build(events + [event('task.approved', {}), event('task.submitted', {'commit': 'x'})])
        self.assertEqual((facts['approvals'], facts['submitted_commits'], len(findings)), ([], [], 2))
        facts, findings = build(base() + [event('task.submitted', {'commit': 'a' * 64})])
        self.assertEqual((facts['submitted_commits'], len(findings)), ([], 1))
        facts, findings = build(base() + [event('task.approved', {}, task='TASK-101')])
        self.assertEqual((len(facts['approvals']), findings), (1, []))

    def test_event_envelopes(self):
        """AC3: the record payload types give envelopes, the fencing token copied exactly when present; other types and an
        event with no record_id give none."""
        events = [added({'record_id': 'r1'}), added({'record_id': 'r2'}, fencing_token={'a': 1}),
                  added({'record_id': 'r3'}, fencing_token=[]), event('decision.acceptance', {'record_id': 'd1'}),
                  event('decision.execution', {'record_id': 'd2'}), event('violation.detected', {'record_id': 'v1'}),
                  event('task.done', {'record_id': 'x'}), added({})]
        facts, findings = build(events)
        self.assertEqual(facts['events'], [{'record_id': 'r1', 'task_id': TASK},
                                           {'record_id': 'r2', 'task_id': TASK, 'fencing_token': {'a': 1}},
                                           {'record_id': 'r3', 'task_id': TASK, 'fencing_token': []},
                                           {'record_id': 'd1', 'task_id': TASK}, {'record_id': 'd2', 'task_id': TASK},
                                           {'record_id': 'v1', 'task_id': TASK}])
        self.assertEqual(len(findings), 1)

    def test_a_null_fencing_token_is_copied_and_lowers_the_record(self):
        """TASK-201 (D-8532 C3 (b)): an envelope with the key fencing_token set to None is copied as it is, and the check
        lowers the record that it otherwise keeps (rule (C): not a mapping)."""
        ci = {'record_id': 'g1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
              'recorder': 'made up', 'subject': TASK, 'gate': 'G1', 'outcome': 'pass', 'commit': COMMIT,
              'intent_versions': {'x': 'v1'}, 'ci_run': {'run_id': '47', 'job_id': '91', 'step': '3'}}
        facts, findings = build(base() + [added(ci, fencing_token=None), added(fetched(answer()))])
        self.assertEqual(findings, [])
        self.assertIn(dict({'record_id': 'g1', 'task_id': TASK}, **dict.fromkeys(['fencing_token'])), facts['events'])
        got = derived_channel.check_records([ci], facts)['results'][0]
        self.assertEqual(got['standing'], 'agent_declared', got['reasons'])
        self.assertTrue(got['reasons'][0].startswith('(C)'), got['reasons'])

    def test_malformed_arguments_never_raise(self):
        """AC6: a malformed argument gives every list empty and one finding."""
        for args in (({}, TASK, PLAN), ([], 'task', PLAN), ([{'type': 1}], TASK, PLAN), ([], TASK, {}),
                     ([], TASK, [{'gate': 'G1'}]), ([], TASK, [{'gate': '1', 'check': 'build'}]),
                     (base(), TASK, [{'gate': 'G1', 'check': 'build', 'extra': 1}]), ([None], TASK, PLAN)):
            got = derived_facts.derived_facts(*args)
            self.assertEqual(len(got['findings']), 1, args)
            self.assertEqual([got['facts'][k] for k in derived_facts.FACT_KEYS], [[]] * 13, args)

    def test_the_check_with_these_facts(self):
        """AC7: derived_channel keeps a CI gate record whose step a fetch record confirms and lowers it without one."""
        ci = {'record_id': 'g1', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
              'recorder': 'made up', 'subject': TASK, 'gate': 'G1', 'outcome': 'pass', 'commit': COMMIT,
              'intent_versions': {'x': 'v1'}, 'ci_run': {'run_id': '47', 'job_id': '91', 'step': '3'}}
        self.assertEqual(records.check_record(ci), [])
        for events, standing in ((base() + [added(ci), added(fetched(answer()))], 'deterministic_tool_external_ci'),
                                 (base() + [added(ci)], 'agent_declared')):
            facts, _ = build(events)
            result = derived_channel.check_records([ci], facts)
            self.assertEqual(result['findings'], [])
            self.assertEqual(result['results'][0]['standing'], standing, result['results'][0]['reasons'])

    def test_the_check_lowers_a_pass_of_a_failed_gate(self):
        """AC7: a G0 pass record that names the succeeded detection step is kept when both G0 steps succeeded and lowered, for
        rule (E), when its sibling step failed."""
        ci = {'record_id': 'g0', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
              'recorder': 'made up', 'subject': TASK, 'gate': 'G0', 'outcome': 'pass', 'commit': COMMIT,
              'intent_versions': {'x': 'v1'}, 'ci_run': {'run_id': '47', 'job_id': '91', 'step': '1'}}
        for conclusion, standing in (('success', 'deterministic_tool_external_ci'), ('failure', 'agent_declared')):
            steps = [dict(STEPS[0]), {'number': 4, 'name': 'G0 scope (V0)', 'conclusion': conclusion}]
            facts, _ = build(base() + [added(ci), added(fetched(answer(steps=steps)))])
            got = derived_channel.check_records([ci], facts)['results'][0]
            self.assertEqual(got['standing'], standing, got['reasons'])
            if standing == 'agent_declared':
                self.assertTrue(got['reasons'][0].startswith('(E)'), got['reasons'])

    def test_imports_and_no_reader_call(self):
        """AC8: the module imports re and ci_read, gate_records and records only, and names no read_run, _get, _connection,
        http or client attribute (a call through getattr or an alias would not be seen)."""
        tree = ast.parse(SRC.read_text(encoding='utf-8'))
        imports = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        froms = {(n.module, a.name) for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names}
        self.assertEqual(imports, {'re'})
        self.assertEqual(froms, {('aieos_bootstrap', 'ci_read'), ('aieos_bootstrap', 'gate_records'),
                                 ('aieos_bootstrap', 'records')})
        used = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        self.assertFalse(used & {'read_run', '_get', '_connection', 'http', 'client'})


def held(rid='H1', did='D-1', subject=TASK):
    sha = 'c' * 64
    return {'record_id': 'held-decision-%s-%s' % (did, sha), 'fact_kind': 'observation',
            'source_class': 'deterministic_tool_local', 'recorder': 'the core, made up', 'subject': subject,
            'evidence_type': 'held_decision',
            'held_decision': {'decision_id': did, 'file_sha256': sha, 'model': 'm', 'session': 's', 'line': 1}}


class HeldDecisions(unittest.TestCase):
    """TASK-203: the held_decisions of a task, from its record.added events without a token."""

    def test_taken_for_the_task(self):
        record = held()
        self.assertEqual(records.check_record(record), [])
        facts, findings = build(base() + [added(record), added(held(did='D-2'))])
        self.assertEqual((facts['held_decisions'], findings),
                         ([{'task': TASK, 'decision_id': 'D-1'}, {'task': TASK, 'decision_id': 'D-2'}], []))
        self.assertEqual(facts['core_records'], [])
        self.assertEqual(derived_channel.check_records([], facts), {'results': [], 'findings': []})

    def test_a_token_ignores_the_record_and_still_counts_for_duplicates(self):
        token = {'epoch': 'e1', 'counter': 1}
        facts, findings = build(base() + [added(held(), fencing_token=token)])
        self.assertEqual(facts['held_decisions'], [])
        self.assertTrue(any('fencing token' in f for f in findings), findings)
        facts, findings = build(base() + [added(held()), added(held(), fencing_token=token)])
        self.assertEqual(facts['held_decisions'], [])
        self.assertTrue(any('more than once' in f for f in findings), findings)

    def test_a_repeat_anywhere_in_the_log_resolves_nothing(self):
        other = added(held(subject='TASK-101'), task='TASK-101')
        for events in ([added(held()), added(held())], [added(held()), other],
                       [added(held()), added(dict(held(), record_id='x'))]):
            facts, findings = build(base() + events)
            self.assertEqual(facts['held_decisions'], [], events)
            self.assertTrue(any('more than once' in f for f in findings), findings)

    def test_not_well_formed_other_subject_other_task_or_other_type(self):
        for event_ in (added(dict(held(), outcome='pass')), added(held(subject='TASK-101'))):
            facts, findings = build(base() + [event_])
            self.assertEqual(facts['held_decisions'], [], event_)
            self.assertTrue(any('not a well formed record of the task' in f for f in findings), findings)
        for event_ in (added(held(), task='TASK-101'), event('violation.detected', held())):
            facts, findings = build(base() + [event_])
            self.assertEqual(facts['held_decisions'], [], event_)


class TASK342TheTypeSteps(unittest.TestCase):
    """TASK-342 AC3: the facts of the type steps, and one property_test step from a ci_fetch record through to two records."""

    def run_of(self, conclusion):
        steps = STEPS + [{'number': 8, 'name': 'property_test', 'conclusion': conclusion}]
        return fetched(answer(steps=steps))

    def claim(self, rid, dimension):
        return {'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
                'recorder': 'external CI', 'subject': TASK, 'commit': COMMIT, 'intent_versions': {'SPEC-001': 'v2'},
                'evidence_type': 'property_test', 'dimension': dimension, 'outcome': 'pass',
                'ci_run': {'run_id': '47', 'job_id': '91', 'step': '8'}}

    def checked(self, conclusion):
        claims = [self.claim('R1', 'INV-005'), self.claim('R2', 'INV-006')]
        facts, findings = build(base() + [added(self.run_of(conclusion))] + [added(c) for c in claims])
        self.assertEqual(findings, [])
        out = derived_channel.check_records(claims, facts)
        self.assertEqual(out['findings'], [])
        return facts, [r['standing'] for r in out['results']]

    def test_two_records_of_one_step_keep_their_class(self):
        facts, standings = self.checked('success')
        self.assertEqual([e for e in facts['ci_runs'] if e['gate'] == 'property_test'], [entry('property_test', 8)])
        self.assertEqual(standings, ['deterministic_tool_external_ci'] * 2)

    def test_two_pass_records_of_a_failed_step_are_lowered(self):
        facts, standings = self.checked('failure')
        self.assertEqual([e for e in facts['ci_runs'] if e['gate'] == 'property_test'],
                         [entry('property_test', 8, 'failure')])
        self.assertEqual(standings, ['agent_declared'] * 2)

    def test_each_type_step_gives_the_entry_of_its_type(self):
        for number, (kind, name) in enumerate(derived_facts.gate_records._TYPE_STEPS.items(), 8):
            steps = STEPS + [{'number': number, 'name': name, 'conclusion': 'success'}]
            facts, _ = build(base() + [added(fetched(answer(steps=steps)))])
            self.assertIn(entry(kind, number), facts['ci_runs'], kind)


if __name__ == '__main__':
    unittest.main()
