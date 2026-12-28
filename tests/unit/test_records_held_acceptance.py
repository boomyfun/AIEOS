"""Unit tests of the held_acceptance rule of aieos_bootstrap.records (task TASK-240; specification 2 section 6.2,
revision 23): check_held_acceptance and its call from check_record and check_payload, over records made up for the
test. Each test names its criteria in its own docstring."""

import unittest

from aieos_bootstrap import records

SHA = '0123456789abcdef' * 4
COMMIT = 'c' * 40


def rec(digest=SHA, ref='D-9400', **kw):
    r = {'record_id': 'held-acceptance-%s-%s' % (digest, ref), 'fact_kind': 'authority',
         'source_class': 'decision_agent', 'recorder': 'the core, made up', 'subject': 'TASK-100',
         'approval_binding': {'kind': 'acceptance', 'hash': digest}, 'decision_ref': ref, 'commit': COMMIT,
         'held_acceptance': {'task_content_hash': digest}}
    r.update(kw)
    return r


def rules(record):
    return [f.rule for f in records.check_record(record)]


class HeldAcceptance(unittest.TestCase):
    def test_well_formed(self):
        """AC2, AC4: a well-formed record gives no finding, in check_record, check_payload and check_held_acceptance."""
        for r in (rec(), rec(ref='7'), rec(ref='A-b-9'), rec(digest='f' * 64)):
            self.assertEqual(records.check_record(r), [], r)
            self.assertEqual(records.check_payload('record.added', r), [], r)
            self.assertEqual(records.check_held_acceptance(r), [], r)

    def test_key_is_known(self):
        """AC2: held_acceptance is a known key."""
        self.assertIn('held_acceptance', records.RECORD_KEYS)
        self.assertNotIn('6.2:unknown_key', rules(rec()))

    def test_other_fields_of_the_record(self):
        """AC3: another fact_kind, source_class or subject, a person's class among them, or none of them, or no commit,
        gives the finding."""
        for kw in ({'fact_kind': 'observation'}, {'fact_kind': 'claim'}, {'source_class': 'human_authority'},
                   {'source_class': 'deterministic_tool_local'}, {'source_class': 'same_lineage_review'},
                   {'subject': 'INT-1'}, {'subject': 'TASK-'}):
            self.assertIn('6.2:held_acceptance', rules(rec(**kw)), kw)
        for key in ('fact_kind', 'source_class', 'subject', 'commit', 'decision_ref', 'approval_binding'):
            record = rec()
            del record[key]
            self.assertIn('6.2:held_acceptance', rules(record), key)

    def test_no_other_record_key(self):
        """AC3: any other key of the record, one section 6.2 names or not, gives the finding."""
        for key, v in (('outcome', 'pass'), ('gate', 'G1'), ('dimension', 'x'), ('evidence_type', 'held_acceptance'),
                       ('intent_versions', {}), ('session', 's'), ('refers_to', 'x'), ('made_up', 1)):
            self.assertIn('6.2:held_acceptance', rules(rec(**{key: v})), key)
        self.assertIn('6.2:unknown_key', rules(rec(made_up=1)))

    def test_other_event_types(self):
        """AC3: a violation.detected or decision payload carrying the key is refused: it holds other keys."""
        for event_type, kw in (('violation.detected', {'outcome': 'blocking', 'blocking_kind': 'violation'}),
                               ('decision.acceptance', {'decision': 'ACCEPT'}),
                               ('decision.execution', {'decision': 'STOP: violation'})):
            found = [f.rule for f in records.check_payload(event_type, rec(**kw))]
            self.assertIn('6.2:held_acceptance', found, event_type)

    def test_value(self):
        """AC4: a value that is not exactly task_content_hash of 64 lowercase hex digits gives the finding and nothing
        raises."""
        for bad in (None, [], SHA, 1, {}, {1: object()}, {'task_content_hash': SHA, 'x': 1},
                    {'task_content_hash': SHA[:-1]}, {'task_content_hash': SHA.upper()}, {'task_content_hash': SHA + '\n'},
                    {'task_content_hash': 1}, {'task_content_hash': None}):
            self.assertIn('6.2:held_acceptance', rules(rec(held_acceptance=bad)), repr(bad))

    def test_open_items(self):
        """TASK-370 AC1: open_items beside task_content_hash is of form when it is a non-empty object from DEF- and
        digits to non-empty strings; any other value of it, and any third key, gives the finding and nothing raises."""
        good = {'DEF-1': 'why', 'DEF-0158': 'x = y -- z'}
        self.assertEqual(rules(rec(held_acceptance={'task_content_hash': SHA, 'open_items': good})), [])
        for bad in ({}, None, [], ['DEF-1'], 'DEF-1', {'DEF-1': ''}, {'DEF-1': None}, {'DEF-1': 1}, {'DEF-1': ['why']},
                    {'DEF-': 'why'}, {'def-1': 'why'}, {'TASK-1': 'why'}, {'DEF-1\n': 'why'}, {'DEF-\u0661': 'why'},
                    {1: 'why'}, dict(good, **{'DEF-2': ''})):
            found = rules(rec(held_acceptance={'task_content_hash': SHA, 'open_items': bad}))
            self.assertEqual(found, ['6.2:held_acceptance'], repr(bad))
        for value in ({'open_items': good}, {'task_content_hash': SHA, 'open_items': good, 'x': 1}):
            self.assertIn('6.2:held_acceptance', rules(rec(held_acceptance=value)), value)

    def test_binding(self):
        """AC4: an approval_binding of another kind or hash, or of another form, gives the finding."""
        for binding in ({'kind': 'contract', 'hash': SHA}, {'kind': 'acceptance', 'hash': 'f' * 64},
                        {'kind': 'acceptance', 'hash': SHA, 'x': 1}, None, 'acceptance'):
            self.assertIn('6.2:held_acceptance', rules(rec(approval_binding=binding)), repr(binding))

    def test_decision_ref(self):
        """AC4: a decision_ref that is not ASCII letters, digits and "-" gives the finding."""
        for ref in ('', 'D_1', 'D 1', 'D-1\n', 'Đ-1', 'D-١', 1, None):
            self.assertIn('6.2:held_acceptance', rules(rec(decision_ref=ref)), repr(ref))

    def test_record_id(self):
        """AC5: the record_id is held-acceptance-, the task_content_hash, "-" and the decision_ref."""
        for bad in ('held-acceptance-' + '0' * 64 + '-D-9400', 'held-acceptance-%s-D-9401' % SHA,
                    'held-acceptance-' + SHA, 'held-acceptance-%s-D-9400\n' % SHA, 'x'):
            self.assertEqual(rules(rec(record_id=bad)), ['6.2:held_acceptance'], bad)

    def test_without_the_key(self):
        """AC2: a record without the key gets no held_acceptance finding: a contract approval is judged as before, and
        so is an acceptance-kind authority record that lacks the key."""
        record = rec()
        del record['held_acceptance']
        self.assertEqual(records.check_held_acceptance(record), [])
        self.assertEqual(records.check_record(record), [])
        approval = {'record_id': 'x', 'fact_kind': 'authority', 'source_class': 'human_authority', 'recorder': 'made up',
                    'subject': 'TASK-100', 'approval_binding': {'kind': 'contract', 'hash': SHA}}
        self.assertEqual(records.check_record(approval), [])


if __name__ == '__main__':
    unittest.main()
