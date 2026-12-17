"""Unit tests of aieos_bootstrap.recovery (TASK-009 AC12, rules R1 to R8), all in memory except the import check,
which reads the module's own source; every rule has at least one passing case and one failing case."""

import ast
import copy
import datetime
import hashlib
import inspect
import pathlib
import sys
import unittest

from aieos_bootstrap import eventlog, records, recovery

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 10, 11, 12, 0, 0, tzinfo=UTC)
H64 = '0123456789abcdef' * 4
TASK = 'TASK-009'
OTHER = 'TASK-010'
TOKEN = {'epoch': 'store-1', 'counter': 3}
REC = 'the recovery (aieos_bootstrap.recovery)'
C1 = '1' * 40
C2 = '2' * 40
C3 = '3' * 40
DRAFTED = {'contract_version': 'v1', 'contract_hash': H64}
SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'recovery.py'


def msg(task=TASK, fence='store-1:3', head='Do the work'):
    lines = [head, '']
    if task is not None:
        lines.append('AIEOS-Task: %s' % task)
    if fence is not None:
        lines.append('AIEOS-Fence: %s' % fence)
    return '\n'.join(lines) + '\n'


def commit(cid, **kw):
    return {'commit': cid, 'message': msg(**kw)}


def lease(task_id=TASK, token=None, expires_at=None):
    return {'task_id': task_id, 'fencing_token': dict(TOKEN) if token is None else token,
            'expires_at': T0 + datetime.timedelta(hours=1) if expires_at is None else expires_at}


def base_log(*tasks):
    log = b''
    for t in tasks or (TASK,):
        for kind, payload in (('task.drafted', DRAFTED),
                              ('task.approved', dict(DRAFTED, approval_record='rec-%s' % t))):
            r = eventlog.append(log, kind, payload, '%s-%s' % (kind, t), T0 - datetime.timedelta(hours=2), task_id=t)
            assert r.result == 'appended', r
            log = r.log
    return log


def submitted(log, cid, task_id=TASK, token=None):
    tok = dict(TOKEN) if token is None else token
    r = eventlog.append(log, 'task.submitted', {'commit': cid, 'compensating': False}, 'sub-' + cid,
                        T0 - datetime.timedelta(minutes=30), task_id=task_id, fencing_token=tok,
                        lease=lease(task_id, tok), recorder=REC, record_id='refusal-' + cid)
    assert r.result == 'appended', r
    return r.log


def row(cid, task_id=TASK, token=None):
    """A submission row of the local store in recovery.reconcile's form (task TASK-290)."""
    return {'commit': cid, 'task_id': task_id, 'fencing_token': dict(TOKEN) if token is None else token}


def rows_of(commits):
    """A submission row for every given commit whose trailer gives a task and a fence with no finding: run's default
    (task TASK-290), so that a counting lease compensates as it did before."""
    out = []
    for c in commits:
        trailer, bad = recovery.trailers(c['message'])
        if not bad and trailer['task'] is not None and trailer['fence'] is not None:
            out.append(row(c['commit'], trailer['task'], trailer['fence']))
    return out


def run(log=None, commits=(), leases=None, now=T0, submissions=None):
    commits = list(commits)
    return recovery.reconcile(base_log() if log is None else log, commits,
                              [lease()] if leases is None else leases, now, REC,
                              rows_of(commits) if submissions is None else submissions)


def kinds(r):
    return [(e['type'], e['task_id'], e['result']) for e in r.events]


class EntryTest(unittest.TestCase):  # R1 AC1
    def test_a_well_formed_call_returns_a_result(self):
        r = run(commits=[commit(C1)])
        self.assertIsInstance(r, recovery.RecoveryResult)
        self.assertEqual(r.findings, ())

    def test_argument_forms_are_refused_before_anything_is_decided(self):
        bad = [
            dict(log='text'), dict(commits='x'), dict(commits=[{'commit': C1}]),
            dict(commits=[{'commit': 'ABC', 'message': ''}]), dict(commits=[{'commit': C1, 'message': 3}]),
            dict(leases='x'), dict(leases=[{'task_id': TASK}]),
            dict(leases=[lease(expires_at=datetime.datetime(2026, 10, 11))]),
            dict(now=datetime.datetime(2026, 10, 11)), dict(recorder=''),
            dict(now=T0.astimezone(datetime.timezone(datetime.timedelta(hours=7)))),
            dict(leases=[lease(expires_at=(T0 + datetime.timedelta(hours=1)).astimezone(
                datetime.timezone(datetime.timedelta(hours=7))))]),
            dict(commits=[{'commit': C1, 'message': '', 'x': 1}]), dict(leases=[dict(lease(), extra=1)]),
            dict(recorder=7), dict(commits=(commit(C1),)),
        ]
        for b in bad:
            args = dict(log=base_log(), commits=[], leases=[], now=T0, recorder=REC, submissions=[])
            args.update(b)
            with self.subTest(b=sorted(b)):
                with self.assertRaises((TypeError, ValueError)):
                    recovery.reconcile(**args)

    def test_a_damaged_log_is_never_extended(self):
        for damaged in (b'not json\n', base_log()[:-1]):
            with self.subTest(damaged=damaged[:12]):
                r = run(log=damaged, commits=[commit(C1)])
                self.assertEqual(r.log, damaged)
                self.assertEqual(r.events, ())
                self.assertTrue(r.findings and all(f.startswith('log: ') for f in r.findings))

    def test_the_arguments_are_not_changed(self):
        log = base_log()
        commits = [commit(C1), commit(C2)]
        leases = [lease(), lease(expires_at=T0)]
        rows = rows_of(commits)
        before = (bytes(log), copy.deepcopy(commits), copy.deepcopy(leases), copy.deepcopy(rows))
        recovery.reconcile(log, commits, leases, T0, REC, rows)
        self.assertEqual((log, commits, leases, rows), before)


class TrailerTest(unittest.TestCase):  # R2 AC2
    def test_both_trailers(self):
        t, f = recovery.trailers(msg())
        self.assertEqual((t, f), ({'task': TASK, 'fence': {'epoch': 'store-1', 'counter': 3}}, []))

    def test_an_epoch_with_a_colon_takes_the_text_before_the_last(self):
        t, _ = recovery.trailers(msg(fence='a:b:7'))
        self.assertEqual(t['fence'], {'epoch': 'a:b', 'counter': 7})

    def test_each_absent(self):
        self.assertEqual(recovery.trailers(msg(task=None))[0], {'task': None, 'fence': {'epoch': 'store-1', 'counter': 3}})
        self.assertEqual(recovery.trailers(msg(fence=None))[0], {'task': TASK, 'fence': None})
        self.assertEqual(recovery.trailers('no trailers'), ({'task': None, 'fence': None}, []))

    def test_each_malformed(self):
        for m in (msg(task='task-9'), msg(fence='store-1'), msg(fence='store-1:x'), msg(fence=':3'),
                  msg(fence='store-1:-1')):
            with self.subTest(m=m):
                self.assertTrue(recovery.trailers(m)[1])

    def test_a_key_twice(self):
        m = msg() + 'AIEOS-Task: TASK-010\n'
        self.assertTrue(any('given 2 times' in f for f in recovery.trailers(m)[1]))

    def test_a_key_outside_the_last_paragraph_gives_a_finding(self):  # D-393 C2
        for m in ('Head\n\nAIEOS-Task: TASK-009\n\nCo-Authored-By: someone\n',
                  'Head\n\naieos-fence: store-1:3\n\nAIEOS-Task: TASK-009\n'):
            with self.subTest(m=m):
                findings = recovery.trailers(m)[1]
                self.assertTrue(any('outside the last paragraph' in f for f in findings), findings)

    def test_a_key_in_another_letter_case_gives_a_finding(self):  # D-393 C2
        for m in ('Head\n\naieos-task: TASK-009\n', 'Head\n\nAIEOS-Task: TASK-009\nAIEOS-FENCE: store-1:3\n'):
            with self.subTest(m=m):
                self.assertTrue(any('is not spelled' in f for f in recovery.trailers(m)[1]))

    def test_a_body_line_that_only_mentions_the_key_mid_line_gives_no_finding(self):
        m = 'Head\n\nThe commit carries "AIEOS-Task: TASK-009" in its trailer.\n\nAIEOS-Task: TASK-009\n'
        self.assertEqual(recovery.trailers(m), ({'task': TASK, 'fence': None}, []))

    def test_an_inexact_task_line_gives_a_finding_and_no_task(self):
        """TASK-183 AC6: each inexact task line gives a finding naming the task key, no task and no event."""
        for line in ('AIEOS-Task:TASK-009', 'AIEOS-Task: TASK-009\r', ' AIEOS-Task: TASK-009', 'AIEOS-Task: TASK-009 ',
                     'AIEOS-Task:  TASK-009', 'AIEOS-Task : TASK-009'):
            m = 'Head\n\n%s\n' % line
            with self.subTest(line=line):
                t, findings = recovery.trailers(m)
                self.assertIsNone(t['task'])
                self.assertTrue(findings and all('AIEOS-Task' in f for f in findings), findings)
                r = run(commits=[{'commit': C1, 'message': m}])
                self.assertEqual(r.events, ())
                self.assertTrue(r.findings)

    def test_an_inexact_fence_line_keeps_the_task_and_gives_no_fence(self):
        """TASK-183 AC6: a finding on the fence key alone keeps the task, gives no fence, and reconcile makes no
        event."""
        for line in ('AIEOS-Fence:store-1:3', 'AIEOS-Fence: store-1:3\r', ' AIEOS-Fence: store-1:3',
                     'AIEOS-Fence: store-1:3 ', 'AIEOS-Fence:  store-1:3', 'AIEOS-Fence: store-1 :3'):
            m = 'Head\n\nAIEOS-Task: TASK-009\n%s\n' % line
            with self.subTest(line=line):
                t, findings = recovery.trailers(m)
                self.assertEqual(t, {'task': TASK, 'fence': None})
                self.assertTrue(findings and all('AIEOS-Task' not in f for f in findings), findings)
                self.assertEqual(run(commits=[{'commit': C1, 'message': m}]).events, ())

    def test_the_exact_lines_are_read(self):
        """TASK-183 AC6: the exact lines are read, an epoch holding a space or ":" included."""
        m = 'Head\n\nAIEOS-Task: TASK-009\nAIEOS-Fence: a b:c:7\n'
        self.assertEqual(recovery.trailers(m),
                         ({'task': TASK, 'fence': {'epoch': 'a b:c', 'counter': 7}}, []))

    def test_a_task_finding_from_an_earlier_paragraph_gives_no_task(self):
        """TASK-183 AC6: an exact task line in the last paragraph gives no task when another stands earlier."""
        m = 'Head\n\nAIEOS-Task: TASK-010\n\nAIEOS-Task: TASK-009\n'
        self.assertIsNone(recovery.trailers(m)[0]['task'])

    def test_a_fence_finding_beside_an_exact_fence_line_gives_no_fence(self):
        """TASK-183 AC6: a finding on the fence key keeps the task and gives no fence, also when the last paragraph
        holds an exact fence line and the finding comes from another line."""
        for m in ('Head\n\nAIEOS-Fence: store-1:4\n\nAIEOS-Task: TASK-009\nAIEOS-Fence: store-1:3\n',
                  'Head\n\nAIEOS-Task: TASK-009\nAIEOS-Fence: store-1:3\nAIEOS-FENCE: store-1:4\n'):
            with self.subTest(m=m):
                t, findings = recovery.trailers(m)
                self.assertEqual(t, {'task': TASK, 'fence': None})
                self.assertTrue(findings)

    def test_the_module_says_which_lines_give_a_value(self):
        """TASK-183 AC6: the module docstring states the exact lines and no longer reads a leading space."""
        doc = ' '.join(recovery.__doc__.split())
        self.assertIn('is exactly "AIEOS-Task: " followed by TASK- and digits', doc)
        self.assertNotIn('only leading spaces before it is read', doc)

    def test_a_message_not_a_string(self):
        with self.assertRaises(TypeError):
            recovery.trailers(b'x')


class StepOneTest(unittest.TestCase):  # R3 AC3
    def test_a_held_unexpired_lease_gives_the_compensating_submission(self):
        r = run(commits=[commit(C1)])
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended')])
        last = records.check_log(r.log).lines[-1].event
        self.assertEqual(last['payload'], {'commit': C1, 'compensating': True})
        self.assertEqual(last['fencing_token'], TOKEN)

    def assert_observation(self, r, cid=C1, task_id=TASK):
        self.assertEqual(kinds(r), [('record.added', task_id, 'appended')])
        last = records.check_log(r.log).lines[-1].event
        self.assertEqual(last['payload'], recovery.observation(cid, task_id, REC))
        self.assertEqual(last['task_id'], task_id)
        self.assertNotIn('fencing_token', last)

    def test_another_token_gives_the_observation(self):
        self.assert_observation(run(commits=[commit(C1, fence='store-1:4')]))

    def test_a_token_equal_in_counter_but_another_epoch_gives_the_observation(self):  # D-391 C4 (i)
        self.assert_observation(run(commits=[commit(C1, fence='store-2:3')]))

    def test_an_integer_epoch_is_another_token(self):
        self.assert_observation(run(commits=[commit(C1, fence='1:3')], leases=[lease(token={'epoch': 1, 'counter': 3})]))

    def test_a_lease_on_another_task_gives_the_observation(self):
        self.assert_observation(run(commits=[commit(C1)], leases=[lease(task_id=OTHER)]))

    def test_a_lease_still_in_the_store_but_expired_gives_the_observation(self):  # D-390 C2 (a), reading (t1)
        for at in (T0, T0 - datetime.timedelta(seconds=1)):
            with self.subTest(expires_at=at):
                r = run(commits=[commit(C1)], leases=[lease(expires_at=at)])
                self.assert_observation(r)
                self.assertEqual(len(r.expired), 1)

    def test_a_lost_store_gives_the_observation(self):
        self.assert_observation(run(commits=[commit(C1)], leases=[]))

    def test_no_fence_gives_the_observation(self):
        self.assert_observation(run(commits=[commit(C1, fence=None)]))

    def test_a_malformed_trailer_gives_a_finding_and_no_event(self):
        r = run(commits=[commit(C1, fence='bad')])
        self.assertEqual(r.events, ())
        self.assertTrue(any(C1 in f for f in r.findings))

    def test_a_misplaced_or_miscased_key_gives_a_finding_and_no_event(self):  # D-393 C2
        for m in ('Work\n\nAIEOS-Task: TASK-009\nAIEOS-Fence: store-1:3\n\nCo-Authored-By: someone\n',
                  'Work\n\naieos-task: TASK-009\nAIEOS-Fence: store-1:3\n'):
            with self.subTest(m=m):
                r = run(commits=[{'commit': C1, 'message': m}])
                self.assertEqual((r.events, r.log), ((), base_log()))
                self.assertTrue(any(C1 in f for f in r.findings))

    def test_two_commits_of_one_task_under_one_lease(self):  # D-390 C2 (b)
        r = run(commits=[commit(C1), commit(C2)])
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended'), ('record.added', TASK, 'appended')])
        ev = [l.event for l in records.check_log(r.log).lines[-2:]]
        self.assertEqual((ev[0]['payload']['commit'], ev[1]['payload']['refers_to']), (C1, C2))

    def test_a_line_appended_in_this_start_counts_its_pair_as_used(self):
        """DEF-0232 (11) (TASK-303): with a row for both commits, the second commit of the pair gets the observation,
        since the compensating line appended for the first counts as a task.submitted line."""
        r = run(commits=[commit(C1), commit(C2)], submissions=[row(C1), row(C2)])
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended'), ('record.added', TASK, 'appended')])

    def test_the_commits_are_judged_in_the_given_order(self):  # D-390 C2 (c)
        r = run(commits=[commit(C2), commit(C1)])
        ev = [l.event for l in records.check_log(r.log).lines[-2:]]
        self.assertEqual((ev[0]['type'], ev[0]['payload']['commit']), ('task.submitted', C2))
        self.assertEqual((ev[1]['type'], ev[1]['payload']['refers_to']), ('record.added', C1))

    def test_a_lease_whose_token_the_log_already_submitted_does_not_count(self):
        log = submitted(base_log(), C1)
        r = run(log=log, commits=[commit(C1), commit(C2)])
        self.assertEqual(kinds(r), [('record.added', TASK, 'appended')])

    def test_a_commit_already_submitted_is_skipped(self):
        r = run(log=submitted(base_log(), C1), commits=[commit(C1)])
        self.assertEqual((r.events, r.findings), ((), ()))

    def test_a_commit_naming_no_task_is_left_alone(self):
        r = run(commits=[commit(C1, task=None, fence=None)])
        self.assertEqual((r.events, r.findings, r.log), ((), (), base_log()))

    def test_several_tasks(self):
        log = base_log(TASK, OTHER)
        r = run(log=log, commits=[commit(C1), commit(C2, task=OTHER, fence='store-1:4')],
                leases=[lease(), lease(OTHER, {'epoch': 'store-1', 'counter': 4})])
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended'), ('task.submitted', OTHER, 'appended')])


class StepTwoAndFourTest(unittest.TestCase):  # R4 AC4
    def test_a_submission_whose_commit_is_not_given_is_reported_and_the_log_not_rewritten(self):
        log = submitted(base_log(), C3)
        r = run(log=log, commits=[])
        self.assertEqual((r.log, r.events), (log, ()))
        self.assertTrue(any('step 2' in f and C3 in f for f in r.findings))

    def test_a_given_submitted_commit_is_not_reported(self):
        r = run(log=submitted(base_log(), C3), commits=[commit(C3)])
        self.assertFalse(any('step 2' in f for f in r.findings))

    def test_an_observation_the_log_holds_is_a_duplicate(self):
        first = run(commits=[commit(C1)], leases=[])
        again = run(log=first.log, commits=[commit(C1)], leases=[])
        self.assertEqual(kinds(again), [('record.added', TASK, 'duplicate')])
        self.assertEqual(again.log, first.log)


class StepTwoAgreementTest(unittest.TestCase):  # DEF-0213
    """An event names its commit only when the commit's trailer gives the same task and the same token."""

    def assert_one_step_two(self, r, cid):
        found = [f for f in r.findings if f.startswith('step 2')]
        self.assertEqual(len(found), 1, r.findings)
        self.assertIn(cid, found[0])
        self.assertIn('trailer does not give the same task and token', found[0])

    def test_an_event_naming_a_commit_without_a_fence_is_reported(self):
        """DEF-0213 (REPRO F1): the line of a submission names a commit that carries no fence: it is reported and names
        nothing, and the commit gets the observation of an unfenced write."""
        r = run(log=submitted(base_log(), C1), commits=[commit(C1, fence=None)], leases=[])
        self.assert_one_step_two(r, C1)
        self.assertEqual(kinds(r), [('record.added', TASK, 'appended')])

    def test_an_event_naming_a_commit_of_another_task_is_reported(self):
        """The event is of OTHER, the commit's trailer names TASK: reported; the commit is judged by step 1 under TASK
        and its own held lease counts."""
        r = run(log=submitted(base_log(TASK, OTHER), C1, task_id=OTHER), commits=[commit(C1)])
        self.assert_one_step_two(r, C1)
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended')])

    def test_an_event_with_another_token_than_the_trailer_is_reported(self):
        """The event carries counter 4, the commit's trailer counter 3: reported; the commit is judged by step 1 under
        its own token and the held lease of counter 3 counts."""
        other = {'epoch': 'store-1', 'counter': 4}
        r = run(log=submitted(base_log(), C1, token=other), commits=[commit(C1)])
        self.assert_one_step_two(r, C1)
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended')])
        event = records.check_log(r.log).lines[-1].event
        self.assertEqual((event['payload']['commit'], event['fencing_token']['counter']), (C1, 3))

    def test_an_event_naming_a_commit_that_gives_no_task_is_reported(self):
        """TASK-301: a commit with no task line, or with a finding on the task key, is named by no event."""
        for message in (msg(task=None), 'Do the work\n\nAIEOS-Task:TASK-009\nAIEOS-Fence: store-1:3\n'):
            with self.subTest(message=message):
                r = run(log=submitted(base_log(), C1), commits=[{'commit': C1, 'message': message}])
                self.assert_one_step_two(r, C1)
                self.assertEqual(r.named, frozenset())

    def test_an_integer_epoch_of_an_event_disagrees_with_the_trailer(self):
        """TASK-301: the event's epoch 1 and the trailer's epoch text "1" are different tokens."""
        log = submitted(base_log(), C1, token={'epoch': 1, 'counter': 3})
        r = run(log=log, commits=[commit(C1, fence='1:3')], leases=[])
        self.assert_one_step_two(r, C1)
        self.assertEqual(kinds(r), [('record.added', TASK, 'appended')])

    def test_an_event_agreeing_with_its_commit_gives_no_finding(self):
        """The control of the reports above: an agreeing event gives no finding and no event."""
        r = run(log=submitted(base_log(), C1), commits=[commit(C1)])
        self.assertEqual((r.events, r.findings), ((), ()))

    def test_an_event_naming_a_commit_with_a_trailer_finding_is_reported(self):
        """A fence finding alone: the event is reported, the trailer finding is given and nothing is appended."""
        r = run(log=submitted(base_log(), C1), commits=[commit(C1, fence='bad')])
        self.assert_one_step_two(r, C1)
        self.assertTrue(any(f.startswith('commit %s: trailer' % C1) for f in r.findings), r.findings)
        self.assertEqual(r.events, ())

    def test_a_disagreeing_event_still_uses_its_token(self):
        """D2: the token of an event that names nothing is still used, so a second commit under that token gets the
        observation, not a compensating submission."""
        log = submitted(base_log(), C1)
        r = run(log=log, commits=[commit(C1, fence=None), commit(C2)])
        self.assert_one_step_two(r, C1)
        self.assertEqual(kinds(r), [('record.added', TASK, 'appended'), ('record.added', TASK, 'appended')])

    def test_the_module_states_the_agreement_rule(self):
        doc = ' '.join(recovery.__doc__.split())
        self.assertIn('names its commit only when the trailer of that commit gives the same task and the same fencing '
                      'token', doc)


class StepTwoRowTest(unittest.TestCase):  # task TASK-299, DEF-0213
    """Specification 1 revision 8 section 7 step 2: a task.submitted line past the watermark names its commit only with
    a submission row of that commit, task and token."""

    NAMED = frozenset({(TASK, recovery._token_text(TOKEN))})

    def given(self, log, mark_length, rows=(), commits=None):
        return recovery.reconcile(log, [commit(C1)] if commits is None else commits, [lease()], T0, REC, list(rows),
                                  mark_length=mark_length)

    def assert_names_nothing(self, r):
        self.assertEqual(r.named, frozenset())
        self.assertEqual(len([f for f in r.findings if 'past the watermark' in f and C1 in f]), 1, r.findings)
        self.assertEqual(kinds(r), [('record.added', TASK, 'appended')])

    def test_a_line_past_the_watermark_without_its_row_names_nothing(self):
        """TASK-299: the line is reported, names nothing, and its commit gets the observation."""
        self.assert_names_nothing(self.given(submitted(base_log(), C1), len(base_log())))

    def test_a_line_past_the_watermark_with_its_row_names_its_commit(self):
        """TASK-299: with the row of its commit, task and token the line names its commit."""
        r = self.given(submitted(base_log(), C1), len(base_log()), [row(C1)])
        self.assertEqual((r.events, r.findings, r.named), ((), (), self.NAMED))

    def test_a_line_at_or_before_the_watermark_needs_no_row(self):
        """TASK-299: a line that ends at or before the watermark, and any line when mark_length is None, needs none."""
        log = submitted(base_log(), C1)
        for mark_length in (len(log), len(log) + 5, None):
            with self.subTest(mark_length=mark_length):
                r = self.given(log, mark_length)
                self.assertEqual((r.events, r.findings, r.named), ((), (), self.NAMED))

    def test_a_line_ending_one_byte_past_the_watermark_is_past_it(self):
        """TASK-299: the boundary is the line's final LF."""
        log = submitted(base_log(), C1)
        self.assert_names_nothing(self.given(log, len(log) - 1))

    def test_only_the_lines_past_the_watermark_need_a_row(self):
        """TASK-299: with two submissions and the watermark between them, only the second needs its row."""
        first = submitted(base_log(TASK, OTHER), C1)
        both = submitted(first, C2, task_id=OTHER)
        r = self.given(both, len(first), commits=[commit(C1), commit(C2, task=OTHER)])
        self.assertEqual(r.named, self.NAMED)
        found = [f for f in r.findings if 'past the watermark' in f]
        self.assertEqual(len(found), 1, r.findings)
        self.assertIn(C2, found[0])

    def test_a_row_of_another_commit_task_or_token_does_not_count(self):
        """TASK-299: the row is of the same commit, task and token."""
        log = submitted(base_log(), C1)
        for other in (row(C2), row(C1, task_id=OTHER), row(C1, token={'epoch': 'store-1', 'counter': 4}),
                      row(C1, token={'epoch': 'store-2', 'counter': 3})):
            with self.subTest(row=other):
                self.assert_names_nothing(self.given(log, len(base_log()), [other]))

    def test_a_disagreeing_line_gives_no_name(self):
        """TASK-299: a line that disagrees with its commit's trailer is not in named, with its row or without."""
        for rows in ([row(C1)], []):
            with self.subTest(rows=rows):
                r = self.given(submitted(base_log(), C1), None, rows, commits=[commit(C1, fence=None)])
                self.assertEqual(r.named, frozenset())

    def test_a_commit_given_twice_is_refused(self):
        """TASK-301: one commit id twice raises ValueError before anything is decided."""
        with self.assertRaises(ValueError):
            self.given(base_log(), None, commits=[commit(C1), commit(C1, fence=None)])

    def test_a_compensating_line_of_this_start_is_named(self):
        """TASK-299: a line that step 1 appends is in named."""
        self.assertEqual(run(commits=[commit(C1)]).named, self.NAMED)

    def test_a_mark_length_out_of_form_is_refused(self):
        """TASK-299: mark_length is None or an int at least 0."""
        for bad in (-1, True, '3', 1.5):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    self.given(base_log(), bad)


class StepFiveAndAppendTest(unittest.TestCase):  # R5 AC5
    def test_expired_leases_are_returned_unchanged(self):
        leases = [lease(), lease(OTHER, expires_at=T0), lease(expires_at=T0 - datetime.timedelta(days=1))]
        r = run(leases=leases)
        self.assertEqual(list(r.expired), [leases[1], leases[2]])
        self.assertIs(r.expired[0], leases[1])

    def test_no_lease_expired(self):
        self.assertEqual(run().expired, ())

    def test_the_returned_log_is_the_given_bytes_followed_by_the_appended_lines(self):
        log = base_log()
        r = run(log=log, commits=[commit(C1), commit(C2)])
        self.assertTrue(r.log.startswith(log))
        self.assertEqual(r.log[len(log):].count(b'\n'), 2)

    def test_a_refused_append_is_reported_and_leaves_the_log(self):
        # An event_id already in the log under another event is refused by eventlog.append as a conflict.
        cid = C1
        log = base_log()
        other = eventlog.append(log, 'task.drafted', DRAFTED, recovery._id(cid, 'record.added'), T0, task_id=OTHER)
        log = other.log
        r = run(log=log, commits=[commit(cid)], leases=[])
        self.assertEqual((r.log, r.events), (log, ()))
        self.assertTrue(any('refused' in f and 'conflict' in f for f in r.findings))

    def test_no_append_is_refused_by_the_fence(self):
        # Only a counting lease gives a task.submitted, so the fence has nothing to refuse.
        for leases in ([lease()], [lease(expires_at=T0)], [lease(token={'epoch': 'store-1', 'counter': 4})], []):
            with self.subTest(leases=len(leases)):
                r = run(commits=[commit(C1)], leases=leases)
                self.assertEqual(r.findings, ())
                self.assertEqual(len(r.events), 1)


class IdsTest(unittest.TestCase):  # R6 AC6
    def test_the_formula(self):
        want = hashlib.sha256(('recovery\n%s\ntask.submitted' % C1).encode('utf-8')).hexdigest()
        r = run(commits=[commit(C1)])
        self.assertEqual(r.events[0]['event_id'], want)
        obs = recovery.observation(C2, TASK, REC)
        self.assertEqual(obs['record_id'], hashlib.sha256(('recovery\n%s\nunfenced_write' % C2).encode()).hexdigest())

    def test_the_ids_do_not_depend_on_the_time(self):
        a = run(commits=[commit(C1)])
        b = run(commits=[commit(C1)], now=T0 + datetime.timedelta(minutes=5))
        self.assertEqual(a.events[0]['event_id'], b.events[0]['event_id'])

    def test_a_second_reconcile_appends_nothing(self):
        commits = [commit(C1), commit(C2), commit(C3, fence=None)]
        first = run(commits=commits)
        again = run(log=first.log, commits=commits)
        self.assertEqual(again.log, first.log)
        self.assertTrue(all(e['result'] == 'duplicate' for e in again.events))


class CheckersTest(unittest.TestCase):  # R7 AC7
    def test_every_payload_and_log_has_no_finding(self):
        r = run(commits=[commit(C1), commit(C2), commit(C3, fence=None)])
        self.assertEqual(records.check_log(r.log).findings(), [])
        for line in records.check_log(r.log).lines:
            self.assertEqual(records.check_payload(line.event['type'], line.event['payload']), [])

    def test_a_damaged_log_has_findings(self):
        self.assertNotEqual(records.check_log(b'{}\n').findings(), [])


class ImportsTest(unittest.TestCase):  # R8 AC8
    def test_the_import_list(self):
        tree = ast.parse(SRC.read_text(encoding='utf-8'))
        names = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.extend('%s.%s' % (node.module, a.name) for a in node.names)
        allowed = {'aieos_bootstrap.eventlog', 'aieos_bootstrap.records'}
        bad = [n for n in names if n not in allowed and n.split('.')[0] not in sys.stdlib_module_names]
        self.assertEqual(bad, [])
        self.assertIn('aieos_bootstrap.eventlog', names)
        self.assertNotIn('aieos_bootstrap.conformance', names)

    def test_a_runner_import_would_be_caught(self):
        names = ['aieos_bootstrap.conformance']
        allowed = {'aieos_bootstrap.eventlog', 'aieos_bootstrap.records'}
        self.assertEqual([n for n in names if n not in allowed and n.split('.')[0] not in sys.stdlib_module_names],
                         names)


class StepOneRowTest(unittest.TestCase):  # task TASK-290, DEF-0214
    """Specification 1 revision 6 section 7 step 1: a counting lease compensates a commit only with a submission row of
    that commit, that task and that token."""

    def test_a_row_and_a_counting_lease_compensate(self):
        """TASK-290: a held, unexpired lease with the commit's token and a row of that commit, task and token give the
        compensating submission."""
        r = run(commits=[commit(C1)], submissions=[row(C1)])
        self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended')])
        self.assertEqual(r.findings, ())

    def test_a_counting_lease_and_no_row_record_nothing(self):
        """TASK-290: a held, unexpired lease with the commit's token and no row record nothing for the commit at this
        start: no event, no finding, the log unchanged."""
        r = run(commits=[commit(C1)], submissions=[])
        self.assertEqual((r.events, r.findings, r.log), ((), (), base_log()))

    def test_a_row_of_another_commit_task_or_token_does_not_compensate(self):
        """TASK-290: a row of another commit, of another task or of another token is no row of this commit: under a
        counting lease nothing is recorded."""
        for other in (row(C2), row(C1, task_id=OTHER), row(C1, token={'epoch': 'store-1', 'counter': 4}),
                      row(C1, token={'epoch': 'store-2', 'counter': 3})):
            with self.subTest(row=other):
                r = run(commits=[commit(C1)], submissions=[other])
                self.assertEqual((r.events, r.findings, r.log), ((), (), base_log()))

    def test_no_counting_lease_with_a_row_gives_the_observation(self):
        """TASK-290: with a row of the commit, no lease, a lease whose expiry is at or before now, or a lease with
        another token gives the observation of an unfenced write, as before."""
        for leases in ([], [lease(expires_at=T0)], [lease(expires_at=T0 - datetime.timedelta(seconds=1))],
                       [lease(token={'epoch': 'store-1', 'counter': 4})]):
            with self.subTest(leases=leases):
                r = run(commits=[commit(C1)], leases=leases, submissions=[row(C1)])
                self.assertEqual(kinds(r), [('record.added', TASK, 'appended')])
                last = records.check_log(r.log).lines[-1].event
                self.assertEqual(last['payload'], recovery.observation(C1, TASK, REC))

    def test_a_second_commit_under_a_used_token_still_gives_the_observation(self):
        """TASK-290: after a compensation under a token, a second commit of the task under that token gives the
        observation, with or without a row of its own."""
        for rows in ([row(C1)], [row(C1), row(C2)]):
            with self.subTest(rows=len(rows)):
                r = run(commits=[commit(C1), commit(C2)], submissions=rows)
                self.assertEqual(kinds(r), [('task.submitted', TASK, 'appended'), ('record.added', TASK, 'appended')])

    def test_the_module_states_the_row_rule(self):
        """TASK-290: the module docstring states step 1's row rule, the case that records nothing and that the rule
        closes DEF-0214."""
        doc = ' '.join(recovery.__doc__.split())
        for words in ('required since task TASK-290, the submission rows',
                      'a submission row of that commit, that task and that token is given',
                      'nothing, no event and no finding, at this start when a lease counts and no such row is given',
                      'task TASK-290 closes DEF-0214 by this rule'):
            with self.subTest(words=words):
                self.assertIn(words, doc)


class SubmissionsArgumentTest(unittest.TestCase):  # task TASK-290
    """The sixth argument of reconcile: required, and its form checked by _check_arguments before anything."""

    def assert_refused(self, submissions, error=ValueError):
        args = (base_log(), [commit(C1)], [lease()], T0, REC, submissions)
        with self.assertRaises(error):
            recovery._check_arguments(*args)
        with self.assertRaises(error):
            recovery.reconcile(*args)

    def test_a_five_argument_call_raises_type_error(self):
        """TASK-290: reconcile without the submission rows raises TypeError for the missing required argument; the
        parameter has no default."""
        with self.assertRaises(TypeError) as cm:
            recovery.reconcile(base_log(), [commit(C1)], [lease()], T0, REC)
        self.assertIn('required positional argument', str(cm.exception))
        self.assertIn('submissions', str(cm.exception))
        parameters = inspect.signature(recovery.reconcile).parameters
        self.assertEqual(list(parameters),
                         ['log', 'commits', 'leases', 'now', 'recorder', 'submissions', 'mark_length'])
        self.assertIsNone(parameters['mark_length'].default)
        self.assertIs(parameters['submissions'].default, inspect.Parameter.empty)

    def test_rows_not_given_as_a_list(self):
        """TASK-290: rows given as a tuple, None or one mapping raise TypeError."""
        for bad in ((row(C1),), None, row(C1)):
            with self.subTest(bad=bad):
                self.assert_refused(bad, TypeError)

    def test_a_row_without_exactly_its_keys(self):
        """TASK-290: a row that is not a mapping, lacks a key or has another key raises ValueError."""
        for bad in ([[C1, TASK]], [{'commit': C1, 'task_id': TASK}], [dict(row(C1), recorded_at='x')], ['x']):
            with self.subTest(bad=bad):
                self.assert_refused(bad)

    def test_a_row_commit_out_of_form(self):
        """TASK-290: a row whose commit is not 40 lowercase hex digits raises ValueError."""
        for bad in ('A' * 40, '1' * 39, None, 7):
            with self.subTest(bad=bad):
                self.assert_refused([row(bad)])

    def test_a_row_task_out_of_form(self):
        """TASK-290: a row whose task_id is not TASK- followed by digits raises ValueError."""
        for bad in ('task-1', 'TASK-', None, 9):
            with self.subTest(bad=bad):
                self.assert_refused([row(C1, task_id=bad)])

    def test_a_row_token_out_of_form(self):
        """TASK-290: a row whose fencing_token is not {epoch: a non-empty string, counter: an int at least 0} raises
        ValueError."""
        for bad in ('store-1:3', {'epoch': 'store-1'}, {'epoch': '', 'counter': 3}, {'epoch': 3, 'counter': 3},
                    {'epoch': 'store-1', 'counter': True}, {'epoch': 'store-1', 'counter': -1},
                    {'epoch': 'store-1', 'counter': '3'}, dict(TOKEN, extra=1)):
            with self.subTest(bad=bad):
                self.assert_refused([row(C1, token=bad)])


if __name__ == '__main__':
    unittest.main()
