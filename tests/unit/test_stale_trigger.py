"""Unit tests of aieos_bootstrap.stale_trigger (task TASK-285). The two functions the module composes,
reconcile_values.values_at and reconcile.reconcile, are replaced through the module's own names by stand-ins that
record their arguments, except in the last class, where the real reconcile.reconcile runs on a Git stand-in and an
empty log. No git starts; the only file read is the module's own source, by the purity test. Each class names the
criteria it stands for in its own docstring."""

import ast
import datetime
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import gitread
from aieos_bootstrap import stale_trigger as st
from aieos_bootstrap import writer

SRC = pathlib.Path(st.__file__)
ROOT = 'no-such-state-root'
REPO = 'no-such-repo'
COMMIT = 'c' * 40
TREE = 'b' * 40
REC = 'aieos-core'
NOW = datetime.datetime(2026, 12, 11, 12, 0, 0, tzinfo=datetime.timezone.utc)
LOG = b'a log, as bytes\n'
ARTICLES = [{'id': 'SEC-001', 'scope': ['**']}, {'id': 'INV-001', 'scope': ['src/**']}]
UNCOVERED = [{'ref': 'TASK-101', 'detail': 'intent_current, x: no_row'}]
VALUES = {'articles': ARTICLES, 'tasks': {}}
PRESENT = {'result': 'present', 'values': VALUES, 'uncovered': UNCOVERED, 'findings': []}
REFUSED = {'result': 'refused', 'values': None, 'uncovered': [], 'findings': ['articles: the policy is refused']}
RECONCILED = {'result': 'reconciled', 'reason': None, 'findings': [], 'appended': [], 'duplicate': [],
              'already': [], 'uncovered': []}
GIT_REFUSED = {'result': 'refused', 'reason': 'git', 'findings': ['git: a read failed'], 'appended': [],
               'duplicate': [], 'already': [], 'uncovered': []}
KEYS = {'result', 'step', 'findings', 'values_uncovered', 'reconcile', 'values'}


def ok(out=b''):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def must_not_call(*args, **kwargs):
    raise AssertionError('this stand-in must not be called')


class Calls:
    """Stand-ins for read_log, values_at, reconcile and append that keep every call."""

    def __init__(self, log=LOG, values=PRESENT, reconciled=RECONCILED):
        self.log = log
        self.values = values
        self.reconciled = reconciled
        self.log_calls = []
        self.values_calls = []
        self.reconcile_calls = []
        self.reads = []

    def read_log(self, root):
        self.log_calls.append(root)
        return self.log

    def values_at(self, *args, **kwargs):
        self.values_calls.append((args, kwargs))
        return self.values

    def reconcile(self, *args, **kwargs):
        self.reconcile_calls.append((args, kwargs))
        return self.reconciled

    def read(self, repo, args, timeout=30):
        self.reads.append((repo, tuple(args), timeout))
        return ok(b'12345')

    def run(self, **kwargs):
        """run_trigger with the stand-ins in place of the two composed functions; kwargs override."""
        given = {'root': ROOT, 'repo': REPO, 'trigger_commit': COMMIT, 'recorder': REC, 'now': NOW,
                 'read': self.read, 'read_log': self.read_log}
        given.update(kwargs)
        with mock.patch.object(st.reconcile_values, 'values_at', self.values_at), \
                mock.patch.object(st.reconcile, 'reconcile', self.reconcile):
            return st.run_trigger(**given)


class S1Arguments(unittest.TestCase):
    """TASK-285 AC1: every argument is checked before anything is read."""

    def test_each_wrong_argument_is_refused_before_any_call(self):
        wrong = [('root', ''), ('root', 3), ('repo', None), ('recorder', ''), ('trigger_commit', 'C' * 40),
                 ('trigger_commit', 'c' * 39), ('trigger_commit', None), ('now', '2026-12-11'),
                 ('now', datetime.datetime(2026, 12, 11)),
                 ('now', datetime.datetime(2026, 12, 11, tzinfo=datetime.timezone(datetime.timedelta(hours=1)))),
                 ('read', 'git'), ('read_log', 3), ('append', {}), ('max_tasks', 0), ('max_tasks', 10001),
                 ('max_tasks', True), ('max_tasks', 1.0), ('max_commits', 0), ('max_commits', 10001),
                 ('max_commits', False), ('max_commits', '5')]
        for name, value in wrong:
            with self.subTest(name=name, value=value):
                c = Calls()
                c.read_log = must_not_call
                c.values_at = must_not_call
                c.reconcile = must_not_call
                kwargs = {name: value}
                if name != 'read_log':
                    kwargs['read_log'] = must_not_call
                out = c.run(**kwargs)
                self.assertEqual(set(out), KEYS)
                self.assertEqual((out['result'], out['step']), ('refused', 'argument'))
                self.assertEqual((out['values_uncovered'], out['reconcile']), ([], None))
                self.assertTrue(out['findings'] and all(f.startswith('argument: ') for f in out['findings']))
                self.assertEqual(c.reads, [])

    def test_a_good_call_passes_the_argument_check(self):
        out = Calls().run(max_tasks=10000, max_commits=1, append=print, trigger_commit='d' * 64)
        self.assertEqual(out['result'], 'reconciled')


class S2Log(unittest.TestCase):
    """TASK-285 AC2: the log is read once and the same bytes go to both callees."""

    def test_the_log_is_read_once_and_both_callees_get_its_bytes(self):
        c = Calls()
        out = c.run()
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(c.log_calls, [ROOT])
        (args, kwargs), = c.values_calls
        self.assertIs(args[2], LOG)
        (rargs, rkwargs), = c.reconcile_calls
        self.assertIs(rkwargs['read_log'](ROOT), LOG)
        self.assertIs(rkwargs['read_log']('another root'), LOG)
        self.assertEqual(c.log_calls, [ROOT])

    def test_a_read_log_that_raises_is_refused(self):
        c = Calls()

        def boom(root):
            raise OSError('no log')
        out = c.run(read_log=boom)
        self.assertEqual((out['result'], out['step']), ('refused', 'log'))
        self.assertEqual(out['findings'], ['log: read_log raised OSError'])
        self.assertEqual((c.values_calls, c.reconcile_calls), ([], []))

    def test_a_read_log_that_gives_no_bytes_is_refused(self):
        for value in ('text', None, bytearray(b'x'), 3):
            with self.subTest(value=value):
                c = Calls(log=value)
                out = c.run()
                self.assertEqual((out['result'], out['step']), ('refused', 'log'))
                self.assertEqual(out['findings'], ['log: read_log gave %s, not bytes' % type(value).__name__])
                self.assertEqual((c.values_calls, c.reconcile_calls), ([], []))

    def test_the_default_read_log_is_looked_up_at_call_time(self):
        c = Calls()
        with mock.patch.object(writer, 'read_log', c.read_log):
            out = c.run(read_log=None)
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(c.log_calls, [ROOT])


class S3Values(unittest.TestCase):
    """TASK-285 AC3: values_at is called once, and its refusal is passed on unchanged."""

    def test_values_at_is_called_once_with_the_repo_the_commit_the_log_and_the_bound(self):
        c = Calls()
        c.run(max_tasks=7)
        (args, kwargs), = c.values_calls
        self.assertEqual(args[:3], (REPO, COMMIT, LOG))
        self.assertEqual(set(kwargs), {'read', 'max_tasks'})
        self.assertEqual(kwargs['max_tasks'], 7)
        self.assertTrue(callable(kwargs['read']))

    def test_a_refusal_of_values_at_is_passed_on_and_reconcile_is_not_called(self):
        c = Calls(values=REFUSED)
        out = c.run()
        self.assertEqual((out['result'], out['step']), ('refused', 'values'))
        self.assertEqual(out['findings'], REFUSED['findings'])
        self.assertEqual((out['values_uncovered'], out['reconcile']), ([], None))
        self.assertEqual(c.reconcile_calls, [])

    def test_an_answer_out_of_form_is_refused(self):
        for value in (None, 'present', {'result': 'maybe'}, {'result': 'present', 'values': None, 'uncovered': []}):
            with self.subTest(value=value):
                c = Calls(values=value)
                out = c.run()
                self.assertEqual((out['result'], out['step']), ('refused', 'values'))
                self.assertEqual(c.reconcile_calls, [])


class S4Articles(unittest.TestCase):
    """TASK-285 AC4: an explicit empty list of articles is refused before reconcile."""

    def test_an_empty_list_is_refused_and_reconcile_is_not_called(self):
        c = Calls(values={'result': 'present', 'values': {'articles': [], 'tasks': {}}, 'uncovered': UNCOVERED,
                          'findings': []})
        out = c.run()
        self.assertEqual((out['result'], out['step']), ('refused', 'articles'))
        self.assertEqual(out['findings'], [st.EMPTY_ARTICLES])
        self.assertTrue(out['findings'][0].startswith('articles: '))
        self.assertEqual(c.reconcile_calls, [])

    def test_an_empty_list_that_the_project_states_goes_on(self):
        """TASK-385 AC2: an empty list goes on to reconcile only when the project's own constitution is read as present
        at the trigger's commit; with one that is absent or refused it is refused as before."""
        values = {'result': 'present', 'values': {'articles': [], 'tasks': {}}, 'uncovered': [], 'findings': []}
        for own, want in (('present', 'reconciled'), ('absent', 'refused'), ('refused', 'refused')):
            c = Calls(values=values)
            with mock.patch.object(st.project_constitution, 'read', return_value={'result': own}) as reader:
                self.assertEqual(c.run()['result'], want, own)
            self.assertEqual(reader.call_args[0][:2], (REPO, COMMIT))
            self.assertEqual(len(c.reconcile_calls), 1 if want == 'reconciled' else 0)

    def test_the_bound_in_the_second_look_at_the_constitution(self):
        """TASK-385 AC2: a bound that is crossed while the project's statement is read again gives step "bound",
        not that the list is empty."""
        values = {'result': 'present', 'values': {'articles': [], 'tasks': {}}, 'uncovered': [], 'findings': []}

        def crossing(repo, commit, run):
            run.crossed = True
            return {'result': 'refused'}
        with mock.patch.object(st.project_constitution, 'read', crossing):
            got = Calls(values=values).run()
        self.assertEqual((got['result'], got['step'], got['findings']), ('refused', 'bound', [st.BOUND_FINDING]))

    def test_a_non_empty_list_goes_on_to_reconcile(self):
        c = Calls()
        self.assertEqual(c.run()['result'], 'reconciled')
        self.assertEqual(len(c.reconcile_calls), 1)


class S5Reconcile(unittest.TestCase):
    """TASK-285 AC5: reconcile is called once with the values unchanged, no rule results and the counting read."""

    def test_the_arguments_of_reconcile(self):
        c = Calls()
        marker = mock.Mock()
        c.run(max_commits=9, append=marker)
        (args, kwargs), = c.reconcile_calls
        self.assertEqual(len(args), 8)
        self.assertEqual(args[:7], (ROOT, REPO, COMMIT, VALUES, [], REC, NOW))
        self.assertIs(args[3], VALUES)
        self.assertEqual(args[7], 9)
        self.assertEqual(set(kwargs), {'read', 'read_log', 'append'})
        self.assertIs(kwargs['append'], marker)
        (vargs, vkwargs), = c.values_calls
        self.assertIs(kwargs['read'], vkwargs['read'])

    def test_a_missing_append_is_given_as_none(self):
        c = Calls()
        c.run()
        (args, kwargs), = c.reconcile_calls
        self.assertIsNone(kwargs['append'])

    def test_the_counting_read_gives_the_given_read_its_arguments(self):
        c = Calls()
        c.run()
        (vargs, vkwargs), = c.values_calls
        self.assertEqual(vkwargs['read'](REPO, ['rev-parse', 'x'], 11), ok(b'12345'))
        self.assertEqual(c.reads, [(REPO, ('rev-parse', 'x'), 11)])

    def test_the_default_read_is_looked_up_at_call_time(self):
        c = Calls()
        with mock.patch.object(gitread, 'run', c.read):
            c.run(read=None)
        (vargs, vkwargs), = c.values_calls
        self.assertEqual(vkwargs['read'](REPO, ['rev-parse', 'y']), ok(b'12345'))
        self.assertEqual(c.reads, [(REPO, ('rev-parse', 'y'), 30)])


class S5RuleResults(unittest.TestCase):
    """TASK-349 AC3: the rule results and drift_only given to reconcile."""

    def test_the_rule_results_are_given_as_a_list(self):
        rules = ({'record_id': 'x'},)
        c = Calls()
        c.run(rule_results=rules)
        (args, kwargs), = c.reconcile_calls
        self.assertEqual(args[4], [{'record_id': 'x'}])
        self.assertEqual(set(kwargs), {'read', 'read_log', 'append'})

    def test_drift_only_is_given_to_reconcile(self):
        c = Calls()
        c.run(drift_only=True)
        (args, kwargs), = c.reconcile_calls
        self.assertIs(kwargs['drift_only'], True)

    def test_wrong_values_are_refused_before_any_call(self):
        for name, value in (('rule_results', None), ('rule_results', {}), ('rule_results', ['x']),
                            ('drift_only', 1), ('drift_only', None)):
            with self.subTest(name=name, value=value):
                c = Calls()
                out = c.run(**{name: value})
                self.assertEqual((out['result'], out['step']), ('refused', 'argument'))
                self.assertEqual((c.log_calls, c.values_calls, c.reconcile_calls), ([], [], []))


class S6Result(unittest.TestCase):
    """TASK-285 AC6: the result form, and no exception escapes."""

    def test_reconciled(self):
        c = Calls()
        out = c.run()
        self.assertEqual(set(out), KEYS)
        self.assertEqual(out, {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': UNCOVERED,
                               'reconcile': RECONCILED, 'values': VALUES})

    def test_a_refusal_of_reconcile_is_passed_on(self):
        c = Calls(reconciled=GIT_REFUSED)
        out = c.run()
        self.assertEqual(set(out), KEYS)
        self.assertEqual((out['result'], out['step']), ('refused', 'reconcile'))
        self.assertEqual(out['findings'], GIT_REFUSED['findings'])
        self.assertEqual((out['values_uncovered'], out['reconcile']), (UNCOVERED, GIT_REFUSED))

    def test_reconcile_gives_an_answer_out_of_form(self):
        c = Calls(reconciled='done')
        out = c.run()
        self.assertEqual((out['result'], out['step']), ('refused', 'reconcile'))
        self.assertEqual(out['findings'], ['reconcile: reconcile gave an answer out of form'])

    def test_an_exception_inside_a_step_is_a_finding(self):
        for name, step in (('values_at', 'values'), ('reconcile', 'reconcile')):
            with self.subTest(name=name):
                c = Calls()
                setattr(c, name, mock.Mock(side_effect=RuntimeError('x')))
                out = c.run()
                self.assertEqual(set(out), KEYS)
                self.assertEqual((out['result'], out['step']), ('refused', step))
                self.assertEqual(out['findings'], ['run_trigger: an unexpected RuntimeError'])

    def test_the_uncovered_is_a_copy(self):
        c = Calls()
        out = c.run()
        self.assertIsNot(out['values_uncovered'], UNCOVERED)
        self.assertEqual(out['values_uncovered'], UNCOVERED)

    def test_the_values_are_the_object_given_to_reconcile(self):
        """TASK-321 AC5: on "reconciled" the key "values" is the very object run_trigger gave reconcile."""
        c = Calls()
        out = c.run()
        (args, kwargs), = c.reconcile_calls
        self.assertEqual(out['result'], 'reconciled')
        self.assertIs(out['values'], args[3])
        self.assertIs(out['values'], VALUES)

    def test_every_refused_result_gives_values_none(self):
        """TASK-321 AC5 (kills M8): every refused result gives "values" None, at each step of run_trigger, also when
        reconcile reconciled but the read bound was crossed."""
        def boom(*args, **kwargs):
            raise RuntimeError('x')

        def reads_twice(*args, **kwargs):
            kwargs['read'](REPO, ['a'])
            kwargs['read'](REPO, ['b'])
            return RECONCILED
        empty = {'result': 'present', 'values': {'articles': [], 'tasks': {}}, 'uncovered': [], 'findings': []}
        intent = {'result': 'present', 'values': VALUES, 'uncovered': [{'ref': 'intent_current', 'detail': 'x'}],
                  'findings': []}
        same = ('MAX_TRIGGER_READS', st.MAX_TRIGGER_READS)
        cases = (
            ('argument', {}, {'root': ''}, same),
            ('log', {'log': 'text'}, {}, same),
            ('bound', {}, {}, ('MAX_TRIGGER_LOG_BYTES', 1)),
            ('values', {'values': REFUSED}, {}, same),
            ('values', {'values': 'present'}, {}, same),
            ('values', {'values': intent}, {}, same),
            ('values', {'values_at': boom}, {}, same),
            ('articles', {'values': empty}, {}, same),
            ('reconcile', {'reconciled': GIT_REFUSED}, {}, same),
            ('reconcile', {'reconciled': 'done'}, {}, same),
            ('reconcile', {'reconcile': boom}, {}, same),
            ('bound', {'reconcile': reads_twice}, {}, ('MAX_TRIGGER_READS', 1)))
        for step, given, kwargs, bound in cases:
            with self.subTest(step=step, given=sorted(given), kwargs=kwargs):
                c = Calls(**{k: v for k, v in given.items() if k in ('log', 'values', 'reconciled')})
                for name in ('values_at', 'reconcile'):
                    if name in given:
                        setattr(c, name, given[name])
                with mock.patch.object(st, bound[0], bound[1]):
                    out = c.run(**kwargs)
                self.assertEqual(set(out), KEYS)
                self.assertEqual((out['result'], out['step']), ('refused', step))
                self.assertIsNone(out['values'])


class S7Bound(unittest.TestCase):
    """TASK-285 AC7: the counting read counts calls and bytes, refuses after the bound and cannot be bypassed."""

    def counting(self, c):
        c.run()
        (vargs, vkwargs), = c.values_calls
        return vkwargs['read']

    def test_after_the_read_bound_every_call_is_refused_without_the_given_read(self):
        c = Calls()
        with mock.patch.object(st, 'MAX_TRIGGER_READS', 2):
            read = self.counting(c)
            self.assertEqual(read(REPO, ['a']), ok(b'12345'))
            self.assertEqual(read(REPO, ['b']), ok(b'12345'))
            for n in range(3):
                got = read(REPO, ['c', str(n)])
                self.assertEqual((got['exit'], got['out'], got['err']), (None, b'', b''))
                self.assertTrue(got['error'].startswith('bound: '))
        self.assertEqual([r[1] for r in c.reads], [('a',), ('b',)])

    def test_after_the_byte_bound_every_call_is_refused(self):
        c = Calls()
        with mock.patch.object(st, 'MAX_TRIGGER_BYTES', 9):
            read = self.counting(c)
            self.assertEqual(read(REPO, ['a']), ok(b'12345'))
            self.assertEqual(read(REPO, ['b']), ok(b'12345'))
            self.assertTrue(read(REPO, ['c'])['error'].startswith('bound: '))
        self.assertEqual(len(c.reads), 2)

    def test_the_bytes_are_those_of_out_in_gitread_form_only(self):
        c = Calls()
        with mock.patch.object(st, 'MAX_TRIGGER_BYTES', 9):
            c.read = lambda repo, args, timeout=30: {'exit': 1, 'out': 'x' * 20, 'err': b'x' * 99, 'error': None}
            read = self.counting(c)
            for n in range(3):
                self.assertEqual(read(REPO, ['a'])['exit'], 1)

    def test_a_bound_reached_inside_values_at_refuses_before_reconcile(self):
        c = Calls()

        def values_at(repo, commit, log, read=None, max_tasks=1000):
            read(repo, ['a'])
            read(repo, ['b'])
            return PRESENT
        c.values_at = values_at
        with mock.patch.object(st, 'MAX_TRIGGER_READS', 1):
            out = c.run()
        self.assertEqual(set(out), KEYS)
        self.assertEqual((out['result'], out['step'], out['findings']), ('refused', 'bound', [st.BOUND_FINDING]))
        self.assertTrue(out['findings'][0].startswith('bound: '))
        self.assertEqual((out['values_uncovered'], out['reconcile']), ([], None))
        self.assertEqual(c.reconcile_calls, [])

    def test_a_bound_reached_inside_reconcile_is_reported_with_its_findings_and_no_append(self):
        c = Calls()
        appended = []

        def reconcile(root, repo, commit, values, rule_results, recorder, now, max_commits, read=None,
                      read_log=None, append=None):
            read(repo, ['a'])
            read(repo, ['b'])
            return GIT_REFUSED
        c.reconcile = reconcile
        with mock.patch.object(st, 'MAX_TRIGGER_READS', 1):
            out = c.run(append=lambda *a, **k: appended.append(a))
        self.assertEqual((out['result'], out['step']), ('refused', 'bound'))
        self.assertEqual(out['findings'], [st.BOUND_FINDING] + GIT_REFUSED['findings'])
        self.assertEqual((out['values_uncovered'], out['reconcile']), (UNCOVERED, GIT_REFUSED))
        self.assertEqual(appended, [])

    def test_a_call_that_reaches_the_read_bound_without_crossing_it_is_not_refused(self):
        c = Calls()

        def values_at(repo, commit, log, read=None, max_tasks=1000):
            self.assertEqual(read(repo, ['a']), ok(b'12345'))
            return PRESENT
        c.values_at = values_at
        with mock.patch.object(st, 'MAX_TRIGGER_READS', 1):
            out = c.run()
        self.assertEqual((out['result'], out['step']), ('reconciled', None))
        self.assertEqual(len(c.reads), 1)

    def test_exactly_the_byte_bound_is_not_crossed(self):
        c = Calls()
        with mock.patch.object(st, 'MAX_TRIGGER_BYTES', 10):
            read = self.counting(c)
            for name in ('a', 'b', 'c'):
                self.assertEqual(read(REPO, [name]), ok(b'12345'))
            self.assertTrue(read(REPO, ['d'])['error'].startswith('bound: '))
        self.assertEqual(len(c.reads), 3)

    def test_the_constants(self):
        self.assertEqual((st.MAX_TRIGGER_READS, st.MAX_TRIGGER_BYTES), (50000, 335544320))


class S10IntentRefusals(unittest.TestCase):
    """TASK-315 AC4: run_trigger refuses at step "values" when values_at's uncovered holds (a) an entry with ref
    "intent_current" or (b) an entry whose detail begins "intent_current, " and whose text after the path's ": " is
    neither exactly "no_row" nor a text ending " is missing"; those two go on to reconcile."""

    def run_with(self, uncovered):
        c = Calls(values=dict(PRESENT, uncovered=uncovered))
        return c, c.run()

    def refused(self, c, out, entry):
        self.assertEqual((out['result'], out['step']), ('refused', 'values'))
        self.assertEqual(out['findings'], [st.INTENT_FINDING, entry['detail']])
        self.assertEqual(out['values_uncovered'], [entry])
        self.assertEqual((out['reconcile'], c.reconcile_calls), (None, []))

    def test_a_matrix_that_could_not_be_read_is_refused(self):
        """TASK-315 AC4 (kills m13): case (a)."""
        entry = {'ref': 'intent_current', 'detail': 'decision matrix: the file could not be read'}
        c, out = self.run_with([entry])
        self.refused(c, out, entry)

    def test_an_intent_file_that_could_not_be_read_is_refused(self):
        """TASK-315 AC4 (kills m11): case (b)."""
        entry = {'ref': 'TASK-101', 'detail': 'intent_current, docs/specs/s.md: git: exit 128'}
        c, out = self.run_with([entry])
        self.refused(c, out, entry)

    def test_an_entry_with_no_row_is_not_refused(self):
        """TASK-315 AC4 (kills m12): an intent hash that no matrix row names goes on to reconcile."""
        c, out = self.run_with([{'ref': 'TASK-101', 'detail': 'intent_current, docs/specs/s.md: no_row'}])
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(len(c.reconcile_calls), 1)

    def test_an_entry_for_a_missing_file_is_not_refused(self):
        """TASK-315 AC4 (kills m12): a deleted intent file goes on to reconcile."""
        entry = {'ref': 'TASK-101', 'detail': 'intent_current, docs/specs/s.md: docs/specs/s.md is missing'}
        c, out = self.run_with([entry])
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(len(c.reconcile_calls), 1)

    def test_the_details_are_at_most_nineteen(self):
        """TASK-315 AC4: the refusal gives its fixed line and at most nineteen details."""
        entries = [{'ref': 'TASK-%d' % i, 'detail': 'intent_current, x%d: bad' % i} for i in range(25)]
        c, out = self.run_with(entries)
        self.assertEqual((out['step'], len(out['findings'])), ('values', 20))
        self.assertEqual(out['findings'][0], st.INTENT_FINDING)

    def test_the_fixed_line_names_every_case_of_the_refusal(self):
        """TASK-316 (DEF-0251 (xi); kills m7): the fixed line covers an intent file or its content that could not be
        read or decoded, and an intent file that the matrix does not map (form, revisions, entity, argument)."""
        expected = ('values: the decision matrix, or an intent file or its content, could not be read or decoded, '
                    'or the matrix does not map it')
        self.assertEqual(st.INTENT_FINDING, expected)


class S11LogBound(unittest.TestCase):
    """TASK-315 AC5: a log over MAX_TRIGGER_LOG_BYTES is refused with step "bound" before values_at; a log of exactly
    that many bytes is accepted."""

    def test_the_bound_is_16777216(self):
        """TASK-315 AC5: the bound's value (decision D-11004 (2))."""
        self.assertEqual(st.MAX_TRIGGER_LOG_BYTES, 16777216)

    def test_a_log_over_the_bound_is_refused_before_values_at(self):
        """TASK-315 AC5 (kills m8 and m9)."""
        c = Calls(log=b'x' * (st.MAX_TRIGGER_LOG_BYTES + 1))
        out = c.run()
        self.assertEqual((out['result'], out['step'], out['findings']), ('refused', 'bound', [st.LOG_BOUND_FINDING]))
        self.assertEqual((out['values_uncovered'], out['reconcile']), ([], None))
        self.assertEqual((c.values_calls, c.reconcile_calls, c.reads), ([], [], []))

    def test_a_log_of_exactly_the_bound_is_accepted(self):
        """TASK-315 AC5."""
        c = Calls(log=b'x' * st.MAX_TRIGGER_LOG_BYTES)
        out = c.run()
        self.assertEqual(out['result'], 'reconciled')
        self.assertEqual(len(c.values_calls), 1)


class S9Purity(unittest.TestCase):
    """TASK-285 AC9: the module's imports and names."""

    def tree(self):
        return ast.parse(SRC.read_text(encoding='utf-8'))

    def test_the_imports(self):
        found = set()
        for node in ast.walk(self.tree()):
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.module, 'aieos_bootstrap')
                found |= {a.name for a in node.names}
            elif isinstance(node, ast.Import):
                found |= {a.name for a in node.names}
        self.assertEqual(found, {'gitread', 'project_constitution', 'reconcile', 'reconcile_values', 'writer',
                                 'datetime', 're'})

    def test_no_forbidden_name_and_no_state_directory_string(self):
        tree = self.tree()
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        attrs = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
        for forbidden in ('open', 'exec', 'eval', 'compile', '__import__', 'environ', 'time', 'utcnow'):
            self.assertNotIn(forbidden, names, forbidden)
        for forbidden in ('open', 'environ', 'time', 'utcnow', 'now'):
            self.assertNotIn(forbidden, attrs, forbidden)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                self.assertNotIn('.aieos', node.value)

    def test_the_module_has_one_public_function(self):
        public = [n.name for n in self.tree().body if isinstance(n, ast.FunctionDef) and not n.name.startswith('_')]
        self.assertEqual(public, ['run_trigger'])


class S5RealReconcile(unittest.TestCase):
    """TASK-285 AC2, AC5, AC7 with the real reconcile.reconcile: a Git stand-in and an empty log (the same bytes)."""

    def test_the_real_reconcile_reads_through_the_counting_read_and_the_given_log(self):
        calls = []
        head = ('tree %s\nauthor Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n'
                'Work\n\nThe body.\n' % TREE)

        def read(repo, args, timeout=30):
            calls.append(tuple(args))
            if args[0] == 'cat-file':
                return ok(head.encode('utf-8'))
            return ok(b'src/a.py\0')
        log_calls = []

        def read_log(root):
            log_calls.append(root)
            return b''
        appended = []

        def append(*args, **kwargs):
            appended.append(args)
            raise AssertionError('no event is expected')
        with mock.patch.object(st.reconcile_values, 'values_at', lambda *a, **k: PRESENT):
            out = st.run_trigger(ROOT, REPO, COMMIT, REC, NOW, read=read, read_log=read_log, append=append)
        self.assertEqual(set(out), KEYS)
        self.assertEqual((out['result'], out['step'], out['findings']), ('reconciled', None, []))
        self.assertEqual(out['reconcile']['appended'], [])
        self.assertEqual(log_calls, [ROOT])
        self.assertEqual(appended, [])
        self.assertEqual([a[0] for a in calls], ['cat-file', 'diff-tree'])

    def test_the_real_reconcile_refuses_at_git_once_the_bound_is_reached(self):
        calls = []
        head = ('tree %s\nauthor Tester <tester> 1700000000 +0000\ncommitter Tester <tester> 1700000000 +0000\n\n'
                'Work\n\nThe body.\n' % TREE)

        def read(repo, args, timeout=30):
            calls.append(tuple(args))
            return ok(head.encode('utf-8')) if args[0] == 'cat-file' else ok(b'src/a.py\0')
        with mock.patch.object(st.reconcile_values, 'values_at', lambda *a, **k: PRESENT), \
                mock.patch.object(st, 'MAX_TRIGGER_READS', 1):
            out = st.run_trigger(ROOT, REPO, COMMIT, REC, NOW, read=read, read_log=lambda root: b'',
                                 append=must_not_call)
        self.assertEqual((out['result'], out['step']), ('refused', 'bound'))
        self.assertEqual((out['reconcile']['result'], out['reconcile']['reason']), ('refused', 'git'))
        self.assertEqual(out['findings'], [st.BOUND_FINDING] + out['reconcile']['findings'])
        self.assertEqual(calls, [('cat-file', '-p', COMMIT)])


if __name__ == '__main__':
    unittest.main()
