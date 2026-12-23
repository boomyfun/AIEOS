"""Unit tests of aieos_bootstrap.done (task TASK-131 AC2, AC3, AC5; DEF-0119 option C). The writer's functions are
replaced by stand-ins: the stand-in keeps a log as bytes and decides each append with eventlog.append as the real
writer does, so no git starts and no file is touched here (the only file read is the module's own source, for the
purity checks). One test builds the whole chain from the existing functions: governor.evaluate with an approval record,
the log, done, execution.task_states and reconcile. Each test names the criteria it stands for in its docstring."""

import ast
import datetime
import hashlib
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import done
from aieos_bootstrap import eventlog
from aieos_bootstrap import execution
from aieos_bootstrap import governor
from aieos_bootstrap import reconcile
from aieos_bootstrap import records
from aieos_bootstrap import writer

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODULE = ROOT / 'src' / 'aieos_bootstrap' / 'done.py'
FS_ROOT = str(ROOT / 'no-such-state-root')
TASK = 'TASK-501'
REC = 'aieos-core'
NOW = datetime.datetime(2026, 11, 12, 10, 0, 0, tzinfo=datetime.timezone.utc)
FENCE = {'epoch': 'e0', 'counter': 1}
H1 = datetime.timedelta(hours=1)
COMMIT = 'a' * 40
HASH = 'c' * 64
EV = 'done-1'


class Log:
    """A stand-in writer: read_log gives the bytes, append decides with eventlog.append (no lease) and keeps the line."""

    def __init__(self):
        self.log = b''
        self.appends = []
        self.reads = 0
        self.guards = []
        self.n = 0

    def read_log(self, root):
        self.reads += 1
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, task_id=None, fencing_token=None,
               expected_log_sha256=None):
        self.appends.append((event_type, event_id, task_id, fencing_token, payload))
        self.guards.append(expected_log_sha256)
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, task_id=task_id,
                            fencing_token=fencing_token, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return r

    def add(self, event_type, payload, task_id=TASK, fencing_token=None, lease=None):
        self.n += 1
        r = eventlog.append(self.log, event_type, payload, 'ev-%d' % self.n, NOW, task_id=task_id,
                            fencing_token=fencing_token, lease=lease)
        if r.result != 'appended':
            raise AssertionError((r.result, r.findings))
        self.log += r.line
        return self

    def approved(self):
        return self.add('task.approved', {'contract_version': 'v1', 'contract_hash': HASH, 'approval_record': 'appr-1'})

    def submitted(self, commit=COMMIT, task_id=TASK):
        return self.add('task.submitted', {'commit': commit, 'compensating': False}, task_id=task_id,
                        fencing_token=FENCE, lease={'task_id': task_id, 'fencing_token': FENCE, 'expires_at': NOW + H1})

    def decided(self, rid, verdict='ACCEPT', nxt='ACCEPTED', **over):
        d = {'record_id': rid, 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
             'recorder': REC, 'subject': TASK, 'decision': verdict, 'evaluated_commit': COMMIT, 'next_task_state': nxt}
        d.update(over)
        return self.add('decision.acceptance', {k: v for k, v in d.items() if v is not None})

    def accepted(self, rid='dec-1'):
        return self.approved().submitted().decided(rid)

    def accepted_by_approval(self, rid='dec-1'):
        return self.approved().submitted().decided('dec-0', 'NEEDS_REVIEW', 'IN_REVIEW').decided(
            rid, 'NEEDS_REVIEW', 'ACCEPTED', approval_record='ap-1')


class Result:
    """A stand-in for the writer's WriteResult."""

    def __init__(self, result, reason=None, findings=()):
        self.result, self.reason, self.findings = result, reason, findings


class Guard:
    """A stand-in for landed: it records each commit asked and answers True only for the commit it expects."""

    def __init__(self, want=COMMIT):
        self.want, self.calls = want, []

    def __call__(self, commit):
        self.calls.append(commit)
        return True if commit == self.want else 'landed: not the expected commit'


def run(log, guard=None, **kw):
    return done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, append=log.append,
                     landed=Guard() if guard is None else guard, **kw)


def state_of(log):
    states, found = execution.task_states(log.log, [TASK])
    assert found is None, found
    return states[TASK]['state']


class D1Arguments(unittest.TestCase):

    def test_each_wrong_argument_is_refused_before_any_read(self):
        """TASK-131 AC2, AC3: each wrong argument gives "refused", reason "argument", a finding naming it, and nothing
        read or appended."""
        good = dict(root=FS_ROOT, task_id=TASK, event_id=EV, recorder=REC, now=NOW)
        bad = [('root', ''), ('root', None), ('root', '  '), ('task_id', 'T-1'), ('task_id', 'TASK-'),
               ('task_id', 'TASK-1x'), ('task_id', None), ('event_id', ''), ('event_id', 5), ('recorder', ''),
               ('recorder', None), ('now', datetime.datetime(2026, 11, 12)),
               ('now', datetime.datetime(2026, 11, 12, tzinfo=datetime.timezone(datetime.timedelta(hours=7)))),
               ('now', NOW.replace(microsecond=5)), ('now', '2026-11-12')]
        for name, value in bad:
            log = Log().accepted()
            guard = Guard()
            args = dict(good, **{name: value})
            res = done.done(read_log=log.read_log, append=log.append, landed=guard, **args)
            self.assertEqual((res['result'], res['reason']), ('refused', 'argument'), (name, value))
            self.assertTrue(any(name.split('_')[0] in f for f in res['findings']), (name, res['findings']))
            self.assertEqual((log.reads, log.appends, guard.calls), (0, [], []), name)
            self.assertEqual(set(res), done.RESULT_KEYS)

    def test_defaults_are_bound_at_call_time(self):
        """TASK-131 AC2: read_log and append default to writer.read_log and writer.append_event, bound at call time."""
        log = Log().accepted()
        with mock.patch.object(writer, 'read_log', log.read_log), mock.patch.object(writer, 'append_event', log.append):
            res = done.done(FS_ROOT, TASK, EV, REC, NOW, landed=Guard())
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual((log.reads, len(log.appends)), (1, 1))


class D2Log(unittest.TestCase):

    def test_a_log_with_a_finding_is_refused(self):
        """TASK-131 AC2: a log that records.check_log finds anything in gives "refused", reason "log", nothing appended."""
        log = Log().accepted()
        log.log += b'this is not a log line\n'
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'log'), res)
        self.assertEqual((log.appends, guard.calls), ([], []))

    def test_a_read_that_fails_or_is_not_bytes_is_refused(self):
        """TASK-131 AC2: read_log raising, or giving anything but bytes, gives "refused", reason "log"."""
        def boom(root):
            raise OSError('no')
        for reader in (boom, lambda root: 'text', lambda root: None):
            appends, guard = [], Guard()
            res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=reader, append=lambda *a, **k: appends.append(a),
                            landed=guard)
            self.assertEqual((res['result'], res['reason']), ('refused', 'log'), res)
            self.assertEqual((appends, guard.calls), ([], []))


class D3State(unittest.TestCase):

    def test_every_state_but_accepted_is_refused_with_nothing_appended(self):
        """TASK-131 AC2, AC3: a task in DRAFT, READY, IN_PROGRESS, VERIFYING, IN_REVIEW, REWORK, ESCALATED, REJECTED,
        STALE or BLOCKED, or with no task.approved in the log, is refused with reason "state"."""
        def drafted(log):
            log.approved().add('task.drafted', {'contract_version': 'v2', 'contract_hash': HASH})
        cases = {
            'DRAFT': drafted,
            'READY': lambda log: log.approved(),
            'VERIFYING': lambda log: log.approved().submitted(),
            'IN_REVIEW': lambda log: log.approved().submitted().decided('d', 'NEEDS_REVIEW', 'IN_REVIEW'),
            'REWORK': lambda log: log.approved().submitted().decided('d', 'NEEDS_REWORK', 'REWORK'),
            'ESCALATED': lambda log: log.approved().submitted().decided('d', 'NEEDS_REWORK', 'ESCALATED'),
            'REJECTED': lambda log: log.approved().submitted().decided('d', 'REJECT', 'REJECTED'),
            'IN_PROGRESS': lambda log: log.approved().decided('d', 'NEEDS_REWORK', 'IN_PROGRESS'),
            'STALE': lambda log: log.approved().add('task.stale', {'cause': 'intent_change', 'refers_to': 'SPEC-001'}),
            'BLOCKED': lambda log: log.approved().add('task.blocked', {'reason': 'r', 'blocked_by': []}),
        }
        for want, build in cases.items():
            log = Log()
            build(log)
            self.assertEqual(state_of(log), want, want)
            guard = Guard()
            res = run(log, guard)
            self.assertEqual((res['result'], res['reason']), ('refused', 'state'), (want, res))
            self.assertEqual((log.appends, guard.calls), ([], []), want)
        log = Log()
        log.decided('d')
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'state'), res)
        self.assertEqual((log.appends, guard.calls), ([], []))
        res = run(Log(), guard)
        self.assertEqual((res['result'], res['reason'], guard.calls), ('refused', 'state', []), res)

    def test_a_done_task_with_another_record_is_refused(self):
        """TASK-131 AC2, AC3: a DONE task whose last task.done names another record than the last accepting
        decision.acceptance is refused with reason "state" and nothing appended."""
        log = Log().accepted('dec-1').add('task.done', {'decision_record': 'dec-other'})
        self.assertEqual(state_of(log), 'DONE')
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'state'), res)
        self.assertEqual((log.appends, guard.calls), ([], []))


class D4Record(unittest.TestCase):

    def test_a_last_record_that_does_not_accept_is_refused(self):
        """TASK-131 AC2, AC3: ACCEPTED by a last decision.acceptance that reconcile.accepts refuses (NEEDS_REVIEW
        with next_task_state ACCEPTED and no approval record) is refused with reason "record"."""
        log = Log().accepted('dec-1').decided('dec-2', 'NEEDS_REVIEW', 'ACCEPTED')
        self.assertEqual(state_of(log), 'ACCEPTED')
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'record'), res)
        self.assertEqual((log.appends, guard.calls), ([], []))

    def test_an_accepting_record_without_a_commit_is_refused(self):
        """TASK-131 AC2, AC3: an accepting record with no evaluated_commit is refused with reason "record"."""
        log = Log().approved().submitted().decided('dec-1', evaluated_commit=None)
        self.assertEqual(state_of(log), 'ACCEPTED')
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'record'), res)
        self.assertEqual((log.appends, guard.calls), ([], []))

    def test_the_last_decision_after_the_last_approval_is_the_one_named(self):
        """TASK-131 AC2: the record named is the task's last decision.acceptance after its last task.approved, not an
        earlier one and not one of an earlier cycle."""
        log = Log().approved().submitted().decided('dec-1', 'NEEDS_REWORK', 'REWORK').decided('dec-2')
        res = run(log)
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual(log.appends[-1][4], {'decision_record': 'dec-2'})
        cycle = Log().accepted('dec-1').add('task.done', {'decision_record': 'dec-1'})
        cycle.add('task.stale', {'cause': 'intent_change', 'refers_to': 'SPEC-001'})
        cycle.add('task.replanned', {'contract_version': 'v2', 'contract_hash': HASH}).approved()
        cycle.submitted().decided('dec-3')
        self.assertEqual(state_of(cycle), 'ACCEPTED')
        res = run(cycle)
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual(cycle.appends[-1][4], {'decision_record': 'dec-3'})


class D5Append(unittest.TestCase):

    def test_an_accepted_task_gets_one_task_done_with_the_exact_payload(self):
        """TASK-131 AC2, AC3: an ACCEPTED task, by an ACCEPT record or by a NEEDS_REVIEW record with an approval
        record, gets exactly one task.done event {decision_record: record_id}, with the task id and no fencing token,
        and the projection then gives DONE."""
        for build in (lambda: Log().accepted('dec-1'), lambda: Log().accepted_by_approval('dec-1')):
            log = build()
            self.assertEqual(state_of(log), 'ACCEPTED')
            res = run(log)
            self.assertEqual((res['result'], res['reason'], res['findings']), ('done', None, []), res)
            self.assertEqual(set(res), done.RESULT_KEYS)
            self.assertEqual(log.appends, [('task.done', EV, TASK, None, {'decision_record': 'dec-1'})])
            self.assertEqual(state_of(log), 'DONE')

    def test_a_second_call_gives_duplicate_and_appends_nothing(self):
        """TASK-131 AC2, AC3: after task.done the same call, or one with another event id, gives "duplicate" and
        appends nothing."""
        log = Log().accepted('dec-1')
        self.assertEqual(run(log)['result'], 'done')
        n = len(log.appends)
        for ev in (EV, 'done-2'):
            res = done.done(FS_ROOT, TASK, ev, REC, NOW, read_log=log.read_log, append=log.append)
            self.assertEqual((res['result'], res['reason']), ('duplicate', None), res)
        self.assertEqual(len(log.appends), n)

    def test_the_writer_is_asked_once_and_its_outcome_is_taken_as_given(self):
        """TASK-131 AC2, AC3: an append that raises, a result that raises when read, a refusal and a duplicate of the
        writer each give a result, none escapes."""
        log = Log().accepted('dec-1')

        def boom(*a, **k):
            raise RuntimeError('no')

        class Odd:
            @property
            def result(self):
                raise RuntimeError('no')
        for append, want in ((boom, ('refused', 'store')), (lambda *a, **k: Odd(), ('refused', 'store')),
                             (lambda *a, **k: Result('refused', 'fence', ['f1']), ('refused', 'fence')),
                             (lambda *a, **k: Result('refused', None, []), ('refused', 'store')),
                             (lambda *a, **k: Result('duplicate'), ('duplicate', None)),
                             (lambda *a, **k: Result('appended'), ('done', None))):
            res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, append=append, landed=Guard())
            self.assertEqual((res['result'], res['reason']), want, res)
        res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, landed=Guard(),
                        append=lambda *a, **k: Result('refused', 'fence', 'one string'))
        self.assertEqual((res['result'], res['reason']), ('refused', 'store'), res)


class D8Derived(unittest.TestCase):

    def test_none_derives_the_id_from_the_task_and_the_record(self):
        """TASK-312 AC2 (m3): with event_id None the appended id is the digest that this test computes itself from the
        literals 'task-done-event', the task id and the record id, joined by newlines."""
        want = hashlib.sha256('\n'.join(('task-done-event', TASK, 'dec-1')).encode('utf-8')).hexdigest()
        log = Log().accepted('dec-1')
        res = done.done(FS_ROOT, TASK, None, REC, NOW, read_log=log.read_log, append=log.append, landed=Guard())
        self.assertEqual((res['result'], res['reason']), ('done', None), res)
        self.assertEqual(log.appends, [('task.done', want, TASK, None, {'decision_record': 'dec-1'})])
        self.assertEqual(state_of(log), 'DONE')

    def test_another_record_gives_another_id(self):
        """TASK-312 AC2 (m3): the derived id differs for another record id and is the same for the same one."""
        ids = []
        for rid in ('dec-1', 'dec-2', 'dec-1'):
            log = Log().accepted(rid)
            done.done(FS_ROOT, TASK, None, REC, NOW, read_log=log.read_log, append=log.append, landed=Guard())
            ids.append(log.appends[-1][1])
        self.assertNotEqual(ids[0], ids[1])
        self.assertEqual(ids[0], ids[2])

    def test_a_string_id_is_kept(self):
        """TASK-312 AC2 (m7): a string event_id is the appended id, as before."""
        log = Log().accepted('dec-1')
        res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, append=log.append, landed=Guard())
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual(log.appends[-1][1], EV)

    def test_the_empty_string_and_other_values_are_still_refused(self):
        """TASK-312 AC2: the empty string and any value that is not a string are refused before any read, as before."""
        for bad in ('', 5, 0, [], b'x'):
            log = Log().accepted('dec-1')
            guard = Guard()
            res = done.done(FS_ROOT, TASK, bad, REC, NOW, read_log=log.read_log, append=log.append, landed=guard)
            self.assertEqual((res['result'], res['reason']), ('refused', 'argument'), bad)
            self.assertEqual((log.reads, log.appends, guard.calls), (0, [], []), bad)

    def test_the_append_carries_the_hash_of_the_bytes_read(self):
        """TASK-312 AC2 (m2): the guard given to the append is the SHA-256 of the bytes that read_log gave, and the log
        is read once."""
        log = Log().accepted('dec-1')
        before = log.log
        res = run(log)
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual(log.guards, [hashlib.sha256(before).hexdigest()])
        self.assertEqual(log.reads, 1)


def request(**changes):
    r = {'task_id': TASK, 'task_content_hash': HASH, 'evaluated_commit': COMMIT, 'intent_versions': {'SPEC-001': 'v2'},
         'task_state': 'IN_REVIEW', 'changed_paths': ['src/x.py'], 'retry_count': {'used': 0, 'limit': 2}}
    r.update(changes)
    return r


def inputs():
    return {'traces_to': ['SPEC-001'], 'risk': 'low', 'owner_kept_act': False, 'weakens_evidence': False,
            'delegation_in_force': True, 'auto_accept': False, 'verification_plan': ['G0', 'G1'],
            'evidence_profile': [{'dimension': 'functional', 'evidence_types': ['build']}], 'applicable_articles': [],
            'policy_version': 'v2', 'level_version': 'v1', 'ruleset_version': 'v1'}


def evidence(rid, **fields):
    r = {'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
         'recorder': 'external CI', 'subject': TASK, 'commit': COMMIT, 'intent_versions': {'SPEC-001': 'v2'},
         'outcome': 'pass'}
    r.update(fields)
    return {k: v for k, v in r.items() if v is not None}


def governor_records():
    approval = evidence('ap', fact_kind='authority', source_class='human_authority', recorder='an approver',
                        commit=None, intent_versions=None, outcome=None,
                        approval_binding={'kind': 'acceptance', 'hash': HASH})
    return [evidence('g0', gate='G0', evidence_type='scope_check', dimension='scope'),
            evidence('g1', gate='G1', evidence_type='build', dimension='functional'), approval]


class D6Chain(unittest.TestCase):

    def test_the_whole_chain_of_the_existing_functions(self):
        """TASK-131 AC3: governor.evaluate at a re-evaluation with an approval record that counts gives NEEDS_REVIEW,
        next_task_state ACCEPTED and approval_record; that record in the log makes the task ACCEPTED; done appends
        task.done; execution.task_states gives DONE; reconcile reads the task's accepted commit from the record."""
        out = governor.evaluate(request(), inputs(), governor_records())
        self.assertEqual((out['decision'], out['next_task_state'], out['approval_record']),
                         ('NEEDS_REVIEW', 'ACCEPTED', 'ap'))
        self.assertTrue(reconcile.accepts(out))
        log = Log().approved().submitted()
        log.add('decision.acceptance', out)
        self.assertEqual(state_of(log), 'ACCEPTED')
        res = run(log)
        self.assertEqual(res['result'], 'done', res)
        self.assertEqual(log.appends[-1][4], {'decision_record': out['record_id']})
        self.assertEqual(state_of(log), 'DONE')
        report = records.check_log(log.log)
        self.assertEqual(list(report.findings()), [])
        events = [line.event for line in report.lines if line.duplicate_of is None]
        uncovered = []
        self.assertEqual(reconcile._done_tasks(events, uncovered), {TASK: COMMIT})
        self.assertEqual(uncovered, [])


class D9Landed(unittest.TestCase):

    def test_only_true_appends(self):
        """TASK-334 AC1: landed is asked once with the evaluated_commit; only the answer True appends. A text is the
        finding; any other answer is refused with a finding that does not show it."""
        neither = 'landed: the check gave an answer that is neither True nor a text'
        for answer, finding in (('landed: not yet', 'landed: not yet'), (1, neither), (False, neither),
                                (None, neither), ('', neither), ([True], neither), (b'x', neither)):
            log, asked = Log().accepted('dec-1'), []

            def check(commit):
                asked.append(commit)
                return answer
            res = run(log, check)
            self.assertEqual((res['result'], res['reason'], res['findings']), ('refused', 'landed', [finding]), answer)
            self.assertEqual((asked, log.appends), ([COMMIT], []), answer)

    def test_a_raise_and_no_check_are_refused(self):
        """TASK-334 AC1: a check that raises, and a call with no landed, are refused with reason "landed" and append
        nothing."""
        def boom(commit):
            raise OSError('secret text')
        log = Log().accepted('dec-1')
        res = run(log, boom)
        self.assertEqual((res['result'], res['reason'], res['findings']),
                         ('refused', 'landed', ['landed: the check raised OSError']))
        res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, append=log.append)
        self.assertEqual((res['result'], res['reason']), ('refused', 'landed'), res)
        self.assertEqual(log.appends, [])

    def test_the_check_is_before_the_append(self):
        """TASK-334 AC1: the check runs before the append."""
        log, order = Log().accepted('dec-1'), []

        def check(commit):
            order.append('landed')
            return True

        def append(*args, **keywords):
            order.append('append')
            return log.append(*args, **keywords)
        res = done.done(FS_ROOT, TASK, EV, REC, NOW, read_log=log.read_log, append=append, landed=check)
        self.assertEqual((res['result'], order), ('done', ['landed', 'append']), res)

    def test_a_duplicate_asks_nothing(self):
        """TASK-334 AC1: a DONE task whose record is the same gives duplicate with no call of landed."""
        log = Log().accepted('dec-1').add('task.done', {'decision_record': 'dec-1'})
        guard = Guard()
        res = run(log, guard)
        self.assertEqual((res['result'], guard.calls, log.appends), ('duplicate', [], []), res)


class D10Submitted(unittest.TestCase):

    def refused(self, log):
        self.assertEqual(state_of(log), 'ACCEPTED')
        guard = Guard('b' * 40)
        res = run(log, guard)
        self.assertEqual((res['result'], res['reason']), ('refused', 'record'), res)
        self.assertEqual((guard.calls, log.appends), ([], []))

    def test_a_commit_the_task_never_submitted_is_refused(self):
        """TASK-334 AC2 (DEF-0249): the evaluated_commit must be the commit of a task.submitted of the task."""
        self.refused(Log().approved().submitted().decided('dec-1', evaluated_commit='b' * 40))

    def test_a_commit_of_another_task_is_refused(self):
        """TASK-334 AC2: a submission of another task does not count."""
        log = Log().approved()
        log.add('task.approved', {'contract_version': 'v1', 'contract_hash': HASH, 'approval_record': 'appr-2'},
                task_id='TASK-502')
        log.submitted('b' * 40, task_id='TASK-502').submitted().decided('dec-1', evaluated_commit='b' * 40)
        self.refused(log)

    def test_a_commit_of_an_earlier_cycle_is_refused(self):
        """TASK-334 AC2: a submission before the last task.approved does not count."""
        log = Log().approved().submitted('b' * 40).decided('dec-1', evaluated_commit='b' * 40)
        log.add('task.done', {'decision_record': 'dec-1'})
        log.add('task.stale', {'cause': 'intent_change', 'refers_to': 'SPEC-001'})
        log.add('task.replanned', {'contract_version': 'v2', 'contract_hash': HASH}).approved()
        log.submitted().decided('dec-2', evaluated_commit='b' * 40)
        self.refused(log)

    def test_an_earlier_submission_of_the_same_cycle_counts(self):
        """TASK-334 AC2: any submission after the last task.approved counts."""
        log = Log().approved().submitted('b' * 40).decided('d', 'NEEDS_REWORK', 'REWORK').submitted()
        log.decided('dec-1', evaluated_commit='b' * 40)
        res = run(log, Guard('b' * 40))
        self.assertEqual(res['result'], 'done', res)


def purity_findings(source):
    """What the purity rule of TASK-131 AC5 finds in a module's source text."""
    tree = ast.parse(source)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in (
                'open', 'exec', 'eval', 'compile', '__import__', 'print', 'input'):
            found.append('name ' + node.func.id)
        if isinstance(node, ast.Attribute) and node.attr in ('now', 'utcnow', 'today', 'environ', 'getenv', 'system',
                                                              'Popen', 'run', 'urlopen', 'open', 'time'):
            found.append('attribute ' + node.attr)
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and (
                node.value in ('valid', 'accepted', 'approved') or '.aie' + 'os' in node.value):
            found.append('string ' + node.value)
        if isinstance(node, ast.Assert):
            found.append('assert')
    for word in ('MEASURED', 'ENFORCED', 'GUARANTEED'):  # OPS-003; A30: the labels are named here only to check that they are absent
        if word in source:
            found.append('word ' + word)
    return found


class D7Purity(unittest.TestCase):

    def test_the_imports_are_the_allowed_ones(self):
        """TASK-131 AC5, as TASK-312 changes it: done.py imports only the standard library modules datetime,
        hashlib and re and the four project modules execution, reconcile, records and writer."""
        tree = ast.parse(MODULE.read_text(encoding='utf-8'))
        mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        mods |= {'%s.%s' % (n.module, a.name) for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)
                 for a in n.names}
        self.assertEqual(mods, {'datetime', 'hashlib', 're', 'aieos_bootstrap.execution', 'aieos_bootstrap.reconcile',
                                'aieos_bootstrap.records', 'aieos_bootstrap.writer'})

    def test_the_module_is_pure(self):
        """TASK-131 AC5: no file, process, clock or environment access, no assert, no forbidden word or string."""
        self.assertEqual(purity_findings(MODULE.read_text(encoding='utf-8')), [])

    def test_the_purity_check_catches_seeded_calls(self):
        """TASK-131 AC5: the same check reports an open call, a clock call, a process call, an assert, a forbidden
        string and a forbidden word seeded into the module's source."""
        base = MODULE.read_text(encoding='utf-8')
        seeds = {'\nopen("x")\n': 'name open', '\ndatetime.datetime.now()\n': 'attribute now',
                 '\nimport subprocess\nsubprocess.run(["x"])\n': 'attribute run', '\nassert True\n': 'assert',
                 '\nX = "accepted"\n': 'string accepted', '\nX = "' + '.aie' + 'os/x"\n': 'string',
                 '\n# MEASURED\n': 'word MEASURED'}  # OPS-003; A30: a seeded label, to check that the check finds it
        for seed, want in seeds.items():
            self.assertTrue(any(want in f for f in purity_findings(base + seed)), seed)

    def test_the_docstring_names_the_limits(self):
        """TASK-131 AC2, AC7: the docstring names TASK-131, DEF-0119 and its limits."""
        doc = ast.get_docstring(ast.parse(MODULE.read_text(encoding='utf-8')))
        for word in ('TASK-131', 'DEF-0119', 'aieos done', 'accepted commit is on the base branch',
                     're-runs the governor', 'expected_log_sha256'):
            self.assertIn(word, doc)


if __name__ == '__main__':
    unittest.main()
