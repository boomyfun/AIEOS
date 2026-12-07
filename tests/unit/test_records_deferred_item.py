"""Unit tests of the deferred_item rule of aieos_bootstrap.records (task TASK-245; specification 2 section 6.2,
revision 26): check_deferred_item and its call from check_record, over records made up for the test. Each test names its
criteria in its own docstring."""

import json
import unittest

from aieos_bootstrap import records

COMMIT = 'c' * 40
VALUES = {
    'opened': {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'TASK-300',
               'blocks_release': False, 'paths': []},
    'accepted_limit': {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-100', 'paths': ['a.py']},
    'closed': {'action': 'closed', 'evidence': 'some-record'},
    'dropped': {'action': 'dropped', 'why': 'w'},
}
ENDS = {'opened': 'opened', 'accepted_limit': 'opened', 'closed': 'ended', 'dropped': 'ended'}


def rec(action='opened', subject='DEF-7', value=None, **kw):
    r = {'record_id': 'deferred-%s-%s' % (subject, ENDS[action]), 'fact_kind': 'claim',
         'source_class': 'agent_declared', 'recorder': 'the core, made up', 'subject': subject,
         'deferred_item': dict(VALUES[action]) if value is None else value}
    if action == 'closed':
        r['commit'] = COMMIT
    r.update(kw)
    return r


def rules(record):
    return [f.rule for f in records.check_record(record)]


def event(payload, **kw):
    e = {'event_id': 'e-1', 'type': 'record.added', 'appended_at': '2026-12-08T00:00:00Z', 'seq': 1, 'payload': payload}
    e.update(kw)
    return e


class DeferredItem(unittest.TestCase):
    def test_well_formed(self):
        """AC1: a well-formed record of each action gives no finding, in check_record, check_payload and the rule."""
        full = dict(VALUES['opened'], blocks_release=True, resolve_in='M8', paths=['src/x.py', 'docs/y.md'])
        for r in [rec(a) for a in VALUES] + [rec(value=full), rec(subject='DEF-0007')]:
            self.assertEqual(records.check_record(r), [], r)
            self.assertEqual(records.check_payload('record.added', r), [], r)
            self.assertEqual(records.check_deferred_item(r), [], r)

    def test_record_without_the_key(self):
        """AC1: a record without the key gets no finding of the rule, whatever its subject."""
        self.assertEqual(records.check_deferred_item({'subject': 'DEF-1', 'fact_kind': 'claim'}), [])

    def test_fixed_values(self):
        """AC2: another fact_kind, source_class or subject, or none of them, gives the finding."""
        for kw in ({'fact_kind': 'observation'}, {'fact_kind': 'authority'}, {'source_class': 'decision_agent'},
                   {'source_class': 'deterministic_tool_local'}, {'source_class': 'human_authority'},
                   {'subject': 'TASK-1'}, {'subject': 'DEF-'}, {'subject': 'def-1'}):
            self.assertIn('6.2:deferred_item', rules(rec(**kw)), kw)
        for key in ('fact_kind', 'source_class', 'subject', 'record_id'):
            record = rec()
            del record[key]
            self.assertIn('6.2:deferred_item', rules(record), key)

    def test_no_other_record_key(self):
        """AC2: any other key of the record gives the finding, a commit on a record that does not close among them."""
        for key, v in (('outcome', 'pass'), ('evidence_type', 'x'), ('session', 's'), ('refers_to', 'x'),
                       ('made_up', 1)):
            for action in VALUES:
                self.assertIn('6.2:deferred_item', rules(rec(action, **{key: v})), (action, key))
        for action in ('opened', 'accepted_limit', 'dropped'):
            self.assertIn('6.2:deferred_item', rules(rec(action, commit=COMMIT)), action)

    def test_closed_needs_a_commit(self):
        """AC3: a closed record without a commit gives the finding; a malformed commit gives the commit finding."""
        record = rec('closed')
        del record['commit']
        self.assertEqual(rules(record), ['6.2:deferred_item'])
        self.assertIn('6.2:commit', rules(rec('closed', commit='abc')))

    def test_value_that_is_no_object_or_has_no_known_action(self):
        """AC4: a value that is not an object, or whose action is absent or unknown, gives the finding."""
        for value in (None, 'opened', [], {}, {'action': 'reopened'}, {'action': 1}, {'why': 'w'}):
            record = rec()
            record['deferred_item'] = value
            self.assertEqual(rules(record), ['6.2:deferred_item'], value)

    def test_keys_of_each_action(self):
        """AC4: a missing key or a further key of the value gives the finding."""
        for action, value in VALUES.items():
            for key in value:
                if key != 'action':
                    short = {k: v for k, v in value.items() if k != key}
                    self.assertIn('6.2:deferred_item', rules(rec(action, value=short)), (action, key))
            self.assertIn('6.2:deferred_item', rules(rec(action, value=dict(value, more='x'))), action)

    def test_forms_of_the_values(self):
        """AC5: each value of the wrong form gives one finding."""
        bad = {'title': ('', 1), 'why': ('', None), 'resume_when': ('', 2), 'resolve_in': ('', []),
               'evidence': ('', 3), 'blocks_release': (0, 1, 'true', None), 'task': ('', 'T-1', 'TASK-', 'DEF-1'),
               'paths': ('a', [''], [1], ['a', 'a'], None)}
        for action, value in VALUES.items():
            for key in value:
                for wrong in bad.get(key, ()):
                    record = rec(action, value=dict(value, **{key: wrong}))
                    self.assertEqual(rules(record), ['6.2:deferred_item'], (action, key, wrong))

    def test_record_id(self):
        """AC6: the record_id names the subject, and says opened for the two openings and ended for the two ends."""
        for action in VALUES:
            other = 'ended' if ENDS[action] == 'opened' else 'opened'
            for wrong in ('deferred-DEF-7-%s' % other, 'deferred-DEF-8-%s' % ENDS[action], 'DEF-7'):
                self.assertEqual(rules(rec(action, record_id=wrong)), ['6.2:deferred_item'], (action, wrong))

    def test_envelope(self):
        """AC7: an event that adds such a record has no finding without a task_id, and the section 6.1 finding with
        one."""
        def log_rules(e):
            return [f.rule for _, f in records.check_log(json.dumps(e) + '\n').findings()]

        self.assertEqual(log_rules(event(rec())), [])
        self.assertEqual(log_rules(event(rec(), task_id='TASK-1')), ['6.1:task_id'])


if __name__ == '__main__':
    unittest.main()
