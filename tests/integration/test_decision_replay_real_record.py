"""Integration test of aieos_bootstrap.decision_replay over the real record (task TASK-139 AC7; erratum E1.5, decision D-6325): line 13 of
the tracked event log, a decision.execution record of the first launch of TASK-136, is read from the repository's own history through
base_files and gitread (the repository root is taken from this file's path), and replayed through the historical copy of the engine
that wrote it; the engine given is the checked tree's, whose SHA-256 must be the pinned one. The command-line entry is run over the same repository with the real reads, except the status read,
which is a stand-in that prints nothing: a CI checkout may hold untracked files that earlier steps made, which the entry's own tree
check would count, and that check has its own unit tests. No test writes a file or starts a process of its own; Git runs only through
gitread. Within this module an equal Git read of a replay is made once (kept_read; DEF-0266), except in the test that gives no read. The record needs the repository's history: a shallow clone fails this test, as it should. The whole-repository assertion of the
entry (exit 0) holds only while every decision record of the tree can be replayed. Task TASK-236 (DEF-0191): the entry is given the
governor pin, as the CI's replay step gives it, so a decision.acceptance record is replayed too (line 113, of TASK-233); its evaluated
commit is on the branch task/TASK-233, which the checkout must hold. A decision.execution record of an older engine replays through its byte-identical copy when the copy is given (task TASK-291; DEF-0210);
a change of the pin here needs that copy only for a record of the engine that PIN replaced: since task TASK-294 (DEF-0100 point A4; DEF-0221 (ii)) the real records
are those of the engine HISTORICAL_PIN, replayed with its copy given as historical= and as --historical-engine, and without the copy they fail with the finding
of the missing loader; the engine that PIN replaced at task TASK-326 wrote no record (TASK-326 contract, D7), so that change needed no new copy;
a decision.acceptance record of another governor than the pinned one is replayed when its copy is given by --historical-governor, which this module does not give."""

import hashlib
import pathlib
import unittest

from aieos_bootstrap import base_files, decision_replay, gitread, governor, resume_check

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
PIN = '798b0e6f19b4316f428655992f618fa003453026c8c4632b9567439c473af5d7'
HISTORICAL_PIN = 'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76'  # the engine that wrote the real records, now given as its copy (task TASK-294; DEF-0221 (ii))
GOVERNOR_PIN = 'e6341b7bff680cb08bbbc45b0b56be823e08b1fd0bdd7d9f99b4b840fb59de6e'
LOG_PATH = '.aieos/events.jsonl'
RECORD_LINE = 13
ACCEPTANCE_LINE = 113

KEPT = {}  # (repository, arguments) to the first answer of that Git read whose error was None (DEF-0266)


def kept_read(repo, args, timeout=30):
    """gitread.run, with an equal read answered from the first answer whose error is None; a copy of the answer is given."""
    key = (repo, tuple(args))
    if key not in KEPT:
        got = gitread.run(repo, args, timeout)
        if got['error'] is not None:
            return got
        KEPT[key] = got
    return dict(KEPT[key])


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

    def test_the_entry_prints_replayed_for_the_record(self):
        """TASK-236 AC2: with both pins the entry replays every record of the log except the records of the violation path, which are not recomputed, the acceptance record included; since task TASK-294 the records of the older engine replay through its copy, which --historical-engine gives."""
        def read(repo, args, timeout=30):
            if args[0] == 'status':
                return {'exit': 0, 'out': b'', 'err': b'', 'error': None}
            return kept_read(repo, args, timeout)
        lines = []
        rc = decision_replay.main([ROOT, '--governor-pin', GOVERNOR_PIN, '--historical-engine', HISTORICAL_PIN, PIN], read=read,
                                  out=lines.append)
        self.assertEqual(rc, 0, lines)
        self.assertTrue(any(l.startswith('REPLAYED ') and l.endswith(':%d ok' % RECORD_LINE) for l in lines), lines)
        self.assertTrue(any(l.startswith('REPLAYED ') and l.endswith(':%d ok' % ACCEPTANCE_LINE) for l in lines), lines)
        self.assertTrue(lines[-1].startswith('replay: event logs'), lines)

    def test_the_entry_with_no_pin_fails_the_record(self):
        def read(repo, args, timeout=30):
            if args[0] == 'status':
                return {'exit': 0, 'out': b'', 'err': b'', 'error': None}
            return kept_read(repo, args, timeout)
        lines = []
        rc = decision_replay.main([ROOT], read=read, out=lines.append)
        self.assertEqual(rc, 1, lines)


if __name__ == '__main__':
    unittest.main()
