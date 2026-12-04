"""Unit tests of the commit-model supplier (task TASK-205; DEF-0175; specification 1 section 5.1 and specification 2
section 10 point 11 (D), revision 21): the payload key requested_model in the record checker, the commit_models of the
facts and submit.submit's keyword (the keyword capture_and_submit passes on is tested in test_capture_submit.py). Every
effect is a stand-in; no test writes or reads a file, starts a process or reads a clock. Each test names its criteria."""

import datetime
import pathlib
import unittest

from aieos_bootstrap import derived_facts
from aieos_bootstrap import evaluation
from aieos_bootstrap import records
from aieos_bootstrap import submit

CONTRACT = b'task: TASK-7\nverification_plan:\n  - {gate: G1, check: build}\n'
COMMIT = 'a' * 40
OTHER = 'b' * 40
TASK = 'TASK-7'
FENCE = {'epoch': 'e1', 'counter': 3}
NOW = datetime.datetime(2026, 12, 4, 8, 0, 0, tzinfo=datetime.timezone.utc)
# an absolute path on every platform (the CI runs Linux); nothing is read or written there
FS_ROOT = str(pathlib.Path(__file__).resolve().parents[2] / 'no-such-state-root')


def payload(commit=COMMIT, compensating=False, **more):
    return dict({'commit': commit, 'compensating': compensating}, **more)


def submitted(body, task=TASK, **more):
    return dict({'type': 'task.submitted', 'task_id': task, 'payload': body}, **more)


def models(events):
    got = derived_facts.derived_facts(events, TASK, [])
    return got['facts']['commit_models']


class Checker(unittest.TestCase):
    def check(self, body):
        return records.check_payload('task.submitted', body)

    def test_the_key_is_taken_on_a_submission_that_is_not_compensating(self):
        """AC2: with and without the key a submission that is not compensating has no finding."""
        for body in (payload(), payload(requested_model='claude-opus-5-5')):
            self.assertEqual(self.check(body), [], body)

    def test_a_wrong_value_a_compensating_one_and_another_key_are_findings(self):
        """AC2: an empty or non-text value, the key on a compensating event and any other key are findings."""
        for body in (payload(requested_model=''), payload(requested_model=3),
                     payload(compensating=True, requested_model='m'), payload(model='m')):
            self.assertTrue(self.check(body), body)


class Facts(unittest.TestCase):
    def test_one_fenced_submission_with_a_model_gives_one_entry(self):
        """AC3: the entry, only for the task's own submissions."""
        events = [submitted(payload(requested_model='m1'), fencing_token=FENCE),
                  submitted(payload(OTHER, requested_model='m2'), task='TASK-8', fencing_token=FENCE)]
        self.assertEqual(models(events), [{'commit': COMMIT, 'model': 'm1'}])

    def test_two_commits_of_one_task_are_grouped_apart(self):
        """TASK-206 AC5 (carried from TASK-205): in one task, a commit with a model keeps its entry while another commit
        without one gets none, and two commits with two models give two entries."""
        good = submitted(payload(requested_model='m1'), fencing_token=FENCE)
        self.assertEqual(models([good, submitted(payload(OTHER), fencing_token=FENCE)]),
                         [{'commit': COMMIT, 'model': 'm1'}])
        both = models([good, submitted(payload(OTHER, requested_model='m2'), fencing_token=FENCE)])
        self.assertEqual(sorted(both, key=lambda e: e['commit']),
                         [{'commit': COMMIT, 'model': 'm1'}, {'commit': OTHER, 'model': 'm2'}])

    def test_no_entry_without_every_condition(self):
        """AC3: no key, no fencing token, a compensating event, two models, or one with and one without give no entry."""
        good = submitted(payload(requested_model='m1'), fencing_token=FENCE)
        for events in ([submitted(payload(), fencing_token=FENCE)], [submitted(payload(requested_model='m1'))],
                       [submitted(payload(compensating=True, requested_model='m1'), fencing_token=FENCE)],
                       [good, submitted(payload(requested_model='m2'), fencing_token=FENCE)],
                       [good, submitted(payload(), fencing_token=FENCE)],
                       [good, submitted(payload(compensating=True))]):
            self.assertEqual(models(events), [], events)


class Written:
    result, reason, seq, line, findings = 'appended', None, 1, b'x', ()
    refusal = None


class Submit(unittest.TestCase):
    def run_submit(self, **keywords):
        calls = []
        message = 'AIEOS task submission %s\n\nbody\n\nAIEOS-Task: %s\nAIEOS-Fence: e1:3\n' % (TASK, TASK)
        commit = ('tree %s\nauthor a <a> 1 +0000\ncommitter a <a> 1 +0000\n\n%s' % ('c' * 40, message)).encode()

        def read(repo, argv):
            return {'exit': 0, 'out': b'commit\n' if argv[1] == '-t' else commit, 'err': b'', 'error': None}

        def append(*args, **kw):
            calls.append((args, kw))
            return Written()

        answer = submit.submit(FS_ROOT, FS_ROOT, COMMIT, TASK, 'ev-1', 'made up', NOW, read=read,
                               append=append, release=lambda *a: {'result': 'done', 'findings': []},
                               held=lambda *a: None, **keywords)
        return answer, calls

    def test_the_model_goes_into_the_payload_only_when_given(self):
        """AC4: without the keyword the payload is as before; with it the payload also holds requested_model."""
        _, calls = self.run_submit()
        self.assertEqual(calls[0][0][2], payload())
        _, calls = self.run_submit(requested_model='m1')
        self.assertEqual(calls[0][0][2], payload(requested_model='m1'))

    def test_a_value_out_of_form_is_refused_before_anything(self):
        """AC4: an empty or non-text value is an argument refusal with nothing appended."""
        for value in ('', 3):
            answer, calls = self.run_submit(requested_model=value)
            self.assertEqual((answer['result'], answer['reason'], calls), ('refused', 'argument', []), value)
            self.assertEqual(answer['findings'], ['argument: requested_model is neither None nor a non-empty string'], value)


class Channel(unittest.TestCase):
    def standing(self, implementer, requested='m1'):
        sha = 'e' * 64
        held = {'record_id': 'held-decision-D-1-' + sha, 'fact_kind': 'observation',
                'source_class': 'deterministic_tool_local', 'recorder': 'made up', 'subject': TASK,
                'evidence_type': 'held_decision',
                'held_decision': {'decision_id': 'D-1', 'file_sha256': sha, 'model': 'm', 'session': 's', 'line': 1}}
        review = {'record_id': 'w', 'fact_kind': 'observation', 'source_class': 'same_lineage_review',
                  'recorder': 'made up', 'subject': TASK, 'commit': COMMIT, 'intent_versions': {'SPEC-001': 'v1'},
                  'outcome': 'pass', 'evidence_type': 'other_model_review', 'dimension': 'architecture',
                  'decision_ref': 'D-1', 'models': {'reviewer': 'r1', 'implementer': implementer}}
        body = payload() if requested is None else payload(requested_model=requested)
        events = [submitted(body, fencing_token=FENCE),
                  {'type': 'record.added', 'task_id': TASK, 'payload': held},
                  {'type': 'record.added', 'task_id': TASK, 'payload': review}]
        self.assertEqual(records.check_record(review), [])
        judged, _ = evaluation._channel(events, TASK, CONTRACT, [held, review], [held, review])
        return judged[1]['source_class']

    def test_a_way2_review_keeps_its_class_only_when_the_model_matches(self):
        """AC5: with a held decision, a way-2 review whose models.implementer is the requested model keeps its class; another
        implementer, or a submission without the key, lowers it."""
        self.assertEqual(self.standing('m1'), 'same_lineage_review')
        self.assertEqual(self.standing('m2'), 'agent_declared')
        self.assertEqual(self.standing('m1', requested=None), 'agent_declared')


if __name__ == '__main__':
    unittest.main()
