"""Unit tests of aieos_bootstrap.defer_command (task TASK-255; DEF-0158): the four writing sub-commands over a stand-in
recorder, and over the real recorder with a log held in memory whose appends are decided by eventlog.append. No test
writes a file, reads one, starts a process or reads a clock. Each test names its criteria."""

import datetime
import json
import unittest

from aieos_bootstrap import defer_command
from aieos_bootstrap import deferred_item_record
from aieos_bootstrap import deferred_items
from aieos_bootstrap import eventlog
from aieos_bootstrap import writer

NOW = datetime.datetime(2026, 12, 8, 9, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/defer-command-root-255'
COMMIT = 'c' * 40
HEAD = ['--root', ROOT]
OPEN_ARGV = ['open', 'DEF-1'] + HEAD + ['--title', 't', '--why', 'w', '--resume-when', 'r', '--resolve-in', 'M8',
                                          '--blocks-release', 'true', '--path', 'a.py', '--path', 'b.py']
LIMIT_ARGV = ['limit', 'DEF-2'] + HEAD + ['--title', 't', '--why', 'w', '--task', 'TASK-7']
DROP_ARGV = ['drop', 'DEF-1'] + HEAD + ['--why', 'w']
CLOSE_ARGV = ['close', 'DEF-3'] + HEAD + ['--commit', COMMIT, '--evidence', 'proof']
OPEN_VALUE = {'action': 'opened', 'title': 't', 'why': 'w', 'resume_when': 'r', 'resolve_in': 'M8',
              'blocks_release': True, 'paths': ['a.py', 'b.py']}
LIMIT_VALUE = {'action': 'accepted_limit', 'title': 't', 'why': 'w', 'task': 'TASK-7', 'paths': []}
DROP_VALUE = {'action': 'dropped', 'why': 'w'}
CLOSE_VALUE = {'action': 'closed', 'evidence': 'proof'}


def answer(result='done', reason=None, findings=(), record_id='deferred-DEF-1-opened', event_id='e' * 64):
    return {'result': result, 'reason': reason, 'findings': list(findings), 'record_id': record_id,
            'event_id': event_id}


class Stub:
    """A stand-in for deferred_item_record.record that keeps its calls and gives one answer."""

    def __init__(self, given=None):
        self.given = answer() if given is None else given
        self.calls = []

    def __call__(self, root, item, value, now, commit=None):
        self.calls.append((root, item, value, now, commit))
        return self.given


class Clock:
    def __init__(self):
        self.count = 0

    def __call__(self):
        self.count += 1
        return NOW


def proof(record_id='proof'):
    return {'record_id': record_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_external_ci',
            'recorder': 'ci, made up', 'subject': 'TASK-1', 'outcome': 'pass', 'commit': COMMIT}


class Store:
    """The log in memory; ``record`` is deferred_item_record.record over it, its appends decided by eventlog.append."""

    def __init__(self, *payloads):
        self.log = b''
        for number, payload in enumerate(payloads, 1):
            task = payload['subject'] if payload['subject'].startswith('TASK-') else None
            r = eventlog.append(self.log, 'record.added', payload, 'e%d' % number, NOW, task_id=task,
                                recorder='made up')
            assert r.result == 'appended', (r.reason, r.findings)
            self.log += r.line

    def read_log(self, root):
        return self.log

    def append(self, root, event_type, payload, event_id, appended_at, recorder, **keywords):
        r = eventlog.append(self.log, event_type, payload, event_id, appended_at, recorder=recorder)
        if r.result == 'appended':
            self.log += r.line
        return writer.WriteResult(r)

    def record(self, root, item, value, now, commit=None):
        return deferred_item_record.record(root, item, value, now, commit=commit, read_log=self.read_log,
                                           append=self.append)

    def states(self):
        events = [json.loads(line) for line in self.log.splitlines()]
        return {k: v['state'] for k, v in deferred_items.read_items(events)['items'].items()}


class TASK255AC1Commands(unittest.TestCase):
    def test_each_sub_command_calls_the_recorder_once(self):
        """TASK-255 AC1: open, limit, drop and close each read the clock once and call the recorder once with the value
        of their key, and give exit 0 and the record id."""
        cases = ((OPEN_ARGV, 'DEF-1', OPEN_VALUE, None), (LIMIT_ARGV, 'DEF-2', LIMIT_VALUE, None),
                 (DROP_ARGV, 'DEF-1', DROP_VALUE, None), (CLOSE_ARGV, 'DEF-3', CLOSE_VALUE, COMMIT))
        for argv, item, value, commit in cases:
            stub, clock = Stub(), Clock()
            code, text = defer_command.run(argv, {}, clock, stub)
            self.assertEqual((code, clock.count, stub.calls), (0, 1, [(ROOT, item, value, NOW, commit)]), argv)
            self.assertEqual(text, 'recorded %s of %s: record deferred-DEF-1-opened\n' % (argv[0], item))

    def test_blocks_release_false_and_the_json_line(self):
        """TASK-255 AC1: --blocks-release false gives the value False; --json gives one JSON line."""
        argv = list(OPEN_ARGV)
        argv[argv.index('true')] = 'false'
        stub = Stub()
        code, text = defer_command.run(argv + ['--json'], {}, Clock(), stub)
        self.assertEqual(code, 0)
        self.assertFalse(stub.calls[0][2]['blocks_release'])
        self.assertEqual(json.loads(text), {'result': 'done', 'record_id': 'deferred-DEF-1-opened',
                                            'event_id': 'e' * 64})
        self.assertEqual(text.count('\n'), 1)

    def test_a_refusal_gives_exit_1_and_its_reason(self):
        """TASK-255 AC1: a refused answer gives exit 1, the reason and the findings, as text and as JSON."""
        stub = Stub(answer('refused', 'state', ['state: no'], None, None))
        code, text = defer_command.run(DROP_ARGV, {}, Clock(), stub)
        self.assertEqual((code, text), (1, 'finding: defer drop: refused state\nfinding: state: no\n'))
        code, text = defer_command.run(DROP_ARGV + ['--json'], {}, Clock(), stub)
        self.assertEqual((code, json.loads(text)), (1, {'findings': ['defer drop: refused state', 'state: no']}))


class TASK255AC2Refusals(unittest.TestCase):
    def test_a_wrong_form_gives_exit_2_and_no_call(self):
        """TASK-255 AC2: a command line of a wrong form gives exit 2 and the usage text, the clock and the recorder
        not called."""
        bad = [None, 'open', [], ['open'], ['open', 'DEF-1'], ['nope', 'DEF-1'] + HEAD, ['open', 'X-1'] + OPEN_ARGV[2:],
               ['open', 'DEF-'] + OPEN_ARGV[2:], OPEN_ARGV + ['--why', 'again'], OPEN_ARGV + ['--root', ROOT],
               OPEN_ARGV + ['--bogus', 'x'], OPEN_ARGV + ['--json', '--json'], OPEN_ARGV[:6] + OPEN_ARGV[8:],
               DROP_ARGV + ['--path', 'a'], DROP_ARGV[:-1], DROP_ARGV[:-1] + ['--root'], DROP_ARGV[:-1] + [''],
               DROP_ARGV[:-1] + ['--json'], LIMIT_ARGV[:-1] + ['TASK-x'], CLOSE_ARGV + ['--task', 'TASK-1'],
               OPEN_ARGV[:-6] + ['--blocks-release', 'yes'], [1, 2, 3], OPEN_ARGV + [5]]
        for argv in bad:
            stub, clock = Stub(), Clock()
            code, text = defer_command.run(argv, {}, clock, stub)
            self.assertEqual((code, text, clock.count, stub.calls), (2, defer_command.USAGE, 0, []), argv)

    def test_inside_a_runtime_gives_exit_1_and_no_call(self):
        """TASK-255 AC2: with any runtime variable in the environment, even an empty one, exit 1 and the one finding;
        the clock and the recorder are not called; a wrong form still gives exit 2 first."""
        for name in defer_command.RUNTIME_VARS:
            stub, clock = Stub(), Clock()
            code, text = defer_command.run(OPEN_ARGV, {name: ''}, clock, stub)
            self.assertEqual((code, text, clock.count, stub.calls),
                             (1, 'finding: %s\n' % defer_command.RUNTIME_REFUSAL, 0, []), name)
            self.assertEqual(defer_command.run(['open'], {name: 'x'}, Clock(), stub)[0], 2)

    def test_an_answer_out_of_form_and_a_step_that_raises(self):
        """TASK-255 AC2: an answer that is not of the recorder's form, a recorder that raises and a clock that raises
        each give exit 1 and one finding."""
        for given in ('x', [], {'result': 'done'}, dict(answer(), result='maybe'), dict(answer(), findings='x'),
                      dict(answer(), record_id=5)):
            code, text = defer_command.run(DROP_ARGV, {}, Clock(), Stub(given))
            self.assertEqual((code, text), (1, 'finding: %s\n' % defer_command.OUT_OF_FORM), given)

        def broken(root, item, value, now, commit=None):
            raise ValueError('x')
        self.assertEqual(defer_command.run(DROP_ARGV, {}, Clock(), broken),
                         (1, 'finding: defer: a step raised ValueError\n'))

        def bad_clock():
            raise KeyError('x')
        self.assertEqual(defer_command.run(DROP_ARGV, {}, bad_clock, Stub()),
                         (1, 'finding: defer: a step raised KeyError\n'))


class TASK255AC3RealRecorder(unittest.TestCase):
    def test_the_four_commands_over_the_real_recorder(self):
        """TASK-255 AC3: over the real recorder an opening, an accepted limit, a drop and a closing with evidence that
        holds leave the items in those states, and a second opening of the same item is refused as "repeated"."""
        store = Store(proof())
        self.assertEqual(defer_command.run(OPEN_ARGV, {}, Clock(), store.record)[0], 0)
        self.assertEqual(defer_command.run(LIMIT_ARGV, {}, Clock(), store.record)[0], 0)
        self.assertEqual(defer_command.run(['open', 'DEF-3'] + OPEN_ARGV[2:], {}, Clock(), store.record)[0], 0)
        self.assertEqual(store.states(), {'DEF-1': 'open', 'DEF-2': 'accepted_limit', 'DEF-3': 'open'})
        code, text = defer_command.run(OPEN_ARGV, {}, Clock(), store.record)
        self.assertEqual(code, 1)
        self.assertIn('defer open: refused repeated', text)
        self.assertEqual(defer_command.run(DROP_ARGV, {}, Clock(), store.record)[0], 0)
        self.assertEqual(defer_command.run(CLOSE_ARGV, {}, Clock(), store.record)[0], 0)
        self.assertEqual(store.states(), {'DEF-1': 'dropped', 'DEF-2': 'accepted_limit', 'DEF-3': 'closed'})

    def test_a_closing_whose_evidence_does_not_hold_is_refused(self):
        """TASK-255 AC3: a closing naming a record that is not in the log gives exit 1 and the reason "state"."""
        store = Store()
        self.assertEqual(defer_command.run(['open', 'DEF-3'] + OPEN_ARGV[2:], {}, Clock(), store.record)[0], 0)
        code, text = defer_command.run(CLOSE_ARGV, {}, Clock(), store.record)
        self.assertEqual(code, 1)
        self.assertIn('defer close: refused state', text)
        self.assertEqual(store.states(), {'DEF-3': 'open'})


if __name__ == '__main__':
    unittest.main()
