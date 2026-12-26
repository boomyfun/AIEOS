"""Unit tests of aieos_bootstrap.main_run (task TASK-349). No test reads the network, runs Git or writes a file: the run,
the Git reader and the trigger are stand-ins."""
import datetime
import hashlib
import unittest
from unittest import mock

from aieos_bootstrap import main_run

HEAD = 'a' * 40
OLD = 'b' * 40
NOW = datetime.datetime(2026, 12, 26, tzinfo=datetime.timezone.utc)
SEC = "SEC-002 pattern rules (every commit's added lines)"


def event_id(art, head=HEAD):
    return hashlib.sha256(('violation.detected\n%s\n%s' % (head, art)).encode('utf-8')).hexdigest()


def run_answer(steps=(), **changes):
    run = {'id': 7, 'head_sha': HEAD, 'head_branch': 'main', 'event': 'push', 'path': main_run.WORKFLOW,
           'run_attempt': 1, 'status': 'completed', 'conclusion': 'failure'}
    run.update(changes)
    jobs = [{'id': 2, 'name': 'checks', 'conclusion': 'failure',
             'steps': [{'number': i + 1, 'name': n, 'conclusion': c} for i, (n, c) in enumerate(steps)]}]
    return {'result': 'read', 'reason': None, 'run': run, 'jobs': jobs}


def git(tip=HEAD, parents=None):
    """gitread.run over a chain: tip, and the parents of each commit as given."""
    parents = parents or {}

    def read(repo, args, timeout=30):
        if args[0] == 'rev-parse':
            assert args[-1] == 'refs/heads/main'
            return {'exit': 0, 'out': tip.encode('ascii') + b'\n', 'err': b'', 'error': None}
        rows = ['tree ' + 'c' * 40] + ['parent ' + p for p in parents.get(args[-1], ())]
        data = '\n'.join(rows + ['author a', 'committer a', '', 'm\n']).encode('utf-8')
        return {'exit': 0, 'out': data, 'err': b'', 'error': None}
    return read


def reconciled(appended=(), duplicate=(), already=(), listed=('SEC-002', 'INV-001', 'INV-002', 'INV-004'),
               uncovered=()):
    return {'result': 'reconciled', 'step': None, 'findings': [], 'values_uncovered': [],
            'values': {'articles': [{'id': a} for a in listed]},
            'reconcile': {'appended': list(appended), 'duplicate': list(duplicate), 'already': list(already),
                          'uncovered': list(uncovered)}}


class Record(unittest.TestCase):

    def call(self, answer, trigger=None, read=None):
        trigger = reconciled() if trigger is None else trigger
        with mock.patch.object(main_run.ci_read, 'read_run', return_value=answer), \
                mock.patch.object(main_run.gitread, 'run', read or git()), \
                mock.patch.object(main_run.stale_trigger, 'run_trigger', return_value=trigger) as run_trigger:
            out = main_run.record('root', 'repo', 7, 'who', NOW)
        self.assertEqual(sorted(out), sorted(main_run.RESULT_KEYS))
        return out, run_trigger

    def refused(self, out, run_trigger, part):
        self.assertEqual(out['result'], 'refused')
        self.assertEqual(len(out['findings']), 1)
        self.assertIn(part, out['findings'][0])
        self.assertEqual(out['appended'], [])
        run_trigger.assert_not_called()

    def test_the_mapping(self):
        """TASK-349 AC2: the mapping is the constant of the four steps."""
        self.assertEqual(main_run.STEP_ARTICLES, {SEC: ['SEC-002'], 'INV-001 verdict': ['INV-001'],
                                                  'INV-002 verdict': ['INV-002'], 'INV-004 verdict': ['INV-004']})

    def test_a_refused_read(self):
        """TASK-349 AC1: a run that was not read gives one finding and no trigger."""
        out, run_trigger = self.call({'result': 'refused', 'reason': 'status', 'run': None, 'jobs': None})
        self.refused(out, run_trigger, 'was not read: status')

    def test_another_run(self):
        """TASK-349 AC1: another branch, event, workflow or an unfinished run is refused."""
        for key, value in (('head_branch', 'task/TASK-1'), ('event', 'schedule'), ('path', 'x.yml'),
                           ('status', 'in_progress')):
            with self.subTest(key=key):
                out, run_trigger = self.call(run_answer(**{key: value}))
                self.refused(out, run_trigger, key)

    def test_a_head_that_is_not_on_main(self):
        """TASK-349 AC1: the head is looked for on the first-parent line of refs/heads/main."""
        read = git(tip=OLD, parents={OLD: ('d' * 40, HEAD)})
        out, run_trigger = self.call(run_answer(), read=read)
        self.refused(out, run_trigger, 'first-parent line of refs/heads/main')

    def test_an_older_head_on_main(self):
        """TASK-349 AC1: a first parent of the tip is on the line."""
        out, run_trigger = self.call(run_answer(), read=git(tip=OLD, parents={OLD: (HEAD,)}))
        self.assertEqual(out['result'], 'done')
        run_trigger.assert_called_once()

    def test_the_line_is_read_up_to_its_bound(self):
        """TASK-349 AC1: at most MAX_LINE commits are compared."""
        line = {'%040x' % n: ('%040x' % (n + 1),) for n in range(1, 5)}
        for bound, found in ((4, False), (5, True)):
            with self.subTest(bound=bound), mock.patch.object(main_run, 'MAX_LINE', bound):
                out, _ = self.call(run_answer(head_sha='%040x' % 5), read=git(tip='%040x' % 1, parents=line))
                self.assertEqual(out['result'], 'done' if found else 'refused')

    def test_a_mapped_name_twice(self):
        """TASK-349 AC1: a mapped step name found twice refuses."""
        out, run_trigger = self.call(run_answer([(SEC, 'failure'), (SEC, 'success')]))
        self.refused(out, run_trigger, 'comes twice')

    def test_only_a_failure_gives_a_rule_result(self):
        """TASK-349 AC2: a success gives no record and is listed as passed; another conclusion or an absent step is
        unjudged."""
        steps = [(SEC, 'failure'), ('INV-001 verdict', 'success'), ('INV-002 verdict', 'skipped'), ('other', 'failure')]
        out, run_trigger = self.call(run_answer(steps), reconciled(appended=[event_id('SEC-002')]))
        args, kwargs = run_trigger.call_args
        self.assertEqual(args, ('root', 'repo', HEAD, 'who', NOW))
        self.assertEqual(kwargs['drift_only'], True)
        self.assertEqual([(r['refers_to'], r['outcome'], r['commit']) for r in kwargs['rule_results']],
                         [('SEC-002', 'fail', HEAD)])
        self.assertEqual((out['result'], out['appended'], out['passed'], out['unjudged'], out['unrecorded']),
                         ('done', [event_id('SEC-002')], ['INV-001'], ['INV-002', 'INV-004'], []))

    def test_a_duplicate_and_a_held_failure_are_recorded(self):
        """TASK-349 AC4: a duplicate event and a failure a task record holds are not listed as unrecorded."""
        steps = [(SEC, 'failure'), ('INV-001 verdict', 'failure')]
        out, _ = self.call(run_answer(steps), reconciled(duplicate=[event_id('SEC-002')], already=['INV-001']))
        self.assertEqual((out['unrecorded'], out['duplicate'], out['already']),
                         ([], [event_id('SEC-002')], ['INV-001']))

    def test_a_failure_with_no_event_is_listed_with_why(self):
        """TASK-349 AC4: a failed article with no event is listed with its reason."""
        steps = [(SEC, 'failure')]
        merge = [{'ref': HEAD, 'detail': 'trigger is a merge'}]
        for trigger, why in ((reconciled(), 'gave no event'), (reconciled(listed=()), 'does not list'),
                             (reconciled(uncovered=merge), 'is a merge')):
            with self.subTest(why=why):
                out, _ = self.call(run_answer(steps), trigger)
                self.assertEqual(len(out['unrecorded']), 1)
                self.assertTrue(out['unrecorded'][0].startswith('SEC-002: '))
                self.assertIn(why, out['unrecorded'][0])

    def test_a_refused_trigger(self):
        """TASK-349 AC1: a refused trigger gives "refused" with its findings, and every failed article as unrecorded."""
        trigger = {'result': 'refused', 'findings': ['values: x'], 'reconcile': None}
        out, _ = self.call(run_answer([(SEC, 'failure')]), trigger)
        self.assertEqual((out['result'], out['findings'], out['appended'], out['unrecorded']),
                         ('refused', ['values: x'], [],
                          ['SEC-002: the trigger refused, and no append of its event is confirmed']))

    def test_a_trigger_that_refuses_after_a_part_was_appended(self):
        """TASK-349 AC4: an event made before the refusal is listed, and its article is not listed as unrecorded."""
        steps = [(SEC, 'failure'), ('INV-001 verdict', 'failure'), ('INV-002 verdict', 'failure'),
                 ('INV-004 verdict', 'failure')]
        trigger = reconciled(appended=[event_id('SEC-002')], duplicate=[event_id('INV-001')], already=['INV-002'])
        trigger.update(result='refused', findings=['append: x'])
        out, _ = self.call(run_answer(steps), trigger)
        self.assertEqual((out['result'], out['findings'], out['appended'], out['duplicate'], out['already']),
                         ('refused', ['append: x'], [event_id('SEC-002')], [event_id('INV-001')], ['INV-002']))
        self.assertEqual(out['unrecorded'], ['INV-004: the trigger refused, and no append of its event is confirmed'])

    def test_no_exception_leaves(self):
        """TASK-349 AC1: a raise gives a refusal."""
        with mock.patch.object(main_run.ci_read, 'read_run', side_effect=RuntimeError):
            out = main_run.record('root', 'repo', 7, 'who', NOW)
        self.assertEqual((out['result'], out['findings']), ('refused', ['main_run: an unexpected RuntimeError']))


if __name__ == '__main__':
    unittest.main()
