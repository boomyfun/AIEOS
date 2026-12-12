"""Property tests of aieos_bootstrap.recovery (TASK-009 AC12; INV-009): standard library only, fixed seeds. For random
well-formed logs, commits, leases and times: the returned log has no check_log finding and begins with the given log
(append-only); reconcile is idempotent; every commit with a task trailer and no submission gives exactly one event,
compensating only under a counting lease; and the arguments are never changed."""

import copy
import datetime
import random
import re
import unittest

from aieos_bootstrap import eventlog, records, recovery

UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 10, 11, 0, 0, 0, tzinfo=UTC)
H64 = '0f' * 32
REC = 'the recovery (aieos_bootstrap.recovery)'
RUNS = 150
# The CI's rule for a task trailer (.github/workflows/aieos-checks.yml, TRAILER), applied to the whole message.
CI_TRAILER = re.compile(r'^AIEOS-Task: (TASK-[0-9]+)$', re.M)
LINES = ('AIEOS-Task: TASK-200', 'AIEOS-Task: TASK-201', 'AIEOS-Task:TASK-200', 'AIEOS-Task: TASK-200\r',
         ' AIEOS-Task: TASK-200', 'AIEOS-Task: TASK-200 ', 'AIEOS-Task:  TASK-200', 'aieos-task: TASK-200',
         'AIEOS-Task : TASK-200', 'AIEOS-Task: task-200', 'AIEOS-Fence: e1:1', 'AIEOS-Fence:e1:1', 'AIEOS-Fence: e1:1 ',
         'Body text', 'Co-Authored-By: someone')


def build(rng):
    tasks = ['TASK-%d' % (200 + i) for i in range(rng.randint(1, 4))]
    log = b''
    for t in tasks:
        for kind, payload in (('task.drafted', {'contract_version': 'v1', 'contract_hash': H64}),
                              ('task.approved', {'contract_version': 'v1', 'contract_hash': H64,
                                                 'approval_record': 'a-' + t})):
            r = eventlog.append(log, kind, payload, kind + t, T0, task_id=t)
            assert r.result == 'appended', r
            log = r.log
    now = T0 + datetime.timedelta(hours=rng.randint(1, 10))
    leases, commits, used = [], [], set()
    for t in tasks:
        for _ in range(rng.randint(0, 2)):
            n = rng.randint(0, 5)
            if (t, n) not in used:
                used.add((t, n))
                leases.append({'task_id': t, 'fencing_token': {'epoch': rng.choice(['e1', 'e2']), 'counter': n},
                               'expires_at': now + datetime.timedelta(minutes=rng.randint(-120, 120))})
    for i in range(rng.randint(0, 8)):
        c = '%040x' % rng.getrandbits(160)
        kind = rng.random()
        if kind < 0.15:
            m = 'No trailer\n'
        elif kind < 0.3:
            m = 'Work\n\nAIEOS-Task: %s\n' % rng.choice(tasks)
        else:
            m = 'Work\n\nAIEOS-Task: %s\nAIEOS-Fence: %s:%d\n' % (rng.choice(tasks), rng.choice(['e1', 'e2']),
                                                                rng.randint(0, 5))
        commits.append({'commit': c, 'message': m})
    return log, commits, leases, now


def rows_of(commits):
    """A submission row for every commit whose trailer gives a task and a fence with no finding (task TASK-290;
    DEF-0214): with them, step 1 of specification 1 revision 6 gives what the earlier rule gave, as the properties
    below state."""
    out = []
    for c in commits:
        trailer, bad = recovery.trailers(c['message'])
        if not bad and trailer['task'] is not None and trailer['fence'] is not None:
            out.append({'commit': c['commit'], 'task_id': trailer['task'], 'fencing_token': trailer['fence']})
    return out


class RecoveryPropertiesTest(unittest.TestCase):
    def test_properties(self):
        rng = random.Random(9009)
        for i in range(RUNS):
            log, commits, leases, now = build(rng)
            before = (bytes(log), copy.deepcopy(commits), copy.deepcopy(leases))
            r = recovery.reconcile(log, commits, leases, now, REC, rows_of(commits))
            with self.subTest(run=i):
                self.assertEqual((log, commits, leases), before)
                self.assertEqual(records.check_log(r.log).findings(), [])
                self.assertTrue(r.log.startswith(log))
                self.assertEqual(r.findings, ())
                again = recovery.reconcile(r.log, commits, leases, now, REC, rows_of(commits))
                self.assertEqual(again.log, r.log)
                self.assertTrue(all(e['result'] == 'duplicate' for e in again.events))
                trailered = [c for c in commits if recovery.trailers(c['message'])[0]['task'] is not None]
                self.assertEqual(len(r.events), len(trailered))
                for e in r.events:
                    if e['type'] == 'task.submitted':
                        line = [l.event for l in records.check_log(r.log).lines if l.event['event_id'] == e['event_id']][0]
                        self.assertTrue(any(x['task_id'] == e['task_id'] and x['fencing_token'] == line['fencing_token']
                                            and x['expires_at'] > now for x in leases))
                subs = [(l.event['task_id'], repr(sorted(l.event['fencing_token'].items())))
                        for l in records.check_log(r.log).lines if l.event['type'] == 'task.submitted']
                self.assertEqual(len(subs), len(set(subs)))
                self.assertEqual(list(r.expired), [x for x in leases if not x['expires_at'] > now])

    def test_every_counting_lease_gives_a_submission(self):
        rng = random.Random(9009)
        for i in range(RUNS):
            log, commits, leases, now = build(rng)
            r = recovery.reconcile(log, commits, leases, now, REC, rows_of(commits))
            submitted = {e['event_id'] for e in r.events if e['type'] == 'task.submitted'}
            used = set()
            for c in commits:
                trailer = recovery.trailers(c['message'])[0]
                if trailer['task'] is None:
                    continue
                token = None if trailer['fence'] is None else (trailer['fence']['epoch'], trailer['fence']['counter'])
                counts = token is not None and (trailer['task'], token) not in used and any(
                    x['task_id'] == trailer['task']
                    and (x['fencing_token']['epoch'], x['fencing_token']['counter']) == token
                    and x['expires_at'] > now for x in leases)
                if counts:
                    used.add((trailer['task'], token))
                with self.subTest(run=i, commit=c['commit']):
                    self.assertEqual(recovery._id(c['commit'], 'task.submitted') in submitted, counts)

    def test_a_given_task_is_the_one_the_ci_reads(self):
        """TASK-183 AC6: over generated messages of exact and inexact lines in one to three paragraphs, whenever
        trailers gives a task, the CI's rule finds exactly that one task in the whole message."""
        rng = random.Random(183)
        given = refused = two = 0
        for i in range(3000):
            paragraphs = ['\n'.join(rng.choice(LINES) for _ in range(rng.randint(1, 3)))
                          for _ in range(rng.randint(1, 3))]
            m = 'Head\n\n' + '\n\n'.join(paragraphs) + '\n'
            task = recovery.trailers(m)[0]['task']
            found = sorted(set(CI_TRAILER.findall(m)))
            if task is not None:
                given += 1
                self.assertEqual(found, [task], (i, m))
            elif found:
                refused += 1
            two += len(found) > 1
        self.assertTrue(given and refused and two, (given, refused, two))

    def test_logs_that_already_hold_submissions(self):
        rng = random.Random(9010)
        for i in range(RUNS // 2):
            log, commits, leases, now = build(rng)
            given = commits[:rng.randint(0, len(commits))]
            first = recovery.reconcile(log, given, leases, now, REC, rows_of(given))
            r = recovery.reconcile(first.log, commits, leases, now, REC, rows_of(commits))
            with self.subTest(run=i):
                self.assertEqual(r.findings, ())
                self.assertTrue(r.log.startswith(first.log))
                self.assertEqual(records.check_log(r.log).findings(), [])
                done = {e['event_id'] for e in first.events}
                self.assertTrue(all(e['result'] == 'duplicate' for e in r.events if e['event_id'] in done))
                subs = [(l.event['task_id'], repr(sorted(l.event['fencing_token'].items())))
                        for l in records.check_log(r.log).lines if l.event['type'] == 'task.submitted']
                self.assertEqual(len(subs), len(set(subs)))


class WithoutRowsPropertiesTest(unittest.TestCase):
    def test_without_rows_a_counting_lease_records_nothing(self):
        """TASK-290 (DEF-0214): for the same random inputs with no submission rows, no task.submitted is appended, a
        commit whose lease counts gets no event and no finding, and every other commit with a task trailer gets the
        observation."""
        rng = random.Random(9009)
        for i in range(RUNS):
            log, commits, leases, now = build(rng)
            r = recovery.reconcile(log, commits, leases, now, REC, [])
            with self.subTest(run=i):
                self.assertEqual(r.findings, ())
                self.assertNotIn('task.submitted', [e['type'] for e in r.events])
                observed = {e['event_id'] for e in r.events}
                for c in commits:
                    trailer = recovery.trailers(c['message'])[0]
                    if trailer['task'] is None:
                        continue
                    fence = trailer['fence']
                    token = None if fence is None else (fence['epoch'], fence['counter'])
                    counts = token is not None and any(
                        x['task_id'] == trailer['task']
                        and (x['fencing_token']['epoch'], x['fencing_token']['counter']) == token
                        and x['expires_at'] > now for x in leases)
                    self.assertEqual(recovery._id(c['commit'], 'record.added') in observed, not counts, c)


if __name__ == '__main__':
    unittest.main()
