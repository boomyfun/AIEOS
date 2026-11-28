"""Integration test of the violation path over the writer's own functions (TASK-180 AC6): violation.record with its
default append and release, on real files in a fresh temporary folder that the test creates, never the repository root
(replay.py's F-a). Each test names the criteria it stands for in its own docstring."""

import datetime
import os
import pathlib
import tempfile
import unittest

from aieos_bootstrap import records
from aieos_bootstrap import violation
from aieos_bootstrap import writer

ROOT = pathlib.Path(__file__).resolve().parents[2]
UTC = datetime.timezone.utc
T0 = datetime.datetime(2026, 11, 29, 10, 0, 0, tzinfo=UTC)
H64 = '0123456789abcdef' * 4
TASK = 'TASK-179'
HOOK = 'a hook (test)'
REC = 'aieos-core'


def observation(rid):
    return {'record_id': rid, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
            'recorder': HOOK, 'subject': TASK, 'evidence_type': 'write_outside_write_set', 'outcome': 'blocking',
            'blocking_kind': 'violation', 'refers_to': 'src/outside.py'}


def after(minutes):
    return T0 + datetime.timedelta(minutes=minutes)


class ViolationOverTheWriter(unittest.TestCase):

    def test_a_violation_recorded_stopped_and_fenced(self):
        """TASK-180 AC6 (DEF-0067 AC8 and DEF-0069 AC7, "the real writer's files not tested"; DEF-0067 D13): the real
        writer appends violation.detected and the STOP: violation decision under the lease's token and releases it; a
        repeat under the old token while another lease is held gives duplicates and keeps that lease; a new event under
        the old token is refused by the fence and recorded."""
        with tempfile.TemporaryDirectory() as root:
            self.assertFalse(pathlib.Path(root).resolve() == ROOT or ROOT in pathlib.Path(root).resolve().parents)
            writer.open_store(root)
            for session in ('s-1', 's-2'):
                self.assertEqual(writer.start_session(root, session, 'agent-1', T0).result, 'done')
            drafted = writer.append_event(root, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H64},
                                          'drafted-1', T0, REC, task_id=TASK)
            self.assertEqual(drafted.result, 'appended')
            first = writer.grant_lease(root, TASK, 'READY', 'agent-1', 's-1', T0, after(60)).value
            token = first['fencing_token']

            r = violation.record(root, TASK, dict(token), observation('obs-1'), 'violation-1', HOOK, after(1))
            self.assertEqual((r['result'], r['reason'], r['appended'], r['duplicate']),
                             ('done', None, ['violation-1', 'violation-1/decision'], []))
            self.assertEqual(r['released']['fencing_token'], token)
            self.assertIsNone(writer.held_lease(root, TASK))
            report = records.check_log(writer.read_log(root))
            self.assertEqual(report.findings(), [])
            events = [line.event for line in report.lines]
            self.assertEqual([(e['type'], e.get('fencing_token')) for e in events[-2:]],
                             [('violation.detected', token), ('decision.execution', token)])
            self.assertEqual((events[-1]['payload']['decision'], events[-1]['payload']['refers_to']),
                             ('STOP: violation', 'violation-1'))

            second = writer.grant_lease(root, TASK, 'READY', 'agent-1', 's-2', after(2), after(60)).value
            log = writer.read_log(root)
            again = violation.record(root, TASK, dict(token), observation('obs-1'), 'violation-1', HOOK, after(1))
            self.assertEqual((again['result'], again['appended'], again['duplicate'], again['released']),
                             ('done', [], ['violation-1', 'violation-1/decision'], None))
            self.assertEqual(writer.read_log(root), log)
            self.assertEqual(writer.held_lease(root, TASK), second)

            fenced = violation.record(root, TASK, dict(token), observation('obs-2'), 'violation-2', HOOK, after(3))
            self.assertEqual((fenced['result'], fenced['reason'], fenced['appended']), ('refused', 'fence', []))
            self.assertEqual(writer.held_lease(root, TASK), second)
            report = records.check_log(writer.read_log(root))
            self.assertEqual(report.findings(), [])
            added = [line.event for line in report.lines][len(events):]
            self.assertEqual([(e['type'], e['payload'].get('evidence_type'), e['payload'].get('refers_to'))
                              for e in added], [('record.added', 'refused_submission', 'violation-2')])
            self.assertTrue(os.path.isfile(writer.log_path(root)))


if __name__ == '__main__':
    unittest.main()
