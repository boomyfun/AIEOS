"""Unit tests of the held_decision rule of aieos_bootstrap.records (task TASK-202; specification 2 section 6.2,
revision 20): check_held_decision and its call from check_record and check_payload, over records made up for the test.
Each test names its criteria in its own docstring."""

import unittest

from aieos_bootstrap import records

SHA = '0123456789abcdef' * 4


def value(**kw):
    v = {'decision_id': 'D-8588', 'file_sha256': SHA, 'model': 'made-up-model', 'session': 'made-up session', 'line': 12}
    v.update(kw)
    return v


def rec(v=None, **kw):
    v = value() if v is None else v
    r = {'record_id': 'held-decision-%s-%s' % (v['decision_id'], v['file_sha256']), 'fact_kind': 'observation',
         'source_class': 'deterministic_tool_local', 'recorder': 'the core, made up', 'subject': 'TASK-100',
         'evidence_type': 'held_decision', 'held_decision': v}
    r.update(kw)
    return r


def rules(record):
    return [f.rule for f in records.check_record(record)]


class HeldDecision(unittest.TestCase):
    def test_well_formed(self):
        """AC2, AC4: a well-formed record gives no finding, in check_record and check_payload."""
        for v in (value(), value(decision_id='7'), value(decision_id='A-b-9'), value(line=1),
                  value(model='mô hình', session='phiên')):
            self.assertEqual(records.check_record(rec(v)), [], v)
            self.assertEqual(records.check_payload('record.added', rec(v)), [], v)

    def test_key_is_known(self):
        """AC2: held_decision is a known key."""
        self.assertIn('held_decision', records.RECORD_KEYS)
        self.assertNotIn('6.2:unknown_key', rules(rec()))

    def test_other_fields_of_the_record(self):
        """AC3: another evidence_type, fact_kind, source_class or subject, or none of them, gives the finding."""
        for kw in ({'evidence_type': 'ci_fetch'}, {'fact_kind': 'claim'}, {'fact_kind': 'authority'},
                   {'source_class': 'decision_agent'}, {'source_class': 'human_authority'}, {'subject': 'INT-1'},
                   {'subject': 'TASK-'}):
            self.assertIn('6.2:held_decision', rules(rec(**kw)), kw)
        for key in ('evidence_type', 'fact_kind', 'source_class', 'subject'):
            record = rec()
            del record[key]
            self.assertIn('6.2:held_decision', rules(record), key)

    def test_no_other_record_key(self):
        """AC3: any other key of the record, one section 6.2 names or not, gives the finding."""
        for key, v in (('outcome', 'pass'), ('commit', 'c' * 40), ('gate', 'G1'), ('session', 's'), ('refers_to', 'x'),
                       ('intent_versions', {}), ('decision_ref', 'D-1'), ('made_up', 1)):
            self.assertIn('6.2:held_decision', rules(rec(**{key: v})), key)
        self.assertIn('6.2:unknown_key', rules(rec(made_up=1)))

    def test_other_event_types(self):
        """AC3: a violation.detected or decision payload carrying the key is refused: it holds other keys."""
        for event_type, kw in (('violation.detected', {'outcome': 'blocking', 'blocking_kind': 'violation'}),
                               ('decision.acceptance', {'decision': 'ACCEPT'}),
                               ('decision.execution', {'decision': 'STOP: violation'})):
            found = [f.rule for f in records.check_payload(event_type, rec(**kw))]
            self.assertIn('6.2:held_decision', found, event_type)

    def test_value_keys(self):
        """AC4: a value with a key more or less, or that is no object, gives the finding and nothing raises."""
        for key in sorted(value()):
            record = rec()
            del record['held_decision'][key]
            self.assertIn('6.2:held_decision', rules(record), key)
        record = rec()
        record['held_decision']['extra'] = 1
        self.assertIn('6.2:held_decision', rules(record))
        for bad in (None, [], 'D-1', 1, {1: object()}):
            self.assertIn('6.2:held_decision', rules(rec(held_decision=bad)), repr(bad))

    def test_value_forms(self):
        """AC4: each value of another form gives the finding."""
        for kw in ({'decision_id': ''}, {'decision_id': 'D_1'}, {'decision_id': 'D 1'}, {'decision_id': 'D-1\n'},
                   {'decision_id': 'Đ-1'}, {'decision_id': 'D-\u0661'}, {'decision_id': 1}, {'file_sha256': SHA[:-1]},
                   {'file_sha256': SHA.upper()}, {'file_sha256': 1}, {'model': ''}, {'model': 1}, {'model': '\udcff'},
                   {'session': ''}, {'session': None}, {'line': 0}, {'line': -1}, {'line': True}, {'line': 1.0},
                   {'line': '1'}):
            self.assertIn('6.2:held_decision', rules(rec(held_decision=value(**kw))), kw)

    def test_record_id(self):
        """AC5: the record_id is held-decision-, the decision_id, "-" and the file_sha256 of the value."""
        for bad in ('held-decision-D-8588-' + '0' * 64, 'held-decision-D-8587-' + SHA, 'held-decision-' + SHA,
                    'held-decision-D-8588-' + SHA + '\n', 'x'):
            self.assertEqual(rules(rec(record_id=bad)), ['6.2:held_decision'], bad)

    def test_without_the_key(self):
        """AC2: a record without the key gets no held_decision finding, the name alone included."""
        record = rec()
        del record['held_decision']
        self.assertEqual(records.check_held_decision(record), [])
        self.assertEqual(records.check_record(record), [])


if __name__ == '__main__':
    unittest.main()
