"""Unit tests of the input assembler of TASK-152 (BT3b-1, AC1 to AC7). Every case is built in memory. The log fixtures are
the two of the CI evidence tests (TASK-151), cut by script from that test file and embedded as constants, so no test
reads a log file; the only file read is the module's own source. The values of the sources below are FIXTURES, not
policy: no test asserts that they are the repository's policy.
"""
import ast
import copy
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_inputs
from aieos_bootstrap import ci_evidence
from aieos_bootstrap import eval_inputs
from aieos_bootstrap import evaluation_intake
from aieos_bootstrap import gate_records
from aieos_bootstrap import governor
from aieos_bootstrap import launcher

ROOT = pathlib.Path(__file__).resolve().parents[2]
# The fixtures: byte-for-byte cuts of the saved logs of `gh run view <id> --log` (each line: job TAB step TAB text), written as ASCII
# string literals (ESC as \x1b, the byte-order mark as \ufeff); cut by script from the sources named here, line numbers of the full logs.
# BRANCH_LOG: aieos-checks run 44780942904 (the task branch push), lines 30, 143-144, 229-233.
BRANCH_LOG = (
    'checks\tSet up job\t2026-11-20T17:11:58.6217825Z Complete job name: checks\n'
    "checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.0320708Z \x1b[36;1m        open('../range-base.txt', 'w').write('')\x1b[0m\n"
    "checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.0321134Z \x1b[36;1m        print('G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: %d)' % len(ahead))\x1b[0m\n"
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.3557860Z   AIEOS_ARGS: detect\n'
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.3558218Z ##[endgroup]\n'
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.4046970Z G0 detect: task TASK-150 contract commit 3572f9585da94f9ec2fb749a25e46a9e040f0033 base f48804f6e3001a3c9dd070437e7ce339d7881150\n'
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T17:12:03.4068619Z G0 contract sha256 7c45fd60c17666c085b2c5d6583a01e70988e2fcf3c0fad1117a8f673eb504ff\n'
    'checks\tCollect the pushed commits and their changed paths\t\ufeff2026-11-20T17:12:03.4097193Z ##[group]Run set -euo pipefail\n'
)
# MAIN_LOG: aieos-checks run 44777971143 (the push of main at the contract commit), lines 143-144, 229-232.
MAIN_LOG = (
    "checks\tG0 task detection (the contract commit on main)\t2026-11-20T16:54:18.0041934Z \x1b[36;1m        open('../range-base.txt', 'w').write('')\x1b[0m\n"
    "checks\tG0 task detection (the contract commit on main)\t2026-11-20T16:54:18.0044129Z \x1b[36;1m        print('G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: %d)' % len(ahead))\x1b[0m\n"
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T16:54:18.0468999Z   AIEOS_ARGS: detect\n'
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T16:54:18.0470099Z ##[endgroup]\n'
    'checks\tG0 task detection (the contract commit on main)\t2026-11-20T16:54:18.0825689Z G0 detect: no task (no pushed commit outside main carries an AIEOS-Task trailer; commits outside main: 0)\n'
    'checks\tCollect the pushed commits and their changed paths\t\ufeff2026-11-20T16:54:18.0924408Z ##[group]Run set -euo pipefail\n'
)

TASK = 'TASK-150'
COMMIT = '06880dd8d00b69fa2a9f25fc4036a635bdd31fc0'
POLICY_REF = 'b' * 40
SHA = '7c45fd60c17666c085b2c5d6583a01e70988e2fcf3c0fad1117a8f673eb504ff'
WORKFLOW = '.github/workflows/aieos-checks.yml'
MAPPED = ['G0 task detection (the contract commit on main)', 'G0 scope (V0)', 'G1 build',
          'lint (pyflakes 4.0.3, pinned by version and hash)']
PLAN4 = [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G1', 'check': 'build'}, {'gate': 'G2', 'check': 'lint'},
         {'gate': 'G3', 'check': 'review', 'args': ['AC1', 'AC2']}]
GAPS = ('intent_versions', 'owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles',
        'evidence_comparison', 'delegation', 'auto_accept', 'level_version', 'ruleset_version', 'policy_version',
        'risk_rules')
POLICY_PATHS = ('docs/specs/risk-rules-gov-aieos.md', 'docs/pre-genesis/constitution.md',
                'docs/pre-genesis/assurance-model.md', 'docs/pre-genesis/decision-matrix.md')


def step(name, conclusion='success'):
    return {'name': name, 'conclusion': conclusion}


def run(**changes):
    r = {'run_id': 100, 'attempt': 1, 'head_sha': COMMIT, 'event': 'push', 'head_branch': 'task/' + TASK,
         'workflow_path': WORKFLOW, 'status': 'completed', 'conclusion': 'success',
         'steps': [step(n) for n in MAPPED], 'log': BRANCH_LOG}
    r.update(changes)
    return r


def good_contract(**changes):
    c = {'task': TASK, 'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': 'false',
         'verification_plan': copy.deepcopy(PLAN4),
         'autonomy': {'max_level': 'L1', 'budgets': {'tokens': '400k', 'wall_time': '2h', 'retries': '1',
                                                    'human_attention': '0m'}}}
    c.update(changes)
    return c


def good_sources(**changes):
    """FIXTURE values in the forms that governor.derive_inputs requires; they are not policy."""
    s = {
        'intent_versions': {'SPEC-001': 'v2'},
        'owner_kept_rules': [{'id': 'OPS-002', 'match': ['docs/pre-genesis/measurement-protocol.md']}],
        'articles': [{'id': 'INV-002', 'scope': ['src/**'], 'evidence_required': ['ai_review']}],
        'default_profiles': {'medium': [{'dimension': 'functional', 'evidence_types': ['unit_test']}],
                             'critical': [{'dimension': 'functional', 'evidence_types': ['unit_test']}]},
        'requirement_profiles': [{'id': 'SPEC-001', 'add': [{'dimension': 'security',
                                                            'evidence_types': ['static_security_analysis']}]}],
        'evidence_comparison': {'weakens': False},
        'delegation': True,
        'auto_accept': {},
        'level_version': 'v1',
        'ruleset_version': 'v1',
        'policy_version': 'v2',
        'risk_rules': [{'match': ['docs/**', '*.md'], 'class': 'low'}, {'match': ['src/**', 'tests/**'], 'class': 'medium'},
                       {'match': ['.github/**'], 'class': 'critical'}],
    }
    s.update(changes)
    return s


def untyped_sources(**changes):
    """good_sources whose profiles want no type that the CI records have, so eval_inputs passes no typed argument."""
    profile = [{'dimension': 'functional', 'evidence_types': ['human_review']}]
    return good_sources(default_profiles={'medium': profile, 'critical': copy.deepcopy(profile)},
                        requirement_profiles=[], **changes)


def kw(**changes):
    a = {'task_id': TASK, 'evaluated_commit': COMMIT, 'policy_ref': POLICY_REF, 'contract': good_contract(),
         'contract_sha256': SHA, 'changed_paths': ['src/x.py'], 'runs': [run()], 'sources': good_sources(),
         'log_payloads': [], 'recorder': 'external CI'}
    a.update(changes)
    return a


def call(**changes):
    return eval_inputs.eval_inputs(**kw(**changes))


def refusal(out):
    return (out['refusal']['reason'], out['refusal']['detail']) if out['refusal'] else None


def ci_records():
    """The records that ci_evidence gives for the default arguments (the module under test must return the same)."""
    made = ci_evidence.ci_evidence(TASK, COMMIT, SHA, {'SPEC-001': 'v2'}, [{'gate': e['gate'], 'check': e['check']} for e in PLAN4],
                                   ['src/x.py'], [run()], 'external CI')
    assert made['refusal'] is None
    return made['records']


class Boom(BaseException):
    """A BaseException that is not an Exception (AC1)."""


class TASK167TheSharedValues(unittest.TestCase):
    """TASK-167 AC2: the private function that eval_inputs and the replay of decision records both call."""

    def test_it_gives_the_declared_mapping_the_values_and_the_plan_entries(self):
        sources = good_sources()
        declared, values, entries, refusal_ = eval_inputs._assemble(good_contract(), ['src/x.py'], sources)
        self.assertIsNone(refusal_)
        self.assertEqual(declared, {'intent_versions': {'SPEC-001': 'v2'}, 'retries': 1})
        self.assertEqual(entries, PLAN4)
        self.assertEqual(values['contract'], {'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False,
                                              'verification_plan': ['G0', 'G1', 'G2', 'G3']})
        self.assertEqual(values['changed_paths'], ['src/x.py'])
        self.assertEqual(set(values), {'contract', 'changed_paths', 'risk_rules', 'owner_kept_rules', 'articles',
                                       'default_profiles', 'requirement_profiles', 'evidence_comparison', 'delegation',
                                       'auto_accept', 'policy_version', 'level_version', 'ruleset_version'})
        self.assertIsNot(declared['intent_versions'], sources['intent_versions'])
        self.assertIsNot(values['articles'], sources['articles'])

    def test_its_values_are_the_values_of_eval_inputs(self):
        out = call()
        declared, values, _, _ = eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources())
        self.assertEqual((out['declared'], out['values']), (declared, values))

    def test_its_refusals_come_in_the_order_of_eval_inputs(self):
        path = POLICY_PATHS[0]
        cases = (
            (good_contract(), [path], good_sources(articles=None),
             ('policy_path', 'a changed path is a policy source: ' + path)),
            (good_contract(autonomy={}), ['src/x.py'], good_sources(articles=None),
             ('gap', 'open gaps: articles')),
            (good_contract(autonomy={}), ['src/x.py'], good_sources(risk_rules='x'),
             ('retries', 'autonomy has no budgets')),
            (good_contract(), ['src/x.py'], good_sources(risk_rules='x'), ('risk_rules', 'risk_rules is not a list')),
        )
        for contract, paths, sources, expected in cases:
            with self.subTest(expected[0]):
                self.assertEqual(eval_inputs._assemble(contract, paths, sources), (None, None, None, expected))
                self.assertEqual(refusal(call(contract=contract, changed_paths=paths, sources=sources)), expected)

    def test_the_completeness_check(self):
        """TASK-167 erratum E1.1: the private function that eval_inputs and the replay both call after derive_inputs."""
        whole = {'risk': 'low', 'evidence_profile': [], 'delegation_in_force': False}
        self.assertIsNone(eval_inputs._incomplete(whole, None))
        self.assertEqual(eval_inputs._incomplete(None, ValueError('x')), 'governor.derive_inputs refused the values: x')
        with self.assertRaises(KeyError):
            eval_inputs._incomplete(None, KeyError('y'))
        self.assertEqual(
            eval_inputs._incomplete({'risk': None, 'evidence_profile': None, 'delegation_in_force': None}, None),
            'governor.derive_inputs gives no decision: the risk cannot be derived; the evidence profile cannot be '
            'derived; the delegation is not a bool')


class AC1TheModule(unittest.TestCase):
    def setUp(self):
        self.source = (ROOT / 'src/aieos_bootstrap/eval_inputs.py').read_bytes().decode('utf-8')

    def test_public_names_are_exactly_one(self):
        tree = ast.parse(self.source)
        public = set()
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith('_'):
                public.add(node.name)
            elif isinstance(node, ast.Assign):
                public.update(t.id for t in node.targets if isinstance(t, ast.Name) and not t.id.startswith('_'))
        self.assertEqual(public, {'eval_inputs'})

    def test_the_public_attributes_of_the_module_are_the_function_and_the_three_imports(self):
        attrs = {n for n in dir(eval_inputs) if not n.startswith('_')}
        self.assertEqual(attrs, {'eval_inputs', 're', 'ci_evidence', 'governor'})

    def test_imports_and_forbidden_names(self):
        tree = ast.parse(self.source)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.update(node.module + '.' + a.name for a in node.names)
        self.assertEqual(imports, {'re', 'aieos_bootstrap.ci_evidence', 'aieos_bootstrap.governor'})
        calls = {n.func.id for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
        self.assertFalse(calls & {'open', 'exec', 'eval', 'compile', '__import__'})
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for bad in ('subprocess', 'system', 'environ', 'time', 'now'):
            self.assertNotIn(bad, names)

    def test_the_return_form(self):
        ok, bad = call(), call(task_id='x')
        self.assertEqual(set(ok), {'declared', 'values', 'ci_records', 'evidence', 'refusal'})
        self.assertEqual(set(bad), {'declared', 'values', 'ci_records', 'evidence', 'refusal'})
        self.assertIsNone(ok['refusal'])
        self.assertEqual((bad['declared'], bad['values'], bad['ci_records'], bad['evidence']), (None, None, [], None))
        self.assertEqual(set(bad['refusal']), {'reason', 'detail'})

    def test_every_argument_check_names_its_exact_detail(self):
        c = good_contract
        bad = [
            ('task_id is not TASK- and digits', dict(task_id='TASK-')), ('task_id is not TASK- and digits', dict(task_id=5)),
            ('evaluated_commit is not 40 lowercase hexadecimal characters', dict(evaluated_commit=COMMIT.upper())),
            ('evaluated_commit is not 40 lowercase hexadecimal characters', dict(evaluated_commit='a' * 39)),
            ('policy_ref is not 40 lowercase hexadecimal characters', dict(policy_ref='B' * 40)),
            ('policy_ref is not 40 lowercase hexadecimal characters', dict(policy_ref=None)),
            ('policy_ref equals evaluated_commit', dict(policy_ref=COMMIT)),
            ('contract is not a dict', dict(contract=[])), ('contract is not a dict', dict(contract=None)),
            ('contract has no traces_to that is a non-empty list of non-empty texts', dict(contract=c(traces_to=[]))),
            ('contract has no traces_to that is a non-empty list of non-empty texts', dict(contract=c(traces_to=['']))),
            ('contract has no risk of low, medium, high or critical', dict(contract=c(risk='severe'))),
            ('contract has no risk of low, medium, high or critical', dict(contract=c(risk=None))),
            ('contract has no owner_kept_act that is the text true or false', dict(contract=c(owner_kept_act=False))),
            ('contract has no owner_kept_act that is the text true or false', dict(contract=c(owner_kept_act=True))),
            ('contract has no owner_kept_act that is the text true or false', dict(contract=c(owner_kept_act='True'))),
            ('contract has no owner_kept_act that is the text true or false', dict(contract=c(owner_kept_act='yes'))),
            ('contract has no owner_kept_act that is the text true or false', dict(contract=c(owner_kept_act=''))),
            ('contract has no verification_plan that is a non-empty list', dict(contract=c(verification_plan=[]))),
            ('contract has no verification_plan that is a non-empty list', dict(contract=c(verification_plan='G0'))),
            ('contract has no autonomy with a budgets dict', dict(contract=c(autonomy=None))),
            ('contract has no autonomy with a budgets dict', dict(contract=c(autonomy={'budgets': 'x'}))),
            ('contract_sha256 is not 64 lowercase hexadecimal characters', dict(contract_sha256='A' * 64)),
            ('changed_paths is not a non-empty list of non-empty texts', dict(changed_paths=[])),
            ('changed_paths is not a non-empty list of non-empty texts', dict(changed_paths=['a', ''])),
            ('runs is not a list', dict(runs=None)),
            ('sources is not a dict with its twelve keys and at most levels and p_cred beside them', dict(sources=[])),
            ('log_payloads is not a list of dicts', dict(log_payloads=None)),
            ('log_payloads is not a list of dicts', dict(log_payloads=['x'])),
            ('recorder is not a non-empty text', dict(recorder='')), ('recorder is not a non-empty text', dict(recorder=None)),
        ]
        for want, changes in bad:
            out = call(**changes)
            self.assertEqual(refusal(out), ('argument', want), changes)
            self.assertEqual((out['declared'], out['values'], out['ci_records'], out['evidence']), (None, None, [], None), changes)

    def test_a_dict_subclass_whose_method_raises_gives_a_refusal(self):
        class Bad(dict):
            def get(self, *args):
                raise RuntimeError('own method')

        out = call(contract=Bad(good_contract()))
        self.assertEqual(refusal(out), ('argument', 'an argument could not be read: RuntimeError'))
        self.assertEqual((out['declared'], out['values'], out['ci_records'], out['evidence']), (None, None, [], None))

    def test_a_base_exception_passes_through(self):
        class Worse(dict):
            def get(self, *args):
                raise Boom()

        with self.assertRaises(Boom):
            call(contract=Worse(good_contract()))


class AC2TheGaps(unittest.TestCase):
    def test_with_every_source_in_form_the_module_goes_on(self):
        self.assertIsNone(call()['refusal'])

    def test_each_open_gap_gives_one_refusal_naming_exactly_it(self):
        for name in GAPS:
            out = call(sources=good_sources(**{name: None}))
            self.assertEqual(refusal(out), ('gap', 'open gaps: ' + name), name)
            self.assertEqual((out['declared'], out['values'], out['ci_records'], out['evidence']), (None, None, [], None), name)

    def test_several_open_gaps_are_named_in_the_list_order(self):
        out = call(sources=good_sources(risk_rules=None, owner_kept_rules=None, evidence_comparison=None))
        self.assertEqual(refusal(out), ('gap', 'open gaps: owner_kept_rules, evidence_comparison, risk_rules'))
        out = call(sources={k: None for k in GAPS})
        self.assertEqual(refusal(out), ('gap', 'open gaps: ' + ', '.join(GAPS)))

    def test_a_missing_key_and_an_extra_key_are_arguments(self):
        want = ('argument', 'sources is not a dict with its twelve keys and at most levels and p_cred beside them')
        s = good_sources()
        del s['delegation']
        self.assertEqual(refusal(call(sources=s)), want)
        s = good_sources()
        s['extra'] = 1
        self.assertEqual(refusal(call(sources=s)), want)

    def test_the_docstring_says_that_no_value_is_typed_and_fixtures_are_not_policy(self):
        doc = ' '.join(eval_inputs.__doc__.split())
        self.assertIn('no value is typed into the module', doc)
        self.assertIn('fixture values in the tests are not policy', doc)

    def test_a_gap_is_never_filled(self):
        ok = call()
        self.assertIsNotNone(ok['values'])
        for name in GAPS:
            self.assertIsNone(call(sources=good_sources(**{name: None}))['values'], name)


class AC3TheSourcesThatHaveReaders(unittest.TestCase):
    def test_retries_in_form(self):
        for text, want in (('0', 0), ('3', 3), ('100', 100)):
            c = good_contract()
            c['autonomy']['budgets']['retries'] = text
            self.assertEqual(call(contract=c)['declared']['retries'], want)

    def test_retries_out_of_form(self):
        form = 'retries is not one to three decimal digits without sign, space or leading zero'
        for text in ('-1', '+3', ' 3', '3 ', '03', '', 'three', '3.0', '1000'):
            c = good_contract()
            c['autonomy']['budgets']['retries'] = text
            self.assertEqual(refusal(call(contract=c)), ('retries', form), repr(text))
        c = good_contract()
        c['autonomy']['budgets']['retries'] = '101'
        self.assertEqual(refusal(call(contract=c)), ('retries', 'retries is above 100'))
        c = good_contract()
        c['autonomy']['budgets']['retries'] = 3
        self.assertEqual(refusal(call(contract=c)), ('retries', 'retries is not a text'))
        c = good_contract()
        del c['autonomy']['budgets']['retries']
        self.assertEqual(refusal(call(contract=c)), ('retries', 'budgets has no retries'))

    def test_the_gate_ids_are_the_entries_gate_values_in_order(self):
        out = call()
        self.assertEqual(out['values']['contract']['verification_plan'], ['G0', 'G1', 'G2', 'G3'])
        c = good_contract(verification_plan=[{'gate': 'G2', 'check': 'lint'}, {'gate': 'G0', 'check': 'scope'}])
        self.assertEqual(call(contract=c)['values']['contract']['verification_plan'], ['G2', 'G0'])

    def test_the_review_entry_with_args_is_accepted(self):
        self.assertIn({'gate': 'G3', 'check': 'review', 'args': ['AC1', 'AC2']}, good_contract()['verification_plan'])
        self.assertIsNone(call()['refusal'])

    def test_plan_entries_out_of_form(self):
        cases = (('a verification_plan entry is not a dict', ['G0']),
                 ('a verification_plan entry has no text gate', [{'check': 'scope'}]),
                 ('a verification_plan entry has no text gate', [{'gate': 3, 'check': 'scope'}]),
                 ('a verification_plan entry has no text gate', [{'gate': '', 'check': 'scope'}]),
                 ('a verification_plan entry has a gate that is not G and digits', [{'gate': 'g1', 'check': 'build'}]),
                 ('a verification_plan entry has a gate that is not G and digits', [{'gate': 'G', 'check': 'build'}]))
        for want, plan in cases:
            self.assertEqual(refusal(call(contract=good_contract(verification_plan=plan))), ('plan', want), plan)

    def test_risk_rules_in_the_governors_form_are_passed_on_unchanged_as_copies(self):
        rules = [{'match': ['src/**'], 'class': 'medium'}]
        s = good_sources(risk_rules=rules)
        out = call(sources=s)
        self.assertEqual(out['values']['risk_rules'], rules)
        self.assertIsNot(out['values']['risk_rules'], rules)
        self.assertIsNot(out['values']['risk_rules'][0], rules[0])
        self.assertIsNot(out['values']['risk_rules'][0]['match'], rules[0]['match'])

    def test_risk_rules_out_of_form(self):
        m = 'a risk rule has a match that is not a non-empty list of non-empty texts'
        k = 'a risk rule has a class that is not one of low, medium, high or critical'
        e = 'a risk rule is not a dict with exactly the keys match and class'
        cases = ((m, [{'match': [], 'class': None}]), (m, [{'match': [], 'class': 'low'}]), (m, [{'match': 'src/**', 'class': 'low'}]),
                 (m, [{'match': ['src/**', 3], 'class': 'low'}]), (k, [{'match': ['src/**'], 'class': None}]),
                 (k, [{'match': ['src/**'], 'class': 'severe'}]), (e, [{'match': ['src/**'], 'class': 'low', 'id': 'R1'}]),
                 (e, [{'match': ['src/**']}]), (e, [['src/**', 'low']]), ('risk_rules is not a list', {'match': ['a'], 'class': 'low'}))
        for want, rules in cases:
            self.assertEqual(refusal(call(sources=good_sources(risk_rules=rules))), ('risk_rules', want), rules)

    def test_policy_version_is_a_non_empty_text(self):
        self.assertEqual(call(sources=good_sources(policy_version='v5'))['values']['policy_version'], 'v5')
        for bad in ('', 5, ['v5'], True):
            self.assertEqual(refusal(call(sources=good_sources(policy_version=bad))),
                             ('argument', 'policy_version is not a non-empty text'), bad)

    def test_a_missing_budgets_key_is_a_retries_refusal_and_other_forms_stay_argument(self):
        # AC3 names a missing budgets key under reason retries; the objective's general rule keeps the wrong forms as argument (D-6847).
        c = good_contract()
        del c['autonomy']['budgets']
        self.assertEqual(refusal(call(contract=c)), ('retries', 'autonomy has no budgets'))
        detail = 'contract has no autonomy with a budgets dict'
        self.assertEqual(refusal(call(contract=good_contract(autonomy='x'))), ('argument', detail))
        self.assertEqual(refusal(call(contract=good_contract(autonomy={'budgets': ['retries']}))), ('argument', detail))
        self.assertEqual(refusal(call(contract=good_contract(autonomy={'budgets': None}))), ('argument', detail))

    def test_requirement_profiles_must_be_a_list_whose_dict_entries_have_a_text_id(self):
        # governor.py :614-:618 adds an entry only when its id is in the traced requirements, so a non-text id would silently drop its evidence.
        add = [{'dimension': 'security', 'evidence_types': ['review']}]
        for bad in (5, 'x', {}, {'id': 'SPEC-001', 'add': add}):
            self.assertEqual(refusal(call(sources=good_sources(requirement_profiles=bad))),
                             ('argument', 'requirement_profiles is not a list'), bad)
        for bad_id in (5, 1.5, True, ['SPEC-001'], '', '\ud800'):
            reqs = [{'id': bad_id, 'add': add}]
            self.assertEqual(refusal(call(sources=good_sources(requirement_profiles=reqs))),
                             ('argument', 'a requirement profile has no text id'), bad_id)
        self.assertEqual(refusal(call(sources=good_sources(requirement_profiles=[{'add': add}]))),
                         ('argument', 'a requirement profile has no text id'))
        self.assertIsNone(call(sources=good_sources(requirement_profiles=[]))['refusal'])
        # a non-dict entry or a dict with other keys stays with governor.derive_inputs, which raises: reason incomplete
        out = call(sources=good_sources(requirement_profiles=[5]))
        self.assertEqual(refusal(out), ('incomplete', 'governor.derive_inputs refused the values: a requirement profile is not {id, add}'))

    def test_text_that_utf8_cannot_encode_is_refused_like_governor_does(self):
        surrogate = 'v\ud800'
        for name in ('policy_version', 'level_version', 'ruleset_version'):
            self.assertEqual(refusal(call(sources=good_sources(**{name: surrogate}))),
                             ('argument', name + ' is not a non-empty text'), name)
        rules = [{'match': ['docs/**', 'a\ud800'], 'class': 'low'}]
        self.assertEqual(refusal(call(sources=good_sources(risk_rules=rules))),
                         ('risk_rules', 'a risk rule has a match that is not a non-empty list of non-empty texts'))
        self.assertEqual(refusal(call(contract=good_contract(traces_to=['SPEC-001', '\ud800']))),
                         ('argument', 'contract has no traces_to that is a non-empty list of non-empty texts'))
        self.assertEqual(refusal(call(recorder='r\ud800')), ('argument', 'recorder is not a non-empty text'))

    def test_level_and_ruleset_versions_are_non_empty_texts(self):
        # governor.py :191-:193 needs a non-empty text for each of the three versions.
        for name in ('level_version', 'ruleset_version'):
            self.assertEqual(call(sources=good_sources(**{name: 'v7'}))['values'][name], 'v7')
            for bad in ('', 5, ['v1'], True):
                self.assertEqual(refusal(call(sources=good_sources(**{name: bad}))),
                                 ('argument', name + ' is not a non-empty text'), (name, bad))

    def test_owner_kept_rules_form(self):
        detail = 'owner_kept_rules is not a list of dicts whose match is a non-empty list of non-empty texts'
        self.assertIsNone(call(sources=good_sources(owner_kept_rules=[]))['refusal'])
        for bad in ('x', {}, 5, [5], ['x'], [{'id': 'A'}], [{'match': []}], [{'match': 'a'}],
                    [{'match': ['a', '']}], [{'match': ['a']}, 3]):
            self.assertEqual(refusal(call(sources=good_sources(owner_kept_rules=bad))), ('argument', detail), bad)

    def test_evidence_comparison_form(self):
        detail = 'evidence_comparison is not a dict with exactly the key weakens and a bool value'
        for ok in ({'weakens': False}, {'weakens': True}):
            self.assertIsNone(call(sources=good_sources(evidence_comparison=ok))['refusal'], ok)
        for bad in ({}, {'weakens': 'no'}, {'weakens': 0}, {'weakens': None}, {'weakens': False, 'x': 1}, [], 'x', 3):
            self.assertEqual(refusal(call(sources=good_sources(evidence_comparison=bad))), ('argument', detail), bad)

    def test_auto_accept_form(self):
        detail = 'auto_accept is not a dict'
        self.assertIsNone(call(sources=good_sources(auto_accept={'low': True}))['refusal'])
        for bad in ([], 'x', 3, True):
            self.assertEqual(refusal(call(sources=good_sources(auto_accept=bad))), ('argument', detail), bad)

    def test_a_source_that_is_not_plain_data_is_refused(self):
        out = call(sources=good_sources(articles={'x'}))
        self.assertEqual(refusal(out), ('argument', 'a source or a plan entry is not plain data: not plain data'))
        out = call(sources=good_sources(articles=[{1: 'x'}]))
        self.assertEqual(refusal(out), ('argument', 'a source or a plan entry is not plain data: a key is not a text'))


class AC4ThePolicyPaths(unittest.TestCase):
    def test_each_of_the_four_policy_source_files_is_refused(self):
        for path in POLICY_PATHS:
            out = call(changed_paths=['src/x.py', path])
            self.assertEqual(refusal(out), ('policy_path', 'a changed path is a policy source: ' + path), path)

    def test_paths_that_only_contain_a_policy_path_or_differ_in_case_are_not_refused(self):
        for path in ('docs/pre-genesis/constitution.md.bak', 'other/docs/pre-genesis/constitution.md',
                     'DOCS/PRE-GENESIS/constitution.md', 'docs/specs/risk-rules-gov-aieos.md/x'):
            self.assertIsNone(call(changed_paths=['src/x.py', path])['refusal'], path)

    def test_the_policy_ref_is_carried_in_the_evidence(self):
        self.assertEqual(call()['evidence']['policy_ref'], POLICY_REF)
        self.assertEqual(call(policy_ref='c' * 40)['evidence']['policy_ref'], 'c' * 40)

    def test_the_policy_path_is_checked_before_the_gaps(self):
        out = call(changed_paths=[POLICY_PATHS[0]], sources=good_sources(delegation=None))
        self.assertEqual(refusal(out)[0], 'policy_path')

    def test_the_policy_file_of_task_153_is_refused_as_a_fifth_policy_path(self):
        path = 'docs/specs/evaluation-policy-gov-aieos.md'
        out = call(changed_paths=['src/x.py', path])
        self.assertEqual(refusal(out), ('policy_path', 'a changed path is a policy source: ' + path))
        self.assertEqual(tuple(eval_inputs._POLICY_PATHS), tuple(POLICY_PATHS) + (path,))


class AC5TheCiRecords(unittest.TestCase):
    def test_the_records_equal_what_ci_evidence_gives_and_g3_has_none(self):
        out = call()
        self.assertEqual(out['ci_records'], ci_records())
        self.assertEqual(sorted(r['gate'] for r in out['ci_records']), ['G0', 'G1', 'G2'])
        self.assertEqual(out['evidence']['ci']['head_sha'], COMMIT)
        self.assertEqual([r['run_id'] for r in out['evidence']['ci']['runs']], [100])

    def test_ci_evidence_is_called_once_with_a_fresh_copy_of_the_intent_versions(self):
        seen = []

        def capture(task_id, commit, contract_sha256, intent_versions, plan, changed_paths, runs, recorder):
            seen.append((intent_versions, plan, changed_paths))
            return {'records': [], 'uncovered': [], 'evidence': {'head_sha': commit}, 'refusal': None}

        s = untyped_sources()
        with mock.patch.object(eval_inputs.ci_evidence, 'ci_evidence', capture):
            out = call(sources=s)
        self.assertIsNone(out['refusal'])
        self.assertEqual(len(seen), 1)
        self.assertEqual(seen[0][0], {'SPEC-001': 'v2'})
        self.assertIsNot(seen[0][0], s['intent_versions'])
        self.assertEqual(seen[0][1], PLAN4)

    def test_a_refusal_of_ci_evidence_is_passed_on(self):
        cases = ((dict(changed_paths=['src/x.py', '.github/x']), 'path', 'a changed path is under .github: .github/x'),
                 (dict(runs=[]), 'run', 'no eligible run'),
                 (dict(runs=[run(log=MAIN_LOG)]), 'detect', 'the detect step says no task'))
        for changes, reason, detail in cases:
            out = call(**changes)
            self.assertEqual(refusal(out), ('ci', 'ci_evidence refused: %s: %s' % (reason, detail)), changes)
            self.assertEqual((out['declared'], out['values'], out['ci_records'], out['evidence']), (None, None, [], None))

    def test_the_uncovered_entries_are_carried_in_the_evidence_as_a_fresh_copy(self):
        out = call()
        self.assertEqual([(e['gate'], e['check']) for e in out['evidence']['uncovered']], [('G3', 'review')])
        given = [{'gate': 'G3', 'check': 'review', 'detail': 'not run by CI'}]

        def capture(task_id, commit, contract_sha256, intent_versions, plan, changed_paths, runs, recorder):
            return {'records': [], 'uncovered': given, 'evidence': {'head_sha': commit}, 'refusal': None}

        with mock.patch.object(eval_inputs.ci_evidence, 'ci_evidence', capture):
            out = call(sources=untyped_sources())
        self.assertEqual(out['evidence']['uncovered'], given)
        self.assertIsNot(out['evidence']['uncovered'], given)
        self.assertIsNot(out['evidence']['uncovered'][0], given[0])

    def test_an_intent_versions_that_ci_evidence_refuses_is_a_ci_refusal(self):
        out = call(sources=good_sources(intent_versions={'SPEC-001': 'two'}))
        self.assertEqual(refusal(out)[0], 'ci')


class AC6TheGuardAgainstTheLog(unittest.TestCase):
    def test_with_an_empty_log_every_record_is_to_append(self):
        out = call()
        self.assertEqual(out['ci_records'], ci_records())
        self.assertEqual(out['evidence']['already_in_log'], [])

    def test_a_payload_equal_to_a_record_is_not_returned_again(self):
        records = ci_records()
        out = call(log_payloads=[copy.deepcopy(records[0])])
        self.assertIsNone(out['refusal'])
        self.assertEqual(out['ci_records'], records[1:])
        self.assertEqual(out['evidence']['already_in_log'], [records[0]['record_id']])

    def test_every_record_in_the_log_gives_no_record_to_append(self):
        records = ci_records()
        out = call(log_payloads=copy.deepcopy(records))
        self.assertEqual(out['ci_records'], [])
        self.assertEqual(out['evidence']['already_in_log'], [r['record_id'] for r in records])

    def test_the_same_record_id_with_other_content_is_a_conflict(self):
        records = ci_records()
        other = copy.deepcopy(records[0])
        other['outcome'] = 'fail' if other['outcome'] == 'pass' else 'pass'
        out = call(log_payloads=[other])
        self.assertEqual(refusal(out), ('conflict', 'the log holds another record under the record_id ' + records[0]['record_id']))
        self.assertEqual((out['declared'], out['values'], out['ci_records'], out['evidence']), (None, None, [], None))

    def test_check_all_then_append_one_equal_and_one_differing_payload(self):
        records = ci_records()
        other = copy.deepcopy(records[1])
        other['recorder'] = 'another recorder'
        out = call(log_payloads=[copy.deepcopy(records[0]), other])
        self.assertEqual(refusal(out)[0], 'conflict')
        self.assertEqual(out['ci_records'], [])

    def test_the_module_appends_nothing_and_calls_no_writer(self):
        names = {n.id for n in ast.walk(ast.parse((ROOT / 'src/aieos_bootstrap/eval_inputs.py').read_text(encoding='utf-8')))
                 if isinstance(n, ast.Name)}
        self.assertFalse(names & {'writer', 'append_event', 'append'})

    def test_payloads_without_a_record_id_are_ignored(self):
        self.assertIsNone(call(log_payloads=[{'x': 1}])['refusal'])

    def test_a_ci_fetch_record_in_the_log_changes_nothing(self):
        """TASK-200: a ci_fetch record that aieos evaluate appended, of a refused or a read answer, changes no part of
        the answer."""
        run_value = {'id': 1, 'head_sha': COMMIT, 'head_branch': 'task/' + TASK, 'event': 'push',
                     'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed',
                     'conclusion': 'success'}
        jobs = [{'id': 2, 'name': 'checks', 'conclusion': 'success',
                 'steps': [{'number': 3, 'name': 'a step', 'conclusion': 'success'}]}]
        for value in ({'run_id': '1', 'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None},
                      {'run_id': '1', 'result': 'read', 'reason': None, 'run': run_value, 'jobs': jobs}):
            fetched = {'record_id': 'ci-fetch-1-' + '0' * 64, 'fact_kind': 'observation',
                       'source_class': 'deterministic_tool_local', 'recorder': 'external CI', 'subject': TASK,
                       'evidence_type': 'ci_fetch', 'ci_fetch': value}
            self.assertEqual(call(log_payloads=[fetched]), call(), value['result'])


class AC7TheResultAndTheCompleteness(unittest.TestCase):
    def test_the_declared_and_the_values_have_the_forms_of_evaluate_task(self):
        out = call()
        self.assertEqual(out['declared'], {'intent_versions': {'SPEC-001': 'v2'}, 'retries': 1})
        self.assertEqual(set(out['values']), governor.VALUE_KEYS)
        self.assertEqual(set(out['values']['contract']), governor.CONTRACT_KEYS)
        self.assertIs(out['values']['contract']['owner_kept_act'], False)
        self.assertEqual(out['values']['changed_paths'], ['src/x.py'])
        inp = governor.derive_inputs(copy.deepcopy(out['values']))
        self.assertEqual(inp['risk'], 'medium')
        self.assertEqual(set(out['evidence']), {'policy_ref', 'evaluated_commit', 'contract_sha256', 'ci', 'uncovered',
                                                 'already_in_log', 'gaps'})
        self.assertEqual(out['evidence']['gaps'], [])

    def test_the_owner_kept_act_text_true_gives_true(self):
        out = call(contract=good_contract(owner_kept_act='true'))
        self.assertIs(out['values']['contract']['owner_kept_act'], True)

    def test_a_risk_that_cannot_be_derived_is_incomplete(self):
        out = call(sources=good_sources(risk_rules=[{'match': ['docs/**'], 'class': 'low'}]))
        self.assertEqual(refusal(out), ('incomplete', 'governor.derive_inputs gives no decision: the risk cannot be derived; '
                                                      'the evidence profile cannot be derived'))

    def test_an_evidence_profile_that_cannot_be_derived_is_incomplete(self):
        out = call(sources=good_sources(default_profiles={}))
        self.assertEqual(refusal(out), ('incomplete', 'governor.derive_inputs gives no decision: the evidence profile cannot be derived'))

    def test_a_delegation_that_is_not_a_bool_is_incomplete(self):
        out = call(sources=good_sources(delegation='yes'))
        self.assertEqual(refusal(out), ('incomplete', 'governor.derive_inputs gives no decision: the delegation is not a bool'))

    def test_values_that_derive_inputs_refuses_are_incomplete(self):
        out = call(sources=good_sources(articles=[{'id': 'X'}]))
        self.assertEqual(refusal(out), ('incomplete', 'governor.derive_inputs refused the values: an article is not {id, scope, evidence_required}'))

    def test_no_argument_is_changed_and_nothing_returned_aliases_one(self):
        args = kw(log_payloads=[copy.deepcopy(ci_records()[0])])
        before = copy.deepcopy(args)
        out = eval_inputs.eval_inputs(**args)
        self.assertEqual(args, before)
        self.assertIsNone(out['refusal'])
        s = args['sources']
        self.assertIsNot(out['declared']['intent_versions'], s['intent_versions'])
        for name in ('owner_kept_rules', 'articles', 'default_profiles', 'requirement_profiles', 'evidence_comparison', 'auto_accept'):
            self.assertEqual(out['values'][name], s[name])
            self.assertIsNot(out['values'][name], s[name], name)
        self.assertIsNot(out['values']['articles'][0], s['articles'][0])
        self.assertIsNot(out['values']['articles'][0]['scope'], s['articles'][0]['scope'])
        self.assertIsNot(out['values']['changed_paths'], args['changed_paths'])
        self.assertIsNot(out['values']['contract']['traces_to'], args['contract']['traces_to'])
        for r in out['ci_records']:
            self.assertIsNot(r['intent_versions'], s['intent_versions'])

    def test_equal_arguments_give_equal_results(self):
        self.assertEqual(call(), call())
        self.assertEqual(call(sources=good_sources(delegation=None)), call(sources=good_sources(delegation=None)))


# TASK-165: the build and lint records of the derived evidence profile.
BUILD_ID = 'e12bc12cd9863eb9d180ffefbe0a6b95bccc48d754b4af596a7b9dc5737cf894'
LINT_ID = 'e9aca1088559f188daac4a112337f6eb1983ec1e40b1ea6eeaec179b1a170aea'
DELIVERY_BUILD_ID = 'e29cc5f7635325bf0cfb7399d33ebbd4ca273f04a430b50ca3494d0de2d7ed9a'
CONSTITUTION = [
    "SEC-001 secret scan (tip tree; every commit's message, file names and added lines)",
    "SEC-002 pattern rules (every commit's added lines)", 'OPS-002 owner-kept paths', 'INV-010 replay',
    'deterministic_rule (INV-001, INV-002, INV-004)', 'OPS-003 pattern rules',
    'static_security_analysis (bandit, every package pinned by version and hash)']
LOW_PLAN = [{'gate': 'G0', 'check': 'scope'}, {'gate': 'G1', 'check': 'build'}, {'gate': 'G2', 'check': 'lint'},
            {'gate': 'G3', 'check': 'constitution', 'args': ['AC1', 'AC2']}]


def typed_sources(**changes):
    """good_sources with a medium default profile of functional build and lint; fixture values, not policy."""
    profile = [{'dimension': 'functional', 'evidence_types': ['build', 'lint']}]
    return good_sources(default_profiles={'medium': profile, 'critical': copy.deepcopy(profile)}, **changes)


def type_part(out):
    return [(r['record_id'], r['evidence_type'], r['dimension'], r['outcome']) for r in out['ci_records']
            if 'evidence_type' in r]


def low_call(conclusion='success'):
    steps = [step(n, conclusion if n == 'G1 build' else 'success') for n in MAPPED + CONSTITUTION]
    sources = good_sources(
        default_profiles={'low': [{'dimension': 'functional', 'evidence_types': ['build', 'lint']}]},
        requirement_profiles=[], risk_rules=[{'match': ['docs/**'], 'class': 'low'}],
        articles=[{'id': 'GOV-004', 'scope': ['**'], 'evidence_required': ['human_review']},
                  {'id': 'SEC-002', 'scope': ['**'], 'evidence_required': ['ai_review']}])
    return call(contract=good_contract(verification_plan=copy.deepcopy(LOW_PLAN)), sources=sources,
                changed_paths=['docs/Deferred/a.md'], runs=[run(conclusion=conclusion, steps=steps)])


def decide(out):
    request = {'task_id': TASK, 'task_content_hash': 'c' * 64, 'evaluated_commit': COMMIT,
               'intent_versions': {'SPEC-001': 'v2'}, 'task_state': 'VERIFYING',
               'changed_paths': ['docs/Deferred/a.md'], 'retry_count': {'used': 0, 'limit': 1}}
    return governor.evaluate(request, governor.derive_inputs(copy.deepcopy(out['values'])), out['ci_records'])


class TASK165TheTypedRecords(unittest.TestCase):
    def test_a_profile_with_build_and_lint_gives_the_two_records(self):
        out = call(sources=typed_sources())
        self.assertIsNone(out['refusal'])
        self.assertEqual(out['ci_records'][:3], ci_records())
        self.assertEqual(type_part(out), [(BUILD_ID, 'build', 'functional', 'pass'),
                                          (LINT_ID, 'lint', 'functional', 'pass')])

    def test_a_requirement_profile_gives_its_own_dimension(self):
        adds = [{'id': 'SPEC-001', 'add': [{'dimension': 'delivery', 'evidence_types': ['build']}]}]
        out = call(sources=good_sources(requirement_profiles=adds))
        self.assertIsNone(out['refusal'])
        self.assertEqual(type_part(out), [(DELIVERY_BUILD_ID, 'build', 'delivery', 'pass')])

    def test_a_profile_without_build_or_lint_gives_the_gate_records_only(self):
        self.assertEqual(call(sources=untyped_sources())['ci_records'], ci_records())

    def test_a_type_record_passes_the_guard_against_the_log(self):
        made = call(sources=typed_sources())['ci_records']
        self.assertEqual(len(made), 5)
        out = call(sources=typed_sources(), log_payloads=[copy.deepcopy(made[3])])
        self.assertEqual(out['evidence']['already_in_log'], [BUILD_ID])
        self.assertEqual([r['record_id'] for r in out['ci_records']],
                         [r['record_id'] for r in made if r['record_id'] != BUILD_ID])
        other = copy.deepcopy(made[3])
        other['outcome'] = 'fail'
        out = call(sources=typed_sources(), log_payloads=[other])
        self.assertEqual(refusal(out), ('conflict', 'the log holds another record under the record_id ' + BUILD_ID))

    def test_the_refusals_of_the_derivation_keep_their_place(self):
        bad = good_sources(articles=[{'id': 'X'}])
        self.assertEqual(refusal(call(sources=bad, runs=[]))[0], 'ci')
        for error in (ValueError('v'), RuntimeError('r')):
            with mock.patch.object(eval_inputs.governor, 'derive_inputs', mock.Mock(side_effect=error)):
                self.assertEqual(refusal(call(runs=[]))[0], 'ci')
                record = ci_records()[0]
                record['recorder'] = 'another recorder'
                self.assertEqual(refusal(call(log_payloads=[record]))[0], 'conflict')
                want = (('incomplete', 'governor.derive_inputs refused the values: v') if isinstance(error, ValueError)
                        else ('argument', 'an argument could not be read: RuntimeError'))
                self.assertEqual(refusal(call()), want)

    def test_without_a_pair_the_call_has_the_eight_arguments(self):
        seen = []

        def eight(task_id, commit, contract_sha256, intent_versions, plan, changed_paths, runs, recorder):
            seen.append(recorder)
            return {'records': [], 'uncovered': [], 'evidence': {'head_sha': commit}, 'refusal': None}

        with mock.patch.object(eval_inputs.ci_evidence, 'ci_evidence', eight):
            self.assertIsNone(call(sources=untyped_sources())['refusal'])
        self.assertEqual(seen, ['external CI'])

    def test_with_pairs_the_call_names_them(self):
        seen = []

        def with_typed(task_id, commit, contract_sha256, intent_versions, plan, changed_paths, runs, recorder,
                       typed=None):
            seen.append(typed)
            return {'records': [], 'uncovered': [], 'evidence': {'head_sha': commit}, 'refusal': None}

        with mock.patch.object(eval_inputs.ci_evidence, 'ci_evidence', with_typed):
            self.assertIsNone(call(sources=typed_sources())['refusal'])
        self.assertEqual(seen, [[{'dimension': 'functional', 'evidence_type': 'build'},
                                 {'dimension': 'functional', 'evidence_type': 'lint'},
                                 {'dimension': 'security', 'evidence_type': 'static_security_analysis'}]])

    def test_a_run_made_low_plan_misses_only_the_article_reviews(self):
        out = low_call()
        self.assertIsNone(out['refusal'])
        decision = decide(out)
        self.assertEqual((decision['missing_gates'], decision['failed_gates']), ([], []))
        self.assertEqual((decision['decision'], decision['table_row']), ('INSUFFICIENT_EVIDENCE', 3))
        self.assertEqual(decision['profile_used'], [
            {'dimension': 'functional', 'required': ['build', 'lint'], 'satisfied_by': sorted([BUILD_ID, LINT_ID]),
             'missing_types': []},
            {'dimension': 'GOV-004', 'required': ['human_review'], 'satisfied_by': [],
             'missing_types': ['human_review']},
            {'dimension': 'SEC-002', 'required': ['ai_review'], 'satisfied_by': [], 'missing_types': ['ai_review']}])

    def test_a_failed_build_step_gives_a_fail_record_and_rework(self):
        out = low_call('failure')
        self.assertIsNone(out['refusal'])
        self.assertIn((BUILD_ID, 'build', 'functional', 'fail'), type_part(out))
        decision = decide(out)
        self.assertEqual((decision['decision'], decision['table_row']), ('NEEDS_REWORK', 2))


class TASK342TheTypesAndTheGates(unittest.TestCase):
    """TASK-342 AC5: the types kept are those of the CI records; a plan check named as a type stays uncovered."""

    def test_the_kept_types_are_build_lint_and_the_keys_of_the_map(self):
        self.assertEqual(eval_inputs._TYPED, ('build', 'lint') + tuple(gate_records._TYPE_STEPS))

    def test_a_plan_check_named_unit_test_stays_uncovered_and_the_type_record_is_made(self):
        plan = copy.deepcopy(PLAN4)
        plan[2]['check'] = 'unit_test'
        stamp = 'checks\tunit_test\t2026-11-20T17:12:04.0000000Z '
        log = BRANCH_LOG + ''.join(stamp + m + '\n' for m in ('##[endgroup]', 'Ran 4 tests in 0.001s', '', 'OK'))
        out = call(contract=good_contract(verification_plan=plan),
                   runs=[run(steps=[step(n) for n in MAPPED + ['unit_test']], log=log)])
        self.assertIsNone(out['refusal'])
        self.assertIn({'gate': 'G2', 'check': 'unit_test', 'detail': 'no CI step is evidence of this check'},
                      out['evidence']['uncovered'])
        self.assertEqual([(r['evidence_type'], r['dimension']) for r in out['ci_records'] if 'evidence_type' in r],
                         [('unit_test', 'functional')])


class TASK365TheLevelsSource(unittest.TestCase):
    LEVELS = {'low': {'level': 'L1'}}

    def test_the_values_hold_levels_only_when_the_sources_do(self):
        without = eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources())[1]
        self.assertNotIn('levels', without)
        with_key = eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources(levels=self.LEVELS))[1]
        self.assertEqual(with_key, dict(without, levels=self.LEVELS))
        self.assertNotIn('status', with_key)

    def test_the_call_takes_the_key_and_refuses_another_key_or_form(self):
        out = call(sources=good_sources(levels=self.LEVELS))
        self.assertIsNone(refusal(out))
        self.assertEqual(out['values']['levels'], self.LEVELS)
        self.assertNotIn('levels', call()['values'])
        self.assertEqual(refusal(call(sources=good_sources(levels=None))), ('argument', 'levels is not a dict'))
        self.assertEqual(refusal(call(sources=good_sources(status={})))[0], 'argument')


class ThePCredStatus(unittest.TestCase):
    def test_the_inputs_give_the_status_only_from_the_source(self):
        levels, p_cred = {'low': 'L1'}, {'result': 'PASS', 'record': 'x'}
        both = eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources(levels=levels, p_cred=p_cred))
        self.assertEqual(both[1]['status'], {'P-CRED': 'PASS'})
        for more in ({}, {'levels': levels}):
            self.assertNotIn('status', eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources(**more))[1])
        for bad in ({'p_cred': p_cred}, {'levels': levels, 'p_cred': 'PASS'},
                    {'levels': levels, 'p_cred': {'result': 'FAIL'}}):
            refused = eval_inputs._assemble(good_contract(), ['src/x.py'], good_sources(**bad))[3]
            self.assertEqual(refused, ('argument', 'p_cred is not a PASS beside levels'), bad)


DRAFTS = ['docs/proposals/INT-007-%s.md' % part for part in ('requirement', 'specifications', 'tasks')]


def drafting_call(text, drop=(), fail=(), paths=DRAFTS):
    """The inputs of a drafting contract's text, with the critical profile of the assurance model as fixture values."""
    tests = ['unit_test', 'integration_test', 'property_test']
    stamp = 'checks\t%s\t2026-11-20T17:12:04.0000000Z %s\n'
    said = ('##[endgroup]', 'Ran 4 tests in 0.001s', '', 'OK')
    log = BRANCH_LOG + ''.join(stamp % (name, message) for name in tests for message in said)
    steps = [step(n, 'failure' if n in fail else 'success') for n in MAPPED + CONSTITUTION + tests if n not in drop]
    sources = good_sources(
        default_profiles={'critical': [
            {'dimension': 'functional', 'evidence_types': tests},
            {'dimension': 'architecture',
             'evidence_types': ['deterministic_rule', 'ai_review (cross-model)', 'human_review']},
            {'dimension': 'security', 'evidence_types': ['static_security_analysis']}]},
        requirement_profiles=[],
        articles=[{'id': 'GOV-004', 'scope': ['**'], 'evidence_required': ['human_review']},
                  {'id': 'SEC-002', 'scope': ['**'], 'evidence_required': ['ai_review']}])
    return call(contract=base_inputs._parse_contract_text(text), sources=sources, changed_paths=list(paths),
                runs=[run(conclusion='failure' if fail else 'success', steps=steps, log=log)])


def drafting_decision(out, reviewed=True, paths=DRAFTS):
    """The governor's decision; reviewed: with one passing review for each review entry of the profile."""
    derived = governor.derive_inputs(copy.deepcopy(out['values']))
    entries = []
    for item in derived['evidence_profile'] if reviewed else ():
        one = {'dimension': item['dimension'], 'commit': COMMIT, 'outcome': 'pass', 'decision_ref': 'D-1'}
        for kind in item['evidence_types']:
            if kind.startswith('ai_review'):
                entries.append(dict(one, evidence_type='other_model_review',
                                    models={'reviewer': 'a', 'implementer': 'b'}))
            if kind in ('human_review', 'ai_review (cross-model)'):
                entries.append(dict(one, evidence_type='decision_agent_review', basis='read', stands_for=kind))
    records = list(out['ci_records'])
    if reviewed:
        records += evaluation_intake.read_reviews(json.dumps(entries), TASK, COMMIT, derived['evidence_profile'],
                                                  {'SPEC-001': 'v2'}, 'aieos evaluate')['records']
    request = {'task_id': TASK, 'task_content_hash': 'c' * 64, 'evaluated_commit': COMMIT,
               'intent_versions': {'SPEC-001': 'v2'}, 'task_state': 'VERIFYING', 'changed_paths': list(paths),
               'retry_count': {'used': 0, 'limit': 1}}
    return governor.evaluate(request, derived, records)


def missing(decision):
    return sorted({kind for item in decision['profile_used'] for kind in item['missing_types']})


class TASK375TheDraftingPlan(unittest.TestCase):
    """The contract that aieos run writes for a drafting task can get every gate and every evidence entry (row A108)."""

    TEXT = launcher._run_contract('drafting', TASK, 'b' * 40, 'INT-007', (), 'false', (('SPEC-001', 'v2'),))

    def test_the_gates_pass_and_only_the_reviews_are_missing(self):
        out = drafting_call(self.TEXT)
        self.assertIsNone(out['refusal'])
        self.assertEqual(out['evidence']['uncovered'], [])
        got = drafting_decision(out, reviewed=False)
        self.assertEqual((got['decision'], got['missing_gates'], got['failed_gates']),
                         ('INSUFFICIENT_EVIDENCE', [], []))
        self.assertEqual(missing(got), ['ai_review', 'ai_review (cross-model)', 'human_review'])

    def test_with_the_reviews_it_reaches_needs_review(self):
        got = drafting_decision(drafting_call(self.TEXT))
        self.assertEqual((got['decision'], got['missing_gates'], got['failed_gates'], missing(got)),
                         ('NEEDS_REVIEW', [], [], []))

    def test_a_rule_step_that_fails_or_is_absent_holds_the_task(self):
        for name in CONSTITUTION:
            got = drafting_decision(drafting_call(self.TEXT, fail=(name,)))
            self.assertEqual((got['decision'], got['failed_gates']), ('NEEDS_REWORK', ['G3']), name)
            got = drafting_decision(drafting_call(self.TEXT, drop=(name,)))
            self.assertEqual((got['decision'], got['missing_gates']), ('INSUFFICIENT_EVIDENCE', ['G3']), name)

    def test_the_task_of_an_import_still_wants_a_person(self):
        text = launcher._IMPORT_TEMPLATE % {'task': TASK, 'head': 'b' * 40, 'state': '.aieos'}
        self.assertEqual(refusal(drafting_call(text))[0], 'argument')
        traced = text.replace('traces_to: []', 'traces_to: [SPEC-001]')
        self.assertNotEqual(traced, text)
        paths = ['docs/proposals/ARCH-001.md', 'docs/proposals/CHG-001.md']
        got = drafting_decision(drafting_call(traced, paths=paths), paths=paths)
        self.assertEqual((got['decision'], got['missing_gates'], missing(got)),
                         ('INSUFFICIENT_EVIDENCE', [], ['human_review']))


if __name__ == '__main__':
    unittest.main()
