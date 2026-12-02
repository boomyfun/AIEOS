"""Unit tests of aieos_bootstrap.derived_channel (TASK-193; the first task of DEF-0051): the derived-channel check. No test runs
Git, reads or writes a file other than the module's own source, or makes a temporary folder."""
import ast
import copy
import pathlib
import random
import sys
import unittest

from aieos_bootstrap import derived_channel

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'derived_channel.py'
C = derived_channel
H1 = 'a' * 64
H2 = 'b' * 64
TOKEN = {'epoch': 'e1', 'counter': 3}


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
                    {'acceptances': ['x']}, {'events': [{'record_id': 'R'}]}, {'leases': [{'task': 'T', 'fencing_token': []}]}):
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
        a = C.check_records([rec('A', 'agent_declared')], {})
        b = C.check_records([rec('A', 'agent_declared')], {})
        self.assertEqual(a, b)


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
        for kind, key in (('acceptance', 'acceptances'), ('change_request', 'change_requests'), ('baseline', 'baselines')):
            record = rec('R1', 'decision_agent', approval_binding={'kind': kind, 'hash': H1})
            fact = {'events': [env()], key: [H1]}
            self.assertEqual(one(record, fact)['standing'], 'decision_agent', kind)
            self.assertEqual(one(record, {'events': [env()], key: [H2]})['standing'], 'agent_declared', kind)
            self.assertEqual(one(record, {'events': [env()]})['standing'], 'agent_declared', kind)

    def test_decision_ref_resolves_by_the_decisions_held(self):
        record = rec('R1', 'same_lineage_review', decision_ref='D-1')
        self.assertEqual(one(record, {'events': [env()], 'held_decisions': ['D-1']})['standing'], 'same_lineage_review')
        self.assertEqual(one(record, {'events': [env()], 'held_decisions': ['D-2']})['standing'], 'agent_declared')

    def test_both_binding_and_ref_must_resolve(self):
        record = rec('R1', 'decision_agent', approval_binding={'kind': 'acceptance', 'hash': H1}, decision_ref='D-1')
        fact = {'events': [env()], 'acceptances': [H1], 'held_decisions': ['D-1']}
        self.assertEqual(one(record, fact)['standing'], 'decision_agent')
        fact['held_decisions'] = []
        self.assertEqual(one(record, fact)['standing'], 'agent_declared')

    def test_nothing_to_resolve_lowers(self):
        self.assertEqual(one(rec('R1', 'human_authority'), {'events': [env()]})['standing'], 'agent_declared')

    def test_a_malformed_binding_lowers(self):
        for bad in ('x', {'kind': 'other', 'hash': H1}, {'kind': 'contract'}):
            record = rec('R1', 'human_authority', approval_binding=bad)
            self.assertEqual(one(record, self.base())['standing'], 'agent_declared')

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

    def test_an_envelope_that_is_absent_lowers(self):
        self.assertEqual(one(self.authority(), {'baselines': [H1]})['standing'], 'agent_declared')

    def test_two_envelopes_that_disagree_lower(self):
        fact = {'baselines': [H1], 'events': [env(), env(task='TASK-2')]}
        self.assertEqual(one(self.authority(), fact)['standing'], 'agent_declared')


class RuleD(unittest.TestCase):
    def record(self):
        return rec('R1', 'same_lineage_review', decision_ref='D-1', commit='c' * 40, models={'reviewer': 'r', 'implementer': 'm1'})

    def fact(self, models):
        return {'held_decisions': ['D-1'], 'events': [env()], 'submitted_commits': [{'task': 'TASK-1', 'commit': 'c' * 40}],
                'commit_models': models}

    def test_the_comparison_is_made_only_where_a_fact_names_the_model(self):
        self.assertEqual(one(self.record(), self.fact([]))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(), self.fact([{'commit': 'd' * 40, 'model': 'm1'}]))['standing'], 'agent_declared')

    def test_equal_models_keep_and_different_models_lower(self):
        self.assertEqual(one(self.record(), self.fact([{'commit': 'c' * 40, 'model': 'm1'}]))['standing'], 'same_lineage_review')
        self.assertEqual(one(self.record(), self.fact([{'commit': 'c' * 40, 'model': 'm2'}]))['standing'], 'agent_declared')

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
        out = C.check_records([self.record(outcome=['pass'])], self.fact(self.entry()))
        self.assertEqual((out['results'], [f['reason'] for f in out['findings']]), ([], ['records']))

    def test_two_disagreeing_entries_lower_and_two_equal_ones_keep(self):
        self.assertEqual(one(self.record(), self.fact(self.entry(), self.entry(conclusion='failure')))['standing'], 'agent_declared')
        self.assertEqual(one(self.record(), self.fact(self.entry(), self.entry()))['standing'], 'deterministic_tool_external_ci')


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
            fact = {'events': [env()], 'baselines': [H1], 'held_decisions': ['D-1']}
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


class Properties(unittest.TestCase):
    def test_standing_is_the_stated_class_or_agent_declared_and_order_does_not_matter(self):
        rng = random.Random(7)
        classes = ['agent_declared', 'human_authority', 'decision_agent', 'same_lineage_review', 'deterministic_tool_local',
                   'deterministic_tool_external_ci', 'cross_vendor_review', 'delegate_ai', 'x']
        for _ in range(300):
            records = []
            for n in range(rng.randint(0, 6)):
                r = {'record_id': 'R%d' % rng.randint(0, 5), 'source_class': rng.choice(classes), 'subject': 'TASK-1'}
                if rng.random() < .5:
                    r['approval_binding'] = {'kind': rng.choice(['contract', 'baseline', 'x']), 'hash': rng.choice([H1, H2])}
                if rng.random() < .3:
                    r['decision_ref'] = 'D-1'
                if rng.random() < .3:
                    r['commit'] = rng.choice(['c' * 40, 'd' * 40])
                if rng.random() < .3:
                    r['ci_run'] = {'run_id': '9', 'job_id': '8', 'step': rng.choice(['7', '6'])}
                records.append(r)
            fact = {'approvals': [{'task': 'TASK-1', 'contract_hash': H1}] * rng.randint(0, 2), 'baselines': [H1] * rng.randint(0, 1),
                    'held_decisions': ['D-1'] * rng.randint(0, 1), 'core_records': ['R1'] * rng.randint(0, 1),
                    'events': [env('R%d' % i) for i in range(6) if rng.random() < .7]}
            out = C.check_records(records, fact)
            for record, result in zip(records, out['results']):
                self.assertIn(result['standing'], (record['source_class'], 'agent_declared'))
                self.assertEqual(result['standing'] == 'agent_declared' or result['standing'] == record['source_class'], True)
            shuffled = list(zip(records, out['results']))
            rng.shuffle(shuffled)
            again = C.check_records([r for r, _ in shuffled], fact)
            self.assertEqual(sorted(map(repr, again['results'])), sorted(repr(x) for _, x in shuffled))

    def test_no_rule_gives_a_class_the_record_did_not_state(self):
        out = C.check_records([rec('R1', 'agent_declared', approval_binding={'kind': 'baseline', 'hash': H1})],
                              {'baselines': [H1], 'events': [env()]})
        self.assertEqual(out['results'][0]['standing'], 'agent_declared')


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

    def test_no_module_calls_it(self):
        others = [path for path in SRC.parent.glob('*.py') if path != SRC]
        self.assertGreater(len(others), 50)
        for path in others:
            self.assertNotIn('derived_channel', path.read_text(encoding='utf-8'), path.name)

    def test_the_module_is_the_one_under_test(self):
        self.assertIn('aieos_bootstrap.derived_channel', sys.modules)


if __name__ == '__main__':
    unittest.main()
