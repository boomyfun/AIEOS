"""Unit tests of the ci_fetch rule of aieos_bootstrap.records (task TASK-198; specification 2 section 6.2, revision 17):
check_ci_fetch and its call from check_record and check_payload, over records made up for the test. Each test names its
criteria in its own docstring."""

import copy
import unittest

from aieos_bootstrap import ci_read
from aieos_bootstrap import records

RUN = {'id': 47000000001, 'head_sha': 'a' * 40, 'head_branch': 'task/TASK-100', 'event': 'push',
       'path': '.github/workflows/aieos-checks.yml', 'run_attempt': 1, 'status': 'completed', 'conclusion': 'success'}
JOBS = [{'id': 91, 'name': 'checks', 'conclusion': 'success',
         'steps': [{'number': 1, 'name': 'G1 build', 'conclusion': 'success'},
                   {'number': 2, 'name': 'kiểm tra', 'conclusion': None}]}]


def read_value():
    return ci_read.fetch_value(RUN['id'], {'result': 'read', 'reason': None, 'run': copy.deepcopy(RUN),
                                           'jobs': copy.deepcopy(JOBS)})


def refused_value(reason='status'):
    return ci_read.fetch_value(5, {'result': 'refused', 'reason': reason, 'run': None, 'jobs': None})


def rec(value, **kw):
    r = {'record_id': ci_read.fetch_record_id(value), 'fact_kind': 'observation',
         'source_class': 'deterministic_tool_local', 'recorder': 'the core, made up', 'subject': 'TASK-100',
         'evidence_type': 'ci_fetch', 'ci_fetch': value}
    r.update(kw)
    return r


def rules(record):
    return [f.rule for f in records.check_record(record)]


def broken(path, new):
    """A record of read_value with one place of the value changed, its record_id remade for the changed value."""
    value = read_value()
    at = value
    for key in path[:-1]:
        at = at[key]
    at[path[-1]] = new
    return rec(value)


class CiFetch(unittest.TestCase):
    def test_well_formed(self):
        """AC2: a read and every refused answer give no finding, in check_record and check_payload."""
        self.assertEqual(records.check_record(rec(read_value())), [])
        self.assertEqual(records.check_payload('record.added', rec(read_value())), [])
        for reason in ('argument', 'connect', 'status', 'size', 'json', 'form', 'pages'):
            self.assertEqual(records.check_record(rec(refused_value(reason))), [], reason)
        self.assertEqual(records.check_record(rec(broken(['jobs'], [])['ci_fetch'])), [])

    def test_key_is_known(self):
        """AC2: ci_fetch is a known key."""
        self.assertIn('ci_fetch', records.RECORD_KEYS)
        self.assertNotIn('6.2:unknown_key', rules(rec(read_value())))

    def test_record_id_form(self):
        """AC5: the reader's record_id passes (a non-ASCII text included); another form or run id gives the finding; the digest
        itself is not recomputed."""
        value = read_value()
        self.assertEqual(rules(rec(value)), [])
        self.assertEqual(rules(rec(value, record_id='ci-fetch-47000000001-' + '0' * 64)), [])
        digest = ci_read.fetch_record_id(value).rsplit('-', 1)[1]
        for bad in ('ci-fetch-47000000002-' + digest, 'ci-fetch-47000000001-' + digest[:-1], 'ci-fetch-47000000001-' +
                    digest.upper(), 'x-' + ci_read.fetch_record_id(value), 'made-up'):
            self.assertEqual(rules(rec(value, record_id=bad)), ['6.2:ci_fetch'], bad)

    def test_fixed_values(self):
        """AC3: a wrong evidence_type, fact_kind, source_class or subject gives the finding."""
        value = read_value()
        for kw in ({'evidence_type': 'tests'}, {'fact_kind': 'claim'},
                   {'source_class': 'deterministic_tool_external_ci'}, {'subject': 'INT-001'}):
            self.assertEqual(rules(rec(value, **kw)), ['6.2:ci_fetch'], kw)

    def test_value_form(self):
        """AC4: each part of the value out of form gives the finding."""
        value = read_value()
        value['run_id'] = 47000000001  # not made by broken(): the reader's id function takes a text
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=value)))
        cases = [(['run_id'], '047000000001'), (['result'], 'other'), (['reason'], 'status'),
                 (['run'], None), (['jobs'], None), (['run', 'id'], 47000000002), (['run', 'id'], True),
                 (['run', 'run_attempt'], 0), (['run', 'head_branch'], ''), (['run', 'conclusion'], 1),
                 (['jobs', 0, 'id'], '91'), (['jobs', 0, 'name'], None), (['jobs', 0, 'steps'], None),
                 (['jobs', 0, 'steps', 0, 'number'], 1.0), (['jobs', 0, 'steps', 0, 'conclusion'], ''),
                 (['jobs', 0, 'steps', 0, 'name'], '\ud800'), (['jobs', 0, 'steps', 0], {'number': 1, 'name': 'x'})]
        for path, new in cases:
            self.assertIn('6.2:ci_fetch', rules(broken(path, new)), (path, new))

    def test_run_job_and_step_keys_and_texts(self):
        """AC4: a key more or less in run, a job or a step gives the finding; so does a run text or a job conclusion of
        another type."""
        value = read_value()
        for part in (value['run'], value['jobs'][0], value['jobs'][0]['steps'][0]):
            for key in sorted(part):
                changed = read_value()
                at = changed['run'] if part is value['run'] else changed['jobs'][0]
                if part is value['jobs'][0]['steps'][0]:
                    at = changed['jobs'][0]['steps'][0]
                del at[key]
                self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=changed)), key)
        for path, new in ((['run', 'extra'], 1), (['jobs', 0, 'extra'], 1), (['jobs', 0, 'steps', 0, 'extra'], 1),
                          (['run', 'head_sha'], 1), (['run', 'event'], ''), (['run', 'path'], None), (['run', 'status'], 1),
                          (['jobs', 0, 'conclusion'], 1)):
            self.assertIn('6.2:ci_fetch', rules(broken(path, new)), path)

    def test_large_numbers(self):
        """AC4: a number or run_id of 2**63 or more, or thousands of digits, gives the finding and nothing raises."""
        for path, new in ((['run', 'run_attempt'], 2 ** 63), (['jobs', 0, 'id'], 10 ** 5000),
                          (['jobs', 0, 'steps', 0, 'number'], 2 ** 63)):
            value = read_value()
            at = value
            for key in path[:-1]:
                at = at[key]
            at[path[-1]] = new
            self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=value)), path)
        value = read_value()
        value['run']['id'] = 10 ** 5000
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=value)))
        for run_id in (str(2 ** 63), '1' * 5000):
            value = refused_value()
            value['run_id'] = run_id
            self.assertIn('6.2:ci_fetch', rules(rec(refused_value(), ci_fetch=value)), len(run_id))
        value = refused_value()
        value['run_id'] = str(2 ** 63 - 1)
        self.assertEqual(rules(rec(value)), [])

    def test_refused_form(self):
        """AC4: a refused answer with another reason, or with a run or jobs, gives the finding."""
        for kw in ({'reason': None}, {'reason': 'other'}, {'run': {}}, {'jobs': []}):
            value = refused_value()
            value.update(kw)
            self.assertIn('6.2:ci_fetch', rules(rec(value)), kw)

    def test_extra_or_missing_key(self):
        """AC4: a value with a key more or less gives the finding; the check never raises on a value json cannot write."""
        value = read_value()
        value['extra'] = 1
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=value)))
        value = read_value()
        del value['jobs']
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=value)))
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch={1: object()})))
        self.assertIn('6.2:ci_fetch', rules(rec(read_value(), ci_fetch=None)))

    def test_without_the_key(self):
        """AC2: a record without the key gets no ci_fetch finding, the name alone included."""
        record = rec(read_value())
        del record['ci_fetch']
        self.assertEqual(records.check_ci_fetch(record), [])
        self.assertEqual(records.check_record(record), [])


if __name__ == '__main__':
    unittest.main()
