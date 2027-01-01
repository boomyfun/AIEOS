"""Unit tests of launcher.run_task and of the command run of cli.py (task TASK-098; specification 7 section 3 :30,
specification 1 section 12, specification 2 sections 3 and 5.1). run_task's callees (read, read_log, read_base,
write_contract, append) are stand-ins given as keyword arguments, over event logs built in memory with
eventlog.append, the append stand-in bound to writer.append_event's signature; the command is run by
mock.patch.object of launcher.run_task, restored after each test. No test writes a file, runs Git or starts a
process; the only files read are the package's own launcher.py and cli.py and this file, with pathlib's read_bytes,
for the ast checks, and this repository's risk rules, read likewise by the tests of the kept files; the root is a
literal Windows path that names no folder (L-0032), but for the trace tests of task TASK-163, whose root is this
repository's folder, since base_files takes only an existing one (their Git objects are in memory). Stand-in defaults are
sentinels, never a value a case passes (L-0033). Each test names its criteria in its own docstring."""

import ast
import datetime
import hashlib
import inspect
import json
import pathlib
import unittest
from collections import OrderedDict
from unittest import mock

from aieos_bootstrap import (ac_coverage, base_files, base_inputs, cli, concept_form, evaluation_sources, eventlog,
                             gitread, launcher, project_rules,
                             records, resume_check, scope_drift, scope_reconcile, task_contract, writer)

REAL_APPEND_EVENT = writer.append_event
APPEND_SIGNATURE = inspect.signature(REAL_APPEND_EVENT)
HERE = pathlib.Path(__file__).resolve()
SRC = HERE.parents[2] / 'src' / 'aieos_bootstrap'
ROOT = 'C:/run-root-98'
NOW = datetime.datetime(2026, 10, 29, 9, 0, 0, tzinfo=datetime.timezone.utc)
TASK = 'TASK-7'
OTHER = 'TASK-1'
HEAD = 'c' * 40
INTENT = 'Add a made-up page to the docs.'
CLASS = 'decision_agent'
WHO = 'D-1'
NAME = 'A made-up person'
GOOD = object()
KEYS = ('task', 'contract_version', 'task_type', 'objective', 'traces_to', 'input_state', 'write_set', 'read_set',
        'forbidden', 'constitution', 'acceptance_criteria', 'capabilities', 'risk', 'autonomy', 'verification_plan',
        'exit_conditions', 'owner_kept_act')
POLICY = ('# A made-up policy\n\n## 3. The rules\n\n```yaml\nrisk_rules:\n'
          '  - match: { paths: ["docs/**", "*.md"] }\n    risk: low\n'
          '  - match: { paths: ["src/**", "tests/**"] }\n    risk: medium\n'
          '  - match: { paths: ["AIEOS-concept.md", "docs/specs/**", ".github/**"] }\n    risk: critical\n'
          '```\n')
NO_BLOCK = '# A made-up policy with no rules section\n'
EMPTY_RULES = '## 3. The rules\n\n```yaml\nrisk_rules:\n```\n'
BAD_CLASS = '## 3. The rules\n\n```yaml\nrisk_rules:\n  - match: { paths: ["docs/**"] }\n    risk: unknown\n```\n'
TAIL = [
    'capabilities:',
    '  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}',
    '  shell: {allow: []}',
    '  network: {allow: []}',
    '  git: {allow: [commit], forbid: [push, "push --force", rebase, "reset --hard", tag]}',
    '  secrets: deny',
    '  external_side_effects: deny',
]


def head_lines(task, kind, objective, head, paths):
    return ['task: ' + task, 'contract_version: v1', 'task_type: ' + kind, 'objective: >-'] + objective + [
        'traces_to: []', 'input_state:', '  base_commit: ' + head, '  depends_on: []', '  intent_versions: {}',
        'write_set:', '  paths:'] + ['    - ' + p for p in paths] + [
        'read_set:', '  paths: []', '  interfaces: []', '  schemas: []', 'forbidden:', '  - .aieos/**',
        'constitution: []', 'acceptance_criteria:']


def expected_single(task=TASK, head=HEAD, intent_id='INT-001', paths=('docs/a.md',)):
    """The single task's template (t1), written out line by line."""
    lines = head_lines(task, 'implementation',
                       ['  Make the change that intent %s states, within the write set.' % intent_id], head, paths)
    lines += [
        '  - AC1: >-',
        '      The change does what intent %s states, within the write set.' % intent_id,
        '  - AC2: >-',
        '      No other path is changed.',
    ] + TAIL + [
        'risk: low',
        'autonomy:',
        '  max_level: L1',
        '  budgets: {tokens: 400k, wall_time: 2h, retries: 1, human_attention: 0m}',
        'verification_plan:',
        '  - {gate: G0, check: scope}',
        '  - {gate: G1, check: build}',
        '  - {gate: G2, check: lint}',
        '  - {gate: G3, check: constitution, args: [AC1, AC2]}',
        'exit_conditions:',
        '  success: the change is made within the write set and nothing else changed',
        '  escalate: [needs_out_of_scope_change, needs_owner_act]',
        'owner_kept_act: true',
    ]
    return ''.join(line + '\n' for line in lines)


def proposals(intent_id='INT-001'):
    return ['docs/proposals/%s-concept.md' % intent_id]


def expected_drafting(task=TASK, head=HEAD, intent_id='INT-001'):
    """The drafting task's template (t2), line by line but for its criteria, concept_form.CRITERIA filled in: of them
    test_concept_form.py holds the form, the rules and a bound, and no test the whole text (TASK-378)."""
    objective = ['  Write the concept of intent %s: one text in plain words that the person who asked can read and '
                 'correct,' % intent_id,
                 '  proposing only and changing nothing else.']
    lines = head_lines(task, 'drafting', objective, head, proposals(intent_id))
    lines += (concept_form.CRITERIA % {'intent': intent_id, 'number': intent_id[4:]}).splitlines() + TAIL + [
        'risk: critical',
        'autonomy:',
        '  max_level: L1',
        '  budgets: {tokens: 400k, wall_time: 2h, retries: 1, human_attention: 0m}',
        'verification_plan:',
        '  - {gate: G0, check: scope}',
        '  - {gate: G3, check: constitution, args: [AC1, AC2, AC3, AC4]}',
        'exit_conditions:',
        '  success: the concept present and nothing else changed',
        '  escalate: [needs_out_of_scope_change, needs_owner_act]',
        'owner_kept_act: true',
    ]
    return ''.join(line + '\n' for line in lines)


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def record_id_of(source_class=CLASS, intent=INTENT):
    return 'intent/' + digest('\n'.join(('intent', source_class, intent)))


def claim_event_of(record_id):
    return digest('\n'.join(('run-event', 'record.added', record_id)))


def drafted_event_of(task, h):
    return digest('\n'.join(('run-event', 'task.drafted', task, h)))


def who_of(source_class):
    return WHO if source_class == 'decision_agent' else NAME


def recorder_of(source_class=CLASS):
    """The claim's recorder in approval_act's two forms (r3)."""
    if source_class == 'decision_agent':
        return 'decided by: decision agent (A41, A51), decision %s, through aieos cli run' % WHO
    return '%s, as stated to aieos cli run (not checked)' % NAME


def record_of(intent_id='INT-001', source_class=CLASS, intent=INTENT):
    r = {'record_id': record_id_of(source_class, intent), 'fact_kind': 'claim', 'source_class': source_class,
         'recorder': recorder_of(source_class), 'subject': intent_id, 'evidence_type': 'intent', 'text': intent}
    if source_class == 'decision_agent':
        r['decision_ref'] = WHO
    return r


GOLDEN_RUN_CONTRACT = '\n'.join((
    'task: TASK-7', 'contract_version: v1', 'task_type: implementation', 'objective: >-',
    '  Make the change that intent INT-001 states, within the write set.', 'traces_to: []', 'input_state:',
    '  base_commit: cccccccccccccccccccccccccccccccccccccccc', '  depends_on: []', '  intent_versions: {}',
    'write_set:', '  paths:', '    - docs/a.md', 'read_set:', '  paths: []', '  interfaces: []',
    '  schemas: []', 'forbidden:', '  - .aieos/**', 'constitution: []', 'acceptance_criteria:', '  - AC1: >-',
    '      The change does what intent INT-001 states, within the write set.', '  - AC2: >-',
    '      No other path is changed.', 'capabilities:',
    '  filesystem: {read: [the repository at base_commit], write: [the write_set paths]}',
    '  shell: {allow: []}', '  network: {allow: []}',
    '  git: {allow: [commit], forbid: [push, "push --force", rebase, "reset --hard", tag]}',
    '  secrets: deny', '  external_side_effects: deny', 'risk: low', 'autonomy:', '  max_level: L1',
    '  budgets: {tokens: 400k, wall_time: 2h, retries: 1, human_attention: 0m}', 'verification_plan:',
    '  - {gate: G0, check: scope}', '  - {gate: G1, check: build}', '  - {gate: G2, check: lint}',
    '  - {gate: G3, check: constitution, args: [AC1, AC2]}',
    'exit_conditions:', '  success: the change is made within the write set and nothing else changed',
    '  escalate: [needs_out_of_scope_change, needs_owner_act]', 'owner_kept_act: true')) + '\n'
PATH = '.aieos/tasks/%s.yaml' % TASK
H1 = digest(expected_single())
H2 = digest(expected_drafting())
RID = record_id_of()
CEID = claim_event_of(RID)
CLAIM_STUCK = "append: the contract %s (%s) is written, the intent's claim is not" % (PATH, H1)
DRAFTED_STUCK = 'append: the contract %s (%s) is written, the task.drafted is not' % (PATH, H1)


class Log:
    """An event log kept as bytes; every line is decided by eventlog.append."""

    def __init__(self):
        self.data = b''
        self.n = 0

    def add(self, event_type, payload, task_id=OTHER):
        self.n += 1
        r = eventlog.append(self.data, event_type, payload, 'ev-%d' % self.n, NOW, task_id=task_id)
        if r.result != 'appended':
            raise ValueError(r.findings)
        self.data += r.line
        return self

    def drafted(self, task_id=OTHER):
        return self.add('task.drafted', {'contract_version': 'v1', 'contract_hash': 'a' * 64}, task_id)

    def claim(self, intent_id, source_class=CLASS, intent=INTENT):
        return self.add('record.added', record_of(intent_id, source_class, intent), None)


def with_duplicate(data):
    """The log with its last line repeated as an ignored duplicate (the same event, the next seq)."""
    obj = json.loads(data.splitlines()[-1].decode('ascii'))
    obj['seq'] += 1
    return data + (json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True) + '\n').encode('ascii')


class World:
    """The callees of run_task as stand-ins: read gives HEAD, read_log the log bytes, read_base the policy,
    write_contract "done" with the task's path, append decides with eventlog.append over the log and keeps the
    line."""

    def __init__(self, log=None, read=GOOD, base=GOOD, write=GOOD, refuse=(), raise_on=()):
        self.data = (Log().drafted() if log is None else log).data
        self.read_answer = {'exit': 0, 'out': (HEAD + '\n').encode('ascii'), 'err': b'', 'error': None} \
            if read is GOOD else read
        self.base_answer = {'policy_blob': 'b' * 40, 'policy': POLICY, 'workflow_blob': 'd' * 40,
                            'workflow': 'made-up'} if base is GOOD else base
        self.write_answer = write
        self.refuse = refuse
        self.raise_on = raise_on
        self.calls = []

    def names(self):
        return [c[0] for c in self.calls]

    def read(self, repo, args, timeout):
        self.calls.append(('read', repo, tuple(args)))
        if 'read' in self.raise_on:
            raise OSError('read')
        return self.read_answer

    def read_log(self, root):
        self.calls.append(('read_log', root))
        if 'read_log' in self.raise_on:
            raise OSError('read_log')
        return self.data

    def read_base(self, repo, parent, read):
        self.calls.append(('read_base', repo, parent, read))
        if 'read_base' in self.raise_on:
            raise OSError('read_base')
        return self.base_answer

    def write_contract(self, root, task_id, text):
        self.calls.append(('write_contract', root, task_id, text))
        if 'write_contract' in self.raise_on:
            raise OSError('write_contract')
        if self.write_answer is GOOD:
            return writer.StoreResult('done', value='.aieos/tasks/%s.yaml' % task_id)
        return self.write_answer

    def append(self, *args, **kwargs):
        a = APPEND_SIGNATURE.bind(*args, **kwargs).arguments
        first = next(iter(a.values()))
        self.calls.append(('append', first, a['event_type'], a['payload'], a['event_id'], a['appended_at'],
                           a['recorder'], a.get('task_id'), a.get('fencing_token')))
        if a['event_type'] in self.raise_on:
            raise OSError('append')
        if a['event_type'] in self.refuse:
            return writer.WriteResult(eventlog.AppendResult('refused', 'event', findings=('stand-in refusal',)))
        r = eventlog.append(self.data, a['event_type'], a['payload'], a['event_id'], a['appended_at'],
                            task_id=a.get('task_id'), recorder=a['recorder'])
        if r.result == 'appended':
            self.data += r.line
        return writer.WriteResult(r)

    def kw(self):
        return {'read': self.read, 'read_log': self.read_log, 'read_base': self.read_base,
                'write_contract': self.write_contract, 'append': self.append}


class Clock:
    def __init__(self):
        self.calls = 0

    def __call__(self):
        self.calls += 1
        return NOW


def go(world, write=('docs/a.md',), task=TASK, intent=INTENT, source_class=CLASS, who=GOOD, clock=None, **over):
    kw = world.kw()
    kw.update(over)
    who = who_of(source_class) if who is GOOD else who
    return launcher.run_task(ROOT, task, intent, source_class, who, write, clock or (lambda: NOW), **kw)


def written(world):
    return [c for c in world.calls if c[0] == 'write_contract']


class TASK098AC1Runs(unittest.TestCase):
    def test_the_single_path(self):
        """TASK-098 AC1: for a write set classed low, one clock read, one _head read, one read_log, one read_base, one
        write_contract with (root, task, text), the claim's append (no task_id, no fencing token) and the task.drafted
        append, in that order; "done" with kind single, risk low and every value as the header states."""
        w = World()
        clock = Clock()
        out = go(w, clock=clock)
        self.assertEqual(clock.calls, 1)
        self.assertEqual(w.names(), ['read', 'read_log', 'read_base', 'write_contract', 'append', 'append'])
        self.assertEqual(w.calls[0], ('read', ROOT, tuple(launcher.HEAD_ARGS)))
        self.assertEqual(w.calls[1], ('read_log', ROOT))
        self.assertEqual(w.calls[2], ('read_base', ROOT, HEAD, w.read))
        self.assertEqual(w.calls[3], ('write_contract', ROOT, TASK, expected_single()))
        self.assertEqual(w.calls[4], ('append', ROOT, 'record.added', record_of(), CEID, NOW, recorder_of(), None,
                                      None))
        deid = drafted_event_of(TASK, H1)
        self.assertEqual(w.calls[5], ('append', ROOT, 'task.drafted', {'contract_version': 'v1', 'contract_hash': H1},
                                      deid, NOW, 'aieos cli run', TASK, None))
        self.assertEqual(out, {'result': 'done', 'reason': None, 'findings': [], 'intent_id': 'INT-001',
                               'claim_id': RID, 'kind': 'single', 'risk': 'low', 'path': PATH, 'contract_hash': H1,
                               'event_ids': [CEID, deid], 'appends': ['appended', 'appended']})
        self.assertEqual(tuple(out), launcher.RUN_KEYS)

    def test_the_drafting_kinds(self):
        """TASK-098 AC1: no write set (no read_base call), a class other than low, a path no rule matches, and one low
        path beside one no rule matches each give kind drafting with the drafting template and the class finding."""
        for write, risk, found in (((), None, []), (('src/x.py',), 'medium', []),
                                   (('other/file.txt',), None, ['class: other/file.txt matches no rule']),
                                   (('docs/a.md', 'other/file.txt'), None,
                                    ['class: other/file.txt matches no rule'])):
            w = World()
            out = go(w, write=write)
            self.assertEqual((out['result'], out['kind'], out['risk'], out['findings']), ('done', 'drafting', risk,
                                                                                         found), write)
            self.assertEqual('read_base' in w.names(), bool(write), write)
            self.assertEqual(written(w)[0][3], expected_drafting(), write)
            self.assertEqual(out['contract_hash'], H2)
            self.assertEqual(out['event_ids'], [CEID, drafted_event_of(TASK, H2)])

    def test_the_texts_are_the_templates(self):
        """TASK-098 AC1: the single text is t1 filled with the task, the head, the intent id and the write set in its
        order, and the drafting text t2 filled with the task, the head and the intent id, each line equal to the
        literal expected text."""
        read = {'exit': 0, 'out': ('d' * 40 + '\n').encode('ascii'), 'err': b'', 'error': None}
        w = World(read=read)
        out = go(w, write=('docs/b.md', 'README.md', 'docs/a.md'), task='TASK-123')
        self.assertEqual(out['result'], 'done', out)
        text = written(w)[0][3]
        want = expected_single('TASK-123', 'd' * 40, 'INT-001', ('docs/b.md', 'README.md', 'docs/a.md'))
        self.assertEqual(text.splitlines(), want.splitlines())
        self.assertEqual(text, want)
        w = World(log=Log().claim('INT-004', intent='another made-up intent'), read=read)
        out = go(w, write=('src/x.py',), task='TASK-123')
        self.assertEqual(out['intent_id'], 'INT-005')
        self.assertEqual(written(w)[0][3], expected_drafting('TASK-123', 'd' * 40, 'INT-005'))

    def test_the_texts_parse(self):
        """TASK-098 AC1 (amended by TASK-129 AC2 and AC3): both texts parse by task_contract.parse_contract with no
        finding and by base_inputs' contract parser with every CONTRACT_NEEDS key; their keys are TASK-097's in order;
        owner_kept_act true; t1 risk low with its G1, G2 and G3 gates (the G2 lint gate once and without args), t2
        risk critical with G0 and its G3 gate over AC1 to AC4; ac_coverage.check gives no finding for either; forbidden
        the project-state directory; push forbidden."""
        for text, paths, risk, gates in (
                (expected_single(), ['docs/a.md'], 'risk: low',
                 ['  - {gate: G1, check: build}', '  - {gate: G2, check: lint}',
                  '  - {gate: G3, check: constitution, args: [AC1, AC2]}']),
                (expected_drafting(), proposals(), 'risk: critical',
                 ['  - {gate: G3, check: constitution, args: [AC1, AC2, AC3, AC4]}'])):
            parsed = task_contract.parse_contract(text, TASK)
            self.assertEqual((parsed['result'], parsed['reason'], parsed['findings']), ('read', None, []), parsed)
            self.assertEqual((parsed['task'], parsed['base_commit']), (TASK, HEAD))
            self.assertEqual(parsed['write_set'], paths)
            self.assertEqual(parsed['forbidden'], [writer.STATE_DIR + '/**'])
            mapping = base_inputs._parse_contract_text(text)
            for key in base_inputs.CONTRACT_NEEDS:
                self.assertIn(key, mapping)
            self.assertEqual(tuple(line.split(':', 1)[0] for line in text.splitlines() if line[:1].isalpha()), KEYS)
            lines = text.splitlines()
            self.assertIn('owner_kept_act: true', lines)
            self.assertIn(risk, lines)
            for gate in gates:
                self.assertIn(gate, lines)
            self.assertEqual(ac_coverage.check(mapping), [])
            plan = mapping['verification_plan']
            if risk == 'risk: critical':
                self.assertEqual([(g['gate'], g['check']) for g in plan], [('G0', 'scope'), ('G3', 'constitution')])
            else:
                self.assertEqual([g['gate'] for g in plan], ['G0', 'G1', 'G2', 'G3'])
                self.assertEqual([g for g in plan if g['gate'] == 'G2'], [{'gate': 'G2', 'check': 'lint'}])
            self.assertIn('  git: {allow: [commit], forbid: [push, "push --force", rebase, "reset --hard", tag]}',
                          lines)

    def test_the_claim(self):
        """TASK-098 AC1: the claim's record, record_id and event id are the header's; check_record gives no finding;
        the task.drafted payload passes its check; the log after the run passes records.check_log."""
        w = World()
        self.assertEqual(go(w)['result'], 'done')
        record = w.calls[4][3]
        self.assertEqual(record, record_of())
        self.assertEqual(record['record_id'], 'intent/' + digest('intent\n%s\n%s' % (CLASS, INTENT)))
        self.assertEqual(records.check_record(record), [])
        self.assertEqual(records.check_payload('task.drafted', w.calls[5][3]), [])
        report = records.check_log(w.data)
        self.assertEqual(report.findings(), [])
        events = [line.event for line in report.lines]
        self.assertEqual((events[-2]['type'], events[-2].get('task_id'), events[-2]['event_id']),
                         ('record.added', None, CEID))
        self.assertEqual((events[-1]['type'], events[-1]['task_id']), ('task.drafted', TASK))

    def test_both_classes(self):
        """TASK-098 AC1 (r3): for decision_agent the claim's record carries decision_ref who and the recorder "decided
        by: decision agent (A41, A51), decision <who>, through aieos cli run"; for human_authority no decision_ref and
        the recorder "<who>, as stated to aieos cli run (not checked)"; the claim's append passes the record's
        recorder, task.drafted RUN_RECORDER; who does not enter the record_id; check_record and check_log pass."""
        for source_class in ('decision_agent', 'human_authority'):
            w = World()
            out = go(w, source_class=source_class)
            self.assertEqual(out['result'], 'done', out)
            claim, drafted = [c for c in w.calls if c[0] == 'append']
            self.assertEqual(claim[3], record_of(source_class=source_class))
            self.assertEqual('decision_ref' in claim[3], source_class == 'decision_agent')
            self.assertEqual((claim[6], drafted[6]), (recorder_of(source_class), 'aieos cli run'))
            self.assertEqual(claim[3]['record_id'], record_id_of(source_class))
            self.assertEqual(records.check_record(claim[3]), [])
            self.assertEqual(records.check_log(w.data).findings(), [])
        a = go(World(), who='D-2')
        self.assertEqual(a['claim_id'], RID)

    def test_the_intent_ids(self):
        """TASK-098 AC1: a first intent is INT-001, a second INT-002; the same intent under the same class reuses
        INT-001 (its claim a duplicate); under the other class it is a new id."""
        w = World()
        self.assertEqual(go(w)['intent_id'], 'INT-001')
        out = go(w, task='TASK-8', intent='another made-up intent')
        self.assertEqual(out['intent_id'], 'INT-002')
        out = go(w, task='TASK-9')
        self.assertEqual((out['result'], out['intent_id'], out['appends']), ('done', 'INT-001',
                                                                             ['duplicate', 'appended']))
        out = go(w, task='TASK-10', source_class='human_authority')
        self.assertEqual((out['intent_id'], out['claim_id']), ('INT-003', record_id_of('human_authority')))
        self.assertEqual(records.check_log(w.data).findings(), [])

    def test_callees_default_at_call_time(self):
        """TASK-098 AC1: with no callee given, gitread.run, writer.read_log, scope_reconcile.read_base,
        writer.write_contract and writer.append_event, patched after import, are the ones called; scope_reconcile's
        only when project_rules.read, asked first (TASK-383), finds no rules of the project's own."""
        w = World()
        own = mock.Mock(return_value=project_rules.rules_text(''))
        with mock.patch.object(project_rules, 'read', own), mock.patch.object(gitread, 'run', w.read), \
                mock.patch.object(writer, 'read_log', w.read_log), \
                mock.patch.object(scope_reconcile, 'read_base', w.read_base), \
                mock.patch.object(writer, 'write_contract', w.write_contract), \
                mock.patch.object(writer, 'append_event', w.append):
            out = launcher.run_task(ROOT, TASK, INTENT, CLASS, WHO, ('docs/a.md',), lambda: NOW)
        self.assertEqual(out['result'], 'done', out)
        self.assertEqual(w.names(), ['read', 'read_log', 'read_base', 'write_contract', 'append', 'append'])
        self.assertEqual(own.call_args_list, [mock.call(ROOT, HEAD, w.read)])

    def test_the_constants(self):
        """TASK-098 AC1: RUN_KEYS, RUN_REASONS, RUN_KINDS and RUN_RECORDER are the header's; a done answer and a
        refused one have exactly RUN_KEYS."""
        self.assertEqual(launcher.RUN_KEYS, ('result', 'reason', 'findings', 'intent_id', 'claim_id', 'kind', 'risk',
                                             'path', 'contract_hash', 'event_ids', 'appends'))
        self.assertEqual(launcher.RUN_REASONS, ('argument', 'clock', 'head', 'log', 'exists', 'intent', 'trace',
                                                'layout', 'write', 'append'))
        self.assertEqual(launcher.RUN_KINDS, ('single', 'drafting'))
        self.assertEqual(launcher.RUN_RECORDER, 'aieos cli run')
        for out in (go(World()), go(World(), task='x')):
            self.assertEqual(tuple(out), launcher.RUN_KEYS)


class TASK098AC2Refusals(unittest.TestCase):
    def refused(self, out, reason):
        self.assertEqual((out['result'], out['reason']), ('refused', reason), out)
        return out['findings']

    def test_wrong_arguments(self):
        """TASK-098 AC2: each wrong task, intent, write set, source class, who (r3: approval_act's forms), clock, callee
        or root gives "argument" with nothing called."""
        cases = [dict(task='task-7'), dict(task=7), dict(task='TASK-'), dict(intent=''), dict(intent='x' * 2001),
                 dict(intent='a\nb'), dict(intent='a\rb'), dict(intent=3), dict(source_class='owner'),
                 dict(source_class=None), dict(clock=5), dict(read='run'), dict(read_log=5), dict(read_base='x'),
                 dict(write_contract='x'), dict(append=5), dict(write='docs/a.md'), dict(write=None),
                 dict(write=['d/%d.md' % i for i in range(51)]), dict(write=('docs/a.md', 'docs/a.md')),
                 dict(who='d-1'), dict(who='D-'), dict(who='D-1 '), dict(who=None), dict(who=3), dict(who=NAME),
                 dict(source_class='human_authority', who='the owner'),
                 dict(source_class='human_authority', who='a\nb'), dict(source_class='human_authority', who=''),
                 dict(source_class='human_authority', who='x' * 201), dict(source_class='human_authority', who=None)]
        for path in ('*', 'docs/*.md', 'docs/', 'a//b', '.', './x', 'a/./b', '-', '..', 'a/../b', 'docs/specs./x.md',
                     'docs/a.md ', '/abs', '', '.aieos', '.aieos/x', '.AIEOS/x', '.Aieos/tasks/x.yaml', 3, None):
            cases.append(dict(write=('docs/a.md', path)))
        for case in cases:
            w = World()
            self.refused(go(w, **case), 'argument')
            self.assertEqual(w.calls, [], case)
        for root in ('relative/root', None, 3, ''):
            w = World()
            self.refused(launcher.run_task(root, TASK, INTENT, CLASS, WHO, (), lambda: NOW, **w.kw()), 'argument')
            self.assertEqual(w.calls, [], root)
        self.assertEqual(go(World(), write=['d/%d.md' % i for i in range(50)])['result'], 'done')
        self.assertEqual(go(World(), intent='x' * 2000)['result'], 'done')

    def test_the_clock(self):
        """TASK-098 AC2: a raising clock, a naive time and a time with a fraction of a second give "clock" with
        nothing else called."""
        def raising():
            raise RuntimeError('clock')
        for clock in (raising, lambda: NOW.replace(tzinfo=None), lambda: NOW.replace(microsecond=5), lambda: 'now'):
            w = World()
            self.refused(go(w, clock=clock), 'clock')
            self.assertEqual(w.calls, [])

    def test_the_head(self):
        """TASK-098 AC2: _head's findings, a raising read and a head that is not 40 lowercase hex give "head", with
        no read_log call and nothing written."""
        for answer in ({'exit': 1, 'out': b'', 'err': b'', 'error': None}, {'exit': 0, 'out': b'xyz\n', 'error': None},
                       None, {'exit': 0, 'out': ('C' * 40 + '\n').encode('ascii'), 'err': b'', 'error': None},
                       {'exit': 0, 'out': ('c' * 39 + '\n').encode('ascii'), 'err': b'', 'error': None}):
            w = World(read=answer)
            self.refused(go(w), 'head')
            self.assertEqual(w.names(), ['read'])
        w = World(raise_on=('read',))
        self.assertIn('head: a step raised OSError', self.refused(go(w), 'head'))

    def test_the_log(self):
        """TASK-098 AC2: a raising read_log, an answer that is not bytes and a log records.check_log refuses give
        "log", with nothing read at the base, written or appended."""
        w = World(raise_on=('read_log',))
        self.assertIn('log: a step raised OSError', self.refused(go(w), 'log'))
        for data in ('text', None, bytearray(b''), b'not json\n'):
            w = World()
            w.data = data
            self.refused(go(w), 'log')
            self.assertEqual(w.names(), ['read', 'read_log'])

    def test_the_task_already_in_the_log(self):
        """TASK-098 AC2: a log holding any event of the task, a duplicate line included, gives "exists" with nothing
        read at the base, written or appended; a log of other tasks only, or an empty one, is done."""
        dup = Log().drafted(task_id=TASK)
        dup.data = with_duplicate(dup.data)
        for log in (Log().drafted(task_id=TASK), Log().drafted().drafted(task_id=TASK).drafted(), dup):
            w = World(log=log)
            self.assertEqual(self.refused(go(w), 'exists'), ['exists: %s has events in the log' % TASK])
            self.assertEqual(w.names(), ['read', 'read_log'])
        for log in (Log(), Log().drafted().drafted(task_id='TASK-70'), Log().claim('INT-001')):
            self.assertEqual(go(World(log=log))['result'], 'done')

    def test_the_class_fails_closed(self):
        """TASK-098 AC2: read_base raising, a base out of form, a policy with no rules block, empty rules, a rule with
        no valid class and a raising path_class each give kind drafting, no class and the header's "class:" finding,
        never a refusal."""
        cases = [(World(raise_on=('read_base',)), 'class: the policy at the base was not read (OSError)'),
                 (World(base=None), 'class: a step raised TypeError'),
                 (World(base={'policy': NO_BLOCK}), "class: the policy's rules are not in form"),
                 (World(base={'policy': EMPTY_RULES}), "class: the policy's rules are not in form"),
                 (World(base={'policy': BAD_CLASS}), "class: the policy's rules are not in form")]
        for w, found in cases:
            out = go(w)
            self.assertEqual((out['result'], out['kind'], out['risk'], out['findings']), ('done', 'drafting', None,
                                                                                         [found]), found)
            self.assertEqual(written(w)[0][3], expected_drafting())
        with mock.patch.object(scope_drift, 'path_class', mock.Mock(side_effect=RuntimeError('x'))):
            out = go(World())
        self.assertEqual((out['result'], out['kind'], out['risk'], out['findings']),
                         ('done', 'drafting', None, ['class: a step raised RuntimeError']))

    def test_the_case_of_a_path(self):
        """TASK-098 AC2: "DOCS/specs/x.md", ".GITHUB/workflows/x.md" and "AIEOS-CONCEPT.md", low in their own form,
        are classed critical by their lowercased forms, so the kind is drafting; "Docs/a.md" stays low."""
        for path in ('DOCS/specs/x.md', '.GITHUB/workflows/x.md', 'AIEOS-CONCEPT.md'):
            self.assertEqual(scope_drift.path_class(scope_reconcile.rules_from_policy(POLICY), path), 'low', path)
            out = go(World(), write=(path,))
            self.assertEqual((out['result'], out['kind'], out['risk'], out['findings']),
                             ('done', 'drafting', 'critical', []), path)
        out = go(World(), write=('Docs/a.md',))
        self.assertEqual((out['kind'], out['risk']), ('single', 'low'))

    def test_the_write_refusals(self):
        """TASK-098 AC2: write_contract "refused" "exists" or "layout" pass through with their findings; any other
        refusal, a done with another path, an answer out of form and a raise give "write"; none appends."""
        for answer, reason, found in (
                (writer.StoreResult('refused', 'exists', ['exists: the contract file is not empty']), 'exists',
                 ['exists: the contract file is not empty']),
                (writer.StoreResult('refused', 'layout', ['layout: x']), 'layout', ['layout: x']),
                (writer.StoreResult('refused', 'link', ['link: y']), 'write',
                 ['write: write_contract gave refused link']),
                (writer.StoreResult('refused', 'unwritable', ['unwritable: OSError']), 'write', None),
                (writer.StoreResult('done', value='.aieos/tasks/TASK-8.yaml'), 'write', None),
                (writer.StoreResult('done'), 'write', None),
                ('done', 'write', ['write: write_contract gave an answer that is not a StoreResult']),
                (None, 'write', None)):
            w = World(write=answer)
            out = go(w)
            got = self.refused(out, reason)
            if found is not None:
                self.assertEqual(got, found)
            self.assertNotIn('append', w.names())
            self.assertEqual((out['path'], out['contract_hash'], out['event_ids'], out['appends']),
                             (None, None, [], []))
            self.assertEqual((out['intent_id'], out['kind'], out['risk']), ('INT-001', 'single', 'low'))
        w = World(raise_on=('write_contract',))
        self.assertEqual(self.refused(go(w), 'write'), ['write: a step raised OSError'])
        self.assertNotIn('append', w.names())

    def test_the_claim_append_refusals(self):
        """TASK-098 AC2: the claim's append refused, raising or answering out of form gives "append" with the exact
        findings naming the written contract, and no task.drafted append."""
        for world, first in ((World(refuse=('record.added',)), 'append: record.added: refused event'),
                             (World(raise_on=('record.added',)), 'append: record.added: a step raised OSError')):
            out = go(world)
            self.assertEqual(self.refused(out, 'append'), [first, CLAIM_STUCK])
            self.assertEqual(world.names().count('append'), 1)
            self.assertEqual((out['path'], out['contract_hash'], out['event_ids'], out['appends']),
                             (PATH, H1, [], []))
        out = go(World(), append=lambda *a, **k: 'appended')
        self.assertEqual(self.refused(out, 'append'),
                         ['append: record.added: append gave an answer that is not a WriteResult', CLAIM_STUCK])

    def test_the_drafted_append_refusals(self):
        """TASK-098 AC2: the task.drafted append refused or raising gives "append" with the exact findings, the claim's
        event and append kept."""
        for world, first in ((World(refuse=('task.drafted',)), 'append: task.drafted: refused event'),
                             (World(raise_on=('task.drafted',)), 'append: task.drafted: a step raised OSError')):
            out = go(world)
            self.assertEqual(self.refused(out, 'append'), [first, DRAFTED_STUCK])
            self.assertEqual((out['event_ids'], out['appends']), ([CEID], ['appended']))

    def test_no_exception_escapes(self):
        """TASK-098 AC2: callees that raise or answer with values whose methods raise give a refusal or a fail-closed
        class, never a raise."""
        class Odd(dict):
            def get(self, *a):
                raise RuntimeError('get')

        class Unreadable(dict):
            def __getitem__(self, key):
                raise RuntimeError('getitem')
        self.assertEqual(go(World(read=Odd(exit=0)))['reason'], 'head')
        self.assertEqual(go(World(write=writer.StoreResult('done', value=Odd())))['reason'], 'write')
        out = go(World(base=Unreadable(policy=POLICY)))
        self.assertEqual((out['result'], out['kind'], out['findings']),
                         ('done', 'drafting', ['class: a step raised RuntimeError']))
        for name in ('read', 'read_log', 'write_contract', 'record.added', 'task.drafted'):
            self.assertEqual(go(World(raise_on=(name,)))['result'], 'refused', name)

    def test_what_run_task_names(self):
        """TASK-098 AC2: by ast, run_task and the names beginning _run, _RUN or RUN_ name no open, exec, eval,
        compile, __import__, subprocess, os, sys or time, and hold no string constant naming the project-state
        directory, every such path built from writer.STATE_DIR."""
        tree = ast.parse((SRC / 'launcher.py').read_bytes().decode('utf-8'))
        mine = []
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and (n.name == 'run_task' or n.name.startswith('_run')):
                mine.append(n)
            elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id.lstrip('_').startswith('RUN')
                                                   for t in n.targets):
                mine.append(n)
        self.assertGreater(len(mine), 20)
        names = {x.id for n in mine for x in ast.walk(n) if isinstance(x, ast.Name)}
        self.assertEqual(names & {'open', 'exec', 'eval', 'compile', '__import__', 'subprocess', 'os', 'sys', 'time'},
                         set())
        texts = [x.value for n in mine for x in ast.walk(n)
                 if isinstance(x, ast.Constant) and isinstance(x.value, str)]
        self.assertEqual([t for t in texts if writer.STATE_DIR in t.lower()], [])
        self.assertIn('STATE_DIR', {x.attr for n in mine for x in ast.walk(n) if isinstance(x, ast.Attribute)})


def log_with(*events):
    """The log bytes of a Log() holding one more line per (payload, event_id): decided by eventlog.append."""
    log = Log()
    for payload, event_id in events:
        r = eventlog.append(log.data, 'record.added', payload, event_id, NOW)
        assert r.result == 'appended', r
        log.data += r.line
    return log


class TASK098AC2IntentRefusals(unittest.TestCase):
    def refused(self, out, reason):
        self.assertEqual((out['result'], out['reason']), ('refused', reason), out)
        return out['findings']

    def test_the_same_intent_under_another_name(self):
        """TASK-098 AC2: the same intent under another name, whose claim the append would answer "conflict", is refused
        with "intent" before write_contract: nothing is written and nothing is appended."""
        w = World()
        self.assertEqual(go(w, source_class='decision_agent', who='D-1')['result'], 'done')
        calls, data = list(w.calls), w.data
        out = go(w, source_class='decision_agent', who='D-2', task='TASK-9')
        found = self.refused(out, 'intent')
        self.assertEqual(w.names()[len(calls):], ['read', 'read_log', 'read_base'])
        self.assertEqual(len(written(w)), 1)
        self.assertEqual(w.data, data)
        self.assertEqual(len(found), 1)
        self.assertIn('INT-001', found[0])
        self.assertIn('decision D-1', found[0])
        self.assertEqual((out['intent_id'], out['claim_id'], out['risk'], out['kind'], out['path'],
                          out['contract_hash'], out['event_ids'], out['appends']),
                         ('INT-001', record_id_of('decision_agent'), 'low', None, None, None, [], []))
        self.assertEqual(tuple(out), launcher.RUN_KEYS)

    def test_a_log_that_holds_the_claim_event_with_another_payload(self):
        """TASK-098 AC2: a log whose line under the claim event id carries another payload (a stand-in log) is
        refused with "intent", with nothing written; the same payload is a duplicate and the run goes on."""
        other = dict(record_of(), recorder='someone else, as stated to aieos cli run (not checked)')
        w = World(log=log_with((other, CEID)))
        self.refused(go(w), 'intent')
        self.assertEqual(written(w), [])
        self.assertNotIn('append', w.names())
        w = World(log=log_with((record_of(), CEID)))
        out = go(w)
        self.assertEqual((out['result'], out['appends']), ('done', ['duplicate', 'appended']))

    def test_the_subject_alone_can_cause_it(self):
        """TASK-098 AC2: a claim of the record_id under another event id with the subject INT-001 and, on the claim
        event id, the same record_id with the subject INT-002: the first match gives INT-001, the line under the claim
        event id differs, and the finding names the subject of that line, INT-002."""
        log = Log().claim('INT-001')
        r = eventlog.append(log.data, 'record.added', record_of('INT-002'), CEID, NOW)
        log.data += r.line
        w = World(log=log)
        found = self.refused(go(w), 'intent')
        self.assertIn('INT-002', found[0])
        self.assertNotIn('INT-001', found[0])
        self.assertEqual(written(w), [])
        self.assertNotIn('append', w.names())

    def test_the_subject_is_named_a_cause_only_for_the_same_record_id(self):
        """TASK-098 AC2 (TASK-171 AC3): the finding says that the subject alone can cause the refusal only when the
        line under the claim event id holds the record_id of the new claim."""
        same = dict(record_of(), recorder='someone else, as stated to aieos cli run (not checked)')
        other = dict(same, record_id='intent/' + '0' * 64)
        for payload, named in ((same, True), (other, False)):
            with self.subTest(named=named):
                found = self.refused(go(World(log=log_with((payload, CEID)))), 'intent')
                self.assertEqual(len(found), 1)
                self.assertEqual(found[0].endswith('; the subject alone can cause this'), named, found[0])
                self.assertEqual('the subject alone' in found[0], named, found[0])

    def test_a_recorder_with_a_line_feed_stays_on_one_line(self):
        """TASK-098 AC2 (TASK-171 AC3): the finding shows the stored intent id and recorder by %r, so a recorder with
        a line feed gives one line."""
        other = dict(record_of(), recorder='first line\nsecond line')
        found = self.refused(go(World(log=log_with((other, CEID)))), 'intent')
        self.assertEqual(len(found), 1)
        self.assertNotIn('\n', found[0])
        self.assertIn("recorder 'first line\\nsecond line'", found[0])

    def test_a_raise_in_the_dry_run_gives_log(self):
        """TASK-098 AC2: a raise inside the dry run of eventlog.append keeps the reason "log" (the step variable is
        not changed): nothing is written and nothing is appended."""
        w = World()
        with mock.patch.object(launcher.eventlog, 'append', side_effect=RuntimeError('x')) as dry:
            out = go(w)
        found = self.refused(out, 'log')
        self.assertEqual(dry.call_count, 1)
        self.assertIn('log: a step raised RuntimeError', found)
        self.assertEqual(written(w), [])
        self.assertNotIn('append', w.names())

    def test_the_same_record_id_under_another_event_id_goes_on(self):
        """TASK-098 AC2: a claim of the same record_id under another event id and another recorder is not a
        conflict: the run is done as before."""
        other = dict(record_of('INT-001'), recorder='someone else, as stated to aieos cli run (not checked)')
        log = Log().add('record.added', other, None)
        out = go(World(log=log))
        self.assertEqual((out['result'], out['appends']), ('done', ['appended', 'appended']))

    def test_a_log_without_a_final_lf_goes_on(self):
        """TASK-098 AC2: any other answer of the dry run lets the run go on as before: a log without a final LF is
        answered "log" by eventlog.append, so the run writes the contract and stops at "append"."""
        w = World()
        w.data = w.data[:-1]
        out = go(w)
        self.refused(out, 'append')
        self.assertEqual(len(written(w)), 1)


class Stand:
    def __init__(self, answer=GOOD, raises=None):
        self.calls = []
        self.kwargs = []
        self.answer = answer
        self.raises = raises

    def __call__(self, *args, **kwargs):
        self.calls.append(args)
        self.kwargs.append(kwargs)
        if self.raises is not None:
            raise self.raises
        return self.answer


class Sink:
    def __init__(self):
        self.writes = []

    def write(self, text):
        self.writes.append(text)


def done(**over):
    answer = {'result': 'done', 'reason': None, 'findings': [], 'intent_id': 'INT-001', 'claim_id': 'intent/x',
              'kind': 'single', 'risk': 'low', 'path': '.aieos/tasks/TASK-1.yaml', 'contract_hash': 'h',
              'event_ids': ['e1', 'e2'], 'appends': ['appended', 'duplicate']}
    answer.update(over)
    return answer


def refused(**over):
    answer = {'result': 'refused', 'reason': 'exists', 'findings': ['exists: x'], 'intent_id': None,
              'claim_id': None, 'kind': None, 'risk': None, 'path': None, 'contract_hash': None, 'event_ids': [],
              'appends': []}
    answer.update(over)
    return answer


def run(argv, answer=GOOD, raises=None, environ=None):
    sink, clock = Sink(), Clock()
    stand = Stand(done() if answer is GOOD else answer, raises)
    with mock.patch.object(launcher, 'run_task', stand):
        rc = cli.main(argv, sink, {} if environ is None else environ, clock)
    return rc, ''.join(sink.writes), stand, clock


ARGV = ['run', 'TASK-1', 'do it', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1']


class TASK098AC4Command(unittest.TestCase):
    def test_the_call(self):
        """TASK-098 AC4: "run TASK-1 <intent> --root R --class C --by W" calls run_task once with (R, 'TASK-1', the
        intent, C, W, (), the clock); each --write adds its path to the tuple in order; the flags may come in any
        order."""
        rc, _, stand, clock = run(ARGV)
        self.assertEqual((rc, stand.calls), (0, [(ROOT, 'TASK-1', 'do it', 'decision_agent', 'D-1', (), clock)]))
        self.assertEqual(clock.calls, 0)
        rc, _, stand, clock = run(['run', 'TASK-1', 'do it', '--write', 'b.md', '--class', 'human_authority',
                                   '--json', '--by', NAME, '--write', 'a/c.py', '--root', ROOT])
        self.assertEqual((rc, stand.calls), (0, [(ROOT, 'TASK-1', 'do it', 'human_authority', NAME,
                                                  ('b.md', 'a/c.py'), clock)]))

    def test_usage_errors(self):
        """TASK-098 AC4: each argv out of form gives exit 2 and USAGE with nothing called, inside a runtime too."""
        bad = [['run'], ['run', '--root', ROOT], ['run', 'task-1', 'do it', '--root', ROOT, '--class', CLASS],
               ['run', 'TASK-1', '--root', ROOT, '--class', CLASS], ['run', 'TASK-1', '--x', '--root', ROOT],
               ['run', 'TASK-1', 'do it', '--class', CLASS], ['run', 'TASK-1', 'do it', '--root', ROOT],
               ['run', 'TASK-1', 'do it', '--root', ROOT, '--class', 'owner'],
               ['run', 'TASK-1', '', '--root', ROOT, '--class', CLASS],
               ARGV + ['--root', ROOT], ARGV + ['--class', CLASS], ARGV + ['--json', '--json'],
               ARGV + ['--write', ''], ARGV + ['--write', '--x'], ARGV + ['--write'], ARGV + ['extra'],
               ARGV + ['--by', 'D-1'], ARGV + ['--note', 'n'], ARGV[:-2], ARGV[:-1], ARGV[:-1] + ['--x'],
               ['run', 'TASK-1', 'do it', 'more', '--root', ROOT, '--class', CLASS, '--by', 'D-1'],
               ['run', 'TASK-1', 'do it', '--root', ROOT, '--by', 'D-1'],
               ['run', 'TASK-1', 'do it', '--class', CLASS, '--by', 'D-1']]
        for argv in bad:
            for environ in ({}, {'AIEOS_ROOT': 'x'}):
                rc, out, stand, clock = run(argv, environ=environ)
                self.assertEqual((rc, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), argv)

    def test_inside_a_runtime(self):
        """TASK-098 AC4: an environ holding any one of the three RUNTIME_VARS ('' included) gives exit 1 and the
        runtime refusal with nothing called."""
        for name in cli.RUNTIME_VARS:
            for value in ('', 'x'):
                rc, out, stand, clock = run(ARGV, environ={name: value})
                self.assertEqual((rc, out, stand.calls, clock.calls),
                                 (1, 'finding: %s\n' % cli.RUN_RUNTIME_REFUSAL, [], 0), name)
        rc, out, _, _ = run(ARGV + ['--json'], environ={'AIEOS_BASE': 'b'})
        self.assertEqual((rc, json.loads(out)), (1, {'findings': [cli.RUN_RUNTIME_REFUSAL]}))
        self.assertEqual(cli.RUN_RUNTIME_REFUSAL,
                         'run: refused inside a runtime (it writes; specification 7 :34 names end and launch, and run '
                         'is refused for the same reason)')

    def test_done_output(self):
        """TASK-098 AC4: "done" gives exit 0 and the intent, contract and two event lines, then the findings, or
        under --json the exact sorted line; a risk None is printed "none"."""
        rc, out, _, _ = run(ARGV, answer=done(findings=['f1']))
        self.assertEqual((rc, out), (0, 'intent: INT-001 intent/x\ncontract: .aieos/tasks/TASK-1.yaml h single low\n'
                                        'event: e1 appended\nevent: e2 duplicate\nfinding: f1\n'))
        rc, out, _, _ = run(ARGV, answer=done(kind='drafting', risk=None))
        self.assertEqual((rc, out), (0, 'intent: INT-001 intent/x\ncontract: .aieos/tasks/TASK-1.yaml h drafting '
                                        'none\nevent: e1 appended\nevent: e2 duplicate\n'))
        rc, out, _, _ = run(ARGV + ['--json'], answer=done(findings=['f1']))
        self.assertEqual((rc, out), (0, '{"appends": ["appended", "duplicate"], "claim_id": "intent/x", '
                                        '"contract_hash": "h", "event_ids": ["e1", "e2"], "findings": ["f1"], '
                                        '"intent_id": "INT-001", "kind": "single", "path": ".aieos/tasks/TASK-1.yaml", '
                                        '"risk": "low"}\n'))

    def test_refused_output(self):
        """TASK-098 AC4: "refused" gives exit 1 and "finding: run: refused <reason>" then the findings, or under
        --json one findings line."""
        rc, out, _, _ = run(ARGV, answer=refused())
        self.assertEqual((rc, out), (1, 'finding: run: refused exists\nfinding: exists: x\n'))
        answer = refused(reason='append', findings=['append: y', 'z'], intent_id='INT-001', claim_id='c',
                         kind='single', risk='low', path='p', contract_hash='h', event_ids=['e1'],
                         appends=['appended'])
        rc, out, _, _ = run(ARGV + ['--json'], answer=answer)
        self.assertEqual((rc, json.loads(out)), (1, {'findings': ['run: refused append', 'append: y', 'z']}))

    def test_answers_out_of_form(self):
        """TASK-098 AC4: each answer out of form gives the out-of-form finding."""
        bad = [None, 'done', OrderedDict(done()), dict(done(), extra=1),
               {k: v for k, v in done().items() if k != 'appends'}, done(result='maybe'), done(reason='x'),
               done(intent_id=None), done(claim_id=3), done(path=None), done(contract_hash=b'h'), done(kind='other'),
               done(kind=None), done(risk='huge'), done(risk=3), done(event_ids=['e1']),
               done(event_ids=['e1'], appends=['appended']), done(appends=['appended', 'other']),
               done(event_ids=('e1', 'e2')), done(findings='f'), done(findings=[3]), refused(reason='nope'),
               refused(reason=None), refused(kind='other'), refused(event_ids=['e']), refused(intent_id=3),
               refused(risk='huge'), refused(findings=[3])]
        for answer in bad:
            rc, out, _, _ = run(ARGV, answer=answer)
            self.assertEqual((rc, out), (1, 'finding: %s\n' % cli.RUN_OUT_OF_FORM), answer)
        self.assertEqual(cli.RUN_OUT_OF_FORM, 'run: run_task gave an answer out of form')

    def test_raises(self):
        """TASK-098 AC4: a raising run_task gives "run: a step raised <type>"; a raising _render_intent_run (patched)
        gives "cli: a step raised <type>"."""
        rc, out, _, _ = run(ARGV, raises=RuntimeError('x'))
        self.assertEqual((rc, out), (1, 'finding: run: a step raised RuntimeError\n'))
        with mock.patch.object(cli, '_render_intent_run', mock.Mock(side_effect=ValueError('render'))):
            rc, out, _, _ = run(ARGV)
        self.assertEqual((rc, out), (1, 'finding: cli: a step raised ValueError\n'))


def used_names(node):
    return ({n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
            | {n.attr for n in ast.walk(node) if isinstance(n, ast.Attribute)})


def function(name, file_name):
    tree = ast.parse((SRC / file_name).read_bytes().decode('utf-8'))
    return [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name][0]


def doc(file_name):
    return ' '.join(ast.get_docstring(ast.parse((SRC / file_name).read_bytes().decode('utf-8'))).split())


class TASK098AC5Modules(unittest.TestCase):
    def test_the_command_functions(self):
        """TASK-098 AC5: by ast, cli.py's _intent_run, _render_intent_run and _intent_run_in_form name no writer or
        held_leases."""
        for name in ('_intent_run', '_render_intent_run', '_intent_run_in_form'):
            self.assertFalse(used_names(function(name, 'cli.py')) & {'writer', 'held_leases'}, name)

    def test_no_recorder_holds_owner(self):
        """TASK-098 AC5: RUN_RECORDER and the recorders of both appends and of the claim hold no "owner" in any
        case."""
        self.assertNotIn('owner', launcher.RUN_RECORDER.lower())
        w = World()
        self.assertEqual(go(w)['result'], 'done')
        appends = [call for call in w.calls if call[0] == 'append']
        self.assertEqual(len(appends), 2)
        for call in appends:
            self.assertNotIn('owner', call[6].lower())
        self.assertNotIn('owner', appends[0][3]['recorder'].lower())

    def test_this_test_file(self):
        """TASK-098 AC5: this file imports no tempfile, sqlite3, shutil or subprocess, names no open, holds no 'C:/'
        constant other than ROOT, and has no one-argument .replace() and no .replace(target=...)."""
        tree = ast.parse(HERE.read_bytes().decode('utf-8'))
        imported = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                imported.update(a.name.split('.')[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                imported.add((n.module or '').split('.')[0])
        self.assertEqual(imported & {'tempfile', 'sqlite3', 'shutil', 'subprocess'}, set())
        self.assertFalse([n for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id == 'open'])
        roots = [n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and len(n.value) > 3 and n.value.startswith('C:/')]
        self.assertEqual(set(roots), {ROOT})
        replaces = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                    and n.func.attr == 'replace' and (len(n.args) == 1 or [k.arg for k in n.keywords] == ['target'])]
        self.assertEqual(replaces, [])


class TASK098AC6Docs(unittest.TestCase):
    def test_the_launcher_docstring(self):
        """TASK-098 AC6: launcher.py's docstring holds the run_task paragraph's phrases."""
        text = doc('launcher.py')
        for phrase in ('run_task', 'TASK-098', 'records the intent', 'drafts nothing', 'path_class',
                       "reads the caller's clock once"):
            self.assertIn(phrase, text)

    def test_the_cli_docstring_and_usage(self):
        """TASK-098 AC6: cli.py's docstring holds the run phrases, the COMMANDS phrase, the in_runtime sentence and
        main's environ sentence naming run, and not the replaced COMMANDS phrase; USAGE names run; COMMANDS ends with
        run and evaluate (as TASK-162 AC11 changes it)."""
        text = doc('cli.py')
        for phrase in ('aieos run', 'TASK-098', 'records the intent', 'drafts nothing', 'is not decided by this text',
                       'COMMANDS, tasks, end, status, init, launch, approve, edit, reject, import, run or evaluate',
                       'end and init call it after the parse', 'run also calls it after the parse'):
            self.assertIn(phrase, text)
        self.assertNotIn('COMMANDS, tasks, end, status, init, launch, approve, edit, reject or import', text)
        main_doc = ' '.join(cli.main.__doc__.split())
        self.assertIn('edit, reject, import, run and evaluate, after the parse, through in_runtime', main_doc)
        self.assertIn('run <task> <intent> --root <path> --class <decision_agent|human_authority> '
                      '--by <decision id or name> [--owner-kept-act false] [--write <path>]... '
                      '[--trace <path>]... [--json]', cli.USAGE)
        self.assertEqual(cli.COMMANDS[-2:], ('run', 'evaluate'))

    def test_every_test_names_its_criteria(self):
        """TASK-098 AC6: every test function of this module names "TASK-098 AC" in its own docstring, more than 20
        in all."""
        tree = ast.parse(HERE.read_bytes().decode('utf-8'))
        tests = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')]
        self.assertGreater(len(tests), 20)
        for node in tests:
            self.assertIn('TASK-098 AC', ast.get_docstring(node) or '', node.name)


REFUSED_STATEMENTS = (False, True, 'True', 'true', 'False', 'FALSE', '', ' false', 'false ', 0, 1, b'false')
STATEMENT_ARGV = ['run', 'TASK-1', 'do it', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1']
RUN_USAGE_LINE = ('run <task> <intent> --root <path> --class <decision_agent|human_authority> '
                  '--by <decision id or name> [--owner-kept-act false] [--write <path>]... [--trace <path>]... '
                  '[--json]')


class TASK115AC1Statement(unittest.TestCase):
    def refused_at_argument(self, w, out, clock, label):
        self.assertEqual((out['result'], out['reason']), ('refused', 'argument'), label)
        self.assertTrue(out['findings'][0].startswith('argument:'), label)
        self.assertEqual(clock.calls, 0, label)
        self.assertEqual(w.calls, [], label)

    def test_the_unchanged_text(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): without the statement one fixed call writes exactly
        GOLDEN_RUN_CONTRACT, captured from the code before this change, ending owner_kept_act: true."""
        self.assertEqual(GOLDEN_RUN_CONTRACT, expected_single())
        w = World()
        self.assertEqual(go(w)['result'], 'done')
        self.assertEqual(written(w)[0][3], GOLDEN_RUN_CONTRACT)

    def test_the_statement_none_is_the_unchanged_text(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): with the statement None the same fixed call writes exactly
        GOLDEN_RUN_CONTRACT."""
        w = World()
        self.assertEqual(go(w, owner_kept_act=None)['result'], 'done')
        self.assertEqual(written(w)[0][3], GOLDEN_RUN_CONTRACT)

    def test_the_statement_false_decision_agent(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): the text false with decision_agent writes the golden text with
        its last line owner_kept_act: false and nothing else different."""
        w = World()
        out = go(w, owner_kept_act='false')
        self.assertEqual(out['result'], 'done')
        text = written(w)[0][3]
        self.assertTrue(text.endswith('owner_kept_act: false\n'))
        self.assertEqual(text, GOLDEN_RUN_CONTRACT[:-len('owner_kept_act: true\n')] + 'owner_kept_act: false\n')

    def test_the_statement_refused_values(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): each other value (the booleans, the texts true, True, False,
        FALSE, an empty text, spaces around false, the numbers 0 and 1, the bytes false) is refused with reason
        argument before the clock, the log, any write or any append; falsy values are refused, not read as absent."""
        for value in REFUSED_STATEMENTS:
            w, clock = World(), Clock()
            out = go(w, clock=clock, owner_kept_act=value)
            self.refused_at_argument(w, out, clock, repr(value))

    def test_the_statement_refused_human_authority(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): the text false with source_class human_authority is refused with
        reason argument at the same step."""
        w, clock = World(), Clock()
        out = go(w, clock=clock, source_class='human_authority', owner_kept_act='false')
        self.refused_at_argument(w, out, clock, 'human_authority')

    def test_the_statement_refused_with_github_paths(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): the text false with decision_agent is refused with reason argument
        when a path of write is under .github/, in any case."""
        for path in ('.github/workflows/x.yml', '.GITHUB/x', '.Github/a/b.yml'):
            for write in ((path,), ('docs/a.md', path)):
                w, clock = World(), Clock()
                out = go(w, write=write, clock=clock, owner_kept_act='false')
                self.refused_at_argument(w, out, clock, write)

    def test_the_statement_refused_with_the_measurement_protocol(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): the text false with decision_agent is refused with reason argument
        when a path of write is docs/pre-genesis/measurement-protocol.md, in any case."""
        for path in ('docs/pre-genesis/measurement-protocol.md', 'DOCS/PRE-GENESIS/MEASUREMENT-PROTOCOL.MD'):
            for write in ((path,), ('docs/a.md', path)):
                w, clock = World(), Clock()
                out = go(w, write=write, clock=clock, owner_kept_act='false')
                self.refused_at_argument(w, out, clock, write)

    def test_the_statement_refused_with_the_measurements_folder(self):
        """TASK-115 AC1 (the run of TASK-098 AC1; tightened by D-4636 and D-4637): the text false with decision_agent
        is refused with reason argument when a path of write is the folder docs/pre-genesis/measurements or under it,
        in any case; a sibling name that only begins with the folder's name is not refused."""
        for path in ('docs/pre-genesis/measurements/P-1.md', 'DOCS/PRE-GENESIS/MEASUREMENTS/x/y.md',
                     'docs/pre-genesis/measurements', 'Docs/Pre-Genesis/Measurements/a.txt'):
            for write in ((path,), ('docs/a.md', path)):
                w, clock = World(), Clock()
                out = go(w, write=write, clock=clock, owner_kept_act='false')
                self.refused_at_argument(w, out, clock, write)
        w = World()
        out = go(w, write=('docs/pre-genesis/measurements-notes.md',), owner_kept_act='false')
        self.assertEqual(out['result'], 'done')
        self.assertTrue(written(w)[0][3].endswith('owner_kept_act: false\n'))

    def test_without_the_statement_the_paths_are_checked_as_before(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): without the statement the same write sets behave as without the
        keyword: the answer and the text written are those of a call that gives none."""
        for write in (('.github/workflows/x.yml',), ('.GITHUB/x',), ('docs/pre-genesis/measurement-protocol.md',),
                      ('DOCS/PRE-GENESIS/MEASUREMENT-PROTOCOL.MD',)):
            w1, w2 = World(), World()
            out1 = go(w1, write=write)
            out2 = go(w2, write=write, owner_kept_act=None)
            self.assertEqual(out1, out2, write)
            self.assertEqual(written(w1), written(w2), write)
            self.assertFalse(written(w1) and written(w1)[0][3].endswith('owner_kept_act: false\n'), write)
            self.assertNotEqual(out1['reason'], 'argument', write)
            self.assertEqual(out1['result'], 'done', write)
            self.assertTrue(written(w1)[0][3].endswith('owner_kept_act: true\n'), write)

    def test_the_launcher_texts_name_the_statement(self):
        """TASK-115 AC1 (the texts of TASK-098 AC6): launcher.py's docstring no longer says both templates end
        owner_kept_act true without the statement, its run_task paragraph names TASK-115, and run_task's own
        docstring names owner_kept_act at the argument step."""
        text = doc('launcher.py')
        self.assertNotIn('both with owner_kept_act true', text)
        self.assertIn('TASK-115', text[text.index('run_task (task TASK-098;'):])
        self.assertIn('owner_kept_act', ' '.join(launcher.run_task.__doc__.split()))

    def test_the_keyword_is_in_the_signature(self):
        """TASK-115 AC1 (the run of TASK-098 AC1): run_task has the keyword owner_kept_act, default None."""
        parameter = inspect.signature(launcher.run_task).parameters.get('owner_kept_act')
        self.assertIsNotNone(parameter)
        self.assertIsNone(parameter.default)


class TASK115AC2Flag(unittest.TestCase):
    def test_the_call_with_the_flag(self):
        """TASK-115 AC2 (the command of TASK-098 AC4): --owner-kept-act false, anywhere among the flags, calls
        run_task with the same positional tuple as before and the keyword owner_kept_act='false'; without the flag no
        keyword is passed."""
        rc, _, stand, clock = run(STATEMENT_ARGV + ['--owner-kept-act', 'false'])
        self.assertEqual((rc, stand.calls, stand.kwargs),
                         (0, [(ROOT, 'TASK-1', 'do it', 'decision_agent', 'D-1', (), clock)],
                          [{'owner_kept_act': 'false'}]))
        rc, _, stand, clock = run(['run', 'TASK-1', 'do it', '--write', 'b.md', '--owner-kept-act', 'false',
                                   '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1', '--json'])
        self.assertEqual((rc, stand.calls, stand.kwargs),
                         (0, [(ROOT, 'TASK-1', 'do it', 'decision_agent', 'D-1', ('b.md',), clock)],
                          [{'owner_kept_act': 'false'}]))
        rc, _, stand, clock = run(STATEMENT_ARGV)
        self.assertEqual((rc, stand.calls, stand.kwargs),
                         (0, [(ROOT, 'TASK-1', 'do it', 'decision_agent', 'D-1', (), clock)], [{}]))

    def test_the_flag_usage_errors(self):
        """TASK-115 AC2 (the command of TASK-098 AC4): a repeat, a missing value, any value but false (true, False,
        FALSE, empty, one that begins with --), the flag with --class human_authority and the flag on a command
        other than run each give exit 2 and USAGE with neither the clock nor run_task called."""
        bad = [STATEMENT_ARGV + ['--owner-kept-act', 'false', '--owner-kept-act', 'false'],
               STATEMENT_ARGV + ['--owner-kept-act'],
               STATEMENT_ARGV + ['--owner-kept-act', 'true'],
               STATEMENT_ARGV + ['--owner-kept-act', 'False'],
               STATEMENT_ARGV + ['--owner-kept-act', 'FALSE'],
               STATEMENT_ARGV + ['--owner-kept-act', ''],
               STATEMENT_ARGV + ['--owner-kept-act', '--json'],
               STATEMENT_ARGV + ['--owner-kept-act', '--write', 'a.md'],
               ['run', 'TASK-1', 'do it', '--root', ROOT, '--class', 'human_authority', '--by', NAME,
                '--owner-kept-act', 'false'],
               ['tasks', '--root', ROOT, '--owner-kept-act', 'false'],
               ['status', '--root', ROOT, '--owner-kept-act', 'false'],
               ['end', 'SESSION-1', '--root', ROOT, '--owner-kept-act', 'false'],
               ['init', '--root', ROOT, '--owner-kept-act', 'false'],
               ['launch', 'TASK-1', '--root', ROOT, '--owner-kept-act', 'false'],
               ['approve', 'TASK-1', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1',
                '--owner-kept-act', 'false'],
               ['edit', 'TASK-1', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1', '--note', 'n',
                '--owner-kept-act', 'false'],
               ['reject', 'TASK-1', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1',
                '--owner-kept-act', 'false'],
               ['import', 'TASK-1', '--root', ROOT, '--owner-kept-act', 'false']]
        for argv in bad:
            for environ in ({}, {'AIEOS_ROOT': 'x'}):
                rc, out, stand, clock = run(argv, environ=environ)
                self.assertEqual((rc, out, stand.calls, stand.kwargs, clock.calls), (2, cli.USAGE, [], [], 0), argv)
        rc, _, stand, clock = run(STATEMENT_ARGV + ['--owner-kept-act', 'false'])   # the positive control: the same argv without a fault is a good call
        self.assertEqual((rc, stand.kwargs), (0, [{'owner_kept_act': 'false'}]))

    def test_the_usage_line(self):
        """TASK-115 AC2 (the command of TASK-098 AC4): the run line of USAGE is the new line, and cli.py's parser
        description names the flag."""
        self.assertIn('python -m aieos_bootstrap.cli ' + RUN_USAGE_LINE, cli.USAGE)
        self.assertIn('--owner-kept-act', doc('cli.py'))

    def test_the_run_description_names_the_flag(self):
        """TASK-115 AC2 (the docstring of TASK-098 AC6): the run bullet of cli.py's docstring, from "- run <task>
        <intent>" to "- RUNTIME_VARS", names the flag and the keyword the call passes with it."""
        text = doc('cli.py')
        bullet = text[text.index('- run <task> <intent>'):text.index('- RUNTIME_VARS')]
        self.assertIn('--owner-kept-act false', bullet)
        self.assertIn("owner_kept_act='false'", bullet)


class TASK115AC3Meet(unittest.TestCase):
    def approve(self, text):
        h = digest(text)
        contract = base_inputs._parse_contract_text(text)
        w = World(log=Log().add('task.drafted', {'contract_version': 'v1', 'contract_hash': h}, TASK))
        return launcher.approval_act(ROOT, TASK, 'approve', 'decision_agent', WHO, None, lambda: NOW, read=w.read,
                                     read_log=w.read_log, append=w.append,
                                     contract_at=lambda root, head, task: ((contract, h), None))

    def test_the_text_reads_as_the_statement(self):
        """TASK-115 AC3 (the run of TASK-098 AC1): the contract read back by the subset parser holds the text false
        with the statement, and the text true without it."""
        w = World()
        go(w, owner_kept_act='false')
        self.assertEqual(base_inputs._parse_contract_text(written(w)[0][3])['owner_kept_act'], 'false')
        w = World()
        go(w)
        self.assertEqual(base_inputs._parse_contract_text(written(w)[0][3])['owner_kept_act'], 'true')

    def test_approval_act_meets_the_statement(self):
        """TASK-115 AC3 (the run of TASK-098 AC1): a decision_agent approval of the contract made with the statement
        is done; of the contract made without it, refused at the step owner_kept_act."""
        w = World()
        go(w, owner_kept_act='false')
        out = self.approve(written(w)[0][3])
        self.assertEqual((out['result'], out['reason']), ('done', None), out['findings'])
        w = World()
        go(w)
        out = self.approve(written(w)[0][3])
        self.assertEqual((out['result'], out['reason']), ('refused', 'owner_kept_act'))
        self.assertEqual(out['findings'], ['owner_kept_act: a decision_agent approval of a task whose '
                                           'owner_kept_act is set is refused'])


class TASK115AC4Stale(unittest.TestCase):
    def test_the_stale_texts_are_gone(self):
        """TASK-115 AC4 (the docstring of TASK-098 AC6): cli.NO_STARTER no longer says a runtime is started by the
        owner, and cli.py's docstring no longer says the commands are not run on any real project."""
        self.assertNotIn('a runtime is started by the owner', cli.NO_STARTER)
        self.assertNotIn('not run on any real project', doc('cli.py'))
        self.assertIn('is not decided by this text', doc('cli.py'))

    def test_the_ten_replaced_sentences(self):
        """TASK-115 AC4 (the docstrings of TASK-098 AC6): over each source file with its whitespace folded, each of
        the ten NEW sentences of the contract is present (the sentence of items 3 and 5 twice in cli.py), each OLD
        sentence is absent, and cli.NO_STARTER is the NEW text of item 7. TASK-183 AC5: the NEW sentence of writer.py
        about .gitignore is the one that task corrects it to."""
        text = {name: ' '.join((SRC / name).read_bytes().decode('utf-8').split())
                for name in ('cli.py', 'launcher.py', 'writer.py')}
        used = "Its use on a real project is not decided by this text."
        old_used = "It is not run on any real project: its real use is the owner's, asked separately."
        pairs = (
            ('cli.py', 'As shipped, launch starts no runtime; who decides starting one, and building a starter, is set by '
             'specification 7 :35.',
             'As shipped, the entry line passes the starter of src/aieos_runtime, which starts the pinned runtime; who '
             'decides each real launch, and the first real run, is set by specification 7 :35.', 1),
            ('cli.py', "it drafts nothing: reading the repository and drafting the proposals are a launched session's,"
             " the owner's.",
             "it drafts nothing: reading the repository and drafting the proposals are a launched session's.", 1),
            ('cli.py', old_used, used, 2),
            ('cli.py', "it drafts nothing: doing the change or drafting the proposal set is a launched session's, the "
             "owner's.",
             "it drafts nothing: doing the change or drafting a concept is a launched session's.", 1),
            ('cli.py', "Nothing runs this module but its tests and the owner's own use.",
             'Nothing runs this module but its tests and its uses on a real project, each decided on its own.', 1),
            ('launcher.py', "It starts no runtime: no process but through gitread, no hook placed, no setting changed;"
             " running `aieos launch` with a runtime stays the owner's (DM A51 item (4)).",
             'Its own code starts no runtime: no process but through gitread, no hook placed, no setting changed; the '
             "starter that the entry line of cli.py passes (src/aieos_runtime) is the caller's and starts the pinned "
             'runtime; who decides each real launch is set by specification 7 :35.', 1),
            ('launcher.py', 'The shipped command passes no starter, so it starts no runtime.',
             'The shipped command passes the starter of src/aieos_runtime, which starts the pinned runtime.', 1),
            ('launcher.py', "Reading the repository and drafting the proposals are a launched session's, and every "
             "launch is the owner's.",
             "Reading the repository and drafting the proposals are a launched session's, and every launch is decided "
             "as specification 7 :35 says.", 1),
            ('writer.py', 'No caller in the core yet; ``.gitignore`` is not changed here (carried to the task that '
             'first creates a real project-state directory).',
             "Its callers are the core's modules (every write of the project-state directory goes through it); the "
             "repository's root .gitignore, set by TASK-113, ignores .aieos/local/, and this module writes no ignore "
             "file.", 1))
        for name, old, new, count in pairs:
            self.assertEqual(text[name].count(new), count, new)
            self.assertNotIn(old, text[name], old)
        self.assertEqual(cli.NO_STARTER, 'launch: no runtime starter is shipped (specification 7 :35, DEF-0101)')
        self.assertNotIn('launch: no runtime starter (a runtime is started by the owner; specification 7 :35, '
                         'DEF-0101)', text['cli.py'])
        self.assertIn('no runtime starter', doc('cli.py'))


REPO_DIR = str(HERE.parents[2])
SHA_ONE = '2c8b08da5ce60398e1f19af0e5dccc744df274b826abe585eaba68c525434806'
SHA_TWO = '27dd8ed44a83ff94d557f9fd0412ed5a8cbca69ea04922d88c01184a07300a5a'
FILES = {'docs/t.md': b'one\n', 'src/u.py': b'two\n'}
TRACED = ('docs/t.md', 'src/u.py')
TRACE_FINDING = 'argument: trace is not up to 100 distinct file paths in the form of a trace'


def raw_tree(text):
    """The cat-file tree bytes of a tree held as its cat-file -p text (TASK-284)."""
    raw = b''
    for line in text.split(b'\n')[:-1]:
        head, name = line.split(b'\t', 1)
        mode, _, oid = head.split(b' ')
        raw += mode.lstrip(b'0') + b' ' + name + b'\x00' + bytes.fromhex(oid.decode('ascii'))
    return raw


class GitStore:
    """A stand-in Git read over one commit, HEAD, whose files are given as {path: bytes}: it answers in memory the
    forms base_files, base_inputs and task_contract ask (rev-parse, cat-file -t and cat-file -p of the commit, its
    trees and its blobs, and cat-file tree of its trees, TASK-284) and records each call."""

    def __init__(self, files):
        self.calls = []
        self.objects = {}
        self.trees = set()
        self.files = list(files)
        root = {}
        for path, data in files.items():
            node = root
            names = path.split('/')
            for name in names[:-1]:
                node = node.setdefault(name, {})
            node[names[-1]] = data
        tree = self.tree(root)
        self.objects[HEAD] = ('tree %s\nauthor a 0 +0000\ncommitter a 0 +0000\n\nm\n' % tree).encode('ascii')

    def put(self, data):
        oid = hashlib.sha1(b'blob %d\x00' % len(data) + data, usedforsecurity=False).hexdigest()
        self.objects[oid] = data
        return oid

    def tree(self, node):
        lines = []
        for name in sorted(node):
            value = node[name]
            if isinstance(value, dict):
                lines.append('040000 tree %s\t%s\n' % (self.tree(value), name))
            else:
                lines.append('100644 blob %s\t%s\n' % (self.put(value), name))
        data = ''.join(lines).encode('utf-8')
        oid = hashlib.sha1(b'tree %d\x00' % len(data) + data, usedforsecurity=False).hexdigest()
        self.objects[oid] = data
        self.trees.add(oid)
        return oid

    def read(self, repo, args, timeout=30):
        self.calls.append(tuple(args))
        if args[0] == 'rev-parse':
            out = (HEAD + '\n').encode('ascii')
        elif list(args[:2]) == ['cat-file', '-t']:
            out = b'tree\n' if args[2] in self.trees else b'commit\n' if args[2] == HEAD else b'blob\n'
        elif list(args[:2]) == ['cat-file', 'tree']:
            out = raw_tree(self.objects[args[2]])
        elif list(args[:-2]) == gitread.DIFF_PARENT:  # against the empty tree: every file (TASK-384)
            out = b''.join(p.encode('utf-8') + b'\0' for p in sorted(self.files))
        else:
            out = self.objects[args[2]]
        return {'exit': 0, 'out': out, 'err': b'', 'error': None}


MATRIX = 'docs/pre-genesis/decision-matrix.md'

KEPT_FILES = ('.github/workflows/x.yml', 'docs/pre-genesis/measurement-protocol.md',
              'docs/pre-genesis/measurements/p.md', 'AIEOS-concept.md', 'docs/pre-genesis/CR-002-concept-errata.md',
              'docs/pre-genesis/CR-009-a-new-one.md', 'docs/pre-genesis/decision-matrix.md',
              'docs/pre-genesis/constitution.md', 'CLAUDE.md', '.claude/settings.json')


class TASK347KeptActs(unittest.TestCase):
    def test_a_concept_errata_is_refused(self):
        """TASK-098 AC1 as TASK-347 AC1 adds to it: the text false is refused at "argument" for a write path that is a
        concept errata, in any case; a file beside the errata or below a folder of that name is not refused."""
        for path in ('docs/pre-genesis/CR-002-concept-errata.md', 'DOCS/PRE-GENESIS/cr-004.MD'):
            w, clock = World(), Clock()
            out = go(w, write=('docs/a.md', path), clock=clock, owner_kept_act='false')
            got = (out['result'], out['reason'], w.calls, clock.calls)
            self.assertEqual(got, ('refused', 'argument', [], 0), path)
            self.assertIn('a concept errata', out['findings'][0])
        for path in ('docs/pre-genesis/notes-on-CR-002.md', 'docs/pre-genesis/CR-002/a.md', 'docs/CR-002.md'):
            out = go(World(), write=(path,), owner_kept_act='false')
            self.assertEqual(out['result'], 'done', (path, out['findings']))

    def test_the_contract_never_ends_false_for_a_single_task_with_a_kept_file(self):
        """TASK-098 AC1 as TASK-347 AC2 adds to it: the template ends owner_kept_act: false for a single task only when
        no path of its write set carries a kept act, and for a drafting task, whose write set is its concept."""
        def last(kind, path):
            return launcher._run_contract(kind, TASK, HEAD, 'INT-001', (path,), 'false').splitlines()[-1]
        for path in KEPT_FILES:
            self.assertEqual(last('single', path), 'owner_kept_act: true', path)
            self.assertEqual(last('drafting', path), 'owner_kept_act: false', path)
        self.assertEqual(last('single', 'docs/a.md'), 'owner_kept_act: false')
        drafted = launcher._run_contract('drafting', TASK, HEAD, 'INT-001', KEPT_FILES, 'false')
        for path in KEPT_FILES:
            self.assertNotIn('    - %s\n' % path, drafted)

    def test_no_template_allows_an_act_beyond_its_files(self):
        """TASK-098 AC1 as TASK-347 AC3 adds to it: both kinds' contracts allow no shell, network, secret, outside
        effect, push or tag; git allows the commit only."""
        for kind in launcher.RUN_KINDS:
            text = launcher._run_contract(kind, TASK, HEAD, 'INT-001', ('docs/a.md',), 'false')
            self.assertIn('\n'.join(TAIL) + '\n', text, kind)

    def test_no_kept_file_is_classed_low_by_this_repository_rules(self):
        """TASK-098 AC1 as TASK-347 AC4 adds to it: by the risk rules of this repository no file of the test's list is
        classed low, so a run makes no single task of one; an ordinary page is low."""
        text = (HERE.parents[2] / 'docs' / 'specs' / 'risk-rules-gov-aieos.md').read_bytes().decode('utf-8')
        rules = scope_reconcile.rules_from_policy(text)
        self.assertEqual(scope_drift.path_class(rules, 'docs/a.md'), 'low')
        for path in KEPT_FILES:
            self.assertIsNotNone(launcher._run_kept_path(path), path)
            self.assertNotEqual(scope_drift.path_class(rules, path), 'low', path)

    def test_settings_and_standing_instructions_are_refused_at_any_depth(self):
        """TASK-098 AC1 as TASK-347 AC1, AC4 and AC5 add to it: a path with a part .claude and a file named
        CLAUDE.local.md, AGENTS.md or .mcp.json, at any depth and in any case, refuses the statement; a run without it
        makes a contract that ends true; among several refused paths the finding for .github/ and the measurements is
        the one given."""
        for first, ci in (('README.md', '.github/workflows/x.yml'),
                          ('docs/AGENTS.md', 'docs/pre-genesis/measurement-protocol.md')):
            self.assertEqual(launcher._run_statement_findings('decision_agent', [first, ci], 'false'),
                             [launcher._run_kept_path(ci)], first)
        for path in ('docs/.claude/notes.md', 'docs/CLAUDE.local.md', 'docs/a/claude.LOCAL.md', 'docs/AGENTS.md',
                     'docs/x/Agents.md', 'docs/.mcp.json'):
            w, clock = World(), Clock()
            out = go(w, write=(path,), clock=clock, owner_kept_act='false')
            got = (out['result'], out['reason'], w.calls, clock.calls)
            self.assertEqual(got, ('refused', 'argument', [], 0), path)
            w = World()
            out = go(w, write=(path,))
            self.assertEqual(out['result'], 'done', (path, out['findings']))
            self.assertEqual(written(w)[0][3].splitlines()[-1], 'owner_kept_act: true', path)
        for path in ('CLAUDE.local.md', 'AGENTS.md', '.mcp.json', 'x/y/.claude/a.json'):
            self.assertEqual(launcher._run_statement_findings('decision_agent', [path], 'false'),
                             [launcher._run_kept_path(path)], path)
            self.assertIsNotNone(launcher._run_kept_path(path), path)
        for path in ('docs/agents.md.bak', 'docs/my-AGENTS.md', 'docs/CLAUDE.local.md.txt', 'docs/mcp.json'):
            self.assertIsNone(launcher._run_kept_path(path), path)

    def test_a_name_without_a_folder_that_ends_md_is_refused(self):
        """TASK-098 AC1, with a refusal that goes beyond TASK-347's criteria: a write set entry without a folder covers
        its name in every folder, so the text false is refused at "argument" for such a name that ends .md, in any
        case."""
        for path in ('decision-matrix.md', 'CR-002-concept-errata.md', 'constitution.md', 'SKILL.md', 'README.md',
                     'REVIEW.md', 'Notes.MD'):
            w, clock = World(), Clock()
            out = go(w, write=(path,), clock=clock, owner_kept_act='false')
            got = (out['result'], out['reason'], w.calls, clock.calls)
            self.assertEqual(got, ('refused', 'argument', [], 0), path)
            self.assertEqual(launcher._run_contract('single', TASK, HEAD, 'INT-001', (path,), 'false').splitlines()[-1],
                             'owner_kept_act: true', path)
        w = World()
        out = go(w, write=('README.md',))
        self.assertEqual(out['result'], 'done', out['findings'])
        self.assertEqual(written(w)[0][3].splitlines()[-1], 'owner_kept_act: true')

    def test_code_owners_plugin_manifests_and_env_files_are_refused(self):
        """TASK-098 AC1, with refusals that go beyond TASK-347's criteria: a file named CODEOWNERS, .env or .env.* and a
        path with a part .claude-plugin, at any depth and in any case, refuse the statement."""
        for path in ('docs/CODEOWNERS', 'docs/a/codeowners', 'docs/.env', 'docs/x/.ENV.local',
                     'docs/.claude-plugin/plugin.json'):
            w, clock = World(), Clock()
            out = go(w, write=(path,), clock=clock, owner_kept_act='false')
            got = (out['result'], out['reason'], w.calls, clock.calls)
            self.assertEqual(got, ('refused', 'argument', [], 0), path)
            w = World()
            out = go(w, write=(path,))
            self.assertEqual(out['result'], 'done', (path, out['findings']))
            self.assertEqual(written(w)[0][3].splitlines()[-1], 'owner_kept_act: true', path)
        for path in ('docs/CODEOWNERS.txt', 'docs/.envrc', 'docs/env.md', 'docs/claude-plugin/a.json'):
            self.assertIsNone(launcher._run_kept_path(path), path)

    def test_why_the_names_are_listed_under_this_repository_rules(self):
        """TASK-098 AC1 as TASK-347 AC4 adds to it: by this repository's rules README.md is low, so the list is its
        guard; the other names are critical by the floor; a nested CLAUDE.md is not low; and the bare names below that
        do not end .md are not low."""
        text = (HERE.parents[2] / 'docs' / 'specs' / 'risk-rules-gov-aieos.md').read_bytes().decode('utf-8')
        rules = scope_reconcile.rules_from_policy(text)
        self.assertEqual(scope_drift.path_class(rules, 'README.md'), 'low')
        for path in ('docs/CODEOWNERS', 'docs/AGENTS.md', 'docs/.env'):  # by the floor since TASK-384 (DEF-0270)
            self.assertEqual(scope_drift.path_class(rules, path), 'critical', path)
        for path in ('docs/CLAUDE.md', 'settings.json', 'x.yml', 'CODEOWNERS', '.env'):
            self.assertNotEqual(scope_drift.path_class(rules, path), 'low', path)


def row(path, data, revision=1):
    """A decision-matrix row that binds the SHA-256 of data to path in the mapper's form (a)."""
    return '| A%d | `%s` revision %d (%s) |\n' % (revision, path, revision, hashlib.sha256(data).hexdigest())


def traced_store(files=FILES, matrix=None):
    """GitStore of files and a decision matrix, which by default gives each of them revision 1."""
    if matrix is None:
        matrix = ''.join(row(path, data) for path, data in files.items())
    held = dict(files)
    held[MATRIX] = matrix.encode('utf-8')
    return GitStore(held)


def traced_run(world, store, trace=TRACED, write=('docs/a.md',), clock=None):
    kw = world.kw()
    kw['read'] = store.read
    return launcher.run_task(REPO_DIR, TASK, INTENT, CLASS, WHO, write, clock or (lambda: NOW), trace=trace, **kw)


def with_trace(text):
    """The expected text of a template with the two traced files, written out."""
    text = text.replace('traces_to: []\n', 'traces_to:\n  - docs/t.md\n  - src/u.py\n')
    text = text.replace('read_set:\n  paths: []\n', 'read_set:\n  paths:\n    - docs/t.md\n    - src/u.py\n')
    return text.replace('  intent_versions: {}\n', '  intent_versions:\n    docs/t.md: ' + SHA_ONE
                        + '\n    src/u.py: ' + SHA_TWO + '\n')


class TASK163Trace(unittest.TestCase):
    def test_both_kinds_with_a_trace(self):
        """TASK-098 AC1 as TASK-163 AC4 and AC5 add to it: with a trace, each kind's contract holds the traced files
        in traces_to and in intent_versions with the SHA-256 of their bytes, nothing else differing."""
        for write, expected in ((('docs/a.md',), expected_single()), ((), expected_drafting())):
            w = World()
            out = traced_run(w, traced_store(), write=write)
            self.assertEqual((out['result'], out['findings']), ('done', []), write)
            self.assertEqual(written(w)[0][3], with_trace(expected), write)
            self.assertEqual(out['contract_hash'], digest(with_trace(expected)))

    def test_the_reads_and_none_without_a_trace(self):
        """TASK-098 AC2 as TASK-163 AC4 and TASK-239 AC1 add to it: each entry is read at the head in the order given,
        after the other steps' reads, then the decision matrix; without a trace the only Git read is the head's."""
        store = traced_store()
        self.assertEqual(traced_run(World(), store, trace=())['result'], 'done')
        self.assertEqual(store.calls, [tuple(launcher.HEAD_ARGS)])
        store = traced_store()
        w = World()
        self.assertEqual(traced_run(w, store, trace=('src/u.py', 'docs/t.md'))['result'], 'done')
        self.assertEqual(w.names(), ['read_log', 'read_base', 'write_contract', 'append', 'append'])
        commit = [('rev-parse', '--verify', '--end-of-options', HEAD), ('cat-file', '-t', HEAD),
                  ('cat-file', '-p', HEAD)]
        self.assertEqual(len(store.calls), 27)
        self.assertEqual([store.calls[1:4], store.calls[9:12], store.calls[17:20]], [commit, commit, commit])
        self.assertEqual([store.objects[store.calls[8][2]], store.objects[store.calls[16][2]]], [b'two\n', b'one\n'])
        self.assertEqual(store.objects[store.calls[26][2]],
                         ''.join(row(path, data) for path, data in FILES.items()).encode('utf-8'))

    def test_the_contract_readers_take_a_traced_contract(self):
        """TASK-098 AC1 as TASK-163 AC5 adds to it: base_inputs.contract_at gives the traced files and versions, and
        task_contract.read_contract reads the contract."""
        w = World()
        traced_run(w, traced_store())
        text = written(w)[0][3]
        store = GitStore({'docs/tasks/%s.yaml' % TASK: text.encode('utf-8')})
        answer, found = base_inputs.contract_at(REPO_DIR, HEAD, TASK, read=store.read)
        self.assertIsNone(found)
        self.assertEqual(answer[0]['traces_to'], ['docs/t.md', 'src/u.py'])
        self.assertEqual(answer[0]['input_state']['intent_versions'], {'docs/t.md': SHA_ONE, 'src/u.py': SHA_TWO})
        self.assertEqual(answer[1], digest(text))
        read = task_contract.read_contract(REPO_DIR, HEAD, TASK, run=store.read)
        self.assertEqual((read['result'], read['write_set']), ('read', ['docs/a.md']), read['findings'])

    def test_the_read_set_is_the_traced_files_in_order_for_both_kinds(self):
        """TASK-098 AC1 as TASK-208 AC2 and AC3 add to it: the read set's paths are the traced files in the order given,
        and [] without a trace, for the single and the drafting kind; the interfaces and schemas stay [];
        base_inputs.contract_at and task_contract.read_contract take both forms."""
        for write, task_type in ((('docs/a.md',), 'implementation'), ((), 'drafting')):
            for trace, expected in ((('src/u.py', 'docs/t.md'), ['src/u.py', 'docs/t.md']), ((), [])):
                w = World()
                out = traced_run(w, traced_store(), trace=trace, write=write)
                self.assertEqual(out['result'], 'done', (write, trace, out['findings']))
                text = written(w)[0][3]
                self.assertIn('\ntask_type: %s\n' % task_type, text, (write, trace))
                self.assertNotIn('**"', text, (write, trace))
                store = GitStore({'docs/tasks/%s.yaml' % TASK: text.encode('utf-8')})
                answer, found = base_inputs.contract_at(REPO_DIR, HEAD, TASK, read=store.read)
                self.assertIsNone(found, (write, trace))
                self.assertEqual(answer[0]['read_set'], {'paths': expected, 'interfaces': [], 'schemas': []},
                                 (write, trace))
                read = task_contract.read_contract(REPO_DIR, HEAD, TASK, run=store.read)
                self.assertEqual(read['result'], 'read', (write, trace, read['findings']))

    def test_a_traced_entry_that_is_also_a_write_path(self):
        """TASK-098 AC1 as TASK-360 AC2 adds to it: a traced file that is also a write path is in the write set, in
        traces_to with its version and in the read set."""
        w = World()
        out = traced_run(w, traced_store({'docs/a.md': b'one\n'}), trace=('docs/a.md',), write=('docs/a.md',))
        self.assertEqual(out['result'], 'done', out['findings'])
        answer = base_inputs._parse_contract_text(written(w)[0][3])
        self.assertEqual(answer['write_set'], {'paths': ['docs/a.md']})
        self.assertEqual(answer['traces_to'], ['docs/a.md'])
        self.assertEqual(answer['input_state']['intent_versions'], {'docs/a.md': SHA_ONE})
        self.assertEqual(answer['read_set'], {'paths': ['docs/a.md'], 'interfaces': [], 'schemas': []})

    def test_a_traced_file_at_the_root_is_read_at_any_depth(self):
        """TASK-098 AC1 as TASK-208 AC7 adds to it: a traced file without "/" enters the read set as written, and the
        pattern rule reads it as a file of that name at any depth (specification 3 section 3)."""
        w = World()
        out = traced_run(w, traced_store({'t.md': b'one\n'}), trace=['t.md'])
        self.assertEqual(out['result'], 'done', out['findings'])
        self.assertIn('read_set:\n  paths:\n    - t.md\n', written(w)[0][3])
        self.assertTrue(resume_check.matches('t.md', 't.md'))
        self.assertTrue(resume_check.matches('t.md', 'docs/x/t.md'))
        self.assertFalse(resume_check.matches('docs/t.md', 'docs/x/t.md'))

    def test_the_trace_argument_refusals(self):
        """TASK-098 AC2 as TASK-163 AC3 adds to it: a trace out of form is refused at "argument" with nothing read,
        written or appended."""
        entries = ('.x/a', '/a', './a', '-a', 'a#b', 'ADR-1', 'REQ-1', 'SPEC-1', 'SPEC-1.2', 'owner_kept_act',
                   'OWNER_Kept_Act/a.md',
                   writer.STATE_DIR + '/a', 'a/../b', 'a/', 'a b', 'a.', '', 3, None)
        bad = ['docs/t.md', None, {'docs/t.md'}, ('docs/t.md', 'docs/t.md'), ['f%d' % i for i in range(101)]]
        for trace in bad + [('docs/t.md', e) for e in entries]:
            w = World()
            store = GitStore(FILES)
            clock = Clock()
            out = traced_run(w, store, trace=trace, clock=clock)
            self.assertEqual((out['result'], out['reason'], out['findings']),
                             ('refused', 'argument', [TRACE_FINDING]), trace)
            self.assertEqual((w.calls, store.calls, clock.calls), ([], [], 0), trace)
        for entry in ('_a', 'ADR-1.md', 'REQ-1.md', 'SPEC-1.2.md', 'SPEC-1.2.3', 'docs/.hidden', 'a/ADR-1', 'a/REQ-1'):
            out = traced_run(World(), traced_store({entry: b'one\n'}), trace=[entry])
            self.assertEqual(out['result'], 'done', (entry, out['findings']))
        self.assertEqual(launcher.RUN_TRACE_MAX, 100)
        out = traced_run(World(), GitStore(FILES), trace=['f%d' % i for i in range(100)])
        self.assertEqual(out['reason'], 'trace')

    def refused_at_trace(self, w, out):
        self.assertEqual((out['result'], out['reason'], out['intent_id'], out['claim_id'], out['kind'], out['risk']),
                         ('refused', 'trace', 'INT-001', RID, 'single', 'low'), out['findings'])
        self.assertEqual((out['path'], out['contract_hash'], out['event_ids'], out['appends']), (None, None, [], []))
        self.assertEqual(w.names(), ['read_log', 'read_base'])
        self.assertEqual(tuple(out), launcher.RUN_KEYS)

    def test_a_file_that_is_not_read_refuses(self):
        """TASK-098 AC2 as TASK-163 AC4 and AC7 add to it: a path absent at the head refuses at "trace" with the
        reader's findings, nothing written or appended."""
        w = World()
        out = traced_run(w, GitStore(FILES), trace=('docs/t.md', 'docs/missing.md'))
        self.refused_at_trace(w, out)
        self.assertEqual(out['findings'], ['trace: docs/missing.md was not read at the base',
                                           'trace: docs/missing.md is missing'])

    def test_a_raising_read_refuses(self):
        """TASK-098 AC2 as TASK-163 AC4 and AC7 add to it: a raising read becomes the reader's finding in a "trace"
        refusal, and any other raise at the step gives "trace" naming its type."""
        store = GitStore(FILES)

        def raising(repo, args, timeout=30):
            if args[0] == 'cat-file':
                raise OSError('x')
            return GitStore.read(store, repo, args, timeout)

        store.read = raising
        w = World()
        out = traced_run(w, store)
        self.refused_at_trace(w, out)
        self.assertEqual(out['findings'], ['trace: docs/t.md was not read at the base',
                                           'trace: cat-file -t raised OSError'])
        w = World()
        with mock.patch.object(base_files, 'read_file', side_effect=ValueError('x')):
            out = traced_run(w, GitStore(FILES))
        self.refused_at_trace(w, out)
        self.assertEqual(out['findings'], ['trace: a step raised ValueError'])

    def matrix_refusal(self, matrix, findings, files=FILES, trace=TRACED):
        w = World()
        store = traced_store(files, matrix) if matrix is not None else GitStore(files)
        out = traced_run(w, store, trace=trace)
        self.refused_at_trace(w, out)
        self.assertEqual(out['findings'], findings)

    def test_a_file_no_row_names_refuses(self):
        """TASK-098 AC2 as TASK-239 AC1 and AC2 add to it: a traced file whose bytes no row of the decision matrix at
        the head names refuses at "trace" with the mapper's reason no_row, nothing written or appended; the mapper
        answers for all or none, so one such file refuses the run."""
        self.matrix_refusal(row('docs/t.md', b'one\n'),
                            ['trace: no_row: no decision-matrix row names the SHA-256 of src/u.py'])
        self.matrix_refusal(row('docs/t.md', b'old\n') + row('src/u.py', b'two\n'),
                            ['trace: no_row: no decision-matrix row names the SHA-256 of docs/t.md'])

    def test_a_row_in_no_form_refuses(self):
        """TASK-098 AC2 as TASK-239 AC1 and AC2 add to it: a row that names the bytes and binds them in no form the
        mapper reads refuses with the reason form; so do two traced files of the same bytes of which the matrix binds
        one only."""
        self.matrix_refusal('| F128 | `docs/t.md` SHA-256 %s |\n' % SHA_ONE + row('src/u.py', b'two\n'),
                            ['trace: form: row F128 at line 1 binds the SHA-256 in no form'])
        self.matrix_refusal(row('docs/t.md', b'one\n'),
                            ['trace: form: row A1 at line 1 binds the SHA-256 in no form'],
                            {'docs/t.md': b'one\n', 'src/v.py': b'one\n'}, ('src/v.py', 'docs/t.md'))

    def test_two_revisions_refuse(self):
        """TASK-098 AC2 as TASK-239 AC1 and AC2 add to it: rows that bind the same bytes with different revisions
        refuse with the reason revisions."""
        self.matrix_refusal(row('docs/t.md', b'one\n') + row('docs/t.md', b'one\n', 2) + row('src/u.py', b'two\n'),
                            ['trace: revisions: the SHA-256 of docs/t.md is named with 2 revisions'])

    def test_a_matrix_that_is_not_read_refuses(self):
        """TASK-098 AC2 as TASK-239 AC1 and AC2 add to it: with no decision matrix at the head a traced run refuses at
        "trace" with the reader's findings, nothing written or appended."""
        self.matrix_refusal(None, ['trace: %s was not read at the base' % MATRIX, 'trace: docs/pre-genesis is missing'])

    def test_the_evaluation_takes_what_the_run_passed(self):
        """TASK-098 AC1 as TASK-239 AC3 adds to it: the matrix path is the evaluation's; the intent source of the
        evaluation, over the contract a traced run wrote at the same commit, maps the same files to the versions of
        their rows."""
        self.assertEqual(launcher.RUN_TRACE_MATRIX, evaluation_sources.DM_PATH)
        self.assertEqual(MATRIX, evaluation_sources.DM_PATH)
        matrix = row('docs/t.md', b'one\n', 3) + row('src/u.py', b'two\n', 4)
        w = World()
        self.assertEqual(traced_run(w, traced_store(FILES, matrix))['result'], 'done')
        files = dict(FILES)
        files['docs/tasks/%s.yaml' % TASK] = written(w)[0][3].encode('utf-8')
        store = traced_store(files, matrix)
        versions, note = evaluation_sources._intent(REPO_DIR, HEAD, HEAD, TASK, store.read, [])
        self.assertEqual(versions, {'docs/t.md': 'v3', 'src/u.py': 'v4'})
        self.assertEqual(note['state'], 'mapped')

    def test_the_flag(self):
        """TASK-098 AC4 as TASK-163 AC2 adds to it: --trace, any number of times, passes the keyword trace in the order
        given; without it no keyword is passed; a wrong form or another command gives USAGE with nothing called."""
        rc, _, stand, clock = run(ARGV + ['--trace', 'a.md', '--write', 'b.md', '--trace', 'c/d.py'])
        self.assertEqual((rc, stand.calls, stand.kwargs),
                         (0, [(ROOT, 'TASK-1', 'do it', 'decision_agent', 'D-1', ('b.md',), clock)],
                          [{'trace': ('a.md', 'c/d.py')}]))
        rc, _, stand, _ = run(ARGV + ['--owner-kept-act', 'false', '--trace', 'a.md'])
        self.assertEqual((rc, stand.kwargs), (0, [{'owner_kept_act': 'false', 'trace': ('a.md',)}]))
        rc, _, stand, _ = run(ARGV)
        self.assertEqual((rc, stand.kwargs), (0, [{}]))
        bad = [ARGV + ['--trace'], ARGV + ['--trace', ''], ARGV + ['--trace', '--json'],
               ['tasks', '--root', ROOT, '--trace', 'a.md'],
               ['import', 'TASK-1', '--root', ROOT, '--trace', 'a.md'],
               ['evaluate', 'TASK-1', '--root', ROOT, '--repo', ROOT, '--trace', 'a.md'],
               ['approve', 'TASK-1', '--root', ROOT, '--class', 'decision_agent', '--by', 'D-1', '--trace', 'a.md']]
        for argv in bad:
            rc, out, stand, clock = run(argv)
            self.assertEqual((rc, out, stand.calls, clock.calls), (2, cli.USAGE, [], 0), argv)
        self.assertIn('  --trace <path> a file the run task traces to (run only; any number of times)\n', cli.USAGE)


OWN_FILE = writer.STATE_DIR + '/project.yaml'
OWN_RULES = ('parts: []\npolicy_version: v1\nrisk_rules:\n  - match: { paths: ["*.md"] }\n    risk: low\n'
             '  - match: { paths: ["app/**"] }\n    risk: high\n')


class TASK383OwnRules(unittest.TestCase):
    def classed(self, files, path):
        """The answer of run_task with its own reader of the rules, over a commit in memory that holds the files."""
        kw = World().kw()
        kw.update(read=GitStore(files).read, read_base=None)
        out = launcher.run_task(REPO_DIR, TASK, INTENT, CLASS, WHO, (path,), lambda: NOW, **kw)
        self.assertEqual(out['result'], 'done', out)
        return out['kind'], out['risk'], out['findings']

    def test_a_run_classes_by_the_project_s_own_rules(self):
        """TASK-098 AC1 as TASK-383 AC1 adds to it: a project with rules in its policy file, no workflow and none of
        gov-AIEOS's files gets the class of its own rules; a path that they do not name gets none; a fixed file added
        there does not count. TASK-398 AC3: that the project names no parts is told, and refuses nothing."""
        every_path = (b'## 3. The rules\n\n```yaml\nrisk_rules:\n'
                      b'  - match: { paths: ["**"] }\n    risk: medium\n```\n')
        for more in ({}, {scope_reconcile.POLICY_PATH: every_path, scope_reconcile.WORKFLOW_PATH: b'x\n'}):
            files = dict({OWN_FILE: OWN_RULES.encode('ascii'), 'a.md': b'x\n', 'app/a.py': b'x\n'}, **more)
            for path, want in (('a.md', ('single', 'low', [])), ('app/a.md', ('drafting', 'high', [])),
                               ('b.py', ('drafting', None, ['class: b.py matches no rule']))):
                kind, risk, found = self.classed(files, path)
                self.assertIn('states that it names no parts', found[-1])
                self.assertEqual((kind, risk, found[:-1]), want)

    def test_a_marked_part_raises_the_class_of_a_run(self):
        """TASK-098 AC1 as TASK-398 AC2 and AC3 add to it: a text in a part that handles payments is at least high and
        no single task, one in no part keeps the class of its rule; the marks are told; parts out of form give
        no class."""
        part = ('  - id: %s\n    folder: "%s"\n    paths: ["%s/**"]\n    languages: []\n'
                '    tools: []\n    tags: [%s]\n')
        parts = 'parts:\n' + part % ('pay', 'pay', 'pay', '"payments"') + part % ('site', 'site', 'site', '')
        own = OWN_RULES.replace('parts: []\n', parts)
        files = {'pay/a.md': b'x\n', 'site/a.md': b'x\n', 'app/a.py': b'x\n', 'a.md': b'x\n'}
        for path, want in (('pay/a.md', ('drafting', 'high')), ('a.md', ('single', 'low'))):
            kind, risk, found = self.classed(dict(files, **{OWN_FILE: own.encode('ascii')}), path)
            self.assertEqual((kind, risk), want, found)
            self.assertEqual(found, ['policy: the part pay handles payments, so each of its files is at least high'])
        kind, risk, found = self.classed(dict(files, **{OWN_FILE: own.replace('payments', 'money').encode('ascii')}),
                                         'pay/a.md')
        self.assertEqual((kind, risk, len(found)), ('drafting', None, 1))
        self.assertIn('the value of tags in the part pay is out of form', found[0])

    def test_rules_out_of_form_give_no_class(self):
        """TASK-098 AC2 as TASK-383 AC2 adds to it: a policy file that names its rules and is out of the form gives no
        class and says why, though the fixed files would class the path low."""
        fixed = {scope_reconcile.POLICY_PATH: POLICY.encode('utf-8'), scope_reconcile.WORKFLOW_PATH: b'x\n'}
        self.assertEqual(self.classed(fixed, 'docs/a.md'), ('single', 'low', []))
        rules = OWN_RULES.encode('ascii')
        for own in (b' ' + rules.replace(b'\n', b'\n '), rules.replace(b'\n', b'\r'),  # indented, and other line ends
                    b'"\\x72isk_rules": []\n', b'? "risk_\\\n  rules"\n: []\n'):  # an escape, and a split key
            kind, risk, found = self.classed(dict(fixed, **{OWN_FILE: own}), 'docs/a.md')
            self.assertEqual((kind, risk, len(found)), ('drafting', None, 1), own)
            self.assertIn(OWN_FILE + ': ', found[0])
        mild = rules.replace(b'*.md', b'**').replace(b'low', b'medium')  # for every path; then a strict rule astray
        astray = mild.replace(b'  - match: { paths: ["app', b'- match: { paths: ["app')
        rooted = mild.replace(b'"app', b'"/app')  # or whose pattern would match no file
        for own, want in ((mild, 'high'), (astray, None), (rooted, None)):
            self.assertEqual(self.classed(dict(fixed, **{OWN_FILE: own}), 'app/x.py')[:2], ('drafting', want), own)
        files = dict(fixed, **{OWN_FILE: b'risk_rules: []\n'})
        kind, risk, found = self.classed(files, 'docs/a.md')
        self.assertEqual((kind, risk, len(found)), ('drafting', None, 1))
        self.assertTrue(found[0].startswith("class: the project's own rules give no class (%s: no line \"risk_rules:\""
                                            % OWN_FILE), found)

    def test_the_floor_and_a_folder_named_alone(self):
        """TASK-098 AC2 as TASK-384 AC1 and AC3 add to it: a low rule that is not for texts, and a pattern that is a
        folder of the commit, give no class and a finding with the rule and what to write, also in a project that holds
        a name with a space; the same pattern gives none where no such folder is there, and a file named so is no
        folder."""
        rules = OWN_RULES.encode('ascii')
        files = {'app/a.py': b'x\n', 'my notes.txt': b'x\n'}
        for old, new, words in ((b'*.md', b'**', 'rule 1 gives low to "**"'),
                                (b'*.md', b'app/a.py', 'rule 1 gives low to "app/a.py"'),
                                (b'app/**', b'app', 'rule 2 names the folder "app" alone')):
            kind, risk, found = self.classed(dict(files, **{OWN_FILE: rules.replace(old, new)}), 'a.md')
            self.assertEqual((kind, risk, len(found)), ('drafting', None, 1), new)
            self.assertIn(words, found[0])
        self.assertIn('write "app/**"', found[0])
        alone = {OWN_FILE: rules.replace(b'app/**', b'app')}
        for more, told in (({'my notes.txt': b'x\n'}, 3), ({'app': b'x\n'}, 2), ({'lib/app/a.py': b'x\n'}, 3)):
            kind, risk, found = self.classed(dict(alone, **more), 'a.md')
            self.assertEqual((kind, risk, len(found)), ('single', 'low', told), (more, found))

    def test_a_rule_that_meets_nothing_is_told(self):
        """TASK-098 AC1 as TASK-384 AC4 adds to it: a misspelt folder is told with its rule and refuses nothing, beside
        the class and beside a path that no rule names; where the files are not listed, the finding says that; more than
        twenty are cut; nothing is told of the fixed file's rules."""
        files = {OWN_FILE: OWN_RULES.replace('app/**', 'ap/**').encode('ascii'), 'a.md': b'x\n', 'app/a b.py': b'x\n'}
        for path, want in (('a.md', ('single', 'low', 2)), ('app/x.py', ('drafting', None, 3))):
            kind, risk, found = self.classed(files, path)
            self.assertEqual((kind, risk, len(found)), want, found)
            self.assertIn('rule 2 of %s names "ap/**", which meets no file' % OWN_FILE, found[-1])
        text = project_rules.rules_text(OWN_RULES)['text']
        good = {'exit': 0, 'out': b'a.md\0', 'err': b'', 'error': None}
        for bad in (dict(good, exit=128), dict(good, error='timeout'), dict(good, out=b'\xff\0'), None):
            found = project_rules.unmet(REPO_DIR, HEAD, text, lambda *a, bad=bad: bad)
            self.assertEqual(len(found), 1)
            self.assertIn('not looked at', found[0])
        self.assertEqual(len(project_rules.unmet(REPO_DIR, HEAD, text, lambda *a: good)), 1)
        with mock.patch.object(base_files, 'MAX_ENTRIES', 0):  # one file more than the bound
            found = project_rules.unmet(REPO_DIR, HEAD, text, lambda *a: good)
        self.assertEqual(len(found), 1)
        self.assertIn('not looked at', found[0])
        self.assertEqual(project_rules.unmet(REPO_DIR, HEAD, text, lambda *a: dict(good, out=b'd/a.md\0app/x\0')), [])
        name = dict(good, out=b'app/' + b'a' * 200 + b'\0')
        for pattern, told in (('/'.join(['**'] * 2000), False), ('app/' + '*a' * 40 + '*b', True)):  # many names, stars
            found = project_rules.unmet(REPO_DIR, HEAD, project_rules.rules_text(
                OWN_RULES.replace('app/**', pattern))['text'], lambda *a: name)
            self.assertNotIn('not looked at', ''.join(found))
            self.assertEqual('policy: rule 2 of ' in ''.join(found), told)
        with mock.patch.object(project_rules.resume_check, 'meet', side_effect=ValueError):
            found = project_rules.unmet(REPO_DIR, HEAD, text, lambda *a: good)
        self.assertEqual(len(found), 1)
        self.assertIn('not looked at: matching them raised ValueError', found[0])
        for commit, make in (('c' * 40, hashlib.sha1), ('c' * 64, hashlib.sha256)):  # the empty tree of either form
            asked = []
            project_rules.unmet(REPO_DIR, commit, text, lambda repo, args, timeout: asked.append(args) or good)
            self.assertEqual([a[-2:] for a in asked], [[make(b'tree 0\0').hexdigest(), commit]])
        many = OWN_RULES.replace('"app/**"', ', '.join('"d%d/**"' % k for k in range(25)))
        found = project_rules.unmet(REPO_DIR, HEAD, project_rules.rules_text(many)['text'], lambda *a: good)
        self.assertEqual((len(found), found[-1]), (21, 'policy: 5 more paths in the rules meet no file'))
        fixed = {scope_reconcile.POLICY_PATH: POLICY.encode('utf-8'), scope_reconcile.WORKFLOW_PATH: b'x\n'}
        self.assertEqual(self.classed(fixed, 'docs/a.md'), ('single', 'low', []))
        low = POLICY.replace('docs/**', '**')
        kind, risk, found = self.classed(dict(fixed, **{scope_reconcile.POLICY_PATH: low.encode('utf-8')}), 'docs/a.md')
        self.assertEqual((kind, risk), ('drafting', None))
        self.assertIn('medium is the least', found[0])

    def test_without_own_rules_the_reader_is_the_one_of_before(self):
        """TASK-098 AC1 as TASK-383 AC3 adds to it: with a policy file that names no rules, or none, the answer is
        scope_reconcile.read_base's."""
        fixed = {scope_reconcile.POLICY_PATH: POLICY.encode('utf-8'), scope_reconcile.WORKFLOW_PATH: b'x\n'}
        for more in ({}, {OWN_FILE: b'adapters:\n'}, {writer.STATE_DIR + '/x': b'x\n'}):  # the last: no such file
            files = dict(fixed, **more)
            read = GitStore(files).read
            self.assertEqual(launcher._run_base(REPO_DIR, HEAD, read), scope_reconcile.read_base(REPO_DIR, HEAD, read))
        kind, risk, found = self.classed({'a.txt': b'x\n'}, 'a.txt')  # neither file: what to write (TASK-384 AC5)
        self.assertEqual((kind, risk, len(found)), ('drafting', None, 1))
        self.assertTrue(found[0].startswith("class: the project's own rules give no class (%s states no risk rules; "
                                            % OWN_FILE), found)
        only = {scope_reconcile.POLICY_PATH: POLICY.encode('utf-8')}  # the fixed file is there, the workflow is not
        self.assertEqual(self.classed(only, 'docs/a.md'),
                         ('drafting', None, ['class: the policy at the base was not read (_Stop)']))


if __name__ == '__main__':
    unittest.main()
