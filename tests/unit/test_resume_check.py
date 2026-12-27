"""Unit tests of the Resume Check (TASK-008 AC14, rules R1 to R7 and R9): every input is built in memory."""
import copy
import hashlib
import itertools
import re
import sys
import unittest
import unittest.mock

from aieos_bootstrap import records, resume_check as rc

BASE = '1' * 40
HEAD = '2' * 40
OTHER = '3' * 40
H = 'a' * 64


def inputs(**over):
    """Well-formed inputs whose checks all pass (CONTINUE): one commit changes a path that meets nothing."""
    inp = {
        'task_id': 'TASK-100', 'log_seq': 7, 'task_state': 'IN_PROGRESS',
        'contract': {
            'task': 'TASK-100', 'contract_version': 'v1', 'task_type': 'implementation', 'risk': 'medium',
            'input_state': {'base_commit': BASE, 'depends_on': ['TASK-099'], 'intent_versions': {'SPEC-003': 'v4'}},
            'write_set': {'paths': ['src/app/core/**']},
            'read_set': {'paths': ['src/app/util/helpers.py'], 'interfaces': ['load_policy'], 'schemas': ['record']},
            'constitution': ['INV-001'],
            'autonomy': {'budgets': {'retries': 2, 'tokens': '400k', 'wall_time': '2h', 'human_attention': '10m'}}},
        'contract_hash': H, 'approved_contract_hash': H, 'head_commit': HEAD, 'base_is_ancestor': True,
        'commits': [{'id': OTHER, 'paths': [{'path': 'docs/notes.md', 'change': 'modified'}], 'submitted': False}],
        'components': [{'id': 'CMP-API', 'paths': ['src/app/api/**'], 'tags': []},
                       {'id': 'CMP-CORE', 'paths': ['src/app/core'], 'tags': []}],
        'interfaces': [{'id': 'load_policy', 'component': 'CMP-API'}],
        'symbols': [{'interface': 'load_policy', 'base': 'F(a)', 'head': 'F(a)'}],
        'schemas': [{'name': 'record', 'base': {'path': 'src/app/api/record.json', 'sha256': 'b' * 64},
                     'head': {'path': 'src/app/api/record.json', 'sha256': 'b' * 64}}],
        'derived_read_set': [], 'observed_read_set': [],
        'intent_current': {'SPEC-003': 'v4'},
        'dependencies': {'TASK-099': {'state': 'DONE', 'stale_evidence': False}},
        'articles': [{'id': 'INV-001', 'scope': {'paths': ['src/**'], 'components': []},
                      'applicability': {'task_types': ['implementation']}, 'violated': False}],
        'runtime': {'adapter': 'an-adapter', 'max_risk': 'high'},
        'risk_rules': [{'match': {'paths': ['src/**']}, 'risk': 'medium'}],
        'policy_version': 'v2',
        'budget_use': {'retries': {'used': 0, 'reported': True}, 'tokens': {'used': '10k', 'reported': True},
                       'wall_time': {'used': '10m', 'reported': True}, 'human_attention': {'used': '0m', 'reported': True}},
    }
    inp.update(over)
    return inp


def changed(*paths, change='modified'):
    return [{'id': OTHER, 'paths': [{'path': p, 'change': change} for p in paths], 'submitted': False}]


def status(rec, n):
    c = rec['checks'][n - 1]
    return c['status'], c['outcome']


class R1Inputs(unittest.TestCase):
    def test_the_well_formed_inputs_give_continue(self):
        rec = rc.check(inputs())
        self.assertEqual(rec['decision'], 'CONTINUE')
        self.assertNotIn('error', rec)

    def test_each_missing_key_gives_error(self):
        for key in sorted(rc.INPUT_KEYS):
            inp = inputs()
            del inp[key]
            rec = rc.check(inp)
            self.assertIsNone(rec['decision'], key)
            self.assertIn(key, rec['error'])

    def test_malformed_values_give_error(self):
        bad = {'task_id': 'T-1', 'log_seq': True, 'task_state': 'DONE', 'contract_hash': 'x', 'head_commit': 'abc',
               'base_is_ancestor': 'yes', 'commits': [{'id': OTHER}], 'components': 3, 'interfaces': [{}],
               'symbols': [{'interface': 'x', 'base': 1, 'head': None}], 'schemas': [{'name': 'r', 'base': 2, 'head': None}],
               'derived_read_set': [1], 'observed_read_set': 'x', 'intent_current': {'S': 3},
               'dependencies': {'T': {'state': 'DONE'}}, 'articles': [{'id': 'A'}],
               'runtime': {'adapter': 'a', 'max_risk': 'huge'}, 'risk_rules': [3], 'policy_version': 4,
               'budget_use': {'retries': {'used': 1}}, 'contract': {'risk': 'medium'}}
        for key, value in bad.items():
            rec = rc.check(inputs(**{key: value}))
            self.assertIsNone(rec['decision'], key)
            self.assertIn('error', rec, key)

    def test_an_extra_key_and_a_non_object_give_error(self):
        self.assertIsNone(rc.check(dict(inputs(), extra=1))['decision'])
        for value in (None, [], 'x', 3, 1.5):
            rec = rc.check(value)
            self.assertIsNone(rec['decision'])
            self.assertEqual(records.check_decision('decision.execution', rec), [])

    def test_uncovered_cases_are_not_errors(self):
        # TASK-294 D3: a reported use that cannot be parsed gives error; an unreported 'lots' stays uncovered; a null observed read-set stays an estimate
        rec = rc.check(inputs(budget_use=dict(inputs()['budget_use'], tokens={'used': 'lots', 'reported': True})))
        self.assertIsNone(rec['decision'])
        self.assertTrue(rec['error'].startswith('an input is missing or malformed: '), rec['error'])
        rec = rc.check(inputs(observed_read_set=None,
                              budget_use=dict(inputs()['budget_use'], tokens={'used': 'lots', 'reported': False},
                                              wall_time={'used': '10m', 'reported': False})))
        self.assertEqual(rec['decision'], 'CONTINUE')
        self.assertNotIn('error', rec)
        self.assertTrue(rec['read_set']['estimate'])
        self.assertIn('budget tokens: use not reported', rec['uncovered'])
        self.assertIn('budget wall_time: use not reported', rec['uncovered'])
        rec = rc.check(inputs(observed_read_set=None))
        self.assertEqual(rec['decision'], 'CONTINUE')
        self.assertTrue(rec['read_set']['estimate'])

    def test_the_inputs_are_not_changed(self):
        inp = inputs(commits=changed('src/app/core/x.py'))
        before = copy.deepcopy(inp)
        rc.check(inp)
        self.assertEqual(inp, before)

    def test_check_0_differing_hash_gives_error(self):
        rec = rc.check(inputs(approved_contract_hash='c' * 64))
        self.assertIsNone(rec['decision'])
        self.assertIn('check 0', rec['error'])

    def test_a_bad_code_sha256_gives_error(self):
        self.assertIsNone(rc.check(inputs(), code_sha256='xyz')['decision'])

    def test_log_seq_bound(self):
        # decision D-361, reading R-a: an integer from 0 to 2**63 - 1; beyond it an error record, never a raise
        self.assertEqual(rc.check(inputs(log_seq=2 ** 63 - 1))['decision'], 'CONTINUE')
        for value in (2 ** 63, 10 ** 5000):
            rec = rc.check(inputs(log_seq=value))
            self.assertIsNone(rec['decision'])
            self.assertIn('log_seq', rec['error'])
            self.assertEqual(records.check_decision('decision.execution', rec), [])


class R2Checks(unittest.TestCase):
    def test_check_1_equal_skips_2_and_3(self):
        rec = rc.check(inputs(head_commit=BASE))
        self.assertEqual([status(rec, 2)[0], status(rec, 3)[0]], ['skipped', 'skipped'])
        self.assertEqual(rec['decision'], 'CONTINUE')

    def test_check_1_not_an_ancestor_escalates(self):
        rec = rc.check(inputs(base_is_ancestor=False))
        self.assertEqual(status(rec, 1), ('fired', 'ESCALATE'))
        self.assertEqual([status(rec, 2)[0], status(rec, 3)[0]], ['not_run', 'not_run'])
        self.assertEqual(rec['decision'], 'ESCALATE')

    def test_check_1_submitted_commits_are_left_out(self):
        commits = changed('src/app/core/x.py')
        commits[0]['submitted'] = True
        rec = rc.check(inputs(commits=commits))
        self.assertEqual(rec['delta'], [])
        self.assertEqual(rec['decision'], 'CONTINUE')

    def test_check_1_last_change_wins(self):
        commits = changed('docs/a.md', change='added') + [{'id': BASE, 'paths': [{'path': 'docs/a.md', 'change': 'deleted'}],
                                                           'submitted': False}]
        self.assertEqual(rc.check(inputs(commits=commits))['delta'], [{'path': 'docs/a.md', 'change': 'deleted'}])

    def test_check_2_fires_and_passes(self):
        self.assertEqual(status(rc.check(inputs(commits=changed('src/app/core/x.py'))), 2), ('fired', 'STOP: scope invalid'))
        self.assertEqual(status(rc.check(inputs()), 2), ('passed', None))

    def test_check_3_continue_with_and_replan(self):
        self.assertEqual(status(rc.check(inputs(commits=changed('src/app/util/helpers.py'))), 3), ('fired', 'CONTINUE_WITH'))
        syms = [{'interface': 'load_policy', 'base': 'F(a)', 'head': 'F(a, b)'}]
        rec = rc.check(inputs(commits=changed('src/app/api/policy.py'), symbols=syms))
        self.assertEqual(status(rec, 3), ('fired', 'REPLAN'))
        self.assertEqual(status(rc.check(inputs(commits=changed('src/app/api/policy.py'))), 3), ('fired', 'CONTINUE_WITH'))

    def test_check_4(self):
        self.assertEqual(status(rc.check(inputs(intent_current={'SPEC-003': 'v5'})), 4), ('fired', 'REPLAN'))
        self.assertEqual(status(rc.check(inputs(intent_current={})), 4), ('fired', 'REPLAN'))
        self.assertEqual(status(rc.check(inputs()), 4), ('passed', None))

    def test_check_5(self):
        for dep in ({'state': 'READY', 'stale_evidence': False}, {'state': 'STALE', 'stale_evidence': False},
                    {'state': None, 'stale_evidence': False}):
            rec = rc.check(inputs(dependencies={'TASK-099': dep}))
            self.assertEqual(status(rec, 5), ('fired', 'BLOCKED'), dep)
        self.assertEqual(status(rc.check(inputs(dependencies={})), 5), ('fired', 'BLOCKED'))
        rec = rc.check(inputs(dependencies={'TASK-099': {'state': 'DONE', 'stale_evidence': True}}))
        self.assertEqual(status(rec, 5), ('passed', None))

    def test_check_6(self):
        art = inputs()['articles'][0]
        self.assertEqual(status(rc.check(inputs(articles=[dict(art, violated=True)])), 6), ('fired', 'ESCALATE'))
        rec = rc.check(inputs(articles=[dict(art, violated=None)]))
        self.assertEqual(status(rec, 6), ('passed', None))
        self.assertEqual(rec['constitution']['no_result'], ['INV-001'])
        other = {'id': 'OPS-001', 'scope': {'paths': ['docs/**'], 'components': []}, 'applicability': None, 'violated': True}
        contract = dict(inputs()['contract'], constitution=[])
        rec = rc.check(inputs(contract=contract, articles=[other]))
        self.assertEqual(rec['constitution']['applicable'], [])
        rec = rc.check(inputs(contract=contract, articles=[dict(other, scope={'paths': [], 'components': ['CMP-NONE']})]))
        self.assertEqual(status(rec, 6), ('fired', 'ESCALATE'))
        rec = rc.check(inputs(contract=contract, articles=[dict(other, scope=None)]))
        self.assertEqual(rec['constitution']['applicable'], [])
        rec = rc.check(inputs(contract=contract, articles=[dict(other, scope={'paths': [], 'components': ['CMP-CORE']},
                                                                  applicability={'task_types': ['fixture']})]))
        self.assertEqual(rec['constitution']['applicable'], [])
        rec = rc.check(inputs(contract=contract, articles=[dict(other, scope={'paths': [], 'components': ['CMP-CORE']})]))
        self.assertEqual(status(rec, 6), ('fired', 'ESCALATE'))

    def test_check_7(self):
        self.assertEqual(status(rc.check(inputs(runtime={'adapter': 'a', 'max_risk': 'low'})), 7),
                         ('fired', 'STOP: runtime insufficient'))
        self.assertEqual(status(rc.check(inputs(runtime={'adapter': 'a', 'max_risk': None})), 7),
                         ('fired', 'STOP: runtime insufficient'))
        self.assertEqual(status(rc.check(inputs(risk_rules=[{'match': {'paths': ['docs/**']}, 'risk': 'low'}])), 7),
                         ('fired', 'ESCALATE'))
        rec = rc.check(inputs(risk_rules=[{'match': {'paths': ['src/app/**']}, 'risk': 'critical'}]))
        self.assertEqual(rec['runtime']['task_risk'], 'critical')
        self.assertEqual(status(rec, 7), ('fired', 'STOP: runtime insufficient'))
        self.assertEqual(status(rc.check(inputs()), 7), ('passed', None))

    def test_check_8(self):
        use = inputs()['budget_use']
        self.assertEqual(status(rc.check(inputs(budget_use=dict(use, retries={'used': 2, 'reported': True}))), 8),
                         ('passed', None))
        self.assertEqual(status(rc.check(inputs(budget_use=dict(use, retries={'used': 3, 'reported': True}))), 8),
                         ('fired', 'ESCALATE'))
        self.assertEqual(status(rc.check(inputs(budget_use=dict(use, tokens={'used': '401k', 'reported': True}))), 8),
                         ('fired', 'ESCALATE'))
        self.assertEqual(status(rc.check(inputs(budget_use=dict(use, wall_time={'used': '3h', 'reported': True}))), 8),
                         ('fired', 'ESCALATE'))
        rec = rc.check(inputs(budget_use=dict(use, wall_time={'used': '3h', 'reported': False})))
        self.assertEqual(status(rec, 8), ('passed', None))
        self.assertTrue(any('wall_time' in u for u in rec['uncovered']))

    def test_every_check_runs_after_one_fires(self):
        rec = rc.check(inputs(base_is_ancestor=False, intent_current={}, runtime={'adapter': 'a', 'max_risk': 'low'}))
        self.assertEqual(rec['outcomes_fired'], ['STOP: runtime insufficient', 'ESCALATE', 'REPLAN'])
        self.assertEqual(len(rec['checks']), 8)


class R3Patterns(unittest.TestCase):
    def test_matches(self):
        for pattern, path, want in (('src/**', 'src/a/b.py', True), ('src/*.py', 'src/a/b.py', False),
                                    ('*.py', 'src/a/b.py', True), ('src/a/*', 'src/a/b.py', True),
                                    ('docs/**', 'src/a.py', False), ('**/b.py', 'b.py', True)):
            self.assertEqual(rc.matches(pattern, path), want, (pattern, path))

    def test_meet(self):
        for a, b, want in (('src/**', 'src/app/**', True), ('src/*.py', 'src/x.py', True), ('src/*', 'docs/*', False),
                           ('a/*/c', 'a/b*/c', True), ('x.py', 'src/**', True), ('docs/a.md', 'docs/b.md', False)):
            self.assertEqual(rc.meet(a, b), want, (a, b))

    def test_fail_closed_on_an_undecidable_pattern(self):
        self.assertTrue(rc.meet(None, 'src/a.py'))

    def test_many_stars_in_one_name_end_quickly(self):
        # way-2 review R3 (decision D-361): a regular expression would backtrack for a very long time here
        pattern = 'x/' + '*a' * 40 + '*b'
        self.assertFalse(rc.meet(pattern, 'x/' + 'a' * 200))
        self.assertTrue(rc.meet(pattern, 'x/' + 'a' * 200 + 'b'))

    def test_the_name_match_equals_the_regular_expression_on_small_cases(self):
        # decision D-361 C2 (c): every pattern up to 6 characters over a, b and *, against every name up to 6
        # characters over a and b, as the earlier construction with one "[^/]*" per star decided it
        def names(alphabet):
            for size in range(7):
                for t in itertools.product(alphabet, repeat=size):
                    yield ''.join(t)
        plain = list(names('ab'))
        for pattern in names('ab*'):
            if '*' not in pattern:
                continue
            rx = re.compile(''.join('[^/]*' if ch == '*' else re.escape(ch) for ch in pattern))
            for name in plain:
                self.assertEqual(rc._names_meet(pattern, name), rx.fullmatch(name) is not None, (pattern, name))

    def test_a_folder_component_stands_for_its_files(self):
        art = {'id': 'GOV-9', 'scope': {'paths': [], 'components': ['CMP-CORE']}, 'applicability': None, 'violated': True}
        contract = dict(inputs()['contract'], constitution=[], write_set={'paths': ['src/app/core/x.py']})
        rec = rc.check(inputs(contract=contract, articles=[art],
                              risk_rules=[{'match': {'paths': ['src/**']}, 'risk': 'medium'}]))
        self.assertEqual(rec['constitution']['applicable'], ['GOV-9'])


class R4ReadSet(unittest.TestCase):
    def verdict(self, rec, entry):
        return [(s['verdict'], s['reason']) for s in rec['signatures'] if s['entry'] == entry][0][0]

    def test_path_interface_and_schema_verdicts(self):
        rec = rc.check(inputs(commits=changed('src/app/util/helpers.py')))
        self.assertEqual(self.verdict(rec, 'src/app/util/helpers.py'), 'non_breaking')
        for sym, want in ((('F', 'F'), 'non_breaking'), (('F', 'G'), 'breaking'), ((None, 'F'), 'breaking'),
                          (('ambiguous', 'ambiguous'), 'breaking')):
            rec = rc.check(inputs(commits=changed('src/app/api/policy.py'),
                                  symbols=[{'interface': 'load_policy', 'base': sym[0], 'head': sym[1]}]))
            self.assertEqual(self.verdict(rec, 'load_policy'), want, sym)
        same = {'path': 'src/app/api/record.json', 'sha256': 'b' * 64}
        for head, want in ((same, 'non_breaking'), (dict(same, sha256='c' * 64), 'breaking')):
            rec = rc.check(inputs(commits=changed('src/app/api/record.json'),
                                  schemas=[{'name': 'record', 'base': same, 'head': head}]))
            self.assertEqual(self.verdict(rec, 'record'), want)

    def test_unresolvable_entries_are_breaking(self):
        rec = rc.check(inputs(interfaces=[], schemas=[]))
        self.assertEqual(self.verdict(rec, 'load_policy'), 'breaking')
        self.assertEqual(self.verdict(rec, 'record'), 'breaking')
        self.assertEqual(rec['decision'], 'REPLAN')
        self.assertEqual(rec['read_set']['unresolved'], ['load_policy', 'record'])

    def test_sources_and_the_estimate(self):
        rec = rc.check(inputs(derived_read_set=['src/app/util/helpers.py'], observed_read_set=None))
        entry = [e for e in rec['read_set']['entries'] if e['entry'] == 'src/app/util/helpers.py'][0]
        self.assertEqual(entry['sources'], ['declared', 'derived'])
        self.assertTrue(rec['read_set']['estimate'])
        self.assertFalse(rc.check(inputs())['read_set']['estimate'])


class R5Order(unittest.TestCase):
    def test_every_pair_gives_the_earlier(self):
        use = inputs()['budget_use']
        makers = {
            'STOP: scope invalid': {'commits': ['src/app/core/x.py']},
            'STOP: runtime insufficient': {'runtime': {'adapter': 'a', 'max_risk': 'low'}},
            'ESCALATE': {'budget_use': dict(use, retries={'used': 9, 'reported': True})},
            'BLOCKED': {'dependencies': {}},
            'REPLAN': {'intent_current': {}},
            'CONTINUE_WITH': {'commits': ['src/app/util/helpers.py']},
        }
        for a, b in itertools.combinations(list(makers), 2):
            over, paths = {}, []
            for m in (makers[a], makers[b]):
                for k, v in m.items():
                    if k == 'commits':
                        paths += v
                    else:
                        over[k] = v
            if paths:
                over['commits'] = changed(*paths)
            rec = rc.check(inputs(**over))
            self.assertEqual(rec['decision'], a, (a, b, rec['outcomes_fired']))
            self.assertEqual(rec['outcomes_fired'][:2], [a, b], (a, b))

    def test_never_stop_violation(self):
        self.assertNotIn('STOP: violation', rc.check(inputs(base_is_ancestor=False))['outcomes_fired'])


def all_decisions():
    use = inputs()['budget_use']
    return {
        'CONTINUE': inputs(),
        'CONTINUE_WITH': inputs(commits=changed('src/app/util/helpers.py')),
        'REPLAN': inputs(commits=changed('src/app/api/policy.py'),
                         symbols=[{'interface': 'load_policy', 'base': 'F', 'head': 'G'}]),
        'BLOCKED': inputs(dependencies={}),
        'ESCALATE': inputs(budget_use=dict(use, retries={'used': 5, 'reported': True})),
        'STOP: scope invalid': inputs(commits=changed('src/app/core/x.py')),
        'STOP: runtime insufficient': inputs(runtime={'adapter': 'a', 'max_risk': None}),
    }


class R6Records(unittest.TestCase):
    def test_no_check_decision_finding_for_every_decision_and_an_error(self):
        for want, inp in all_decisions().items():
            for code in (None, 'f' * 64):
                rec = rc.check(inp, code_sha256=code)
                self.assertEqual(rec['decision'], want)
                self.assertEqual(records.check_decision('decision.execution', rec), [], want)
        for inp in (inputs(approved_contract_hash='c' * 64), inputs(task_id=5), {}):
            rec = rc.check(inp)
            self.assertEqual(records.check_decision('decision.execution', rec), [])

    def test_the_subject_of_an_error_record(self):
        # decision D-359, E1: "TASK-0" exactly when task_id is missing or malformed, named in uncovered
        line = 'subject: task_id is malformed, so TASK-0 stands for it (decision D-359)'
        missing = inputs()
        del missing['task_id']
        for inp in (missing, inputs(task_id='T-1'), inputs(task_id=5)):
            rec = rc.check(inp)
            self.assertIsNone(rec['decision'])
            self.assertEqual(rec['subject'], 'TASK-0')
            self.assertIn(line, rec['uncovered'])
        rec = rc.check(inputs(log_seq=True))
        self.assertIsNone(rec['decision'])
        self.assertEqual(rec['subject'], 'TASK-100')
        self.assertNotIn(line, rec['uncovered'])

    def test_the_record_keys(self):
        rec = rc.check(inputs())
        want = set(records.RECORD_REQUIRED) | {'decision'} | set(records.EXECUTION_KEYS) - {'intent_versions'} | {'intent_versions'}
        self.assertEqual(set(rec) - {'error'}, want)
        self.assertEqual(rec['fact_kind'], 'interpretation')
        self.assertEqual(rec['source_class'], 'deterministic_tool_local')
        self.assertEqual(rec['subject'], 'TASK-100')


class R7IdsAndEffects(unittest.TestCase):
    def test_the_ids_formula(self):
        rec = rc.check(inputs(), code_sha256='f' * 64)
        text = '\n'.join(['TASK-100', '7', HEAD, 'f' * 64, 'decision.execution'])
        self.assertEqual(rec['record_id'], hashlib.sha256(text.encode('utf-8')).hexdigest())
        no_code = rc.check(inputs())
        text = '\n'.join(['TASK-100', '7', HEAD, '', 'decision.execution'])
        self.assertEqual(no_code['record_id'], hashlib.sha256(text.encode('utf-8')).hexdigest())
        self.assertNotEqual(rc.check(inputs(log_seq=8))['record_id'], no_code['record_id'])

    def test_engine_identity(self):
        v = sys.version_info
        rec = rc.check(inputs())
        self.assertEqual(rec['engine_identity'], {'code_sha256': None, 'python': '%d.%d.%d' % (v[0], v[1], v[2])})
        self.assertTrue(any('code_sha256' in u for u in rec['uncovered']))
        rec = rc.check(inputs(), code_sha256='f' * 64)
        self.assertEqual(rec['engine_identity']['code_sha256'], 'f' * 64)
        self.assertFalse(any('code_sha256' in u for u in rec['uncovered']))

    def test_the_events_per_decision(self):
        types = {d: [e['type'] for e in rc.check(i)['state_effect']] for d, i in all_decisions().items()}
        self.assertEqual(types, {'CONTINUE': [], 'CONTINUE_WITH': [], 'REPLAN': ['conflict.detected', 'task.stale'],
                                 'BLOCKED': ['task.blocked'], 'ESCALATE': ['task.blocked'],
                                 'STOP: scope invalid': ['conflict.detected', 'task.blocked'],
                                 'STOP: runtime insufficient': []})
        rec = rc.check(all_decisions()['REPLAN'])
        conflict, stale = rec['state_effect']
        self.assertEqual(stale['payload'], {'cause': 'conflict', 'refers_to': conflict['event_id']})
        self.assertEqual(conflict['payload']['tasks'], [])
        esc = rc.check(all_decisions()['ESCALATE'])
        self.assertEqual(esc['state_effect'][0]['payload'], {'reason': 'escalate', 'blocked_by': [esc['record_id']]})
        stop = rc.check(all_decisions()['STOP: scope invalid'])
        self.assertEqual(stop['state_effect'][1]['payload']['blocked_by'], [stop['state_effect'][0]['event_id']])

    def test_a_replan_gives_task_stale_for_every_task_state(self):
        """TASK-320 AC2 (D1, D2): a check-3 REPLAN gives [conflict.detected, task.stale {conflict}] for READY, REWORK and
        IN_PROGRESS alike; a check-4 REPLAN gives exactly [task.stale {intent_change, the record's own record_id}] for
        each, with no drift.detected and no uncovered line for check 4; 3 and 4 firing together give the check-3 effect."""
        for state in ('READY', 'REWORK', 'IN_PROGRESS'):
            with self.subTest(state=state, check=3):
                rec = rc.check(dict(all_decisions()['REPLAN'], task_state=state))
                self.assertEqual([e['type'] for e in rec['state_effect']], ['conflict.detected', 'task.stale'])
                conflict, stale = rec['state_effect']
                self.assertEqual(stale['payload'], {'cause': 'conflict', 'refers_to': conflict['event_id']})
            with self.subTest(state=state, check=4):
                rec = rc.check(inputs(task_state=state, intent_current={'SPEC-003': 'v5'}))
                self.assertEqual(rec['decision'], 'REPLAN')
                self.assertEqual([e['type'] for e in rec['state_effect']], ['task.stale'])
                stale = rec['state_effect'][0]
                self.assertEqual(stale['payload'], {'cause': 'intent_change', 'refers_to': rec['record_id']})
                text = '\n'.join(['TASK-100', '7', HEAD, '', 'task.stale'])
                self.assertEqual(stale['event_id'], hashlib.sha256(text.encode('utf-8')).hexdigest())
                self.assertEqual(records.check_payload(stale['type'], stale['payload']), [])
                self.assertFalse(any('check 4' in u for u in rec['uncovered']))
            with self.subTest(state=state, check='3 and 4'):
                rec = rc.check(dict(all_decisions()['REPLAN'], task_state=state, intent_current={'SPEC-003': 'v5'}))
                self.assertEqual([e['type'] for e in rec['state_effect']], ['conflict.detected', 'task.stale'])
                self.assertEqual(rec['state_effect'][1]['payload']['cause'], 'conflict')

    def test_each_event_payload_has_no_finding(self):
        for want, inp in all_decisions().items():
            for e in rc.check(inp)['state_effect']:
                self.assertEqual(records.check_payload(e['type'], e['payload']), [], (want, e['type']))
                self.assertEqual(set(e), {'event_id', 'type', 'payload', 'task_id'})


class R9Helpers(unittest.TestCase):
    SRC = ('import os\nfrom pkg import mod\nfrom pkg.sub import thing\nimport missing.lib\nfrom . import near\n'
           '@dec\ndef f(a: int, b=1, *, c=2) -> str:\n    return a\n'
           'class K(Base):\n    x: int = 1\n    _h = 2\n    def m(self, y):\n        pass\n    def _p(self):\n        pass\n')

    def test_signature_form(self):
        f = rc.signature_form(self.SRC, 'f')
        self.assertTrue(f.startswith("FunctionDef(name='f'"))
        self.assertIn("decorators=[Name(id='dec'", f)
        self.assertEqual(f, rc.signature_form('\n\n' + self.SRC + '# a comment\n', 'f'))
        self.assertNotEqual(f, rc.signature_form(self.SRC.replace('b=1', 'b=3').replace('-> str', '-> int'), 'f'))
        self.assertEqual(rc.signature_form(self.SRC.replace('b=1', 'b=3'), 'f'), f)
        k = rc.signature_form(self.SRC, 'K')
        self.assertIn("name='m'", k)
        self.assertNotIn("_p", k)
        self.assertNotIn("'_h'", k)
        self.assertIsNone(rc.signature_form(self.SRC, 'g'))
        self.assertEqual(rc.signature_form(self.SRC + 'def f():\n    pass\n', 'f'), 'ambiguous')
        self.assertEqual(rc.signature_form('def (:', 'f'), 'unparsable')

    def test_direct_imports(self):
        paths = ['src/pkg/__init__.py', 'src/pkg/mod.py', 'src/pkg/sub.py']
        out = rc.direct_imports(self.SRC, ['src', ''], paths)
        self.assertEqual(out['paths'], ['src/pkg/mod.py', 'src/pkg/sub.py'])
        self.assertEqual(out['unresolved'], ['.', 'missing.lib'])
        self.assertEqual(rc.direct_imports('import (', ['src'], paths), 'unanalysed')


class R10CarriedGaps(unittest.TestCase):
    """Cases the reviews of the Resume Check found missing; every expected value follows resume_check.py."""

    def test_a_budget_used_exactly_to_its_limit_passes(self):
        use = inputs()['budget_use']
        for name, used in (('retries', 2), ('tokens', '400k'), ('wall_time', '2h'), ('human_attention', '10m')):
            rec = rc.check(inputs(budget_use=dict(use, **{name: {'used': used, 'reported': True}})))
            self.assertEqual(status(rec, 8), ('passed', None), name)

    def test_the_payloads_of_the_state_effect_events(self):
        replan = rc.check(all_decisions()['REPLAN'])['state_effect']
        self.assertEqual(replan[0]['payload'], {'tasks': [], 'paths': [], 'interfaces': ['load_policy']})
        blocked = rc.check(all_decisions()['BLOCKED'])['state_effect']
        self.assertEqual(blocked[0]['payload'], {'reason': 'dependency', 'blocked_by': ['TASK-099']})
        stop = rc.check(all_decisions()['STOP: scope invalid'])['state_effect']
        self.assertEqual(stop[0]['payload'], {'tasks': [], 'paths': ['src/app/core/x.py']})
        self.assertEqual(stop[1]['payload']['reason'], 'scope_invalid')

    def test_a_check_3_replan_is_taken_over_a_check_4_replan(self):
        syms = [{'interface': 'load_policy', 'base': 'F(a)', 'head': 'F(a, b)'}]
        rec = rc.check(inputs(commits=changed('src/app/api/policy.py'), symbols=syms,
                              intent_current={'SPEC-003': 'v5'}))
        self.assertEqual((status(rec, 3), status(rec, 4)), (('fired', 'REPLAN'), ('fired', 'REPLAN')))
        self.assertEqual([e['type'] for e in rec['state_effect']], ['conflict.detected', 'task.stale'])
        self.assertFalse(any('check 4' in u for u in rec['uncovered']))

    def test_the_conflict_detected_line_of_the_uncovered_list(self):
        line = "conflict.detected tasks: the commits' trailers are not an input"
        for want in ('REPLAN', 'STOP: scope invalid'):
            self.assertIn(line, rc.check(all_decisions()[want])['uncovered'], want)
        self.assertNotIn(line, rc.check(inputs())['uncovered'])

    def test_the_event_ids_of_the_events(self):
        for want in ('REPLAN', 'BLOCKED', 'ESCALATE', 'STOP: scope invalid'):
            for code in (None, 'f' * 64):
                rec = rc.check(all_decisions()[want], code_sha256=code)
                self.assertTrue(rec['state_effect'], want)
                for e in rec['state_effect']:
                    text = '\n'.join(['TASK-100', '7', HEAD, code or '', e['type']])
                    self.assertEqual(e['event_id'], hashlib.sha256(text.encode('utf-8')).hexdigest(), (want, e['type']))
                    self.assertEqual(e['task_id'], 'TASK-100')

    def test_the_reasons_of_the_verdicts(self):
        def reasons(rec):
            return {s['entry']: s['reason'] for s in rec['signatures']}
        self.assertEqual(reasons(rc.check(inputs(commits=changed('src/app/util/helpers.py'))))['src/app/util/helpers.py'],
                         'a path entry has no signature; its change is non-breaking')
        api = changed('src/app/api/policy.py')
        for sym, want in ((('F', 'G'), 'the signature differs between base_commit and HEAD'),
                          (('F', 'F'), 'the signature is equal at base_commit and HEAD'),
                          ((None, 'F'), 'the symbol is in no file at one commit'),
                          (('F', None), 'the symbol is in no file at one commit'),
                          (('ambiguous', 'F'), 'the symbol is defined more than once at one commit')):
            rec = rc.check(inputs(commits=api, symbols=[{'interface': 'load_policy', 'base': sym[0], 'head': sym[1]}]))
            self.assertEqual(reasons(rec)['load_policy'], want, sym)
        rec = rc.check(inputs(commits=api, symbols=[]))
        self.assertEqual(reasons(rec)['load_policy'], 'no single symbol entry for the interface (fail closed)')
        same = {'path': 'src/app/api/record.json', 'sha256': 'b' * 64}
        for head, want in ((same, 'the schema file is the same path with the same content hash'),
                           (dict(same, sha256='c' * 64), 'the schema file or its content hash differs')):
            rec = rc.check(inputs(commits=changed('src/app/api/record.json'),
                                  schemas=[{'name': 'record', 'base': same, 'head': head}]))
            self.assertEqual(reasons(rec)['record'], want)
        rec = rc.check(inputs(interfaces=[], schemas=[]))
        self.assertEqual(reasons(rec)['load_policy'], 'the interface or its component cannot be resolved (fail closed)')
        self.assertEqual(reasons(rec)['record'],
                         'the schema resolves to no file or to more than one at one commit (fail closed)')

    def test_a_schema_side_that_is_null_or_ambiguous(self):
        head = {'path': 'src/app/api/record.json', 'sha256': 'b' * 64}
        for side in (None, 'ambiguous'):
            rec = rc.check(inputs(schemas=[{'name': 'record', 'base': side, 'head': head}]))
            self.assertIn('record', rec['read_set']['unresolved'], side)
            self.assertEqual([s['reason'] for s in rec['signatures'] if s['entry'] == 'record'],
                             ['the schema resolves to no file or to more than one at one commit (fail closed)'], side)
            self.assertEqual(rec['decision'], 'REPLAN', side)

    def test_a_malformed_approved_contract_hash(self):
        rec = rc.check(inputs(approved_contract_hash='x'))
        self.assertIsNone(rec['decision'])
        self.assertIn('approved_contract_hash is not 64 lowercase hex digits', rec['error'])
        self.assertEqual(records.check_decision('decision.execution', rec), [])


class R11BudgetForms(unittest.TestCase):
    """TASK-294 (DEF-0100 point A4; decision D-10499, D1 to D4): a budget form that cannot be parsed gives an error record, never a passed check 8; every use, reported or not and listed or not, must first have the shape {used, reported} or the record has an error (the shape check); beyond that shape, the cases that are no error are a use that is not reported and a use of a name the contract does not list (DEF-0225 (ii)); each case is built in memory."""
    PREFIX = 'an input is missing or malformed: '

    def contract(self, budgets):
        return dict(inputs()['contract'], autonomy={'budgets': budgets})

    def with_limit(self, name, limit):
        budgets = dict(inputs()['contract']['autonomy']['budgets'])
        budgets[name] = limit
        return budgets

    def with_use(self, name, used, reported=True):
        use = dict(inputs()['budget_use'])
        use[name] = {'used': used, 'reported': reported}
        return use

    def assert_error(self, rec):
        self.assertIsNone(rec['decision'])
        self.assertTrue(rec['error'].startswith(self.PREFIX), rec['error'])
        self.assertEqual(records.check_decision('decision.execution', rec), [])

    def test_the_repro_a4_input_gives_error(self):
        """TASK-294 AC2 (D1, D3): the input of repro_A4.py, a tokens limit of 1m with the reported use abc, gives error."""
        rec = rc.check(inputs(contract=self.contract({'tokens': '1m'}), observed_read_set=None,
                              budget_use={'tokens': {'used': 'abc', 'reported': True}}))
        self.assert_error(rec)

    def test_a_reported_use_that_cannot_be_parsed_gives_error(self):
        """TASK-294 AC2 (D3): for each of the four names a reported use out of its form gives error; a retries use given as text does too."""
        cases = (('retries', '2'), ('retries', '0'), ('retries', 'x'),
                 ('tokens', 'abc'), ('tokens', '5q'), ('tokens', '1.5k'), ('tokens', ''),
                 ('wall_time', 'soon'), ('wall_time', '3x'), ('wall_time', '10'),
                 ('human_attention', 'abc'), ('human_attention', '1.5h'), ('human_attention', '5'))
        for name, used in cases:
            with self.subTest(name=name, used=used):
                rec = rc.check(inputs(budget_use=self.with_use(name, used)))
                self.assert_error(rec)
                self.assertEqual(rec['error'], self.PREFIX + 'budget use %s is reported and not in a form that can be '
                                 'parsed (reading)' % name)
        # TASK-320 (DEF-0225 F8): a retries use that is a float, a bool or a negative int is refused earlier, by the shape
        # check of the use, so it never reaches the parse; its own exact text is asserted apart from the cases above.
        for used in (2.5, True, -1):
            with self.subTest(name='retries', shape=used):
                rec = rc.check(inputs(budget_use=self.with_use('retries', used)))
                self.assert_error(rec)
                self.assertEqual(rec['error'], self.PREFIX + 'a budget use is not {used, reported}')

    def test_a_limit_that_cannot_be_parsed_gives_error_reported_or_not(self):
        """TASK-294 AC2 (D1): a contract limit out of its form gives error, whether its use is reported or not."""
        cases = (('tokens', 'lots'), ('tokens', '5q'), ('tokens', '1.5k'), ('wall_time', 'soon'), ('wall_time', '3x'),
                 ('wall_time', '10'), ('human_attention', 'abc'), ('human_attention', '5'), ('retries', 'x'))
        for name, limit in cases:
            for reported in (True, False):
                with self.subTest(name=name, limit=limit, reported=reported):
                    used = 0 if name == 'retries' else '0m'
                    rec = rc.check(inputs(contract=self.contract(self.with_limit(name, limit)),
                                          budget_use=self.with_use(name, used, reported)))
                    self.assert_error(rec)

    def test_a_budget_name_outside_the_four_gives_error(self):
        """TASK-294 AC2 (D1): a budget name other than tokens, wall_time, retries and human_attention gives error, with a limit that parses by its form too."""
        for name, limit in (('cost', 5), ('cost', '5k'), ('Retries', 1), ('tokens ', '5k'), ('time', '2h')):
            with self.subTest(name=name, limit=limit):
                rec = rc.check(inputs(contract=self.contract(self.with_limit(name, limit))))
                self.assert_error(rec)
                self.assertEqual(rec['error'], self.PREFIX + 'contract autonomy.budgets has a name other than the four of '
                                 'specification 2 (reading): ' + name)

    def test_a_digit_text_beyond_the_int_conversion_limit_gives_error(self):
        """TASK-320 AC2 (DEF-0225 (vii)): a text of more than 4300 digits (the default int-conversion limit), which int()
        refuses with ValueError, is a form that cannot be parsed: the error record names the limit or the reported use,
        never the generic 'could not be read' text; a limit of each of tokens, retries, wall_time and human_attention and
        a reported use of each of tokens, wall_time and human_attention are covered, and so is the largest text that
        int() still accepts (4300 digits), which gives CONTINUE."""
        big = '9' * 4301
        limit = self.PREFIX + 'contract autonomy.budgets %s is not in the form of specification 2 (reading)'
        use = self.PREFIX + 'budget use %s is reported and not in a form that can be parsed (reading)'
        for name, text in (('tokens', big + 'k'), ('retries', big), ('wall_time', big + 'h'), ('human_attention', big + 'm')):
            with self.subTest(name=name, what='limit'):
                rec = rc.check(inputs(contract=self.contract(self.with_limit(name, text))))
                self.assert_error(rec)
                self.assertEqual(rec['error'], limit % name)
        for name in ('tokens', 'wall_time', 'human_attention'):
            with self.subTest(name=name, what='use'):
                rec = rc.check(inputs(budget_use=self.with_use(name, big + ('k' if name == 'tokens' else 'm'))))
                self.assert_error(rec)
                self.assertEqual(rec['error'], use % name)
        with self.subTest(what='the largest accepted text'):
            rec = rc.check(inputs(contract=self.contract(self.with_limit('tokens', '9' * 4300))))
            self.assertEqual(rec['decision'], 'CONTINUE')

    def test_int_form_limits_of_the_time_budgets_are_covered(self):
        """TASK-320 AC2 (DEF-0225 (vi)): a wall_time or human_attention limit given as an int is read as a number of
        seconds and compared with the parsed use; the record's budgets entry keeps the raw limit and the raw use
        (the int and the text as given), for names other than retries as well."""
        for name, used, over in (('wall_time', '1s', False), ('wall_time', '2s', True),
                                 ('human_attention', '1s', False), ('human_attention', '2s', True)):
            with self.subTest(name=name, used=used):
                rec = rc.check(inputs(contract=self.contract(self.with_limit(name, 1)),
                                      budget_use=self.with_use(name, used)))
                self.assertEqual(status(rec, 8), ('fired', 'ESCALATE') if over else ('passed', None))
                self.assertEqual(rec['budgets'][name], {'limit': 1, 'used': used, 'reported': True})

    def test_a_retries_limit_is_read_as_a_whole_number(self):
        """TASK-294 AC2 (D2, D4): retries limits given as the int 2 or as text are read as numbers, and the used count is compared with >."""
        cases = (('1', 0, False), ('1', 1, False), ('1', 2, True), (2, 2, False), (2, 3, True), ('0', 0, False), ('0', 1, True),
                 ('10', 10, False), ('10', 11, True), ('9', 10, True))
        for limit, used, over in cases:
            with self.subTest(limit=limit, used=used):
                rec = rc.check(inputs(contract=self.contract(self.with_limit('retries', limit)),
                                      budget_use=self.with_use('retries', used)))
                self.assertEqual(status(rec, 8), ('fired', 'ESCALATE') if over else ('passed', None))
                self.assertEqual(rec['decision'], 'ESCALATE' if over else 'CONTINUE')
                self.assertEqual(rec['checks'][7]['detail'],
                                 'a budget is used up: retries' if over else 'every reported budget use is within its limit')
                self.assertFalse(any('cannot be parsed' in u for u in rec['uncovered']))

    def test_a_retries_limit_in_another_form_gives_error(self):
        """TASK-294 AC2 (D2): a retries limit that is not an int from 0 or text of 0 or a whole number with no sign, space or leading zero gives error."""
        for limit in ('01', '00', '-1', '+1', ' 1', '1 ', '1.0', '1e0', '1\n', '\u0661'):
            with self.subTest(limit=limit):
                rec = rc.check(inputs(contract=self.contract(self.with_limit('retries', limit))))
                self.assert_error(rec)
                self.assertEqual(rec['error'], self.PREFIX + 'contract autonomy.budgets retries is not in the form of '
                                 'specification 2 (reading)')
        # TASK-320 (DEF-0225 F8): an empty text, a bool, a float, a negative int and None are refused earlier, by the shape
        # check of the limits, so they never reach the parse; the exact text of that check is asserted apart.
        for limit in ('', True, 1.0, -1, None):
            with self.subTest(limit=limit, shape=True):
                rec = rc.check(inputs(contract=self.contract(self.with_limit('retries', limit))))
                self.assert_error(rec)
                self.assertEqual(rec['error'], self.PREFIX + 'contract autonomy.budgets is not an object of limits')

    def test_the_budget_form_of_the_real_records_passes_check_8(self):
        """TASK-294 AC2 (D1, D2): the form of the 18 real records, a retries limit '1' with the count 0 reported and the other three uses unreported, passes check 8 and gives no parse line."""
        budgets = {'retries': '1', 'tokens': '400k', 'wall_time': '2h', 'human_attention': '0m'}
        use = {'retries': {'used': 0, 'reported': True}, 'tokens': {'used': 0, 'reported': False},
               'wall_time': {'used': 0, 'reported': False}, 'human_attention': {'used': 0, 'reported': False}}
        rec = rc.check(inputs(contract=self.contract(budgets), budget_use=use))
        self.assertEqual(status(rec, 8), ('passed', None))
        self.assertEqual(rec['decision'], 'CONTINUE')
        for name in ('tokens', 'wall_time', 'human_attention'):
            self.assertIn('budget %s: use not reported' % name, rec['uncovered'])
        self.assertFalse(any('cannot be parsed' in u for u in rec['uncovered']))
        self.assertEqual(rec['budgets']['retries'], {'limit': '1', 'used': 0, 'reported': True})

    def test_an_unreported_use_is_not_parsed(self):
        """TASK-294 AC2 (D3): a use that is not reported is never parsed, so a form out of range stays an uncovered line and the decision is CONTINUE."""
        for name in ('tokens', 'wall_time', 'human_attention', 'retries'):
            with self.subTest(name=name):
                rec = rc.check(inputs(budget_use=self.with_use(name, 'lots', False)))
                self.assertEqual(rec['decision'], 'CONTINUE')
                self.assertIn('budget %s: use not reported' % name, rec['uncovered'])
                self.assertFalse(any('cannot be parsed' in u for u in rec['uncovered']))

    def test_a_use_of_an_unlisted_name_is_ignored_and_fewer_names_are_no_error(self):
        """TASK-294 AC2 (D1, D3): a use for a name that the contract does not list is ignored; a contract that lists fewer than the four names is no error."""
        use = dict(inputs()['budget_use'], cost={'used': 'lots', 'reported': True})
        rec = rc.check(inputs(budget_use=use))
        self.assertEqual(rec['decision'], 'CONTINUE')
        self.assertFalse(any('cost' in u for u in rec['uncovered']))
        rec = rc.check(inputs(contract=self.contract({'tokens': '400k'})))
        self.assertEqual(rec['decision'], 'CONTINUE')
        self.assertEqual(sorted(rec['budgets']), ['tokens'])

    def test_the_other_readings_are_unchanged(self):
        """TASK-294 AC2 (D1, D4): the readings of tokens, wall_time and human_attention that TASK-008 fixed are as before."""
        cases = (('wall_time', '1d', '24h', False), ('wall_time', '1d', '25h', True), ('tokens', '2m', '2000k', False),
                 ('tokens', '2m', '2001k', True), ('tokens', 5, '1k', True), ('human_attention', '2m', '90s', False),
                 ('human_attention', '90s', '2m', True))
        for name, limit, used, over in cases:
            with self.subTest(name=name, limit=limit, used=used):
                rec = rc.check(inputs(contract=self.contract(self.with_limit(name, limit)), budget_use=self.with_use(name, used)))
                self.assertEqual(status(rec, 8), ('fired', 'ESCALATE') if over else ('passed', None))


class R12FolderEntries(unittest.TestCase):
    """TASK-326 AC1: a path entry of the write-set or of the effective read-set that ends with "/" also stands for the
    files of the folder it names."""

    RULES = [{'match': {'paths': ['docs/**', 'src/**']}, 'risk': 'low'}]

    def contract(self, write=('src/app/core/**',), read=(), **over):
        read_set = {'paths': list(read), 'interfaces': ['load_policy'], 'schemas': ['record']}
        return dict(inputs()['contract'], write_set={'paths': list(write)}, read_set=read_set, **over)

    def test_check_2_and_the_conflict_paths_read_a_write_entry_as_its_folder(self):
        rec = rc.check(inputs(contract=self.contract(write=['docs/']), risk_rules=self.RULES))
        self.assertEqual(status(rec, 2), ('fired', 'STOP: scope invalid'))
        self.assertEqual(rec['state_effect'][0]['payload']['paths'], ['docs/notes.md'])

    def test_check_3_reads_a_read_entry_as_its_folder(self):
        rec = rc.check(inputs(contract=self.contract(read=['docs/'])))
        self.assertEqual(status(rec, 3), ('fired', 'CONTINUE_WITH'))

    def test_a_replan_lists_the_paths_under_a_read_entry(self):
        rec = rc.check(inputs(contract=self.contract(read=['docs/']), commits=changed('docs/notes.md', 'src/app/api/x.py'),
                              symbols=[{'interface': 'load_policy', 'base': 'F(a)', 'head': 'F(b)'}]))
        self.assertEqual(rec['decision'], 'REPLAN')
        self.assertEqual(rec['state_effect'][0]['payload']['paths'], ['docs/notes.md'])

    def test_check_6_reads_an_entry_as_its_folder(self):
        art = {'id': 'OPS-001', 'scope': {'paths': ['docs/policy/a.md'], 'components': []}, 'applicability': None,
               'violated': True}
        for write, read in ((['docs/'], []), (['src/app/core/**'], ['docs/'])):
            with self.subTest(write=write, read=read):
                rec = rc.check(inputs(contract=self.contract(write=write, read=read, constitution=[]), articles=[art],
                                      risk_rules=self.RULES))
                self.assertEqual(rec['constitution']['applicable'], ['OPS-001'])

    def test_check_7_reads_a_write_entry_as_its_folder(self):
        rules = self.RULES + [{'match': {'paths': ['docs/specs/**']}, 'risk': 'critical'}]
        rec = rc.check(inputs(contract=self.contract(write=['docs/']), risk_rules=rules))
        self.assertEqual(rec['runtime']['task_risk'], 'critical')

    def test_a_path_with_no_slash_meets_a_folder_entry(self):
        """DEF-0035 R2 b, kept: such a path is read as "**/path", so it meets <it>/** too (the safe side)."""
        rec = rc.check(inputs(contract=self.contract(write=['docs/']), commits=changed('README.md'),
                              risk_rules=self.RULES))
        self.assertEqual(status(rec, 2), ('fired', 'STOP: scope invalid'))
        self.assertEqual(rec['state_effect'][0]['payload']['paths'], ['README.md'])

    def test_an_entry_without_a_slash_at_its_end_reads_as_before(self):
        rec = rc.check(inputs(contract=self.contract(write=['docs'], read=['docs']), risk_rules=self.RULES))
        self.assertEqual(status(rec, 2), ('passed', None))
        self.assertEqual(status(rec, 3), ('passed', None))


class R14NarrowedReadSet(unittest.TestCase):
    """TASK-360 AC4: check 6 takes an article that the contract does not list by the write-set and the effective
    read-set, here one file beside the interface and the schema of the inputs."""

    ONE = 'src/app/util/helpers.py'

    def check(self, scope, read):
        art = {'id': 'OPS-001', 'scope': {'paths': [scope], 'components': []}, 'applicability': None, 'violated': True}
        read_set = {'paths': [read], 'interfaces': ['load_policy'], 'schemas': ['record']}
        contract = dict(inputs()['contract'], read_set=read_set, constitution=[])
        rec = rc.check(inputs(contract=contract, articles=[art]))
        return rec['constitution']['applicable'], status(rec, 6)

    def test_an_article_that_meets_the_read_file_applies(self):
        self.assertEqual(self.check(self.ONE, self.ONE), (['OPS-001'], ('fired', 'ESCALATE')))

    def test_an_article_that_meets_a_write_path_applies(self):
        self.assertEqual(self.check('src/app/core/a.py', self.ONE), (['OPS-001'], ('fired', 'ESCALATE')))

    def test_an_article_that_meets_neither_does_not_apply(self):
        self.assertEqual(self.check('docs/policy/a.md', self.ONE), ([], ('passed', None)))

    def test_the_same_article_applies_with_every_file_read(self):
        self.assertEqual(self.check('docs/policy/a.md', '**'), (['OPS-001'], ('fired', 'ESCALATE')))


class R13CarriedPoints(unittest.TestCase):
    """TASK-326 AC2, AC4 and AC6."""

    SUFFIX = '; a write-set pattern meets no risk rule: src/app/core/**'

    def runtime_stop(self, max_risk, rules):
        return rc.check(inputs(runtime={'adapter': 'a', 'max_risk': max_risk}, risk_rules=rules))

    def test_the_runtime_stop_names_the_unmet_patterns(self):
        unmet = [{'match': {'paths': ['docs/**']}, 'risk': 'low'}]
        for max_risk, text in (('low', 'max_risk low is below the task risk medium'),
                               (None, 'the runtime has no declaration')):
            with self.subTest(max_risk=max_risk):
                rec = self.runtime_stop(max_risk, unmet)
                self.assertEqual(status(rec, 7), ('fired', 'STOP: runtime insufficient'))
                self.assertEqual(rec['outcomes_fired'], ['STOP: runtime insufficient'])
                self.assertEqual(rec['checks'][6]['detail'], text + self.SUFFIX)
                rec = self.runtime_stop(max_risk, inputs()['risk_rules'])
                self.assertEqual(rec['checks'][6]['detail'], text)

    def test_a_pattern_without_a_slash_matches_in_any_folder(self):
        self.assertTrue(rc.matches('README.md', 'docs/README.md'))
        # A path with no "/" is read the same way (DEF-0035 R2 b).
        self.assertTrue(rc.matches('docs/README.md', 'README.md'))

    def test_a_null_use_that_is_not_reported_is_an_error(self):
        use = dict(inputs()['budget_use'], retries={'used': None, 'reported': False})
        rec = rc.check(inputs(budget_use=use))
        self.assertIsNone(rec['decision'])
        self.assertIn('a budget use is not {used, reported}', rec['error'])

    def test_an_empty_risk_rule_counts_as_critical(self):
        self.assertEqual(rc.check(inputs(risk_rules=[{}]))['runtime']['task_risk'], 'critical')

    def test_a_key_error_below_the_decision_gives_an_error_record(self):
        with unittest.mock.patch.object(rc, '_task_risk', side_effect=KeyError('x')):
            rec = rc.check(inputs())
        self.assertIsNone(rec['decision'])
        self.assertEqual(rec['error'], 'the check could not complete: KeyError')

    def test_leading_zeros_are_read_for_amounts_and_refused_for_retries(self):
        self.assertEqual(rc._parsed('tokens', '05k', False), 5000)
        self.assertEqual(rc._parsed('wall_time', '01h', False), 3600)
        self.assertIsNone(rc._parsed('retries', '01', False))


if __name__ == '__main__':
    unittest.main()
