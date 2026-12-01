"""Unit tests of aieos_bootstrap.session_violation's reading of adapter.violation's answer (task TASK-186, AC4, AC5
and AC6): each field is read once, and a released that is not exactly a lease is refused. Stand-ins give the lookup and
adapter.violation; no file is opened or written and no process starts. Each test names its criteria in its own
docstring."""

import ast
import datetime
import pathlib
import re
import unittest
from unittest import mock

from aieos_bootstrap import adapter
from aieos_bootstrap import session_violation as sv
from aieos_bootstrap import writer

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap'
ROOT = str(pathlib.Path(__file__).resolve().parents[2] / 'no-such-adapter-root')
TASK = 'TASK-100'
NOW = datetime.datetime(2026, 10, 16, 12, 0, 0, tzinfo=datetime.timezone.utc)
EPOCH = 'epoch-value-0123456789abcdef'
LEASE = {'task_id': TASK, 'fencing_token': {'epoch': EPOCH, 'counter': 3}, 'expires_at': NOW}
FREE = {'task_id': TASK, 'expires_at': NOW}
NO_MAPPING = 'entry: adapter.violation gave no result mapping'
LEAK = 'leak epoch %s counter 3' % EPOCH


def core(**over):
    c = {'result': 'done', 'reason': None, 'findings': ['kept'], 'appended': ['ev'], 'duplicate': ['du'],
         'released': dict(LEASE)}
    c.update(over)
    return c


def answer(core_value=None, released=None, findings=('kept',)):
    return adapter._result('done', None, findings, core_value, 'STOP: violation', released=released)


def call(given):
    with mock.patch.object(adapter, 'violation', lambda *a, **k: given):
        return sv.session_violation(ROOT, 's-1', {}, 'ev', 'r', NOW,
                                    lookup=lambda r, s, n: writer.StoreResult('done', 'tied', value=dict(LEASE)))


class Once(dict):
    """A dict that gives each key's value at its first read and a token-holding value at every later one."""

    def __init__(self, items):
        dict.__init__(self, items)
        self.reads = {}

    def __getitem__(self, key):
        self.reads[key] = self.reads.get(key, 0) + 1
        return dict.__getitem__(self, key) if self.reads[key] == 1 else LEAK

    def get(self, key, default=None):
        return self[key] if key in self else default


class OnceList(list):
    """A list that gives its items at its first walk and a token-holding item at every later one."""

    def __init__(self, items):
        list.__init__(self, items)
        self.walks = 0

    def __iter__(self):
        self.walks += 1
        return list.__iter__(self) if self.walks == 1 else iter([LEAK])


class AC4ReadOnce(unittest.TestCase):

    def test_each_field_of_the_answer_is_read_once(self):
        """TASK-186 AC4: with dict and list subclasses whose second reads differ, every key of the answer, of core and
        of both released mappings is read at most once and every list is walked at most once; the result holds the
        first reads only."""
        inner = {'released': Once(LEASE), 'findings': OnceList(['kept']), 'appended': OnceList(['ev']),
                 'duplicate': OnceList(['du'])}
        c = Once(core(**inner))
        released = Once(LEASE)
        found = OnceList(['kept'])
        given = Once(answer(c, released))
        dict.__setitem__(given, 'findings', found)
        out = call(given)
        self.assertEqual((out['result'], out['findings'], out['released']), ('done', ['kept'], FREE))
        self.assertEqual(out['core'], core(released=FREE))
        for name, mapping in (('answer', given), ('core', c), ('released', released), ('core released',
                                                                                    inner['released'])):
            with self.subTest(mapping=name):
                self.assertEqual([k for k, n in mapping.reads.items() if n > 1], [])
        for name, walked in (('findings', found), ('core findings', inner['findings']),
                             ('appended', inner['appended']), ('duplicate', inner['duplicate'])):
            with self.subTest(walked=name):
                self.assertEqual(walked.walks, 1)


class AC5Released(unittest.TestCase):

    def test_a_released_that_is_not_exactly_a_lease_is_refused(self):
        """TASK-186 AC5: a released, of the answer or of core, with another key, a missing key, a task_id that is not
        a task id str, or an expires_at that is not a UTC datetime in whole seconds gives "entry", NO_MAPPING, and
        the result holds nothing of it."""
        bad = {'extra key': dict(LEASE, note=EPOCH),
               'no expiry': {k: v for k, v in LEASE.items() if k != 'expires_at'},
               'no task': {k: v for k, v in LEASE.items() if k != 'task_id'}, 'empty': {},
               'task not a task': dict(LEASE, task_id=EPOCH),
               'task subclass': dict(LEASE, task_id=type('S', (str,), {})(TASK)),
               'expiry text': dict(LEASE, expires_at=EPOCH),
               'expiry naive': dict(LEASE, expires_at=NOW.replace(tzinfo=None)),
               'expiry fraction': dict(LEASE, expires_at=NOW.replace(microsecond=5))}
        for name, lease in bad.items():
            for where, given in (('answer', answer(core(), lease)),
                                 ('core', answer(core(released=lease), dict(LEASE)))):
                with self.subTest(case=name, where=where):
                    out = call(given)
                    self.assertEqual((out['result'], out['reason'], out['findings'], out['released'], out['core']),
                                     ('refused', 'entry', [NO_MAPPING], None, None))
                    self.assertNotIn(EPOCH, repr(out))

    def test_a_lease_and_none_pass(self):
        """TASK-186 AC5: a released that is exactly a lease is copied without its fencing_token, and None stays
        None."""
        out = call(answer(core(), dict(LEASE)))
        self.assertEqual((out['result'], out['released'], out['core']['released']), ('done', FREE, FREE))
        out = call(answer(core(released=None), None))
        self.assertEqual((out['result'], out['released'], out['core']['released']), ('done', None, None))


class AC6Stated(unittest.TestCase):

    def test_the_docstring_states_both(self):
        """TASK-186 AC6: session_violation.py's module docstring states the single read and the released check
        (whitespace collapsed)."""
        text = (SRC / 'session_violation.py').read_bytes().decode('utf-8')
        doc = ' '.join(ast.get_docstring(ast.parse(text)).split())
        for words in ('each field of the answer and of core is read once', 'a released that is not exactly a lease'):
            with self.subTest(words=words):
                self.assertIn(words, doc)


class AC8OwnTests(unittest.TestCase):

    def test_session_violation_once_tests_name_their_criteria(self):
        """TASK-186 AC8: every test function of this module names "TASK-186 ACn" in its own docstring and no other
        task's AC in qualified form."""
        tree = ast.parse(pathlib.Path(__file__).read_bytes().decode('utf-8'))
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test')]:
            doc = ' '.join((ast.get_docstring(fn) or '').split())
            with self.subTest(test=fn.name):
                self.assertTrue(re.findall(r'TASK-186 AC[0-9]+', doc))
                self.assertEqual(re.findall(r'TASK-(?!186 )[0-9]+ AC[0-9]+', doc), [])


if __name__ == '__main__':
    unittest.main()
