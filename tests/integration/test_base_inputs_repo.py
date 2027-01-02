"""Integration tests of aieos_bootstrap.base_inputs over this repository's history (TASK-082 AC9): fixed commits,
read only, through gitread.run; an equal read is made once (kept_read; TASK-402,
DEF-0277); the log is built in the test with eventlog.append. The repository must hold the full
history, as tests/integration/test_gitread_repo.py needs. Each test names its criteria in its own docstring."""

import datetime
import hashlib
import pathlib
import re
import unittest

from aieos_bootstrap import base_files, base_inputs, context_compiler, eventlog, gitread

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
BASE = '4c496d7e406523e495498dd377f3a40587a14ac9'
OLDER = 'af834d5d4e1e85657bb6c08c823fd16c1b106682'
TASK = 'TASK-081'
DERIVED = 'docs/specs/spec-03-resume-check-and-decision-engine.md'
SPEC7 = 'docs/specs/spec-07-cli-and-zero-friction-path.md'
SPEC7_SHA = '613cbd72dca411586ca03d790cd01bb044d0eb8e9a2885d9c3f8bb25cc9f5efb'
EXCUSED = {'docs/tasks/TASK-028.yaml', 'docs/tasks/TASK-036.yaml'}
NOW = datetime.datetime(2026, 10, 24, 12, 0, 0, tzinfo=datetime.timezone.utc)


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


def contract_text(commit):
    value, findings = base_files.read_file(ROOT, commit, 'docs/tasks/%s.yaml' % TASK, kept_read)
    if findings:
        return None
    return value['text']


def log_for(text):
    digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
    record = {'record_id': 'rec-1', 'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
              'recorder': 'the Resume Check (test)', 'subject': TASK, 'decision': 'CONTINUE', 'uncovered': [],
              'state_effect': [], 'contract_hash': digest, 'contract_version': 'v1',
              'constitution': {'applicable': ['INV-001', 'INV-002', 'OPS-003'], 'violated': [], 'no_result': []},
              'read_set': {'entries': [{'entry': DERIVED, 'kind': 'path', 'sources': ['derived']}],
                           'estimate': True, 'unresolved': [], 'unanalysed': []}}
    data = b''
    for kind, payload, eid in (('task.approved', {'contract_version': 'v1', 'contract_hash': digest,
                                                  'approval_record': 'a1'}, 'approved-1'),
                               ('decision.execution', record, 'exec-1')):
        r = eventlog.append(data, kind, payload, eid, NOW, task_id=TASK)
        if r.result != 'appended':
            raise AssertionError(r.findings)
        data += r.line
    return data


class TASK082AC9Repository(unittest.TestCase):
    def test_work_order_of_task_081(self):
        """TASK-082 AC9: at base_commit, TASK-081's inputs are read and build_work_order accepts them; the contract's
        keys equal the file's top-level keys (found by a column-0 match, not by the subset reader); spec 7 has its
        intent hash; the derived path outside TASK-081's patterns is in files and derived_read_set."""
        text = contract_text(BASE)
        value, findings = base_inputs.work_order_inputs(ROOT, BASE, TASK, 's1', log_for(text), kept_read)
        self.assertIsNone(findings, findings)
        self.assertEqual(value['contract']['task'], TASK)
        keys = re.findall(r'^([A-Za-z0-9_][A-Za-z0-9_./-]*):', text, re.M)
        self.assertTrue(keys)
        self.assertEqual(sorted(value['contract']), sorted(keys))
        self.assertEqual(hashlib.sha256(value['files'][SPEC7].encode('utf-8')).hexdigest(), SPEC7_SHA)
        self.assertIn(DERIVED, value['files'])
        self.assertEqual(value['derived_read_set'], [DERIVED])
        work_order, problems = context_compiler.build_work_order(value)
        self.assertIsNone(problems, problems)

    def test_older_commit(self):
        """TASK-082 AC9: at an older commit, where docs/tasks/TASK-081.yaml is absent, the same call gives findings."""
        self.assertIsNone(contract_text(OLDER))
        value, findings = base_inputs.work_order_inputs(ROOT, OLDER, TASK, 's1', log_for(contract_text(BASE)),
                                                        kept_read)
        self.assertIsNone(value)
        self.assertTrue(findings)

    def test_contract_at_with_the_docs_folder_only(self):
        """TASK-107 AC6: at base_commit, where the state folder holds no task contract, contract_at reads docs/tasks/TASK-081.yaml
        through the shared resolution and gives the contract and the SHA-256 of that file, written here; a task that is in neither
        place gives findings that begin with its docs path."""
        got, findings = base_inputs.contract_at(ROOT, BASE, TASK, kept_read)
        self.assertIsNone(findings, findings)
        contract, digest = got
        self.assertEqual(digest, '29167efa16f44df83e1cd017c0f3cfaa0ac8daae97ba7e4d4a8bbde22a172da2')
        self.assertEqual((contract['task'], contract['contract_version']), (TASK, 'v1'))
        self.assertEqual(digest, hashlib.sha256(contract_text(BASE).encode('utf-8')).hexdigest())
        got, findings = base_inputs.contract_at(ROOT, BASE, 'TASK-99999', kept_read)
        self.assertIsNone(got)
        self.assertTrue(findings)
        self.assertTrue(all(f.startswith('docs/tasks/TASK-99999.yaml: ') for f in findings), findings)

    def test_last_handoff_with_no_handoff_file(self):
        """TASK-108 AC4: at base_commit, where neither docs/handoffs nor the state folder's handoffs folder holds a handoff file of
        TASK-081, the same call gives no finding and last_handoff is None (the answer written here)."""
        value, findings = base_inputs.work_order_inputs(ROOT, BASE, TASK, 's1', log_for(contract_text(BASE)), kept_read)
        self.assertIsNone(findings, findings)
        self.assertIsNone(value['last_handoff'])

    def test_every_contract_parses(self):
        """TASK-082 AC9: every docs/tasks/*.yaml at base_commit parses with the subset reader except exactly the two
        of the closed excused list, both refused."""
        paths, found = base_files.list_paths(ROOT, BASE, 'docs/tasks', kept_read)
        self.assertIsNone(found, found)
        refused = set()
        for path in paths:
            if not path.endswith('.yaml'):
                continue
            value, found = base_files.read_file(ROOT, BASE, path, kept_read)
            self.assertIsNone(found, found)
            try:
                base_inputs._parse_contract_text(value['text'])
            except base_inputs._Stop:
                refused.add(path)
        self.assertEqual(refused, EXCUSED)


if __name__ == '__main__':
    unittest.main()
