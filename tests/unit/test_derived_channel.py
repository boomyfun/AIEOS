"""Unit tests of aieos_bootstrap.derived_channel (TASK-193; the first task of DEF-0051): the derived-channel check. No test runs
Git, reads or writes a file other than the module's own source, or makes a temporary folder. The one exception is the AC11 test
Purity.test_no_module_calls_it: it reads, read-only, the .py sources of src/aieos_bootstrap, because AC11 asks for exactly that
check (no other module names this one)."""
import ast
import copy
import pathlib
import random
import sys
import unittest

from aieos_bootstrap import derived_channel
from aieos_bootstrap import gate_records

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'derived_channel.py'
C = derived_channel
H1 = 'a' * 64
H2 = 'b' * 64
TOKEN = {'epoch': 'e1', 'counter': 3}
HELD = [{'task': 'TASK-1', 'decision_id': 'D-1'}]


def rec(rid='R1', cls='human_authority', **kw):
    base = {'record_id': rid, 'source_class': cls, 'subject': 'TASK-1', 'recorder': 'anyone', 'session': 's'}
    base.update(kw)
    return base


def env(rid='R1', task='TASK-1', **kw):
    d = {'record_id': rid, 'task_id': task}
    d.update(kw)
    return d


def one(record, fact):
    out = C.check_records([record], fact)
    if out['findings']:
        raise AssertionError(out)
    return out['results'][0]


class Shape(unittest.TestCase):
    def test_keys_and_order(self):
        out = C.check_records([rec('A', 'agent_declared'), rec('B', 'agent_declared')], {})
        self.assertEqual(set(out), {'results', 'findings'})
        self.assertEqual([r['record_id'] for r in out['results']], ['A', 'B'])
        self.assertEqual(set(out['results'][0]), {'record_id', 'stated_class', 'standing', 'reasons'})

    def test_empty_records(self):
        self.assertEqual(C.check_records([], {}), {'results': [], 'findings': []})

    def test_malformed_records_refused_whole(self):
        for bad in (None, {}, [1], [{'source_class': 'x'}], [{'record_id': ''}]):
            out = C.check_records(bad, {})
            self.assertEqual(out['results'], [])
            self.assertEqual([f['reason'] for f in out['findings']], ['records'])

    def test_malformed_facts_refused_whole(self):
        for bad in (None, [], {'unknown': []}, {'approvals': 1}, {'approvals': [{'task': 'T'}]}, {'held_decisions': [1]},
                    {'acceptances': [1]}, {'baselines': ['x']}, {'events': [{'record_id': 'R'}]},
                    {'leases': [{'task': 'T', 'fencing_token': []}]}):
            out = C.check_records([rec()], bad)
            self.assertEqual(out['results'], [])
            self.assertEqual([f['reason'] for f in out['findings']], ['facts'])

    def test_never_raises_and_changes_no_argument(self):
        class Boom(dict):
            def get(self, *a):
                raise RuntimeError('x')
        out = C.check_records([rec()], Boom())
        self.assertEqual([f['reason'] for f in out['findings']], ['records'])
        records = [rec('A', 'human_authority', approval_binding={'kind': 'contract', 'hash': H1})]
        fact = {'approvals': [{'task': 'TASK-1', 'contract_hash': H1}], 'events': [env('A')]}
        before = copy.deepcopy((records, fact))
        C.check_records(records, fact)
        self.assertEqual((records, fact), before)

    def test_no_state_is_kept_between_calls(self):
        records = [rec('A', 'human_authority', approval_binding={'kind': 'baseline', 'hash': H1})]
        fact = {'baselines': [H1], 'events': [env('A')]}
        first = C.check_records(records, fact)
        C.check_records([rec('A', 'human_authority'), rec('A', 'human_authority')], {'baselines': [H2]})
        C.check_records(None, None)
        self.assertEqual(C.check_records(records, fact), first)
        self.assertEqual(first['results'][0]['standing'], 'human_authority')


class RuleA(unittest.TestCase):
    def authority(self, **kw):
        return rec('R1', 'human_authority', approval_binding={'kind': 'contract', 'hash': H1}, **kw)

    def base(self):
        return {'approvals': [{'task': 'TASK-1', 'contract_hash': H1}], 'events': [env()]}

    def test_contract_binding_resolves_by_the_last_approval(self):
        r = one(self.authority(), self.base())
        self.assertEqual((r['standing'], r['reasons']), ('human_authority', []))

    def test_an_earlier_approval_with_another_hash_does_not_resolve(self):
        fact = self.base()
        fact['approvals'] = [{'task': 'TASK-1', 'contract_hash': H1}, {'task': 'TASK-1', 'contract_hash': H2}]
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')

    def test_approval_of_another_task_does_not_resolve(self):
        fact = self.base()
        fact['approvals'] = [{'task': 'TASK-2', 'contract_hash': H1}]
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')

    def test_other_kinds_resolve_by_their_list(self):
        for kind, key in (('change_request', 'change_requests'), ('baseline', 'baselines')):
            record = rec('R1', 'decision_agent', approval_binding={'kind': kind, 'hash': H1})
            fact = {'events': [env()], key: [H1]}
            self.assertEqual(one(record, fact)['standing'], 'decision_agent', kind)
            self.assertEqual(one(record, {'events': [env()], key: [H2]})['standing'], 'agent_declared', kind)
            self.assertEqual(one(record, {'events': [env()]})['standing'], 'agent_declared', kind)

    def test_decision_ref_resolves_by_the_decisions_held(self):
        record = rec('R1', 'same_lineage_review', decision_ref='D-1')
        self.assertEqual(one(record, {'events': [env()], 'held_decisions': HELD})['standing'], 'same_lineage_review')
        self.assertEqual(one(record, {'events': [env()], 'held_decisions': [{'task': 'TASK-1', 'decision_id': 'D-2'}]})
                         ['standing'], 'agent_declared')

    def test_a_review_without_a_decision_ref_is_lowered_whatever_its_binding(self):
        """TASK-210 (DEF-0174): a same_lineage_review record rests on the decision it names; a resolving binding alone
        does not keep it, and a held decision does not excuse a binding that does not resolve."""
        binding = {'kind': 'contract', 'hash': H1}
        fact = {'approvals': [{'task': 'TASK-1', 'contract_hash': H1}], 'events': [env()], 'held_decisions': HELD}
        got = one(rec('R1', 'same_lineage_review', approval_binding=binding), fact)
        self.assertEqual(got['standing'], 'agent_declared')
        self.assertEqual(got['reasons'], ['(A) a review rests on the decision it names: it has no decision_ref'])
        got = one(rec('R1', 'same_lineage_review', approval_binding=binding, decision_ref='D-1'), fact)
        self.assertEqual((got['standing'], got['reasons']), ('same_lineage_review', []))
        got = one(rec('R1', 'same_lineage_review', approval_binding={'kind': 'contract', 'hash': H2}, decision_ref='D-1'), fact)
        self.assertEqual(got['standing'], 'agent_declared')
        self.assertEqual(got['reasons'], ['(A) no last approval of the subject task holds this contract_hash'])

    def test_a_held_decision_resolves_only_its_task_and_never_human_authority(self):
        """TASK-203: a held decision of another task, and a record of class human_authority, do not resolve; the
        facts refuse a held_decisions item that is a text."""
        other = [{'task': 'TASK-2', 'decision_id': 'D-1'}]
        for cls in ('decision_agent', 'same_lineage_review'):
            record = rec('R1', cls, decision_ref='D-1')
            self.assertEqual(one(record, {'events': [env()], 'held_decisions': HELD})['standing'], cls)
            self.assertEqual(one(record, {'events': [env()], 'held_decisions': other})['standing'], 'agent_declared')
        for record in (rec('R1', 'human_authority', decision_ref='D-1'),
                       rec('R1', 'human_authority', approval_binding={'kind': 'baseline', 'hash': H1}, decision_ref='D-1')):
            got = one(record, {'events': [env()], 'baselines': [H1], 'held_decisions': HELD})
            self.assertEqual(got['standing'], 'agent_declared')
            self.assertEqual(got['reasons'], ['(A) a held decision resolves only a decision_agent or same_lineage_review '
                                              'record'])
        out = C.check_records([rec('R1', 'decision_agent', decision_ref='D-1')], {'held_decisions': ['D-1']})
        self.assertEqual([f['reason'] for f in out['findings']], ['facts'])

    def test_both_binding_and_ref_must_resolve(self):
        record = rec('R1', 'decision_agent', approval_binding={'kind': 'acceptance', 'hash': H1}, decision_ref='D-1',
                     held_acceptance={'task_content_hash': H1})
        fact = {'events': [env()], 'acceptances': ['R1'], 'held_decisions': HELD}
        self.assertEqual(one(record, fact)['standing'], 'decision_agent')
        fact['held_decisions'] = []
        self.assertEqual(one(record, fact)['standing'], 'agent_declared')

    def test_an_acceptance_binding_resolves_only_for_its_own_held_acceptance_record(self):
        """TASK-241 (specification 2 revision 24, point 11): the record's own id among acceptances, the key on the record
        and the class decision_agent; the hash among the facts is not support."""
        record = rec('R1', 'decision_agent', approval_binding={'kind': 'acceptance', 'hash': H1},
                     held_acceptance={'task_content_hash': H1})
        self.assertEqual(one(record, {'events': [env()], 'acceptances': ['R1']})['standing'], 'decision_agent')
        without_key = {k: v for k, v in record.items() if k != 'held_acceptance'}
        for bad, facts in ((record, {'events': [env()]}),
                           (record, {'events': [env()], 'acceptances': ['R2']}),
                           (record, {'events': [env()], 'acceptances': [H1]}),
                           (without_key, {'events': [env()], 'acceptances': ['R1']}),
                           (dict(record, source_class='human_authority'), {'events': [env()], 'acceptances': ['R1']})):
            got = one(bad, facts)
            self.assertEqual(got['standing'], 'agent_declared', (bad, facts))
            self.assertEqual(got['reasons'], ['(A) no recorded acceptance: only a held_acceptance record of the log '
                                              'resolves, for itself'], (bad, facts))
        review = dict(record, source_class='same_lineage_review', decision_ref='D-1')
        got = one(review, {'events': [env()], 'acceptances': ['R1'], 'held_decisions': HELD})
        self.assertEqual(got['standing'], 'agent_declared')

    def test_nothing_to_resolve_lowers(self):
        self.assertEqual(one(rec('R1', 'human_authority'), {'events': [env()]})['standing'], 'agent_declared')

    def test_a_malformed_binding_lowers(self):
        for bad in ('x', {'kind': 'other', 'hash': H1}, {'kind': 'contract'}):
            record = rec('R1', 'human_authority', approval_binding=bad)
            self.assertEqual(one(record, self.base())['standing'], 'agent_declared')

    def test_a_binding_kind_that_is_not_a_text_lowers_that_record_only(self):
        fact = {'approvals': [{'task': 'TASK-1', 'contract_hash': H1}], 'events': [env('R1'), env('R2')]}
        for kind in (['contract'], {'contract': 1}, 5, None):
            bad = rec('R1', 'human_authority', approval_binding={'kind': kind, 'hash': H1})
            good = rec('R2', 'human_authority', approval_binding={'kind': 'contract', 'hash': H1})
            out = C.check_records([bad, good], fact)
            self.assertEqual(out['findings'], [])
            self.assertEqual([r['standing'] for r in out['results']], ['agent_declared', 'human_authority'])
            self.assertTrue(out['results'][0]['reasons'][0].startswith('(A)'))

    def test_a_present_key_with_no_value_is_judged_not_ignored(self):
        fact = {'baselines': [H1], 'held_decisions': HELD, 'events': [env()]}
        binding = {'kind': 'baseline', 'hash': H1}
        both = rec('R1', 'decision_agent', approval_binding=binding, decision_ref='D-1')
        self.assertEqual(one(both, fact)['standing'], 'decision_agent')
        for key, value in (('approval_binding', None), ('decision_ref', None), ('decision_ref', ['D-1']), ('decision_ref', '')):
            record = dict(both)
            record[key] = value
            r = one(record, fact)
            self.assertEqual(r['standing'], 'agent_declared', (key, value))
            self.assertTrue(r['reasons'][0].startswith('(A)'), (key, value))

    def test_a_decision_ref_with_no_decisions_among_the_facts_lowers(self):
        record = rec('R1', 'decision_agent', decision_ref='D-1')
        self.assertEqual(one(record, {'events': [env()]})['standing'], 'agent_declared')

    def test_the_writers_strings_are_never_support(self):
        record = rec('R1', 'human_authority', recorder='the owner', session='s', text='the owner said yes', models={'reviewer': 'x'})
        self.assertEqual(one(record, {'events': [env()]})['standing'], 'agent_declared')


class RuleB(unittest.TestCase):
    def test_commit_must_be_a_submitted_commit_of_the_subject(self):
        record = rec('R1', 'human_authority', approval_binding={'kind': 'baseline', 'hash': H1}, commit='c' * 40)
        fact = {'baselines': [H1], 'events': [env()]}
        self.assertEqual(one(record, fact)['standing'], 'agent_declared')
        fact['submitted_commits'] = [{'task': 'TASK-2', 'commit': 'c' * 40}]
        self.assertEqual(one(record, fact)['standing'], 'agent_declared')
        fact['submitted_commits'] = [{'task': 'TASK-1', 'commit': 'c' * 40}]
        self.assertEqual(one(record, fact)['standing'], 'human_authority')


class RuleC(unittest.TestCase):
    def authority(self):
        return rec('R1', 'decision_agent', approval_binding={'kind': 'baseline', 'hash': H1})

    def test_token_matching_a_lease_gives_agent_declared(self):
        fact = {'baselines': [H1], 'events': [env(fencing_token=TOKEN)], 'leases': [{'task': 'TASK-1', 'fencing_token': TOKEN}]}
        r = one(self.authority(), fact)
        self.assertEqual(r['standing'], 'agent_declared')
        self.assertTrue(r['reasons'][0].startswith('(C)'))

    def test_a_bound_exception_exempts_only_from_this_lowering(self):
        fact = {'baselines': [H1], 'events': [env(fencing_token=TOKEN)], 'leases': [{'task': 'TASK-1', 'fencing_token': TOKEN}],
                'bound_exceptions': ['R1']}
        self.assertEqual(one(self.authority(), fact)['standing'], 'decision_agent')
        fact['baselines'] = []
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')

    def test_a_token_matching_no_lease_lowers(self):
        fact = {'baselines': [H1], 'events': [env(fencing_token=TOKEN)], 'leases': [{'task': 'TASK-1', 'fencing_token': {'epoch': 'e1', 'counter': 4}}]}
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')
        fact['leases'] = [{'task': 'TASK-2', 'fencing_token': TOKEN}]
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')

    def test_no_token_is_not_attributed_and_the_other_rules_judge(self):
        self.assertEqual(one(self.authority(), {'baselines': [H1], 'events': [env()]})['standing'], 'decision_agent')

    def test_a_present_fencing_token_that_is_not_a_mapping_lowers(self):
        for value in (None, [], 'x', 5, [1, 2]):
            fact = {'baselines': [H1], 'events': [env(fencing_token=value)]}
            r = one(self.authority(), fact)
            self.assertEqual(r['standing'], 'agent_declared', value)
            self.assertTrue(r['reasons'][0].startswith('(C)'), value)

    def test_an_envelope_that_is_absent_lowers(self):
        self.assertEqual(one(self.authority(), {'baselines': [H1]})['standing'], 'agent_declared')

    def test_two_envelopes_that_disagree_lower(self):
        fact = {'baselines': [H1], 'events': [env(), env(task='TASK-2')]}
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')


class RuleD(unittest.TestCase):
    def record(self):
        return rec('R1', 'same_lineage_review', decision_ref='D-1', commit='c' * 40, models={'reviewer': 'r', 'implementer': 'm1'})

    def fact(self, models):
        return {'held_decisions': HELD, 'events': [env()], 'submitted_commits': [{'task': 'TASK-1', 'commit': 'c' * 40}],
                'commit_models': models}

    def test_the_comparison_is_made_only_where_a_fact_names_the_model(self):
        self.assertEqual(one(self.record(), self.fact([]))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(), self.fact([{'commit': 'd' * 40, 'model': 'm1'}]))['standing'], 'agent_declared')

    def test_equal_models_keep_and_different_models_lower(self):
        self.assertEqual(one(self.record(), self.fact([{'commit': 'c' * 40, 'model': 'm1'}]))['standing'], 'same_lineage_review')
        self.assertEqual(one(self.record(), self.fact([{'commit': 'c' * 40, 'model': 'm2'}]))['standing'], 'agent_declared')

    def test_a_present_models_with_no_value_lowers(self):
        for models in (None, 'm1', ['m1'], {'implementer': None}, {'implementer': ['m1']}, {}):
            record = rec('R1', 'same_lineage_review', decision_ref='D-1', commit='c' * 40, models=models)
            r = one(record, self.fact([{'commit': 'c' * 40, 'model': 'm1'}]))
            self.assertEqual(r['standing'], 'agent_declared', models)
            self.assertTrue(any(x.startswith('(D)') for x in r['reasons']), models)

    def test_two_models_for_one_commit_lower(self):
        facts_ = self.fact([{'commit': 'c' * 40, 'model': 'm1'}, {'commit': 'c' * 40, 'model': 'm2'}])
        self.assertEqual(one(self.record(), facts_)['standing'], 'agent_declared')


class RuleE(unittest.TestCase):
    def record(self, **kw):
        base = {'ci_run': {'run_id': '9', 'job_id': '8', 'step': '7'}, 'commit': 'c' * 40, 'gate': 'G1', 'outcome': 'pass'}
        base.update(kw)
        return rec('R1', 'deterministic_tool_external_ci', **base)

    def entry(self, **kw):
        base = {'task': 'TASK-1', 'commit': 'c' * 40, 'gate': 'G1', 'run_id': '9', 'job_id': '8', 'step': '7', 'conclusion': 'success'}
        base.update(kw)
        return base

    def fact(self, *entries):
        return {'ci_runs': list(entries), 'events': [env()], 'submitted_commits': [{'task': 'TASK-1', 'commit': 'c' * 40}]}

    def test_all_conditions_keep(self):
        r = one(self.record(), self.fact(self.entry()))
        self.assertEqual((r['standing'], r['reasons']), ('deterministic_tool_external_ci', []))
        r = one(self.record(outcome='fail'), self.fact(self.entry(conclusion='failure')))
        self.assertEqual(r['standing'], 'deterministic_tool_external_ci')

    def test_no_ci_run_lowers(self):
        record = self.record()
        del record['ci_run']
        self.assertEqual(one(record, self.fact(self.entry()))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(ci_run={'run_id': '9'}), self.fact(self.entry()))['standing'], 'agent_declared')

    def test_no_entry_lowers(self):
        self.assertEqual(one(self.record(), self.fact())['standing'], 'agent_declared')
        self.assertEqual(one(self.record(), self.fact(self.entry(step='6')))['standing'], 'agent_declared')

    def test_an_entry_not_bound_to_the_record_lowers(self):
        for kw in ({'task': 'TASK-2'}, {'commit': 'd' * 40}, {'gate': 'G2'}):
            self.assertEqual(one(self.record(), self.fact(self.entry(**kw)))['standing'], 'agent_declared', kw)

    def test_skipped_cancelled_or_disagreeing_conclusions_lower(self):
        for conclusion in ('skipped', 'cancelled', 'neutral', 'failure'):
            self.assertEqual(one(self.record(), self.fact(self.entry(conclusion=conclusion)))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(outcome='blocking'), self.fact(self.entry()))['standing'], 'agent_declared')

    def test_a_ci_record_that_would_keep_is_lowered_by_rule_c_through_a_matching_lease_token(self):
        fact = self.fact(self.entry())
        self.assertEqual(one(self.record(), fact)['standing'], 'deterministic_tool_external_ci')
        fact['events'] = [env(fencing_token=TOKEN)]
        fact['leases'] = [{'task': 'TASK-1', 'fencing_token': TOKEN}]
        r = one(self.record(), fact)
        self.assertEqual(r['standing'], 'agent_declared')
        self.assertTrue(any(x.startswith('(C)') for x in r['reasons']))
        fact['bound_exceptions'] = ['R1']
        self.assertEqual(one(self.record(), fact)['standing'], 'deterministic_tool_external_ci')

    def test_the_outcome_lookup_maps_pass_and_fail_and_nothing_else(self):
        for outcome, conclusion, kept in (('pass', 'success', True), ('fail', 'failure', True), ('pass', 'failure', False),
                                          ('fail', 'success', False), ('blocking', 'success', False), ('', 'success', False),
                                          (None, 'success', False), (5, 'success', False)):
            r = one(self.record(outcome=outcome), self.fact(self.entry(conclusion=conclusion)))
            self.assertEqual(r['standing'], 'deterministic_tool_external_ci' if kept else 'agent_declared', (outcome, conclusion))
        record = self.record()
        del record['outcome']
        self.assertEqual(one(record, self.fact(self.entry()))['standing'], 'agent_declared')
        for outcome in (['pass'], {'a': 1}, [], {}):
            out = C.check_records([self.record(outcome=outcome), rec('R2', 'agent_declared')], self.fact(self.entry()))
            self.assertEqual(out['findings'], [], outcome)
            self.assertEqual([r['standing'] for r in out['results']], ['agent_declared', 'agent_declared'], outcome)
            self.assertTrue(out['results'][0]['reasons'][0].startswith('(E)'), outcome)

    def test_two_disagreeing_entries_lower_and_two_equal_ones_keep(self):
        self.assertEqual(one(self.record(), self.fact(self.entry(), self.entry(conclusion='failure')))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(), self.fact(self.entry(), self.entry()))['standing'], 'deterministic_tool_external_ci')

    def typed(self, kind, **kw):
        record = self.record(evidence_type=kind, **kw)
        del record['gate']
        return record

    def standing(self, record, *entries):
        return one(record, self.fact(*entries))['standing']

    def test_a_build_or_lint_record_without_a_gate_binds_to_the_entry_of_its_type(self):
        for kind in ('build', 'lint'):
            self.assertEqual(self.standing(self.typed(kind), self.entry(gate=kind)), 'deterministic_tool_external_ci', kind)
        self.assertEqual(self.standing(self.typed('build'), self.entry(gate='G1')), 'agent_declared')
        self.assertEqual(self.standing(self.typed('lint'), self.entry(gate='build')), 'agent_declared')
        self.assertEqual(self.standing(self.record(), self.entry(gate='build')), 'agent_declared')

    def test_each_of_the_seven_types_binds_to_the_entry_of_its_type(self):
        types = ('build', 'lint') + tuple(gate_records._TYPE_STEPS)
        self.assertEqual(C._TYPES, types)
        for kind in types:
            self.assertEqual(self.standing(self.typed(kind), self.entry(gate=kind)), 'deterministic_tool_external_ci', kind)
            self.assertEqual(self.standing(self.typed(kind), self.entry(gate='G2')), 'agent_declared', kind)
            self.assertEqual(self.standing(self.typed(kind), self.entry(gate=kind, conclusion='failure')), 'agent_declared', kind)

    def test_only_a_gate_of_the_form_or_a_type_of_the_seven_binds(self):
        for kind in ('tests', 'Build', ['build'], None, 5):
            self.assertEqual(self.standing(self.typed(kind), self.entry(gate='build')), 'agent_declared', kind)
        for gate in ('build', 'lint', 'g1', 'G', 'G1x', None, ['G1'], 5):
            record = self.record(gate=gate)
            self.assertEqual(self.standing(record, self.entry(gate='build')), 'agent_declared', gate)
            if isinstance(gate, str):
                self.assertEqual(self.standing(record, self.entry(gate=gate)), 'agent_declared', gate)

    def test_a_typed_record_of_a_skipped_or_cancelled_step_is_lowered(self):
        for conclusion in ('skipped', 'cancelled'):
            entry = self.entry(gate='lint', conclusion=conclusion)
            self.assertEqual(self.standing(self.typed('lint'), entry), 'agent_declared', conclusion)

    def test_the_reasons_of_a_lowered_binding_are_rule_e_reasons(self):
        r = one(self.typed('tests'), self.fact(self.entry(gate='build')))
        self.assertEqual(r['reasons'], ['(E) the record has neither a gate G and digits nor, without a gate key, an '
                                        'evidence_type that is one of build, lint, unit_test, integration_test, property_test, '
                                        'deterministic_rule, static_security_analysis'])
        r = one(self.typed('build'), self.fact(self.entry(gate='G1')))
        self.assertEqual(r['reasons'], ['(E) the step is not bound to the record\'s task, commit and gate or type'])

    def test_a_typed_record_with_a_disagreeing_outcome_or_commit_is_lowered(self):
        self.assertEqual(self.standing(self.typed('build'), self.entry(gate='build', conclusion='failure')), 'agent_declared')
        self.assertEqual(self.standing(self.typed('build'), self.entry(gate='build', commit='d' * 40)), 'agent_declared')
        self.assertEqual(self.standing(self.typed('build'), self.entry(gate='build', task='TASK-2')), 'agent_declared')

    def test_one_step_serves_a_gate_and_a_type_when_the_conclusions_agree(self):
        entries = (self.entry(), self.entry(gate='build'))
        self.assertEqual(self.standing(self.record(), *entries), 'deterministic_tool_external_ci')
        self.assertEqual(self.standing(self.typed('build'), *entries), 'deterministic_tool_external_ci')
        differing = (self.entry(), self.entry(gate='build', conclusion='failure'))
        self.assertEqual(self.standing(self.record(), *differing), 'agent_declared')
        self.assertEqual(self.standing(self.typed('build'), *differing), 'agent_declared')

    def test_another_binding_of_the_step_that_differs_in_task_or_commit_lowers(self):
        for kw in ({'task': 'TASK-2'}, {'commit': 'd' * 40}):
            entries = (self.entry(), self.entry(gate='build', **kw))
            self.assertEqual(self.standing(self.record(), *entries), 'agent_declared', kw)
            self.assertEqual(self.standing(self.typed('build'), *entries), 'agent_declared', kw)

    def test_a_record_with_a_gate_and_a_type_is_lowered(self):
        both = ['(E) the record has both the key gate and the key evidence_type: it is bound by neither']
        entries = (self.entry(),) + tuple(self.entry(gate=kind) for kind in C._TYPES)
        for gate in ('G1', 'build', None):
            for kind in C._TYPES + ('tests', None):
                r = one(self.record(gate=gate, evidence_type=kind), self.fact(*entries))
                self.assertEqual((r['standing'], r['reasons']), ('agent_declared', both), (gate, kind))
        record = self.record(evidence_type='build')
        del record['ci_run']
        self.assertEqual(one(record, self.fact(*entries))['reasons'],
                         ['(E) the record carries no ci_run {run_id, job_id, step}'])

    def test_two_entries_of_one_binding_that_differ_in_task_or_commit_lower(self):
        for kw in ({'task': 'TASK-2'}, {'commit': 'd' * 40}):
            for entries in ((self.entry(), self.entry(**kw)), (self.entry(**kw), self.entry())):
                self.assertEqual(self.standing(self.record(), *entries), 'agent_declared', kw)


class RuleF(unittest.TestCase):
    def test_a_derivation_needs_a_pinned_check(self):
        record = rec('R1', 'deterministic_tool_local', derived_from='c' * 40)
        self.assertEqual(one(record, {'events': [env()], 'core_records': ['R1']})['standing'], 'agent_declared')
        fact = {'events': [env()], 'core_records': ['R1'], 'derivations': [{'record_id': 'R1', 'commit_or_event': 'c' * 40}]}
        self.assertEqual(one(record, fact)['standing'], 'deterministic_tool_local')
        fact['derivations'] = [{'record_id': 'R1', 'commit_or_event': 'd' * 40}]
        self.assertEqual(one(record, fact)['standing'], 'agent_declared')

    def test_a_record_without_derived_from_is_not_lowered_by_it(self):
        self.assertEqual(one(rec('R1', 'deterministic_tool_local'), {'events': [env()], 'core_records': ['R1']})['standing'],
                         'deterministic_tool_local')


class Classes(unittest.TestCase):
    def test_agent_declared_stays(self):
        r = one(rec('R1', 'agent_declared'), {})
        self.assertEqual((r['stated_class'], r['standing'], r['reasons']), ('agent_declared', 'agent_declared', []))

    def test_local_class_needs_a_core_record_or_a_derivation(self):
        record = rec('R1', 'deterministic_tool_local')
        self.assertEqual(one(record, {'events': [env()]})['standing'], 'agent_declared')
        self.assertEqual(one(record, {'events': [env()], 'core_records': ['R1']})['standing'], 'deterministic_tool_local')
        fact = {'events': [env()], 'derivations': [{'record_id': 'R1', 'commit_or_event': 'x'}]}
        self.assertEqual(one(record, fact)['standing'], 'deterministic_tool_local')

    def test_classes_without_a_rule_are_lowered(self):
        for cls in ('cross_vendor_review', 'delegate_ai', 'something_else'):
            record = rec('R1', cls, approval_binding={'kind': 'baseline', 'hash': H1}, decision_ref='D-1')
            fact = {'events': [env()], 'baselines': [H1], 'held_decisions': HELD}
            self.assertEqual(one(record, fact)['standing'], 'agent_declared', cls)

    def test_a_missing_or_malformed_class_is_lowered_with_no_class(self):
        for bad in ({}, {'source_class': ''}, {'source_class': 5}):
            record = {'record_id': 'R1'}
            record.update(bad)
            r = one(record, {})
            self.assertEqual((r['stated_class'], r['standing']), (None, 'agent_declared'))

    def test_a_repeated_record_id_lowers_every_record_with_it(self):
        out = C.check_records([rec('R1', 'deterministic_tool_local'), rec('R1', 'deterministic_tool_local'),
                               rec('R2', 'deterministic_tool_local')],
                              {'core_records': ['R1', 'R2'], 'events': [env('R1'), env('R2')]})
        self.assertEqual([r['standing'] for r in out['results']],
                         ['agent_declared', 'agent_declared', 'deterministic_tool_local'])


KEEPING = ('human_authority', 'decision_agent', 'same_lineage_review', 'deterministic_tool_local', 'deterministic_tool_external_ci')


def _case(rng):
    """One seeded random input: records of every shape (also malformed values) and well-formed facts of every kind."""
    classes = ['agent_declared', 'human_authority', 'decision_agent', 'same_lineage_review', 'deterministic_tool_local',
               'deterministic_tool_external_ci', 'cross_vendor_review', 'delegate_ai', 'x', None, 5, '']
    commits = ['c' * 40, 'd' * 40]
    tasks = ['TASK-1', 'TASK-2']
    records = []
    for _ in range(rng.randint(0, 6)):
        r = {'record_id': 'R%d' % rng.randint(0, 5), 'source_class': rng.choice(classes), 'subject': rng.choice(tasks)}
        if rng.random() < .6:
            kind = rng.choice(['contract', 'acceptance', 'change_request', 'baseline', 'x', ['contract'], {'a': 1}, None, 5])
            r['approval_binding'] = rng.choice([{'kind': kind, 'hash': rng.choice([H1, H2, None, ''])}, {'kind': 'contract', 'hash': H1},
                                                {'kind': 'baseline', 'hash': H1}, None, 'x', 5, []])
        if rng.random() < .4:
            r['decision_ref'] = rng.choice(['D-1', 'D-2', None, 5, ['D-1']])
        if rng.random() < .4:
            r['commit'] = rng.choice(commits + [None, 5, ['c']])
        if rng.random() < .4:
            r['models'] = rng.choice([{'implementer': 'm1', 'reviewer': 'r'}, {'implementer': 'm2'}, {'reviewer': 'r'}, None, 'm1',
                                      ['m1'], {'implementer': ['m1']}])
        if rng.random() < .3:
            r['derived_from'] = rng.choice(commits + [None, 5, [1]])
        if rng.random() < .5:
            r['ci_run'] = rng.choice([{'run_id': '9', 'job_id': '8', 'step': '7'}, {'run_id': '9', 'job_id': '8', 'step': '6'},
                                      {'run_id': '9'}, None, 'x', []])
        if rng.random() < .5:
            r['gate'] = rng.choice(['G1', 'G2', None, ['G1'], 'build', 'lint', 'G', 'g1', 'G1x', '', 5])
        if rng.random() < .5:
            r['evidence_type'] = rng.choice(['build', 'lint', 'unit_test', None, ['build'], 'Build', '', 5])
        if rng.random() < .5:
            r['outcome'] = rng.choice(['pass', 'fail', 'blocking', None, 5, ['pass'], {'a': 1}])
        records.append(r)
    fact = {}
    if rng.random() < .8:
        fact['approvals'] = [{'task': rng.choice(tasks), 'contract_hash': rng.choice([H1, H2])} for _ in range(rng.randint(0, 2))]
    if rng.random() < .8:
        fact['held_decisions'] = HELD * rng.randint(0, 1)
    for key in ('acceptances', 'change_requests', 'baselines'):
        if rng.random() < .8:
            fact[key] = [h for h in (H1, H2) if rng.random() < .5]
    if rng.random() < .8:
        fact['submitted_commits'] = [{'task': rng.choice(tasks), 'commit': rng.choice(commits)} for _ in range(rng.randint(0, 3))]
    if rng.random() < .8:
        fact['leases'] = [{'task': rng.choice(tasks), 'fencing_token': {'epoch': 'e1', 'counter': rng.randint(1, 3)}}
                          for _ in range(rng.randint(0, 2))]
    if rng.random() < .8:
        events = []
        for i in range(6):
            if rng.random() < .8:
                extra = {}
                if rng.random() < .4:
                    extra['fencing_token'] = rng.choice([{'epoch': 'e1', 'counter': 1}, {'epoch': 'e1', 'counter': 2}, None, [1], 'x'])
                events.append(env('R%d' % i, rng.choice(tasks), **extra))
        fact['events'] = events
    if rng.random() < .8:
        fact['ci_runs'] = [{'task': rng.choice(tasks), 'commit': rng.choice(commits), 'gate': rng.choice(['G1', 'G2', 'build', 'lint']), 'run_id': '9',
                            'job_id': '8', 'step': rng.choice(['7', '6']), 'conclusion': rng.choice(['success', 'failure', 'skipped'])}
                           for _ in range(rng.randint(0, 3))]
    if rng.random() < .8:
        fact['derivations'] = [{'record_id': 'R%d' % rng.randint(0, 5), 'commit_or_event': rng.choice(commits)}
                               for _ in range(rng.randint(0, 3))]
    if rng.random() < .8:
        fact['commit_models'] = [{'commit': rng.choice(commits), 'model': rng.choice(['m1', 'm2'])} for _ in range(rng.randint(0, 3))]
    for key in ('core_records', 'bound_exceptions'):
        if rng.random() < .8:
            fact[key] = ['R%d' % i for i in range(6) if rng.random() < .4]
    if rng.random() < .5:
        cls = rng.choice(KEEPING)
        record = {'record_id': 'A1', 'source_class': cls, 'subject': 'TASK-1'}
        fact.setdefault('events', []).append(env('A1'))
        if cls == 'deterministic_tool_external_ci':
            record.update(ci_run={'run_id': '5', 'job_id': '4', 'step': '3'}, commit='c' * 40, gate='G1', outcome='pass')
            fact.setdefault('ci_runs', []).append({'task': 'TASK-1', 'commit': 'c' * 40, 'gate': 'G1', 'run_id': '5', 'job_id': '4',
                                                   'step': '3', 'conclusion': 'success'})
            fact.setdefault('submitted_commits', []).append({'task': 'TASK-1', 'commit': 'c' * 40})
        elif cls == 'deterministic_tool_local':
            fact.setdefault('core_records', []).append('A1')
        elif cls == 'same_lineage_review':
            record['decision_ref'] = 'D-1'
            fact['held_decisions'] = HELD
        else:
            record['approval_binding'] = {'kind': 'baseline', 'hash': H1}
            fact.setdefault('baselines', []).append(H1)
        records.insert(rng.randint(0, len(records)), record)
    return records, fact


class Properties(unittest.TestCase):
    def test_300_seeded_inputs_never_raise_only_lower_change_no_argument_and_ignore_order(self):
        rng = random.Random(7)
        kept = set()
        reasons_seen = set()
        for _ in range(300):
            records, fact = _case(rng)
            before = copy.deepcopy((records, fact))
            out = C.check_records(records, fact)
            self.assertEqual((records, fact), before)
            self.assertEqual(out['findings'], [], (records, fact))
            self.assertEqual([r['record_id'] for r in out['results']], [r['record_id'] for r in records])
            for record, result in zip(records, out['results']):
                stated = record['source_class']
                if isinstance(stated, str) and stated not in ('', 'agent_declared'):
                    self.assertIn(result['standing'], (stated, 'agent_declared'))
                    self.assertEqual(result['standing'] == stated, result['reasons'] == [])
                    if result['standing'] == stated:
                        kept.add(stated)
                else:
                    self.assertEqual(result['standing'], 'agent_declared')
                    self.assertEqual(result['reasons'], [] if stated == 'agent_declared' else result['reasons'])
                reasons_seen.update(x[:3] for x in result['reasons'] if x.startswith('('))
            order = list(range(len(records)))
            rng.shuffle(order)
            again = C.check_records([records[i] for i in order], fact)
            self.assertEqual(again['results'], [out['results'][i] for i in order])
        self.assertEqual(reasons_seen, {'(A)', '(B)', '(C)', '(D)', '(E)', '(F)'})
        self.assertEqual(kept, set(KEEPING))

    def test_no_rule_gives_a_class_the_record_did_not_state(self):
        out = C.check_records([rec('R1', 'agent_declared', approval_binding={'kind': 'baseline', 'hash': H1})],
                              {'baselines': [H1], 'events': [env()]})
        self.assertEqual(out['results'][0]['standing'], 'agent_declared')


class EveryClass(unittest.TestCase):
    """AC9: each class that has a rule is also judged by (B), (D) and (F) where the record carries the key they read."""
    CLASSES = ('human_authority', 'decision_agent', 'same_lineage_review', 'deterministic_tool_local',
               'deterministic_tool_external_ci')

    def case(self, cls):
        fact = {'events': [env()], 'submitted_commits': [{'task': 'TASK-1', 'commit': 'c' * 40}]}
        if cls == 'deterministic_tool_external_ci':
            record = rec('R1', cls, ci_run={'run_id': '9', 'job_id': '8', 'step': '7'}, commit='c' * 40, gate='G1', outcome='pass')
            fact['ci_runs'] = [{'task': 'TASK-1', 'commit': 'c' * 40, 'gate': 'G1', 'run_id': '9', 'job_id': '8', 'step': '7',
                                'conclusion': 'success'}]
        elif cls == 'deterministic_tool_local':
            record = rec('R1', cls, commit='c' * 40)
            fact['core_records'] = ['R1']
        elif cls == 'same_lineage_review':
            record = rec('R1', cls, decision_ref='D-1', commit='c' * 40)
            fact['held_decisions'] = HELD
        else:
            record = rec('R1', cls, approval_binding={'kind': 'baseline', 'hash': H1}, commit='c' * 40)
            fact['baselines'] = [H1]
        return record, fact

    def test_the_base_case_of_each_class_keeps_its_class(self):
        for cls in self.CLASSES:
            record, fact = self.case(cls)
            r = one(record, fact)
            self.assertEqual((r['standing'], r['reasons']), (cls, []), cls)

    def test_rule_b_judges_each_class(self):
        for cls in self.CLASSES:
            record, fact = self.case(cls)
            fact['submitted_commits'] = []
            r = one(record, fact)
            self.assertEqual(r['standing'], 'agent_declared', cls)
            self.assertTrue(any(x.startswith('(B)') for x in r['reasons']), cls)

    def test_rule_d_judges_each_class(self):
        for cls in self.CLASSES:
            record, fact = self.case(cls)
            record['models'] = {'implementer': 'm1'}
            fact['commit_models'] = [{'commit': 'c' * 40, 'model': 'm1'}]
            self.assertEqual(one(record, fact)['standing'], cls, cls)
            for models in ([], [{'commit': 'c' * 40, 'model': 'm2'}]):
                fact['commit_models'] = models
                r = one(record, fact)
                self.assertEqual(r['standing'], 'agent_declared', cls)
                self.assertTrue(any(x.startswith('(D)') for x in r['reasons']), cls)

    def test_rule_f_judges_each_class(self):
        for cls in self.CLASSES:
            record, fact = self.case(cls)
            record['derived_from'] = 'c' * 40
            fact['derivations'] = [{'record_id': 'R1', 'commit_or_event': 'c' * 40}]
            self.assertEqual(one(record, fact)['standing'], cls, cls)
            fact['derivations'] = []
            r = one(record, fact)
            self.assertEqual(r['standing'], 'agent_declared', cls)
            self.assertTrue(any(x.startswith('(F)') for x in r['reasons']), cls)


class Purity(unittest.TestCase):
    def test_the_module_imports_only_re_and_names_one_public_function(self):
        tree = ast.parse(SRC.read_text(encoding='utf-8'))
        imported = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        imported |= {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        self.assertEqual(imported, {'re'})
        public = [n.name for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith('_')]
        self.assertEqual(public, ['check_records'])

    def test_the_module_opens_no_file_and_reads_no_clock(self):
        text = SRC.read_text(encoding='utf-8')
        for word in ('open(', 'subprocess', 'os.', 'time.', 'datetime', 'os.environ', 'getenv', 'socket', 'urllib', 'print(',
                     'eval(', 'exec(', '__import__'):
            self.assertNotIn(word, text)

    def test_only_the_evaluation_names_it(self):
        """TASK-201: the evaluation applies the check and evaluation_policy names it in EVIDENCE_DEFINING_PATHS; no other
        module names it."""
        others = [path for path in SRC.parent.glob('*.py') if path != SRC]
        self.assertGreater(len(others), 50)
        naming = {path.name for path in others if 'derived_channel' in path.read_text(encoding='utf-8')}
        self.assertEqual(naming, {'evaluation.py', 'evaluation_policy.py'})

    def test_the_module_is_the_one_under_test(self):
        self.assertEqual(pathlib.Path(derived_channel.__file__).resolve(), SRC)
        self.assertIs(sys.modules['aieos_bootstrap.derived_channel'], derived_channel)


if __name__ == '__main__':
    unittest.main()
