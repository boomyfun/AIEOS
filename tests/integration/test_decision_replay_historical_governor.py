"""Integration tests of the replay of a real decision.acceptance record through the byte-identical copy of its governor
(task TASK-345; DEF-0137). The checked commit's governor.py is made to differ by a stand-in text, so the record's hash is
not the pin and the historical path is taken, as test_decision_replay_historical_record does for the engine. The repository
root is taken from this file's path; Git runs only through gitread and base_files; no test writes a file or starts a process
of its own; the record needs the repository's history, so a shallow clone fails these tests, as it should."""

import hashlib
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import base_files, decision_replay, gitread

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
KEY = next(iter(decision_replay.HISTORICAL_GOVERNORS))
LOG_PATH = '.aieos/events.jsonl'
STAND_IN = '# stand-in for the checked tree (TASK-345)\n'


class HistoricalGovernorRecordTests(unittest.TestCase):

    def setUp(self):
        r = gitread.run(ROOT, ['rev-parse', '--verify', '--end-of-options', 'HEAD'])
        self.assertEqual((r['error'], r['exit']), (None, 0))
        self.head = r['out'].decode('ascii').strip()
        got, found = base_files.read_file(ROOT, self.head, LOG_PATH)
        self.assertIsNone(found)
        self.log = got['text'].encode('utf-8')
        indexes = []
        for index, line in enumerate(self.log.split(b'\n')):
            if not line:
                continue
            event = json.loads(line.decode('utf-8'))
            if event.get('type') == 'decision.acceptance' and event['payload'].get('ruleset_version') == 'governor-sha256:' + KEY:
                indexes.append(index)
        self.assertTrue(indexes)
        self.index = indexes[0]

    def replay(self, governors):
        """The replay of the record with a checked commit whose governor.py has one more line, and that text's hash as pin."""
        real, head = base_files.read_file, self.head

        def read_file(repo, commit, path, read=None):
            got, found = real(repo, commit, path, read)
            if found is None and commit == head and path == decision_replay.GOVERNOR_PATH:
                got = dict(got, text=got['text'] + STAND_IN)
            return got, found
        text, found = real(ROOT, head, decision_replay.GOVERNOR_PATH)
        self.assertIsNone(found)
        pin = hashlib.sha256((text['text'] + STAND_IN).encode('utf-8')).hexdigest()
        with mock.patch.object(base_files, 'read_file', read_file):
            return decision_replay._replay_acceptance(ROOT, self.log, self.index, pin, head, gitread.run, governors)

    def test_a_real_record_replays_through_the_copy(self):
        """TASK-345 AC5: the first real record of the listed governor passes with the copy that the table gives."""
        self.assertEqual(self.replay({KEY: decision_replay.HISTORICAL_GOVERNORS[KEY]()}), [])

    def test_the_same_record_fails_without_the_flag(self):
        """TASK-345 AC5: with no older governor the same record fails at the ruleset check."""
        self.assertEqual(self.replay(None),
                         ['record: ruleset_version is not "governor-sha256:" and the governor pin'])


if __name__ == '__main__':
    unittest.main()
