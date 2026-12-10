"""Unit tests of the warning line of `aieos approve` (task TASK-277; DEF-0158 task (iv); specification 7 section 3 :58):
the command approve of cli.py with launcher.approval_act, execution.log_events, gitread.run and
flow_limit.read_flow_limit replaced by stand-ins. No test starts a process, writes a file or reads a clock; the root is
a relative literal that names no folder. Each test names its criteria in its own docstring."""

import ast
import datetime
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli, deferred_flow, execution, flow_limit, gitread, launcher

HERE = pathlib.Path(__file__).resolve()
SRC = HERE.parents[2] / 'src' / 'aieos_bootstrap'
ROOT = 'approve-flow-root-277'
NOW = datetime.datetime(2026, 12, 10, 12, 0, 0, tzinfo=datetime.timezone.utc)
HEAD = 'b2' * 20
LIMIT = {'result': 'set', 'batch': 1, 'max_rise': 0, 'findings': []}
EXCEEDED = 'flow: limit exceeded (rise 1 in the last batch of 1 accepted tasks, limit 0)'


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


def answer(what='approve'):
    n = 2 if what == 'approve' else 1
    return {'result': 'done', 'reason': None, 'findings': [], 'record_id': 'approval/x',
            'event_ids': ['e%d' % i for i in range(1, n + 1)], 'appends': ['appended'] * n}


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)


def argv_of(what='approve', *extra):
    base = [what, 'TASK-1', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1']
    return base + (['--note', 'n'] if what == 'edit' else []) + list(extra)


def head_ok():
    return mock.Mock(return_value={'exit': 0, 'out': (HEAD + '\n').encode('ascii'), 'err': b'', 'error': None})


def run(argv, evs, limit=LIMIT, act=None, environ=None, order=None, log=None):
    """(exit code, output, the approval_act stand-in, the log_events stand-in, the gitread.run stand-in)."""
    sink = Sink()
    act_stand = mock.Mock(return_value=answer(argv[0]) if act is None else act)
    if order is not None:
        act_stand.side_effect = lambda *a: (order.append('act'), answer(argv[0]) if act is None else act)[1]
    log_stand = mock.Mock(return_value=(evs, None)) if log is None else log
    if order is not None and log is None:
        log_stand.side_effect = lambda *a, **k: (order.append('log'), (evs, None))[1]
    git = head_ok()
    with mock.patch.object(launcher, 'approval_act', act_stand), \
            mock.patch.object(execution, 'log_events', log_stand), \
            mock.patch.object(gitread, 'run', git), \
            mock.patch.object(flow_limit, 'read_flow_limit', mock.Mock(return_value=limit)):
        rc = cli.main(argv, sink, {} if environ is None else environ, lambda: NOW)
    return rc, ''.join(sink.writes), act_stand, log_stand, git


class TASK277Line(unittest.TestCase):
    def test_the_text_form_ends_with_the_exceeded_finding(self):
        """TASK-277 AC1: approve's "done" over a log whose last complete batch is over the limit prints the exceeded
        line as the last finding, "finding: flow: limit exceeded (...)", and the exit code is 0."""
        rc, out, _, _, git = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'))
        self.assertEqual((rc, out), (0, 'record: approval/x\nevent: e1 appended\nevent: e2 appended\nfinding: '
                                        + EXCEEDED + '\n'))
        self.assertEqual(git.call_count, 1)

    def test_the_line_comes_after_the_answers_own_findings(self):
        """TASK-277 AC1: the line is added after the findings that approval_act's answer holds."""
        rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'),
                               act=dict(answer(), findings=['f1']))
        self.assertEqual((rc, out.split('\n')[-3:]), (0, ['finding: f1', 'finding: ' + EXCEEDED, '']))

    def test_the_json_line_keeps_its_keys(self):
        """TASK-277 AC2: under --json the same string is the last entry of findings and the four keys are those of
        before."""
        rc, out, _, _, _ = run(argv_of('approve', '--json'), events(opening('DEF-1'), 'TASK-1'))
        self.assertEqual(rc, 0)
        self.assertEqual(out.count('\n'), 1)
        shown = json.loads(out)
        self.assertEqual(set(shown), {'record_id', 'event_ids', 'appends', 'findings'})
        self.assertEqual(shown['findings'], [EXCEEDED])

    def test_no_acceptance_prints_nothing_and_starts_no_git(self):
        """TASK-277 AC3: with no accepted task in the log nothing is added, gitread.run is not called and the output
        is the one of before."""
        rc, out, _, _, git = run(argv_of('approve'), events(opening('DEF-1')))
        before = 'record: approval/x\nevent: e1 appended\nevent: e2 appended\n'
        self.assertEqual((rc, out, git.call_count), (0, before, 0))

    def test_edit_and_reject_print_no_line(self):
        """TASK-277 AC4: edit and reject do not read the log a second time and print no flow line, over the same
        log."""
        for what in ('edit', 'reject'):
            rc, out, _, log, git = run(argv_of(what), events(opening('DEF-1'), 'TASK-1'))
            self.assertEqual(rc, 0, what)
            self.assertNotIn('flow:', out, what)
            self.assertEqual((log.call_count, git.call_count), (0, 0), what)

    def test_the_other_answers_never_reach_the_helper(self):
        """TASK-277 AC5: a refused answer, an answer out of form, the runtime refusal and a raise of approval_act do not
        call the helper."""
        refused = {'result': 'refused', 'reason': 'append', 'findings': ['append: x'], 'record_id': 'approval/x',
                   'event_ids': ['e1'], 'appends': ['appended']}
        cases = [dict(act=refused), dict(act={'result': 'done'}), dict(environ={'AIEOS_SESSION_ID': 'x'})]
        for case in cases:
            with mock.patch.object(cli, '_approve_flow') as helper:
                rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'), **case)
            self.assertEqual(rc, 1, case)
            self.assertEqual(helper.call_count, 0, case)
            self.assertNotIn('flow:', out, case)
        with mock.patch.object(cli, '_approve_flow') as helper, mock.patch.object(
                launcher, 'approval_act', mock.Mock(side_effect=RuntimeError('x'))):
            rc = cli.main(argv_of('approve'), Sink(), {}, lambda: NOW)
        self.assertEqual((rc, helper.call_count), (1, 0))

    def test_only_the_exceeded_line_is_added(self):
        """TASK-277 AC6: a so-far line, a finding of the limit's reader and a "not computed" case add nothing."""
        so_far = dict(LIMIT, batch=5)
        rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'), limit=so_far)
        self.assertEqual((rc, 'flow:' in out), (0, False))
        refused = {'result': 'refused', 'batch': 5, 'max_rise': 0, 'findings': ['head: x']}
        rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'), limit=refused)
        self.assertEqual((rc, 'flow:' in out), (0, False))
        rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'), limit=[])
        self.assertEqual((rc, 'flow:' in out), (0, False))

    def test_a_failure_adds_nothing(self):
        """TASK-277 AC7: a second read that gives findings or raises, and a raise inside the flow lines, add nothing and
        the exit code is 0."""
        before = 'record: approval/x\nevent: e1 appended\nevent: e2 appended\n'
        rc, out, _, _, _ = run(argv_of('approve'), None, log=mock.Mock(return_value=(None, ['log: x'])))
        self.assertEqual((rc, out), (0, before))
        rc, out, _, _, _ = run(argv_of('approve'), None, log=mock.Mock(side_effect=OSError('x')))
        self.assertEqual((rc, out), (0, before))
        with mock.patch.object(cli.status_flow, 'flow_lines', side_effect=KeyError('k')):
            rc, out, _, _, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'))
        self.assertEqual((rc, out), (0, before))

    def test_the_helper_runs_after_approval_act(self):
        """TASK-277 AC8: the log is read the second time after approval_act, so approve writes what it wrote before."""
        order = []
        rc, _, act, log, _ = run(argv_of('approve'), events(opening('DEF-1'), 'TASK-1'), order=order)
        self.assertEqual((rc, order), (0, ['act', 'log']))
        self.assertEqual(act.call_count, 1)
        self.assertEqual(log.call_count, 1)


class TASK277Docs(unittest.TestCase):
    def test_the_two_clauses_and_the_cli_paragraph(self):
        """TASK-277 AC9: the docstrings of deferred_flow.py, flow_limit.py and cli.py say that approve calls them and
        prints only the exceeded line."""
        for name in ('deferred_flow.py', 'flow_limit.py', 'cli.py'):
            text = ' '.join(ast.get_docstring(ast.parse((SRC / name).read_bytes().decode('utf-8'))).split())
            self.assertIn('TASK-277', text, name)
            self.assertIn('aieos approve', text.replace('`', ''), name)
        self.assertNotIn('is a later task', ' '.join(deferred_flow.__doc__.split()))


if __name__ == '__main__':
    unittest.main()
