"""Unit tests of the status numbers of `aieos status` (task TASK-264; specification 7 section 3 :54, :58; working record
DEF-0158): the key deferred of execution.status_report, its form check and its lines in cli.py. Every log is built in
memory with eventlog.append and given through a read_log stand-in that records its calls. No test writes a file, reads
one, starts a process or reads a clock. Each test names its criteria in its own docstring."""

import datetime
import json
import unittest
from unittest import mock

from aieos_bootstrap import cli, defer_command, deferred_items, eventlog, execution, writer

ROOT = 'C:/status-root-264'
NOW = datetime.datetime(2026, 12, 9, 12, 0, 0, tzinfo=datetime.timezone.utc)
COMMIT = 'c' * 40
LOG_ONLY = 'deferred items: counted from the event log only (the files under docs/Deferred are not read)'
COUNTS = {'opened': 4, 'closed': 1, 'dropped': 1, 'accepted_limits': 1, 'open': 2, 'open_blocking': 1,
          'blocking_dropped': 1}


def record(item, end, value, **kw):
    r = {'record_id': 'deferred-%s-%s' % (item, end), 'fact_kind': 'claim', 'source_class': 'agent_declared',
         'recorder': 'the core, made up', 'subject': item, 'deferred_item': value}
    r.update(kw)
    return r


def opening(item, blocking=False):
    return record(item, 'opened', {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r',
                                   'resolve_in': 'M8', 'blocks_release': blocking, 'paths': []})


def limit(item):
    return record(item, 'opened', {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-1', 'paths': []})


def closing(item):
    return record(item, 'ended', {'action': 'closed', 'evidence': 'proof'}, commit=COMMIT)


def drop(item):
    return record(item, 'ended', {'action': 'dropped', 'why': 'w'})


def proof():
    return {'record_id': 'proof', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
            'recorder': 'ci, made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': COMMIT}


def log_of(*payloads):
    data = b''
    for number, payload in enumerate(payloads, 1):
        task = payload['subject'] if payload['subject'].startswith('TASK-') else None
        r = eventlog.append(data, 'record.added', payload, 'e%d' % number, NOW, task_id=task, recorder='made up')
        assert r.result == 'appended', (r.reason, r.findings)
        data += r.line
    return data


def mixed():
    """Four opened (DEF-1 open and blocking, DEF-3 closed, DEF-4 dropped and blocking, DEF-5 open), one limit."""
    return log_of(opening('DEF-1', True), limit('DEF-2'), proof(), opening('DEF-3', True), closing('DEF-3'),
                  opening('DEF-4', True), drop('DEF-4'), opening('DEF-5'))


class Reader:
    def __init__(self, value):
        self.value = value
        self.calls = []

    def __call__(self, root):
        self.calls.append(root)
        return self.value


class Clock:
    def __call__(self):
        return NOW


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)

    def flush(self):
        pass


def status_output(data, *flags):
    reader = Reader(data)
    sink = Sink()
    with mock.patch.object(writer, 'read_log', reader):
        code = cli.main(['status', '--root', ROOT] + list(flags), sink, {}, Clock())
    return code, ''.join(sink.writes), reader


class TASK264AC1Key(unittest.TestCase):
    def test_the_key_and_its_numbers(self):
        """TASK-264 AC1: status_report gives STATUS_KEYS with deferred last, and over a log of five items the seven
        numbers of deferred_items.COUNTS, read once."""
        reader = Reader(mixed())
        value, found = execution.status_report(ROOT, NOW, read_log=reader)
        self.assertIsNone(found)
        self.assertEqual(execution.STATUS_KEYS[-1], 'deferred')
        self.assertEqual(set(value), set(execution.STATUS_KEYS))
        self.assertEqual(value['deferred'], COUNTS)
        self.assertEqual(tuple(value['deferred']), deferred_items.COUNTS)
        self.assertEqual(reader.calls, [ROOT])

    def test_an_empty_log_gives_zeros(self):
        """TASK-264 AC1: an empty log gives all seven numbers 0."""
        value, found = execution.status_report(ROOT, NOW, read_log=Reader(b''))
        self.assertIsNone(found)
        self.assertEqual(value['deferred'], dict.fromkeys(deferred_items.COUNTS, 0))

    def test_the_cli_names_are_those_of_the_reader(self):
        """TASK-264 AC4: cli's own tuple of the seven names equals deferred_items.COUNTS."""
        self.assertEqual(cli._DEFERRED_KEYS, deferred_items.COUNTS)

    def test_a_log_the_checker_refuses_still_refuses_status(self):
        """TASK-264 AC6: bytes that check_log refuses give findings and no deferred key."""
        value, found = execution.status_report(ROOT, NOW, read_log=Reader(b'not json\n'))
        self.assertIsNone(value)
        self.assertTrue(found and all(f.startswith('log: line ') for f in found), found)

    def test_the_numbers_are_those_of_defer_list(self):
        """TASK-264 AC5: over the same bytes, open, accepted_limits and dropped equal the lengths of the three lists of
        `defer list --json`."""
        data = mixed()
        value, _ = execution.status_report(ROOT, NOW, read_log=Reader(data))
        code, text = defer_command.run(['list', '--root', ROOT, '--json'], {}, Clock(), None, read_log=lambda root: data)
        shown = json.loads(text)
        self.assertEqual(code, 0)
        counts = value['deferred']
        self.assertEqual((counts['open'], counts['accepted_limits'], counts['dropped']),
                         (len(shown['open']), len(shown['accepted_limits']), len(shown['dropped'])))
        self.assertEqual(shown['findings'], [])


class TASK264AC2Lines(unittest.TestCase):
    def test_not_ready_with_a_blocking_item_open(self):
        """TASK-264 AC2: with one blocking item open the text ends with the numbers, "release: not ready (1 blocking
        items open)" and the log-only line, in that order."""
        code, out, reader = status_output(mixed())
        self.assertEqual(code, 0)
        self.assertEqual(reader.calls, [ROOT, ROOT])
        self.assertEqual(out.split('\n')[-4:], [
            'deferred items: opened 4, closed 1, dropped 1, accepted limits 1, open 2, open blocking 1, '
            'blocking dropped 1',
            'release: not ready (1 blocking items open)', LOG_ONLY, ''])

    def test_no_blocking_item_open_says_no_more(self):
        """TASK-264 AC2: with no blocking item open the release line is "release: no blocking item is open" and no line
        says that a release is ready."""
        code, out, _ = status_output(log_of(opening('DEF-1'), limit('DEF-2')))
        self.assertEqual(code, 0)
        self.assertIn('release: no blocking item is open\n', out)
        self.assertNotIn('not ready', out)
        self.assertNotIn('is ready', out)
        self.assertIn('deferred items: opened 1, closed 0, dropped 0, accepted limits 1, open 1, open blocking 0, '
                      'blocking dropped 0\n', out)

    def test_a_dropped_blocking_item_is_counted_not_open(self):
        """TASK-264 AC2: a dropped blocking item is in "blocking dropped" and does not make the release not ready."""
        code, out, _ = status_output(log_of(opening('DEF-1', True), drop('DEF-1')))
        self.assertEqual(code, 0)
        self.assertIn('open blocking 0, blocking dropped 1\n', out)
        self.assertIn('release: no blocking item is open\n', out)


class TASK264AC3Json(unittest.TestCase):
    def test_the_json_line_holds_the_numbers_and_no_release_key(self):
        """TASK-264 AC3: under --json the one line gains deferred, the seven numbers, and has no release key."""
        code, out, _ = status_output(mixed(), '--json')
        self.assertEqual(code, 0)
        self.assertEqual(out.count('\n'), 1)
        shown = json.loads(out)
        self.assertEqual(shown['deferred'], COUNTS)
        self.assertEqual(set(shown), {'deferred', 'drift', 'progress', 'requirements_lacking_assurance',
                                      'waiting_for_approval'})
        self.assertNotIn('docs/Deferred', out)


class TASK264AC4Form(unittest.TestCase):
    def good(self):
        return {'progress': [], 'drift': 'not available', 'waiting_for_approval': 'not available',
                'requirements_lacking_assurance': 'not available', 'deferred': dict(COUNTS)}

    def test_the_good_answer_is_in_form(self):
        """TASK-264 AC4: the answer with seven non-negative ints is in form."""
        self.assertTrue(cli._status_in_form(self.good()))

    def test_out_of_form_deferred_values(self):
        """TASK-264 AC4: a missing or extra count key, a bool, a negative number, a float, a str, a non-dict and a dict
        subclass for deferred are each out of form."""
        class Sub(dict):
            pass

        counts = dict(COUNTS)
        bad = [{k: v for k, v in counts.items() if k != 'open'}, dict(counts, extra=0), dict(counts, open=True),
               dict(counts, open=-1), dict(counts, open=1.0), dict(counts, open='1'), [], None, 'x', Sub(counts)]
        for value in bad:
            answer = self.good()
            answer['deferred'] = value
            self.assertFalse(cli._status_in_form(answer), value)
        without = self.good()
        del without['deferred']
        self.assertFalse(cli._status_in_form(without))

    def test_the_command_refuses_an_answer_out_of_form(self):
        """TASK-264 AC4: the command gives exit 1 and the out-of-form finding when deferred is out of form."""
        answer = self.good()
        answer['deferred'] = dict(COUNTS, open=-1)
        sink = Sink()
        with mock.patch.object(execution, 'status_report', mock.Mock(return_value=(answer, None))):
            code = cli.main(['status', '--root', ROOT], sink, {}, Clock())
        self.assertEqual((code, ''.join(sink.writes)), (1, 'finding: status: status_report gave an answer out of form\n'))


class TASK264AC8Findings(unittest.TestCase):
    def test_the_reader_findings_are_not_printed(self):
        """TASK-264 AC8: a log whose second opening of an id is a finding of the reader prints no finding line under
        status, and the numbers count the first opening only."""
        data = log_of(opening('DEF-1', True), limit('DEF-1'))
        self.assertTrue(deferred_items.read_items([json.loads(l) for l in data.splitlines()])['findings'])
        code, out, _ = status_output(data)
        self.assertEqual(code, 0)
        self.assertNotIn('finding', out)
        self.assertIn('opened 1, closed 0, dropped 0, accepted limits 0, open 1, open blocking 1, blocking dropped 0\n', out)


if __name__ == '__main__':
    unittest.main()
