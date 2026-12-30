"""The second part of the replay of the project's real decision records (task TASK-381; DEF-0275). The records are split
over the modules named test_decision_replay_real_record*.py, so that each ends within the local 110-second cap; the
first of them says how a record is read and replayed, and what it needs: the repository's history, the branches that the
records name, and the copy of the older engine. The status read is a stand-in that prints nothing, for the reason given
there. No test writes a file or starts a process of its own; Git runs only through gitread, and an equal Git read of a
replay is made once (kept_read; DEF-0266).

A further module is made when one of these modules takes 60 seconds or more in a suite on the machine that has the cap
(TASK-386; DEF-0276; no test measures that): a copy of this one under a name of that form that is a module name, with
its own first words, its PART the next number, and PARTS raised by one in each.
test_the_parts_are_counted_and_share_one_text fails while PART and PARTS do not fit the counted files or a counted name
is no module name; a file outside the pattern it does not see, and the first words no test reads."""

import json
import pathlib
import re
import unittest
from unittest import mock

from aieos_bootstrap import base_files, decision_replay, gitread

PART = 1
# ---- from here to the closing line the text is the same in each part (TASK-381)
PARTS = 3  # the number of these modules; together they replay each decision record that the entry replays
ROOT = str(pathlib.Path(__file__).resolve().parents[2])
PIN = '798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7'
# the engine that wrote the older decision.execution records, given as its copy (task TASK-294; DEF-0221 (ii))
HISTORICAL_PIN = 'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76'
GOVERNOR_PIN = 'e6341b7bff680cb08bbbc45b0b56be823e08b1fd0bdd7d9f99b4b840fb59de6e'
LOG_PATH = '.aieos/events.jsonl'
OPENING, CLOSING = '# ---- from here to the closing line', '# ---- the closing line'

KEPT = {}  # (repository, arguments) to the first answer of that Git read whose error was None (DEF-0266)


def kept_read(repo, args, timeout=30):
    """gitread.run, with an equal read answered from the first answer whose error is None; a copy is given."""
    key = (repo, tuple(args))
    if key not in KEPT:
        got = gitread.run(repo, args, timeout)
        if got['error'] is not None:
            return got
        KEPT[key] = got
    return dict(KEPT[key])


def entry_read(repo, args, timeout=30):
    """kept_read, with a status read that prints nothing; the docstring of test_decision_replay_real_record.py says
    why."""
    if args[0] == 'status':
        return {'exit': 0, 'out': b'', 'err': b'', 'error': None}
    return kept_read(repo, args, timeout)


def head_of_repo():
    r = gitread.run(ROOT, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
    if r['error'] is not None or r['exit'] != 0:
        raise RuntimeError('rev-parse HEAD gave no answer: %r' % (r['error'],))
    return r['out'].decode('ascii').strip()


def real_log():
    got, found = base_files.read_file(ROOT, head_of_repo(), LOG_PATH)
    if found is not None:
        raise RuntimeError('the log could not be read: %r' % (found,))
    return got['text'].encode('utf-8')


def replayable(log):
    """The 0-based lines, in order, of the decision records that the entry replays: not those of the violation path."""
    lines, found = log.split(b'\n'), []
    for index, line in enumerate(lines):
        if line and json.loads(line.decode('utf-8')).get('type') in ('decision.execution', 'decision.acceptance'):
            if not decision_replay.violation_path_record(lines, index):
                found.append(index)
    return found


def part_of(indexes, number):
    """The run of indexes that the module with PART == number replays; the parts differ by one record at most."""
    return [index for at, index in enumerate(indexes) if at * PARTS // len(indexes) == number]


class EntryPartTests(unittest.TestCase):
    def test_the_entry_replays_this_part_of_the_records(self):
        """TASK-381 AC1: the entry runs over the whole log and exits 0. Each record of this part goes through the
        entry's own replay with the reads of entry_read; a record of another part is answered "no finding" here,
        without a replay, and is replayed by the module of that part. The parts of the real list, put together, are the
        list. The checks that the entry makes of the log itself cover the whole log in each module."""
        everything = replayable(real_log())
        own, made, left = part_of(everything, PART), [], []

        def only_own(name, nothing):
            real = getattr(decision_replay, name)

            def replay(repo, log_bytes, index, *rest, **named):
                (made if index in own else left).append(index)
                return real(repo, log_bytes, index, *rest, **named) if index in own else nothing
            return mock.patch.object(decision_replay, name, replay)

        argv = [ROOT, '--governor-pin', GOVERNOR_PIN, '--historical-engine', HISTORICAL_PIN, PIN]
        lines = []
        with only_own('replay_detail', ([], [])), only_own('_replay_acceptance', []):
            rc = decision_replay.main(argv, read=entry_read, out=lines.append)
        self.assertEqual(rc, 0, lines)
        self.assertTrue(own)
        self.assertEqual([index for number in range(PARTS) for index in part_of(everything, number)], everything)
        self.assertEqual(made, own)
        self.assertEqual(sorted(made + left), everything)
        said = re.findall(r'(?m)^REPLAYED .*:([0-9]+) ok$', '\n'.join(lines))
        self.assertEqual(said, [str(index + 1) for index in everything])
        self.assertTrue(lines[-1].startswith('replay: event logs'), lines)
        self.assertIn('replayed and passed: %d, failed: 0,' % len(everything), lines[-1])

    def test_the_parts_are_counted_and_share_one_text(self):
        """TASK-381 AC2: the modules of this name are PARTS many, their PART values are 0 to PARTS - 1, each once, and
        the text between the two marked lines is the same in each; and the parts of a small list, put together, are
        the list. The name of each counted file is a module name, so that a run loads it (TASK-386; DEF-0137)."""
        numbers, blocks = [], set()
        for path in sorted(pathlib.Path(__file__).resolve().parent.glob('test_decision_replay_real_record*.py')):
            self.assertTrue(path.stem.isidentifier(), path.name)
            text = path.read_text(encoding='utf-8')
            numbers += [int(x) for x in re.findall(r'(?m)^PART = ([0-9]+)$', text)]
            block, _ = text.split('\n' + OPENING, 1)[1].split('\n' + CLOSING, 1)
            blocks.add(block)
        self.assertEqual(sorted(numbers), list(range(PARTS)))
        self.assertEqual(len(blocks), 1)
        for size in (1, 2, 3, 10, 11):
            whole = [index for number in range(PARTS) for index in part_of(list(range(size)), number)]
            self.assertEqual(whole, list(range(size)))
# ---- the closing line


if __name__ == '__main__':
    unittest.main()
