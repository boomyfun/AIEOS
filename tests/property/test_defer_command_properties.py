"""Property test of aieos_bootstrap.defer_command (task TASK-255 AC4): over seeded random command lines, run never
raises, its exit code is 0, 1 or 2, a command line of a wrong form (exit 2) never reaches the clock or the recorder, and
the recorder is called at most once. Standard library only; no file is read or written."""

import datetime
import random
import unittest

from aieos_bootstrap import defer_command

NOW = datetime.datetime(2026, 12, 8, 9, 0, 0, tzinfo=datetime.timezone.utc)
SUBS = ['open', 'limit', 'drop', 'close', 'list', '']
ITEMS = ['DEF-1', 'DEF-0158', 'DEF-', 'TASK-1', 'x']
FLAGS = ['--root', '--title', '--why', '--resume-when', '--resolve-in', '--blocks-release', '--path', '--task',
         '--commit', '--evidence', '--json', '--bogus']
VALUES = ['v', 'true', 'false', 'TASK-3', 'a/b', '', '--root', 'c' * 40]
CASES = 600


def random_argv(rng):
    argv = [rng.choice(SUBS), rng.choice(ITEMS)]
    for _ in range(rng.randint(0, 14)):
        argv.append(rng.choice(FLAGS) if rng.random() < 0.5 else rng.choice(VALUES))
    return argv


def full_argv(rng):
    """A well-formed command line of a random sub-command."""
    sub = rng.choice(['open', 'limit', 'drop', 'close'])
    head = [sub, 'DEF-%d' % rng.randint(1, 9), '--root', 'r']
    body = {'open': ['--title', 't', '--why', 'w', '--resume-when', 'x', '--resolve-in', 'y', '--blocks-release',
                     rng.choice(['true', 'false'])],
            'limit': ['--title', 't', '--why', 'w', '--task', 'TASK-%d' % rng.randint(1, 9)],
            'drop': ['--why', 'w'], 'close': ['--commit', 'c' * 40, '--evidence', 'e']}[sub]
    paths = ['--path', 'p'] * rng.randint(0, 2) if sub in ('open', 'limit') else []
    tail = ['--json'] if rng.random() < 0.5 else []
    return head + body + paths + tail


class TASK255AC4Properties(unittest.TestCase):
    def test_no_raise_and_no_call_on_a_wrong_form(self):
        """TASK-255 AC4: over random command lines, exit 0, 1 or 2; exit 2 with no clock read and no call; at most one
        call; and a well-formed line reaches the recorder exactly once."""
        rng = random.Random(255)
        wrong = reached = 0
        for number in range(CASES):
            argv = random_argv(rng) if number % 2 else full_argv(rng)
            ticks, calls = [], []

            def clock():
                ticks.append(1)
                return NOW

            def record(root, item, value, now, commit=None):
                calls.append((root, item, value, commit))
                return {'result': 'done', 'reason': None, 'findings': [], 'record_id': 'deferred-%s-opened' % item,
                        'event_id': 'e' * 64}
            code, text = defer_command.run(argv, {}, clock, record)
            self.assertIn(code, (0, 1, 2), argv)
            self.assertIsInstance(text, str)
            self.assertLessEqual(len(calls), 1, argv)
            if code == 2:
                self.assertEqual((ticks, calls, text), ([], [], defer_command.USAGE), argv)
                wrong += 1
            else:
                self.assertEqual((len(ticks), len(calls), code), (1, 1, 0), argv)
                reached += 1
            if number % 2 == 0:
                self.assertEqual(code, 0, argv)
        self.assertGreater(wrong, 0)
        self.assertGreater(reached, 0)


if __name__ == '__main__':
    unittest.main()
