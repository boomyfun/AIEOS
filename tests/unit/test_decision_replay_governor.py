"""Unit tests of the replay of a decision.acceptance record of an older governor (task TASK-345; DEF-0137):
--historical-governor, its start gate and the two paths of _replay_acceptance. Every Git answer is a stand-in; no test runs
Git, starts a process or writes a file. The World below holds the record: its ruleset_version names OLD, the hash of the
governor at its policy_ref, and the governor at the checked commit is another one, NEW. The text from the line that binds
ROOT to the last line of with_manifest is a byte-identical copy of the same text of test_decision_replay_acceptance, since
the CI's import rule refuses a module shared between test files; TheCopiedFixture fails when the two texts differ, and a
change of one is made in both."""

import ast
import copy
import datetime
import hashlib
import json
import pathlib
import unittest
from unittest import mock

from aieos_bootstrap import decision_replay, eventlog

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
TASK = 'TASK-900'
NOW = datetime.datetime(2026, 11, 27, 12, 0, 0, tzinfo=datetime.timezone.utc)
FENCE = {'epoch': 'e0', 'counter': 1}

A_SHA = 'b6a98d9ce9a2d9149288fa3df42d377c3e42737afdcdaf714e33c0a100b51060'
PIN = '94e9304305697f915bc3f98960ee965e0336553782241fb94446db5bc42c1a48'
P = '1122ff902969e417bce3569c1568f0b02a02ab31'
CONTRACT_SHA = 'f0d969d4fee48a4ff15eb407d4c18a099a338a0453f0ff188dd109bd803c6906'
E = '7fd8ed7d0544f6387f2f8aa3a08724133879983f'
CONTENT = '4c92dbd91d3b07f95676dcbf7f6ff1bd5dcda1cb31f042a00c2065e8452c3deb'
RECORD_ID = 'decision-9c6f2b96a051418db9beb944443bde0918d83274a747918084e657175e102e18'
EVENT_ID = '9412c94ca85ddcd95947a19d8e2f7d627b591f4691143210217c085860a5aa4a'
RECORD_ID_NOTED = 'decision-553b8196a98b285ba39f3a49350e7d705cdfc1b6d14a3e9c3936b3bc51f2bc64'
EVENT_ID_NOTED = '5ee2b77d5f4ad945996255db5ebf5db2622912c60d4ec148d7384c60aed7ab27'

POLICY_PATH = 'docs/specs/evaluation-policy-gov-aieos.md'
GOVERNOR_PATH = 'src/aieos_bootstrap/governor.py'
RESUME_PATH = 'src/aieos_bootstrap/resume_check.py'
CONTRACT_PATH = 'docs/tasks/TASK-900.yaml'
LOG_PATH = 'state/events.jsonl'
POLICY_TEXT = ('## 3. The sources\n\n```yaml\nowner_kept_rules: []\narticles: []\ndefault_profiles:\n  low:\n'
               '    - {dimension: functional, evidence_types: [build]}\nrequirement_profiles: []\ndelegation: true\n'
               'auto_accept:\n  low: false\n```\n')
RISK_TEXT = ('## 3. The rules\n\n```yaml\npolicy_version: v7\nrisk_rules:\n'
             '  - match: { paths: ["docs/**", "src/**"] }\n    risk: low\n```\n')
GOVERNOR_TEXT = '# a stand-in governor file: the replay hashes it and imports the real module\n'
OTHER_GOVERNOR = '# another stand-in governor file\n'
RESUME_TEXT = '# a stand-in resume check file\n'
RESUME_PIN = hashlib.sha256(RESUME_TEXT.encode('utf-8')).hexdigest()
A_TEXT = 'alpha\n'
DM_TEXT = '# DM\n\n| A1 | `docs/a.md` revision 3 (%s), a row |\n' % A_SHA
CONTRACT_FORM = ('task: TASK-900\ncontract_version: v1\ntraces_to:\n  - docs/a.md\ninput_state:\n  base_commit: %s\n'
                 '  intent_versions:\n    docs/a.md: %s\nwrite_set:\n  paths:\n    - docs/b.md\nread_set:\n  paths:\n'
                 '    - docs/a.md\nacceptance_criteria:\n  - AC1: x\nrisk: low\nautonomy:\n  budgets: {retries: 1}\n'
                 'verification_plan:\n  - {gate: G0, check: scope}\nowner_kept_act: false\n')

PAYLOAD = {
    'fact_kind': 'interpretation', 'source_class': 'deterministic_tool_local',
    'recorder': 'src/aieos_bootstrap/governor.py', 'subject': 'TASK-900', 'governor_identity': None,
    'scenario_set_hash': None, 'policy_version': 'v7', 'level_version': 'L1:v7',
    'ruleset_version': 'governor-sha256:' + PIN, 'decision': 'INSUFFICIENT_EVIDENCE', 'next_task_state': 'REWORK',
    'table_row': 3, 'task_content_hash': CONTENT, 'evaluated_commit': E, 'intent_versions': {'docs/a.md': 'v3'},
    'profile_used': [{'dimension': 'functional', 'required': ['build'], 'satisfied_by': [],
                      'missing_types': ['build']}],
    'missing_gates': ['G0'], 'blocking': [], 'failed_gates': [], 'reverify': [], 'approval_record': None,
    'uncovered': [
        'advisory: decisions of this governor are advisory (governor-spec.md section 10)',
        'inputs: the inputs of governor-spec.md section 3.2 are values given to evaluate, not read from the repository',
        "identity: governor_identity and scenario_set_hash are for the caller; source_class and recorder are this "
        "module's defaults, not the channel or the identity that specification 2 section 6.4 names",
    ],
    'rests_on_ai': {'entries': [], 'approval': False},
    'record_id': RECORD_ID,
}
OTHER_RECORD = {'record_id': 'rec-x', 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
                'recorder': 'x', 'subject': 'TASK-900'}
GATED = ('aieos_bootstrap.governor', 'aieos_bootstrap.evaluation_sources', 'aieos_bootstrap.evaluation',
         'aieos_bootstrap.evaluation_intake')

# TASK-168: the manifest record that aieos evaluate appends before its decision. The literal ids below are typed here from
# a separate script that imports none of the code under test.
MANIFEST_RECORDER = 'tests'
MANIFEST_SHA = '3a8aac405695f65336c3a099fe17d3ed21177bee427ac4c7d4c83d139cd90ff6'
MANIFEST_ID = '102dca4299bbe5bd1986bbf4ad686c5fbf9b2b8a9391c78b9b19eade8ae34ff5'
MANIFEST_EVENT = 'dd87d82f496f74d68334e54305933fc3a8f4cf9abdaea4d1ec489d95eb6c1b57'
RECORD_ID_M = 'decision-b3b1b9a86951ce5c593276d4390a005c047702a141f9c8aa0dffe09e5527efeb'
EVENT_ID_M = 'a7e56a5e99fd1230bd75fc350f2801327efdf073a8047c473ba2dd03c5117535'
RECORD_ID_NOTED_M = 'decision-260c04c8cf1e81dd5898105c2e11b867b9d55783683ec27bc0f6de9efefe5293'
EVENT_ID_NOTED_M = '1fa86502877fd45bfd24dbd113aefa23691540173cedc14c68c2115c622c8979'
NO_MANIFEST = 'manifest: no manifest record of the log before the line matches'


def read_entry(path, commit, text):
    data = text.encode('utf-8')
    return {'path': path, 'commit': commit, 'blob': gid('blob', data), 'sha256': hashlib.sha256(data).hexdigest()}


def held():
    """The values of the manifest of the default world, as the command writes them with one saved CI run."""
    return {
        'task_id': TASK, 'evaluated_commit': E, 'policy_ref': P, 'contract_sha256': CONTRACT_SHA,
        'provenance': [
            read_entry(POLICY_PATH, P, POLICY_TEXT),
            read_entry('docs/specs/risk-rules-gov-aieos.md', P, RISK_TEXT),
            read_entry(GOVERNOR_PATH, P, GOVERNOR_TEXT),
            {'pin': 'ci_log', 'value': PIN, 'logs': 1},
            {'contract': CONTRACT_SHA, 'commit': E},
            read_entry('docs/pre-genesis/decision-matrix.md', P, DM_TEXT),
            read_entry('docs/a.md', P, A_TEXT),
            {'source': 'intent_versions', 'state': 'mapped', 'versions': {'docs/a.md': 'v3'}}],
        'ci': {'head_sha': E, 'workflow_path': '.github/workflows/aieos-checks.yml',
               'detect_line': 'G0 detect: task TASK-900 contract commit %s base %s' % (P, P),
               'contract_sha256': CONTRACT_SHA,
               'runs': [{'run_id': 1, 'attempt': 1, 'log_sha256': 'a' * 64}]},
        'files': [{'name': 'api-1-1.json', 'sha256': 'b' * 64}]}


def manifest_of(values, event_id=None, **changes):
    """(the record.added payload, its event id) of a manifest over values; changes replace keys of the payload."""
    text = json.dumps(values, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
    record_id = hashlib.sha256('\n'.join(('evaluation-manifest', values['task_id'], values['evaluated_commit'],
                                          digest)).encode('utf-8')).hexdigest()
    payload = {'record_id': record_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
               'recorder': MANIFEST_RECORDER, 'subject': TASK, 'evidence_type': 'evaluation_manifest',
               'commit': values['evaluated_commit'], 'refers_to': digest, 'basis': [text]}
    payload.update(changes)
    if event_id is None:
        event_id = hashlib.sha256('\n'.join(('evaluation-record', TASK, payload['record_id'])).encode('utf-8')).hexdigest()
    return payload, event_id


def violation_of(record_id):
    """A violation.detected payload of the task under record_id (task TASK-259)."""
    return {'record_id': record_id, 'fact_kind': 'observation', 'source_class': 'deterministic_tool_local',
            'outcome': 'blocking', 'blocking_kind': 'violation', 'recorder': MANIFEST_RECORDER, 'subject': TASK,
            'evidence_type': 'shell_not_allowed', 'refers_to': 'x'}


def ok(out):
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def failed():
    return {'exit': 128, 'out': b'', 'err': b'fatal', 'error': None}


def gid(kind, data):
    return hashlib.sha1(b'%s %d\x00' % (kind.encode('ascii'), len(data)) + data, usedforsecurity=False).hexdigest()


def _raw_tree(listing):
    """The raw bytes of a tree, from the text listing that this module's stand-in holds (task TASK-250: evaluation reads
    a tree with "cat-file -t" and "cat-file tree")."""
    out = b''
    for line in listing.split(b'\n'):
        if line:
            head, name = line.split(b'\t', 1)
            mode, _, ident = head.split(b' ')
            out += mode.lstrip(b'0') + b' ' + name + b'\0' + bytes.fromhex(ident.decode('ascii'))
    return out


class Git:
    """A stand-in for gitread.run over objects held in memory: ids are Git's own hashes of the objects."""

    def __init__(self):
        self.objects = {}
        self.diffs = {}
        self.view = {}  # TASK-192: a tree id -> the id of the tree that a read of it shows (the changed paths made present)
        self.calls = []
        self.override = {}

    def put(self, kind, data):
        oid = gid(kind, data)
        self.objects[oid] = (kind, data)
        return oid

    def tree_of(self, files):
        top = {}
        for path, text in files.items():
            parts = path.split('/')
            d = top
            for part in parts[:-1]:
                d = d.setdefault(part, {})
            d[parts[-1]] = text

        def make(d):
            entries = []
            for name, value in d.items():
                if isinstance(value, dict):
                    entries.append(('040000', 'tree', make(value), name))
                else:
                    entries.append(('100644', 'blob', self.put('blob', value.encode('utf-8')), name))
            return self.put('tree', ''.join('%s %s %s\t%s\n' % e for e in entries).encode('utf-8'))
        return make(top)

    def commit(self, tree, parents=(), message='m\n'):
        head = 'tree %s\n' % tree + ''.join('parent %s\n' % p for p in parents)
        text = head + 'author A B 1 +0000\ncommitter A B 1 +0000\n\n' + message
        return self.put('commit', text.encode('utf-8'))

    def __call__(self, repo, args, timeout=None):
        self.calls.append(list(args))
        key = tuple(args)
        if key in self.override:
            return self.override[key]
        oid = args[-1]
        if args[0] == 'rev-parse':
            return ok((oid + '\n').encode('ascii')) if oid in self.objects else failed()
        if args[:2] == ['cat-file', '-t'] and oid in self.objects:
            return ok((self.objects[oid][0] + '\n').encode('ascii'))
        if args[:2] == ['cat-file', '-p'] and oid in self.objects:
            return ok(self.objects[self.view.get(oid, oid)][1])
        if args[:2] == ['cat-file', 'tree'] and oid in self.objects:
            return ok(_raw_tree(self.objects[self.view.get(oid, oid)][1]))
        if args[0] == 'diff-tree' and oid in self.diffs:
            return ok(self.diffs[oid])
        return failed()


def compact(event):
    return json.dumps(event, sort_keys=True, separators=(',', ':')).encode('utf-8')


class World:
    """The policy commit, the task commit, the event log with one acceptance line and the checked commit that holds it."""

    def __init__(self, policy_text=POLICY_TEXT, governor_at_policy=GOVERNOR_TEXT, governor_checked=GOVERNOR_TEXT,
                 changed=('docs/b.md', 'docs/c.md'), records=(), payload=PAYLOAD, event_id=EVENT_ID,
                 resume_text=RESUME_TEXT, contract_form=CONTRACT_FORM, manifest=(), mutate=None, detected=()):
        g = self.git = Git()
        base = {POLICY_PATH: policy_text, 'docs/specs/risk-rules-gov-aieos.md': RISK_TEXT,
                GOVERNOR_PATH: governor_at_policy, 'docs/pre-genesis/decision-matrix.md': DM_TEXT, 'docs/a.md': A_TEXT,
                RESUME_PATH: resume_text}
        self.policy = g.commit(g.tree_of(base), message='policy\n')
        self.contract = contract_form % (self.policy, A_SHA)
        files = dict(base, **{CONTRACT_PATH: self.contract})
        shown = g.tree_of(dict(dict.fromkeys(changed, 'x'), **files))
        real = g.tree_of(files)
        g.view[real] = shown
        self.evaluated = g.commit(real, parents=(self.policy,),
                                  message='work\n\nAIEOS-Task: TASK-900\n')
        g.diffs[self.evaluated] = b''.join(name.encode('utf-8') + b'\x00' for name in changed)
        log = self.append(b'', 'task.approved', {
            'contract_version': 'v1', 'contract_hash': hashlib.sha256(self.contract.encode('utf-8')).hexdigest(),
            'approval_record': 'rec-a'}, 'a1')
        lease = {'task_id': TASK, 'fencing_token': FENCE, 'expires_at': NOW + datetime.timedelta(hours=1)}
        log = self.append(log, 'task.submitted', {'commit': self.evaluated, 'compensating': False}, 's1',
                          fencing_token=FENCE, lease=lease)
        for n, record in enumerate(records, 1):
            log = self.append(log, 'record.added', record, 'r%d' % n)
        for record, record_event in manifest:
            log = self.append(log, 'record.added', copy.deepcopy(record), record_event)
        for n, record in enumerate(detected, 1):
            log = self.append(log, 'violation.detected', copy.deepcopy(record), 'v%d' % n)
        self.index = log.count(b'\n')
        self.log = self.append(log, 'decision.acceptance', copy.deepcopy(payload), event_id)
        if mutate is not None:
            self.log = mutate(self.log)
        checked = dict(base, **{GOVERNOR_PATH: governor_checked, LOG_PATH: self.log.decode('utf-8')})
        self.checked = g.commit(g.tree_of(checked), parents=(self.evaluated,), message='state\n')

    @staticmethod
    def append(log, event_type, payload, event_id, fencing_token=None, lease=None):
        r = eventlog.append(log, event_type, payload, event_id, NOW, task_id=TASK, fencing_token=fencing_token,
                            lease=lease)
        assert r.result == 'appended', (r.result, r.findings)
        return log + r.line

    def changed_line(self, change):
        """The log with the acceptance line changed by change(event)."""
        lines = self.log.split(b'\n')[:-1]
        event = json.loads(lines[self.index].decode('utf-8'))
        change(event)
        lines[self.index] = compact(event)
        return b'\n'.join(lines) + b'\n'

    def replay(self, log=None, repo=ROOT, pin=PIN):
        return decision_replay._replay_acceptance(repo, self.log if log is None else log, self.index, pin, self.checked,
                                                  self.git)


def with_manifest(noted=False):
    """The keywords of a world whose log holds the manifest record and whose decision counts it."""
    mid = MANIFEST_ID + ': not used: no commit binding'
    payload = copy.deepcopy(PAYLOAD)
    notes = (['rec-x: not used: no evidence type or gate'] if noted else []) + [mid]
    payload['uncovered'] = payload['uncovered'] + notes
    payload['record_id'] = RECORD_ID_NOTED_M if noted else RECORD_ID_M
    return {'manifest': [manifest_of(held())], 'payload': payload,
            'event_id': EVENT_ID_NOTED_M if noted else EVENT_ID_M}


OLD = PIN
NEW = hashlib.sha256(OTHER_GOVERNOR.encode('utf-8')).hexdigest()
SRC = pathlib.Path(ROOT) / 'src' / 'aieos_bootstrap'
KEY = next(iter(decision_replay.HISTORICAL_GOVERNORS))
COPY_NAME = 'aieos_bootstrap.engines.g_' + KEY
COPY_TEXT = (SRC / 'engines' / ('g_%s.py' % KEY)).read_bytes().decode('utf-8').replace('\r\n', '\n')
ENGINE_TEXT = '# a stand-in engine\n'
ENGINE_SHA = hashlib.sha256(ENGINE_TEXT.encode('utf-8')).hexdigest()
ACCEPTANCE_LINE = '{"payload":{"record_id":"a"},"seq":1,"task_id":"TASK-100","type":"decision.acceptance"}\n'
EXECUTION_LINE = '{"payload":{"record_id":"e"},"seq":2,"task_id":"TASK-100","type":"decision.execution"}\n'
NO_HASH = 'record: ruleset_version is not "governor-sha256:" and the governor pin'


class Older:
    """A stand-in older governor: it counts its calls and, with change, answers as no governor of the tree would."""

    def __init__(self, change=None):
        self.change, self.derived, self.evaluated = change, 0, 0

    def derive_inputs(self, values):
        from aieos_bootstrap import governor
        self.derived += 1
        return governor.derive_inputs(values)

    def evaluate(self, request, inputs, records):
        from aieos_bootstrap import governor
        self.evaluated += 1
        record = governor.evaluate(request, inputs, records)
        if self.change is not None:
            record.update(self.change)
        return record


class Report:
    lines = []

    def findings(self):
        return []


class Engine:
    __file__ = str(SRC / 'resume_check.py')


def clean_read(repo, args, timeout):
    out = {'config': b'core.bare\nfalse\0', 'status': b''}.get(args[0], b'a' * 40 + b'\n')
    return {'exit': 0, 'out': out, 'err': b'', 'error': None}


def older_world(**more):
    keywords = dict(with_manifest(), **more)
    return World(governor_checked=OTHER_GOVERNOR, **keywords)


def replay(world, governors, pin=NEW):
    return decision_replay._replay_acceptance(ROOT, world.log, world.index, pin, world.checked, world.git, governors)


def entry(argv, log=ACCEPTANCE_LINE + EXECUTION_LINE, copy_text=COPY_TEXT, watch=False):
    """(exit code, lines, the mock of _replay_acceptance) of main over one event log, the file reads stubbed."""
    def read_file(repo, commit, path, read=None):
        if path == decision_replay.ENGINE_PATH:
            return ({'blob': 'b', 'text': ENGINE_TEXT}, None)
        return ({'blob': 'b', 'text': copy_text if path.endswith('g_%s.py' % KEY) else log}, None)
    lines = []
    with mock.patch.object(decision_replay.base_files, 'list_paths', return_value=(['x/events.jsonl'], None)), \
            mock.patch.object(decision_replay.base_files, 'read_file', side_effect=read_file), \
            mock.patch.object(decision_replay.records, 'check_log', return_value=Report()), \
            mock.patch.object(decision_replay, '_form_findings', return_value=[]), \
            mock.patch.object(decision_replay, 'replay_detail', lambda *a, **k: ([], [])), \
            mock.patch.object(decision_replay, '_replay_acceptance', return_value=[]) as accepted:
        code = decision_replay.main(argv, read=clean_read, out=lines.append, engine=Engine(), watch=watch)
    return code, lines, accepted


def argv(*governors):
    words = [ROOT, '--governor-pin', NEW]
    for value in governors:
        words += ['--historical-governor', value]
    return words + [ENGINE_SHA]


class TheRecord(unittest.TestCase):

    def test_a_record_of_a_flagged_governor_replays_through_its_copy(self):
        """TASK-345 AC3 and AC5: the sources, the manifest check and the ruleset check take the record's hash, the present
        gate takes the pin, and derive_inputs and evaluate are the copy's: derive_inputs twice, evaluate once."""
        older = Older()
        self.assertEqual(replay(older_world(), {OLD: older}), [])
        self.assertEqual((older.derived, older.evaluated), (2, 1))

    def test_the_answer_of_the_copy_is_the_one_compared(self):
        """TASK-345 AC5: a copy that answers differently fails the record, so evaluate is not the module governor's."""
        found = replay(older_world(), {OLD: Older({'table_row': 99})})
        self.assertEqual(found, ['record: the recomputed record differs from the logged one at: table_row'])

    def test_without_the_flag_the_older_record_fails_as_before(self):
        """TASK-345 AC3: with no governors, or with another hash, the record fails with the present finding and the
        stand-in is not called."""
        other = Older()
        for governors in (None, {}, {'0' * 64: other}):
            with self.subTest(governors=governors):
                self.assertEqual(replay(older_world(), governors), [NO_HASH])
        self.assertEqual((other.derived, other.evaluated), (0, 0))

    def test_the_present_gate_is_given_the_pin_on_the_historical_path(self):
        """TASK-345 AC3: a governor at the checked commit that is not the pin fails, though it is the record's own."""
        world = World(**with_manifest())
        self.assertEqual(replay(world, {OLD: Older()}),
                         ['governor: the governor at the checked commit is not the pinned one; it is not imported'])

    def test_a_record_of_the_pin_takes_the_present_calls(self):
        """TASK-345 AC3: a flag value equal to the pin changes no call: the copy is not used and the two calls have no new
        argument."""
        from aieos_bootstrap import evaluation
        older = Older()
        world = World(**with_manifest())
        with mock.patch.object(decision_replay, '_prepare_acceptance', wraps=decision_replay._prepare_acceptance) as prepare, \
                mock.patch.object(evaluation, 'evaluate_task', wraps=evaluation.evaluate_task) as evaluate:
            self.assertEqual(replay(world, {OLD: older}, pin=OLD), [])
        self.assertEqual((older.derived, older.evaluated), (0, 0))
        self.assertEqual((len(prepare.call_args.args), prepare.call_args.kwargs), (6, {}))
        self.assertEqual(set(evaluate.call_args.kwargs), {'read', 'read_log', 'append'})

    def test_a_line_that_cannot_be_read_takes_the_present_path(self):
        """TASK-345 AC3: _older_governor gives None for a line that it cannot read."""
        for log in (b'', b'not json\n', b'[1]\n', b'{"payload":1}\n'):
            with self.subTest(log=log):
                self.assertIsNone(decision_replay._older_governor(log, 0, NEW, {OLD: Older()}))


class TheFlag(unittest.TestCase):

    def test_the_forms_of_the_flag(self):
        """TASK-345 AC2: a value that is not 64 lowercase hex, one given twice, one not in the table, and the flag with no
        --governor-pin are each a FAIL line and exit 1."""
        cases = (
            (argv('g' * 64), 'FAIL: --historical-governor is followed by 64 lowercase hex characters'),
            (argv(KEY, KEY), 'FAIL: --historical-governor is given twice for one value'),
            (argv('0' * 64), 'FAIL: --historical-governor %s is not in the historical governor table' % ('0' * 64)),
            ([ROOT, '--historical-governor', KEY, ENGINE_SHA], 'FAIL: --historical-governor is given only with --governor-pin'),
        )
        for words, line in cases:
            with self.subTest(line=line):
                code, lines, accepted = entry(words)
                self.assertEqual((code, lines), (1, [line]))

    def test_a_passing_gate_gives_the_copy_to_the_acceptance_replay(self):
        """TASK-345 AC1 and AC2: the copy reached through HISTORICAL_GOVERNORS is what the acceptance replay gets."""
        code, lines, accepted = entry(argv(KEY))
        self.assertEqual(code, 0, lines)
        governors = accepted.call_args.args[6]
        self.assertEqual({k: v.__name__ for k, v in governors.items()}, {KEY: COPY_NAME})

    def test_a_failed_gate_fails_every_acceptance_line_and_no_execution_line(self):
        """TASK-345 AC2: the finding names the governor; the acceptance replay is not run; execution lines are replayed."""
        code, lines, accepted = entry(argv(KEY), copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        want = 'historical governor %s: the copy at the checked commit does not hash to the value' % KEY[:12]
        self.assertIn('FAIL a x/events.jsonl:1: ' + want, lines)
        self.assertIn('REPLAYED e x/events.jsonl:2 ok', lines)
        self.assertNotIn('FAIL: ' + want, lines)
        accepted.assert_not_called()

    def test_a_failed_gate_that_no_line_printed_is_told_once(self):
        """TASK-345 AC2: with no acceptance line the finding is one "FAIL: " line and the exit code is 1."""
        code, lines, accepted = entry(argv(KEY), log=EXECUTION_LINE, copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        self.assertEqual(len([l for l in lines if l.startswith('FAIL: historical governor ')]), 1, lines)
        self.assertIn('failed: 1,', lines[-1])

    def test_the_command_line_load_is_watched(self):
        """TASK-345 AC2: under watch the copy is loaded by _load_watched_copy, whose finding names the governor."""
        with mock.patch.object(decision_replay, '_load_watched_copy', return_value=(None, 'MARK')) as load:
            code, lines, accepted = entry(argv(KEY), watch=True)
        self.assertEqual(code, 1, lines)
        self.assertEqual(load.call_args.args[1:3], (KEY, COPY_NAME))
        self.assertEqual(load.call_args.args[4], 'historical governor ' + KEY[:12])
        self.assertIn('FAIL a x/events.jsonl:1: MARK', lines)

    def test_a_failed_engine_gate_runs_no_governor_gate(self):
        """TASK-345 AC2: the governor gate runs only after the engine gate passed."""
        with mock.patch.object(decision_replay, '_historical_gate') as gate:
            code, lines, accepted = entry([ROOT, '--governor-pin', NEW, '--historical-governor', KEY])
        self.assertEqual(code, 1, lines)
        gate.assert_not_called()

    def test_a_flag_value_equal_to_the_pin_is_gated_and_loaded(self):
        """TASK-345 AC3: a flag value equal to --governor-pin is not dropped: its copy must pass the gate, and is loaded."""
        words = [ROOT, '--governor-pin', KEY, '--historical-governor', KEY, ENGINE_SHA]
        code, lines, accepted = entry(words)
        self.assertEqual(code, 0, lines)
        self.assertEqual({k: v.__name__ for k, v in accepted.call_args.args[6].items()}, {KEY: COPY_NAME})
        code, lines, accepted = entry(words, copy_text=COPY_TEXT + '#\n')
        self.assertEqual(code, 1, lines)
        self.assertTrue(any(l.startswith('FAIL a x/events.jsonl:1: historical governor ') for l in lines), lines)
        accepted.assert_not_called()

    def test_the_watched_load_of_an_engine_copy_is_named_as_before(self):
        """TASK-345 AC2: for --historical-engine the watched load still names the copy with the fixed words of its findings."""
        value = next(iter(decision_replay.HISTORICAL))
        with mock.patch.object(decision_replay.base_files, 'read_file', return_value=({'text': 'x'}, None)), \
                mock.patch.object(decision_replay, '_sha', return_value=value), \
                mock.patch.object(decision_replay, '_load_watched_copy', return_value=(None, 'MARK')) as load:
            found = decision_replay._historical_gate(ROOT, 'a' * 40, [value], None, True)
        self.assertEqual(found, ({}, ['MARK']))
        self.assertEqual(load.call_args.args[4], 'historical engine')


class TheSources(unittest.TestCase):

    def test_only_the_replay_passes_gov_and_it_assigns_no_attribute(self):
        """TASK-345 AC4: over src, only decision_replay.py gives evaluate_task a gov argument (by name or by a ** mapping),
        and it assigns no attribute of evaluation or governor."""
        passing = set()
        for path in sorted((SRC.parent).rglob('*.py')):
            tree = ast.parse(path.read_bytes().decode('utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and ast.unparse(node.func).split('.')[-1] == 'evaluate_task':
                    self.assertLess(len(node.args), 12, path.name)
                    if any(k.arg in (None, 'gov') for k in node.keywords):
                        passing.add(path.name)
                if path.name == 'decision_replay.py' and isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store):
                    self.assertNotIn(ast.unparse(node.value), ('evaluation', 'governor'))
        self.assertEqual(passing, {'decision_replay.py'})

    def test_the_docstrings_name_the_loader(self):
        """TASK-345 AC4 and AC7: evaluation says who passes gov; decision_replay states the flag, the older governors and
        the limits."""
        from aieos_bootstrap import evaluation
        self.assertIn('only decision_replay.py passes it', ' '.join(evaluation.evaluate_task.__doc__.split()))
        doc = ' '.join(decision_replay.__doc__.split())
        for words in ('--historical-governor <sha256>', 'every other module is the checked tree\'s',
                      'decision_replay_texts takes no copy', 'The CI gives no --historical-governor'):
            with self.subTest(words=words):
                self.assertIn(words, doc)
        self.assertTrue(any('--historical-governor' in limit for limit in decision_replay.LIMITS))


class TheCopiedFixture(unittest.TestCase):

    def test_the_copied_fixture_is_the_text_of_the_acceptance_module(self):
        """TASK-345 AC5: the World of these tests is, text for text, the one of test_decision_replay_acceptance."""
        here = pathlib.Path(__file__).resolve()
        mine, theirs = (path.read_bytes().decode('utf-8').replace('\r\n', '\n')
                        for path in (here, here.with_name('test_decision_replay_acceptance.py')))
        mine = mine.split('\nROOT = ', 1)[1].split('\n\n\nOLD = PIN\n', 1)[0]
        theirs = theirs.split('\nROOT = ', 1)[1].split('\n\n\nclass TheFixture(', 1)[0]
        self.assertIn('\nclass World:\n', mine)
        self.assertEqual(mine, theirs)


if __name__ == '__main__':
    unittest.main()
