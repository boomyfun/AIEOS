"""Unit tests of aieos_bootstrap.reverify.due (task TASK-321 AC1 to AC4 and AC8): the DONE reading, the due ids, the
five conditions of an answer (each with its own test), the failed answers, the order of the output, the event-id
binding to stale.stale and the purity of the module. No test runs Git or a process, or writes a file."""
import ast
import inspect
import json
import unittest

from aieos_bootstrap import reconcile, reverify, stale

TASK = 'TASK-001'
OTHER = 'TASK-002'
C1 = 'a' * 40
C2 = 'b' * 40
CURRENT = {'docs/a.md': 'v2'}
VALUES = {'articles': [], 'tasks': {TASK: {'intent_current': CURRENT, 'read_set': [], 'read_set_estimate': True},
                                    OTHER: {'intent_current': CURRENT, 'read_set': [], 'read_set_estimate': True}}}


def ev(kind, number, payload, task=TASK, event_id=None):
    return {'event_id': event_id if event_id is not None else 'e%d' % number, 'type': kind, 'task_id': task,
            'appended_at': 't', 'seq': number, 'payload': payload}


def log(*items):
    events = []
    for item in items:
        events.extend(item if isinstance(item, list) else [item])
    return b''.join(json.dumps(e).encode('utf-8') + b'\n' for e in events)


def done(number=1, task=TASK, decision='ACCEPT', accepted=True):
    """A task.done event, after the decision.acceptance it names when accepted is true."""
    record = [ev('decision.acceptance', 100 + number, {'record_id': 'dec-%s' % task, 'decision': decision}, task)]
    return (record if accepted else []) + [ev('task.done', number, {'decision_record': 'dec-%s' % task}, task)]


def stale_event(number, ids, reason='commit', commit=C1, task=TASK):
    return ev('evidence.stale', number, {'records': ids, 'reason': reason}, task, stale._event_id(task, commit, reason))


def stale_record(number, record_id, task=TASK):
    return ev('record.added', number, {'record_id': record_id, 'evidence_type': 'test_result', 'gate': 'G2'}, task)


def answer(number, record_id, refers='r0', task=TASK, **change):
    payload = {'record_id': record_id, 'source_class': 'deterministic_tool_external_ci', 'outcome': 'pass',
               'commit': C1, 'intent_versions': {'docs/a.md': 'v2'}, 'refers_to': refers}
    payload.update(change)
    return ev('record.added', number, payload, task)


def base(*more):
    return log(done(), stale_record(2, 'r0'), stale_event(3, ['r0']), *more)


class Done(unittest.TestCase):
    """D1: DONE is read as reconcile reads it."""

    def test_a_task_that_is_not_done_gives_nothing(self):
        self.assertEqual(reverify.due(log(stale_record(1, 'r0'), stale_event(2, ['r0'])), VALUES), {})

    def test_a_done_task_whose_decision_does_not_accept_gives_nothing(self):
        for decision in ('REJECT', 'NEEDS_REVIEW'):
            with self.subTest(decision=decision):
                data = log(done(decision=decision), stale_record(2, 'r0'), stale_event(3, ['r0']))
                self.assertEqual(reverify.due(data, VALUES), {})

    def test_a_done_task_whose_decision_record_is_missing_gives_nothing(self):
        data = log(done(accepted=False), stale_record(2, 'r0'), stale_event(3, ['r0']))
        self.assertEqual(reverify.due(data, VALUES), {})

    def test_accepts_is_reconciles_own(self):
        cases = (None, [], {}, {'decision': 'ACCEPT'}, {'decision': 'REJECT'},
                 {'decision': 'NEEDS_REVIEW', 'next_task_state': 'ACCEPTED', 'approval_record': 'ap-1'},
                 {'decision': 'NEEDS_REVIEW', 'next_task_state': 'ACCEPTED', 'approval_record': ' '},
                 {'decision': 'NEEDS_REVIEW', 'next_task_state': 'ACCEPTED'},
                 {'decision': 'NEEDS_REVIEW', 'next_task_state': 'REWORK', 'approval_record': 'ap-1'})
        for record in cases:
            with self.subTest(record=record):
                self.assertEqual(reverify._accepts(record), reconcile.accepts(record))


class Due(unittest.TestCase):
    """AC1: the due entries."""

    def test_a_stale_id_of_a_done_task_is_due_with_its_facts(self):
        self.assertEqual(reverify.due(base(), VALUES), {TASK: {'due': [
            {'record_id': 'r0', 'reason': 'commit', 'event_id': stale._event_id(TASK, C1, 'commit'),
             'evidence_type': 'test_result', 'gate': 'G2'}], 'failed': []}})

    def test_the_later_event_counts_when_two_list_one_id(self):
        data = log(done(), stale_event(2, ['r0'], commit=C1), stale_event(3, ['r0'], commit=C2))
        got = reverify.due(data, VALUES)[TASK]['due']
        self.assertEqual([d['event_id'] for d in got], [stale._event_id(TASK, C2, 'commit')])

    def test_the_output_is_by_task_then_record_id(self):
        """OTHER's event comes first in the log and lists r0, so neither the log order nor an order by record id
        alone puts TASK first; only the order by task, then record id, does."""
        data = log(done(1, OTHER), done(2), stale_event(3, ['r0'], task=OTHER),
                   stale_event(4, ['r2', 'r1'], task=TASK))
        got = reverify.due(data, VALUES)
        self.assertEqual(list(got), [TASK, OTHER])
        self.assertEqual([d['record_id'] for d in got[TASK]['due']], ['r1', 'r2'])

    def test_an_answer_that_a_later_event_lists_is_due_in_its_turn(self):
        data = base(answer(4, 'a1'), stale_event(5, ['a1'], reason='intent_version', commit=C2))
        got = reverify.due(data, VALUES)[TASK]
        self.assertEqual([d['record_id'] for d in got['due']], ['a1'])

    def test_a_duplicate_event_id_is_ignored(self):
        """The first of two events with one event_id counts: an answer between them answers the id, and the repeat
        after it is left out (without the dedupe the repeat would be the latest listing and the id due again)."""
        e = stale_event(3, ['r0'])
        data = log(done(), stale_record(2, 'r0'), e, answer(4, 'a1'), e)
        self.assertEqual(reverify.due(data, VALUES), {})

    def test_an_event_with_a_task_id_out_of_form_is_left_out(self):
        odd = ev('evidence.stale', 9, {'records': ['r0'], 'reason': 'commit'}, ['TASK-001'], 'x9')
        self.assertEqual(reverify.due(base(odd), VALUES), reverify.due(base(), VALUES))


class Answers(unittest.TestCase):
    """AC2: each condition of an answer, and each only."""

    def test_a_record_that_meets_every_condition_answers(self):
        self.assertEqual(reverify.due(base(answer(4, 'a1')), VALUES), {})

    def test_refers_to_must_be_the_id(self):
        self.assertEqual(len(reverify.due(base(answer(4, 'a1', refers='x')), VALUES)[TASK]['due']), 1)

    def test_the_commit_must_be_the_trigger_commit_of_the_event(self):
        self.assertEqual(len(reverify.due(base(answer(4, 'a1', commit=C2)), VALUES)[TASK]['due']), 1)

    def test_the_intent_versions_must_be_current_and_not_empty(self):
        for versions in ({}, {'docs/a.md': 'v1'}, {'docs/gone.md': 'v2'}, 'v2', None):
            with self.subTest(versions=versions):
                got = reverify.due(base(answer(4, 'a1', intent_versions=versions)), VALUES)
                self.assertEqual(len(got[TASK]['due']), 1)

    def test_a_task_without_current_versions_answers_nothing(self):
        values = {'articles': [], 'tasks': {}}
        self.assertEqual(len(reverify.due(base(answer(4, 'a1')), values)[TASK]['due']), 1)

    def test_an_agent_declared_record_does_not_answer(self):
        got = reverify.due(base(answer(4, 'a1', source_class='agent_declared')), VALUES)
        self.assertEqual(len(got[TASK]['due']), 1)

    def test_a_record_with_no_source_class_does_not_answer(self):
        self.assertEqual(len(reverify.due(base(answer(4, 'a1', source_class=None)), VALUES)[TASK]['due']), 1)

    def test_a_record_with_no_outcome_does_not_answer(self):
        for outcome in (None, 'unknown'):
            with self.subTest(outcome=outcome):
                self.assertEqual(len(reverify.due(base(answer(4, 'a1', outcome=outcome)), VALUES)[TASK]['due']), 1)

    def test_a_record_before_the_latest_event_does_not_answer(self):
        data = log(done(), stale_record(2, 'r0'), answer(3, 'a1'), stale_event(4, ['r0']))
        self.assertEqual(len(reverify.due(data, VALUES)[TASK]['due']), 1)

    def test_a_record_of_another_task_does_not_answer(self):
        data = base(answer(4, 'a1', task=OTHER))
        self.assertEqual(len(reverify.due(data, VALUES)[TASK]['due']), 1)

    def test_the_last_answer_counts(self):
        self.assertEqual(reverify.due(base(answer(4, 'a1', outcome='fail'), answer(5, 'a2')), VALUES), {})
        got = reverify.due(base(answer(4, 'a1'), answer(5, 'a2', outcome='fail')), VALUES)
        self.assertEqual(got, {TASK: {'due': [], 'failed': [{'record_id': 'a2', 'refers_to': 'r0'}]}})


class Failed(unittest.TestCase):
    """AC3: failed answers."""

    def test_a_fail_and_a_blocking_answer_end_due_and_are_listed(self):
        for outcome in ('fail', 'blocking'):
            with self.subTest(outcome=outcome):
                got = reverify.due(base(answer(4, 'a1', outcome=outcome)), VALUES)
                self.assertEqual(got, {TASK: {'due': [], 'failed': [{'record_id': 'a1', 'refers_to': 'r0'}]}})

    def test_a_pass_answer_is_not_listed(self):
        self.assertEqual(reverify.due(base(answer(4, 'a1')), VALUES), {})


class Forms(unittest.TestCase):
    """The refusals of form, and the purity of the module (AC3)."""

    def test_a_log_that_is_not_bytes_or_not_json_raises_value_error(self):
        for bad in ('text', b'{"type": 1}\n', b'not json\n', b'[1]\n', b'\xff\n'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    reverify.due(bad, VALUES)

    def test_values_that_is_not_a_mapping_with_tasks_raises_value_error(self):
        for bad in (None, [], {}, {'tasks': []}):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    reverify.due(base(), bad)

    def test_the_inputs_are_not_changed(self):
        values = json.loads(json.dumps(VALUES))
        reverify.due(base(answer(4, 'a1', outcome='fail')), values)
        self.assertEqual(values, VALUES)

    def test_the_module_imports_only_json_and_stale(self):
        names = set()
        for node in ast.walk(ast.parse(inspect.getsource(reverify))):
            if isinstance(node, ast.Import):
                names.update(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.update((node.module or '') + '.' + a.name for a in node.names)
        self.assertEqual(names, {'json', 'aieos_bootstrap.stale'})


class Binding(unittest.TestCase):
    """AC4: the id that reverify derives is the id of the event stale.stale produces."""

    def test_the_event_id_is_stale_stales_own(self):
        out = stale.stale({'task_id': TASK, 'accepted_commit': C2, 'trigger_commit': C1,
                           'records': [{'record_id': 'r0', 'commit': C2, 'intent_versions': {'docs/a.md': 'v1'}}],
                           'intent_current': CURRENT, 'read_set': [], 'read_set_estimate': False,
                           'base_commits': [], 'earlier_events': []})
        self.assertIsNone(out['error'])
        event = out['events'][0]
        line = ev('evidence.stale', 3, event['payload'], TASK, event['event_id'])
        data = log(done(), stale_record(2, 'r0'), line, answer(4, 'a1', commit=C1))
        self.assertEqual(reverify.due(data, VALUES), {})
        other = log(done(), stale_record(2, 'r0'), line, answer(4, 'a1', commit=C2))
        self.assertEqual(len(reverify.due(other, VALUES)[TASK]['due']), 1)


if __name__ == '__main__':
    unittest.main()
