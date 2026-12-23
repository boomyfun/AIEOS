"""Unit tests of aieos_bootstrap.cli's done command (task TASK-312; DEF-0119; specification 7 revision 33 section 3).
The tests replace done.done, or gitread.run (class Landed, TASK-334), by a stand-in through mock.patch.object; standard
output and the clock are stand-ins, and they write no file, read none and start no process. The command through the
real writer is tested in tests/integration/test_writer_files.py (class DoneRealWriterFiles, TASK-312 AC2). Each test
names its criteria."""

import datetime
import io
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import cli, done, gitread

NOW = datetime.datetime(2026, 12, 18, 8, 0, 0, tzinfo=datetime.timezone.utc)
ROOT = 'C:/cli-done-root-311'
TASK = 'TASK-501'
ARGV = ['done', TASK, '--root', ROOT]
DONE = {'result': 'done', 'reason': None, 'findings': [], 'appended': None}


class Stand:
    def __init__(self, answer=DONE):
        self.calls = []
        self.answer = answer

    def __call__(self, *args, **keywords):
        self.calls.append((args, keywords))
        if isinstance(self.answer, BaseException):
            raise self.answer
        return self.answer


class Clock:
    def __init__(self):
        self.calls = 0

    def __call__(self):
        self.calls += 1
        return NOW


def run(argv=ARGV, answer=DONE, environ=None):
    stand, clock, out = Stand(answer), Clock(), io.StringIO()
    with mock.patch.object(done, 'done', stand):
        code = cli.main(list(argv), out, {} if environ is None else environ, clock)
    return code, out.getvalue(), stand, clock


class Command(unittest.TestCase):
    def test_done_and_duplicate(self):
        """TASK-312 AC2 (m6): one call with the root, the task, no event id, the recorder and the clock's time; the text
        and the JSON forms of done and of duplicate, exit 0."""
        self.assertEqual(cli.DONE_RECORDER, 'aieos cli done')
        code, out, stand, clock = run()
        self.assertEqual((code, out), (0, 'done TASK-501: done\n'))
        self.assertEqual(([(a, sorted(k)) for a, k in stand.calls], clock.calls),
                         ([((ROOT, TASK, None, 'aieos cli done', NOW), ['landed'])], 1))
        code, out, _, _ = run(ARGV + ['--json'])
        self.assertEqual((code, json.loads(out)), (0, {'result': 'done', 'task': TASK}))
        code, out, stand, _ = run(answer=dict(DONE, result='duplicate'))
        self.assertEqual((code, out, len(stand.calls)), (0, 'done TASK-501: duplicate\n', 1))
        code, out, _, _ = run(ARGV + ['--json'], dict(DONE, result='duplicate'))
        self.assertEqual((code, json.loads(out)), (0, {'result': 'duplicate', 'task': TASK}))

    def test_a_refusal_is_exit_1(self):
        """TASK-312 AC2 (m4): every refused answer gives exit 1 with its reason and its findings, in both forms."""
        refused = dict(DONE, result='refused', reason='state', findings=['state: made up'])
        code, out, _, _ = run(answer=refused)
        self.assertEqual((code, out), (1, 'finding: done: refused state\nfinding: state: made up\n'))
        code, out, _, _ = run(ARGV + ['--json'], refused)
        self.assertEqual((code, json.loads(out)), (1, {'findings': ['done: refused state', 'state: made up']}))
        for reason in ('argument', 'log', 'record', 'store', 'nostore', 'changed', 'fence', 'conflict', 'landed'):
            code, out, _, _ = run(answer=dict(refused, reason=reason, findings=['%s: made up' % reason]))
            self.assertEqual((code, out), (1, 'finding: done: refused %s\nfinding: %s: made up\n' % (reason, reason)),
                             reason)

    def test_out_of_form_and_a_raise(self):
        """TASK-312 AC2: an answer out of form and a raise of the callee give exit 1 and one finding."""
        for bad in ({}, dict(DONE, result='x'), dict(DONE, more=1), dict(DONE, findings='s'), dict(DONE, reason=5),
                    dict(DONE, findings=[1]), None, 'text'):
            code, out, _, _ = run(answer=bad)
            self.assertEqual((code, out), (1, 'finding: %s\n' % cli.DONE_OUT_OF_FORM), bad)
        code, out, _, _ = run(answer=ValueError())
        self.assertEqual((code, out), (1, 'finding: done: a step raised ValueError\n'))

    def test_inside_a_runtime(self):
        """TASK-312 AC2 (m1): any runtime variable refuses before the clock and the callee."""
        for name in cli.RUNTIME_VARS:
            code, out, stand, clock = run(environ={name: ''})
            self.assertEqual((code, out, stand.calls, clock.calls),
                             (1, 'finding: %s\n' % cli.DONE_RUNTIME_REFUSAL, [], 0), name)

    def test_usage_errors(self):
        """TASK-312 AC2 (m5): a missing task or root, a repeated flag, any other flag (--fencing-token, --by and
        --class among them), an extra word and a task out of form give exit 2 and USAGE, with neither the callee nor
        the clock called."""
        for argv in (['done'], ['done', TASK], ['done', 'task-501', '--root', ROOT], ARGV + ['--root', ROOT],
                     ARGV + ['--json', '--json'], ARGV + ['--by', 'D-9'], ARGV + ['--class', 'human_authority'],
                     ARGV + ['--fencing-token', 't'], ARGV + ['extra'], ARGV + ['--note', 'n']):
            code, out, stand, clock = run(argv)
            self.assertEqual((code, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), argv)

    def test_usage_names_the_command(self):
        """TASK-312 AC2: the usage line, the help line and the place of done in the commands."""
        self.assertIn('done <task> --root <path> [--json]', cli.USAGE)
        self.assertIn('  done <task>    record that an accepted task is done', cli.USAGE)
        self.assertEqual(cli.COMMANDS.index('done'), cli.COMMANDS.index('accept') + 1)


def oid(n):
    return '%040x' % n


def commit_bytes(parents):
    head = 'tree %s\n' % ('f' * 40) + ''.join('parent %s\n' % p for p in parents)
    return (head + 'author A B 1 +0000\ncommitter A B 1 +0000\n\nm\n').encode('ascii')


class Git:
    """A stand-in for gitread.run over commits held in a mapping of id to parents; it records its arguments."""

    def __init__(self, parents, tip):
        self.parents, self.tip, self.calls, self.repos = parents, tip, [], []

    def __call__(self, repo, args, timeout=30):
        self.calls.append(list(args))
        self.repos.append(repo)
        if args[0] == 'rev-parse':
            return {'exit': 0, 'out': (self.tip + '\n').encode('ascii'), 'err': b'', 'error': None}
        if args[-1] not in self.parents:
            return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}
        return {'exit': 0, 'out': commit_bytes(self.parents[args[-1]]), 'err': b'', 'error': None}


def line(length):
    """A first-parent line of length commits, oid(1) the tip."""
    return {oid(i): [oid(i + 1)] if i < length else [] for i in range(1, length + 1)}


class Landed(unittest.TestCase):
    """TASK-334 AC3, AC4: cli._landed over a stand-in of gitread.run."""

    def ask(self, git, commit):
        with mock.patch.object(gitread, 'run', git):
            return cli._landed(ROOT, commit)

    def test_on_the_line(self):
        """The tip and a commit below it give True; only refs/heads/main and the first parents are read."""
        git = Git(line(3), oid(1))
        self.assertIs(self.ask(git, oid(1)), True)
        self.assertEqual(git.calls, [['rev-parse', '--verify', '--end-of-options', 'refs/heads/main']])
        git = Git(line(3), oid(1))
        self.assertIs(self.ask(git, oid(3)), True)
        self.assertEqual(git.calls[1:], [['cat-file', '-p', oid(1)], ['cat-file', '-p', oid(2)]])

    def test_not_on_the_line(self):
        """A commit that the first-parent line does not hold, and one that stands only behind a merge, are refused."""
        behind = dict(line(2), **{oid(1): [oid(2), oid(9)], oid(9): [oid(2)]})
        for parents, commit in ((line(2), oid(9)), (behind, oid(9))):
            got = self.ask(Git(parents, oid(1)), commit)
            self.assertEqual(got, 'landed: the accepted commit was not found on the first-parent line of '
                                  'refs/heads/main (at most 1000 commits compared)')

    def test_the_bound(self):
        """The 1000th commit of the line passes and the 1001st is refused."""
        self.assertEqual(cli.DONE_WALK_MAX, 1000)
        self.assertIs(self.ask(Git(line(1001), oid(1)), oid(1000)), True)
        self.assertIsInstance(self.ask(Git(line(1001), oid(1)), oid(1001)), str)

    def test_git_errors(self):
        """A Git error or an answer out of form gives a finding text, never True."""
        bad = {'exit': None, 'out': b'', 'err': b'', 'error': 'timeout'}
        failed = {'exit': 128, 'out': oid(1).encode('ascii'), 'err': b'fatal', 'error': None}
        nonsense = {'exit': 0, 'out': b'nonsense\n', 'err': b'', 'error': None}
        for answer in (bad, failed, nonsense):
            with mock.patch.object(gitread, 'run', lambda *a, **k: answer):
                self.assertEqual(cli._landed(ROOT, oid(1)), 'landed: git gave no commit for refs/heads/main')
        got = self.ask(Git({}, oid(1)), oid(2))
        self.assertEqual(got, 'landed: git could not read a commit of refs/heads/main')
        first = {'exit': 0, 'out': (oid(1) + '\n').encode('ascii'), 'err': b'', 'error': None}
        answers = [first, {'exit': 0, 'out': b'not a commit', 'err': b'', 'error': None}]
        with mock.patch.object(gitread, 'run', lambda *a, **k: answers.pop(0)):
            self.assertEqual(cli._landed(ROOT, oid(2)), 'landed: a commit of refs/heads/main is out of form')

    def test_done_is_given_the_check(self):
        """TASK-334 AC4: the callable that _done gives done.done is _landed over the root."""
        _, _, stand, _ = run()
        check = stand.calls[0][1]['landed']
        git = Git(line(2), oid(1))
        with mock.patch.object(gitread, 'run', git):
            self.assertIs(check(oid(2)), True)
            self.assertIsInstance(check(oid(9)), str)
        self.assertEqual(set(git.repos), {str(pathlib.Path(ROOT).absolute())})


if __name__ == '__main__':
    unittest.main()
