"""Unit tests of the scope review record of aieos_bootstrap.records (task TASK-353; specification 2 section 6.2,
revision 42): check_held_scope_review and its call from check_record and check_payload, over records made up for the
test. Each test names its criteria in its own docstring."""

import json
import unittest

from aieos_bootstrap import records

TO = 'a' * 40
FROM = 'b' * 40
CLAIMS = ['c' * 40, 'd' * 40]
RULE = '6.2:held_scope_review'


HASH = '0123456789abcdef' * 4
EVENT = 'fedcba9876543210' * 4


def rec(to=TO, start=FROM, claims=CLAIMS, **kw):
    r = {'record_id': 'scope-review-' + to, 'fact_kind': 'authority', 'source_class': 'decision_agent',
         'recorder': 'the core, made up', 'subject': to, 'commit': to, 'decision_ref': 'D-9400',
         'approval_binding': {'kind': 'scope_review', 'hash': HASH},
         'held_scope_review': {'from': start, 'to': to, 'claims': list(claims)}}
    if claims:
        r['refers_to'] = EVENT
    r.update(kw)
    return r


def rules(record):
    return [f.rule for f in records.check_record(record)]


def line(record, **envelope):
    event = {'event_id': 'e1', 'type': 'record.added', 'appended_at': '2026-01-01T00:00:00Z', 'seq': 1,
             'payload': record}
    event.update(envelope)
    return event


class ScopeReview(unittest.TestCase):
    def test_well_formed(self):
        """AC1: with claims, with none, and as a review that sets the start, no finding, in check_record, check_payload
        and check_held_scope_review; a 64-digit commit id too."""
        for r in (rec(), rec(claims=[]), rec(start=None, claims=[]), rec(to='f' * 64, claims=['1' * 64]),
                  rec(claims=['c' * 40])):
            self.assertEqual(records.check_record(r), [], r)
            self.assertEqual(records.check_payload('record.added', r), [], r)
            self.assertEqual(records.check_held_scope_review(r), [], r)

    def test_key_and_kind_are_known(self):
        """AC1: the key and the binding kind are known."""
        self.assertIn('held_scope_review', records.RECORD_KEYS)
        self.assertIn('scope_review', records.BINDING_KINDS)

    def test_kind_only_with_the_key(self):
        """AC2: the kind scope_review without the key is refused, on an authority record and on any other."""
        for kw in ({}, {'fact_kind': 'observation'}, {'source_class': 'human_authority'}):
            r = rec(**kw)
            del r['held_scope_review']
            self.assertIn(RULE, rules(r), kw)

    def test_key_only_with_the_kind(self):
        """AC2: the key with no binding, another kind or another form of the binding is refused."""
        r = rec()
        del r['approval_binding']
        self.assertIn(RULE, rules(r))
        for binding in ({'kind': 'acceptance', 'hash': HASH}, {'kind': 'scope_review'}, None, 'scope_review',
                        {'kind': 'scope_review', 'hash': HASH, 'x': 1}):
            self.assertIn(RULE, rules(rec(approval_binding=binding)), repr(binding))
        self.assertIn('6.2:approval_binding', rules(rec(approval_binding={'kind': 'scope_review', 'hash': 'x'})))
        for binding in ({'kind': 'acceptance', 'hash': HASH}, {'kind': 'contract', 'hash': HASH}):
            self.assertIn(RULE, rules(rec(approval_binding=binding)), repr(binding))

    def test_from_null_has_no_claim(self):
        """AC3: a review that sets the start holds no claim."""
        self.assertIn(RULE, rules(rec(start=None)))

    def test_refers_to(self):
        """AC4: refers_to is there, as an event id's form, exactly when there is a claim."""
        r = rec()
        del r['refers_to']
        self.assertIn(RULE, rules(r))
        for other in ('x', EVENT.upper(), EVENT[:-1], None):
            self.assertIn(RULE, rules(rec(refers_to=other)), repr(other))
        self.assertIn(RULE, rules(rec(claims=[], refers_to=EVENT)))

    def test_hashes_are_checked_for_form_only(self):
        """AC9 (a stated limit): another 64-digit hash of the binding and another 64-digit event id are accepted."""
        other = 'f' * 64
        self.assertEqual(rules(rec(approval_binding={'kind': 'scope_review', 'hash': other}, refers_to=other)), [])

    def test_value(self):
        """AC5: a value of another form gives the finding and nothing raises."""
        good = {'from': FROM, 'to': TO, 'claims': CLAIMS}
        for bad in (None, [], 1, TO, {}, {1: object()}, dict(good, x=1), {'from': FROM, 'to': TO},
                    dict(good, to=None), dict(good, to=TO[:-1]), dict(good, to=TO.upper()), dict(good, to=TO + '\n'),
                    dict(good, **{'from': ''}), dict(good, **{'from': 'x' * 40}), dict(good, claims=None),
                    dict(good, claims=tuple(CLAIMS)), dict(good, claims=CLAIMS[:1] * 2), dict(good, claims=[1]),
                    dict(good, claims=[{}]), dict(good, claims=['c' * 39])):
            self.assertIn(RULE, rules(rec(held_scope_review=bad)), repr(bad))

    def test_names_of_the_commit(self):
        """AC6: subject, commit and record_id name the reviewed commit."""
        for kw in ({'subject': FROM}, {'commit': FROM}, {'record_id': 'scope-review-' + FROM}, {'record_id': TO},
                   {'subject': 'TASK-1'}):
            self.assertIn(RULE, rules(rec(**kw)), kw)
        for key in ('subject', 'commit', 'record_id'):
            r = rec()
            del r[key]
            self.assertIn(RULE, rules(r), key)

    def test_who(self):
        """AC7: only an authority record of the decision agent with a decision id; a person's class is refused."""
        for kw in ({'fact_kind': 'observation'}, {'fact_kind': 'claim'}, {'fact_kind': 'interpretation'},
                   {'source_class': 'human_authority'}, {'source_class': 'deterministic_tool_local'},
                   {'decision_ref': 'D 1'}, {'decision_ref': ''}, {'decision_ref': 1}):
            self.assertIn(RULE, rules(rec(**kw)), kw)
        r = rec()
        del r['decision_ref']
        self.assertIn(RULE, rules(r))

    def test_no_other_record_key(self):
        """AC8: any other key of the record gives the finding."""
        for key, v in (('outcome', 'pass'), ('gate', 'G1'), ('dimension', 'x'), ('evidence_type', 'held_scope_review'),
                       ('intent_versions', {}), ('session', 's'), ('basis', 'x'), ('made_up', 1)):
            self.assertIn(RULE, rules(rec(**{key: v})), key)

    def test_other_event_types(self):
        """AC8: a violation.detected or decision payload carrying the key is refused."""
        for event_type, kw in (('violation.detected', {'outcome': 'blocking', 'blocking_kind': 'violation',
                                                       'fact_kind': 'observation'}),
                               ('decision.acceptance', {'decision': 'ACCEPT'}),
                               ('decision.execution', {'decision': 'STOP: violation'})):
            found = [f.rule for f in records.check_payload(event_type, rec(**kw))]
            self.assertIn(RULE, found, event_type)

    def test_in_a_log_line(self):
        """AC9: a record.added line with the record and no task_id gives no finding; with a task_id it does."""
        good = json.dumps(line(rec())) + '\n'
        self.assertEqual(list(records.check_log(good.encode('utf-8')).findings()), [])
        bad = json.dumps(line(rec(), task_id='TASK-1')) + '\n'
        self.assertIn('6.1:task_id', [f.rule for _, f in records.check_log(bad.encode('utf-8')).findings()])


if __name__ == '__main__':
    unittest.main()
