"""Integration tests of the historical-engine path of aieos_bootstrap.decision_replay over the real record
(task TASK-291; DEF-0210; decision D-10443, D4); their drafts were in test_decision_replay_real_record.py until D-10455 gave
them this module, so that each module runs within the local 110-second cap (test_decision_replay_real_record.py keeps its own tests); the repository root is taken from this file's path; Git runs only through gitread
and base_files; no test writes a file or starts a process of its own; the records need the repository's history, so a shallow
clone fails these tests, as it should. Within this module an equal Git read of a replay is made once (kept_read; DEF-0266)."""

import json
import pathlib
import unittest

from aieos_bootstrap import base_files, decision_replay, gitread, resume_check


ROOT = str(pathlib.Path(__file__).resolve().parents[2])
PIN = 'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76'
HISTORICAL_PIN = 'b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76'  # the value of the byte-identical copy of an older Resume Check; it stays when PIN changes at A4 (TASK-291)
LOG_PATH = '.aieos/events.jsonl'
RECORD_LINE = 13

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


class HistoricalRecordTests(unittest.TestCase):
    def historical_getter(self, head):
        """The engine text of a commit for the replay: the checked commit's copy of resume_check.py is made to differ (a stand-in);
        every other commit reads its own file (task TASK-291, D4: the historical branch is then the one taken)."""
        def getter(repo, commit, read):
            got, found = base_files.read_file(repo, commit, decision_replay.ENGINE_PATH, read)
            if found is not None:
                return None, found
            text = got['text']
            if commit == head:
                text = text + '# stand-in for the checked tree (TASK-291 D4)\n'
            return text, None
        return getter

    def test_every_real_execution_record_of_the_pin_replays_through_the_copy(self):
        """TASK-291 AC2 (D4): with the checked tree's engine made to differ, each real decision.execution record whose
        code_sha256 is the historical value (the value of the byte-identical copy) replays through the historical copy of that
        version, every one of them, and the number of such records is counted from the log, not typed."""
        from aieos_bootstrap.engines import e_b03c0b8a1caaa77c2974da0b512bd38e1f330b5d08dda1bbd85427944eee2e76 as copy_module

        class Spy:
            INPUT_KEYS = copy_module.INPUT_KEYS
            signature_form = staticmethod(copy_module.signature_form)
            UNPARSABLE = copy_module.UNPARSABLE
            matches = staticmethod(copy_module.matches)
            direct_imports = staticmethod(copy_module.direct_imports)
            UNANALYSED = copy_module.UNANALYSED
            calls = 0

            def check(self, inputs, code_sha256):
                self.calls += 1
                return copy_module.check(inputs, code_sha256)

        head = head_of_repo()
        log = real_log()
        indexes = []
        for index, line in enumerate(log.split(b'\n')):
            if not line:
                continue
            event = json.loads(line.decode('utf-8'))
            payload = event.get('payload') if isinstance(event.get('payload'), dict) else {}
            ident = payload.get('engine_identity')
            if event.get('type') == 'decision.execution' and isinstance(ident, dict) and ident.get('code_sha256') == HISTORICAL_PIN:
                indexes.append(index)
        self.assertTrue(indexes)
        spy = Spy()
        getter = self.historical_getter(head)
        for index in indexes:
            ok, found = decision_replay.replay_execution(ROOT, log, index, [PIN], checked_commit=head, read=kept_read, engine=resume_check,
                                                         engine_text=getter, historical={HISTORICAL_PIN: spy})
            self.assertEqual((ok, found), (True, []), index)
        self.assertEqual(spy.calls, len(indexes))

    def test_without_the_historical_value_the_record_fails_with_the_missing_loader(self):
        """TASK-291 AC2 (D4) negative control: the same record, with the checked tree's engine made to differ and no
        historical value, fails with the finding of the missing loader."""
        head = head_of_repo()
        getter = self.historical_getter(head)
        ok, found = decision_replay.replay_execution(ROOT, real_log(), RECORD_LINE - 1, [PIN], checked_commit=head,
                                                     read=kept_read, engine=resume_check, engine_text=getter)
        self.assertFalse(ok)
        self.assertTrue(any('no historical-engine loader' in f for f in found), found)


if __name__ == '__main__':
    unittest.main()
