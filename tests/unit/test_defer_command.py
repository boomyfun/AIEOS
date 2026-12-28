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


LIST_ARGV = ['list'] + HEAD


def listing(store, extra=(), environ=None):
    """(the exit code, the output, the clock) of ``list`` over the store's log."""
    clock = Clock()
    code, text = defer_command.run(LIST_ARGV + list(extra), {} if environ is None else environ, clock, None,
                                   read_log=store.read_log)
    return code, text, clock


class TASK262List(unittest.TestCase):
    def sample(self):
        """A store with: DEF-2 an accepted limit, DEF-1 open and blocking, DEF-4 dropped, DEF-3 closed, DEF-5 open and not
        blocking, in that order of opening."""
        store = Store(proof())
        run = lambda argv: self.assertEqual(defer_command.run(argv, {}, Clock(), store.record)[0], 0, argv)
        run(LIMIT_ARGV)
        run(OPEN_ARGV)
        run(['open', 'DEF-4'] + OPEN_ARGV[2:])
        run(['open', 'DEF-3'] + OPEN_ARGV[2:])
        run(['drop', 'DEF-4'] + DROP_ARGV[2:])
        run(CLOSE_ARGV)
        run(['open', 'DEF-5', '--root', ROOT, '--title', 'five', '--why', 'w', '--resume-when', 'later',
             '--resolve-in', 'M9', '--blocks-release', 'false'])
        return store

    def test_an_empty_log_lists_nothing(self):
        """TASK-262 AC1: a log with no item gives exit 0, the three empty sections and, with --json, empty lists; the clock
        is not read."""
        for log in (b'', Store(proof()).log):
            store = Store()
            store.log = log
            code, text, clock = listing(store)
            self.assertEqual((code, text, clock.count), (0, 'open (0)\naccepted limits (0)\ndropped (0)\n', 0))
            code, text, _ = listing(store, ['--json'])
            self.assertEqual((code, json.loads(text)), (0, {'open': [], 'accepted_limits': [], 'dropped': [], 'findings': []}))

    def test_the_three_sections_in_the_order_of_the_openings_and_no_closed_item(self):
        """TASK-262 AC1: open items with resume_when, resolve_in and blocking or not, accepted limits with their task, and
        dropped items; in the order of the openings; the closed item appears in no section; nothing is written."""
        store = self.sample()
        before = store.log
        code, text, clock = listing(store)
        self.assertEqual((code, clock.count, store.log), (0, 0, before))
        self.assertEqual(text, 'open (2)\n'
                               '  DEF-1  "t"  resume_when: "r"  resolve_in: "M8"  blocking\n'
                               '  DEF-5  "five"  resume_when: "later"  resolve_in: "M9"  not blocking\n'
                               'accepted limits (1)\n'
                               '  DEF-2  "t"  task: "TASK-7"\n'
                               'dropped (1)\n'
                               '  DEF-4  "t"  blocking\n')
        self.assertNotIn('DEF-3', text)
        code, text, _ = listing(store, ['--json'])
        listed = json.loads(text)
        self.assertEqual(code, 0)
        self.assertEqual([e['id'] for e in listed['open']], ['DEF-1', 'DEF-5'])
        self.assertEqual(listed['open'][1], {'id': 'DEF-5', 'title': 'five', 'resume_when': 'later', 'resolve_in': 'M9',
                                             'blocks_release': False})
        self.assertEqual(listed['accepted_limits'], [{'id': 'DEF-2', 'title': 't', 'task': 'TASK-7'}])
        self.assertEqual(listed['dropped'], [{'id': 'DEF-4', 'title': 't', 'blocks_release': True}])
        self.assertEqual(text.count('\n'), 1)

    def test_the_detail_adds_why_and_paths_to_each_open_item_and_nothing_else(self):
        """TASK-370 AC6: with --detail, wherever it stands, each open item also gives the why and the paths of its opening,
        in both forms; taking them away gives the output without the flag; nothing is written, no clock is read."""
        store = self.sample()
        self.assertEqual(defer_command.run(['open', 'DEF-6'] + OPEN_ARGV[2:6] + ['--why', 'a\nb' + chr(0x2028),
                                            '--resume-when', 'r', '--resolve-in', 'M8', '--blocks-release', 'true',
                                            '--path', 'src/a ' + chr(0x85), '--path', 'b/**'], {}, Clock(),
                                           store.record)[0], 0)
        before = store.log
        plain, full = listing(store)[1], listing(store, ['--detail'])
        self.assertEqual((full[0], full[2].count, store.log), (0, 0, before))
        added = {'DEF-1': '  why: "w"  paths: ["a.py", "b.py"]', 'DEF-5': '  why: "w"  paths: []',
                 'DEF-6': '  why: "a\\nb\\u2028"  paths: ["src/a \\u0085", "b/**"]'}
        want = [line + added.get(line[2:7], '') if n < 4 else line for n, line in enumerate(plain.splitlines())]
        self.assertEqual(full[1].splitlines(), want)
        plain, full = (json.loads(listing(store, extra)[1]) for extra in (['--json'], ['--detail', '--json']))
        self.assertEqual([(e.pop('why'), e.pop('paths')) for e in full['open']],
                         [('w', ['a.py', 'b.py']), ('w', []), ('a\nb' + chr(0x2028), ['src/a ' + chr(0x85), 'b/**'])])
        self.assertEqual(full, plain)
        self.assertEqual(defer_command.run(['list', '--detail', '--root', ROOT], {}, Clock(), None,
                                           read_log=store.read_log)[0], 0)

    def test_the_detail_keeps_the_exit_codes_and_is_given_inside_a_runtime(self):
        """TASK-370 AC6: a log that is not bytes or has a finding gives exit 1; a runtime variable refuses nothing."""
        store = self.sample()
        for name in defer_command.RUNTIME_VARS:
            self.assertEqual(listing(store, ['--detail'], environ={name: ''})[0], 0, name)
        for log in ('not bytes', b'this is not a log line\n'):
            store.read_log = lambda root, log=log: log
            self.assertEqual(listing(store, ['--detail'])[0], 1, log)

    def test_a_wrong_form_gives_exit_2_and_nothing_is_read(self):
        """TASK-262 AC2: every wrong form of list gives exactly (2, USAGE), the log and the clock not read."""
        bad = [['list'], ['list', 'DEF-1', '--root', ROOT], LIST_ARGV + ['--root', ROOT], LIST_ARGV + ['--json', '--json'],
               ['list', '--root'], ['list', '--root', ''], ['list', '--root', '--json'], LIST_ARGV + ['--bogus'],
               LIST_ARGV + ['x'], ['list', '--json'], ['list', 7], ['list', '--root', ROOT, 5],
               LIST_ARGV + ['--detail', '--detail'], LIST_ARGV + ['--detail', 'x'], ['list', '--detail'],
               ['list', '--root', '--detail'], DROP_ARGV + ['--detail']]
        for argv in bad:
            calls, clock = [], Clock()

            def read_log(root):
                calls.append(root)
                return b''
            self.assertEqual(defer_command.run(argv, {}, clock, None, read_log=read_log), (2, defer_command.USAGE), argv)
            self.assertEqual((calls, clock.count), ([], 0), argv)

    def test_inside_a_runtime_the_list_is_given(self):
        """TASK-262 AC2: list writes nothing, so a runtime variable, even an empty one, does not refuse it."""
        store = self.sample()
        for name in defer_command.RUNTIME_VARS:
            self.assertEqual(listing(store, environ={name: ''})[0], 0, name)

    def test_a_log_that_cannot_be_read_or_checked_gives_exit_1(self):
        """TASK-262 AC2: a read that is not bytes, a log with a record-checker finding and a read that raises each give
        exit 1 and findings, as text and as JSON."""
        store = Store()
        store.read_log = lambda root: 'not bytes'
        code, text, _ = listing(store)
        self.assertEqual((code, text), (1, 'finding: log: read_log gave str, not bytes\n'))
        store.read_log = lambda root: b'this is not a log line\n'
        code, text, _ = listing(store, ['--json'])
        self.assertEqual(code, 1)
        found = json.loads(text)['findings']
        self.assertTrue(found and found[0].startswith('log: line 1: '), found)

        def broken(root):
            raise OSError('x')
        store.read_log = broken
        code, text, _ = listing(store)
        self.assertEqual((code, text), (1, 'finding: defer: a step raised OSError\n'))

    def test_a_title_with_a_newline_is_one_line(self):
        """TASK-262 AC3: a caller's text is written as a JSON string, so one item is one line."""
        store = Store()
        argv = ['open', 'DEF-1', '--root', ROOT, '--title', 'a\nopen (9)\n  DEF-9  x', '--why', 'w', '--resume-when',
                'r\nr', '--resolve-in', 'M8', '--blocks-release', 'true']
        self.assertEqual(defer_command.run(argv, {}, Clock(), store.record)[0], 0)
        code, text, _ = listing(store)
        self.assertEqual(code, 0)
        self.assertEqual(text.count('\n'), 4, text)
        self.assertTrue(text.splitlines()[1].startswith('  DEF-1  "a\\nopen (9)\\n  DEF-9  x"'), text)

    def test_the_line_separators_of_unicode_are_escaped(self):
        """TASK-265 AC1: U+0085, U+2028 and U+2029 in a caller's text are written as JSON escapes in the text form, so one
        item is one line for str.splitlines() too; the printed string reads back as the caller's text; --json is
        unchanged."""
        title, resume = 'a\x85b' + chr(0x2028) + 'c' + chr(0x2029) + 'd', 'r' + chr(0x2028) + 'r'
        store = Store()
        argv = ['open', 'DEF-1', '--root', ROOT, '--title', title, '--why', 'w', '--resume-when', resume,
                '--resolve-in', 'M8', '--blocks-release', 'true']
        self.assertEqual(defer_command.run(argv, {}, Clock(), store.record)[0], 0)
        code, text, _ = listing(store)
        self.assertEqual(code, 0)
        self.assertEqual(text.count('\n'), 4, text)
        self.assertEqual(len(text.splitlines()), 4, text)
        line = text.splitlines()[1]
        self.assertTrue(line.startswith('  DEF-1  "a\\u0085b\\u2028c\\u2029d"'), line)
        decoder = json.JSONDecoder()
        read_title, end = decoder.raw_decode(line, 9)
        self.assertEqual(read_title, title)
        self.assertTrue(line[end:].startswith('  resume_when: "r\\u2028r"'), line)
        self.assertEqual(decoder.raw_decode(line, end + len('  resume_when: '))[0], resume)
        code, text, _ = listing(store, ['--json'])
        listed = json.loads(text)['open'][0]
        self.assertEqual((code, listed['title'], listed['resume_when']), (0, title, resume))

    def test_the_order_is_that_of_the_openings(self):
        """TASK-262 AC1: items are listed in the log's order of their openings, not in the order of their ids."""
        store = Store()
        for item in ('DEF-9', 'DEF-1'):
            self.assertEqual(defer_command.run(['open', item] + OPEN_ARGV[2:], {}, Clock(), store.record)[0], 0, item)
        code, text, _ = listing(store)
        lines = [line for line in text.splitlines() if line.startswith('  DEF-')]
        self.assertEqual((code, [line[:7] for line in lines]), (0, ['  DEF-9', '  DEF-1']))
        code, text, _ = listing(store, ['--json'])
        self.assertEqual((code, [e['id'] for e in json.loads(text)['open']]), (0, ['DEF-9', 'DEF-1']))

    def test_the_findings_of_the_reader_are_printed_and_keep_exit_0(self):
        """TASK-262 AC3: a record of the reader's findings (a drop with no opening) is printed as a finding line and in the
        JSON key findings; the exit code stays 0."""
        store = Store({'record_id': 'deferred-DEF-9-ended', 'fact_kind': 'claim', 'source_class': 'agent_declared',
                       'recorder': 'made up', 'subject': 'DEF-9', 'deferred_item': {'action': 'dropped', 'why': 'w'}})
        code, text, _ = listing(store)
        self.assertEqual(code, 0)
        self.assertEqual(text.splitlines()[:3], ['open (0)', 'accepted limits (0)', 'dropped (0)'])
        self.assertEqual(len(text.splitlines()), 4)
        self.assertTrue(text.splitlines()[3].startswith('finding: '), text)
        code, text, _ = listing(store, ['--json'])
        self.assertEqual((code, len(json.loads(text)['findings'])), (0, 1))


if __name__ == '__main__':
    unittest.main()
