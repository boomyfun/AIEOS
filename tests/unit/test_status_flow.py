"""Unit tests of the flow lines of `aieos status` (task TASK-276; DEF-0158 task (iii); specification 7 section 3 :58;
specification 2 section 7): status_flow.flow_lines over made-up events and limits, execution.log_events, and the
command status of cli.py with writer.read_log, gitread.run and flow_limit.read_flow_limit replaced by stand-ins. No test
starts a process, writes a file or reads a clock; only the purity test reads a file: the source of the module. Each
test names its criteria in its own docstring."""

import ast
import datetime
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli, eventlog, execution, flow_limit, status_flow, writer

SRC = pathlib.Path(__file__).resolve().parents[2] / 'src' / 'aieos_bootstrap' / 'status_flow.py'
ROOT = 'C:/status-root-276'
NOW = datetime.datetime(2026, 12, 10, 12, 0, 0, tzinfo=datetime.timezone.utc)
HEAD = 'a1' * 20
LIMIT = {'result': 'set', 'batch': 1, 'max_rise': 0, 'findings': []}
DEFAULT = {'result': 'default', 'batch': 5, 'max_rise': 0, 'findings': []}


def opening(item):
    return {'record_id': 'deferred-%s-opened' % item, 'fact_kind': 'claim', 'source_class': 'agent_declared',
            'recorder': 'the core, made up', 'subject': item,
            'deferred_item': {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
                              'blocks_release': False, 'paths': ['src/a.py']}}


def events(*parts):
    """Events in order: a mapping is a record (record.added), a str is an accepted task id."""
    out = []
    for n, part in enumerate(parts, 1):
        if isinstance(part, str):
            event = {'type': 'decision.acceptance', 'task_id': part, 'payload': {'next_task_state': 'ACCEPTED'}}
        else:
            event = {'type': 'record.added', 'payload': part}
        event['event_id'] = 'e-%d' % n
        out.append(event)
    return out


def log_bytes(*parts):
    data = b''
    for n, part in enumerate(parts, 1):
        if isinstance(part, str):
            payload = {'record_id': 'acc-%d' % n, 'fact_kind': 'interpretation',
                       'source_class': 'deterministic_tool_local', 'recorder': 'unit', 'subject': part,
                       'decision': 'ACCEPT', 'next_task_state': 'ACCEPTED'}
            r = eventlog.append(data, 'decision.acceptance', payload, 'acc-%d' % n, NOW, task_id=part)
        else:
            r = eventlog.append(data, 'record.added', part, 'e%d' % n, NOW, recorder='made up')
        assert r.result == 'appended', (r.reason, r.findings)
        data += r.line
    return data


def lines_for(evs, limit):
    calls = []

    def read_limit():
        calls.append(1)
        return limit
    return status_flow.flow_lines(evs, read_limit), calls


class TASK276Lines(unittest.TestCase):
    def test_no_acceptance_prints_nothing_and_reads_no_limit(self):
        """TASK-276 AC1: with no accepted task flow_lines gives [] and read_limit is not called."""
        got, calls = lines_for(events(opening('DEF-1')), LIMIT)
        self.assertEqual((got, calls), ([], []))

    def test_exceeded_line(self):
        """TASK-276 AC2: a last complete batch whose rise is greater than max_rise gives the line of specification 7
        :58 word for word."""
        got, _ = lines_for(events(opening('DEF-1'), 'TASK-1'), LIMIT)
        self.assertEqual(got, ['flow: limit exceeded (rise 1 in the last batch of 1 accepted tasks, limit 0)'])

    def test_a_complete_batch_not_exceeded_prints_nothing(self):
        """TASK-276 AC2: a complete batch with a rise of 0 gives no line."""
        got, _ = lines_for(events('TASK-1'), LIMIT)
        self.assertEqual(got, [])

    def test_so_far_line(self):
        """TASK-276 AC3: the incomplete batch is printed as "so far" with its rise and is not exceeded."""
        got, _ = lines_for(events(opening('DEF-1'), 'TASK-1'), DEFAULT)
        self.assertEqual(got, ['flow: so far (rise 1 in 1 of the 5 accepted tasks of the current batch, limit 0; '
                               'not counted as exceeded)'])

    def test_exceeded_then_so_far_then_findings(self):
        """TASK-276 AC2, AC3, AC4: the order of the lines is exceeded, so far, finding."""
        limit = {'result': 'error', 'batch': 2, 'max_rise': 0, 'findings': ['deferred_flow: out of form']}
        got, _ = lines_for(events(opening('DEF-1'), 'TASK-1', opening('DEF-2'), 'TASK-2', 'TASK-3'), limit)
        self.assertEqual([x.split(' (')[0] for x in got], ['flow: limit exceeded', 'flow: so far',
                                                           'flow: finding: deferred_flow: out of form'])

    def test_a_finding_is_printed_with_the_defaults(self):
        """TASK-276 AC4: a refused or error answer prints one line per str finding, with the defaults it used, even
        when no other flow line is printed."""
        limit = {'result': 'refused', 'batch': 1, 'max_rise': 0, 'findings': ['head: x', 7]}
        got, _ = lines_for(events('TASK-1'), limit)
        self.assertEqual(got, ['flow: finding: head: x (the defaults are used: batch 1, max_rise 0)'])

    def test_an_exception_of_read_limit_is_a_finding_with_the_defaults(self):
        """TASK-276 AC4: a raise in read_limit gives the finding "entry: <type name>"."""
        def bad():
            raise RuntimeError('x')
        got = status_flow.flow_lines(events('TASK-1'), bad)
        self.assertEqual(got, ['flow: so far (rise 0 in 1 of the 5 accepted tasks of the current batch, limit 0; '
                               'not counted as exceeded)',
                               'flow: finding: entry: RuntimeError (the defaults are used: batch 5, max_rise 0)'])

    def test_a_limit_out_of_form(self):
        """TASK-276 AC5: a limit answer that is not exactly the four keys with the right types gives one "not
        computed" line."""
        bad = [[], dict(LIMIT, extra=1), dict(LIMIT, result='other'), dict(LIMIT, batch=True), dict(LIMIT, batch='1'),
               dict(LIMIT, findings=()), {k: v for k, v in LIMIT.items() if k != 'findings'}]
        for limit in bad:
            got, _ = lines_for(events('TASK-1'), limit)
            self.assertEqual(got, ['flow: not computed (the limit answer is out of form)'], limit)

    def test_a_value_error_of_flow_is_one_line(self):
        """TASK-276 AC5: a batch outside 1 to 1000 gives "flow: not computed (<the message>)"."""
        got, _ = lines_for(events('TASK-1'), dict(LIMIT, batch=0))
        self.assertEqual(got, ['flow: not computed (batch is not an int from 1 to 1000)'])
        self.assertEqual(status_flow.flow_lines('x', lambda: LIMIT), ['flow: not computed (events is not a list of '
                                                                      'dicts)'])

    def test_any_other_exception_is_one_line(self):
        """TASK-276 AC5: an exception other than ValueError gives "flow: not computed (a step raised <type>)"."""
        with mock.patch.object(status_flow.deferred_flow, 'flow', side_effect=KeyError('k')):
            got = status_flow.flow_lines(events('TASK-1'), lambda: LIMIT)
        self.assertEqual(got, ['flow: not computed (a step raised KeyError)'])

    def test_the_defaults_are_those_of_the_reader(self):
        """TASK-276 AC4: the module's two defaults equal flow_limit's."""
        self.assertEqual((status_flow.DEFAULT_BATCH, status_flow.DEFAULT_MAX_RISE),
                         (flow_limit.DEFAULT_BATCH, flow_limit.DEFAULT_MAX_RISE))
        self.assertEqual(set(status_flow._KEYS), set(flow_limit.RESULT_KEYS))


class TASK276Purity(unittest.TestCase):
    def test_the_module_imports_only_deferred_flow_and_uses_no_clock_file_or_environment(self):
        """TASK-276 AC8: the module imports exactly aieos_bootstrap.deferred_flow and names none of the names and
        attributes of the list in this code. The list is a denylist, not a proof of purity: a name not in it is not
        seen."""
        tree = ast.parse(SRC.read_bytes().decode('utf-8'))
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom):
                imported |= {'%s.%s' % (node.module, a.name) for a in node.names}
        self.assertEqual(imported, {'aieos_bootstrap.deferred_flow'})
        names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree)
                                                                           if isinstance(n, ast.Attribute)}
        for forbidden in ('open', 'os', 'sys', 'subprocess', 'time', 'datetime', 'environ', 'getenv', 'print', 'exec',
                          'eval', '__import__', 'getattr', 'globals', 'compile', 'input', 'setattr', 'delattr',
                          'gitread', 'writer', 'flow_limit', 'now', 'write', 'utcnow', 'urandom', 'sleep'):
            self.assertNotIn(forbidden, names)


class TASK276LogEvents(unittest.TestCase):
    def test_the_events_of_the_checked_log(self):
        """TASK-276 AC6: log_events gives one event per checked line, in order, with None findings, by one read."""
        data = log_bytes(opening('DEF-1'), 'TASK-1')
        calls = []

        def read(root):
            calls.append(root)
            return data
        got, found = execution.log_events(ROOT, read)
        self.assertIsNone(found)
        self.assertEqual([e['type'] for e in got], ['record.added', 'decision.acceptance'])
        self.assertEqual(calls, [ROOT])

    def test_findings_and_no_raise(self):
        """TASK-276 AC6: a root that is not a str, a read_log that is not callable, a non-bytes answer, a log the
        checker refuses and a read_log that raises give (None, findings) and never raise."""
        cases = [(1, None), (ROOT, 5), (ROOT, lambda r: 'x'), (ROOT, lambda r: b'not json\n'),
                 (ROOT, mock.Mock(side_effect=OSError('x')))]
        for root, read in cases:
            got, found = execution.log_events(root, read)
            self.assertIsNone(got)
            self.assertTrue(found and all(isinstance(f, str) for f in found), found)


class Reader:
    def __init__(self, *values):
        self.values = list(values)
        self.calls = []

    def __call__(self, root):
        self.calls.append(root)
        value = self.values[min(len(self.calls), len(self.values)) - 1]
        if isinstance(value, BaseException):
            raise value
        return value


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)

    def flush(self):
        pass


def run_status(reader, run, read_limit, *flags):
    sink = Sink()
    with mock.patch.object(writer, 'read_log', reader), mock.patch.object(cli.gitread, 'run', run), \
            mock.patch.object(cli.flow_limit, 'read_flow_limit', read_limit):
        code = cli.main(['status', '--root', ROOT] + list(flags), sink, {}, lambda: NOW)
    return code, ''.join(sink.writes)


def head_ok():
    return mock.Mock(return_value={'exit': 0, 'out': (HEAD + '\n').encode('ascii'), 'err': b'', 'error': None})


class TASK276Command(unittest.TestCase):
    def test_the_lines_come_last_and_the_exit_code_is_unchanged(self):
        """TASK-276 AC2, AC7: with an accepted task and a rise over the limit the text ends with the exceeded line after
        the log-only line, the exit code is 0, HEAD is read once in the pinned form for the absolute root and the
        limit is read at that id."""
        reader = Reader(log_bytes(opening('DEF-1'), 'TASK-1'))
        run, limit = head_ok(), mock.Mock(return_value=LIMIT)
        code, out = run_status(reader, run, limit)
        self.assertEqual(code, 0)
        self.assertEqual(out.split('\n')[-3:], ['deferred items: counted from the event log only (the files under '
                                                'docs/Deferred are not read)',
                                                'flow: limit exceeded (rise 1 in the last batch of 1 accepted tasks, '
                                                'limit 0)', ''])
        self.assertEqual(reader.calls, [ROOT, ROOT])
        repo = str(pathlib.Path(ROOT).absolute())
        run.assert_called_once_with(repo, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
        limit.assert_called_once_with(repo, HEAD)

    def test_no_acceptance_starts_no_git(self):
        """TASK-276 AC1: with no accepted task nothing is printed about the flow and gitread.run is not called."""
        run, limit = head_ok(), mock.Mock(return_value=LIMIT)
        code, out = run_status(Reader(log_bytes(opening('DEF-1'))), run, limit)
        self.assertEqual(code, 0)
        self.assertNotIn('flow:', out)
        self.assertEqual((run.call_count, limit.call_count), (0, 0))

    def test_json_has_no_flow_and_starts_no_git(self):
        """TASK-276 AC7: under --json the output is the one line as before, the log is read once and no git runs."""
        reader = Reader(log_bytes(opening('DEF-1'), 'TASK-1'))
        run, limit = head_ok(), mock.Mock(return_value=LIMIT)
        code, out = run_status(reader, run, limit, '--json')
        self.assertEqual(code, 0)
        self.assertEqual(out.count('\n'), 1)
        self.assertNotIn('flow', out)
        self.assertEqual((reader.calls, run.call_count, limit.call_count), ([ROOT], 0, 0))

    def test_head_unreadable_prints_the_head_finding_with_the_defaults(self):
        """TASK-276 AC4: a rev-parse that gives no commit id (exit 128, a non-hex answer, no key) gives the finding
        "head: rev-parse HEAD gave no commit id" with the defaults, and the limit is not read."""
        bad = [{'exit': 128, 'out': b'', 'err': b'x', 'error': None}, {'exit': 0, 'out': b'main\n', 'err': b'',
                                                                       'error': None},
               {'exit': None, 'out': b'', 'err': b'', 'error': 'timeout'}, {'exit': 0, 'out': HEAD.encode() + b'\n\n',
                                                                            'err': b'', 'error': None}]
        for answer in bad:
            limit = mock.Mock(return_value=LIMIT)
            code, out = run_status(Reader(log_bytes('TASK-1')), mock.Mock(return_value=answer), limit)
            self.assertEqual(code, 0)
            self.assertIn('flow: finding: head: rev-parse HEAD gave no commit id (the defaults are used: batch 5, '
                          'max_rise 0)\n', out, answer)
            self.assertEqual(limit.call_count, 0)

    def test_a_second_read_that_fails_prints_nothing_about_the_flow(self):
        """TASK-276 AC6: when the second read of the log raises, the output is the text as without the flow, the exit
        code is 0 and no git starts."""
        data = log_bytes(opening('DEF-1'), 'TASK-1')
        run = head_ok()
        code, out = run_status(Reader(data, OSError('gone')), run, mock.Mock(return_value=LIMIT))
        self.assertEqual(code, 0)
        self.assertNotIn('flow:', out)
        self.assertEqual(run.call_count, 0)

    def test_an_exception_in_the_helper_is_one_line(self):
        """TASK-276 AC5: a raise inside the helper outside flow_lines gives "flow: not computed (a step raised
        <type>)" and exit 0."""
        with mock.patch.object(cli.status_flow, 'flow_lines', side_effect=KeyError('k')):
            code, out = run_status(Reader(log_bytes('TASK-1')), head_ok(), mock.Mock(return_value=LIMIT))
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith('flow: not computed (a step raised KeyError)\n'))

    def test_the_status_keys_and_the_form_are_unchanged(self):
        """TASK-276 AC7: STATUS_KEYS and cli's deferred keys are those of TASK-264."""
        self.assertEqual(execution.STATUS_KEYS, ('progress', 'drift', 'waiting_for_approval',
                                                 'requirements_lacking_assurance', 'deferred'))
        self.assertEqual(len(cli._DEFERRED_KEYS), 7)


if __name__ == '__main__':
    unittest.main()
