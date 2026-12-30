"""Integration test of aieos_bootstrap.decision_replay over the real record (task TASK-139 AC7; erratum E1.5, decision D-6325): line 13 of
the tracked event log, a decision.execution record of the first launch of TASK-136, is read from the repository's own history through
base_files and gitread (the repository root is taken from this file's path), and replayed through the historical copy of the engine
that wrote it; the engine given is the checked tree's, whose SHA-256 must be the pinned one. The command-line entry is run over the same repository with the real reads, except the status read,
which is a stand-in that prints nothing: a CI checkout may hold untracked files that earlier steps made, which the entry's own tree
check would count, and that check has its own unit tests. No test writes a file or starts a process of its own; Git runs only through
gitread. Within this module an equal Git read of a replay is made once (kept_read; DEF-0266), except in the test that
gives no read. The record needs the repository's history: a shallow clone fails this test, as it should. The assertion
that the entry exits 0 holds only while every decision record of this module's part can be replayed and the log
passes the entry's own checks.
Task TASK-236 (DEF-0191): the entry is given the
governor pin, as the CI's replay step gives it, so a decision.acceptance record is replayed too (line 113, of TASK-233); its evaluated
commit is on the branch task/TASK-233, which the checkout must hold. A decision.execution record of an older engine replays through its byte-identical copy when the copy is given (task TASK-291; DEF-0210);
a change of the pin here needs that copy only for a record of the engine that PIN replaced: since task TASK-294
(DEF-0100 point A4; DEF-0221 (ii)) the older decision.execution records, line 13 among them,
are those of the engine HISTORICAL_PIN, replayed with its copy given as historical= and as --historical-engine, and without the copy they fail with the finding
of the missing loader; the engine that PIN replaced at task TASK-326 wrote no record (TASK-326 contract, D7), so that change needed no new copy;
a decision.acceptance record of another governor than the pinned one is replayed when its copy is given by --historical-governor, which this module does not give.
Task TASK-381 (DEF-0275): the records are split over the modules named test_decision_replay_real_record*.py, so that
each ends within the local 110-second cap; this one holds the first part (EntryPartTests) and the tests of single
records and pins. In EntryPartTests a stand-in answers for each record of another part, so its exit 0 does not say
that those records can be replayed; the module of their part replays them. Their lines are read here by the
checks of the log."""

import hashlib
import json
import pathlib
import re
import unittest
from unittest import mock

from aieos_bootstrap import base_files, decision_replay, gitread, governor, resume_check

PART = 0
RECORD_LINE = 13
ACCEPTANCE_LINE = 113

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


class RealRecordTests(unittest.TestCase):
    def test_the_engine_file_that_runs_is_the_pinned_one(self):
        # replay_execution runs the engine it is given and hashes only git objects, so this test hashes the working-tree file that runs
        # (line endings normalised: a checkout may use CRLF; the CI's POSIX checkout does not)
        data = pathlib.Path(resume_check.__file__).read_bytes().replace(b'\r\n', b'\n')
        self.assertEqual(hashlib.sha256(data).hexdigest(), PIN)

    def test_the_governor_file_that_runs_is_the_pinned_one(self):
        """TASK-236 AC1: the governor pin this file gives the entry is that of the governor file that runs."""
        data = pathlib.Path(governor.__file__).read_bytes().replace(b'\r\n', b'\n')
        self.assertEqual(hashlib.sha256(data).hexdigest(), GOVERNOR_PIN)

    def test_line_13_is_replayed_through_the_copy_of_the_engine_that_wrote_it(self):
        """TASK-294 (DEF-0221 (ii)): the record of line 13 was written by the older engine (HISTORICAL_PIN); the checked tree's engine is the pinned one, so the record replays through the copy that decision_replay.HISTORICAL gives for that value."""
        copy = decision_replay.HISTORICAL[HISTORICAL_PIN]()
        ok, found = decision_replay.replay_execution(ROOT, real_log(), RECORD_LINE - 1, [PIN], read=kept_read, engine=resume_check,
                                                     historical={HISTORICAL_PIN: copy})
        self.assertEqual((ok, found), (True, []))

    def test_line_13_fails_without_the_copy(self):
        """TASK-294 (DEF-0221 (ii)) negative control: with no copy given, the same record fails with the finding of the missing loader."""
        ok, found = decision_replay.replay_execution(ROOT, real_log(), RECORD_LINE - 1, [PIN], engine=resume_check)
        self.assertFalse(ok)
        self.assertTrue(any('no historical-engine loader' in f for f in found), found)

    def test_the_replay_refuses_without_the_pin(self):
        ok, found = decision_replay.replay_execution(ROOT, real_log(), RECORD_LINE - 1, [], read=kept_read, engine=resume_check)
        self.assertFalse(ok)

    def test_the_replay_refuses_a_wrong_pin(self):
        ok, found = decision_replay.replay_execution(ROOT, real_log(), RECORD_LINE - 1, ['0' * 64], read=kept_read, engine=resume_check)
        self.assertFalse(ok)

    def test_the_parts_hold_the_two_named_records(self):
        """TASK-236 AC2: the entry replays the records of lines 13 and 113, an execution of the older engine and an
        acceptance: each is in exactly one part, which EntryPartTests of that part's module replays (TASK-386)."""
        everything = replayable(real_log())
        for line in (RECORD_LINE, ACCEPTANCE_LINE):
            self.assertEqual(sum(line - 1 in part_of(everything, number) for number in range(PARTS)), 1, line)

    def test_the_entry_with_no_pin_fails_the_record(self):
        lines = []
        rc = decision_replay.main([ROOT], read=entry_read, out=lines.append)
        self.assertEqual(rc, 1, lines)


if __name__ == '__main__':
    unittest.main()
